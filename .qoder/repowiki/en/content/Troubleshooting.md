# Troubleshooting

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [config.yaml](file://config.yaml)
- [pyproject.toml](file://pyproject.toml)
- [scripts/ingest_zomato.py](file://scripts/ingest_zomato.py)
- [src/restaurant_rec/config.py](file://src/restaurant_rec/config.py)
- [src/restaurant_rec/phases/phase1/cli.py](file://src/restaurant_rec/phases/phase1/cli.py)
- [src/restaurant_rec/phases/phase1/pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [src/restaurant_rec/phases/phase1/validate.py](file://src/restaurant_rec/phases/phase1/validate.py)
- [src/restaurant_rec/phases/phase1/transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [src/restaurant_rec/phases/phase2/filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [src/restaurant_rec/phases/phase3/groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [src/restaurant_rec/phases/phase3/rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [src/restaurant_rec/phases/phase4/app.py](file://src/restaurant_rec/phases/phase4/app.py)
- [src/restaurant_rec/phases/phase4/routes/recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [tests/test_phase1.py](file://tests/test_phase1.py)
- [tests/test_groq_integration.py](file://tests/test_groq_integration.py)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)
10. [Appendices](#appendices)

## Introduction
This document provides a comprehensive troubleshooting guide for the restaurant recommendation system across all four phases: data ingestion, filtering, LLM ranking, and API service. It covers common issues, systematic debugging techniques, log analysis, error interpretation, diagnostics, performance tuning, environment-specific pitfalls, configuration validation, dependency conflicts, and escalation procedures.

## Project Structure
The system is organized into four major phases:
- Phase 1: Ingestion pipeline that loads a Hugging Face dataset, transforms and validates rows, de-duplicates IDs, writes a Parquet catalog, and emits an ingestion manifest.
- Phase 2: Filters the catalog based on user preferences (locality, cuisine, rating, budget) and produces a deterministic shortlist.
- Phase 3: Ranks the shortlist via an LLM (Groq) and parses the structured JSON response.
- Phase 4: FastAPI service exposing discovery and recommendation endpoints, with CORS and health checks.

```mermaid
graph TB
subgraph "Phase 1: Ingest"
CLI["CLI (phase1/cli.py)"]
Pipe["Pipeline (phase1/pipeline.py)"]
Val["Validation (phase1/validate.py)"]
Tr["Transform (phase1/transform.py)"]
end
subgraph "Phase 2: Filter"
Fil["Filter (phase2/filter.py)"]
end
subgraph "Phase 3: LLM Ranking"
Groq["Groq Client (phase3/groq_client.py)"]
Rank["Rank (phase3/rank.py)"]
end
subgraph "Phase 4: API"
App["App (phase4/app.py)"]
Rec["Routes (phase4/routes/recommend.py)"]
end
CLI --> Pipe --> Val --> Tr
Tr --> Fil
Fil --> Rank --> Groq
App --> Rec
Rec --> Groq
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/cli.py:1-31](file://src/restaurant_rec/phases/phase1/cli.py#L1-L31)
- [src/restaurant_rec/phases/phase1/pipeline.py:1-124](file://src/restaurant_rec/phases/phase1/pipeline.py#L1-L124)
- [src/restaurant_rec/phases/phase1/validate.py:1-21](file://src/restaurant_rec/phases/phase1/validate.py#L1-L21)
- [src/restaurant_rec/phases/phase1/transform.py:1-190](file://src/restaurant_rec/phases/phase1/transform.py#L1-L190)
- [src/restaurant_rec/phases/phase2/filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [src/restaurant_rec/phases/phase3/groq_client.py:1-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L1-L38)
- [src/restaurant_rec/phases/phase3/rank.py:1-67](file://src/restaurant_rec/phases/phase3/rank.py#L1-L67)
- [src/restaurant_rec/phases/phase4/app.py:1-71](file://src/restaurant_rec/phases/phase4/app.py#L1-L71)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:1-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L1-L125)

**Section sources**
- [README.md:37-47](file://README.md#L37-L47)
- [src/restaurant_rec/phases/phase1/cli.py:1-31](file://src/restaurant_rec/phases/phase1/cli.py#L1-L31)
- [src/restaurant_rec/phases/phase1/pipeline.py:1-124](file://src/restaurant_rec/phases/phase1/pipeline.py#L1-L124)
- [src/restaurant_rec/phases/phase2/filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [src/restaurant_rec/phases/phase3/groq_client.py:1-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L1-L38)
- [src/restaurant_rec/phases/phase4/app.py:1-71](file://src/restaurant_rec/phases/phase4/app.py#L1-L71)

## Core Components
- Configuration: Centralized via YAML and Pydantic models for paths, dataset, filters, LLM, and API settings.
- Ingestion Pipeline: Loads dataset, converts to DataFrame, validates rows, resolves duplicates, writes Parquet and manifest.
- Filtering: Applies locality/cuisine/rating/budget masks and sorts by rating and votes.
- LLM Ranking: Builds a structured prompt, calls Groq, extracts JSON, and validates schema.
- API Service: FastAPI app with health check, CORS, and recommendation endpoint with graceful fallback.

**Section sources**
- [src/restaurant_rec/config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [config.yaml:1-27](file://config.yaml#L1-L27)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase2/filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [src/restaurant_rec/phases/phase3/rank.py:36-66](file://src/restaurant_rec/phases/phase3/rank.py#L36-L66)
- [src/restaurant_rec/phases/phase4/app.py:38-70](file://src/restaurant_rec/phases/phase4/app.py#L38-L70)

## Architecture Overview
End-to-end flow from CLI to API:

```mermaid
sequenceDiagram
participant User as "Operator"
participant CLI as "Phase1 CLI"
participant Pipe as "Phase1 Pipeline"
participant API as "FastAPI App"
participant Rec as "Recommend Route"
participant Groq as "Groq Client"
User->>CLI : "ingest-zomato [--config ...] [--dry-run]"
CLI->>Pipe : "run_ingest(config, dry_run)"
Pipe-->>User : "IngestReport + manifest"
User->>API : "Start server"
API-->>User : "Health check OK"
User->>Rec : "POST /api/v1/recommend {preferences}"
Rec->>Rec : "filter_restaurants()"
alt shortlist empty
Rec-->>User : "Empty summary + meta"
else ranked
Rec->>Groq : "chat.completions.create()"
Groq-->>Rec : "JSON response"
Rec-->>User : "RecommendResponse"
end
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase4/app.py:38-70](file://src/restaurant_rec/phases/phase4/app.py#L38-L70)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [src/restaurant_rec/phases/phase3/groq_client.py:20-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L37)

## Detailed Component Analysis

### Phase 1: Data Ingestion Troubleshooting
Common issues:
- Missing or invalid configuration path
- Download/transformation failures
- Validation drops and empty outputs
- Write permissions and disk space
- Manifest generation errors

Diagnostic steps:
- Verify config loading and path resolution.
- Inspect printed ingestion stats and drop reasons.
- Confirm Parquet and manifest creation.
- Review Git SHA capture for reproducibility.

```mermaid
flowchart TD
Start(["Start Ingest"]) --> LoadCfg["Load Config"]
LoadCfg --> DS["Load HF Dataset"]
DS --> DF["Convert to DataFrame"]
DF --> Loop["Iterate Rows"]
Loop --> Validate["validation_error_code()"]
Validate --> |Drop| Count["Increment Drop Counter"]
Validate --> |Keep| Collect["Collect Record"]
Collect --> Dedup["disambiguate_duplicate_ids()"]
Dedup --> Write{"dry_run?"}
Write --> |No| Parquet["Write Parquet"]
Parquet --> Manifest["Write Manifest"]
Write --> |Yes| Skip["Skip Writes"]
Manifest --> Done(["Done"])
Skip --> Done
Count --> Loop
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [src/restaurant_rec/phases/phase1/transform.py:171-189](file://src/restaurant_rec/phases/phase1/transform.py#L171-L189)

**Section sources**
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [src/restaurant_rec/phases/phase1/transform.py:171-189](file://src/restaurant_rec/phases/phase1/transform.py#L171-L189)
- [tests/test_phase1.py:72-92](file://tests/test_phase1.py#L72-L92)

### Phase 2: Filtering Errors
Common issues:
- No matches at any stage (locality, cuisine, rating, budget)
- Relaxed rating threshold not applied
- Sorting anomalies due to NaN values
- Case sensitivity and locality normalization mismatches

Diagnostic steps:
- Map EmptyReason codes to user-facing messages.
- Enable min_rating_relax and verify delta logic.
- Inspect masks and shortlist sizes.
- Validate normalization functions for locality and cuisines.

```mermaid
flowchart TD
StartF(["Start Filter"]) --> Loc["Locality Mask"]
Loc --> |Empty| NoLoc["EmptyReason.NO_LOCALITY_MATCH"]
Loc --> |Non-empty| Cui["Cuisine Mask"]
Cui --> |Empty| NoCui["EmptyReason.NO_CUISINE_MATCH"]
Cui --> |Non-empty| Rat["Rating Mask"]
Rat --> |Empty & Relax Disabled| NoRat["EmptyReason.NO_RATING_MATCH"]
Rat --> |Empty & Relax Enabled| Relaxed["Relaxed Rating Mask"]
Relaxed --> |Empty| NoRat
Relaxed --> |Non-empty| Bud["Budget Mask"]
NoLoc --> EndF(["Return Empty"])
NoCui --> EndF
NoRat --> EndF
Bud --> |Empty| NoBud["EmptyReason.NO_BUDGET_MATCH"]
Bud --> |Non-empty| Sort["Sort by rating,votes"]
NoBud --> EndF
Sort --> Head["Head top_k"]
Head --> EndF2(["Shortlist"])
```

**Diagram sources**
- [src/restaurant_rec/phases/phase2/filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)

**Section sources**
- [src/restaurant_rec/phases/phase2/filter.py:18-37](file://src/restaurant_rec/phases/phase2/filter.py#L18-L37)
- [src/restaurant_rec/phases/phase2/filter.py:127-131](file://src/restaurant_rec/phases/phase2/filter.py#L127-L131)
- [src/restaurant_rec/phases/phase2/filter.py:149-157](file://src/restaurant_rec/phases/phase2/filter.py#L149-L157)

### Phase 3: LLM API Problems
Common issues:
- Missing API key (.env/.evn)
- Network timeouts or rate limits
- Empty or malformed LLM responses
- JSON parsing failures
- Hallucinated restaurant IDs

Diagnostic steps:
- Confirm environment variable presence and precedence.
- Test connectivity with a minimal prompt.
- Validate JSON extraction and schema.
- Log degraded mode fallback behavior.

```mermaid
sequenceDiagram
participant Rec as "Recommend Route"
participant Rank as "rank_shortlist_with_groq"
participant Groq as "chat_completion"
participant Parse as "extract_json_object"
Rec->>Rank : "Build payload + system prompt"
Rank->>Groq : "client.chat.completions.create()"
Groq-->>Rank : "raw content"
Rank->>Parse : "extract_json_object(raw)"
Parse-->>Rank : "dict"
Rank-->>Rec : "LlmRecommendationResponse"
alt Exception
Rec->>Rec : "log exception"
Rec->>Rec : "fallback_recommendation()"
end
```

**Diagram sources**
- [src/restaurant_rec/phases/phase4/routes/recommend.py:50-56](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L56)
- [src/restaurant_rec/phases/phase3/rank.py:36-66](file://src/restaurant_rec/phases/phase3/rank.py#L36-L66)
- [src/restaurant_rec/phases/phase3/groq_client.py:20-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L37)

**Section sources**
- [src/restaurant_rec/phases/phase3/groq_client.py:11-17](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L17)
- [src/restaurant_rec/phases/phase3/groq_client.py:28-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L28-L37)
- [src/restaurant_rec/phases/phase3/rank.py:64-66](file://src/restaurant_rec/phases/phase3/rank.py#L64-L66)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:50-56](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L56)

### Phase 4: API Service Issues
Common issues:
- Catalog load failure at startup
- Health check failing
- CORS misconfiguration
- Static file serving problems
- Runtime exceptions during recommendation

Diagnostic steps:
- Check logs for catalog load errors.
- Verify CORS origins configuration.
- Confirm static mount path exists.
- Use health endpoint to validate readiness.

**Section sources**
- [src/restaurant_rec/phases/phase4/app.py:21-35](file://src/restaurant_rec/phases/phase4/app.py#L21-L35)
- [src/restaurant_rec/phases/phase4/app.py:47-54](file://src/restaurant_rec/phases/phase4/app.py#L47-L54)
- [src/restaurant_rec/phases/phase4/app.py:56-59](file://src/restaurant_rec/phases/phase4/app.py#L56-L59)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-47](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L47)

## Dependency Analysis
External dependencies and markers:
- Datasets, pandas, pyarrow, pyyaml, pydantic, groq, python-dotenv, fastapi, uvicorn
- Optional dev dependencies for testing
- Script entry point for ingestion CLI

```mermaid
graph LR
A["pyproject.toml"] --> B["datasets"]
A --> C["pandas"]
A --> D["pyarrow"]
A --> E["pyyaml"]
A --> F["pydantic"]
A --> G["groq"]
A --> H["python-dotenv"]
A --> I["fastapi"]
A --> J["uvicorn"]
A -.optional.-> K["pytest"]
A --> L["ingest-zomato CLI"]
```

**Diagram sources**
- [pyproject.toml:7-17](file://pyproject.toml#L7-L17)
- [pyproject.toml:19-21](file://pyproject.toml#L19-L21)
- [pyproject.toml:22-24](file://pyproject.toml#L22-L24)

**Section sources**
- [pyproject.toml:1-38](file://pyproject.toml#L1-L38)

## Performance Considerations
- Ingestion
  - Use appropriate chunking and avoid unnecessary copies during DataFrame conversion.
  - Ensure Parquet compression and column selection minimize IO.
- Filtering
  - Vectorized masks reduce Python overhead; precompute sets for locality matching.
  - Limit top-k candidates to reduce downstream LLM cost.
- LLM
  - Tune max_tokens and temperature to balance quality and latency.
  - Cache prompts and reuse client instances.
  - Monitor rate limits and apply backoff on retries.
- API
  - Use async-friendly deployments (uvicorn) and keep hot-started models warm.
  - Enable gzip/HTTP compression for JSON responses.
  - Scale horizontally behind a reverse proxy.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide

### Data Ingestion Failures
Symptoms:
- Empty or partial Parquet output
- High drop counts in manifest
- Permission denied or disk full errors
- Timeout during dataset download

Diagnostics:
- Run ingestion with verbose logs and dry-run to inspect transformations.
- Validate dataset ID and split in configuration.
- Check local disk space and write permissions.
- Review validation error codes and adjust data cleaning rules.

Actions:
- Fix config path and ensure canonical output path exists.
- Re-run ingestion after correcting data anomalies.
- Increase request timeout if network is slow.

**Section sources**
- [src/restaurant_rec/phases/phase1/pipeline.py:48-51](file://src/restaurant_rec/phases/phase1/pipeline.py#L48-L51)
- [src/restaurant_rec/phases/phase1/pipeline.py:68-91](file://src/restaurant_rec/phases/phase1/pipeline.py#L68-L91)
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [tests/test_phase1.py:72-74](file://tests/test_phase1.py#L72-L74)

### Filtering Errors
Symptoms:
- Empty recommendations with specific reasons
- Unexpected empty results despite available data
- Incorrect sorting or ties

Diagnostics:
- Map EmptyReason to user-facing messages and logs.
- Enable rating relaxation and verify delta.
- Inspect masks and shortlist sizes before sorting.

Actions:
- Adjust user preferences (locality/cuisine/budget/rating).
- Increase max_shortlist_candidates.
- Normalize user inputs (case, spacing) before filtering.

**Section sources**
- [src/restaurant_rec/phases/phase4/routes/recommend.py:20-26](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L20-L26)
- [src/restaurant_rec/phases/phase2/filter.py:127-131](file://src/restaurant_rec/phases/phase2/filter.py#L127-L131)
- [src/restaurant_rec/phases/phase2/filter.py:149-157](file://src/restaurant_rec/phases/phase2/filter.py#L149-L157)

### LLM API Problems
Symptoms:
- Immediate runtime error about missing API key
- Empty LLM responses
- JSON parsing errors
- Hallucinated restaurant IDs

Diagnostics:
- Confirm environment variables are loaded from .env or .evn.
- Run targeted integration tests to validate connectivity.
- Inspect raw LLM output and parsed JSON structure.
- Log warnings when IDs are not found in catalog.

Actions:
- Set GROQ_API_KEY (or XAI_API_KEY) and restart.
- Reduce max_tokens and retry with backoff.
- Implement retry with jitter and circuit breaker.
- On failure, rely on fallback sorted shortlist.

**Section sources**
- [src/restaurant_rec/phases/phase3/groq_client.py:11-17](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L17)
- [src/restaurant_rec/phases/phase3/groq_client.py:28-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L28-L37)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:50-56](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L56)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:65-66](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L65-L66)
- [tests/test_groq_integration.py:24-27](file://tests/test_groq_integration.py#L24-L27)
- [tests/test_groq_integration.py:30-41](file://tests/test_groq_integration.py#L30-L41)

### API Service Issues
Symptoms:
- Health check fails at startup
- CORS errors in browser
- 404 for static assets
- Exceptions during recommendation

Diagnostics:
- Check server logs for catalog load exceptions.
- Verify CORS origins list matches client origin.
- Confirm static directory exists and is mounted.
- Use GET /health to validate readiness.

Actions:
- Ensure Phase 1 produced the catalog file before starting API.
- Add client origin to config.api.cors_origins.
- Fix static path or mount configuration.
- Wrap route logic with robust error handling and fallbacks.

**Section sources**
- [src/restaurant_rec/phases/phase4/app.py:21-35](file://src/restaurant_rec/phases/phase4/app.py#L21-L35)
- [src/restaurant_rec/phases/phase4/app.py:47-54](file://src/restaurant_rec/phases/phase4/app.py#L47-L54)
- [src/restaurant_rec/phases/phase4/app.py:56-59](file://src/restaurant_rec/phases/phase4/app.py#L56-L59)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-47](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L47)

### Environment-Specific Troubleshooting
Windows:
- Use PowerShell and ensure virtual environment activation script path is correct.
- Verify Python interpreter path and script entry points.

Linux/macOS:
- Confirm executable permissions for CLI entry point.
- Check shell PATH and PYTHONPATH for tests.

Containerization:
- Mount data/processed directory as persistent volume.
- Set environment variables via secrets or configmaps.
- Expose port 8000 and configure health probes.

**Section sources**
- [README.md:7-12](file://README.md#L7-L12)
- [pyproject.toml:22-24](file://pyproject.toml#L22-L24)

### Configuration Validation Errors
Symptoms:
- Unexpected defaults or missing fields
- Type coercion failures
- Path resolution errors

Diagnostics:
- Load config from YAML and validate with Pydantic models.
- Resolve paths relative to working directory.
- Print effective config for verification.

Actions:
- Correct typos in config.yaml and reload.
- Provide explicit paths for processed catalog.
- Align prompt_version and display_top_k with expectations.

**Section sources**
- [src/restaurant_rec/config.py:48-57](file://src/restaurant_rec/config.py#L48-L57)
- [src/restaurant_rec/config.py:60-65](file://src/restaurant_rec/config.py#L60-L65)
- [config.yaml:1-27](file://config.yaml#L1-L27)

### Dependency Conflicts and Version Compatibility
Symptoms:
- Import errors or incompatible versions
- Runtime warnings about deprecated APIs

Diagnostics:
- Pin versions in pyproject.toml and use a virtual environment.
- Run tests to detect breaking changes across dependencies.

Actions:
- Upgrade/downgrade dependencies to satisfy minimum versions.
- Freeze lock files in CI/CD environments.
- Reinstall package in development mode after changes.

**Section sources**
- [pyproject.toml:6-17](file://pyproject.toml#L6-L17)
- [pyproject.toml:32-37](file://pyproject.toml#L32-L37)

### Escalation Procedures and Support Resources
Escalation:
- Capture full logs from ingestion, filtering, LLM, and API phases.
- Provide config.yaml and manifest for audit.
- Include reproduction steps and sample inputs.

Support resources:
- Community forums and issue trackers for datasets, pandas, pyarrow, fastapi, groq.
- Groq console and documentation for model availability and quotas.
- Python packaging and environment management guides.

**Section sources**
- [README.md:59-63](file://README.md#L59-L63)

## Conclusion
This guide consolidates actionable troubleshooting steps across all phases of the restaurant recommendation system. By validating configuration, monitoring logs, isolating failures per phase, and applying performance and environment-specific fixes, most issues can be resolved quickly. For persistent problems, escalate with comprehensive artifacts and reproduction details.

## Appendices

### Diagnostic Commands
- Ingestion: [scripts/ingest_zomato.py:14-17](file://scripts/ingest_zomato.py#L14-L17), [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- Tests: [pyproject.toml:32-37](file://pyproject.toml#L32-L37), [tests/test_phase1.py:1-101](file://tests/test_phase1.py#L1-L101), [tests/test_groq_integration.py:1-150](file://tests/test_groq_integration.py#L1-L150)
- API: [src/restaurant_rec/phases/phase4/app.py:56-59](file://src/restaurant_rec/phases/phase4/app.py#L56-L59)

### Configuration Reference
- Paths, dataset, filter, LLM, and API settings: [config.yaml:1-27](file://config.yaml#L1-L27), [src/restaurant_rec/config.py:10-45](file://src/restaurant_rec/config.py#L10-L45)