# Model Preparation

Live Video Captioning needs at least one Vision Language Model (VLM) in `ov_models/`. Object detection uses models in `ov_detection_models/`. Large Language Models (LLMs) are also supported and stored in `ov_llm_models/`.

The provided helper uses the ephemeral model-download container flow from the [Model Download project](https://docs.openedgeplatform.intel.com/dev/edge-ai-libraries/model-download/index.html) in Open Edge Platform. It starts a temporary container, downloads or converts the model, writes the files to this repository, and removes the container when finished. No separate model-download setup is required.

## Prerequisites

- Docker is installed and running.
- `curl` and `python3` are available on the host.
- The commands are run from the `live-video-captioning` directory.
- For gated Hugging Face models, set a token first:

  ```bash
  export HUGGINGFACEHUB_API_TOKEN=<your-huggingface-token>
  ```

## Pre-converted OpenVINO Models

Pre-converted OpenVINO models (names matching `OpenVINO/*-ov`) skip local conversion and download as-is. Browse available models by type:

- **VLM**: [Visual Language Models collection](https://huggingface.co/collections/OpenVINO/visual-language-models) on Hugging Face. For NPU, see the [VLMs for NPU collection](https://huggingface.co/collections/OpenVINO/vlms-optimized-for-npu) and look for models with the `-int4-cw` suffix.
- **LLM**: [Large Language Models collection](https://huggingface.co/collections/OpenVINO/llm) on Hugging Face. For NPU, see the [LLMs for NPU collection](https://huggingface.co/collections/OpenVINO/llms-optimized-for-npu) and look for models with the `-int4-cw` suffix.

## Usage

The helper script supports two ways to obtain a `vlm`/`llm` model:
- downloading a pre-converted OpenVINO model as-is,
- or downloading a base model and converting it locally.

**Pre-converted OpenVINO model** (name matches `OpenVINO/*-ov`, no conversion, `--weight-format` not needed):

```bash
./model_download_scripts/download_models.sh \
  --model <openvino-model-id-ending-in--ov> \
  --type <vlm|llm> \
  --device <CPU|GPU|NPU>
```

**Base model** (converted to OpenVINO IR locally):

```bash
./model_download_scripts/download_models.sh \
  --model <huggingface-model-id> \
  --type <vlm|vision|llm> \
  --weight-format <int4|int8|fp16> \
  --device <CPU|GPU|NPU>
```

**Parameters:**
- `--model`: Hugging Face model identifier. For `vlm`/`llm`, this can be either:
  - A base model (for example, `OpenGVLab/InternVL2-1B`), which is converted to OpenVINO IR locally using `--weight-format` and `--device`.
  - A pre-converted OpenVINO model whose name matches `OpenVINO/*-ov` (for example, `OpenVINO/InternVL2-1B-int8-ov`), which is downloaded as-is with no local conversion.
- `--type`: Model category. Use `vlm` for Vision Language Models, `vision` for object-detection models, `llm` for Large Language Models.
- `--weight-format`: Precision/quantization format for base model conversion. Supported values are `int4`, `int8`, and `fp16`. Ignored for pre-converted OpenVINO models (`OpenVINO/*-ov`), since their precision is fixed by the model name.
- `--device`: Target conversion device (for example, `CPU`, `GPU` or `NPU`, depending on host support).

**Weight format options:**

Supported weight formats are `int4`, `int8`, and `fp16`. The default is `int8`. This option only applies to base models; pre-converted OpenVINO models ignore it.

| Format | Memory use | Accuracy | When to use |
|--------|-----------|----------|-------------|
| `int4` | Lowest | Lower | Memory-constrained systems |
| `int8` | Medium | Good | Recommended default |
| `fp16` | Highest | Best | Maximum accuracy, more RAM required |

## Download a VLM model

You can use the following commands to run conversion for the desired target device. The corresponding models are generated under `ov_models/`.

### Pre-converted OpenVINO models (recommended)

Pre-converted OpenVINO models (names matching `OpenVINO/*-ov`) are downloaded as-is, so there is no `--weight-format` to set and no local conversion step:

```bash
./model_download_scripts/download_models.sh \
  --model OpenVINO/InternVL2-1B-int8-ov \
  --type vlm \
  --device CPU
```

> See [Pre-converted OpenVINO Models](#pre-converted-openvino-models) above for the list of available VLMs.

### Base models (local conversion)

For the models that does not have a pre-converted OpenVINO version available, you can provide the base model and convert it locally. This may highly depend on the OVMS release support. You may update/pin the `OVMS_RELEASE_TAG` in `.env` accordingly.

For example:

- For CPU:

    ```bash
    ./model_download_scripts/download_models.sh \
      --model OpenGVLab/InternVL2-1B \
      --type vlm \
      --weight-format int8 \
      --device CPU
    ```

- For GPU:

    ```bash
    ./model_download_scripts/download_models.sh \
      --model OpenGVLab/InternVL2-1B \
      --type vlm \
      --weight-format int8 \
      --device GPU
    ```

- For NPU, use `int4` quantization:

    ```bash
    # Before download running the command, make sure to pin the `OVMS_RELEASE_TAG` in `.env` to `v2025.4.1`
    ./model_download_scripts/download_models.sh \
      --model OpenGVLab/InternVL2-1B \
      --type vlm \
      --weight-format int4 \
      --device NPU
    ```

    > [!NOTE]
    > NPU currently requires `int4` quantization for VLM conversion. If you pass `--device NPU` with `int8` or `fp16`, the script automatically overrides it to `int4`.

You can also download and convert for multiple target devices in a single command by passing a comma-separated `--device` list:

```bash
./model_download_scripts/download_models.sh \
  --model OpenGVLab/InternVL2-1B \
  --type vlm \
  --weight-format int8 \
  --device CPU,GPU,NPU
```

Downloaded VLM models are stored under per-device directories in `ov_models/`.

Each VLM output directory is placed under its target device path so the UI can automatically associate models with the selected `VLM Device`:

| `--device` flag | Example Output Directory | VLM Device tag |
|---|---|---|
| `CPU` (or omitted) | `ov_models/cpu/InternVL2-1B` | `CPU` |
| `GPU` | `ov_models/gpu/InternVL2-1B` | `GPU` |
| `NPU` | `ov_models/npu/InternVL2-1B` | `NPU` |

### VLM Models Validated

The following VLM models are validated in Live Video Captioning.

| Model Name | CPU/GPU Path | NPU Path | Status |
| --- | --- | --- | --- |
| OpenGVLab/InternVL2-1B | Pre-converted artifacts available on OpenVINO HuggingFace | OVMS model conversion required | Supported |
| OpenGVLab/InternVL2-2B | Pre-converted artifacts available on OpenVINO HuggingFace | OVMS model conversion required | Supported |
| openbmb/MiniCPM-V-2_6  | Pre-converted artifacts available on OpenVINO HuggingFace | OVMS model conversion required | Supported |

> [!NOTE]
>
> - CPU/GPU deployments are generally more stable when pre-converted
>   artifacts are available.
> - NPU deployments require model conversion and are therefore sensitive
>   to OVMS/OpenVINO toolchain and Python package ecosystem changes.
> - Previously successful conversion workflows may require revalidation after dependency or OVMS updates.
> - `OVMS_RELEASE_TAG` in `.env` controls the OVMS image version used by the
>   model download/conversion flow and its dependencies packages installation.
>   Consult the official OpenVINO documentation for supported models and
>   their corresponding OVMS versions. Using a different tag can change the
>   bundled OpenVINO toolchain and may cause conversion failures.
> - If you want to use newer Hugging Face models, you may need a newer
>   OVMS/OpenVINO stack for conversion, which means updating `OVMS_RELEASE_TAG`.
> - Runtime compatibility also matters. Live Video Captioning runs models with
>   DL Streamer, so DL Streamer/OpenVINO must also support the converted model
>   at runtime. If you test newer stacks, you can try weekly images from
>   [Docker Hub](https://hub.docker.com/r/intel/dlstreamer/tags) by updating
>   [compose.yaml](https://github.com/open-edge-platform/metro-ai-suite/blob/main/live-video-analysis/live-video-captioning/compose.yaml)
>   Weekly images may include stability issues.
>   This guide is written for the current stable DL Streamer release and its
>   matching stable OpenVINO release.

## Optional: Download an Object-Detection Model

Download a YOLO model only if you plan to enable the object-detection pipeline:

```bash
./model_download_scripts/download_models.sh --model yolov8s --type vision
```

The model is prepared under `ov_detection_models/`.

Then enable detection in `.env`:

```bash
ENABLE_DETECTION_PIPELINE=true
```

## Optional: Download an LLM Model for RAG

Download an LLM model only if you plan to enable the RAG. Using a pre-converted OpenVINO model (no `--weight-format` needed):

```bash
./model_download_scripts/download_models.sh \
  --model OpenVINO/Phi-3.5-mini-instruct-int8-ov \
  --type llm \
  --device CPU
```

> See [Pre-converted OpenVINO Models](#pre-converted-openvino-models) above for the list of available LLMs.

Or a base model with local conversion:

```bash
./model_download_scripts/download_models.sh \
  --model microsoft/Phi-3.5-mini-instruct \
  --type llm \
  --device CPU \
  --weight-format int8
```

The model is prepared under `llm_models/`.

Then enable RAG in `.env`:

```bash
COMPOSE_PROFILES=rag
ENABLE_RAG=true
```

## Troubleshooting

- If Docker cannot pull `intel/model-download:<tag>`, check the `MODEL_DOWNLOAD_IMAGE_TAG` value in `.env` (defaults to `latest`; this is independent of the application image `TAG`).
- If a gated model fails with an authentication error, set `HUGGINGFACEHUB_API_TOKEN` and rerun the command.
- If a download process is interrupted or fails due to network issues, remove the `ovms_model` folder and the model-specific folder from the failed run (typically named after the model you specified in command depends on the model type: `ov_models/` for VLMs, `ov_detection_models/` for vision models and `llm_models/` for LLMs). Then rerun the command. The ephemeral model-download container is automatically cleaned up when the helper exits.
