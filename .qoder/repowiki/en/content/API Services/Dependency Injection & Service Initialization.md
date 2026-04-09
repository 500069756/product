# Dependency Injection & Service Initialization

<cite>
**Referenced Files in This Document**
- [app.py](file://src/restaurant_rec/phases/phase4/app.py)
- [deps.py](file://src/restaurant_rec/phases/phase4/deps.py)
- [config.py](file://src/restaurant_rec/config.py)
- [catalog_loader.py](file://src/restaurant_rec/phases/phase2/catalog_loader.py)
- [discovery.py](file://src/restaurant_rec/phases/phase4/routes/discovery.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [models.py](file://src/restaurant_rec/phases/phase4/models.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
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
This document explains the dependency injection system and service initialization in the FastAPI application. It focuses on the lifespan manager that orchestrates application startup and shutdown, including configuration loading, catalog initialization, and error handling during startup failures. It also documents dependency injection patterns used across the application, how services are instantiated and shared across requests, the catalog loading process and path resolution mechanisms, configuration validation, examples of dependency usage in route handlers, error propagation strategies, and service lifecycle management. Finally, it addresses memory management, resource cleanup, and graceful shutdown procedures.

## Project Structure
The FastAPI application is organized into phases that encapsulate concerns:
- Phase 4: API and presentation, including the FastAPI app factory, dependency providers, routes, and response models.
- Phase 2: Data filtering and preferences, including catalog loading and filtering logic.
- Phase 3: Ranking via an external LLM client, integrated into the recommendation pipeline.
- Shared configuration: centralized configuration loading and path resolution.

```mermaid
graph TB
subgraph "Phase 4"
A["app.py<br/>FastAPI app + lifespan"]
B["deps.py<br/>Dependency providers"]
C["routes/discovery.py<br/>GET /localities, /locations"]
D["routes/recommend.py<br/>POST /recommend"]
E["models.py<br/>Pydantic models"]
end
subgraph "Phase 2"
F["preferences.py<br/>UserPreferences"]
G["catalog_loader.py<br/>load_catalog()"]
end
subgraph "Phase 3"
H["rank.py<br/>rank_shortlist_with_groq()"]
end
subgraph "Shared"
I["config.py<br/>AppConfig + load_config() + resolve_path()"]
J["config.yaml<br/>YAML configuration"]
end
A --> B
A --> C
A --> D
D --> F
D --> G
D --> H
A --> I
I --> J
```

**Diagram sources**
- [app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [config.py:48-66](file://src/restaurant_rec/config.py#L48-L66)
- [config.yaml:1-28](file://config.yaml#L1-L28)

**Section sources**
- [app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [config.py:48-66](file://src/restaurant_rec/config.py#L48-L66)

## Core Components
- Lifespan manager: Initializes configuration and loads the catalog into app state before serving requests and yields control to the server.
- Dependency providers: Lightweight functions that expose app.state resources to route handlers via FastAPI’s Depends.
- Route handlers: Use injected dependencies to access configuration and the catalog, and orchestrate downstream processing.
- Catalog loader: Validates presence and schema of the catalog file and returns a DataFrame.
- Configuration: Centralized Pydantic models for configuration with YAML-backed loading and path resolution helpers.

Key responsibilities:
- Startup: Load YAML config, resolve paths, load catalog, and store them in app.state.
- Runtime: Provide config and catalog to all routes via dependency injection.
- Shutdown: FastAPI lifespan ensures cleanup occurs after the server stops.

**Section sources**
- [app.py:19-36](file://src/restaurant_rec/phases/phase4/app.py#L19-L36)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [config.py:48-66](file://src/restaurant_rec/config.py#L48-L66)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)

## Architecture Overview
The application uses FastAPI’s lifespan to manage long-lived resources and dependency injection to share them across requests.

```mermaid
sequenceDiagram
participant Proc as "Process"
participant FA as "FastAPI App"
participant Life as "lifespan()"
participant CFG as "load_config()"
participant RES as "resolve_path()"
participant CL as "load_catalog()"
participant RT1 as "GET /api/v1/localities"
participant RT2 as "GET /api/v1/locations"
participant RT3 as "POST /api/v1/recommend"
Proc->>FA : create_app()
FA->>Life : enter lifespan
Life->>CFG : load_config()
Life->>RES : resolve_path(config, "processed_catalog")
Life->>CL : load_catalog(resolved_path)
CL-->>Life : DataFrame
Life-->>FA : yield (ready)
FA-->>Proc : server running
RT1->>FA : Depends(get_catalog)
FA-->>RT1 : pd.DataFrame
RT2->>FA : Depends(get_catalog)
FA-->>RT2 : pd.DataFrame
RT3->>FA : Depends(get_config), Depends(get_catalog)
FA-->>RT3 : AppConfig, pd.DataFrame
```

**Diagram sources**
- [app.py:19-36](file://src/restaurant_rec/phases/phase4/app.py#L19-L36)
- [config.py:48-66](file://src/restaurant_rec/config.py#L48-L66)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)

## Detailed Component Analysis

### Lifespan Manager and Startup Flow
- Loads configuration from YAML using a Pydantic model.
- Resolves the catalog path using a helper that reads from the configuration.
- Attempts to load the catalog; on failure, logs an error and re-raises to prevent serving without a catalog.
- Stores the loaded catalog and configuration in app.state for later retrieval by dependencies.

```mermaid
flowchart TD
Start(["Startup"]) --> LoadCfg["load_config()"]
LoadCfg --> ResolvePath["resolve_path(config, 'processed_catalog')"]
ResolvePath --> TryLoad["load_catalog(resolved_path)"]
TryLoad --> Loaded{"Loaded?"}
Loaded --> |Yes| StoreState["Store config and catalog in app.state"]
Loaded --> |No| LogErr["Log error and re-raise"]
StoreState --> Ready(["Server ready"])
LogErr --> Fail(["Startup fails"])
```

**Diagram sources**
- [app.py:19-36](file://src/restaurant_rec/phases/phase4/app.py#L19-L36)
- [config.py:48-66](file://src/restaurant_rec/config.py#L48-L66)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)

**Section sources**
- [app.py:19-36](file://src/restaurant_rec/phases/phase4/app.py#L19-L36)
- [config.py:48-66](file://src/restaurant_rec/config.py#L48-L66)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)

### Dependency Providers
- get_config: Returns the application configuration stored in app.state.
- get_catalog: Returns the loaded catalog DataFrame stored in app.state.

These providers enable route handlers to declare dependencies via Depends, ensuring a clean separation of concerns and predictable resource sharing.

```mermaid
classDiagram
class ConfigProvider {
+get_config(request) AppConfig
}
class CatalogProvider {
+get_catalog(request) DataFrame
}
class FastAPIApp {
+state.config AppConfig
+state.catalog DataFrame
}
ConfigProvider --> FastAPIApp : "reads"
CatalogProvider --> FastAPIApp : "reads"
```

**Diagram sources**
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [app.py:22-29](file://src/restaurant_rec/phases/phase4/app.py#L22-L29)

**Section sources**
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [app.py:22-29](file://src/restaurant_rec/phases/phase4/app.py#L22-L29)

### Route Handlers and Dependency Usage
- Discovery routes:
  - GET /api/v1/localities and /api/v1/locations depend on get_catalog to compute unique localities and locations.
- Recommendation route:
  - POST /api/v1/recommend depends on both get_config and get_catalog.
  - Orchestrates filtering (phase 2) and optional ranking (phase 3) with graceful fallback on errors.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Router as "recommend router"
participant DepCfg as "Depends(get_config)"
participant DepCat as "Depends(get_catalog)"
participant Filter as "filter_restaurants()"
participant Rank as "rank_shortlist_with_groq()"
participant Model as "RecommendResponse"
Client->>Router : POST /api/v1/recommend
Router->>DepCfg : resolve AppConfig
DepCfg-->>Router : AppConfig
Router->>DepCat : resolve DataFrame
DepCat-->>Router : DataFrame
Router->>Filter : filter_restaurants(catalog, prefs, filter_cfg)
Filter-->>Router : FilterResult
alt shortlist not empty
Router->>Rank : rank_shortlist_with_groq(shortlist, prefs, llm_cfg)
Rank-->>Router : LlmRecommendationResponse
Router->>Model : build response
else empty shortlist
Router->>Model : build empty response with meta
end
Router-->>Client : RecommendResponse
```

**Diagram sources**
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)

**Section sources**
- [discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)

### Catalog Loading and Path Resolution
- Path resolution:
  - resolve_path reads a configured key from config.paths and returns a Path relative to the current working directory.
  - If the path is not set, raises a ValueError.
- Catalog loading:
  - load_catalog reads a Parquet file and validates required columns.
  - Raises FileNotFoundError if the file does not exist.
  - Raises ValueError if required columns are missing.

```mermaid
flowchart TD
A["resolve_path(config, key)"] --> B{"paths.key is set?"}
B --> |No| C["Raise ValueError"]
B --> |Yes| D["Return Path(relative)"]
D --> E["load_catalog(path)"]
E --> F{"File exists?"}
F --> |No| G["Raise FileNotFoundError"]
F --> |Yes| H["Read Parquet"]
H --> I{"Required columns present?"}
I --> |No| J["Raise ValueError"]
I --> |Yes| K["Return DataFrame"]
```

**Diagram sources**
- [config.py:60-66](file://src/restaurant_rec/config.py#L60-L66)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)

**Section sources**
- [config.py:60-66](file://src/restaurant_rec/config.py#L60-L66)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)

### Configuration Validation and Defaults
- AppConfig aggregates nested models for paths, dataset, filter, LLM, and API settings.
- load_config:
  - Reads YAML from a configurable path or defaults to config.yaml.
  - If the file is missing, returns default AppConfig values.
  - Validates and constructs the AppConfig model from the parsed dictionary.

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
+string|None raw_snapshot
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
- [config.py:10-46](file://src/restaurant_rec/config.py#L10-L46)

**Section sources**
- [config.py:48-58](file://src/restaurant_rec/config.py#L48-L58)
- [config.yaml:1-28](file://config.yaml#L1-L28)

### Error Propagation Strategies
- Startup-time failures:
  - Catalog loading exceptions are logged and re-raised to prevent serving without a catalog.
- Runtime failures:
  - Recommendation pipeline wraps LLM calls; on exception, logs and falls back to returning a ranked shortlist directly.
  - Empty shortlist scenarios return structured responses with metadata indicating the reason.

```mermaid
flowchart TD
S(["Recommendation Entry"]) --> F["Filter shortlist"]
F --> Empty{"Shortlist empty?"}
Empty --> |Yes| Meta["Set meta.empty_reason"] --> Resp["Return empty response"]
Empty --> |No| CallLLM["Call rank_shortlist_with_groq()"]
CallLLM --> Ok{"Success?"}
Ok --> |Yes| Build["Build response from LLM + catalog"]
Ok --> |No| Degraded["Set meta.degraded=true"] --> Fallback["Fallback to sorted shortlist"]
Build --> Out(["Return response"])
Fallback --> Out
Resp --> Out
```

**Diagram sources**
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)

**Section sources**
- [app.py:31-33](file://src/restaurant_rec/phases/phase4/app.py#L31-L33)
- [recommend.py:50-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L57)

### Service Lifecycle Management and Graceful Shutdown
- The lifespan manager stores configuration and catalog in app.state prior to serving requests.
- FastAPI’s lifespan context manager controls the server lifecycle; after yielding, the server runs until stopped.
- No explicit teardown steps are defined in the lifespan; therefore, resources are released when the process terminates.

Best practices:
- Add a shutdown hook in lifespan to release external resources if needed.
- Ensure catalog and config are immutable after initialization to avoid race conditions.

**Section sources**
- [app.py:19-36](file://src/restaurant_rec/phases/phase4/app.py#L19-L36)

## Dependency Analysis
The dependency graph highlights how routes depend on dependency providers, which in turn rely on app.state populated by the lifespan manager.

```mermaid
graph LR
Life["lifespan()"] --> State["app.state.config, app.state.catalog"]
DepCfg["get_config()"] --> State
DepCat["get_catalog()"] --> State
R1["/api/v1/localities"] --> DepCat
R2["/api/v1/locations"] --> DepCat
R3["/api/v1/recommend"] --> DepCfg
R3 --> DepCat
```

**Diagram sources**
- [app.py:19-36](file://src/restaurant_rec/phases/phase4/app.py#L19-L36)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)

**Section sources**
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)

## Performance Considerations
- Catalog size: Large catalogs increase memory usage and processing time. Consider indexing or partitioning strategies if scaling.
- Dependency reuse: Dependencies are resolved per-request but backed by app.state, minimizing repeated I/O.
- Filtering and ranking: Shortlist size and LLM token limits impact latency; tune FilterConfig and LlmConfig accordingly.
- Static assets: Mounting static files improves frontend delivery performance.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Catalog not found:
  - Ensure the configured path exists and is readable.
  - Verify resolve_path returns the intended absolute path.
- Missing required columns:
  - Confirm the catalog Parquet contains all required fields.
- Startup fails with configuration errors:
  - Validate config.yaml and ensure keys match AppConfig.
- Recommendation failures:
  - Check LLM availability and timeouts; the pipeline falls back gracefully when LLM calls fail.
- Health endpoint:
  - Use the /health endpoint to verify catalog readiness.

**Section sources**
- [app.py:25-33](file://src/restaurant_rec/phases/phase4/app.py#L25-L33)
- [catalog_loader.py:27-34](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L27-L34)
- [config.py:48-58](file://src/restaurant_rec/config.py#L48-L58)
- [recommend.py:50-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L57)

## Conclusion
The application employs FastAPI’s lifespan to centralize startup tasks and dependency providers to share configuration and the catalog across requests. The system validates configuration from YAML, resolves paths, and loads a validated catalog into app.state. Route handlers consume these dependencies to implement discovery and recommendation features with robust error handling and graceful fallbacks. While the current lifespan does not define explicit teardown, the architecture supports straightforward extension for resource cleanup and graceful shutdown.