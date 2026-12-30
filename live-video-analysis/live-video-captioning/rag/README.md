# Live Video Captioning RAG

The RAG service uses the Retrieval-Augmented Generation technique, which creates caption-text embeddings and stores them in a vector database with video frames and metadata. It works alongside the `video-caption` service in this repository to process Real-Time Streaming Protocol (RTSP) streams and generate live captions using a Vision-Language Model. The application uses an LLM optimized through the OpenVINO™ toolkit to power a chatbot that answers questions based on the generated captions.

This service is optional and not enabled by default. Once enabled through a few setup steps, it is surfaced as a chat panel on the main dashboard.

![demo](../docs/user-guide/_assets/live-video-captioning-rag.gif)

## How It Works

The service integrates caption ingestion, vector search, and response generation that is based on LLM optimized through the OpenVINO™ toolkit. It works with the `video-caption` service to process frame-level captions and metadata from RTSP streams, building a knowledge base for answering user questions through vector-based retrieval.

![architecture](../docs/user-guide/_assets/lvc-rag-architecture.jpg)

For more information, see [How It Works](../docs/user-guide/how-it-works.md#rag-chatbot).

## Get Started

To enable the RAG service, please refer to the following guides:

- [Get Started](../docs/user-guide/get-started.md): Follow step-by-step instructions to set up the application and its dependencies.
- [Configure RAG](../docs/user-guide/how-to-guides/enable-rag-chatbot.md): Instructions to configure the RAG service and integrate it with the video-caption service.

## Learn More

- [How It Works](../docs/user-guide/how-it-works.md#rag-chatbot): Detailed explanation of the RAG service architecture and workflow.
- [Get Started](../docs/user-guide/get-started.md): Step-by-step instructions to set up the application and its dependencies.
- [Configure RAG](../docs/user-guide/how-to-guides/enable-rag-chatbot.md): Step-by-step guide to configure the RAG service and integrate it with the video-caption service.
- [API Reference](../docs/user-guide/api-reference.md#rag-service-api): Detailed documentation of the API endpoints for the RAG service.
- [How to Build](../docs/user-guide/get-started/build-from-source.md): Step-by-step guide to build the application and its components.
- [Known Issues](../docs/user-guide/known-issues.md): List of known issues and limitations for services.
- [Release Notes](../docs/user-guide/release-notes.md): Information about the latest releases and updates for the application and its components.