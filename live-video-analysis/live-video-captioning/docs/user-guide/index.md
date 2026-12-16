# Live Video Captioning

<!--hide_directive
<div class="component_card_widget">
  <a class="icon_github" href="https://github.com/open-edge-platform/metro-ai-suite/tree/main/live-video-analysis/live-video-captioning">
     GitHub
  </a>
  <a class="icon_document" href="https://github.com/open-edge-platform/metro-ai-suite/blob/main/live-video-analysis/live-video-captioning/README.md">
     Readme
  </a>
</div>
hide_directive-->

**Live Video Captioning** deploys AI-powered captioning for live video streams with Deep Learning Streamer (DL Streamer) and OpenVINO™ Vision Language Models. You can process RTSP streams, generate real-time captions, and monitor performance metrics on a dashboard. An optional Retrieval-Augmented Generation (RAG) chatbot lets you ask natural-language questions grounded in the generated captions.

## Modes of Operation

Live Video Captioning can run in two modes:

- **Video Captioning (default)**: Ingests RTSP/camera streams, samples frames through a DL Streamer pipeline, and uses a VLM to generate real-time captions, displayed on a dashboard with performance metrics.
- **Video Captioning + RAG Chatbot (optional)**: Adds a RAG chatbot on top of the default mode. Captions are converted into embeddings and stored in a vector database (VDMS); a chat panel on the dashboard lets you ask natural-language questions grounded in the captured video context. Enabled via the `rag` Docker Compose profile — see [Enable RAG Chatbot](./how-to-guides/enable-rag-chatbot.md).

The key features are:

**Multi-Model Support**: Switch between VLMs (InternVL2, Gemma-3, etc.) with automatic model discovery from `ov_models/`.

**Real-time Streaming**: WebRTC-based low-latency preview video delivery.

**Performance Metrics**: Live charts for CPU/GPU/RAM and inference metrics such as TTFT, TPOT, and throughput.

**Modular Architecture**: Containerized services with clearly separated backend, frontend, and pipeline configuration.

**Alert Mode**: Optional alert styling for binary classification prompts (“Yes”/“No”).

**Object-Detection-Model Support**: Optionally integrate YOLO-based detection models into the pipeline to enable object detection and frame filtering.

## Use Cases

**Real-time Video Analytics**: Monitor security cameras, industrial equipment, or public spaces with AI-powered scene understanding and automatic captioning.

**Accessibility Enhancement**: Generate live captions for video content, making streams accessible to users with hearing impairments.

**Performance Benchmarking**: Evaluate VLM performance on Intel® hardware by comparing throughput, latency, and resource utilization across different models and pipeline configurations.

**Intelligent Surveillance**: Deploy custom prompts (for example, “Is there a person in the frame?”) for security and safety monitoring workflows.

**Video Content Search and Q&A**: With the optional RAG chatbot enabled, build a searchable knowledge base from surveillance, educational, or archival videos, then ask natural-language questions about live or recorded streams and get answers grounded in the actual captions and context.

<!--hide_directive
:::{toctree}
:hidden:

get-started.md
quick-start-guide.md
how-to-guides.md
how-it-works.md
api-reference.md
known-issues.md
Release Notes <release-notes.md>

:::
hide_directive-->
