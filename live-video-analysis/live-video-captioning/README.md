# Live Video Captioning

This application deploys AI-powered captioning for live RTSP video streams with Deep Learning Streamer (DL Streamer) and OpenVINO™ Vision Language Models (VLMs). An optional Retrieval-Augmented Generation (RAG) chatbot lets you ask natural-language questions grounded in the generated captions.

![Overview](./docs/user-guide/_assets/demo.gif)

## Modes of Operation

- **Video Captioning (default)**: Ingests an RTSP/camera stream, samples frames through a DL Streamer pipeline, and uses a VLM to generate real-time captions on a dashboard with performance metrics.
- **Video Captioning + RAG Chatbot (optional)**: Adds a chat panel on top of the default mode. Captions are converted into embeddings and stored in a vector database, so you can ask natural-language questions grounded in the captured video context. Enabled via the `rag` Docker Compose profile — see [Enable RAG Chatbot](./docs/user-guide/how-to-guides/enable-rag-chatbot.md).

## Get Started

To see the system requirements and other installations, see the following guides:

- [System Requirements](./docs/user-guide/get-started/system-requirements.md): Check the hardware and software requirements for deploying the application.
- [Get Started](./docs/user-guide/get-started.md): Follow step-by-step instructions to set up the application.

## How It Works

The overall infrastructure involves ingesting an RTSP stream, processing it through a DL Streamer pipeline that samples frames for VLM inference, and delivering the resulting insights to the dashboard.

![System Architecture Diagram](./docs/user-guide/_assets/architecture.jpg)

For more information see [How it works](./docs/user-guide/how-it-works.md)

## Learn More

- [Overview](./docs/user-guide/index.md)
- [Quick start guide](./docs/user-guide/quick-start-guide.md)
- [System Requirements](./docs/user-guide/get-started/system-requirements.md)
- [Get Started](./docs/user-guide/get-started.md)
- [API Reference](./docs/user-guide/api-reference.md)
- [Enable RAG Chatbot](./docs/user-guide/how-to-guides/enable-rag-chatbot.md)
- [How to Build Source](./docs/user-guide/get-started/build-from-source.md)
- [Known Issues](./docs/user-guide/known-issues.md)
- [Release Notes](./docs/user-guide/release-notes.md)
