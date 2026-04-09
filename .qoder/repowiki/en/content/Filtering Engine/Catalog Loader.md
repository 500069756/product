# Catalog Loader

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [config.py](file://src/restaurant_rec/config.py)
- [catalog_loader.py](file://src/restaurant_rec/phases/phase2/catalog_loader.py)
- [filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [schema.py](file://src/restaurant_rec/phases/phase1/schema.py)
- [validate.py](file://src/restaurant_rec/phases/phase1/validate.py)
- [transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)
- [pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [app.py](file://src/restaurant_rec/phases/phase4/app.py)
- [deps.py](file://src/restaurant_rec/phases/phase4/deps.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [discovery.py](file://src/restaurant_rec/phases/phase4/routes/discovery.py)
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
This document explains the restaurant catalog loading system used by the recommendation pipeline. It covers how the canonical catalog is produced in Phase 1, how it is loaded from Parquet in Phase 2, how it is cached in-memory for performance, and how it is accessed during filtering and discovery operations. It also documents the catalog schema expectations, validation during ingestion, error handling for missing or corrupted files, and practical guidance for performance and troubleshooting.

## Project Structure
The catalog lifecycle spans ingestion, storage, and runtime consumption:
- Ingestion (Phase 1): Loads a dataset from Hugging Face, transforms and validates rows, writes a canonical Parquet catalog and a manifest.
- Storage: The catalog is persisted as a Parquet file and a JSON manifest.
- Runtime (Phase 4): The API server loads the catalog into memory at startup and exposes endpoints that filter and discover from it.

```mermaid
graph TB
subgraph "Phase 1 (Ingestion)"
HF["Hugging Face Dataset"]
ING["ingest.py<br/>load_hf_dataset()"]
MAP["mapping.py<br/>raw_row_to_record()"]
TR["transform.py<br/>validation helpers"]
VAL["validate.py<br/>validation_error_code()"]
DEDUP["transform.py<br/>disambiguate_duplicate_ids()"]
WR["pipeline.py<br/>write Parquet + manifest"]
end
subgraph "Storage"
PQ["data/processed/restaurants.parquet"]
MAN["data/processed/ingest_manifest.json"]
end
subgraph "Phase 4 (Runtime)"
APP["app.py<br/>FastAPI app + lifespan"]
CL["catalog_loader.py<br/>load_catalog()"]
DEPS["deps.py<br/>get_catalog()"]
DISC["routes/discovery.py<br/>/localities, /locations"]
REC["routes/recommend.py<br/>/recommend"]
end
HF --> ING --> MAP --> TR --> VAL --> DEDUP --> WR --> PQ
WR --> MAN
APP --> CL --> DEPS
DEPS --> DISC
DEPS --> REC
```

**Diagram sources**
- [ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [app.py:19-35](file://src/restaurant_rec/phases/phase4/app.py#L19-L35)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

**Section sources**
- [README.md:32-36](file://README.md#L32-L36)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [app.py:19-35](file://src/restaurant_rec/phases/phase4/app.py#L19-L35)

## Core Components
- Catalog loader: Reads the canonical Parquet file and validates required columns.
- Filter module: Applies locality/cuisine/rating/budget filters and sorts candidates deterministically.
- Preferences model: Validates and normalizes user input.
- Ingestion pipeline: Produces the catalog and manifest.
- Runtime app: Loads the catalog at startup and exposes discovery and recommendation endpoints.

Key responsibilities:
- Catalog loader ensures the presence of required columns and raises explicit errors if absent.
- Filter applies masks progressively and supports a configurable relaxation policy for ratings.
- Discovery endpoints expose locality and city lists derived from the catalog.
- Recommendation endpoint consumes the catalog to produce ranked results.

**Section sources**
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [app.py:19-35](file://src/restaurant_rec/phases/phase4/app.py#L19-L35)

## Architecture Overview
The runtime architecture initializes the catalog once at application startup and serves it via dependency injection to route handlers.

```mermaid
sequenceDiagram
participant Client as "Client"
participant App as "FastAPI App"
participant Lifespan as "lifespan()"
participant Loader as "load_catalog()"
participant Catalog as "pd.DataFrame"
Client->>App : GET /health
App->>Client : {"status" : "ok","catalog_loaded" : true}
Client->>App : POST /api/v1/recommend
App->>Loader : load_catalog(processed_catalog)
Loader-->>App : Catalog DataFrame
App->>App : filter_restaurants(catalog, prefs, filter_config)
App-->>Client : RecommendResponse
Client->>App : GET /api/v1/localities
App->>Catalog : select distinct locality
App-->>Client : LocalityResponse
Client->>App : GET /api/v1/locations
App->>Catalog : select distinct city
App-->>Client : LocationResponse
```

**Diagram sources**
- [app.py:19-35](file://src/restaurant_rec/phases/phase4/app.py#L19-L35)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)

## Detailed Component Analysis

### Catalog Schema and Validation During Ingestion
- Canonical schema: The ingestion pipeline writes a Parquet catalog with specific columns aligned to the canonical record model.
- Validation policy: Rows are validated to ensure a non-empty name, a valid rating range when present, and at least one of city or locality.
- Deduplication: Duplicate IDs are resolved by suffixing indices to ensure uniqueness.
- Manifest: A JSON manifest captures counts, drop reasons, dataset provenance, and timestamps.

```mermaid
flowchart TD
Start(["Start Ingest"]) --> LoadHF["Load Hugging Face Dataset"]
LoadHF --> ToDF["Convert to Pandas DataFrame"]
ToDF --> ForEach["Iterate Records"]
ForEach --> Map["Map to Canonical Record"]
Map --> Validate["Validate Row"]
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
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)

**Section sources**
- [README.md:32-36](file://README.md#L32-L36)
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)

### Catalog Loading Workflow
- Path resolution: The runtime resolves the catalog path from configuration.
- File existence check: The loader verifies the file exists before attempting to read.
- Column validation: The loader checks that required columns are present.
- DataFrame return: On success, a DataFrame is returned for downstream use.

```mermaid
sequenceDiagram
participant App as "FastAPI App"
participant Config as "resolve_path()"
participant Loader as "load_catalog()"
participant FS as "Filesystem"
participant DF as "pandas.read_parquet()"
App->>Config : resolved path ("processed_catalog")
Config-->>App : Path("data/processed/restaurants.parquet")
App->>Loader : load_catalog(path)
Loader->>FS : stat(path)
FS-->>Loader : exists
Loader->>DF : read_parquet(path)
DF-->>Loader : DataFrame
Loader->>Loader : check required columns
Loader-->>App : DataFrame
```

**Diagram sources**
- [config.py:60-66](file://src/restaurant_rec/config.py#L60-L66)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)

**Section sources**
- [config.py:60-66](file://src/restaurant_rec/config.py#L60-L66)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)

### Filtering Operations and Shortlist Determinism
- Filters applied in order: locality, cuisine, rating, budget.
- Masks are computed efficiently using vectorized operations.
- Sorting: Final sort by rating and votes (with NaN handling) ensures deterministic ordering.
- Relaxation: Optional relaxation of the minimum rating threshold can be enabled via configuration.

```mermaid
flowchart TD
S(["Start Filter"]) --> LocKeys["Normalize User Locality Keys"]
LocKeys --> LocMask["Compute Locality Mask"]
LocMask --> AfterLoc{"Any Matches?"}
AfterLoc --> |No| ReturnLoc["Return NO_LOCALITY_MATCH"]
AfterLoc --> |Yes| CuisineMask["Compute Cuisine Mask"]
CuisineMask --> AfterCui{"Any Matches?"}
AfterCui --> |No| ReturnCui["Return NO_CUISINE_MATCH"]
AfterCui --> |Yes| RatingMask["Compute Rating Mask"]
RatingMask --> AfterRat{"Any Matches?"}
AfterRat --> |No| Relax{"Relax Enabled?"}
Relax --> |Yes| Recompute["Recompute with Relaxed Threshold"] --> AfterRat2{"Any Matches?"}
AfterRat2 --> |No| ReturnRat["Return NO_RATING_MATCH"]
Relax --> |No| ReturnRat
AfterRat2 --> |Yes| BudgetMask["Compute Budget Mask"]
BudgetMask --> AfterBud{"Any Matches?"}
AfterBud --> |No| ReturnBud["Return NO_BUDGET_MATCH"]
AfterBud --> |Yes| Sort["Sort by rating desc, votes desc"]
Sort --> Head["Take Top-N"]
Head --> Out(["FilterResult"])
```

**Diagram sources**
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)

**Section sources**
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)

### Discovery Endpoints and Catalog Access
- Localities: Returns distinct, non-null localities from the catalog, normalized and sorted.
- Locations: Returns distinct, non-null city values similarly.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Route as "/localities"
participant Catalog as "pd.DataFrame"
Client->>Route : GET /api/v1/localities
Route->>Catalog : select "locality", dropna, unique
Catalog-->>Route : Series
Route-->>Client : LocalityResponse
participant Route2 as "/locations"
Client->>Route2 : GET /api/v1/locations
Route2->>Catalog : select "city", dropna, unique
Catalog-->>Route2 : Series
Route2-->>Client : LocationResponse
```

**Diagram sources**
- [discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)

**Section sources**
- [discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)

### Recommendation Endpoint and Catalog Merging
- Uses the precomputed shortlist from filtering.
- Optionally merges with LLM-ranked results; falls back to sorting by rating when LLM fails.
- Builds response items by joining shortlist IDs with catalog metadata.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Route as "/recommend"
participant Filter as "filter_restaurants()"
participant LLM as "rank_shortlist_with_groq()"
participant Catalog as "pd.DataFrame"
Client->>Route : POST /api/v1/recommend
Route->>Filter : filter_restaurants(catalog, prefs, filter_config)
Filter-->>Route : FilterResult(shortlist, empty_reason, relax_applied)
alt shortlist empty
Route-->>Client : RecommendResponse(empty)
else shortlist not empty
Route->>LLM : rank_shortlist_with_groq(shortlist, prefs, llm)
alt LLM succeeds
LLM-->>Route : recommendations
Route->>Catalog : lookup by id
Route-->>Client : RecommendResponse(items)
else LLM fails
Route-->>Client : Fallback (sorted by rating)
end
end
```

**Diagram sources**
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)

**Section sources**
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

## Dependency Analysis
- Catalog loader depends on pandas and pathlib to read Parquet and validate column presence.
- Filter module depends on normalization utilities and configuration for relaxation.
- Runtime app depends on catalog loader and exposes endpoints via FastAPI.
- Routes depend on dependency providers to access the in-memory catalog.

```mermaid
graph LR
CFG["config.py<br/>AppConfig, resolve_path"] --> APP["app.py<br/>lifespan()"]
APP --> CL["catalog_loader.py<br/>load_catalog()"]
CL --> FIL["filter.py<br/>filter_restaurants()"]
FIL --> REC["routes/recommend.py<br/>/recommend"]
CL --> DISC["routes/discovery.py<br/>/localities, /locations"]
PREF["preferences.py<br/>UserPreferences"] --> FIL
TRANS["transform.py<br/>normalize_*"] --> FIL
SCHEMA["schema.py<br/>RestaurantRecord"] --> PIPE["pipeline.py<br/>write Parquet"]
PIPE --> CL
```

**Diagram sources**
- [config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [app.py:19-35](file://src/restaurant_rec/phases/phase4/app.py#L19-L35)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [pipeline.py:68-88](file://src/restaurant_rec/phases/phase1/pipeline.py#L68-L88)

**Section sources**
- [config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [app.py:19-35](file://src/restaurant_rec/phases/phase4/app.py#L19-L35)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [pipeline.py:68-88](file://src/restaurant_rec/phases/phase1/pipeline.py#L68-L88)

## Performance Considerations
- In-memory caching: The catalog is loaded once at startup and reused across requests, minimizing repeated disk I/O.
- Vectorized filtering: The filter module uses pandas masks and vectorized operations to efficiently narrow candidate sets.
- Deterministic sorting: Sorting by rating and votes avoids randomization overhead and ensures consistent results.
- Memory footprint:
  - Keep the catalog compact by storing only required fields.
  - Consider categorical dtypes for locality/city if cardinality is low.
  - Use head() to limit shortlist size early.
- I/O optimization:
  - Ensure the Parquet file is stored on fast local storage.
  - Avoid frequent re-loading; rely on the single startup load.
- Recommendations:
  - For very large catalogs, consider partitioning or indexing strategies if extending the loader to support lazy reads or partial scans.
  - Monitor memory usage during recommendation to avoid thrashing.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Catalog file not found:
  - Verify the configured path and that the file exists.
  - Ensure Phase 1 ingestion completed successfully and produced the catalog file.
- Missing required columns:
  - Confirm the catalog contains the canonical columns expected by the loader.
  - Re-run ingestion to regenerate the catalog if it was built with an older schema.
- Corrupted or invalid catalog:
  - Re-ingest the dataset to rebuild the catalog and manifest.
  - Inspect the ingest manifest for drop reasons and dataset provenance.
- Runtime errors on startup:
  - Check logs for explicit failure messages indicating missing files or schema mismatches.
  - Validate configuration paths and permissions.
- Empty recommendations:
  - Review the empty reason returned by the filter to understand why no matches were found.
  - Adjust preferences or enable rating relaxation if appropriate.

**Section sources**
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [app.py:27-33](file://src/restaurant_rec/phases/phase4/app.py#L27-L33)
- [filter.py:18-24](file://src/restaurant_rec/phases/phase2/filter.py#L18-L24)
- [README.md:32-36](file://README.md#L32-L36)

## Conclusion
The catalog loading system centers on a single, canonical Parquet file produced by Phase 1 ingestion. At runtime, the API loads this catalog once and caches it in memory, enabling efficient filtering and discovery operations. The loader enforces schema integrity, while the filter module applies deterministic masks and optional relaxation. Together, these components deliver a robust foundation for recommendation and discovery features, with clear diagnostics and straightforward remediation paths.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Catalog Schema Expectations
- Required columns: id, name, city, locality, cuisines, rating, cost_for_two, votes.
- Additional fields may be present (e.g., address, raw_features) but are not required for filtering.

**Section sources**
- [catalog_loader.py:7-18](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L7-L18)
- [README.md:32-36](file://README.md#L32-L36)

### Ingestion Pipeline Outputs
- Parquet catalog path: data/processed/restaurants.parquet
- Manifest path: data/processed/ingest_manifest.json

**Section sources**
- [README.md:32-36](file://README.md#L32-L36)
- [pipeline.py:68-88](file://src/restaurant_rec/phases/phase1/pipeline.py#L68-L88)