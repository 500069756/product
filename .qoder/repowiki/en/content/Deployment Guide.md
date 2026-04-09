# Deployment Guide

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [config.yaml](file://config.yaml)
- [pyproject.toml](file://pyproject.toml)
- [src/restaurant_rec/config.py](file://src/restaurant_rec/config.py)
- [src/restaurant_rec/phases/phase4/app.py](file://src/restaurant_rec/phases/phase4/app.py)
- [src/restaurant_rec/phases/phase4/routes/discovery.py](file://src/restaurant_rec/phases/phase4/routes/discovery.py)
- [src/restaurant_rec/phases/phase4/routes/recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [src/restaurant_rec/phases/phase3/env_load.py](file://src/restaurant_rec/phases/phase3/env_load.py)
- [frontend/package.json](file://frontend/package.json)
- [frontend/tsconfig.json](file://frontend/tsconfig.json)
- [frontend/next.config.mjs](file://frontend/next.config.mjs)
- [web/index.html](file://web/index.html)
- [web/static/js/app.js](file://web/static/js/app.js)
- [phase-wise-architecture.md](file://phase-wise-architecture.md)
- [.gitignore](file://.gitignore)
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
This guide describes how to deploy the restaurant recommendation system in production. It covers containerization, environment configuration, security hardening, backend and frontend deployment, infrastructure requirements, scaling, monitoring, database/catalog migration and backup, CI/CD setup, and operational runbooks. The system consists of:
- A Python backend built with FastAPI that exposes REST APIs and serves a static web UI.
- A static web interface served alongside the backend.
- A data catalog (Parquet) produced by ingestion and consumed at runtime.

## Project Structure
The repository is organized into:
- Backend service under src/restaurant_rec with modular phases.
- Frontend under frontend using Next.js.
- Static web assets under web/.
- Configuration and packaging metadata under config.yaml, pyproject.toml, and frontend’s package files.
- Tests under tests/.

```mermaid
graph TB
subgraph "Backend"
A["FastAPI App<br/>src/restaurant_rec/phases/phase4/app.py"]
B["Routes<br/>discovery.py / recommend.py"]
C["Config Loader<br/>src/restaurant_rec/config.py"]
D[".env Loader<br/>src/restaurant_rec/phases/phase3/env_load.py"]
end
subgraph "Frontend"
E["Next.js App<br/>frontend/"]
F["Static Assets<br/>web/"]
end
subgraph "Data"
G["Processed Catalog<br/>data/processed/restaurants.parquet"]
H["Config YAML<br/>config.yaml"]
end
E --> |"HTTP requests"| A
A --> |"reads"| G
A --> |"loads"| H
A --> |"uses"| C
A --> |"uses"| D
A --> |"mounts"| F
```

**Diagram sources**
- [src/restaurant_rec/phases/phase4/app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [src/restaurant_rec/phases/phase4/routes/discovery.py:11-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L11-L32)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:18-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L18-L125)
- [src/restaurant_rec/config.py:48-66](file://src/restaurant_rec/config.py#L48-L66)
- [src/restaurant_rec/phases/phase3/env_load.py:41-53](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L53)
- [web/index.html:1-248](file://web/index.html#L1-L248)
- [config.yaml:1-27](file://config.yaml#L1-L27)

**Section sources**
- [README.md:37-51](file://README.md#L37-L51)
- [pyproject.toml:1-38](file://pyproject.toml#L1-L38)
- [frontend/package.json:1-26](file://frontend/package.json#L1-L26)

## Core Components
- Backend API server: FastAPI application with lifecycle hooks to load configuration and the catalog on startup, CORS middleware, health endpoint, and static file mounting.
- Discovery endpoints: Returns lists of localities and cities from the catalog.
- Recommendation endpoint: Filters candidates, optionally ranks with an LLM, merges results, and returns curated recommendations with a graceful fallback.
- Configuration: YAML-driven configuration model with defaults and path resolution.
- Environment secrets: Loads .env/.evn files and exposes GROQ/XAI API keys.
- Static UI: Serves index.html and assets; the frontend JavaScript consumes the backend APIs.

**Section sources**
- [src/restaurant_rec/phases/phase4/app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)
- [src/restaurant_rec/phases/phase4/routes/discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [src/restaurant_rec/phases/phase3/env_load.py:41-53](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L53)
- [web/index.html:1-248](file://web/index.html#L1-L248)
- [web/static/js/app.js:1-128](file://web/static/js/app.js#L1-L128)

## Architecture Overview
The runtime architecture comprises:
- Client browser loads the static UI and sends requests to the backend.
- Backend validates configuration, loads the catalog, and exposes discovery and recommendation endpoints.
- Recommendation endpoint applies filtering, optional LLM ranking, and returns curated results.
- Static assets are served from the backend for simplicity.

```mermaid
graph TB
Client["Browser"]
UI["Static UI<br/>web/index.html + web/static/*"]
API["FastAPI App<br/>phase4/app.py"]
Disc["Discovery Routes<br/>/api/v1/localities, /api/v1/locations"]
Rec["Recommend Route<br/>/api/v1/recommend"]
Cat["Catalog<br/>data/processed/restaurants.parquet"]
Cfg["Config Loader<br/>config.yaml + config.py"]
Env["Env Loader<br/>.env/.evn"]
Client --> UI
UI --> |"fetch /api/v1/localities"| API
UI --> |"POST /api/v1/recommend"| API
API --> Disc
API --> Rec
API --> |"load_config(), resolve_path()"| Cfg
API --> |"load_project_dotenv()"| Env
API --> |"reads"| Cat
```

**Diagram sources**
- [src/restaurant_rec/phases/phase4/app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [src/restaurant_rec/phases/phase4/routes/discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [src/restaurant_rec/config.py:48-66](file://src/restaurant_rec/config.py#L48-L66)
- [src/restaurant_rec/phases/phase3/env_load.py:41-53](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L53)
- [web/index.html:1-248](file://web/index.html#L1-L248)

## Detailed Component Analysis

### Backend API Server
- Lifecycle: Loads configuration and the catalog on startup; logs catalog size and raises on failure.
- CORS: Conditionally enabled based on configured origins.
- Health: Returns status and whether the catalog was loaded.
- Static files: Mounts web/static at /static and serves web/index.html at "/".
- Dependencies: Uses catalog loader and route modules.

```mermaid
sequenceDiagram
participant Client as "Client"
participant App as "FastAPI App"
participant Cfg as "Config Loader"
participant Cat as "Catalog"
participant Disc as "Discovery Routes"
participant Rec as "Recommend Route"
Client->>App : GET /
App-->>Client : 200 HTML (index.html)
Client->>App : GET /health
App-->>Client : 200 {status, catalog_loaded}
Client->>App : GET /api/v1/localities
App->>Cfg : load_config()
App->>Cat : load_catalog(resolve_path)
App-->>Client : 200 Localities
Client->>App : POST /api/v1/recommend
App->>Disc : filter + rank (via deps)
App-->>Client : 200 Recommendations
```

**Diagram sources**
- [src/restaurant_rec/phases/phase4/app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)
- [src/restaurant_rec/phases/phase4/routes/discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [src/restaurant_rec/config.py:48-66](file://src/restaurant_rec/config.py#L48-L66)

**Section sources**
- [src/restaurant_rec/phases/phase4/app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)

### Discovery Endpoints
- Localities: Returns unique, non-null localities from the catalog.
- Locations: Returns unique, non-null city names from the catalog.

```mermaid
flowchart TD
Start(["GET /api/v1/localities"]) --> CheckCol["Check 'locality' column"]
CheckCol --> HasCol{"Has column?"}
HasCol --> |No| ReturnEmpty["Return []"]
HasCol --> |Yes| DropNull["Drop nulls and deduplicate"]
DropNull --> Sort["Sort alphabetically"]
Sort --> ReturnList["Return list"]
```

**Diagram sources**
- [src/restaurant_rec/phases/phase4/routes/discovery.py:14-21](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L21)

**Section sources**
- [src/restaurant_rec/phases/phase4/routes/discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)

### Recommendation Endpoint
- Filtering: Applies user preferences against the catalog.
- Empty handling: Returns a structured message based on the empty reason.
- LLM ranking: Calls external LLM; on failure, falls back to rating-based ordering.
- Merging: Matches LLM results to catalog records and constructs response items.

```mermaid
flowchart TD
Enter(["POST /api/v1/recommend"]) --> Filter["Filter catalog by preferences"]
Filter --> ShortlistEmpty{"Shortlist empty?"}
ShortlistEmpty --> |Yes| EmptyMsg["Build empty summary"]
EmptyMsg --> ReturnEmpty["Return items=[] + summary + meta"]
ShortlistEmpty --> |No| Rank["Rank shortlist via LLM"]
Rank --> RankOK{"Ranking succeeded?"}
RankOK --> |Yes| Merge["Merge with catalog"]
RankOK --> |No| Degraded["Set degraded=true"]
Degraded --> Fallback["Fallback to rating-based top-k"]
Merge --> Sort["Sort by rank"]
Fallback --> Sort
Sort --> Return["Return items + summary + meta"]
```

**Diagram sources**
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

**Section sources**
- [src/restaurant_rec/phases/phase4/routes/recommend.py:29-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L125)

### Configuration Management
- YAML config: Paths, dataset, filters, LLM settings, and API CORS.
- Config loader: Reads config.yaml, validates with Pydantic, and resolves absolute paths.
- Defaults: If config.yaml is absent, uses sensible defaults.

**Section sources**
- [config.yaml:1-27](file://config.yaml#L1-L27)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)

### Environment Secrets
- Loads .env and .evn from project root if present.
- Exposes GROQ_API_KEY or XAI_API_KEY for LLM calls.
- Does not override existing environment variables.

**Section sources**
- [src/restaurant_rec/phases/phase3/env_load.py:41-53](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L53)
- [README.md:14-14](file://README.md#L14-L14)

### Static Web Interface
- Index page: Provides a form for preferences and renders results.
- Client script: Fetches localities, submits preferences, and displays recommendations.
- Asset hosting: Backend mounts web/static and serves index.html at root.

**Section sources**
- [web/index.html:1-248](file://web/index.html#L1-L248)
- [web/static/js/app.js:1-128](file://web/static/js/app.js#L1-L128)
- [src/restaurant_rec/phases/phase4/app.py:64-69](file://src/restaurant_rec/phases/phase4/app.py#L64-L69)

## Dependency Analysis
- Backend depends on:
  - Configuration loader for runtime settings.
  - Catalog loader for dataset access.
  - Route modules for API surface.
  - Environment loader for secrets.
- Frontend depends on:
  - Next.js runtime and build system.
  - Static assets under web/.

```mermaid
graph LR
Pkg["pyproject.toml"]
Cfg["config.yaml"]
App["phase4/app.py"]
Disc["routes/discovery.py"]
Rec["routes/recommend.py"]
Conf["config.py"]
Env["phase3/env_load.py"]
FE_Pkg["frontend/package.json"]
FE_TS["frontend/tsconfig.json"]
FE_Next["frontend/next.config.mjs"]
UI["web/index.html"]
Pkg --> App
Cfg --> Conf
App --> Disc
App --> Rec
App --> Conf
App --> Env
FE_Pkg --> FE_TS
FE_Pkg --> FE_Next
App --> UI
```

**Diagram sources**
- [pyproject.toml:1-38](file://pyproject.toml#L1-L38)
- [config.yaml:1-27](file://config.yaml#L1-L27)
- [src/restaurant_rec/phases/phase4/app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [src/restaurant_rec/phases/phase4/routes/discovery.py:11-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L11-L32)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:18-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L18-L125)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [src/restaurant_rec/phases/phase3/env_load.py:41-53](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L53)
- [frontend/package.json:1-26](file://frontend/package.json#L1-L26)
- [frontend/tsconfig.json:1-27](file://frontend/tsconfig.json#L1-L27)
- [frontend/next.config.mjs:1-5](file://frontend/next.config.mjs#L1-L5)
- [web/index.html:1-248](file://web/index.html#L1-L248)

**Section sources**
- [pyproject.toml:7-17](file://pyproject.toml#L7-L17)
- [frontend/package.json:11-24](file://frontend/package.json#L11-L24)

## Performance Considerations
- Catalog size: Startup loads the entire catalog; keep it optimized and consider indexing strategies if extending to databases.
- LLM calls: External dependency; apply timeouts and retries, and enable fallback behavior.
- Caching: Consider caching recommendations keyed by preferences and prompt version to reduce LLM usage.
- Concurrency: Tune ASGI workers and keep-alive timeouts; monitor latency under load.
- Static assets: Serve via CDN or reverse proxy for reduced latency.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common deployment issues and resolutions:
- Catalog not loaded on startup:
  - Ensure the processed catalog exists at the configured path.
  - Verify permissions and path resolution.
- CORS errors:
  - Add client origins to the API CORS configuration.
- LLM failures:
  - Confirm API key presence and validity.
  - Expect fallback behavior when LLM calls fail.
- Health endpoint reports catalog not loaded:
  - Validate ingestion completed and catalog path is correct.
- Static UI not rendering:
  - Confirm backend is mounting web/static and serving index.html.

**Section sources**
- [src/restaurant_rec/phases/phase4/app.py:21-35](file://src/restaurant_rec/phases/phase4/app.py#L21-L35)
- [src/restaurant_rec/phases/phase4/app.py:47-54](file://src/restaurant_rec/phases/phase4/app.py#L47-L54)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:50-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L57)
- [src/restaurant_rec/config.py:60-66](file://src/restaurant_rec/config.py#L60-L66)
- [config.yaml:24-27](file://config.yaml#L24-L27)

## Conclusion
This guide outlined a pragmatic deployment approach for the restaurant recommendation system. By containerizing the backend, managing configuration and secrets carefully, serving static assets through the backend, and implementing robust fallbacks and monitoring, teams can operate a reliable, secure, and scalable system.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### A. Containerization Options
- Backend container:
  - Image: Python 3.11+ base.
  - Install dependencies from pyproject.toml.
  - Copy application code; do not copy .env.
  - Mount or bake the processed catalog into the container filesystem.
  - Set GROQ_API_KEY via orchestrator secrets.
  - Entrypoint runs the ASGI server (e.g., uvicorn) on the configured host/port.
- Frontend container:
  - Build static assets with Next.js.
  - Serve via a lightweight HTTP server or mount in the backend container.
- Static assets:
  - Keep web/static mounted under /static and index.html served at /.

**Section sources**
- [pyproject.toml:1-38](file://pyproject.toml#L1-L38)
- [src/restaurant_rec/phases/phase4/app.py:64-69](file://src/restaurant_rec/phases/phase4/app.py#L64-L69)
- [phase-wise-architecture.md:517-524](file://phase-wise-architecture.md#L517-L524)

### B. Environment Configuration Management
- config.yaml: Centralized runtime settings for paths, dataset, filters, LLM, and CORS.
- .env/.evn: API keys and overrides; loaded by the environment loader.
- Defaults: If config.yaml is missing, the system uses safe defaults.

**Section sources**
- [config.yaml:1-27](file://config.yaml#L1-L27)
- [src/restaurant_rec/config.py:48-57](file://src/restaurant_rec/config.py#L48-L57)
- [src/restaurant_rec/phases/phase3/env_load.py:41-53](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L53)

### C. Production Security Considerations
- Secrets:
  - Never commit .env/.evn; ensure they are excluded by .gitignore.
  - Provide keys via orchestrator secrets.
- Network exposure:
  - Restrict CORS origins to trusted domains.
  - Apply rate limiting and input validation for free-text fields.
- Dependencies:
  - Keep fastapi, httpx, and groq updated to address security patches.

**Section sources**
- [.gitignore:6-7](file://.gitignore#L6-L7)
- [config.yaml:24-27](file://config.yaml#L24-L27)
- [phase-wise-architecture.md:525-531](file://phase-wise-architecture.md#L525-L531)

### D. Deployment Process: Backend and Frontend
- Backend:
  - Build container image; copy app code; do not copy .env.
  - Mount or bake restaurants.parquet.
  - Set GROQ_API_KEY in orchestrator secrets.
  - Health check: GET /health and verify catalog loaded.
  - Rolling restart after catalog updates.
- Frontend:
  - Build static site with Next.js.
  - Serve via backend container or CDN.

**Section sources**
- [phase-wise-architecture.md:517-524](file://phase-wise-architecture.md#L517-L524)
- [frontend/package.json:5-10](file://frontend/package.json#L5-L10)

### E. Infrastructure Requirements
- Compute:
  - CPU/RAM proportional to catalog size and expected concurrency.
- Storage:
  - Persistent storage for the processed catalog; consider snapshots for backups.
- Networking:
  - Ingress with TLS termination; allowlist CORS origins.
- Observability:
  - Logs, metrics, and tracing for API latency, LLM durations, and cache hit rates.

[No sources needed since this section provides general guidance]

### F. Scaling Considerations
- Horizontal scaling:
  - Stateless backend; scale replicas behind a load balancer.
  - Use sticky sessions only if required; otherwise rely on shared catalog.
- Vertical scaling:
  - Increase CPU/RAM for higher concurrency and larger catalogs.
- Caching:
  - Cache recommendations keyed by preferences and prompt version.

[No sources needed since this section provides general guidance]

### G. Monitoring Setup Recommendations
- Metrics:
  - Request count, latency (p50/p95), error rates, LLM call durations, cache stats.
- Logs:
  - Structured logs including shortlist size, durations, outcomes, and empty reasons.
- Alerts:
  - High error rates, slow latencies, missing catalog, and LLM quota issues.

[No sources needed since this section provides general guidance]

### H. Static Web Interface Deployment and Fallbacks
- Serve index.html at / and static assets at /static.
- Fallbacks:
  - Discovery endpoints return empty arrays when columns are missing.
  - Recommendation endpoint falls back to rating-based ordering on LLM failure.

**Section sources**
- [src/restaurant_rec/phases/phase4/app.py:64-69](file://src/restaurant_rec/phases/phase4/app.py#L64-L69)
- [src/restaurant_rec/phases/phase4/routes/discovery.py:17-21](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L17-L21)
- [src/restaurant_rec/phases/phase4/routes/recommend.py:54-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L54-L57)

### I. Database Migration Strategies, Backups, and Disaster Recovery
- Catalog as Parquet:
  - Treat restaurants.parquet as the canonical dataset.
  - Version and snapshot the catalog; validate schema and row counts post-update.
  - Backup: Regular snapshots of the catalog file; restore by replacing the file and performing a rolling restart.
- Disaster recovery:
  - Automated restore from latest snapshot; health check verifies catalog load.

**Section sources**
- [config.yaml:1-3](file://config.yaml#L1-L3)
- [phase-wise-architecture.md:517-524](file://phase-wise-architecture.md#L517-L524)

### J. CI/CD Pipeline Setup, Automated Testing, and Release Management
- CI tasks:
  - Lint and unit tests; optional Groq integration tests.
  - Build backend and frontend artifacts.
- Release management:
  - Tag releases; bake version into images; promote images to staging/production.
- Rollout:
  - Canary or blue/green deployments; health checks before traffic switch.

**Section sources**
- [pyproject.toml:32-38](file://pyproject.toml#L32-L38)
- [README.md:53-63](file://README.md#L53-L63)
- [phase-wise-architecture.md:507-516](file://phase-wise-architecture.md#L507-L516)