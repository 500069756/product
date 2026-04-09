# Getting Started

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [pyproject.toml](file://pyproject.toml)
- [config.yaml](file://config.yaml)
- [scripts/ingest_zomato.py](file://scripts/ingest_zomato.py)
- [src/restaurant_rec/phases/phase1/cli.py](file://src/restaurant_rec/phases/phase1/cli.py)
- [src/restaurant_rec/config.py](file://src/restaurant_rec/config.py)
- [src/restaurant_rec/phases/phase3/groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [src/restaurant_rec/phases/phase3/env_load.py](file://src/restaurant_rec/phases/phase3/env_load.py)
- [tests/test_groq_integration.py](file://tests/test_groq_integration.py)
- [frontend/package.json](file://frontend/package.json)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Prerequisites](#prerequisites)
3. [Installation](#installation)
4. [Environment Setup](#environment-setup)
5. [Configuration](#configuration)
6. [Initial Data Ingestion](#initial-data-ingestion)
7. [Verification](#verification)
8. [Architecture Overview](#architecture-overview)
9. [Troubleshooting Guide](#troubleshooting-guide)
10. [Conclusion](#conclusion)

## Introduction
This guide helps you set up and run the restaurant recommendation system locally. It covers prerequisites, installation, environment configuration, data ingestion, and verification steps. The system ingests a public dataset into a canonical catalog, supports optional LLM-based ranking in later phases, and includes a simple frontend and backend scaffold.

## Prerequisites
- Python: The project requires Python 3.11 or newer. Earlier versions are not supported.
- Operating system: Windows, macOS, or Linux.
- Optional: Node.js for the Next.js frontend (not required for core ingestion and catalog building).

Notes:
- The repository indicates Python 3.11+ is required by the project metadata.
- Node.js is used by the frontend toolchain (Next.js) and TypeScript; it is not required for the core ingestion pipeline.

**Section sources**
- [pyproject.toml:6](file://pyproject.toml#L6)
- [README.md:14](file://README.md#L14)

## Installation
Follow these steps to prepare a clean development environment and install the project in editable mode with developer dependencies.

1. Create a virtual environment
   - On Windows PowerShell:
     - Create: python -m venv .venv
     - Activate: .\.venv\Scripts\Activate.ps1

2. Install the project in editable mode with dev dependencies
   - pip install -e ".[dev]"

What this installs:
- The project package with all runtime dependencies.
- Developer dependencies for testing.

Verification:
- After installation, the CLI entry point ingest-zomato becomes available in the environment.

**Section sources**
- [README.md:7-12](file://README.md#L7-L12)
- [pyproject.toml:19-21](file://pyproject.toml#L19-L21)
- [pyproject.toml:22-24](file://pyproject.toml#L22-L24)

## Environment Setup
- Frontend (optional): If you plan to work on the Next.js frontend, install Node.js and the frontend dependencies.
  - Navigate to the frontend directory and install dependencies using npm or yarn.
  - The frontend package.json defines scripts for development, build, and start.

- Backend environment:
  - No separate backend installation is required beyond the editable install above.
  - The ingest CLI and configuration loader are ready after installation.

**Section sources**
- [frontend/package.json:1-26](file://frontend/package.json#L1-L26)

## Configuration
The system uses a YAML configuration file and environment variables.

- config.yaml structure
  - Paths: output catalog and optional raw snapshot location.
  - Dataset: Hugging Face dataset identifier and split.
  - Filter: candidate shortlisting and rating relaxation settings.
  - LLM: provider, model, temperature, token limits, timeout, prompt version, and top-K display.
  - API: CORS origins for local development.

- Environment variables (.env)
  - Set GROQ_API_KEY in .env at the project root to enable LLM features in later phases.
  - Alternatively, you may use XAI_API_KEY if your key is stored under that variable name.
  - The system also supports a common typo file named .evn.

Where these are consumed:
- The configuration loader reads config.yaml and validates it against Pydantic models.
- The LLM client reads the API key from the environment.

**Section sources**
- [config.yaml:1-27](file://config.yaml#L1-L27)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [src/restaurant_rec/phases/phase3/env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [src/restaurant_rec/phases/phase3/groq_client.py:11-17](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L17)

## Initial Data Ingestion
There are two ways to run the ingestion:

Option A: Using the installed CLI
- From the repository root (where config.yaml is located):
  - ingest-zomato

Option B: Without installing the package
- From the repository root:
  - python scripts/ingest_zomato.py

Common options:
- --config path/to/config.yaml
- --dry-run (downloads and transforms but skips writing outputs)

What happens during ingestion:
- Loads the Hugging Face dataset.
- Validates required columns.
- Converts to a DataFrame and writes the canonical catalog and manifest.

Outputs:
- data/processed/restaurants.parquet
- data/processed/ingest_manifest.json

**Section sources**
- [README.md:16-31](file://README.md#L16-L31)
- [scripts/ingest_zomato.py:1-18](file://scripts/ingest_zomato.py#L1-L18)
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)

## Verification
After installation and ingestion, verify your setup:

1. Confirm the CLI is available
   - Run: ingest-zomato --help
   - Expect to see the CLI description and options.

2. Verify the catalog was produced
   - Check that data/processed/restaurants.parquet exists.
   - Check that data/processed/ingest_manifest.json exists.

3. Test environment configuration (optional)
   - Place GROQ_API_KEY in .env at the project root.
   - Run the LLM integration tests to validate connectivity:
     - pytest tests/test_groq_integration.py -v
   - These tests are marked to skip automatically if the key is not present.

4. Optional: Run unit tests for ingestion and filtering
   - pytest

**Section sources**
- [README.md:16-31](file://README.md#L16-L31)
- [README.md:53-63](file://README.md#L53-L63)
- [tests/test_groq_integration.py:19-27](file://tests/test_groq_integration.py#L19-L27)

## Architecture Overview
High-level flow of the ingestion process and configuration loading.

```mermaid
graph TB
CLI["CLI: ingest-zomato<br/>src/restaurant_rec/phases/phase1/cli.py"] --> CFG["Config Loader<br/>src/restaurant_rec/config.py"]
CLI --> PIPE["Pipeline Runner<br/>src/restaurant_rec/phases/phase1/pipeline.py"]
PIPE --> HF["Hugging Face Dataset<br/>config.dataset.*"]
PIPE --> OUT["Parquet Catalog<br/>data/processed/restaurants.parquet"]
ENV[".env/.evn Loader<br/>src/restaurant_rec/phases/phase3/env_load.py"] --> LLM["Groq Client<br/>src/restaurant_rec/phases/phase3/groq_client.py"]
CFG --- YAML["config.yaml"]
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/config.py:48-57](file://src/restaurant_rec/config.py#L48-L57)
- [src/restaurant_rec/phases/phase3/env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [src/restaurant_rec/phases/phase3/groq_client.py:11-17](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L17)
- [config.yaml:1-27](file://config.yaml#L1-L27)

## Troubleshooting Guide
- Python version mismatch
  - Symptom: Installation fails or runtime errors.
  - Resolution: Ensure Python 3.11+ is installed and selected by your environment.

- Virtual environment activation
  - Symptom: pip or python commands not found after setup.
  - Resolution: Recreate and activate the virtual environment as shown in the installation steps.

- Missing CLI command
  - Symptom: Command not found after pip install.
  - Resolution: Reinstall in editable mode with dev extras and ensure the environment is activated.

- config.yaml not found
  - Symptom: Unexpected defaults or errors when paths are unset.
  - Resolution: Place config.yaml in the repository root or pass --config explicitly.

- Ingestion column mismatch
  - Symptom: Error indicating missing dataset columns.
  - Resolution: Use the canonical dataset referenced in config.yaml; do not modify required columns.

- Empty or missing outputs
  - Symptom: No catalog or manifest file.
  - Resolution: Run without --dry-run; ensure write permissions in data/processed/.

- LLM API key issues
  - Symptom: Runtime error about missing API key or tests skipped.
  - Resolution: Add GROQ_API_KEY (or XAI_API_KEY) to .env at the project root. The system also loads .evn if needed.

- Frontend dependencies
  - Symptom: npm/yarn commands fail or Next.js dev server errors.
  - Resolution: Install Node.js and run frontend dependency installation per the frontend package.json.

**Section sources**
- [pyproject.toml:6](file://pyproject.toml#L6)
- [README.md:7-12](file://README.md#L7-L12)
- [README.md:14](file://README.md#L14)
- [src/restaurant_rec/phases/phase1/ingest.py:15-21](file://src/restaurant_rec/phases/phase1/ingest.py#L15-L21)
- [src/restaurant_rec/phases/phase3/groq_client.py:11-17](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L17)
- [src/restaurant_rec/phases/phase3/env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [frontend/package.json:1-26](file://frontend/package.json#L1-L26)

## Conclusion
You now have a working environment for the restaurant recommendation system. The ingestion pipeline produces a canonical catalog from the Hugging Face dataset. Optionally, configure the LLM features by adding your Groq API key to .env. Use the verification steps to confirm everything works, and consult the troubleshooting section if you encounter issues.