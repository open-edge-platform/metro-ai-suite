# Memory Usage

This document characterizes the memory consumption of the Smart Corridor application, deployed
with SceneScape, during a single long-running session with the CPU, GPU, and NPU monitored
together.

Memory usage was evaluated in a single 1-hour run. System and container memory were sampled using `top` and
`docker stats`, and device-level memory was collected with `qmassa` for the GPU and
`npu-monitor-tool` for the NPU.

## Test Configuration

| Item | Value |
|---|---|
| Platform | PTL 358H |
| System memory | 64 GB RAM |
| Swap | Disabled (0 B) |
| Run duration | ~1 hour |
| Monitored devices | CPU, GPU, NPU |

### Measurement Methodology

- **System memory** is the `used` memory reported by `top`.
- **Container and device memory** are expressed in MB, as plotted in the graphs. Values are
  read from the graphs and are approximate.
- **Swap** was disabled; therefore, no swap was used.

## System Memory

System memory (`top`):

![System memory](./_assets/memory-usage/top_memory.png)

### Observations

- Used memory rose from about 9.5 GB at the start of the run to about 15 GB within the first
  5 minutes, then remained stable, with a peak of 15,639 MB.
- Buffer/cache memory stayed between about 42 GB and 43 GB and grew only slightly during the
  run.
- No sustained growth in used memory was observed over the hour.

## Container Memory

Container memory (Docker stats):

![Container memory](./_assets/memory-usage/docker_memory.png)

### Observations

- Total container memory rose to about 10 GB within the first 2 minutes and then increased
  slowly, reaching a peak of 11,015 MB. Brief dips in the total reflect momentary sampling
  gaps rather than memory release.
- `dlstreamer-pipeline-server` is by far the largest consumer. It reached about 3.6 GB within
  the first minutes and grew slowly to a peak of 3,749 MB.
- SceneScape `web` (595 MB peak), `scene` (293 MB), and `analytics` (217 MB) are the next
  largest, together with `node-red` (250 MB) and `metrics-manager` (182 MB).

### Container Peak Memory (MB)

| Container | Peak |
|---|---|
| dlstreamer-pipeline-server | 3749 |
| web | 595 |
| scene | 293 |
| node-red | 250 |
| analytics | 217 |
| metrics-manager | 182 |
| grafana | 111 |
| influxdb2 | 93 |
| vdms | 80 |
| prometheus | 48 |
| pgserver | 40 |
| broker | 30 |
| scene-uploader | 19 |
| nginx-reverse-proxy | 6 |
| ntpserver | 3 |
| ca-server | 0 |

## CPU

CPU telemetry (Grafana):

![CPU performance](./_assets/memory-usage/cpu_performance.png)

### Observations

- CPU utilization stayed mostly between 10% and 40%, and system RAM usage remained flat at
  about 25% for the duration of the run.

## GPU

The integrated GPU has no dedicated video memory (VRAM) and uses system memory, which `qmassa`
reports as shared memory (SMEM).

GPU memory (`qmassa`, SMEM):

![GPU memory](./_assets/memory-usage/qmassa_memory.png)

GPU telemetry (Grafana):

![GPU performance](./_assets/memory-usage/gpu_performance.png)

### Observations

- GPU memory (SMEM) increased from about 500 MB to about 1.26 GB within the first minute and
  stayed near 1.3 GB for the rest of the run, with a peak of 1,354 MB.
- Because SMEM is part of system memory, this usage is already included in the system-level
  figures.

## NPU

NPU memory (`npu-monitor-tool`):

![NPU memory](./_assets/memory-usage/npu_memory.png)

NPU telemetry (Grafana):

![NPU performance](./_assets/memory-usage/npu_performance.png)

### Observations

- NPU memory increased from about 65 MB to a peak of 114 MB within the first 20 seconds and
  remained constant for the rest of the run.
