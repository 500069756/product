# Core Features

<cite>
**Referenced Files in This Document**
- [pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)
- [validate.py](file://src/restaurant_rec/phases/phase1/validate.py)
- [schema.py](file://src/restaurant_rec/phases/phase1/schema.py)
- [transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [catalog_loader.py](file://src/restaurant_rec/phases/phase2/catalog_loader.py)
- [groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [models.py](file://src/restaurant_rec/phases/phase3/models.py)
- [parse.py](file://src/restaurant_rec/phases/phase3/parse.py)
- [rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [app.py](file://src/restaurant_rec/phases/phase4/app.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [discovery.py](file://src/restaurant_rec/phases/phase4/routes/discovery.py)
- [models.py](file://src/restaurant_rec/phases/phase4/models.py)
- [test_phase1.py](file://tests/test_phase1.py)
- [test_phase2.py](file://tests/test_phase2.py)
- [test_groq_integration.py](file://tests/test_groq_integration.py)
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
This document explains the five-phase architecture of the restaurant recommendation system, focusing on how data flows from ingestion to API exposure, with deterministic filtering and LLM-powered ranking. It covers:
- Phase 1: Data ingestion from Hugging Face datasets, validation, schema normalization, and transformation to a canonical form.
- Phase 2: Deterministic filtering engine driven by user preferences, location-based matching, and budget constraints.
- Phase 3: LLM-powered recommendation generation via Groq API with prompt engineering and structured response parsing.
- Phase 4: API services exposing REST endpoints for discovery and recommendations.
- Phase 5: Quality assurance through unit and integration tests.

## Project Structure
The system is organized by phases under a dedicated package, with supporting configuration, tests, and a minimal web UI for demonstration.

```mermaid
graph TB
subgraph "Phase 1: Ingestion"
P1Pipeline["pipeline.py"]
P1Ingest["ingest.py"]
P1Validate["validate.py"]
P1Schema["schema.py"]
P1Transform["transform.py"]
end
subgraph "Phase 2: Filtering"
P2Filter["filter.py"]
P2Prefs["preferences.py"]
P2Loader["catalog_loader.py"]
end
subgraph "Phase 3: LLM Ranking"
P3Groq["groq_client.py"]
P3Models["models.py"]
P3Parse["parse.py"]
P3Rank["rank.py"]
end
subgraph "Phase 4: API Services"
P4App["app.py"]
P4RoutesRec["routes/recommend.py"]
P4RoutesDisc["routes/discovery.py"]
P4Models["models.py"]
end
subgraph "Tests"
TPhase1["test_phase1.py"]
TPhase2["test_phase2.py"]
TGroq["test_groq_integration.py"]
end
P1Pipeline --> P1Ingest
P1Pipeline --> P1Validate
P1Pipeline --> P1Transform
P1Pipeline --> P1Schema
P2Filter --> P2Prefs
P2Filter --> P2Loader
P2Filter --> P1Schema
P3Rank --> P3Groq
P3Rank --> P3Parse
P3Rank --> P3Models
P3Rank --> P2Filter
P4App --> P4RoutesRec
P4App --> P4RoutesDisc
P4RoutesRec --> P2Filter
P4RoutesRec --> P3Rank
P4RoutesDisc --> P2Loader
TPhase1 --> P1Pipeline
TPhase2 --> P2Filter
TGroq --> P3Groq
```

**Diagram sources**
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [schema.py:8-35](file://src/restaurant_rec/phases/phase1/schema.py#L8-L35)
- [transform.py:171-189](file://src/restaurant_rec/phases/phase1/transform.py#L171-L189)
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [catalog_loader.py:21-34](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L34)
- [groq_client.py:11-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L37)
- [models.py:6-14](file://src/restaurant_rec/phases/phase3/models.py#L6-L14)
- [parse.py:8-18](file://src/restaurant_rec/phases/phase3/parse.py#L8-L18)
- [rank.py:36-66](file://src/restaurant_rec/phases/phase3/rank.py#L36-L66)
- [app.py:38-70](file://src/restaurant_rec/phases/phase4/app.py#L38-L70)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)
- [models.py:5-30](file://src/restaurant_rec/phases/phase4/models.py#L5-L30)
- [test_phase1.py](file://tests/test_phase1.py)
- [test_phase2.py](file://tests/test_phase2.py)
- [test_groq_integration.py](file://tests/test_groq_integration.py)

**Section sources**
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [app.py:38-70](file://src/restaurant_rec/phases/phase4/app.py#L38-L70)

## Core Components
- Phase 1 ingestion pipeline orchestrates loading, validation, deduplication, and persistence of a canonical catalog.
- Phase 2 deterministic filter applies user preferences to produce a ranked shortlist.
- Phase 3 LLM ranking uses a curated prompt to produce structured recommendations.
- Phase 4 exposes REST endpoints for discovery and recommendations with graceful fallbacks.
- QA tests validate ingestion correctness, filtering behavior, and LLM integration.

**Section sources**
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [rank.py:36-66](file://src/restaurant_rec/phases/phase3/rank.py#L36-L66)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [test_phase1.py](file://tests/test_phase1.py)
- [test_phase2.py](file://tests/test_phase2.py)
- [test_groq_integration.py](file://tests/test_groq_integration.py)

## Architecture Overview
The system follows a strict five-phase pipeline:
- Phase 1 produces a canonical Parquet catalog with a manifest.
- Phase 2 filters the catalog deterministically based on user preferences.
- Phase 3 generates LLM-ranked recommendations from the filtered shortlist.
- Phase 4 serves REST endpoints backed by the preloaded catalog.
- Phase 5 validates the pipeline via unit and integration tests.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI App"
participant Rec as "POST /api/v1/recommend"
participant Filter as "Deterministic Filter"
participant Rank as "LLM Ranker"
participant Groq as "Groq API"
Client->>API : "POST /api/v1/recommend"
API->>Rec : "Invoke handler"
Rec->>Filter : "filter_restaurants(catalog, prefs)"
Filter-->>Rec : "FilterResult(shortlist, empty_reason)"
alt "Shortlist not empty"
Rec->>Rank : "rank_shortlist_with_groq(shortlist, prefs)"
Rank->>Groq : "chat.completions.create(messages)"
Groq-->>Rank : "JSON response"
Rank-->>Rec : "LlmRecommendationResponse"
Rec-->>Client : "RecommendResponse(items, summary, meta)"
else "Shortlist empty or LLM fails"
Rec-->>Client : "Fallback sorted shortlist or empty"
end
```

**Diagram sources**
- [app.py:38-70](file://src/restaurant_rec/phases/phase4/app.py#L38-L70)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [rank.py:36-66](file://src/restaurant_rec/phases/phase3/rank.py#L36-L66)
- [groq_client.py:20-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L37)

## Detailed Component Analysis

### Phase 1: Data Ingestion and Schema Transformation
- Loads a Hugging Face dataset and validates required columns.
- Converts to a canonical record type with normalized fields.
- Validates records and drops invalid rows with machine-readable reasons.
- Deduplicates IDs deterministically and writes Parquet plus an ingest manifest.

Key behaviors:
- Column validation ensures downstream consumers rely on a stable schema.
- Validation enforces non-empty names, rating bounds, and presence of city/locality.
- Transformation normalizes city/locality, parses cuisines, ratings, and costs.
- Stable IDs are generated from normalized identifiers to avoid collisions.

```mermaid
flowchart TD
Start(["Start Ingest"]) --> Load["Load HF Dataset"]
Load --> ToDF["Convert to DataFrame"]
ToDF --> ForEach["Iterate Rows"]
ForEach --> Map["Map to Canonical Record"]
Map --> Validate["Validate Record"]
Validate --> Drop{"Drop Row?"}
Drop --> |Yes| Count["Increment Drop Counter"] --> ForEach
Drop --> |No| Collect["Collect Record"]
Collect --> Dedup["Disambiguate Duplicate IDs"]
Dedup --> WriteParquet["Write Parquet Catalog"]
WriteParquet --> WriteManifest["Write Ingest Manifest"]
WriteManifest --> End(["End"])
```

**Diagram sources**
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [transform.py:171-189](file://src/restaurant_rec/phases/phase1/transform.py#L171-L189)
- [schema.py:8-35](file://src/restaurant_rec/phases/phase1/schema.py#L8-L35)

Concrete examples:
- Dataset column validation prevents missing fields from entering the pipeline.
- Rating parsing supports multiple formats and clamps values to a 0–5 range.
- City resolution prefers inferred metro from address over listed city for robust location matching.

**Section sources**
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [schema.py:8-35](file://src/restaurant_rec/phases/phase1/schema.py#L8-L35)
- [transform.py:40-168](file://src/restaurant_rec/phases/phase1/transform.py#L40-L168)

### Phase 2: Deterministic Filtering Engine
- Accepts user preferences (locality, budget, cuisines, min rating, extras).
- Applies location, cuisine, rating, and budget filters in order.
- Supports configurable relaxation for rating thresholds.
- Sorts candidates by rating and votes, then caps the shortlist size.

```mermaid
flowchart TD
A["Input: catalog_df, UserPreferences"] --> Loc["Normalize & Match Locality"]
Loc --> LocOK{"Any matches?"}
LocOK --> |No| EmptyLoc["Return EmptyReason.NO_LOCALITY_MATCH"]
LocOK --> |Yes| Cuis["Match Cuisines (substring/synonym)"]
Cuis --> CuisOK{"Any matches?"}
CuisOK --> |No| EmptyCuis["Return EmptyReason.NO_CUISINE_MATCH"]
CuisOK --> |Yes| Rate["Apply Min Rating Threshold"]
Rate --> RateOK{"Any matches?"}
RateOK --> |No| Relax{"Relax Rating?"}
Relax --> |Yes| RateRelaxed["Lower threshold by delta"] --> RateOK2{"Still empty?"}
Relax --> |No| EmptyRate["Return EmptyReason.NO_RATING_MATCH"]
RateOK2 --> |Yes| EmptyRate
RateOK2 --> |No| Budget["Apply Budget Constraint"]
Budget --> BudOK{"Any matches?"}
BudOK --> |No| EmptyBud["Return EmptyReason.NO_BUDGET_MATCH"]
BudOK --> |Yes| Sort["Sort by rating & votes"]
Sort --> Cap["Cap Top-K"]
Cap --> Out["Return FilterResult(shortlist)"]
```

**Diagram sources**
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [catalog_loader.py:21-34](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L34)

Concrete examples:
- Cuisine matching tolerates partial matches and synonyms for flexible preference handling.
- Budget filtering requires known cost_for_two and strict upper bound.
- Sorting prioritizes rating, then votes, ensuring popularity-backed determinism.

**Section sources**
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [catalog_loader.py:21-34](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L34)

### Phase 3: LLM-Powered Recommendation Generation
- Builds a structured prompt containing user preferences and candidate shortlist.
- Calls Groq chat completion with a system prompt that enforces JSON output and ID constraints.
- Parses the LLM’s response into a strongly-typed model with validation.
- Returns a ranked list of recommendations with explanations.

```mermaid
sequenceDiagram
participant Rec as "Recommend Handler"
participant Rank as "rank_shortlist_with_groq"
participant Groq as "Groq Chat Completion"
participant Parse as "extract_json_object"
participant Model as "LlmRecommendationResponse"
Rec->>Rank : "shortlist, prefs, config"
Rank->>Rank : "Build system/user messages"
Rank->>Groq : "create(model, messages, temperature, tokens)"
Groq-->>Rank : "raw text"
Rank->>Parse : "extract_json_object(raw)"
Parse-->>Rank : "parsed dict"
Rank->>Model : "model_validate(parsed)"
Model-->>Rec : "LlmRecommendationResponse"
```

**Diagram sources**
- [rank.py:36-66](file://src/restaurant_rec/phases/phase3/rank.py#L36-L66)
- [groq_client.py:20-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L37)
- [parse.py:8-18](file://src/restaurant_rec/phases/phase3/parse.py#L8-L18)
- [models.py:6-14](file://src/restaurant_rec/phases/phase3/models.py#L6-L14)

Concrete examples:
- System prompt constrains model output to a fixed JSON schema and forbids invented IDs.
- Response parsing strips optional markdown fences and extracts the first JSON object.
- Structured validation ensures rank ordering and bounded explanation lengths.

**Section sources**
- [rank.py:14-66](file://src/restaurant_rec/phases/phase3/rank.py#L14-L66)
- [groq_client.py:11-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L37)
- [parse.py:8-18](file://src/restaurant_rec/phases/phase3/parse.py#L8-L18)
- [models.py:6-14](file://src/restaurant_rec/phases/phase3/models.py#L6-L14)

### Phase 4: API Services
- FastAPI application loads configuration and the canonical catalog at startup.
- Exposes discovery endpoints for localities and locations.
- Exposes recommendation endpoint that:
  - Runs deterministic filtering.
  - Optionally falls back to a deterministic ranking if LLM calls fail.
  - Merges LLM output with catalog metadata to produce a final response.

```mermaid
graph TB
App["FastAPI App (startup)"] --> LoadCfg["load_config()"]
App --> LoadCat["load_catalog(processed_catalog)"]
App --> Routes["include_router(discovery, recommend)"]
Routes --> Disc["GET /api/v1/localities<br/>GET /api/v1/locations"]
Routes --> Rec["POST /api/v1/recommend"]
Rec --> Filter["filter_restaurants()"]
Rec --> Groq["rank_shortlist_with_groq()"]
Groq --> Resp["RecommendResponse"]
```

**Diagram sources**
- [app.py:19-35](file://src/restaurant_rec/phases/phase4/app.py#L19-L35)
- [app.py:38-70](file://src/restaurant_rec/phases/phase4/app.py#L38-L70)
- [discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

Concrete examples:
- Health check endpoint confirms catalog readiness.
- CORS middleware configured from application settings.
- Fallback behavior preserves determinism when LLM calls fail.

**Section sources**
- [app.py:19-35](file://src/restaurant_rec/phases/phase4/app.py#L19-L35)
- [app.py:38-70](file://src/restaurant_rec/phases/phase4/app.py#L38-L70)
- [discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [models.py:5-30](file://src/restaurant_rec/phases/phase4/models.py#L5-L30)

### Phase 5: Quality Assurance
- Unit tests validate ingestion correctness and schema conformance.
- Unit tests validate filtering behavior under various preference combinations.
- Integration tests validate Groq client initialization and API key handling.

Concrete examples:
- Test coverage ensures that invalid ratings and missing locations are dropped during ingestion.
- Filtering tests assert that relaxations apply only when enabled and produce expected outcomes.
- Integration tests guard against runtime errors when API keys are missing.

**Section sources**
- [test_phase1.py](file://tests/test_phase1.py)
- [test_phase2.py](file://tests/test_phase2.py)
- [test_groq_integration.py](file://tests/test_groq_integration.py)

## Dependency Analysis
The phases exhibit clear layering:
- Phase 1 defines the canonical schema and catalog.
- Phase 2 consumes the catalog and preferences to produce a deterministic shortlist.
- Phase 3 consumes the shortlist and preferences to produce structured LLM output.
- Phase 4 composes filtering and ranking into REST endpoints with fallbacks.
- Tests validate each layer independently and together.

```mermaid
graph LR
P1["Phase 1 Pipeline"] --> P2["Phase 2 Filter"]
P2 --> P3["Phase 3 LLM Rank"]
P3 --> P4["Phase 4 API"]
P1 --> P4
P2 --> P4
P3 --> P4
Tests["QA Tests"] --> P1
Tests --> P2
Tests --> P3
Tests --> P4
```

**Diagram sources**
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [rank.py:36-66](file://src/restaurant_rec/phases/phase3/rank.py#L36-L66)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [test_phase1.py](file://tests/test_phase1.py)
- [test_phase2.py](file://tests/test_phase2.py)
- [test_groq_integration.py](file://tests/test_groq_integration.py)

**Section sources**
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [rank.py:36-66](file://src/restaurant_rec/phases/phase3/rank.py#L36-L66)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [test_phase1.py](file://tests/test_phase1.py)
- [test_phase2.py](file://tests/test_phase2.py)
- [test_groq_integration.py](file://tests/test_groq_integration.py)

## Performance Considerations
- Ingestion: Batch conversion to DataFrame and vectorized validation reduce overhead; Parquet storage improves read performance.
- Filtering: Pandas boolean masking and early exits minimize computation when no matches are found.
- Ranking: Prompt construction and JSON extraction are lightweight; token limits constrain LLM response sizes.
- API: Catalog loading occurs once at startup; route handlers focus on computation and response assembly.

## Troubleshooting Guide
Common issues and resolutions:
- Missing API key for Groq: The client raises a runtime error indicating the required environment variable. Set the key and restart the service.
- Catalog not found: Ensure Phase 1 completed successfully and the processed catalog exists at the configured path.
- Empty recommendations: Check user preferences (locality/cuisine/budget/rating) and whether relaxations are enabled.
- LLM failures: The recommendation route falls back to a deterministic ranking based on rating and votes.

**Section sources**
- [groq_client.py:11-17](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L17)
- [app.py:21-33](file://src/restaurant_rec/phases/phase4/app.py#L21-L33)
- [recommend.py:50-56](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L56)

## Conclusion
The five-phase architecture delivers a robust, deterministic foundation for restaurant recommendations. Phase 1 establishes a clean, validated catalog; Phase 2 ensures reproducible filtering; Phase 3 adds value with LLM-driven explanations; Phase 4 exposes a production-ready API with fallbacks; and Phase 5 maintains quality through targeted tests.

## Appendices
- Example endpoints:
  - GET /api/v1/localities
  - GET /api/v1/locations
  - POST /api/v1/recommend
- Example request body for recommendations aligns with the user preferences model, including locality, budget, cuisines, min rating, and optional extras.