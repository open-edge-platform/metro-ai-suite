# Memory Usage

This document characterizes the memory consumption of the Smart Parking application when inference
is executed on the CPU, GPU, or NPU. The application was evaluated in two deployment modes: the
default mode (without SceneScape) and with SceneScape. The results for the SceneScape deployment
are presented in [Smart Parking with SceneScape](#smart-parking-with-scenescape).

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
on the CPU, covering system-level and per-container memory together with CPU telemetry.

System memory:

![CPU system memory](../_assets/memory-usage/cpu_top_memory.png)

Container memory (Docker stats):

![CPU container memory](../_assets/memory-usage/cpu_docker_memory.png)

CPU telemetry (Grafana):

![CPU performance](../_assets/memory-usage/cpu_performance.png)

### Observations

- System memory increased from 8.05 GB at the start of the run to a peak of 11.45 GB, an
  increase of 3.40 GB.
- `dlstreamer-pipeline-server` is the largest consumer. Its memory increased by 710.6 MB, from
  41.7 MB to a peak of 752.3 MB.
- `node-red` (+206.6 MB), `metrics-manager` (+154.2 MB), and `grafana` (+82.7 MB) show the next
  largest increases. All other containers increased by less than 45 MB.

### Container Memory (MB)

| Container | Start | Peak | Difference (Peak − Start) |
|---|---|---|---|
| dlstreamer-pipeline-server | 41.7 | 752.3 | +710.6 |
| node-red | 67.4 | 274.0 | +206.6 |
| metrics-manager | 18.4 | 172.6 | +154.2 |
| grafana | 29.8 | 112.5 | +82.7 |
| mediamtx-server | 4.3 | 49.2 | +44.9 |
| prometheus | 33.9 | 40.5 | +6.5 |
| otel-collector | 27.5 | 33.5 | +6.0 |
| coturn | 11.3 | 16.1 | +4.8 |
| nginx-reverse-proxy | 3.3 | 7.0 | +3.7 |
| broker | 1.2 | 4.7 | +3.4 |

## GPU

This section presents the memory consumption observed during a single run with inference executed
on the integrated GPU, covering system-level, per-container, and GPU memory together with GPU
telemetry. The integrated GPU has no dedicated video memory (VRAM) and uses system memory, which
`qmassa` reports as shared memory (SMEM).

System memory:

![GPU system memory](../_assets/memory-usage/gpu_top_memory.png)

Container memory (Docker stats):

![GPU container memory](../_assets/memory-usage/gpu_docker_memory.png)

GPU memory (`qmassa`, SMEM):

![GPU memory](../_assets/memory-usage/gpu_device_memory.png)

GPU telemetry (Grafana):

![GPU performance](../_assets/memory-usage/gpu_performance.png)

### Observations

- System memory increased from 8.52 GB at the start of the run to a peak of 11.66 GB, an
  increase of 3.14 GB.
- GPU memory (SMEM) increased from 539.1 MB to a peak of 976.7 MB (+437.7 MB). Because SMEM is part
  of system memory, this increase is already reflected in the system-level figures.
- `dlstreamer-pipeline-server` is the largest container. Its memory increased by 771.7 MB, from
  38.3 MB to a peak of 810.0 MB.
- `node-red` (+206.1 MB), `metrics-manager` (+154.5 MB), and `grafana` (+78.6 MB) show the next
  largest increases.

### Container Memory (MB)

| Container | Start | Peak | Difference (Peak − Start) |
|---|---|---|---|
| dlstreamer-pipeline-server | 38.3 | 810.0 | +771.7 |
| node-red | 17.0 | 223.1 | +206.1 |
| metrics-manager | 18.4 | 172.9 | +154.5 |
| grafana | 29.9 | 108.5 | +78.6 |
| mediamtx-server | 4.3 | 34.0 | +29.8 |
| coturn | 4.9 | 15.4 | +10.5 |
| prometheus | 30.2 | 37.9 | +7.7 |
| otel-collector | 28.0 | 32.8 | +4.8 |
| nginx-reverse-proxy | 3.6 | 7.6 | +4.0 |
| broker | 1.2 | 4.8 | +3.6 |

## NPU

This section presents the memory consumption observed during a single run with inference executed
on the NPU, covering system-level, per-container, and NPU memory together with NPU telemetry.

System memory:

![NPU system memory](../_assets/memory-usage/npu_top_memory.png)

Container memory (Docker stats):

![NPU container memory](../_assets/memory-usage/npu_docker_memory.png)

NPU memory (`npu-monitor-tool`):

![NPU memory](../_assets/memory-usage/npu_device_memory.png)

NPU telemetry (Grafana):

![NPU performance](../_assets/memory-usage/npu_performance.png)

### Observations

- System memory increased from 10.26 GB at the start of the run to a peak of 11.39 GB, an
  increase of 1.14 GB.
- NPU memory increased from 65.5 MB to a peak of 121.9 MB (+56.3 MB).
- `dlstreamer-pipeline-server` is the largest container. Its memory increased by 488.9 MB, from
  14.6 MB to a peak of 503.5 MB, the smallest increase for this container across the three
  devices.
- `node-red` (+168.8 MB), `metrics-manager` (+155.8 MB), and `grafana` (+75.3 MB) show the next
  largest increases.

### Container Memory (MB)

| Container | Start | Peak | Difference (Peak − Start) |
|---|---|---|---|
| dlstreamer-pipeline-server | 14.6 | 503.5 | +488.9 |
| node-red | 46.9 | 215.7 | +168.8 |
| metrics-manager | 18.9 | 174.7 | +155.8 |
| grafana | 30.0 | 105.3 | +75.3 |
| mediamtx-server | 4.3 | 36.5 | +32.2 |
| coturn | 4.6 | 16.5 | +11.9 |
| prometheus | 36.4 | 41.2 | +4.8 |
| otel-collector | 27.2 | 31.8 | +4.5 |
| nginx-reverse-proxy | 3.2 | 7.4 | +4.3 |
| broker | 1.6 | 4.9 | +3.3 |

## Smart Parking with SceneScape

This section presents the memory consumption of the Smart Parking application deployed with
SceneScape, with a single run per inference device. SceneScape introduces the `web`, `scene`,
`analytics`, `influxdb2`, and `pgserver` containers. The test configuration and measurement
methodology are the same as described in [Test Configuration](#test-configuration).

### CPU

System memory:

![SceneScape CPU system memory](../_assets/memory-usage/ss_cpu_top_memory.png)

Container memory (Docker stats):

![SceneScape CPU container memory](../_assets/memory-usage/ss_cpu_docker_memory.png)

#### Observations

- System memory increased from 10.35 GB at the start of the run to a peak of 12.65 GB, an
  increase of 2.30 GB.
- `dlstreamer-pipeline-server` is the largest consumer. Its memory increased by 671.4 MB, from
  94.6 MB to a peak of 766.0 MB.
- The SceneScape `web` (+422.6 MB), `scene` (+168.9 MB), and `analytics` (+149.6 MB) containers,
  together with `metrics-manager` (+166.8 MB), show the next largest increases.

#### Container Memory (MB)

| Container | Start | Peak | Difference (Peak − Start) |
|---|---|---|---|
| dlstreamer-pipeline-server | 94.6 | 766.0 | +671.4 |
| web | 66.5 | 489.1 | +422.6 |
| scene | 41.0 | 209.9 | +168.9 |
| metrics-manager | 8.8 | 175.6 | +166.8 |
| analytics | 35.1 | 184.7 | +149.6 |
| grafana | 43.9 | 84.4 | +40.5 |
| mediamtx-server | 4.2 | 38.4 | +34.2 |
| pgserver | 6.8 | 39.4 | +32.6 |
| influxdb2 | 41.3 | 58.0 | +16.7 |
| coturn | 4.5 | 15.2 | +10.7 |

### GPU

The integrated GPU has no dedicated video memory (VRAM) and uses system memory, which `qmassa`
reports as shared memory (SMEM).

System memory:

![SceneScape GPU system memory](../_assets/memory-usage/ss_gpu_top_memory.png)

Container memory (Docker stats):

![SceneScape GPU container memory](../_assets/memory-usage/ss_gpu_docker_memory.png)

GPU memory (`qmassa`, SMEM):

![SceneScape GPU memory](../_assets/memory-usage/ss_gpu_device_memory.png)

#### Observations

- System memory increased from 12.73 GB at the start of the run to a peak of 14.61 GB, an
  increase of 1.88 GB.
- GPU memory (SMEM) increased from 531.5 MB to a peak of 931.9 MB (+400.4 MB). Because SMEM is part
  of system memory, this increase is already reflected in the system-level figures.
- `dlstreamer-pipeline-server` is the largest container. Its memory increased by 852.8 MB, from
  101.5 MB to a peak of 954.3 MB.
- The SceneScape `web` (+424.2 MB), `scene` (+262.2 MB), and `analytics` (+209.1 MB) containers
  show the next largest increases, followed by `metrics-manager` (+158.6 MB).

#### Container Memory (MB)

| Container | Start | Peak | Difference (Peak − Start) |
|---|---|---|---|
| dlstreamer-pipeline-server | 101.5 | 954.3 | +852.8 |
| web | 73.7 | 497.9 | +424.2 |
| scene | 61.7 | 323.9 | +262.2 |
| analytics | 78.2 | 287.3 | +209.1 |
| metrics-manager | 18.5 | 177.1 | +158.6 |
| influxdb2 | 9.2 | 73.0 | +63.8 |
| grafana | 51.9 | 87.5 | +35.6 |
| mediamtx-server | 4.5 | 38.3 | +33.8 |
| pgserver | 19.9 | 41.2 | +21.2 |
| node-red | 74.0 | 81.7 | +7.7 |

### NPU

System memory:

![SceneScape NPU system memory](../_assets/memory-usage/ss_npu_top_memory.png)

Container memory (Docker stats):

![SceneScape NPU container memory](../_assets/memory-usage/ss_npu_docker_memory.png)

NPU memory (`npu-monitor-tool`):

![SceneScape NPU memory](../_assets/memory-usage/ss_npu_device_memory.png)

#### Observations

- System memory increased from 9.36 GB at the start of the run to a peak of 11.46 GB, an
  increase of 2.10 GB.
- NPU memory increased from 65.5 MB to a peak of 121.9 MB (+56.4 MB).
- `dlstreamer-pipeline-server` is the largest container. Its memory increased by 475.4 MB, from
  72.7 MB to a peak of 548.1 MB, the smallest increase for this container across the three
  devices.
- The SceneScape `web` (+384.8 MB), `scene` (+129.4 MB), and `analytics` (+105.8 MB) containers,
  together with `metrics-manager` (+159.3 MB), show the next largest increases.

#### Container Memory (MB)

| Container | Start | Peak | Difference (Peak − Start) |
|---|---|---|---|
| dlstreamer-pipeline-server | 72.7 | 548.1 | +475.4 |
| web | 110.1 | 494.9 | +384.8 |
| metrics-manager | 18.6 | 177.9 | +159.3 |
| scene | 84.0 | 213.4 | +129.4 |
| analytics | 81.0 | 186.8 | +105.8 |
| influxdb2 | 42.0 | 77.5 | +35.5 |
| mediamtx-server | 4.1 | 36.7 | +32.6 |
| grafana | 56.1 | 86.4 | +30.3 |
| pgserver | 21.6 | 41.7 | +20.1 |
| prometheus | 26.2 | 30.7 | +4.5 |
