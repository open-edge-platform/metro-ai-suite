# Memory Usage

This document characterizes the memory consumption of the Loitering Detection application when
inference is executed on the CPU, GPU, or NPU.

Each device was evaluated in a single run. System and container memory were sampled every
2 seconds using `top` and `docker stats`, and device-level memory was collected with `qmassa` for
the GPU and `npu-monitor-tool` for the NPU.

## Test Configuration

| Item | Value |
|---|---|
| Platform | PTL 358H |
| System memory | 64 GB RAM |
| Swap | Disabled (0 B) |
| Inference devices | CPU, GPU, NPU (one run per device) |

### Measurement Methodology

- **System memory** is the `used` memory reported by `top`, expressed in GB.
- **Container and device memory** are expressed in MB.
- **Difference** is the peak value minus the value at the start of the run, calculated from
  unrounded measurements.
- **Swap** was disabled for all runs; therefore, no swap was used.

## CPU

This section presents the memory consumption observed during a single run with inference executed
on the CPU, covering system-level and per-container memory.

System memory:

![CPU system memory](../_assets/memory-usage/cpu_top_memory.png)

Container memory (Docker stats):

![CPU container memory](../_assets/memory-usage/cpu_docker_memory.png)

### Observations

- System memory increased from 9.28 GB at the start of the run to a peak of 10.77 GB, an
  increase of 1.48 GB.
- `dlstreamer-pipeline-server` is the largest consumer. Its memory increased by 713.5 MB, from
  102.1 MB to a peak of 815.6 MB, accounting for nearly half of the system-level increase.
- `metrics-manager` (+155.0 MB) and `grafana` (+88.0 MB) show the next largest increases. All
  other containers increased by less than 35 MB.

### Container Memory (MB)

| Container | Start | Peak | Difference (Peak − Start) |
|---|---|---|---|
| dlstreamer-pipeline-server | 102.1 | 815.6 | +713.5 |
| metrics-manager | 18.4 | 173.4 | +155.0 |
| grafana | 15.1 | 103.1 | +88.0 |
| prometheus | 30.0 | 46.4 | +16.4 |
| mediamtx-server | 4.2 | 36.0 | +31.8 |
| otel-collector | 27.3 | 32.2 | +4.9 |
| coturn | 13.4 | 15.4 | +2.0 |
| mqtt-table-flattener | 11.5 | 14.1 | +2.6 |
| nginx-reverse-proxy | 3.9 | 7.4 | +3.5 |
| broker | 1.9 | 5.2 | +3.3 |

## GPU

This section presents the memory consumption observed during a single run with inference executed
on the integrated GPU, covering system-level, per-container, and GPU memory. The integrated GPU
has no dedicated video memory (VRAM) and uses system memory, which `qmassa` reports as shared
memory (SMEM).

System memory:

![GPU system memory](../_assets/memory-usage/gpu_top_memory.png)

Container memory (Docker stats):

![GPU container memory](../_assets/memory-usage/gpu_docker_memory.png)

GPU memory (`qmassa`, SMEM):

![GPU memory](../_assets/memory-usage/gpu_device_memory.png)

### Observations

- System memory increased from 7.78 GB at the start of the run to a peak of 8.72 GB, an
  increase of 0.95 GB.
- GPU memory (SMEM) increased from 538.9 MB to a peak of 1,067.4 MB (+528.5 MB). Because SMEM is
  part of system memory, this increase is already reflected in the system-level figures.
- `dlstreamer-pipeline-server` is the largest container. Its memory increased by 336.6 MB, from
  102.5 MB to a peak of 439.1 MB.
- `metrics-manager` (+153.1 MB) and `grafana` (+87.2 MB) show the next largest increases.

### Container Memory (MB)

| Container | Start | Peak | Difference (Peak − Start) |
|---|---|---|---|
| dlstreamer-pipeline-server | 102.5 | 439.1 | +336.6 |
| metrics-manager | 18.4 | 171.5 | +153.1 |
| grafana | 12.0 | 99.2 | +87.2 |
| prometheus | 34.7 | 45.0 | +10.3 |
| mediamtx-server | 4.3 | 34.0 | +29.7 |
| otel-collector | 27.1 | 32.8 | +5.7 |
| coturn | 11.2 | 15.2 | +4.0 |
| mqtt-table-flattener | 11.0 | 13.6 | +2.6 |
| nginx-reverse-proxy | 3.7 | 6.7 | +3.0 |
| broker | 1.4 | 5.1 | +3.7 |

## NPU

This section presents the memory consumption observed during a single run with inference executed
on the NPU, covering system-level, per-container, and NPU memory.

System memory:

![NPU system memory](../_assets/memory-usage/npu_top_memory.png)

Container memory (Docker stats):

![NPU container memory](../_assets/memory-usage/npu_docker_memory.png)

NPU memory (`npu-monitor-tool`):

![NPU memory](../_assets/memory-usage/npu_device_memory.png)

### Observations

- System memory increased from 7.83 GB at the start of the run to a peak of 8.70 GB, an
  increase of 0.87 GB.
- NPU memory increased from 65.5 MB to a peak of 105.4 MB (+39.9 MB).
- `dlstreamer-pipeline-server` is the largest container. Its memory increased by 247.1 MB, from
  102.5 MB to a peak of 349.6 MB, the smallest increase for this container across the three
  devices.
- `metrics-manager` (+152.1 MB) and `grafana` (+71.5 MB) show the next largest increases.

### Container Memory (MB)

| Container | Start | Peak | Difference (Peak − Start) |
|---|---|---|---|
| dlstreamer-pipeline-server | 102.5 | 349.6 | +247.1 |
| metrics-manager | 18.4 | 170.5 | +152.1 |
| grafana | 33.1 | 104.6 | +71.5 |
| prometheus | 16.5 | 42.7 | +26.2 |
| mediamtx-server | 4.2 | 32.3 | +28.1 |
| otel-collector | 26.6 | 33.0 | +6.4 |
| coturn | 14.1 | 14.8 | +0.7 |
| mqtt-table-flattener | 11.0 | 13.8 | +2.8 |
| nginx-reverse-proxy | 3.5 | 7.1 | +3.6 |
| broker | 1.4 | 5.3 | +3.9 |
