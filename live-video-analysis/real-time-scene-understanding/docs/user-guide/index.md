<!--hide_directive
```{eval-rst}
.. meta::
   :description: Real-Time Scene Understanding deploys AI-powered live video analysis for RTSP streams using PyAV and OpenVINO™ Vision Language Models, with prompt-driven scene understanding and a web dashboard for system and inference performance.
   :keywords: real-time scene understanding, RTSP, Vision Language Model, VLM, OpenVINO, PyAV, WebRTC, live video analysis, dashboard
```
hide_directive-->

# Real-Time Scene Understanding

<!--hide_directive
<div class="component_card_widget">
  <a class="icon_github" href="https://github.com/open-edge-platform/metro-ai-suite/tree/main/live-video-analysis/real-time-scene-understanding">
    GitHub
  </a>
  <a class="icon_document" href="https://github.com/open-edge-platform/metro-ai-suite/blob/main/live-video-analysis/real-time-scene-understanding/README.md">
    Readme
  </a>
</div>
hide_directive-->

**Real-Time Scene Understanding** deploys AI-powered live video analysis for RTSP streams with FFmpeg pythonic bindings, PyAV, and OpenVINO™ Vision Language Models (VLMs). You can process streaming video, run prompt-driven scene understanding, and monitor system and inference performance from a web dashboard.

The key features are:

**VLM Support**: Separate alert and deep-analysis OpenVINO™ VLMs configured through environment settings, with model files mounted from `ov_models/`.

**Real-Time Streaming**: WebRTC-based low-latency video preview for live monitoring workflows.

**Prompt-Driven Scene Intelligence**: Natural-language prompts run against live frames for flexible scene interpretation.

**Performance Metrics**: Live charts for CPU/GPU/RAM plus inference metrics such as Time to First Token (TTFT), Time per Output Token (TPOT), and throughput.

**Modular Architecture**: Containerized application, streaming, metrics, and object-storage services.

**Alert Mode**: Alert-oriented output styling for binary prompt responses (for example, "Yes"/"No").

## Use Cases

**Real-Time Monitoring**: Analyze security cameras, industrial lines, and public infrastructure with prompt-driven scene understanding.

**Operational Safety**: Detect safety-relevant conditions through targeted prompts in manufacturing, warehousing, and logistics environments.

**Accessibility and Summarization**: Generate concise, contextual scene descriptions to improve accessibility and operator awareness.

**Performance Benchmarking**: Compare VLM behavior across Intel hardware by tracking latency, throughput, and resource utilization.

<!--hide_directive
:::{toctree}
:hidden:

get-started.md
Quick Start <quick-start-guide.md>
how-it-works.md
api-reference.md
troubleshooting.md
Release Notes <release-notes.md>

:::
hide_directive-->
