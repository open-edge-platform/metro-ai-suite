# How it Works

The video-caption service ingests an RTSP stream, runs it through a DL Streamer pipeline that samples frames for Vision-Language Model (VLM) inference, and streams the resulting captions and live preview to the dashboard.

![System Architecture Diagram](./_assets/architecture.jpg "system architecture")

## Data Flow

```mermaid
flowchart LR
  subgraph FLOW["Data Flow"]
    RTSP["RTSP Source"] --> DPS["DL Streamer Pipeline Server"]
    DPS -->|"1fps AI branch\n(GStreamer gvagenai)"| MQTT["MQTT Broker"]
    DPS -->|"30fps preview"| MTX["mediamtx (WebRTC)"]
    MTX --> DASH["Dashboard"]
    DASH --> METRICS["Dashboard collects metrics\n(CPU, GPU, RAM)"]
  end
```

## System Components

- **dlstreamer-pipeline-server**: Intel DL Streamer Pipeline Server processing RTSP sources with GStreamer pipelines and `gvagenai` for VLM inference
- **mediamtx**: WebRTC/WHIP signaling server for video streaming
- **coturn**: TURN server for NAT traversal in WebRTC connections
- **app**: Python FastAPI backend serving REST APIs, SSE metadata streams, and WebSocket caption streams
- **metrics-manager**: Bundled system metrics microservice (`intel/metrics-manager`, Telegraf collector + HTTP/SSE API) reporting CPU, GPU, NPU, memory, and power

## RAG

The optional RAG service builds on the captions produced above: it turns them into a
searchable knowledge base and answers natural-language questions through a chat panel
on the dashboard. It only runs when the `rag` Docker Compose profile is enabled.

![RAG Architecture Diagram](./_assets/lvc-rag-architecture.jpg "RAG architecture")

## RAG Data Flow

```mermaid
flowchart LR
  subgraph CAPTION["Video Caption Service"]
    DASH2["Dashboard / app"]
  end
  subgraph RAGFLOW["RAG Data Flow"]
    DASH2 -->|"caption + frame"| EMB["Embedding Service"]
    EMB -->|"vector"| VDB["VDMS Vector Store"]
    DASH2 -->|"1 . user question"| RAG["RAG Service (/api/chat)"]
    RAG -->|"2 . similarity search"| VDB
    VDB -->|"3 . retrieved context"| RAG
    RAG -->|"4 . LLM response (OpenVINO)"| DASH2
  end

  linkStyle 0,1 stroke:#8a8a8a,stroke-width:1px,stroke-dasharray:5 5
  linkStyle 2,3,4,5 stroke:#1a73e8,stroke-width:2px
```

Dashed gray edges show the background **ingestion flow** that keeps the vector store up
to date (caption + frame → vector). Solid blue edges show the **query/retrieval flow**
triggered by a chat message: user question → similarity search → retrieved context →
LLM response.

### RAG System Components

- **live-video-captioning-rag**: FastAPI backend that exposes `POST /api/embeddings` (ingest caption-derived context), `POST /api/chat` (streamed Q&A using an OpenVINO-optimized LLM), `GET /api/model`, and `GET /api/health`. Its responses are rendered inline in the dashboard's chat panel — there is no separate UI for this service.
- **multimodal-embedding-serving**: Converts caption text into semantic embedding vectors used for similarity search.
- **vdms-vector-db**: Visual Data Management System (VDMS) vector database that stores embeddings together with normalized metadata, enabling retrieval of relevant text context and associated visual references during question answering.

### Deployment Note

The RAG service depends on the video-caption service to supply captions and frames; running it alone still serves the chat API, but retrieved context stays empty until captions have been ingested via `/api/embeddings`.

## Learn More

- [System Requirements](./get-started/system-requirements.md)
- [Get Started](./get-started.md)
- [API Reference](./api-reference.md)
- [Known Issues](./known-issues.md)
- [Release Notes](./release-notes.md)
