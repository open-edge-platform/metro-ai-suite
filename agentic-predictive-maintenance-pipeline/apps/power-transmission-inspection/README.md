# Power Transmission Inspection — Agentic Predictive Maintenance

This use case detects candidate defects on porcelain insulators of power transmission
lines and passes them to the agent pipeline (policy, analysis, evidence, ticketing).

> **Demonstration only:** the model is not validated for operational, engineering, or
> safety decisions. Predictions require qualified human review.

## Quick Start

Run all commands from `agentic-predictive-maintenance-pipeline/`.

1. Download the [model](https://huggingface.co/johyeongseob/apm-power-transmission-inspection) (about 109 MB). Its size and SHA-256 are checked before installation.

   ```bash
   python3 apps/power-transmission-inspection/download_model.py
   ```

2. Download the dataset ZIP file (about 141 MB) from
   [Mendeley Data](https://data.mendeley.com/datasets/5pwrd7gmw2/1) with **Download All**.

3. Convert the labels and build the sample video from the 22 test images:

   ```bash
   make .venv/.requirements-installed
   .venv/bin/python apps/power-transmission-inspection/prepare_data.py <path-to-dataset.zip>
   ```

4. Start the application, open `http://localhost:8080`, and click **Run Pipeline**:

   ```bash
   source ./setup.sh --use-case power-transmission-inspection
   ```

On CPU, the sample video gives 49 detections (20 `broken`, 21 `dirty-flashed`, 8 `missing-disc`),
3 policy violations, and a `SCHEDULE_MAINTENANCE` ticket.

### LLM Mode

This use case runs in fallback mode (rule-based, no LLM) by default. To use an LLM that is
already converted for OpenVINO Model Server, for example by another use case, set its path:

```bash
export LLM_MODEL_PATH=<path-to-converted-model>
LLM_MODE=llm source ./setup.sh --use-case power-transmission-inspection
```

LLM mode was tested on CPU with `microsoft/Phi-4-mini-instruct` (INT4). The analysis report counts
frames that contain a class, while the policy and evidence reports count detections.

The **Ask & Analyze** page requires LLM mode.

## Classes and Review Policy

| ID | Label | Meaning | Fallback action |
|---|---|---|---|
| 0 | `broken` | Candidate broken disc | `SCHEDULE_MAINTENANCE` |
| 1 | `dirty-flashed` | Candidate contamination or flashover mark | `MONITOR` |
| 2 | `missing-disc` | Candidate gap where a disc is lost | `SCHEDULE_MAINTENANCE` |

An action applies when the average confidence of a class is `0.5` or higher.
These are demonstration thresholds, not calibrated severity levels.

Notes on the dashboard:

- The `CRITICAL` badges mark items for review in fallback mode. They are not a risk assessment.
- Frame numbers assume 30 FPS, while the sample video has 2 FPS, so they increase in steps of 15.
- Boxes in **Camera Preview** can look shifted, because the overlay is stretched to the preview
  area while the sample video is square. The stored detections are not affected.

## Model

| Item | Value |
|---|---|
| Architecture | YOLOX-L, trained with Intel® Geti™ |
| Format | OpenVINO™ IR, 640x640 input |
| Test mAP@0.5 (reported by Geti) | 68% on 22 images |
| Detection threshold | `0.45`, chosen on the 27 validation images |

Results of this pipeline on the sample video (CPU, IoU 0.5):

| Label | Found | False detections |
|---|---|---|
| `broken` | 19 of 26 | 1 |
| `dirty-flashed` | 12 of 26 | 9 |
| `missing-disc` | 7 of 8 | 1 |

The test set is small, and more than half of the `dirty-flashed` marks are missed.
A frame without detections is not evidence of a healthy insulator.

`gvadetect` reads preprocessing, labels, and non-maximum suppression from the metadata
embedded in `model.xml`, so no model-proc file is needed. The GPU and NPU pipelines are
defined but not tested.

## Dataset and Model Attribution

**Dataset:** "Porcelain Disk type insulators (Classification and Detection task)" by
Shafi Jiskani, Mendeley Data, V1, 2026,
[doi:10.17632/5pwrd7gmw2.1](https://doi.org/10.17632/5pwrd7gmw2.1), licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Changes made by `prepare_data.py`:

- Polygons are replaced with their enclosing bounding boxes.
- The `Insulator` class, which covers the whole string, is dropped.
- `Shaded` is renamed to `missing-disc`, because inspected samples show a lost disc.
- Test images are resized and padded to build the sample video.

The dataset is not included in this repository. Its author does not endorse this project.

**Model:** [YOLOX](https://github.com/Megvii-BaseDetection/YOLOX), Copyright (c) 2021-2022
Megvii Inc., licensed under Apache-2.0. The weights were fine-tuned on the dataset above.

## Tests

```bash
python3 -m unittest discover -s apps/power-transmission-inspection/tests -v
```
