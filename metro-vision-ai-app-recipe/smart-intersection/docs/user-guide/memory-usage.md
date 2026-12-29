# Memory Usage

This document characterizes the memory consumption of the Smart Intersection application when
inference is executed on the CPU, GPU, or NPU. The application was deployed with SceneScape, as
in the default deployment.

Each device was evaluated in a single run of 1 hour. System and container memory were
sampled every 2 seconds using `top` and `docker stats`, and device-level memory was collected with
`qmassa` for the GPU and `npu-monitor-tool` for the NPU.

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

![CPU system memory](./_assets/memory-usage/cpu_top_memory.png)

Container memory (Docker stats):

![CPU container memory](./_assets/memory-usage/cpu_docker_memory.png)

CPU telemetry (Grafana):

![CPU performance](./_assets/memory-usage/cpu_performance.png)

### Observations

- System memory increased from 8.18 GB at the start of the run to a peak of 13.74 GB, an
  increase of 5.56 GB.
- `dlstreamer-pipeline-server` is the largest consumer. Its memory increased by 1537.8 MB, from
  75.0 MB to a peak of 1612.8 MB.
- The SceneScape `web` (+378.5 MB), `scene` (+167.5 MB), and `analytics` (+141.4 MB) containers,
  together with `metrics-manager` (+166.6 MB), show the next largest increases.

### Container Memory (MB)

| Container | Start | Peak | Difference (Peak − Start) |
|---|---|---|---|
| dlstreamer-pipeline-server | 75.0 | 1612.8 | +1537.8 |
| web | 66.3 | 444.8 | +378.5 |
| scene | 41.2 | 208.7 | +167.5 |
| metrics-manager | 18.4 | 185.0 | +166.6 |
| analytics | 36.5 | 177.9 | +141.4 |
| influxdb2 | 39.6 | 144.9 | +105.2 |
| grafana | 55.1 | 112.7 | +57.6 |
| prometheus | 31.6 | 49.2 | +17.7 |
| pgserver | 30.5 | 39.1 | +8.6 |
| node-red | 82.5 | 89.7 | +7.2 |

## GPU

This section presents the memory consumption observed during a single run with inference executed
on the integrated GPU, covering system-level, per-container, and GPU memory together with GPU telemetry. The integrated GPU
has no dedicated video memory (VRAM) and uses system memory, which `qmassa` reports as shared
memory (SMEM).

System memory:

![GPU system memory](./_assets/memory-usage/gpu_top_memory.png)

Container memory (Docker stats):

![GPU container memory](./_assets/memory-usage/gpu_docker_memory.png)

GPU memory (`qmassa`, SMEM):

![GPU memory](./_assets/memory-usage/gpu_device_memory.png)

GPU telemetry (Grafana):

![GPU performance](./_assets/memory-usage/gpu_performance.png)

### Observations

- System memory increased from 10.07 GB at the start of the run to a peak of 14.70 GB, an
  increase of 4.63 GB.
- GPU memory (SMEM) increased from 640.1 MB to a peak of 944.4 MB (+304.3 MB). Because SMEM is part
  of system memory, this increase is already reflected in the system-level figures.
- `dlstreamer-pipeline-server` is the largest container. Its memory increased by 1588.4 MB, from
  70.5 MB to a peak of 1658.9 MB.
- The SceneScape `web` (+318.5 MB), `scene` (+190.8 MB), and `analytics` (+162.7 MB) containers,
  together with `metrics-manager` (+168.2 MB), show the next largest increases.

### Container Memory (MB)

| Container | Start | Peak | Difference (Peak − Start) |
|---|---|---|---|
| dlstreamer-pipeline-server | 70.5 | 1658.9 | +1588.4 |
| web | 127.3 | 445.8 | +318.5 |
| scene | 32.2 | 223.1 | +190.8 |
| metrics-manager | 18.4 | 186.6 | +168.2 |
| analytics | 17.8 | 180.5 | +162.7 |
| influxdb2 | 40.4 | 168.3 | +127.9 |
| grafana | 34.0 | 111.1 | +77.1 |
| node-red | 32.1 | 100.9 | +68.8 |
| pgserver | 7.0 | 36.5 | +29.6 |
| prometheus | 28.7 | 47.9 | +19.2 |

## NPU

This section presents the memory consumption observed during a single run with inference executed
on the NPU, covering system-level, per-container, and NPU memory together with NPU telemetry.

System memory:

![NPU system memory](./_assets/memory-usage/npu_top_memory.png)

Container memory (Docker stats):

![NPU container memory](./_assets/memory-usage/npu_docker_memory.png)

NPU memory (`npu-monitor-tool`):

![NPU memory](./_assets/memory-usage/npu_device_memory.png)

NPU telemetry (Grafana):

![NPU performance](./_assets/memory-usage/npu_performance.png)

### Observations

- System memory increased from 8.38 GB at the start of the run to a peak of 11.45 GB, an
  increase of 3.06 GB.
- NPU memory increased from 65.5 MB to a peak of 82.8 MB (+17.3 MB).
- `dlstreamer-pipeline-server` is the largest container. Its memory increased by 1392.1 MB, from
  105.0 MB to a peak of 1497.1 MB, the smallest increase for this container across the three
  devices.
- The SceneScape `web` (+588.1 MB), `scene` (+174.2 MB), and `analytics` (+152.8 MB) containers,
  together with `influxdb2` (+184.1 MB) and `metrics-manager` (+162.1 MB), show the next largest
  increases.

### Container Memory (MB)

| Container | Start | Peak | Difference (Peak − Start) |
|---|---|---|---|
| dlstreamer-pipeline-server | 105.0 | 1497.1 | +1392.1 |
| web | 70.2 | 658.3 | +588.1 |
| influxdb2 | 23.3 | 207.4 | +184.1 |
| scene | 42.8 | 217.0 | +174.2 |
| metrics-manager | 19.1 | 181.2 | +162.1 |
| analytics | 43.2 | 196.0 | +152.8 |
| grafana | 46.8 | 114.3 | +67.5 |
| node-red | 71.4 | 100.3 | +28.9 |
| prometheus | 32.8 | 47.7 | +14.9 |
| pgserver | 22.2 | 36.1 | +13.9 |
