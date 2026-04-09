# API Models & Data Schemas

<cite>
**Referenced Files in This Document**
- [models.py](file://src/restaurant_rec/phases/phase4/models.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [discovery.py](file://src/restaurant_rec/phases/phase4/routes/discovery.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [models.py](file://src/restaurant_rec/phases/phase3/models.py)
- [schema.py](file://src/restaurant_rec/phases/phase1/schema.py)
- [transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [config.py](file://src/restaurant_rec/config.py)
- [config.yaml](file://config.yaml)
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
This document provides comprehensive data model documentation for the API request and response schemas used by the restaurant recommendation system. It covers:
- UserPreferences model for input preferences
- Discovery models for location and cuisine discovery
- Recommendation models for filtering and ranking
- Validation rules, constraints, and transformation rules
- Serialization patterns and schema evolution strategies
- Backward compatibility and versioning approaches

## Project Structure
The API models are defined and used across several phases:
- Phase 1: Data ingestion and transformation (schema and transform)
- Phase 2: Filtering and preference parsing (preferences and filter)
- Phase 3: LLM ranking (recommendation items)
- Phase 4: API endpoints and response models

```mermaid
graph TB
subgraph "Phase 1"
RSchema["RestaurantRecord<br/>schema.py"]
T["Transform Utilities<br/>transform.py"]
end
subgraph "Phase 2"
P["UserPreferences<br/>preferences.py"]
F["Filter Logic<br/>filter.py"]
end
subgraph "Phase 3"
LLM["LlmRecommendationItem<br/>phase3/models.py"]
end
subgraph "Phase 4"
M["API Models<br/>phase4/models.py"]
REC["Recommend Endpoint<br/>phase4/routes/recommend.py"]
DISC["Discovery Endpoints<br/>phase4/routes/discovery.py"]
end
RSchema --> F
T --> P
P --> F
F --> REC
LLM --> REC
M --> REC
M --> DISC
```

**Diagram sources**
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)
- [recommend.py:29-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L125)
- [discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)

**Section sources**
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)
- [recommend.py:29-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L125)
- [discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)

## Core Components
This section documents the primary data models used by the API, including validation rules, constraints, and serialization patterns.

- UserPreferences
  - Purpose: Encapsulates user input for recommendations
  - Fields and constraints:
    - locality: string, required, min length 1, max length 200; normalized via whitespace collapsing and validation
    - budget_max_inr: float, required, greater than 0, less than or equal to 50000
    - cuisine: list[str], required, non-empty; accepts string or list input; normalized via collapse spaces and parsing
    - min_rating: float, required, between 0 and 5
    - extras: string, optional, max length 500; normalized via whitespace collapsing
  - Validation:
    - field validators for locality, cuisine, and extras
    - model validator ensures cuisine list is non-empty
  - Serialization: Pydantic BaseModel serialization to JSON

- Discovery Models
  - LocalityResponse: list[str] of localities
  - LocationResponse: list[str] of locations
  - Discovery endpoints:
    - GET /api/v1/localities returns LocalityResponse
    - GET /api/v1/locations returns LocationResponse

- Recommendation Models
  - RecommendItem: individual recommendation item
    - id: string
    - name: string or null
    - cuisines: list[str]
    - rating: float or null
    - cost_for_two: float or null
    - locality: string or null
    - explanation: string or null
    - rank: int or null
  - RecommendMeta: metadata for recommendation
    - prompt_version: string or null
    - degraded: boolean
    - relax_applied: boolean
    - empty_reason: string or null
  - RecommendResponse: combined recommendation payload
    - items: list[RecommendItem]
    - summary: string
    - meta: RecommendMeta

- LLM Recommendation Model
  - LlmRecommendationItem: LLM output item
    - restaurant_id: string
    - rank: int, greater than or equal to 1
    - explanation: string, max length 2000
  - LlmRecommendationResponse: LLM output container
    - summary: string
    - recommendations: list[LlmRecommendationItem]

- Configuration Models
  - AppConfig and sub-configs (PathsConfig, DatasetConfig, FilterConfig, LlmConfig, ApiConfig) define runtime behavior and defaults

**Section sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- [config.py:10-66](file://src/restaurant_rec/config.py#L10-L66)

## Architecture Overview
The recommendation pipeline integrates user preferences, filtering, and LLM ranking into a cohesive API flow.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI Router"
participant Pref as "UserPreferences"
participant Filter as "filter_restaurants"
participant LLM as "rank_shortlist_with_groq"
participant Resp as "RecommendResponse"
Client->>API : POST /api/v1/recommend {UserPreferences}
API->>Pref : Validate and parse input
API->>Filter : Apply filters (locality → cuisine → rating → budget)
alt Shortlist empty
API->>Resp : Build empty response with meta.empty_reason
API-->>Client : 200 OK RecommendResponse
else Shortlist not empty
API->>LLM : Rank candidates with LLM
alt LLM fails
API->>Resp : Fallback to rating-sorted shortlist
API-->>Client : 200 OK RecommendResponse
else LLM succeeds
API->>Resp : Merge LLM ranks with catalog data
API-->>Client : 200 OK RecommendResponse
end
end
```

**Diagram sources**
- [recommend.py:29-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L125)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)

## Detailed Component Analysis

### UserPreferences Model
- Purpose: Define validated input schema for recommendation requests
- Validation rules:
  - locality: stripped and validated; rejects empty after normalization
  - cuisine: accepts string or list; parses and collapses spaces; rejects empty lists
  - extras: optional; collapsed and trimmed; nullifies empty results
  - budget_max_inr: numeric bounds enforced
  - min_rating: bounded to 0–5
- Transformation rules:
  - collapse_spaces used for normalization
  - parse_cuisine_list handles comma/slash/pipes
- Example payloads:
  - Request body with locality, budget_max_inr, cuisine (string or list), min_rating, optional extras

```mermaid
classDiagram
class UserPreferences {
+string locality
+float budget_max_inr
+string[] cuisine
+float min_rating
+string? extras
+strip_locality(v) string
+normalize_cuisine(v) string[]
+strip_extras(v) string?
+cuisine_not_empty() UserPreferences
}
```

**Diagram sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [transform.py:36-96](file://src/restaurant_rec/phases/phase1/transform.py#L36-L96)

**Section sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [transform.py:36-96](file://src/restaurant_rec/phases/phase1/transform.py#L36-L96)

### DiscoveryRequest and DiscoveryResponse Models
- Discovery endpoints:
  - GET /api/v1/localities returns LocalityResponse
  - GET /api/v1/locations returns LocationResponse
- Data flow:
  - Endpoints read a DataFrame catalog and return distinct, non-null values, normalized and sorted
- Constraints:
  - Responses are lists of strings; nulls and empty strings are excluded
- Example payloads:
  - LocalityResponse: ["locality1", "locality2", ...]
  - LocationResponse: ["city1", "city2", ...]

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "Discovery Router"
participant Catalog as "DataFrame"
participant Resp as "Response"
Client->>API : GET /api/v1/localities
API->>Catalog : Extract distinct locality values
API->>Resp : Build LocalityResponse
API-->>Client : 200 OK LocalityResponse
Client->>API : GET /api/v1/locations
API->>Catalog : Extract distinct city values
API->>Resp : Build LocationResponse
API-->>Client : 200 OK LocationResponse
```

**Diagram sources**
- [discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)
- [models.py:26-31](file://src/restaurant_rec/phases/phase4/models.py#L26-L31)

**Section sources**
- [discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)
- [models.py:26-31](file://src/restaurant_rec/phases/phase4/models.py#L26-L31)

### RecommendationRequest and RecommendationResponse Models
- Recommendation endpoint:
  - POST /api/v1/recommend consumes UserPreferences
  - Produces RecommendResponse
- Processing stages:
  - Phase 2: filter_restaurants applies locality, cuisine, rating, and budget filters; may relax rating threshold based on configuration
  - Phase 3: rank_shortlist_with_groq uses LLM to rank candidates; fallback to rating-sorted shortlist if LLM fails
  - Phase 4: merge LLM results with catalog data to construct RecommendItem entries
- Metadata:
  - RecommendMeta tracks prompt version, degradation flag, relaxation flag, and reason for empty results
- Example payloads:
  - Request: UserPreferences
  - Response: RecommendResponse with items, summary, and meta

```mermaid
flowchart TD
Start(["POST /api/v1/recommend"]) --> Parse["Parse UserPreferences"]
Parse --> Filter["Apply Filters (locality → cuisine → rating → budget)"]
Filter --> Empty{"Shortlist empty?"}
Empty --> |Yes| MetaEmpty["Set meta.empty_reason"]
MetaEmpty --> BuildEmpty["Build empty RecommendResponse"]
BuildEmpty --> End(["Return 200 OK"])
Empty --> |No| Rank["Rank with LLM"]
Rank --> LLMFail{"LLM call succeeded?"}
LLMFail --> |No| Degraded["Set meta.degraded=true"]
Degraded --> Fallback["Fallback to rating-sorted shortlist"]
Fallback --> Merge["Merge with catalog to build items"]
LLMFail --> |Yes| Merge
Merge --> Sort["Sort by rank"]
Sort --> BuildResp["Build RecommendResponse"]
BuildResp --> End
```

**Diagram sources**
- [recommend.py:29-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L125)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)

**Section sources**
- [recommend.py:29-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L125)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)

### Data Transformation and Validation Rules
- Normalization:
  - collapse_spaces removes extra whitespace
  - normalize_city and normalize_locality standardize tokens
  - parse_cuisine_list splits and deduplicates cuisines
- Parsing:
  - parse_rating supports formats like X/5 or X with bounds checking
  - parse_cost_inr extracts numeric costs from currency strings
  - parse_votes converts numeric votes with non-negative constraint
- Stable ID:
  - stable_restaurant_id generates deterministic IDs from name, locality, and city

```mermaid
flowchart TD
A["Raw Input"] --> B["collapse_spaces"]
B --> C{"Field Type?"}
C --> |locality/extras| D["Validate Length and Non-Empty"]
C --> |cuisine| E["parse_cuisine_list or collapse_spaces"]
C --> |rating| F["parse_rating with bounds"]
C --> |cost| G["parse_cost_inr"]
C --> |votes| H["parse_votes"]
D --> I["Normalized Output"]
E --> I
F --> I
G --> I
H --> I
```

**Diagram sources**
- [transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [preferences.py:21-66](file://src/restaurant_rec/phases/phase2/preferences.py#L21-L66)

**Section sources**
- [transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [preferences.py:21-66](file://src/restaurant_rec/phases/phase2/preferences.py#L21-L66)

### Schema Evolution and Versioning Strategies
- Versioned prompts:
  - prompt_version stored in RecommendMeta enables tracking and rollback
- Backward compatibility:
  - Optional fields (name, rating, cost_for_two, locality, explanation) support graceful degradation
  - Fallback behavior when LLM fails preserves minimal functionality
  - EmptyReason enum communicates why no recommendations were produced
- Configuration-driven behavior:
  - FilterConfig controls relaxation thresholds and candidate limits
  - LlmConfig centralizes provider/model/version settings
- Recommendations:
  - Add new fields as optional to preserve existing clients
  - Use meta fields to signal breaking changes or deprecations

**Section sources**
- [recommend.py:38-56](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L38-L56)
- [config.py:20-34](file://src/restaurant_rec/config.py#L20-L34)
- [config.yaml:9-22](file://config.yaml#L9-L22)

## Dependency Analysis
- UserPreferences depends on transform utilities for normalization and parsing
- Filter logic depends on UserPreferences and FilterConfig
- Recommendation endpoint depends on filter and LLM ranking, returning API models
- Discovery endpoints depend on DataFrame catalog and return simple list models

```mermaid
graph LR
Pref["UserPreferences<br/>preferences.py"] --> Trans["Transform<br/>transform.py"]
Pref --> Filter["Filter<br/>filter.py"]
Filter --> RecRoute["Recommend Route<br/>recommend.py"]
RecRoute --> RecModels["API Models<br/>phase4/models.py"]
RecRoute --> LlmModels["LLM Models<br/>phase3/models.py"]
DiscRoutes["Discovery Routes<br/>discovery.py"] --> DiscModels["Discovery Models<br/>phase4/models.py"]
```

**Diagram sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [transform.py:36-96](file://src/restaurant_rec/phases/phase1/transform.py#L36-L96)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [recommend.py:29-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L125)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- [discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)

**Section sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [recommend.py:29-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L125)
- [discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)

## Performance Considerations
- Filtering:
  - Uses vectorized pandas operations and masks for locality/cuisine/rating/budget checks
  - Sorting by rating and votes prioritizes high-quality candidates
- Ranking:
  - LLM ranking is optional; fallback to rating-sorted shortlist ensures low-latency responses
  - Configurable top-k display reduces payload size
- Serialization:
  - Pydantic models serialize efficiently to JSON
  - Lists of strings for discovery endpoints minimize overhead

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Empty recommendations:
  - Check meta.empty_reason for reasons such as NO_LOCALITY_MATCH, NO_CUISINE_MATCH, NO_RATING_MATCH, NO_BUDGET_MATCH, or NO_MATCHES
  - Verify UserPreferences values meet constraints (e.g., min_rating, budget_max_inr)
- LLM failures:
  - When LLM calls fail, the system sets meta.degraded and falls back to rating-sorted shortlist
  - Review LLM configuration (provider, model, temperature, max_tokens)
- Data normalization issues:
  - Ensure locality and extras are not empty after collapse_spaces
  - Cuisine parsing expects comma/slash/pipes; verify input format

**Section sources**
- [recommend.py:20-26](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L20-L26)
- [recommend.py:50-56](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L56)
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)

## Conclusion
The API models provide a robust, validated, and extensible foundation for the recommendation system. They enforce strong constraints on inputs, support graceful fallbacks, and enable versioning and backward compatibility through metadata and configuration. The separation of concerns across phases ensures maintainability and scalability.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Appendix A: Configuration Options
- PathsConfig: paths to processed catalog and optional raw snapshot
- DatasetConfig: Hugging Face dataset identifier and split
- FilterConfig: max_shortlist_candidates, min_rating_relax_enabled, min_rating_relax_delta
- LlmConfig: provider, model, temperature, max_tokens, request_timeout_seconds, prompt_version, display_top_k
- ApiConfig: CORS origins list

**Section sources**
- [config.py:10-45](file://src/restaurant_rec/config.py#L10-L45)
- [config.yaml:1-28](file://config.yaml#L1-28)