# Testing and Coverage

The project uses **pytest** for unit testing. Each service is its own package with its
own `tests/` directory: the video captioning dashboard lives under `video-caption/`, and
the optional RAG chat service lives under `rag/`. Run the commands below from whichever
service you're working on.

## Install Test Dependencies

```bash
# Install test dependencies for the service you want to test.

# video-caption
cd video-caption
uv sync --group test

# rag
cd rag
uv sync --group test
```

## Run All Tests

```bash
# Run from the service directory (video-caption or rag) you installed test
# dependencies in above.
uv run pytest
```

## Run a Specific Test File

```bash
# video-caption
uv run pytest tests/test_routes_runs.py

# rag
uv run pytest tests/test_main.py
```

## Run Tests with Coverage Report

```bash
# Run from the service directory (video-caption or rag) you installed test
# dependencies in above.
uv run pytest --cov=backend --cov=main --cov-report=term-missing
```

## Generate an HTML Coverage Report

```bash
# Run from the service directory (video-caption or rag) you installed test
# dependencies in above.
uv run pytest --cov=backend --cov=main --cov-report=html
```

Open `htmlcov/index.html` in a browser to view the detailed coverage report.