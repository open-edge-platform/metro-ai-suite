# Build from Source

This guide provides step-by-step instructions for building Live Video Captioning Sample Application from source.

## Building the Images

To build the Docker image for `Live Video Captioning` application, follow these steps:

1. Ensure you are in the project directory:

      ```bash
      cd metro-ai-suite/live-video-analysis/live-video-captioning
      ```

2. [Optional] To include third-party copyleft source packages in the built images, export the environment variable before building:

     ```bash
     export COPYLEFT_SOURCES=true
     ```

3. Run the following `docker compose` command:

      ```bash
      docker compose build
      ```

      This builds the default services only.

4. [Optional] To also build the RAG service (`live-video-captioning-rag`), either set
   `COMPOSE_PROFILES=rag` in `.env` or pass `--profile rag` on the command line, then build again:

      ```bash
      # add 'COMPOSE_PROFILES=rag` in `.env`, then run
      docker compose build

      # or use the profile flag directly
      docker compose --profile rag build
      ```
