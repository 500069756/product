# API Endpoints

<cite>
**Referenced Files in This Document**
- [app.py](file://src/restaurant_rec/phases/phase4/app.py)
- [discovery.py](file://src/restaurant_rec/phases/phase4/routes/discovery.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [models.py](file://src/restaurant_rec/phases/phase4/models.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [deps.py](file://src/restaurant_rec/phases/phase4/deps.py)
- [config.py](file://src/restaurant_rec/config.py)
- [phase-wise-architecture.md](file://phase-wise-architecture.md)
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

## Introduction
This document provides comprehensive API documentation for the restaurant recommendation system. It covers:
- GET /health for system status checking
- GET /api/v1/localities and GET /api/v1/locations for discovery of available options
- POST /api/v1/recommend for main recommendation requests

It includes request/response schemas, validation rules, error handling, status codes, and integration patterns for client applications.

## Project Structure
The API is implemented in FastAPI and organized into four major phases:
- Phase 1: Catalog ingestion and preparation
- Phase 2: Filtering and preference matching
- Phase 3: LLM-based ranking (Groq)
- Phase 4: API surface and UI integration

Endpoints are defined under the /api/v1 namespace and served by a FastAPI application.

```mermaid
graph TB
subgraph "FastAPI Application"
A["app.py<br/>create_app()"]
B["routes/discovery.py<br/>GET /localities, GET /locations"]
C["routes/recommend.py<br/>POST /recommend"]
D["models.py<br/>Pydantic models"]
E["deps.py<br/>get_config(), get_catalog()"]
end
subgraph "External Services"
F["Groq LLM"]
G["Static Web Assets"]
end
A --> B
A --> C
A --> G
C --> E
C --> D
C --> F
```

**Diagram sources**
- [app.py:38-70](file://src/restaurant_rec/phases/phase4/app.py#L38-L70)
- [discovery.py:11-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L11-L31)
- [recommend.py:18-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L18-L93)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)

**Section sources**
- [app.py:38-70](file://src/restaurant_rec/phases/phase4/app.py#L38-L70)
- [phase-wise-architecture.md:424-433](file://phase-wise-architecture.md#L424-L433)

## Core Components
- FastAPI application with lifecycle hooks to load configuration and catalog
- Discovery routes for retrieving localities and locations
- Recommendation route for filtering, optional LLM ranking, and response assembly
- Pydantic models for request/response schemas
- Dependencies for accessing configuration and catalog

Key behaviors:
- Health endpoint returns a simple status payload indicating whether the catalog is loaded
- Discovery endpoints return lists of unique localities and locations
- Recommendation endpoint validates preferences, filters candidates, optionally ranks with LLM, and returns structured results

**Section sources**
- [app.py:56-59](file://src/restaurant_rec/phases/phase4/app.py#L56-L59)
- [discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)

## Architecture Overview
The recommendation flow integrates filtering and optional LLM ranking:

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI"
participant Filter as "Filter Engine (Phase 2)"
participant Groq as "Groq (Phase 3)"
participant Catalog as "Loaded Catalog"
Client->>API : POST /api/v1/recommend
API->>API : Validate body → UserPreferences
API->>Filter : filter_restaurants(catalog, prefs, config.filter)
Filter->>Catalog : read rows
Filter-->>API : FilterResult (shortlist or empty_reason)
alt shortlist empty
API-->>Client : 200 OK items=[], summary, meta
else shortlist non-empty
API->>Groq : rank_shortlist_with_groq(shortlist, prefs, llm)
Groq-->>API : LLM JSON response
API->>API : merge catalog facts by restaurant_id
API-->>Client : 200 OK items[], summary, meta
end
```

**Diagram sources**
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [phase-wise-architecture.md:88-111](file://phase-wise-architecture.md#L88-L111)

## Detailed Component Analysis

### GET /health
Purpose:
- System liveness and readiness check
- Indicates whether the catalog was successfully loaded during application startup

Behavior:
- Returns a JSON object with status and catalog_loaded fields
- catalog_loaded is true when the catalog DataFrame is present in app state

Response schema:
- status: string, typically "ok"
- catalog_loaded: boolean, true if catalog is loaded

Status codes:
- 200 OK

Integration notes:
- Clients can poll this endpoint to verify service availability and catalog readiness
- Useful for health probes and deployment verification

**Section sources**
- [app.py:56-59](file://src/restaurant_rec/phases/phase4/app.py#L56-L59)
- [phase-wise-architecture.md:430](file://phase-wise-architecture.md#L430)

### GET /api/v1/localities
Purpose:
- Retrieve a list of distinct, non-null localities sorted alphabetically

Behavior:
- Reads the catalog DataFrame and extracts unique localities
- Returns an empty list if the locality column is missing

Response schema:
- localities: array of strings

Status codes:
- 200 OK

Validation:
- No request parameters
- Response is always an array

**Section sources**
- [discovery.py:14-21](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L21)
- [models.py:26-27](file://src/restaurant_rec/phases/phase4/models.py#L26-L27)

### GET /api/v1/locations
Purpose:
- Retrieve a list of distinct, non-null city names (locations) sorted alphabetically

Behavior:
- Reads the catalog DataFrame and extracts unique city values
- Returns an empty list if the city column is missing

Response schema:
- locations: array of strings

Status codes:
- 200 OK

Validation:
- No request parameters
- Response is always an array

**Section sources**
- [discovery.py:24-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L24-L31)
- [models.py:29-30](file://src/restaurant_rec/phases/phase4/models.py#L29-L30)

### POST /api/v1/recommend
Purpose:
- Main recommendation endpoint that accepts user preferences and returns ranked restaurant suggestions

Request body (UserPreferences):
- locality: string (required), min length 1, max length 200; normalized and validated
- budget_max_inr: float (required), > 0 and ≤ 50000
- cuisine: array of strings (required), min length 1; supports comma-separated or array input
- min_rating: float (required), ≥ 0 and ≤ 5
- extras: string (optional), max length 500; trimmed whitespace

Validation rules:
- locality and cuisine are required and must not be empty after normalization
- budget_max_inr must be positive and bounded
- min_rating must be within [0, 5]
- extras is optional and trimmed; empty becomes null

Processing pipeline:
- Phase 2: Filter candidates by locality, cuisine, rating, and budget; sort by rating and votes; cap at configured max candidates
- If shortlist is empty, return items=[], summary with human-readable message, and meta with empty_reason and relax_applied
- If shortlist is non-empty:
  - Phase 3: Call Groq to rank recommendations; on failure, fallback to rating-based ordering
  - Merge catalog facts by restaurant id to produce final items
  - Sort by rank and return summary and meta

Response schema (RecommendResponse):
- items: array of RecommendItem
  - id: string
  - name: string or null
  - cuisines: array of strings
  - rating: float or null
  - cost_for_two: float or null
  - locality: string or null
  - explanation: string or null
  - rank: integer or null
- summary: string
- meta: RecommendMeta
  - prompt_version: string or null
  - degraded: boolean
  - relax_applied: boolean
  - empty_reason: string or null

Status codes:
- 200 OK for successful responses
- Empty shortlist returns 200 with items=[] and summary message
- LLM failures trigger fallback and set degraded=true in meta

Error handling:
- Validation errors are handled by FastAPI’s Pydantic integration and return 422 Unprocessable Entity
- LLM errors are caught and logged; the endpoint falls back to rating-based ordering and sets degraded=true
- Empty shortlist triggers a mapping of empty_reason to a human-readable summary

Rate limiting considerations:
- No built-in rate limiting in the codebase
- Recommended: implement rate limiting at the gateway or reverse proxy level
- Consider per-user or per-key limits and burst controls

Security and CORS:
- CORS middleware is configurable via config.yaml; origins are loaded at startup
- Ensure only trusted origins are allowed in production

Integration patterns:
- Frontend can call GET /api/v1/localities and GET /api/v1/locations to populate dropdowns
- Submit POST /api/v1/recommend with normalized preferences
- Handle degraded=true in meta to inform users that fallback ranking was used

**Section sources**
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)
- [config.py:40-45](file://src/restaurant_rec/config.py#L40-L45)
- [config.yaml:23-27](file://config.yaml#L23-L27)

## Dependency Analysis
The recommendation endpoint depends on:
- Configuration (AppConfig) for filter and LLM settings
- Catalog DataFrame for candidate retrieval and merging
- Filter engine for deterministic shortlisting
- Groq client for optional ranking

```mermaid
graph LR
Rec["recommend.py"]
Pref["preferences.py<br/>UserPreferences"]
Filter["filter.py<br/>FilterResult"]
Config["config.py<br/>AppConfig"]
Deps["deps.py<br/>get_config(), get_catalog()"]
Models["models.py<br/>RecommendResponse"]
Rec --> Pref
Rec --> Filter
Rec --> Config
Rec --> Deps
Rec --> Models
```

**Diagram sources**
- [recommend.py:9-14](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L9-L14)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:26-37](file://src/restaurant_rec/phases/phase2/filter.py#L26-L37)
- [config.py:40-45](file://src/restaurant_rec/config.py#L40-L45)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [models.py:21-24](file://src/restaurant_rec/phases/phase4/models.py#L21-L24)

**Section sources**
- [recommend.py:9-14](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L9-L14)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)

## Performance Considerations
- Shortlist size: Controlled by filter.max_shortlist_candidates; impacts LLM call volume and latency
- Ranking fallback: When LLM fails, the endpoint falls back to rating-based ordering; degraded=true indicates fallback
- Catalog loading: Catalog is loaded once at startup; ensure sufficient memory for large datasets
- LLM timeouts and retries: The architecture document outlines error handling for timeouts and rate limits; implement upstream retry/backoff policies

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common scenarios:
- Empty recommendations:
  - Check empty_reason in meta; messages are mapped from EmptyReason values
  - Verify locality/cuisine/rating/budget constraints
- LLM failures:
  - degraded=true indicates fallback to rating-based ordering
  - Inspect logs for LLM exceptions
- Health check failures:
  - Ensure catalog is present in app state; catalog_loaded=false indicates missing catalog
- CORS issues:
  - Configure api.cors_origins in config.yaml to allow client origins

Operational checks:
- Confirm GROQ_API_KEY is set for LLM ranking
- Validate that the catalog path resolves correctly via config.yaml
- Monitor p50/p95 latencies and token usage for cost planning

**Section sources**
- [recommend.py:20-26](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L20-L26)
- [recommend.py:50-56](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L56)
- [app.py:56-59](file://src/restaurant_rec/phases/phase4/app.py#L56-L59)
- [config.yaml:23-27](file://config.yaml#L23-L27)
- [phase-wise-architecture.md:407-415](file://phase-wise-architecture.md#L407-L415)

## Conclusion
The API provides a robust foundation for restaurant discovery and recommendations:
- Health endpoint enables quick system checks
- Discovery endpoints supply curated option lists
- Recommendation endpoint enforces strict validation, deterministic filtering, and graceful fallbacks
- Clients should integrate discovery endpoints for dynamic dropdowns and handle meta.degraded for transparent fallback behavior