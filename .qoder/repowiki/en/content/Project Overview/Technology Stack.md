# Technology Stack

<cite>
**Referenced Files in This Document**
- [pyproject.toml](file://pyproject.toml)
- [config.yaml](file://config.yaml)
- [src/restaurant_rec/config.py](file://src/restaurant_rec/config.py)
- [src/restaurant_rec/phases/phase1/ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)
- [src/restaurant_rec/phases/phase2/catalog_loader.py](file://src/restaurant_rec/phases/phase2/catalog_loader.py)
- [src/restaurant_rec/phases/phase3/groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [src/restaurant_rec/phases/phase4/app.py](file://src/restaurant_rec/phases/phase4/app.py)
- [src/restaurant_rec/phases/phase4/routes/discovery.py](file://src/restaurant_rec/phases/phase4/routes/discovery.py)
- [src/restaurant_rec/phases/phase4/routes/recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [frontend/package.json](file://frontend/package.json)
- [frontend/tsconfig.json](file://frontend/tsconfig.json)
- [frontend/next.config.mjs](file://frontend/next.config.mjs)
- [frontend/components/ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)
- [frontend/app/layout.tsx](file://frontend/app/layout.tsx)
- [frontend/app/page.tsx](file://frontend/app/page.tsx)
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

## Introduction
This document describes the complete technology stack powering the restaurant recommendation system. It covers the backend (Python, FastAPI, Pydantic, Pandas/PyArrow, Groq SDK), the data pipeline (Parquet, Hugging Face datasets), and the frontend (Next.js 14, React, TypeScript, CSS Modules). It also outlines version requirements, compatibility considerations, and the rationale behind each technology choice, along with ecosystem dependencies and their roles in the system architecture.

## Project Structure
The system is organized into three primary layers:
- Backend: Python application with FastAPI, structured into ingestion, filtering, ranking, and API routing phases.
- Data: Catalog ingestion from Hugging Face datasets, transformation to Parquet, and runtime loading via Pandas/PyArrow.
- Frontend: Next.js 14 application with React components, TypeScript, and CSS Modules.

```mermaid
graph TB
subgraph "Backend"
A["FastAPI App<br/>phase4/app.py"]
B["Routes<br/>phase4/routes/discovery.py<br/>phase4/routes/recommend.py"]
C["Config & Validation<br/>src/restaurant_rec/config.py"]
D["Groq Client<br/>phase3/groq_client.py"]
end
subgraph "Data"
E["Hugging Face Datasets<br/>phase1/ingest.py"]
F["Parquet Catalog<br/>phase2/catalog_loader.py"]
G["YAML Config<br/>config.yaml"]
end
subgraph "Frontend"
H["Next.js 14<br/>frontend/package.json"]
I["React Components<br/>frontend/components/ConciergeForm.tsx"]
J["Pages & Layout<br/>frontend/app/page.tsx<br/>frontend/app/layout.tsx"]
end
G --> C
C --> A
E --> F
F --> A
A --> B
B --> D
H --> I
H --> J
I --> H
J --> H
```

**Diagram sources**
- [src/restaurant_rec/phases/phase4/app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [src/restaurant_rec/phases/phase4/routes/discovery.py:1-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L1-L32)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:1-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L1-L125)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [src/restaurant_rec/phases/phase3/groq_client.py:1-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L1-L38)
- [src/restaurant_rec/phases/phase1/ingest.py:1-26](file://src/restaurant_rec/phases/phase1/ingest.py#L1-L26)
- [src/restaurant_rec/phases/phase2/catalog_loader.py:1-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L1-L35)
- [config.yaml:1-28](file://config.yaml#L1-L28)
- [frontend/package.json:1-26](file://frontend/package.json#L1-L26)
- [frontend/components/ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)
- [frontend/app/page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)
- [frontend/app/layout.tsx:1-26](file://frontend/app/layout.tsx#L1-L26)

**Section sources**
- [pyproject.toml:1-38](file://pyproject.toml#L1-L38)
- [config.yaml:1-28](file://config.yaml#L1-L28)
- [src/restaurant_rec/config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [src/restaurant_rec/phases/phase1/ingest.py:1-26](file://src/restaurant_rec/phases/phase1/ingest.py#L1-L26)
- [src/restaurant_rec/phases/phase2/catalog_loader.py:1-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L1-L35)
- [src/restaurant_rec/phases/phase3/groq_client.py:1-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L1-L38)
- [src/restaurant_rec/phases/phase4/app.py:1-71](file://src/restaurant_rec/phases/phase4/app.py#L1-L71)
- [src/restaurant_rec/phases/phase4/routes/discovery.py:1-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L1-L32)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:1-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L1-L125)
- [frontend/package.json:1-26](file://frontend/package.json#L1-L26)
- [frontend/tsconfig.json:1-27](file://frontend/tsconfig.json#L1-L27)
- [frontend/next.config.mjs:1-5](file://frontend/next.config.mjs#L1-L5)
- [frontend/components/ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)
- [frontend/app/layout.tsx:1-26](file://frontend/app/layout.tsx#L1-L26)
- [frontend/app/page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)

## Core Components
- Backend framework: FastAPI for building robust APIs with automatic OpenAPI documentation and dependency injection.
- Configuration management: Pydantic models validated against YAML configuration for type-safe settings.
- Data processing: Pandas for DataFrame transformations and PyArrow for efficient Parquet I/O.
- LLM integration: Groq SDK for chat completions with configurable model, temperature, and timeouts.
- Frontend framework: Next.js 14 with React for server-side rendering and static generation, TypeScript for type safety, and CSS Modules for scoped styling.

Version requirements and compatibility:
- Python: requires >= 3.11 (project-level requirement).
- FastAPI: >= 0.100.0.
- Pydantic: >= 2.0.0.
- Pandas: >= 2.0.0.
- PyArrow: >= 14.0.0.
- Hugging Face datasets: >= 2.16.0.
- Groq SDK: >= 0.4.0.
- Next.js: 14.2.3.
- TypeScript: ^5.
- React: ^18.

Rationale:
- FastAPI offers excellent developer ergonomics, automatic docs, and strong async support suitable for data-heavy APIs.
- Pydantic ensures configuration correctness and simplifies schema evolution.
- Pandas/PyArrow provide performant, ergonomic data manipulation and efficient Parquet serialization.
- Groq SDK enables low-latency LLM inference with straightforward configuration.
- Next.js 14 balances productivity, performance, and modern DX; TypeScript improves reliability; CSS Modules keep styles scoped.

**Section sources**
- [pyproject.toml:6-17](file://pyproject.toml#L6-L17)
- [frontend/package.json:11-24](file://frontend/package.json#L11-L24)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [config.yaml:1-28](file://config.yaml#L1-L28)

## Architecture Overview
The system follows a phased pipeline:
- Phase 1: Load dataset from Hugging Face, validate columns, convert to Pandas, and persist as Parquet.
- Phase 2: Load the canonical Parquet catalog into memory for discovery and filtering.
- Phase 3: Apply LLM ranking via Groq for shortlisted candidates.
- Phase 4: Expose REST endpoints for discovery and recommendation, with CORS and health checks.

```mermaid
sequenceDiagram
participant HF as "Hugging Face Datasets"
participant P1 as "Phase 1 Ingest<br/>ingest.py"
participant FS as "Filesystem<br/>Parquet"
participant P2 as "Phase 2 Loader<br/>catalog_loader.py"
participant API as "FastAPI App<br/>app.py"
participant R1 as "Discovery Routes<br/>discovery.py"
participant R2 as "Recommend Routes<br/>recommend.py"
participant GQ as "Groq Client<br/>groq_client.py"
HF->>P1 : "load_dataset(huggingface_id, split)"
P1->>FS : "write Parquet"
API->>P2 : "load_catalog(processed_catalog)"
API->>R1 : "GET /api/v1/localities, /api/v1/locations"
R1-->>API : "distinct localities/cities"
API->>R2 : "POST /api/v1/recommend"
R2->>P2 : "filter shortlist"
R2->>GQ : "rank shortlist with LLM"
GQ-->>R2 : "ranked recommendations"
R2-->>API : "final ranked items"
API-->>Client : "JSON response"
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)
- [src/restaurant_rec/phases/phase2/catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [src/restaurant_rec/phases/phase4/app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [src/restaurant_rec/phases/phase4/routes/discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [src/restaurant_rec/phases/phase3/groq_client.py:20-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L38)

## Detailed Component Analysis

### Backend Stack
- FastAPI application lifecycle manages configuration and catalog loading, exposes health checks, mounts static assets, and wires routers for discovery and recommendation.
- Routes implement:
  - Discovery: returns unique localities and cities from the catalog.
  - Recommendation: filters candidates, optionally ranks with Groq, merges with catalog data, and returns ranked results with metadata.

```mermaid
classDiagram
class AppConfig {
+PathsConfig paths
+DatasetConfig dataset
+FilterConfig filter
+LlmConfig llm
+ApiConfig api
}
class PathsConfig {
+string processed_catalog
+string? raw_snapshot
}
class DatasetConfig {
+string huggingface_id
+string split
}
class FilterConfig {
+int max_shortlist_candidates
+bool min_rating_relax_enabled
+float min_rating_relax_delta
}
class LlmConfig {
+string provider
+string model
+float temperature
+int max_tokens
+int request_timeout_seconds
+string prompt_version
+int display_top_k
}
class ApiConfig {
+string[] cors_origins
}
AppConfig --> PathsConfig
AppConfig --> DatasetConfig
AppConfig --> FilterConfig
AppConfig --> LlmConfig
AppConfig --> ApiConfig
```

**Diagram sources**
- [src/restaurant_rec/config.py:10-46](file://src/restaurant_rec/config.py#L10-L46)

**Section sources**
- [src/restaurant_rec/phases/phase4/app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)
- [src/restaurant_rec/phases/phase4/routes/discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)

### Data Stack
- Configuration-driven ingestion: YAML defines dataset identifiers and splits, while Pydantic models enforce schema and defaults.
- Ingestion pipeline: loads dataset from Hugging Face, validates required columns, converts to Pandas DataFrame, and persists as Parquet.
- Runtime catalog loading: reads Parquet via PyArrow/Pandas, validates required columns, and exposes a DataFrame to route handlers.

```mermaid
flowchart TD
Start(["Start"]) --> LoadCfg["Load YAML config<br/>config.yaml"]
LoadCfg --> ValidateCfg["Pydantic models<br/>config.py"]
ValidateCfg --> LoadHF["load_dataset()<br/>phase1/ingest.py"]
LoadHF --> CheckCols{"Required columns present?"}
CheckCols --> |No| Error["Raise ValueError"]
CheckCols --> |Yes| ToDF["to_pandas()<br/>phase1/ingest.py"]
ToDF --> WriteParquet["Write Parquet<br/>catalog_loader.py"]
WriteParquet --> LoadCatalog["load_catalog()<br/>catalog_loader.py"]
LoadCatalog --> Ready(["DataFrame ready for routes"])
```

**Diagram sources**
- [config.yaml:1-28](file://config.yaml#L1-L28)
- [src/restaurant_rec/config.py:48-66](file://src/restaurant_rec/config.py#L48-L66)
- [src/restaurant_rec/phases/phase1/ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)
- [src/restaurant_rec/phases/phase2/catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)

**Section sources**
- [config.yaml:1-28](file://config.yaml#L1-L28)
- [src/restaurant_rec/config.py:48-66](file://src/restaurant_rec/config.py#L48-L66)
- [src/restaurant_rec/phases/phase1/ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)
- [src/restaurant_rec/phases/phase2/catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)

### LLM Integration with Groq
- Client initialization enforces presence of API keys via environment helpers.
- Chat completion requests use configured model, temperature, and token limits from the LLM configuration.
- Recommendation route falls back to rating-based ordering if LLM calls fail.

```mermaid
sequenceDiagram
participant Rec as "Recommend Route"
participant GC as "Groq Client"
participant API as "Groq API"
Rec->>GC : "chat_completion(messages, llm)"
GC->>GC : "get_client()"
GC->>API : "chat.completions.create(model, messages, temperature, max_tokens)"
API-->>GC : "response"
GC-->>Rec : "content"
Rec-->>Rec : "merge with catalog, sort, return"
```

**Diagram sources**
- [src/restaurant_rec/phases/phase3/groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:49-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L49-L57)

**Section sources**
- [src/restaurant_rec/phases/phase3/groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:49-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L49-L57)

### Frontend Stack
- Next.js 14 application with strict TypeScript compiler options, bundler module resolution, and CSS Modules for component styling.
- React components encapsulate UI logic; pages assemble layouts and navigation.
- Styling uses CSS Modules to scope styles per component.

```mermaid
graph LR
A["Next.js 14<br/>package.json"] --> B["React Components<br/>ConciergeForm.tsx"]
A --> C["Pages & Layout<br/>page.tsx, layout.tsx"]
B --> D["CSS Modules<br/>ConciergeForm.module.css"]
C --> E["Global CSS<br/>app/globals.css"]
```

**Diagram sources**
- [frontend/package.json:11-24](file://frontend/package.json#L11-L24)
- [frontend/components/ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)
- [frontend/app/page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)
- [frontend/app/layout.tsx:1-26](file://frontend/app/layout.tsx#L1-L26)

**Section sources**
- [frontend/package.json:1-26](file://frontend/package.json#L1-L26)
- [frontend/tsconfig.json:1-27](file://frontend/tsconfig.json#L1-L27)
- [frontend/next.config.mjs:1-5](file://frontend/next.config.mjs#L1-L5)
- [frontend/components/ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)
- [frontend/app/layout.tsx:1-26](file://frontend/app/layout.tsx#L1-L26)
- [frontend/app/page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)

## Dependency Analysis
- Backend dependencies pinned via pyproject.toml ensure reproducible environments and consistent feature sets.
- Frontend dependencies pinned via package.json ensure predictable builds and DX.
- Configuration drives runtime behavior for data paths, dataset identifiers, filtering thresholds, LLM parameters, and API CORS policies.

```mermaid
graph TB
P["pyproject.toml"] --> D1["FastAPI"]
P --> D2["Pydantic"]
P --> D3["Pandas"]
P --> D4["PyArrow"]
P --> D5["datasets"]
P --> D6["groq"]
P --> D7["pyyaml"]
P --> D8["uvicorn"]
F["frontend/package.json"] --> F1["Next.js 14"]
F --> F2["React 18"]
F --> F3["TypeScript 5"]
F --> F4["@types/*"]
```

**Diagram sources**
- [pyproject.toml:7-17](file://pyproject.toml#L7-L17)
- [frontend/package.json:11-24](file://frontend/package.json#L11-L24)

**Section sources**
- [pyproject.toml:1-38](file://pyproject.toml#L1-L38)
- [frontend/package.json:1-26](file://frontend/package.json#L1-L26)

## Performance Considerations
- Prefer Parquet over CSV for large catalogs to reduce I/O and improve parsing speed.
- Use PyArrow-backed Parquet for zero-copy reads and columnar projections where applicable.
- Keep shortlist sizes bounded by configuration to limit downstream LLM costs and latency.
- Configure appropriate timeouts and token limits for LLM calls to avoid long blocking operations.
- Enable CORS only for trusted origins to minimize overhead and security risk.
- Use Next.js static generation and caching strategies to optimize frontend delivery.

## Troubleshooting Guide
- Missing API key for Groq: ensure environment variables are set; the client raises a clear error if absent.
- Catalog not found or invalid columns: verify the Parquet path and required columns; the loader validates presence and raises descriptive errors.
- LLM failures: the recommendation route falls back to rating-based ordering and marks degraded mode for observability.
- Health check failures: confirm ingestion phase completed and catalog loaded during app startup.

**Section sources**
- [src/restaurant_rec/phases/phase3/groq_client.py:11-17](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L17)
- [src/restaurant_rec/phases/phase2/catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:50-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L57)
- [src/restaurant_rec/phases/phase4/app.py:27-33](file://src/restaurant_rec/phases/phase4/app.py#L27-L33)

## Conclusion
The restaurant recommendation system leverages a cohesive stack: FastAPI for a robust backend, Pydantic for configuration safety, Pandas/PyArrow for efficient data processing, and Groq for LLM ranking. The frontend is built with Next.js 14, React, TypeScript, and CSS Modules to deliver a modern, type-safe user experience. Together, these technologies enable a scalable, maintainable, and performant solution for AI-powered restaurant discovery.