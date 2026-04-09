# API Services

<cite>
**Referenced Files in This Document**
- [app.py](file://src/restaurant_rec/phases/phase4/app.py)
- [discovery.py](file://src/restaurant_rec/phases/phase4/routes/discovery.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [deps.py](file://src/restaurant_rec/phases/phase4/deps.py)
- [models.py](file://src/restaurant_rec/phases/phase4/models.py)
- [config.py](file://src/restaurant_rec/config.py)
- [config.yaml](file://config.yaml)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [catalog_loader.py](file://src/restaurant_rec/phases/phase2/catalog_loader.py)
- [page.tsx](file://frontend/app/page.tsx)
- [ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)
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
This document describes the FastAPI-based service layer for the restaurant recommendation system. It covers HTTP endpoints, request/response schemas, dependency injection, service initialization, CORS configuration, static file serving, health checks, and practical client integration patterns. It also outlines authentication, rate limiting, and API versioning strategies, along with examples for common usage scenarios.

## Project Structure
The service layer is organized under a dedicated phase-4 FastAPI application that:
- Initializes configuration and loads the processed catalog on startup
- Exposes discovery endpoints for localities and locations
- Exposes a recommendation endpoint that filters and ranks restaurants
- Provides a health check endpoint and serves static assets and a landing page

```mermaid
graph TB
subgraph "FastAPI App"
A["app.py<br/>create_app()"]
B["Routes"]
C["Discovery<br/>routes/discovery.py"]
D["Recommend<br/>routes/recommend.py"]
E["Deps<br/>deps.py"]
F["Models<br/>models.py"]
end
subgraph "Config"
G["config.py<br/>AppConfig, load_config()"]
H["config.yaml"]
end
subgraph "Catalog"
I["phase2/catalog_loader.py<br/>load_catalog()"]
end
A --> B
B --> C
B --> D
D --> E
C --> E
E --> G
A --> G
A --> I
A --> H
D --> F
```

**Diagram sources**
- [app.py:38-70](file://src/restaurant_rec/phases/phase4/app.py#L38-L70)
- [discovery.py:11-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L11-L31)
- [recommend.py:18-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L18-L93)
- [deps.py:9-16](file://src/restaurant_rec/phases/phase4/deps.py#L9-L16)
- [models.py:5-30](file://src/restaurant_rec/phases/phase4/models.py#L5-L30)
- [config.py:40-57](file://src/restaurant_rec/config.py#L40-L57)
- [config.yaml:1-27](file://config.yaml#L1-L27)
- [catalog_loader.py:21-34](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L34)

**Section sources**
- [app.py:38-70](file://src/restaurant_rec/phases/phase4/app.py#L38-L70)
- [config.py:40-57](file://src/restaurant_rec/config.py#L40-L57)
- [config.yaml:1-27](file://config.yaml#L1-L27)

## Core Components
- Application factory and lifecycle: creates the FastAPI app, loads configuration and catalog, registers routers, sets up CORS, static files, and health endpoint.
- Discovery router: GET endpoints for localities and locations derived from the catalog.
- Recommendation router: POST endpoint that filters candidates, optionally ranks via LLM, and returns structured results.
- Dependency injection: lightweight providers for config and catalog.
- Data models: Pydantic models for responses and metadata.
- Configuration: YAML-driven configuration for paths, filtering, LLM, and API settings.

**Section sources**
- [app.py:19-35](file://src/restaurant_rec/phases/phase4/app.py#L19-L35)
- [app.py:38-70](file://src/restaurant_rec/phases/phase4/app.py#L38-L70)
- [discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [deps.py:9-16](file://src/restaurant_rec/phases/phase4/deps.py#L9-L16)
- [models.py:5-30](file://src/restaurant_rec/phases/phase4/models.py#L5-L30)
- [config.py:40-57](file://src/restaurant_rec/config.py#L40-L57)

## Architecture Overview
The service initializes on startup, validates the presence of the catalog, and exposes:
- Health check endpoint
- Discovery endpoints for localities and locations
- Recommendation endpoint
- Static asset serving and a root landing page

```mermaid
sequenceDiagram
participant Client as "Client"
participant App as "FastAPI App"
participant Config as "Config Loader"
participant Catalog as "Catalog Loader"
participant Disc as "Discovery Router"
participant Rec as "Recommend Router"
Client->>App : GET /health
App-->>Client : {status, catalog_loaded}
Client->>Disc : GET /api/v1/localities
Disc-->>Client : {localities}
Client->>Disc : GET /api/v1/locations
Disc-->>Client : {locations}
Client->>Rec : POST /api/v1/recommend
Rec->>Rec : Filter candidates
Rec->>Rec : Optional LLM ranking
Rec-->>Client : {items, summary, meta}
```

**Diagram sources**
- [app.py:56-59](file://src/restaurant_rec/phases/phase4/app.py#L56-L59)
- [discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

## Detailed Component Analysis

### Health Endpoint
- Method: GET
- Path: /health
- Purpose: Reports service status and whether the catalog was loaded during startup.
- Response shape: Dictionary containing status and catalog_loaded flags.

Usage example:
- curl -s http://127.0.0.1:8000/health

**Section sources**
- [app.py:56-59](file://src/restaurant_rec/phases/phase4/app.py#L56-L59)

### Discovery Endpoints

#### GET /api/v1/localities
- Description: Returns a sorted list of distinct localities extracted from the catalog.
- Response model: LocalityResponse with a localities array.
- Behavior: If the locality column is absent, returns an empty list.

Example request:
- curl -s http://127.0.0.1:8000/api/v1/localities

Example response:
- {"localities": ["Area A", "Area B", ...]}

**Section sources**
- [discovery.py:14-21](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L21)
- [models.py:26-27](file://src/restaurant_rec/phases/phase4/models.py#L26-L27)

#### GET /api/v1/locations
- Description: Returns a sorted list of distinct city names (locations) from the catalog.
- Response model: LocationResponse with a locations array.
- Behavior: If the city column is absent, returns an empty list.

Example request:
- curl -s http://127.0.0.1:8000/api/v1/locations

Example response:
- {"locations": ["City X", "City Y", ...]}

**Section sources**
- [discovery.py:24-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L24-L31)
- [models.py:29-30](file://src/restaurant_rec/phases/phase4/models.py#L29-L30)

### Recommendation Endpoint

#### POST /api/v1/recommend
- Description: Accepts user preferences and returns ranked restaurant recommendations.
- Request body model: UserPreferences
- Response model: RecommendResponse with items, summary, and meta
- Processing stages:
  - Filtering: shortlist candidates based on preferences and configuration
  - Ranking: optional LLM-based ranking with graceful fallback
  - Merging: enriches results with catalog data and formats output

Request schema (UserPreferences):
- locality: string (required, trimmed and validated)
- budget_max_inr: number (INR, > 0 and <= 50000)
- cuisine: string or array of strings (required, normalized)
- min_rating: number (0 to 5)
- extras: string (optional)

Response schema (RecommendResponse):
- items: array of RecommendItem
- summary: string
- meta: RecommendMeta

RecommendItem fields:
- id, name, cuisines (array), rating, cost_for_two, locality, explanation, rank

RecommendMeta fields:
- prompt_version, degraded, relax_applied, empty_reason

Common usage pattern:
- Client collects locality, budget range, preferred cuisines, and minimum rating
- Sends POST /api/v1/recommend with UserPreferences
- Renders items with explanations and summary

Error handling highlights:
- Empty shortlist: returns empty items with a human-readable summary and meta.empty_reason
- LLM failure: logs the error and falls back to a rating-based ordering
- Hallucinated restaurant IDs: logs warnings and skips invalid entries

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "POST /api/v1/recommend"
participant Filter as "Filter Module"
participant Rank as "Rank Module"
participant Catalog as "Catalog"
Client->>API : UserPreferences
API->>Filter : filter_restaurants(catalog, prefs, filter_cfg)
Filter-->>API : shortlist + empty_reason
API->>API : build meta
alt shortlist empty
API-->>Client : items=[], summary, meta.empty_reason
else shortlist not empty
API->>Rank : rank_shortlist_with_groq(shortlist, prefs, llm_cfg)
alt LLM succeeds
Rank-->>API : recommendations + summary
API->>Catalog : merge with catalog data
API-->>Client : items, summary, meta
else LLM fails
API->>API : fallback_recommendation()
API-->>Client : items (rating-based), summary, meta.degraded=true
end
end
```

**Diagram sources**
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [recommend.py:96-124](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L96-L124)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [models.py:5-24](file://src/restaurant_rec/phases/phase4/models.py#L5-L24)

**Section sources**
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [recommend.py:96-124](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L96-L124)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [models.py:5-24](file://src/restaurant_rec/phases/phase4/models.py#L5-L24)

### Dependency Injection and Service Initialization
- Config retrieval: get_config depends on the FastAPI Request to fetch AppConfig from app.state
- Catalog retrieval: get_catalog depends on the FastAPI Request to fetch the preloaded DataFrame from app.state
- Startup lifecycle: lifespan loads configuration and catalog, stores them in app.state, and surfaces errors if catalog loading fails

```mermaid
flowchart TD
Start(["App Startup"]) --> LoadCfg["Load config.yaml into AppConfig"]
LoadCfg --> StoreCfg["Store config in app.state.config"]
StoreCfg --> ResolvePath["Resolve processed_catalog path"]
ResolvePath --> LoadCat["Load Parquet catalog into DataFrame"]
LoadCat --> StoreCat["Store DataFrame in app.state.catalog"]
StoreCat --> Ready(["App Ready"])
```

**Diagram sources**
- [app.py:19-35](file://src/restaurant_rec/phases/phase4/app.py#L19-L35)
- [config.py:48-57](file://src/restaurant_rec/config.py#L48-L57)
- [config.py:60-65](file://src/restaurant_rec/config.py#L60-L65)
- [catalog_loader.py:21-34](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L34)

**Section sources**
- [deps.py:9-16](file://src/restaurant_rec/phases/phase4/deps.py#L9-L16)
- [app.py:19-35](file://src/restaurant_rec/phases/phase4/app.py#L19-L35)
- [config.py:48-57](file://src/restaurant_rec/config.py#L48-L57)
- [config.yaml:1-27](file://config.yaml#L1-L27)
- [catalog_loader.py:21-34](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L34)

### CORS Configuration
- Origins are configured via config.api.cors_origins
- If present, the app adds CORSMiddleware allowing credentials, all methods, and all headers

Example configuration:
- config.yaml api.cors_origins lists allowed origins

**Section sources**
- [app.py:47-54](file://src/restaurant_rec/phases/phase4/app.py#L47-L54)
- [config.yaml:23-27](file://config.yaml#L23-L27)
- [config.py:36-38](file://src/restaurant_rec/config.py#L36-L38)

### Static File Serving and Landing Page
- Static assets mounted at /static pointing to web/static
- Root GET "/" serves web/index.html as a FileResponse

**Section sources**
- [app.py:64-68](file://src/restaurant_rec/phases/phase4/app.py#L64-L68)

## Dependency Analysis
The service composes modular components with clear boundaries:
- Routes depend on dependency providers to access config and catalog
- Recommendation logic integrates filtering and optional LLM ranking
- Models define the contract for request/response payloads

```mermaid
graph LR
R1["recommend.py"] --> D1["deps.py:get_config"]
R1 --> D2["deps.py:get_catalog"]
R1 --> M1["models.py"]
R1 --> P1["preferences.py"]
D1 --> C1["config.py"]
D2 --> CL["catalog_loader.py"]
R2["discovery.py"] --> D2
R2 --> M1
```

**Diagram sources**
- [recommend.py:13-14](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L13-L14)
- [recommend.py:32-33](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L32-L33)
- [deps.py:9-16](file://src/restaurant_rec/phases/phase4/deps.py#L9-L16)
- [models.py:5-24](file://src/restaurant_rec/phases/phase4/models.py#L5-L24)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [config.py:40-57](file://src/restaurant_rec/config.py#L40-L57)
- [catalog_loader.py:21-34](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L34)
- [discovery.py:8-9](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L8-L9)

**Section sources**
- [recommend.py:13-14](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L13-L14)
- [recommend.py:32-33](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L32-L33)
- [deps.py:9-16](file://src/restaurant_rec/phases/phase4/deps.py#L9-L16)
- [models.py:5-24](file://src/restaurant_rec/phases/phase4/models.py#L5-L24)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [config.py:40-57](file://src/restaurant_rec/config.py#L40-L57)
- [catalog_loader.py:21-34](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L34)
- [discovery.py:8-9](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L8-L9)

## Performance Considerations
- Catalog loading occurs once at startup; subsequent requests avoid IO overhead
- Filtering shortlists candidates to a bounded number reduces downstream computation
- LLM calls are optional; fallback ensures availability even when external services are unavailable
- Consider caching frequently accessed discovery lists if catalogs change infrequently

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Catalog not found or missing columns: startup raises an error; ensure Phase 1 ingestion produced the expected Parquet and required columns
- LLM recommendation failures: logged and followed by a fallback ranking; monitor logs for degraded mode
- Empty recommendations: meta.empty_reason indicates why no results were found; adjust preferences accordingly
- CORS errors: verify config.api.cors_origins includes the origin of the consuming client

**Section sources**
- [app.py:27-33](file://src/restaurant_rec/phases/phase4/app.py#L27-L33)
- [catalog_loader.py:27-33](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L27-L33)
- [recommend.py:50-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L57)
- [recommend.py:43-47](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L43-L47)
- [app.py:47-54](file://src/restaurant_rec/phases/phase4/app.py#L47-L54)

## Conclusion
The service provides a robust, modular API surface for restaurant discovery and recommendations. It emphasizes reliability through graceful fallbacks, explicit configuration, and clear separation of concerns. Clients can integrate by calling the discovery endpoints to populate UI choices and the recommendation endpoint for personalized results.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### API Versioning Strategy
- All endpoints are prefixed with /api/v1, enabling future versioning without breaking existing clients.

**Section sources**
- [discovery.py:11](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L11)
- [recommend.py:18](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L18)

### Authentication Requirements
- No authentication is enforced by the service layer. If required, integrate middleware or route guards at the application level.

[No sources needed since this section provides general guidance]

### Rate Limiting Considerations
- Not implemented in the current service. Recommended approaches:
  - Use middleware or gateway-level enforcement
  - Apply per-route limits for /api/v1/recommend due to potential LLM costs

[No sources needed since this section provides general guidance]

### Client Implementation Guidelines
- Use the discovery endpoints to populate locality and cuisine selection UIs
- Build UserPreferences from user input and send to /api/v1/recommend
- Render items with explanations and summary; handle meta.degraded and meta.empty_reason appropriately
- Serve static assets from /static and the landing page from /

Example integration points:
- Frontend pages and forms demonstrate UI composition; backend endpoints remain the integration target

**Section sources**
- [ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)
- [page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)