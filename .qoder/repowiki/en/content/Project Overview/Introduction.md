# Introduction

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

This document introduces an AI-powered restaurant recommendation system built around a real-world Zomato dataset. The motivation is to simplify the daily challenge of discovering great dining experiences by combining structured data with a Large Language Model (LLM) to deliver personalized, human-like recommendations.

The system transforms raw Zomato data into a canonical catalog and then runs a multi-phase pipeline to:
- Ingest and normalize restaurant records
- Apply deterministic filters based on user preferences
- Prompt an LLM to rank and explain recommendations
- Merge authoritative catalog facts with LLM outputs for a final, user-friendly response

This approach ensures reproducible, explainable, and scalable recommendations while keeping the LLM call constrained and grounded in the dataset.

### Problem statement and context

Finding the right restaurant can be overwhelming. Users often struggle with:
- Too many choices and lack of personalization
- Insufficient context (location, cuisine, ratings, budget)
- Uncertainty about why a recommendation fits

Traditional search and ranking systems often fall short because they either lack personalization or fail to explain choices. This system addresses those gaps by grounding LLM reasoning in a curated catalog and user preferences, returning ranked results with concise explanations.

### Target audience

- Data administrators: Responsible for maintaining the canonical catalog, ensuring data quality, and orchestrating ingestion.
- Developers: Building and operating the API, integrating the LLM, and managing configuration and testing.
- End users: Individuals seeking personalized restaurant suggestions tailored to location, cuisine, ratings, and budget.

### Value proposition and key benefits

- Personalized recommendations: Grounded in user preferences and dataset facts.
- Human-like explanations: LLM provides concise, contextual justifications for each pick.
- Deterministic and transparent: Filters and ranking are bounded and explainable.
- Scalable and secure: Offline catalog, controlled LLM calls, and robust error handling.
- Easy to operate: Clear commands for ingestion, configuration-driven behavior, and simple APIs.

### Domain context and challenges

The restaurant recommendation domain involves:
- Dealing with noisy, heterogeneous data (names, locations, cuisines, costs)
- Balancing user preferences with dataset availability
- Ensuring LLM outputs are grounded and actionable
- Delivering timely, accurate results with minimal hallucinations

This solution mitigates common challenges by:
- Establishing a canonical schema and a single source of truth
- Applying strict filters and shortlists before LLM calls
- Merging LLM outputs with authoritative catalog fields
- Providing fallbacks and clear error messages

## Project Structure

The repository organizes functionality into four major phases, each with clear responsibilities and outputs. The structure supports a read-heavy, offline-first pipeline that loads a catalog at startup and serves online requests with minimal runtime overhead.

```mermaid
graph TB
subgraph "Data"
RAW["Raw dataset<br/>Hugging Face"]
PROC["Processed catalog<br/>Parquet"]
end
subgraph "Offline"
PH1["Phase 1<br/>Ingest + Validate + Transform"]
MAN["Manifest<br/>Ingest report"]
end
subgraph "Online"
APP["FastAPI App"]
DISC["Discovery endpoints"]
REC["Recommend endpoint"]
CAT["In-memory catalog"]
end
RAW --> PH1 --> PROC
PROC --> MAN
PROC --> CAT
CAT --> APP
APP --> DISC
APP --> REC
```

**Diagram sources**
- [phase-wise-architecture.md:49-82](file://phase-wise-architecture.md#L49-L82)
- [README.md:32-36](file://README.md#L32-L36)

**Section sources**
- [README.md:37-47](file://README.md#L37-L47)
- [phase-wise-architecture.md:49-82](file://phase-wise-architecture.md#L49-L82)

## Core Components

- Canonical catalog: A versioned, normalized dataset stored as Parquet, enabling fast, deterministic filtering and reliable merges with LLM outputs.
- Configuration: A single YAML file controlling paths, dataset parameters, filter behavior, LLM settings, and API options.
- Phase 1 (Ingest): Loads the dataset, selects and renames columns, validates rows, normalizes fields, and writes the catalog plus a manifest.
- Phase 2 (Preferences and filtering): Converts user preferences into a typed model, filters the catalog deterministically, and produces a bounded shortlist.
- Phase 3 (LLM orchestration): Renders a structured prompt, calls the LLM, parses and validates the response, and merges with catalog facts.
- Phase 4 (API and UI): Exposes REST endpoints, loads the catalog at startup, and serves a simple web UI.

**Section sources**
- [phase-wise-architecture.md:115-148](file://phase-wise-architecture.md#L115-L148)
- [README.md:32-36](file://README.md#L32-L36)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)

## Architecture Overview

The system follows a logical architecture with offline and online layers. Offline steps build a stable catalog; online steps serve requests with minimal latency by leveraging in-memory data and controlled LLM calls.

```mermaid
flowchart TB
subgraph OFF["Offline / CI"]
HF["Hugging Face dataset"]
ING["Ingest + validate + transform"]
ART["restaurants.parquet"]
HF --> ING --> ART
end
subgraph ON["Online — FastAPI process"]
LD["Catalog loader"]
API["HTTP API"]
F["Filter engine"]
LLM["Groq client"]
ORC["Recommend orchestrator"]
ART --> LD
LD --> F
API --> ORC
ORC --> F
ORC --> LLM
F --> ORC
end
subgraph CLI["Clients"]
WEB["web/ static"]
NEXT["web-next/ Next.js"]
WEB --> API
NEXT --> API
end
```

**Diagram sources**
- [phase-wise-architecture.md:49-82](file://phase-wise-architecture.md#L49-L82)

**Section sources**
- [phase-wise-architecture.md:29-34](file://phase-wise-architecture.md#L29-L34)
- [phase-wise-architecture.md:49-82](file://phase-wise-architecture.md#L49-L82)

## Detailed Component Analysis

### Multi-phase pipeline overview

The pipeline is designed to be reproducible, observable, and resilient. It separates concerns across phases and enforces contracts to keep downstream components stable.

```mermaid
sequenceDiagram
participant U as "User / UI"
participant API as "FastAPI"
participant F as "Filter (Phase 2)"
participant G as "Groq (Phase 3)"
participant C as "Catalog"
U->>API : "POST /api/v1/recommend"
API->>API : "Validate body → UserPreferences"
API->>F : "filter_restaurants(catalog, prefs)"
F->>C : "read rows"
F-->>API : "FilterResult shortlist + empty_reason"
alt "shortlist empty"
API-->>U : "200 items=[] summary=human message meta"
else "shortlist non-empty"
API->>G : "recommend(shortlist, prefs, prompt_version)"
G->>G : "render template + HTTP call"
G-->>API : "LLM JSON + parse"
API->>API : "merge catalog facts by restaurant_id"
API-->>U : "200 items + summary + meta"
end
```

**Diagram sources**
- [phase-wise-architecture.md:86-111](file://phase-wise-architecture.md#L86-L111)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

**Section sources**
- [phase-wise-architecture.md:86-111](file://phase-wise-architecture.md#L86-L111)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

### Frontend overview

The frontend is a lightweight React-based UI that collects user preferences and posts them to the recommendation endpoint. It demonstrates the end-to-end flow with a simple form and result rendering.

```mermaid
flowchart TD
Start(["Open UI"]) --> Pref["Fill preferences<br/>location, budget, rating, cuisines"]
Pref --> Submit["Submit form"]
Submit --> Call["POST /api/v1/recommend"]
Call --> Resp{"Response received?"}
Resp --> |Yes| Render["Render summary and ranked cards"]
Resp --> |No| Error["Show error or empty state"]
Render --> End(["Done"])
Error --> End
```

**Diagram sources**
- [frontend/app/page.tsx:6-27](file://frontend/app/page.tsx#L6-L27)
- [frontend/components/ConciergeForm.tsx:7-100](file://frontend/components/ConciergeForm.tsx#L7-L100)

**Section sources**
- [frontend/app/page.tsx:6-27](file://frontend/app/page.tsx#L6-L27)
- [frontend/components/ConciergeForm.tsx:7-100](file://frontend/components/ConciergeForm.tsx#L7-L100)

## Dependency Analysis

The system’s dependencies are intentionally scoped to minimize coupling and maximize cohesion:
- Phase 1 depends on the dataset source and writes a catalog consumed by Phase 2.
- Phase 2 depends on the catalog and user preferences to produce a shortlist.
- Phase 3 depends on the shortlist and preferences to call the LLM and parse results.
- Phase 4 depends on Phases 2 and 3 to assemble the final response and serves it via REST.

```mermaid
graph LR
P1["Phase 1<br/>Ingest"] --> P2["Phase 2<br/>Filter"]
P2 --> P3["Phase 3<br/>LLM Orchestration"]
P3 --> P4["Phase 4<br/>API + UI"]
P1 --> P4
P2 --> P4
```

**Diagram sources**
- [phase-wise-architecture.md:298-313](file://phase-wise-architecture.md#L298-L313)

**Section sources**
- [phase-wise-architecture.md:298-313](file://phase-wise-architecture.md#L298-L313)

## Performance Considerations

- Catalog loading: The catalog is loaded once at startup and kept in memory for fast filtering and merging.
- Shortlist sizing: A configurable cap bounds the LLM input size, reducing latency and cost.
- Deterministic filtering: Predictable sorting and selection ensure consistent performance.
- Caching: Optional caching strategies can be applied to repeated queries for demos and production.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide

Common issues and remedies:
- Missing or invalid configuration: Ensure the YAML paths and environment variables are set correctly.
- Catalog not found: Verify Phase 1 produced the catalog file and the path is correct.
- LLM failures: Check API key presence and network connectivity; the system falls back to deterministic ranking when needed.
- Empty results: Review the empty reason codes and adjust preferences accordingly.

**Section sources**
- [src/restaurant_rec/phases/phase4/app.py:19-35](file://src/restaurant_rec/phases/phase4/app.py#L19-L35)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:43-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L43-L57)

## Conclusion

This AI-powered restaurant recommendation system combines a clean, canonical catalog with deterministic filtering and LLM-driven ranking to deliver personalized, explainable results. By structuring work across four phases and enforcing clear contracts, it balances accuracy, performance, and operability—supporting both data administrators and developers while delighting end users with helpful dining suggestions.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

- Configuration reference: See the configuration section for keys controlling paths, dataset parameters, filter behavior, LLM settings, and API options.
- Ingest command: Use the provided command to reproduce the catalog from the dataset.

**Section sources**
- [phase-wise-architecture.md:115-148](file://phase-wise-architecture.md#L115-L148)
- [README.md:16-28](file://README.md#L16-L28)