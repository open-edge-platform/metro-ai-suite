#!/usr/bin/env bash
# Copyright (C) 2026 Intel Corporation
# SPDX-License-Identifier: Apache-2.0

set -Eeuo pipefail

if [[ -t 1 && -z "${NO_COLOR:-}" ]]; then
  RED=$'\033[31m'; GREEN=$'\033[32m'; YELLOW=$'\033[33m'; RESET=$'\033[0m'
else
  RED=''; GREEN=''; YELLOW=''; RESET=''
fi

log()  { echo -e "${GREEN}[INFO ] $*${RESET}"; }
warn() { echo -e "${YELLOW}[WARN ] $*${RESET}" >&2; }
err()  { echo -e "${RED}[ERROR] $*${RESET}" >&2; }

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

if [[ -f "${ROOT_DIR}/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  . "${ROOT_DIR}/.env"
  set +a
fi

ROOT="${MODEL_PATH:-${ROOT_DIR}}"

# Staging directory for ephemeral container downloads (temporary)
MODEL_DOWNLOAD_PATH="${ROOT}/ovms_model"

# Final model directories
DEFAULT_MODEL_PATH="${ROOT}/ov_models"
LLM_MODEL_PATH="${ROOT}/llm_models"
DETECTION_MODEL_PATH="${ROOT}/ov_detection_models"

MODEL_TYPE="vlm"
DEVICE="CPU"
PRECISION="int8"
MODEL=""
IS_PRECONVERTED_OPENVINO_MODEL=false

EPHEMERAL_SCRIPT_URL="${MODEL_DOWNLOAD_EPHEMERAL_SCRIPT_URL:-https://raw.githubusercontent.com/open-edge-platform/edge-ai-libraries/main/microservices/model-download/scripts/get_model.sh}"
# Tag for the ephemeral intel/model-download container. Kept separate from the
# application image TAG (used by compose.yaml) to avoid pinning the app release
# tag onto the model-download image, which has its own tag stream.
IMAGE_TAG="${MODEL_DOWNLOAD_IMAGE_TAG:-latest}"
OVMS_RELEASE_TAG="${OVMS_RELEASE_TAG:-v2026.2.1}"
EPHEMERAL_CONTAINER_NAME="${MODEL_DOWNLOAD_EPHEMERAL_CONTAINER_NAME:-model-download-ephemeral}"

ensure_model_base_dir_for_current_user() {
  local dir_path="$1"
  local dir_label="$2"
  local uid gid owner_uid owner_gid

  uid="$(id -u)"
  gid="$(id -g)"

  if [[ ! -d "$dir_path" ]]; then
    log "Creating ${dir_label} base directory: $dir_path"
    mkdir -p "$dir_path"
  fi

  owner_uid="$(stat -c '%u' "$dir_path" 2>/dev/null || echo "")"
  owner_gid="$(stat -c '%g' "$dir_path" 2>/dev/null || echo "")"

  if [[ -z "$owner_uid" || -z "$owner_gid" ]]; then
    err "Unable to determine ownership for directory: $dir_path"
    return 1
  fi

  if [[ "$owner_uid" != "$uid" || "$owner_gid" != "$gid" ]]; then
    log "Directory ownership mismatch for $dir_path (found ${owner_uid}:${owner_gid}, expected ${uid}:${gid}). Fixing..."

    if chown -R "${uid}:${gid}" "$dir_path" 2>/dev/null; then
      log "Ownership updated for: $dir_path"
    elif command -v docker >/dev/null 2>&1; then
      log "Direct chown failed; retrying with docker as root for: $dir_path"
      docker run --rm -u root \
        -v "${dir_path}:/data" \
        alpine:3.22 sh -c "chown -R ${uid}:${gid} /data"
      log "Ownership updated via docker for: $dir_path"
    else
      err "Failed to change ownership for $dir_path and docker is not available for root fallback."
      return 1
    fi
  fi
}

ensure_ephemeral_container_absent() {
  local container_name="$1"
  local max_attempts=5
  local attempt

  for attempt in $(seq 1 "$max_attempts"); do
    if ! docker container inspect "$container_name" >/dev/null 2>&1; then
      return 0
    fi

    warn "Found existing container '${container_name}'. Removing (attempt ${attempt}/${max_attempts})..."
    if ! docker rm -f "$container_name" >/dev/null 2>&1; then
      warn "Failed to remove '${container_name}' on attempt ${attempt}."
    fi

    if ! docker container inspect "$container_name" >/dev/null 2>&1; then
      return 0
    fi

    sleep 1
  done

  err "Container '${container_name}' is still present after ${max_attempts} attempts."
  return 1
}

# The ephemeral model-download container runs as root, so files/dirs it creates
# under the host-mounted staging path need ownership fixed back to the current
# user before this script can move/delete them.
fix_staging_ownership() {
  local path="$1"
  local chown_flags="$2"
  local chmod_flags="$3"

  docker run --rm -u root \
    -v "${path}:/data" \
    alpine:3.22 sh -c "chown ${chown_flags} $(id -u):$(id -g) /data && chmod ${chmod_flags} /data"
}

# Sets HUB/PLUGINS/EXTRA_ARGS for VLM/LLM model types. Pre-converted OpenVINO
# models are fetched as-is from Hugging Face (no local OpenVINO conversion),
# while base models go through the openvino hub/plugin conversion pipeline.
configure_vlm_llm_args() {
  local model_type="$1"

  if [[ "${IS_PRECONVERTED_OPENVINO_MODEL}" == true ]]; then
    HUB="huggingface"
    PLUGINS="huggingface"
    EXTRA_ARGS=(--type "${model_type}")
  else
    HUB="openvino"
    PLUGINS="huggingface,openvino"
    EXTRA_ARGS=(--type "${model_type}" --is-ovms)
  fi
}

usage() {
  cat <<EOF
Usage:
  $(basename "$0") --model "<model_name>" [options]

Required:
  --model <model_name>            Model identifier. Supports two forms for vlm/llm:
                                     - Base model, e.g. "OpenGVLab/InternVL2-1B" (converted to
                                       OpenVINO IR locally using --weight-format/--device)
                                     - Pre-converted OpenVINO model, e.g.
                                       "OpenVINO/InternVL2-1B-int8-ov" (name matches
                                       "OpenVINO/*-ov"; downloaded as-is, no conversion)
                                   For vision, e.g. "yolov8s"

Optional:
  --type <vlm|vision|llm>          Model type (default: ${MODEL_TYPE})
  --weight-format <int4|int8|fp16> Quantization for VLM/LLM OpenVINO conversion (default: ${PRECISION}).
                                   Ignored for pre-converted OpenVINO models ("OpenVINO/*-ov");
                                   their precision is fixed by the model name.
  --device <CPU|GPU|NPU>      Target device(s) for VLM/LLM OpenVINO conversion (default: ${DEVICE})
  -h, --help                       Show this help

Examples:
  ./model_download_scripts/download_models.sh --model OpenGVLab/InternVL2-1B --type vlm --weight-format int8
  ./model_download_scripts/download_models.sh --model OpenVINO/InternVL2-1B-int8-ov --type vlm --device GPU
  ./model_download_scripts/download_models.sh --model microsoft/Phi-3.5-mini-instruct --type llm --weight-format int8
  ./model_download_scripts/download_models.sh --model OpenVINO/Phi-3.5-mini-instruct-int8-ov --type llm --device GPU
  ./model_download_scripts/download_models.sh --model yolov8s --type vision
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --model)              MODEL="${2:-}"; shift 2 ;;
    --model=*)            MODEL="${1#*=}"; shift ;;
    --device)             DEVICE="${2:-}"; shift 2 ;;
    --device=*)           DEVICE="${1#*=}"; shift ;;
    --type)               MODEL_TYPE="${2:-}"; shift 2 ;;
    --weight-format)      PRECISION="${2:-}"; shift 2 ;;
    -h|--help)            usage; exit 0 ;;
    *) err "Unknown option: $1"; usage; exit 1 ;;
  esac
done

if [[ -z "${MODEL}" ]]; then
  err "--model is required."
  usage
  exit 1
fi

# Pre-converted OpenVINO models from Hugging Face should follow:
# OpenVINO/<model-name>-ov
if [[ "${MODEL}" == OpenVINO/*-ov ]]; then
  IS_PRECONVERTED_OPENVINO_MODEL=true
fi

if [[ "${IS_PRECONVERTED_OPENVINO_MODEL}" == false && "${PRECISION}" != "int4" && "${PRECISION}" != "int8" && "${PRECISION}" != "fp16" ]]; then
  err "Invalid precision: ${PRECISION}. Allowed values are int4, int8, fp16."
  exit 1
fi

if ! command -v curl >/dev/null 2>&1; then
  err "Required command not found: curl"
  exit 1
fi

declare -a DEVICE_LIST=()
IFS=',' read -r -a RAW_DEVICE_LIST <<< "${DEVICE}"
for raw_device in "${RAW_DEVICE_LIST[@]}"; do
  device="$(echo "${raw_device}" | tr -d '[:space:]' | tr '[:lower:]' '[:upper:]')"
  [[ -z "${device}" ]] && continue
  case "${device}" in
    CPU|GPU|NPU) DEVICE_LIST+=("${device}") ;;
    *)
      err "Invalid device: ${device}. Allowed values are CPU, GPU, NPU (comma-separated for multiple)."
      exit 1
      ;;
  esac
done

if [[ ${#DEVICE_LIST[@]} -eq 0 ]]; then
  err "At least one valid --device value is required."
  exit 1
fi

case "${MODEL_TYPE}" in
  vlm)
    configure_vlm_llm_args vlm
    FINAL_DIR="${DEFAULT_MODEL_PATH}"
    ensure_model_base_dir_for_current_user "$FINAL_DIR" "VLM"
    ;;
  llm)
    configure_vlm_llm_args llm
    FINAL_DIR="${LLM_MODEL_PATH}"
    ensure_model_base_dir_for_current_user "$FINAL_DIR" "LLM"
    ;;
  vision)
    HUB="ultralytics"
    PLUGINS="ultralytics"
    EXTRA_ARGS=(--type vision)
    FINAL_DIR="${DETECTION_MODEL_PATH}"
    ensure_model_base_dir_for_current_user "$FINAL_DIR" "Vision"
    ;;
  *)
    err "Unknown model type: ${MODEL_TYPE}. Use vlm, vision, or llm."
    exit 1
    ;;
esac

mkdir -p "${MODEL_DOWNLOAD_PATH}"

if [[ "${MODEL_TYPE}" == "vision" ]]; then
  DEVICE_LIST=("CPU")
fi

log "Downloading ${MODEL_TYPE} model '${MODEL}' with the ephemeral model-download container."
log "Models will be stored under: ${FINAL_DIR}"

EPHEMERAL_SCRIPT=$(curl -fsSL "${EPHEMERAL_SCRIPT_URL}") || {
  err "Failed to download ephemeral script from: ${EPHEMERAL_SCRIPT_URL}"
  err "Please verify the URL is correct and accessible."
  exit 1
}

EPHEMERAL_SCRIPT_FILE="$(mktemp -t lvc-get-model-XXXXXX.sh)"

# Set to the final target dir only while its old contents have been wiped but
# the new ones haven't finished moving in; cleared once the relocation completes.
IN_PROGRESS_TARGET_DIR=""

cleanup_on_exit() {
  local exit_code=$?
  rm -f "${EPHEMERAL_SCRIPT_FILE}"
  # On error/interrupt, remove the staging dir so a partial download isn't left behind.
  if [[ ${exit_code} -ne 0 ]]; then
    warn "Download interrupted or failed; cleaning up staging directory: ${MODEL_DOWNLOAD_PATH}"
    rm -rf "${MODEL_DOWNLOAD_PATH}"
    if [[ -n "${IN_PROGRESS_TARGET_DIR}" ]]; then
      warn "Removing partially-relocated model directory: ${IN_PROGRESS_TARGET_DIR}"
      rm -rf "${IN_PROGRESS_TARGET_DIR}"
    fi
  fi
}

# INT/TERM need their own handler: $? at signal time doesn't reflect the
# interruption, and a trap without an explicit exit would let the script
# resume instead of actually stopping on Ctrl-C.
handle_interrupt() {
  local sig="$1"
  trap - EXIT INT TERM
  warn "Received ${sig}; aborting and cleaning up staging directory: ${MODEL_DOWNLOAD_PATH}"
  rm -f "${EPHEMERAL_SCRIPT_FILE}"
  rm -rf "${MODEL_DOWNLOAD_PATH}"
  if [[ -n "${IN_PROGRESS_TARGET_DIR}" ]]; then
    warn "Removing partially-relocated model directory: ${IN_PROGRESS_TARGET_DIR}"
    rm -rf "${IN_PROGRESS_TARGET_DIR}"
  fi
  exit 130
}

trap cleanup_on_exit EXIT
trap 'handle_interrupt INT' INT
trap 'handle_interrupt TERM' TERM
printf '%s\n' "${EPHEMERAL_SCRIPT}" > "${EPHEMERAL_SCRIPT_FILE}"
chmod +x "${EPHEMERAL_SCRIPT_FILE}"

# Use ovms_model as the staging download path
DOWNLOAD_ARGS=(
  --model-name "${MODEL}"
  --hub "${HUB}"
  --plugins "${PLUGINS}"
  --model-path "${ROOT}"
  --download-path "ovms_model"
  --image-tag "${IMAGE_TAG}"
  --ovms-release-tag "${OVMS_RELEASE_TAG}"
)

for DEVICE in "${DEVICE_LIST[@]}"; do
  mkdir -p "${MODEL_DOWNLOAD_PATH}"

  ensure_ephemeral_container_absent "${EPHEMERAL_CONTAINER_NAME}"

  RUN_EXTRA_ARGS=("${EXTRA_ARGS[@]}")
  if [[ "${MODEL_TYPE}" == "vlm" || "${MODEL_TYPE}" == "llm" ]]; then
    if [[ "${IS_PRECONVERTED_OPENVINO_MODEL}" == false ]]; then
      RUN_PRECISION="${PRECISION}"
      if [[ "${DEVICE}" == "NPU" && "${RUN_PRECISION}" != "int4" ]]; then
        warn "Device NPU only supports int4 today; overriding requested precision '${RUN_PRECISION}' to 'int4'."
        RUN_PRECISION="int4"
      fi
      RUN_EXTRA_ARGS+=(--precision "${RUN_PRECISION}")
      log "Processing device ${DEVICE} with precision ${RUN_PRECISION} for model '${MODEL}'."
    else
      log "Processing pre-converted OpenVINO model '${MODEL}' for device ${DEVICE} (ignoring --weight-format)."
    fi
    RUN_EXTRA_ARGS+=(--device "${DEVICE}")
  fi

  bash "${EPHEMERAL_SCRIPT_FILE}" \
    "${DOWNLOAD_ARGS[@]}" \
    "${RUN_EXTRA_ARGS[@]}"

  # ----------- Flatten directory -----------
  # The ephemeral container runs as root, so fix ownership before moving files.
  log "Flattening model directory..."

  # Fix ownership of the staging directory (container creates files as root)
  PARENT_DIR="$(dirname "$MODEL_DOWNLOAD_PATH")"
  fix_staging_ownership "${PARENT_DIR}" "" "a+rwx"
  fix_staging_ownership "${MODEL_DOWNLOAD_PATH}" "-R" "-R a+rwX"

  if [[ "${MODEL_TYPE}" == "vlm" || "${MODEL_TYPE}" == "llm" ]]; then
    # Find model files inside nested download structure.
    DEVICE_LOWER="$(echo "${DEVICE}" | tr '[:upper:]' '[:lower:]')"
    if [[ "${IS_PRECONVERTED_OPENVINO_MODEL}" == true ]]; then
      # Pre-converted huggingface downloads may not be device-bucketed and
      # usually materialize under ovms_model/huggingface/<org>_<model>.
      NESTED_DIR="${MODEL_DOWNLOAD_PATH}/huggingface"
    else
      PRECISION_LOWER="$(echo "${RUN_PRECISION}" | tr '[:upper:]' '[:lower:]')"
      NESTED_DIR="${MODEL_DOWNLOAD_PATH}/openvino_models/${DEVICE_LOWER}/${PRECISION_LOWER}"
    fi

    MODEL_BASENAME="${MODEL##*/}"
    MODEL_NORMALIZED="${MODEL//\//_}"
    MODEL_SRC=""

    # Download layouts vary by hub/plugin/image version, so try progressively
    # broader lookups: exact nested path, then a search under the nested dir,
    # then a full search under the staging root as a last resort.
    if [[ -d "${NESTED_DIR}/${MODEL}" ]]; then
      MODEL_SRC="${NESTED_DIR}/${MODEL}"
    elif [[ -d "${NESTED_DIR}/${MODEL_BASENAME}" ]]; then
      MODEL_SRC="${NESTED_DIR}/${MODEL_BASENAME}"
    elif [[ -d "${NESTED_DIR}/${MODEL_NORMALIZED}" ]]; then
      MODEL_SRC="${NESTED_DIR}/${MODEL_NORMALIZED}"
    fi

    if [[ -z "${MODEL_SRC}" && -d "${NESTED_DIR}" ]]; then
      # Some flows place files one level deeper; search from expected nested base first.
      MODEL_SRC="$(find "${NESTED_DIR}" -mindepth 1 -maxdepth 6 -type d \( -path "*/${MODEL}" -o -name "${MODEL_BASENAME}" -o -name "${MODEL_NORMALIZED}" \) 2>/dev/null | head -n 1 || true)"
    fi

    if [[ -z "${MODEL_SRC}" ]]; then
      # Fallback for pre-converted downloads whose layout can vary by plugin/image version.
      MODEL_SRC="$(find "${MODEL_DOWNLOAD_PATH}" -mindepth 1 -maxdepth 10 -type d \( -path "*/${MODEL}" -o -name "${MODEL_BASENAME}" -o -name "${MODEL_NORMALIZED}" \) 2>/dev/null | head -n 1 || true)"
    fi

    if [[ "${MODEL_TYPE}" == "vlm" ]]; then
      TARGET_DIR="${FINAL_DIR}/${DEVICE_LOWER}/${MODEL_BASENAME}"
    elif [[ "${MODEL_TYPE}" == "llm" ]]; then
      # For LLMs, keep provider/model grouped by device.
      # Example: llm_models/gpu/microsoft/Phi-3.5-mini-instruct
      TARGET_DIR="${FINAL_DIR}/${DEVICE_LOWER}/${MODEL}"
    fi

    if [[ -n "${MODEL_SRC}" && -d "${MODEL_SRC}" ]]; then
      IN_PROGRESS_TARGET_DIR="${TARGET_DIR}"
      # Re-running the script leaves stale files (including dotfiles) from a prior download; wipe the whole dir so mv doesn't fail.
      rm -rf "${TARGET_DIR:?}"
      mkdir -p "${TARGET_DIR}"
      shopt -s dotglob nullglob
      MODEL_FILES=("${MODEL_SRC}"/*)
      shopt -u dotglob nullglob

      if [[ ${#MODEL_FILES[@]} -eq 0 ]]; then
        err "Model source directory is empty: ${MODEL_SRC}"
        exit 1
      fi

      mv "${MODEL_FILES[@]}" "${TARGET_DIR}"/
      IN_PROGRESS_TARGET_DIR=""
      log "Relocated model to: ${TARGET_DIR}"
    else
      err "Could not find model files in nested structure at: ${NESTED_DIR}"
      err "Listing staging directory contents:"
      find "${MODEL_DOWNLOAD_PATH}" -type d | head -20
      exit 1
    fi

  elif [[ "${MODEL_TYPE}" == "vision" ]]; then
    MODEL_BASENAME="${MODEL##*/}"
    TARGET_DIR="${FINAL_DIR}/${MODEL_BASENAME}"
    IN_PROGRESS_TARGET_DIR="${TARGET_DIR}"
    # Re-running the script leaves a stale public/ dir from a prior download; wipe the whole dir so mv doesn't fail.
    rm -rf "${TARGET_DIR:?}"
    mkdir -p "${TARGET_DIR}"
    # Vision models may be nested under ultralytics/public/<model>.
    # Flatten to: ov_detection_models/<model>/public/<model>
    if [[ -d "${MODEL_DOWNLOAD_PATH}/ultralytics/public" ]]; then
      mv "${MODEL_DOWNLOAD_PATH}/ultralytics/public" "${TARGET_DIR}"/
    elif [[ -d "${MODEL_DOWNLOAD_PATH}/public" ]]; then
      mv "${MODEL_DOWNLOAD_PATH}/public" "${TARGET_DIR}"/
    else
      err "Could not find vision model files under ${MODEL_DOWNLOAD_PATH}/ultralytics/public or ${MODEL_DOWNLOAD_PATH}/public"
      exit 1
    fi
    IN_PROGRESS_TARGET_DIR=""
    log "Relocated model to: ${TARGET_DIR}"
  fi

done

# Clean up staging directory
rm -rf "${MODEL_DOWNLOAD_PATH}"
log "Completed model download. Check ${FINAL_DIR} for the generated model files."
