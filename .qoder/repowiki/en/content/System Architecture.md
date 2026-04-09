# System Architecture

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [phase-wise-architecture.md](file://phase-wise-architecture.md)
- [config.yaml](file://config.yaml)
- [pyproject.toml](file://pyproject.toml)
- [src/restaurant_rec/config.py](file://src/restaurant_rec/config.py)
- [src/restaurant_rec/phases/phase1/pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [src/restaurant_rec/phases/phase1/ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)
- [src/restaurant_rec/phases/phase2/filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [src/restaurant_rec/phases/phase2/catalog_loader.py](file://src/restaurant_rec/phases/phase2/catalog_loader.py)
- [src/restaurant_rec/phases/phase3/groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [src/restaurant_rec/phases/phase3/models.py](file://src/restaurant_rec/phases/phase3/models.py)
- [src/restaurant_rec/phases/phase4/app.py](file://src/restaurant_rec/phases/phase4/app.py)
- [src/restaurant_rec/phases/phase4/routes/recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [frontend/components/ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)
- [web/index.html](file://web/index.html)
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
This document describes the multi-phase restaurant recommendation system architecture. The system is designed as a read-heavy pipeline with five phases:
- Phase 1: Data Ingestion (offline)
- Phase 2: Filtering Engine (deterministic, in-memory)
- Phase 3: LLM Orchestration (Groq)
- Phase 4: API Services (FastAPI)
- Phase 5: Quality Assurance (caching, logging, testing, deployment discipline)

It emphasizes reproducible offline ingestion, a canonical Parquet catalog, deterministic filtering, structured LLM prompting, and robust API responses with graceful fallbacks. The frontend integrates with both a static web UI and a Next.js UI.

## Project Structure
The repository is organized around a Python package with modular phases and a frontend split into static HTML/CSS/JS and Next.js.

```mermaid
graph TB
subgraph "Root"
CFG["config.yaml"]
PY["pyproject.toml"]
RD["README.md"]
PWA["phase-wise-architecture.md"]
end
subgraph "Python Package"
SRC["src/restaurant_rec/"]
CFGPY["config.py"]
PH1["phases/phase1/"]
PH2["phases/phase2/"]
PH3["phases/phase3/"]
PH4["phases/phase4/"]
end
subgraph "Data"
RAW["data/raw/"]
PROC["data/processed/"]
end
subgraph "Frontend"
WEB["web/"]
NEXT["frontend/"]
end
subgraph "Tests"
TST["tests/"]
end
SRC --> CFGPY
PH1 --> CFGPY
PH2 --> CFGPY
PH3 --> CFGPY
PH4 --> CFGPY
PROC --> PH4
WEB --> PH4
NEXT --> PH4
TST --> PH1
TST --> PH2
TST --> PH3
```

**Diagram sources**
- [pyproject.toml:1-38](file://pyproject.toml#L1-L38)
- [src/restaurant_rec/config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [config.yaml:1-27](file://config.yaml#L1-L27)

**Section sources**
- [README.md:37-48](file://README.md#L37-L48)
- [phase-wise-architecture.md:49-82](file://phase-wise-architecture.md#L49-L82)

## Core Components
- Configuration Management: Centralized YAML config with typed Pydantic models; resolved paths and defaults.
- Phase 1 Ingestion: Loads dataset, transforms to canonical records, validates, de-duplicates IDs, writes Parquet and manifest.
- Phase 2 Filtering: Deterministic, in-memory filtering with explainable empty reasons and optional relax policy.
- Phase 3 LLM Orchestration: Groq client wrapper, structured prompt orchestration, JSON parsing, and fallback logic.
- Phase 4 API Services: FastAPI app with startup catalog load, CORS, discovery endpoints, and recommendation endpoint with graceful fallback.
- Frontend: Static web UI and Next.js UI consuming the API.

**Section sources**
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase2/filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [src/restaurant_rec/phases/phase3/groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- [src/restaurant_rec/phases/phase4/app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)

## Architecture Overview
The system follows a logical offline/online separation. Offline ingestion produces a canonical Parquet catalog consumed at startup by the online FastAPI process. Requests flow through filtering and optional LLM ranking, then merge authoritative catalog fields for the response.

```mermaid
flowchart TB
subgraph "Offline"
HF["Hugging Face Dataset"]
ING["Phase 1 Pipeline<br/>Parquet + Manifest"]
end
subgraph "Online"
LD["Catalog Loader<br/>Parquet -> DataFrame"]
API["FastAPI App<br/>Startup Load"]
F["Phase 2 Filter<br/>Deterministic"]
G["Phase 3 Groq Client<br/>Structured Prompt"]
end
subgraph "Clients"
WEB["Static Web UI"]
NEXT["Next.js UI"]
end
HF --> ING --> ING
ING --> LD --> API
API --> F --> G
WEB --> API
NEXT --> API
```

**Diagram sources**
- [phase-wise-architecture.md:49-82](file://phase-wise-architecture.md#L49-L82)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase2/catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [src/restaurant_rec/phases/phase4/app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)

## Detailed Component Analysis

### Phase 1: Data Ingestion
Responsibilities:
- Load dataset from Hugging Face.
- Transform raw rows to canonical records.
- Validate rows and track drop reasons.
- Disambiguate duplicate IDs.
- Write Parquet and an ingest manifest.

Key implementation patterns:
- Iterative mapping and validation per row.
- Git SHA capture for provenance.
- Dry-run mode to preview without writing.

```mermaid
sequenceDiagram
participant CLI as "CLI"
participant Pipe as "run_ingest()"
participant HF as "load_hf_dataset()"
participant Map as "raw_row_to_record()"
participant Val as "validation_error_code()"
participant Dedup as "disambiguate_duplicate_ids()"
participant FS as "Parquet + Manifest"
CLI->>Pipe : invoke with config
Pipe->>HF : load dataset
HF-->>Pipe : Dataset
Pipe->>Map : iterate rows
Map->>Val : validate record
Val-->>Map : error code or ok
Map-->>Pipe : canonical records
Pipe->>Dedup : resolve duplicates
Dedup-->>Pipe : unique records
Pipe->>FS : write Parquet + manifest
Pipe-->>CLI : report
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase1/ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)

**Section sources**
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase1/ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)
- [README.md:32-36](file://README.md#L32-L36)

### Phase 2: Filtering Engine
Responsibilities:
- Apply deterministic filters: location, cuisine, rating, budget.
- Produce a shortlist capped by configuration.
- Provide machine-readable empty reasons.
- Optional relax policy for minimum rating.

Processing logic:
- Normalize and match locality and cuisine.
- Strict budget filtering (policy documented).
- Sort by rating and votes, then cap shortlist.

```mermaid
flowchart TD
Start(["Start filter_restaurants"]) --> Loc["Normalize user locality"]
Loc --> MaskLoc["Build locality mask"]
MaskLoc --> AfterLoc{"Any matches?"}
AfterLoc --> |No| ReturnLoc["Return NO_LOCALITY_MATCH"]
AfterLoc --> |Yes| Cuisine["Build cuisine mask"]
Cuisine --> AfterCui{"Any matches?"}
AfterCui --> |No| ReturnCui["Return NO_CUISINE_MATCH"]
AfterCui --> |Yes| Rating["Apply min_rating"]
Rating --> AfterRate{"Any matches?"}
AfterRate --> |No & relax disabled| ReturnRate["Return NO_RATING_MATCH"]
AfterRate --> |No & relax enabled| Lower["Lower min_rating by delta"]
Lower --> RetryRate["Re-test rating mask"]
RetryRate --> AfterRelaxed{"Any matches?"}
AfterRelaxed --> |No| ReturnRelaxed["Return NO_RATING_MATCH"]
AfterRelaxed --> |Yes| Budget["Apply budget mask"]
Budget --> AfterBud{"Any matches?"}
AfterBud --> |No| ReturnBud["Return NO_BUDGET_MATCH"]
AfterBud --> Sort["Sort by rating, votes"]
Sort --> Cap["Cap to max_shortlist_candidates"]
Cap --> Done(["Return FilterResult"])
```

**Diagram sources**
- [src/restaurant_rec/phases/phase2/filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)

**Section sources**
- [src/restaurant_rec/phases/phase2/filter.py:18-37](file://src/restaurant_rec/phases/phase2/filter.py#L18-L37)
- [src/restaurant_rec/phases/phase2/filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [phase-wise-architecture.md:272-286](file://phase-wise-architecture.md#L272-L286)

### Phase 3: LLM Orchestration (Groq)
Responsibilities:
- Initialize Groq client from environment.
- Render structured prompts with shortlist and preferences.
- Call LLM, parse JSON, and handle degraded paths.
- Merge LLM output with canonical catalog fields.

Integration patterns:
- Environment-based API key loading.
- Structured Pydantic models for response validation.
- Fallback to rating-based ordering on failures.

```mermaid
sequenceDiagram
participant API as "recommend()"
participant F as "filter_restaurants()"
participant G as "rank_shortlist_with_groq()"
participant GC as "Groq Client"
participant M as "merge + validation"
API->>F : shortlist
F-->>API : FilterResult
alt shortlist empty
API-->>API : build empty response
else shortlist non-empty
API->>G : shortlist + prefs + config
G->>GC : chat.completions.create()
GC-->>G : response content
G->>G : parse + validate JSON
G-->>API : LlmRecommendationResponse
API->>M : merge with catalog rows
M-->>API : items + summary
end
API-->>API : return response
```

**Diagram sources**
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [src/restaurant_rec/phases/phase3/groq_client.py:20-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L38)
- [src/restaurant_rec/phases/phase3/models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)

**Section sources**
- [src/restaurant_rec/phases/phase3/groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- [src/restaurant_rec/phases/phase3/models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- [phase-wise-architecture.md:330-421](file://phase-wise-architecture.md#L330-L421)

### Phase 4: API Services (FastAPI)
Responsibilities:
- Startup lifecycle: load config and Parquet catalog.
- Expose health, discovery, and recommendation endpoints.
- Graceful fallback when LLM calls fail.
- Serve static UI and proxy Next.js in development.

```mermaid
classDiagram
class AppConfig {
+paths
+dataset
+filter
+llm
+api
}
class CatalogLoader {
+load_catalog(path) DataFrame
}
class FastAPIApp {
+lifespan()
+health()
+mount_static()
}
class RecommendRouter {
+POST /api/v1/recommend
+fallback_recommendation()
}
AppConfig <.. CatalogLoader : "used by"
CatalogLoader <.. FastAPIApp : "called at startup"
FastAPIApp --> RecommendRouter : "include router"
```

**Diagram sources**
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [src/restaurant_rec/phases/phase2/catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [src/restaurant_rec/phases/phase4/app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L125)

**Section sources**
- [src/restaurant_rec/phases/phase4/app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L125)
- [phase-wise-architecture.md:424-480](file://phase-wise-architecture.md#L424-L480)

### Phase 5: Quality Assurance
Responsibilities:
- Caching: LRU cache key includes canonical preferences, shortlist IDs, prompt version, and model.
- Logging: Structured request logs with timing and outcome.
- Testing: Unit tests per phase, integration tests for Groq, and OpenAPI coverage.
- Deployment: Container image build, secret management, health checks, and rolling restart on catalog updates.

Operational guidance:
- Cache TTL short for demos to avoid stale catalog confusion.
- Rate limit public endpoints and validate/bound free-text inputs.

**Section sources**
- [phase-wise-architecture.md:482-536](file://phase-wise-architecture.md#L482-L536)

### Conceptual Overview
High-level runtime flow from request to response.

```mermaid
sequenceDiagram
participant U as "User"
participant API as "FastAPI"
participant F as "Filter"
participant G as "Groq"
participant C as "Catalog"
U->>API : POST /api/v1/recommend
API->>F : filter_restaurants(catalog, prefs)
F->>C : read rows
F-->>API : FilterResult
alt shortlist empty
API-->>U : items=[], summary, meta
else shortlist non-empty
API->>G : rank_shortlist_with_groq()
G-->>API : LLM JSON
API->>API : merge catalog fields
API-->>U : items + summary + meta
end
```

**Diagram sources**
- [phase-wise-architecture.md:88-111](file://phase-wise-architecture.md#L88-L111)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)

## Dependency Analysis
Module-level dependencies and coupling.

```mermaid
graph LR
CFG["config.py"] --> PH1["phase1/*"]
CFG --> PH2["phase2/*"]
CFG --> PH3["phase3/*"]
CFG --> PH4["phase4/*"]
PH1 --> PH4
PH2 --> PH4
PH3 --> PH4
APP["phase4/app.py"] --> DISC["routes/discovery.py"]
APP --> REC["routes/recommend.py"]
REC --> FILT["phase2/filter.py"]
REC --> GROC["phase3/groq_client.py"]
REC --> MODELS["phase4/models.py"]
```

**Diagram sources**
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [src/restaurant_rec/phases/phase4/app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L125)
- [src/restaurant_rec/phases/phase2/filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [src/restaurant_rec/phases/phase3/groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)

**Section sources**
- [pyproject.toml:7-17](file://pyproject.toml#L7-L17)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)

## Performance Considerations
- Catalog size: For catalogs under ~200k rows, in-memory filtering is sufficient; consider Polars lazy scans or pre-indexing for larger catalogs.
- Shortlist sizing: Bound by configuration to keep LLM input small and predictable.
- I/O: Parquet reads are efficient; ensure catalog is loaded once at startup.
- LLM costs: Control prompt size, tokens, and caching to manage expenses.
- Frontend: Static site served by FastAPI static files; Next.js proxies API calls in development.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and remedies:
- Missing catalog file: Ensure Phase 1 ingestion completed and catalog path is correct.
- Missing Groq API key: Set environment variable; the client raises a clear error if absent.
- LLM failures: API falls back to rating-based ordering; inspect logs for degraded flag.
- CORS errors: Verify allowed origins in config.
- Empty results: Inspect empty reason codes and adjust preferences.

**Section sources**
- [src/restaurant_rec/phases/phase2/catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [src/restaurant_rec/phases/phase3/groq_client.py:11-18](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L18)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:50-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L57)
- [config.yaml:23-27](file://config.yaml#L23-L27)

## Conclusion
The system is designed for reliability and observability: offline ingestion ensures deterministic artifacts, in-memory filtering guarantees determinism, structured LLM prompting improves grounding, and the API provides graceful fallbacks. Configuration-driven tuning and comprehensive testing support iterative improvement and safe deployments.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Configuration Reference
- Central YAML config defines paths, dataset source, filter caps, LLM provider/model/temperature/max tokens, and API CORS origins.
- Typed Pydantic models enforce schema and defaults.

**Section sources**
- [config.yaml:1-27](file://config.yaml#L1-L27)
- [src/restaurant_rec/config.py:10-66](file://src/restaurant_rec/config.py#L10-L66)

### Infrastructure and Deployment Topology
- Offline: Python environment with dataset libraries; runs ingestion script to produce Parquet and manifest.
- Online: FastAPI process with startup catalog load; serves static UI and exposes REST endpoints.
- Secrets: Groq API key from environment; ensure not committed.
- Frontend: Static web UI mounted under FastAPI; Next.js consumes the same API via proxy.

**Section sources**
- [README.md:14-31](file://README.md#L14-L31)
- [src/restaurant_rec/phases/phase4/app.py:47-71](file://src/restaurant_rec/phases/phase4/app.py#L47-L71)
- [phase-wise-architecture.md:463-473](file://phase-wise-architecture.md#L463-L473)

### Frontend Integration
- Static UI: HTML form posts to API; renders results and handles empty states.
- Next.js UI: Client-side form collects preferences; fetches recommendations and displays results.

**Section sources**
- [web/index.html:25-54](file://web/index.html#L25-L54)
- [frontend/components/ConciergeForm.tsx:7-101](file://frontend/components/ConciergeForm.tsx#L7-L101)