# Memory Usage

This document characterizes the memory consumption of the Smart Tolling application when inference
is executed on the CPU, GPU, and NPU in a single run.

Memory usage was evaluated in a single 1-hour run. System and container memory were sampled every 2 seconds using `top` and
`docker stats`. Device-level memory was sampled with `qmassa` for the GPU and
`npu-monitor-tool` for the NPU.

## Test Configuration

| Item | Value |
|---|---|
| Platform | PTL 358H |
| System memory | 64 GB RAM |
| Swap | Disabled (0 B) |
| Inference devices | CPU, GPU, NPU (used together in a single run) |

### Measurement Methodology

- **System memory** is the `used` memory reported by `top`, expressed in GB.
- **Container and device memory** are expressed in MB.
- **Difference** is the peak value minus the value at the start of the run, calculated from
  unrounded measurements.
- **Swap** was disabled for the run; therefore, no swap was used.

## System and Container Memory

System memory:

![System memory](./_assets/memory-usage/top_memory.png)

Container memory (Docker stats):

![Container memory](./_assets/memory-usage/docker_memory.png)

### Observations

- System memory increased from 9.02 GB at the start of the run to a peak of 18.32 GB, an
  increase of 9.30 GB.
- The SceneScape `web` container is the largest consumer. Its memory increased by 5147.6 MB, from
  65.5 MB to a peak of 5213.2 MB.
- The SceneScape `analytics` (+2320.0 MB) and `scene` (+1851.8 MB) containers, together with
  `dlstreamer-pipeline-server` (+1566.3 MB), show the next largest increases.
- All other containers increased by less than 170 MB.

### Container Memory (MB)

| Container | Start | Peak | Difference (Peak − Start) |
|---|---|---|---|
| web | 65.5 | 5213.2 | +5147.6 |
| analytics | 36.2 | 2356.2 | +2320.0 |
| scene | 41.6 | 1893.4 | +1851.8 |
| dlstreamer-pipeline-server | 52.7 | 1618.9 | +1566.3 |
| metrics-manager | 18.6 | 184.3 | +165.7 |
| node-red | 71.7 | 194.9 | +123.2 |
| grafana | 22.4 | 115.6 | +93.2 |
| influxdb2 | 52.5 | 88.0 | +35.5 |
| prometheus | 32.9 | 48.1 | +15.3 |
| pgserver | 26.2 | 38.4 | +12.3 |

## CPU

CPU telemetry (Grafana):

![CPU performance](./_assets/memory-usage/cpu_performance.png)

## GPU

The integrated GPU has no dedicated video memory (VRAM) and uses system memory, which `qmassa`
reports as shared memory (SMEM).

GPU memory (`qmassa`, SMEM):

![GPU memory](./_assets/memory-usage/gpu_device_memory.png)

GPU telemetry (Grafana):

![GPU performance](./_assets/memory-usage/gpu_performance.png)

### Observations

- GPU memory (SMEM) increased from 541.6 MB to a peak of 1781.1 MB (+1239.5 MB). Because SMEM is
  part of system memory, this increase is already reflected in the system-level figures.

## NPU

NPU memory (`npu-monitor-tool`):

![NPU memory](./_assets/memory-usage/npu_device_memory.png)

NPU telemetry (Grafana):

![NPU performance](./_assets/memory-usage/npu_performance.png)

### Observations

- NPU memory increased from 65.5 MB to a peak of 101.9 MB (+36.3 MB).
