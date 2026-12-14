<!--hide_directive
```{eval-rst}
.. meta::
   :description: Run the pytest unit tests and generate coverage reports for Real-Time Scene Understanding.
   :keywords: unit tests, pytest, coverage, uv, testing
```
hide_directive-->

# Run Unit Tests

The project uses pytest for unit testing. The tests are in the [`app/tests/`](https://github.com/open-edge-platform/metro-ai-suite/tree/main/live-video-analysis/real-time-scene-understanding/app/tests) directory.

## Install Test Dependencies

```bash
cd app
uv sync --group dev
```

## Run All Tests

```bash
uv run pytest
```

## Run a Specific Test File

The following command runs the tests defined in the `tests/test_frame_registry.py` file.
To run a different test file, replace the file path with the path to another file in the
`app/tests/` directory:

```bash
uv run pytest tests/test_frame_registry.py
```

## Run Tests with Coverage Report

```bash
uv run pytest --cov=backend --cov=main --cov-report=term-missing
```

## Generate an HTML Coverage Report

```bash
uv run pytest --cov=backend --cov=main --cov-report=html
```

Open `htmlcov/index.html` in a browser to view the detailed coverage report.
