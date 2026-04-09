# Project Overview

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [phase-wise-architecture.md](file://phase-wise-architecture.md)
- [problemstatement.md](file://problemstatement.md)
- [config.yaml](file://config.yaml)
- [pyproject.toml](file://pyproject.toml)
- [src/restaurant_rec/config.py](file://src/restaurant_rec/config.py)
- [src/restaurant_rec/phases/phase1/cli.py](file://src/restaurant_rec/phases/phase1/cli.py)
- [src/restaurant_rec/phases/phase1/pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [src/restaurant_rec/phases/phase2/filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [src/restaurant_rec/phases/phase3/groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [src/restaurant_rec/phases/phase3/rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [src/restaurant_rec/phases/phase4/app.py](file://src/restaurant_rec/phases/phase4/app.py)
- [src/restaurant_rec/phases/phase4/routes/recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [src/restaurant_rec/phases/phase4/routes/discovery.py](file://src/restaurant_rec/phases/phase4/routes/discovery.py)
- [src/restaurant_rec/phases/phase4/models.py](file://src/restaurant_rec/phases/phase4/models.py)
- [scripts/ingest_zomato.py](file://scripts/ingest_zomato.py)
- [frontend/components/ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)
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
This project is an AI-powered restaurant recommendation system built around a five-phase data processing pipeline. It transforms the Zomato-style dataset from Hugging Face into a canonical catalog, applies deterministic filtering based on user preferences, and leverages an LLM (Groq) to rank and explain recommendations. The system is designed to be read-heavy and offline-first: ingestion runs once (or on schedule) to produce a stable catalog, while online requests validate preferences, filter to a bounded shortlist, call the LLM, and merge authoritative catalog data with LLM outputs for display.

The system supports both a static web UI and a Next.js frontend, with a FastAPI backend exposing discovery and recommendation endpoints. Configuration is centralized via a YAML file and shared models, and the LLM integration is encapsulated behind a client that reads the API key from environment variables.

## Project Structure
The repository is organized into logical phases and frontends:
- data/: ingested artifacts and manifests
- scripts/: ingestion CLI entrypoint
- src/restaurant_rec/: Python package with phase modules
- frontend/: Next.js UI components
- web/: static HTML/CSS/JS UI
- Root configs: README, architecture spec, problem statement, config, and project metadata

```mermaid
graph TB
subgraph "Root"
R1["README.md"]
R2["phase-wise-architecture.md"]
R3["problemstatement.md"]
R4["config.yaml"]
R5["pyproject.toml"]
end
subgraph "Data"
D1["data/raw/"]
D2["data/processed/"]
end
subgraph "Scripts"
S1["scripts/ingest_zomato.py"]
end
subgraph "Backend (Python)"
P1["src/restaurant_rec/config.py"]
P2["src/restaurant_rec/phases/phase1/*"]
P3["src/restaurant_rec/phases/phase2/*"]
P4["src/restaurant_rec/phases/phase3/*"]
P5["src/restaurant_rec/phases/phase4/*"]
end
subgraph "Frontends"
F1["frontend/components/ConciergeForm.tsx"]
F2["web/index.html"]
end
R1 --> S1
R4 --> P1
S1 --> P2
P2 --> D2
P3 --> P4
P4 --> P5
P5 --> F1
P5 --> F2
```

**Diagram sources**
- [README.md:1-64](file://README.md#L1-L64)
- [phase-wise-architecture.md:1-607](file://phase-wise-architecture.md#L1-L607)
- [config.yaml:1-27](file://config.yaml#L1-L27)
- [pyproject.toml:1-38](file://pyproject.toml#L1-L38)

**Section sources**
- [README.md:37-48](file://README.md#L37-L48)
- [phase-wise-architecture.md:49-82](file://phase-wise-architecture.md#L49-L82)

## Core Components
- Configuration and paths: Centralized via a typed configuration model that loads YAML and resolves file paths.
- Phase 1 (Ingestion): Loads the Hugging Face dataset, normalizes and validates rows, disambiguates IDs, writes a canonical Parquet catalog, and emits a manifest.
- Phase 2 (Filtering): Converts user preferences into a typed model, applies deterministic filters (location, cuisine, rating, budget), sorts by relevance, and caps the shortlist size.
- Phase 3 (Groq LLM): Renders a structured prompt with user preferences and shortlist, calls the Groq API, parses and validates the response, and merges with catalog data.
- Phase 4 (API and UI): FastAPI app with discovery endpoints and a recommendation endpoint; serves static UI and proxies to the backend for Next.js.
- Frontend: Next.js components and a static web app for user input and result display.

**Section sources**
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase2/filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [src/restaurant_rec/phases/phase3/rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [src/restaurant_rec/phases/phase4/app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)
- [frontend/components/ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)

## Architecture Overview
The system follows a read-heavy, offline-first pipeline:
- Offline: Load dataset → canonical catalog (Parquet) + manifest
- Online: Load catalog at startup → validate preferences → filter → shortlist → prompt + LLM → parse + merge → response → UI

```mermaid
flowchart TB
subgraph "Offline"
HF["Hugging Face dataset"]
ING["Phase 1: Ingest + validate + transform"]
CAT["Parquet catalog<br/>+ manifest"]
HF --> ING --> CAT
end
subgraph "Online"
APP["FastAPI app"]
DISC["Discovery endpoints"]
REC["Recommend endpoint"]
FILT["Phase 2: Filter"]
GROQ["Phase 3: Groq client"]
CAT2["In-memory catalog"]
CAT2 --> FILT
APP --> DISC
APP --> REC
REC --> FILT
REC --> GROQ
FILT --> REC
end
subgraph "UI"
WEB["Static web UI"]
NEXT["Next.js UI"]
end
WEB --> APP
NEXT --> APP
```

**Diagram sources**
- [phase-wise-architecture.md:49-82](file://phase-wise-architecture.md#L49-L82)
- [src/restaurant_rec/phases/phase4/app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [src/restaurant_rec/phases/phase4/routes/discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)

## Detailed Component Analysis

### Five-Phase Pipeline
- Phase 1: Catalog creation
  - Loads dataset, selects and renames columns, validates rows, normalizes text, generates stable IDs, and writes Parquet plus a manifest.
- Phase 2: Preferences and filtering
  - Validates user preferences, filters deterministically, and produces a shortlist capped by configuration.
- Phase 3: Groq integration
  - Builds a structured prompt, calls Groq, parses and validates JSON, and merges with catalog data.
- Phase 4: API and UI
  - Exposes discovery and recommendation endpoints, loads the catalog at startup, and serves UI assets.
- Phase 5: Hardening
  - Caching, structured logging, testing, and deployment guidance.

```mermaid
flowchart TD
A["User preferences"] --> B["Phase 2: Filter"]
B --> C{"Shortlist empty?"}
C --> |Yes| D["Return empty items + summary"]
C --> |No| E["Phase 3: Groq ranking + parse"]
E --> F["Merge with catalog"]
F --> G["Return items + summary + meta"]
```

**Diagram sources**
- [phase-wise-architecture.md:86-111](file://phase-wise-architecture.md#L86-L111)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)

**Section sources**
- [phase-wise-architecture.md:170-250](file://phase-wise-architecture.md#L170-L250)
- [phase-wise-architecture.md:252-328](file://phase-wise-architecture.md#L252-L328)
- [phase-wise-architecture.md:330-422](file://phase-wise-architecture.md#L330-L422)
- [phase-wise-architecture.md:424-480](file://phase-wise-architecture.md#L424-L480)
- [phase-wise-architecture.md:482-537](file://phase-wise-architecture.md#L482-L537)

### Technology Stack
- Backend: Python with FastAPI, Pydantic, pandas, PyArrow, YAML, dotenv, Groq SDK, Uvicorn
- Frontend: Next.js (TypeScript) and a static web app
- Data: Hugging Face dataset, Parquet catalog, YAML config
- LLM: Groq (via Groq API)

**Section sources**
- [pyproject.toml:7-17](file://pyproject.toml#L7-L17)
- [phase-wise-architecture.md:315-332](file://phase-wise-architecture.md#L315-L332)

### Practical Example: Complete Recommendation Workflow
- Step 1: Ingest the dataset
  - Run the ingestion CLI to produce the canonical catalog and manifest.
- Step 2: Start the backend
  - The FastAPI app loads the catalog at startup and exposes endpoints.
- Step 3: Discover localities
  - Call the discovery endpoint to populate the UI dropdown.
- Step 4: Submit preferences
  - POST preferences to the recommendation endpoint.
- Step 5: Receive ranked results
  - The backend filters, optionally calls Groq, merges with catalog data, and returns items with explanations.

```mermaid
sequenceDiagram
participant U as "User"
participant UI as "Frontend"
participant API as "FastAPI"
participant FILT as "Filter"
participant G as "Groq"
participant CAT as "Catalog"
U->>UI : "Enter preferences"
UI->>API : "GET /api/v1/localities"
API->>CAT : "Read distinct localities"
CAT-->>API : "Localities list"
API-->>UI : "Localities list"
UI->>API : "POST /api/v1/recommend {preferences}"
API->>FILT : "filter_restaurants(catalog, prefs)"
FILT->>CAT : "Read filtered rows"
CAT-->>FILT : "Shortlist"
FILT-->>API : "Shortlist + empty_reason"
alt "Shortlist empty"
API-->>UI : "Empty items + summary"
else "Shortlist non-empty"
API->>G : "chat.completions.create(prompt)"
G-->>API : "LLM JSON + explanation"
API-->>UI : "Items + summary + meta"
end
```

**Diagram sources**
- [phase-wise-architecture.md:86-111](file://phase-wise-architecture.md#L86-L111)
- [src/restaurant_rec/phases/phase4/routes/discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [src/restaurant_rec/phases/phase3/rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)

**Section sources**
- [README.md:16-31](file://README.md#L16-L31)
- [src/restaurant_rec/phases/phase4/app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)

### Configuration Reference
- Paths: catalog location and optional raw snapshot
- Dataset: Hugging Face dataset identifier and split
- Filter: maximum shortlist candidates and optional rating relaxation
- LLM: provider, model, temperature, max tokens, request timeout, prompt version, and display top-K
- API: CORS origins

**Section sources**
- [config.yaml:1-27](file://config.yaml#L1-L27)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)

## Architecture Overview
The logical architecture separates offline data preparation from online inference and presentation.

```mermaid
graph TB
subgraph "Offline"
HF["HF dataset"]
ING["Ingest pipeline"]
PCAT["Parquet catalog"]
end
subgraph "Online"
APP["FastAPI app"]
LD["Catalog loader"]
FILT["Filter engine"]
LLM["Groq client"]
ORC["Recommend orchestrator"]
end
subgraph "Clients"
WEB["Static web UI"]
NEXT["Next.js UI"]
end
HF --> ING --> PCAT
PCAT --> LD --> FILT --> ORC
APP --> ORC
ORC --> LLM
WEB --> APP
NEXT --> APP
```

**Diagram sources**
- [phase-wise-architecture.md:49-82](file://phase-wise-architecture.md#L49-L82)
- [src/restaurant_rec/phases/phase4/app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)

## Detailed Component Analysis

### Phase 1: Catalog Ingestion
- Responsibilities: dataset load, column mapping, validation, normalization, ID generation, de-duplication, Parquet write, manifest generation
- Outputs: canonical Parquet catalog and an ingest manifest

```mermaid
flowchart TD
A["Load HF dataset"] --> B["Select + rename columns"]
B --> C["Validate rows"]
C --> D["Normalize text + cuisines"]
D --> E["Disambiguate duplicate IDs"]
E --> F["Write Parquet"]
E --> G["Write manifest"]
```

**Diagram sources**
- [phase-wise-architecture.md:170-250](file://phase-wise-architecture.md#L170-L250)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)

**Section sources**
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)

### Phase 2: Preferences and Filtering
- Responsibilities: typed preferences, deterministic filters, shortlist sorting, and empty reason codes
- Guarantees: determinism, bounded input to LLM, and explainable empties

```mermaid
flowchart TD
A["UserPreferences"] --> B["Location filter"]
B --> C{"Matches?"}
C --> |No| D["Empty: NO_LOCALITY_MATCH"]
C --> |Yes| E["Cuisine filter"]
E --> F{"Matches?"}
F --> |No| G["Empty: NO_CUISINE_MATCH"]
F --> |Yes| H["Rating filter"]
H --> I{"Matches?"}
I --> |No| J["Empty: NO_RATING_MATCH"]
I --> |Yes| K["Budget filter"]
K --> L{"Matches?"}
L --> |No| M["Empty: NO_BUDGET_MATCH"]
L --> |Yes| N["Sort by rating + votes"]
N --> O["Take top N (shortlist)"]
```

**Diagram sources**
- [phase-wise-architecture.md:287-307](file://phase-wise-architecture.md#L287-L307)
- [src/restaurant_rec/phases/phase2/filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)

**Section sources**
- [src/restaurant_rec/phases/phase2/filter.py:18-37](file://src/restaurant_rec/phases/phase2/filter.py#L18-L37)
- [src/restaurant_rec/phases/phase2/filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)

### Phase 3: Groq Integration
- Responsibilities: prompt construction, LLM call, JSON parsing/validation, and fallback behavior
- Safety: grounding to shortlist IDs, structured JSON, anti-hallucination instructions, and retries/fallbacks

```mermaid
sequenceDiagram
participant API as "Recommend endpoint"
participant G as "Groq client"
participant LLM as "Groq API"
API->>G : "chat.completions.create(messages, cfg)"
G->>LLM : "POST /chat/completions"
LLM-->>G : "Raw response"
G-->>API : "Parsed JSON or fallback"
```

**Diagram sources**
- [src/restaurant_rec/phases/phase3/rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [src/restaurant_rec/phases/phase3/groq_client.py:20-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L37)

**Section sources**
- [src/restaurant_rec/phases/phase3/rank.py:14-18](file://src/restaurant_rec/phases/phase3/rank.py#L14-L18)
- [src/restaurant_rec/phases/phase3/rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [src/restaurant_rec/phases/phase3/groq_client.py:11-18](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L18)

### Phase 4: API and UI
- Responsibilities: FastAPI app lifecycle, discovery endpoints, recommendation endpoint, CORS, static asset serving, and response models
- UI: Next.js components and a static web app

```mermaid
classDiagram
class RecommendItem {
+string id
+string name
+string[] cuisines
+float rating
+float cost_for_two
+string locality
+string explanation
+int rank
}
class RecommendMeta {
+string prompt_version
+bool degraded
+bool relax_applied
+string empty_reason
}
class RecommendResponse {
+RecommendItem[] items
+string summary
+RecommendMeta meta
}
RecommendResponse --> RecommendItem : "contains"
RecommendResponse --> RecommendMeta : "has"
```

**Diagram sources**
- [src/restaurant_rec/phases/phase4/models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)

**Section sources**
- [src/restaurant_rec/phases/phase4/app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)
- [src/restaurant_rec/phases/phase4/routes/discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [src/restaurant_rec/phases/phase4/models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)
- [frontend/components/ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)

### Conceptual Overview
Beginners can think of the system as:
- A curated restaurant database (catalog) produced once
- Deterministic filtering that respects user preferences and dataset constraints
- An LLM that ranks and explains recommendations from the filtered set
- A clean API that returns human-friendly results

Experienced developers can focus on:
- Reproducible ingestion with validation and provenance
- Deterministic filtering with explicit empty reason codes
- Structured prompts and robust JSON parsing with fallbacks
- FastAPI routing, dependency injection, and CORS configuration
- Configuration-driven behavior and environment-based secrets

[No sources needed since this section doesn't analyze specific files]

## Dependency Analysis
The backend depends on Python libraries for data processing, configuration, API, and LLM integration. The ingestion CLI and phase modules coordinate to produce the catalog consumed by the API.

```mermaid
graph LR
PY["pyproject.toml"] --> DS["datasets"]
PY --> PD["pandas"]
PY --> PA["pyarrow"]
PY --> Y["pyyaml"]
PY --> P["pydantic"]
PY --> G["groq"]
PY --> D["python-dotenv"]
PY --> F["fastapi"]
PY --> U["uvicorn"]
CFG["config.yaml"] --> CP["config.py"]
CLI["scripts/ingest_zomato.py"] --> CLIP["phase1/cli.py"]
CLIP --> PIPE["phase1/pipeline.py"]
PIPE --> CAT["Parquet catalog"]
APP["phase4/app.py"] --> DISC["routes/discovery.py"]
APP --> REC["routes/recommend.py"]
REC --> FILT["phase2/filter.py"]
REC --> RANK["phase3/rank.py"]
RANK --> GC["phase3/groq_client.py"]
```

**Diagram sources**
- [pyproject.toml:7-17](file://pyproject.toml#L7-L17)
- [config.yaml:1-27](file://config.yaml#L1-L27)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [scripts/ingest_zomato.py:14-17](file://scripts/ingest_zomato.py#L14-L17)
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase4/app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [src/restaurant_rec/phases/phase4/routes/discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [src/restaurant_rec/phases/phase2/filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [src/restaurant_rec/phases/phase3/rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [src/restaurant_rec/phases/phase3/groq_client.py:11-18](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L18)

**Section sources**
- [pyproject.toml:1-38](file://pyproject.toml#L1-L38)

## Performance Considerations
- Catalog size: For catalogs under ~200k rows, in-memory filtering with pandas/Polars is sufficient; consider lazy scans and categorical dtypes for larger catalogs.
- Shortlist sizing: Control LLM input size via a fixed cap to manage latency and cost.
- Determinism: Avoid randomness in filtering to ensure reproducible results.
- Caching: Implement short-lived caching for identical requests to reduce LLM calls.
- Observability: Log durations and outcomes per request for debugging and capacity planning.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing API key: Ensure the Groq API key is present in the environment; the client raises an error if absent.
- Empty recommendations: Inspect the empty reason returned by the recommendation endpoint to guide UI messaging.
- LLM failures: The recommendation endpoint falls back to sorting by rating and generating a generic explanation.
- CORS issues: Verify allowed origins in configuration and middleware setup.
- Catalog loading: Confirm the catalog file path and existence; the app logs a clear message if loading fails.

**Section sources**
- [src/restaurant_rec/phases/phase3/groq_client.py:11-18](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L18)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:44-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L44-L57)
- [src/restaurant_rec/phases/phase4/app.py:47-54](file://src/restaurant_rec/phases/phase4/app.py#L47-L54)
- [src/restaurant_rec/phases/phase4/app.py:25-33](file://src/restaurant_rec/phases/phase4/app.py#L25-L33)

## Conclusion
This system delivers a robust, reproducible, and explainable recommendation pipeline. By separating offline ingestion from online inference, it ensures reliability, performance, and maintainability. The use of a canonical catalog, deterministic filtering, structured LLM prompts, and clear API contracts enables scalable deployment and iteration.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### End-to-End Data Flow
- HF → ingest → Parquet → startup load → in-memory catalog
- POST prefs → filter → shortlist → prompt → Groq → parse → merge → JSON response → UI

**Section sources**
- [phase-wise-architecture.md:558-563](file://phase-wise-architecture.md#L558-L563)