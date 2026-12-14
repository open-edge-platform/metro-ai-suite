<!--hide_directive
```{eval-rst}
.. meta::
   :description: Learn how Real-Time Scene Understanding ingests RTSP streams, relays low-latency WebRTC video through MediaMTX, filters alerts with a Vision Language Model, and stores analysis artifacts in SeaweedFS.
   :keywords: architecture, data flow, MediaMTX, WebRTC, SeaweedFS, deep analyzer, alerts, RTSP, Vision Language Model
```
hide_directive-->

# How It Works

Real-Time Scene Understanding ingests RTSP camera streams, relays low-latency WebRTC video to the browser through MediaMTX, and samples frames in parallel for alert gating based on a Vision Language Model (VLM). When an alert is detected, a deep multi-frame analyzer processes finalized segments, stores artifacts in SeaweedFS, and delivers alert history and details to the dashboard through API endpoints.

## Architecture Overview

![Architecture Overview](./_assets/architecture.jpg)

### Runtime Services

Real-Time Scene Understanding is the main application service that orchestrates stream ingest, alert analysis, and dashboard APIs.
The runtime consists of the following services:

- Real-Time Scene Understanding: FastAPI backend and browser UI for stream control, live view, and alert history/details.
- MediaMTX: RTSP ingest target and WebRTC/WHEP playback service.
- Coturn: Traversal Using Relays around NAT (TURN) server used by WebRTC.
- Metrics-Manager: Server-Sent Events (SSE) metrics endpoint for CPU, RAM, GPU, and Neural Processing Unit (NPU) visualization.
- SeaweedFS object storage: S3-compatible object storage for alert artifacts.

## Data Flow

```mermaid
flowchart TD
    cam[RTSP Camera] --> sm[StreamHandler PyAV]

    sm --> relay[Downscaled H264 Relay]
    relay --> mtx[MediaMTX]
    mtx --> whep[WHEP WebRTC]
    whep --> ui[Browser Dashboard]

    sm --> sample[Frame Sampling]
    sample --> vlm[VLM Event Filtering]

    sm --> seg[Rolling Segments and Frame Registry]
    vlm -->|Yes verdict| map[Frame to Segment Mapping]
    map --> deep[Deep Analyzer Multi Frame]
    seg --> deep

    deep --> s3[SeaweedFS Object Storage]
    s3 --> video[Video Segment]
    s3 --> thumb[Thumbnail]
    s3 --> sidecar[Analysis Sidecar JSON]

    sidecar --> idx[Alert Index In Memory Cache]
    idx --> api[Alert APIs]
    api --> uiAlerts[Alerts Timeline and Incident Details]
    ui --> uiAlerts
```

1. StreamHandler PyAV ingests the RTSP camera input and splits processing into a live relay path and an analysis path.
2. The live relay path downscales frames to H264, sends them to MediaMTX, and delivers them over WHEP WebRTC to the browser dashboard.
3. In the analysis path, VLM event filtering processes sampled frames, and the frame registry maps Yes verdicts to the related rolling segment.
4. Deep analyzer performs multi-frame analysis on the mapped segment and writes artifacts to SeaweedFS object storage.
5. SeaweedFS outputs include video segments, thumbnails, and analysis sidecar JSON; sidecar records update the in-memory alert index, which powers Alert APIs and the alerts timeline and incident details view.

## Learn More

- [System Requirements](./get-started/system-requirements.md)
- [Get Started](./get-started.md)
- [API Reference](./api-reference.md)
- [Troubleshooting](./troubleshooting.md)
- [Release Notes](./release-notes.md)
