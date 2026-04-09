# Data Pipeline

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [config.yaml](file://config.yaml)
- [src/restaurant_rec/config.py](file://src/restaurant_rec/config.py)
- [src/restaurant_rec/phases/phase1/cli.py](file://src/restaurant_rec/phases/phase1/cli.py)
- [src/restaurant_rec/phases/phase1/pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [src/restaurant_rec/phases/phase1/ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)
- [src/restaurant_rec/phases/phase1/mapping.py](file://src/restaurant_rec/phases/phase1/mapping.py)
- [src/restaurant_rec/phases/phase1/transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [src/restaurant_rec/phases/phase1/validate.py](file://src/restaurant_rec/phases/phase1/validate.py)
- [src/restaurant_rec/phases/phase1/schema.py](file://src/restaurant_rec/phases/phase1/schema.py)
- [src/restaurant_rec/phases/phase1/columns.py](file://src/restaurant_rec/phases/phase1/columns.py)
- [scripts/ingest_zomato.py](file://scripts/ingest_zomato.py)
- [tests/test_phase1.py](file://tests/test_phase1.py)
- [data/processed/ingest_manifest.json](file://data/processed/ingest_manifest.json)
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
This document describes the Phase 1 data pipeline for the restaurant recommendation system. It covers the end-to-end ingestion workflow from Hugging Face datasets to canonical Parquet storage, including dataset loading, cleaning, schema enforcement, validation, deduplication, and manifest creation. It documents the canonical schema, column mapping strategy, validation rules, and processing metrics. Concrete examples are drawn from the actual codebase to illustrate data flow transformations.

## Project Structure
The Phase 1 pipeline resides under the phases/phase1 package and integrates with shared configuration and CLI entry points. The primary outputs are a canonical Parquet catalog and an ingestion manifest.

```mermaid
graph TB
subgraph "CLI"
CLI["cli.py"]
end
subgraph "Pipeline"
PIPE["pipeline.py"]
ING["ingest.py"]
MAP["mapping.py"]
TR["transform.py"]
VAL["validate.py"]
SCH["schema.py"]
COL["columns.py"]
end
subgraph "Config"
CFG["config.py"]
YML["config.yaml"]
end
subgraph "Outputs"
MAN["ingest_manifest.json"]
PQ["restaurants.parquet"]
end
CLI --> PIPE
PIPE --> ING
PIPE --> MAP
PIPE --> VAL
PIPE --> TR
PIPE --> SCH
PIPE --> MAN
PIPE --> PQ
CFG --> PIPE
YML --> CFG
COL --> MAP
COL --> ING
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/cli.py:1-31](file://src/restaurant_rec/phases/phase1/cli.py#L1-L31)
- [src/restaurant_rec/phases/phase1/pipeline.py:1-124](file://src/restaurant_rec/phases/phase1/pipeline.py#L1-L124)
- [src/restaurant_rec/phases/phase1/ingest.py:1-26](file://src/restaurant_rec/phases/phase1/ingest.py#L1-L26)
- [src/restaurant_rec/phases/phase1/mapping.py:1-68](file://src/restaurant_rec/phases/phase1/mapping.py#L1-L68)
- [src/restaurant_rec/phases/phase1/transform.py:1-190](file://src/restaurant_rec/phases/phase1/transform.py#L1-L190)
- [src/restaurant_rec/phases/phase1/validate.py:1-21](file://src/restaurant_rec/phases/phase1/validate.py#L1-L21)
- [src/restaurant_rec/phases/phase1/schema.py:1-36](file://src/restaurant_rec/phases/phase1/schema.py#L1-L36)
- [src/restaurant_rec/phases/phase1/columns.py:1-32](file://src/restaurant_rec/phases/phase1/columns.py#L1-L32)
- [src/restaurant_rec/config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [config.yaml:1-27](file://config.yaml#L1-L27)
- [data/processed/ingest_manifest.json:1-11](file://data/processed/ingest_manifest.json#L1-L11)

**Section sources**
- [README.md:1-64](file://README.md#L1-L64)
- [src/restaurant_rec/phases/phase1/cli.py:1-31](file://src/restaurant_rec/phases/phase1/cli.py#L1-L31)
- [src/restaurant_rec/phases/phase1/pipeline.py:1-124](file://src/restaurant_rec/phases/phase1/pipeline.py#L1-L124)
- [src/restaurant_rec/config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [config.yaml:1-27](file://config.yaml#L1-L27)

## Core Components
- CLI entry point parses arguments and invokes the ingestion pipeline.
- Pipeline orchestrates dataset loading, mapping to canonical records, validation, deduplication, and writes Parquet plus manifest.
- Ingest module loads the Hugging Face dataset and validates required columns.
- Mapping module transforms raw rows into canonical records.
- Transform module provides normalization, parsing, and ID generation utilities.
- Validation module enforces canonical constraints.
- Schema module defines the canonical record model and Parquet export shape.
- Columns module enumerates dataset column names and required columns.
- Config module loads YAML configuration and resolves output paths.

**Section sources**
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase1/ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)
- [src/restaurant_rec/phases/phase1/mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [src/restaurant_rec/phases/phase1/transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)
- [src/restaurant_rec/phases/phase1/validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [src/restaurant_rec/phases/phase1/schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [src/restaurant_rec/phases/phase1/columns.py:22-32](file://src/restaurant_rec/phases/phase1/columns.py#L22-L32)
- [src/restaurant_rec/config.py:48-66](file://src/restaurant_rec/config.py#L48-L66)

## Architecture Overview
The Phase 1 pipeline follows a linear, batch-oriented flow: load dataset → convert to DataFrame → iterate rows → map to canonical records → validate → deduplicate IDs → write Parquet and manifest.

```mermaid
sequenceDiagram
participant User as "User"
participant CLI as "CLI"
participant Pipe as "Pipeline"
participant Ingest as "Ingest"
participant Map as "Mapping"
participant Val as "Validation"
participant Dedup as "Dedup"
participant FS as "Filesystem"
User->>CLI : "ingest-zomato [--config ...] [--dry-run]"
CLI->>Pipe : "run_ingest(config, dry_run)"
Pipe->>Ingest : "load_hf_dataset(config)"
Ingest-->>Pipe : "Dataset"
Pipe->>Ingest : "dataset_to_dataframe(Dataset)"
Ingest-->>Pipe : "DataFrame"
Pipe->>Pipe : "Iterate records"
Pipe->>Map : "raw_row_to_record(row)"
Map-->>Pipe : "RestaurantRecord"
Pipe->>Val : "validation_error_code(record)"
Val-->>Pipe : "drop_reason or None"
alt "Drop"
Pipe->>Pipe : "count drop_reason"
else "Keep"
Pipe->>Dedup : "disambiguate_duplicate_ids(records)"
Dedup-->>Pipe : "unique records"
end
opt "Not dry-run"
Pipe->>FS : "write Parquet"
Pipe->>FS : "write ingest_manifest.json"
end
Pipe-->>CLI : "IngestReport"
CLI-->>User : "status and metrics"
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase1/ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)
- [src/restaurant_rec/phases/phase1/mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [src/restaurant_rec/phases/phase1/validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [src/restaurant_rec/phases/phase1/transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)

## Detailed Component Analysis

### Canonical Schema
The canonical schema defines the normalized structure for downstream use. It includes identifiers, location attributes, cuisine lists, ratings, pricing, votes, address, and a compact raw feature string.

```mermaid
classDiagram
class RestaurantRecord {
+string id
+string name
+string? city
+string? locality
+string[] cuisines
+float? rating
+float? cost_for_two
+int? votes
+string? address
+string? raw_features
+model_dump_parquet_row() dict
}
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)

**Section sources**
- [src/restaurant_rec/phases/phase1/schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)

### Column Mapping Strategy
The mapping strategy converts raw Hugging Face dataset rows into canonical records. It normalizes and parses fields, derives city from address or listed city, builds a stable ID, and constructs a compact raw feature string.

```mermaid
flowchart TD
Start(["Raw Row"]) --> CleanName["Normalize name"]
CleanName --> Locality["Normalize locality"]
Locality --> City["Resolve city from address or listed city"]
City --> Cuisines["Parse cuisines list"]
Cuisines --> Rating["Parse rating"]
Rating --> Cost["Parse cost for two"]
Cost --> Votes["Parse votes"]
Votes --> Features["Build raw_features"]
Features --> StableID["Compute stable restaurant ID"]
StableID --> Record["Create RestaurantRecord"]
Record --> End(["Canonical Record"])
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [src/restaurant_rec/phases/phase1/transform.py:40-169](file://src/restaurant_rec/phases/phase1/transform.py#L40-L169)

**Section sources**
- [src/restaurant_rec/phases/phase1/mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [src/restaurant_rec/phases/phase1/columns.py:4-21](file://src/restaurant_rec/phases/phase1/columns.py#L4-L21)

### Data Validation Rules
Validation enforces:
- Non-empty name.
- Rating must be in [0, 5] when present.
- At least one of city or locality must be present.

```mermaid
flowchart TD
VStart(["RestaurantRecord"]) --> NameCheck{"Has non-empty name?"}
NameCheck --> |No| DropName["Drop: missing_name"]
NameCheck --> |Yes| RatingCheck{"Rating in [0,5]?"}
RatingCheck --> |No| DropRate["Drop: invalid_rating"]
RatingCheck --> |Yes| LocCheck{"Has city or locality?"}
LocCheck --> |No| DropLoc["Drop: missing_location"]
LocCheck --> |Yes| Keep["Keep"]
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)

**Section sources**
- [src/restaurant_rec/phases/phase1/validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)

### Schema Enforcement and Transformation Utilities
Key transformations include:
- Space collapsing and normalization.
- City resolution preferring address-derived metro aliases.
- Cuisine list parsing with de-duplication.
- Rating parsing supporting “X/5” and plain numeric forms.
- Cost parsing removing currency symbols and commas.
- Votes parsing with non-negative constraint.
- Stable ID generation using a deterministic hash.
- Deduplication by suffixing collisions with minimal indices.

```mermaid
flowchart TD
TStart(["Inputs"]) --> Collapse["Collapse spaces"]
Collapse --> NormalizeCity["Normalize city"]
NormalizeCity --> ExtractAddr["Extract city from address"]
ExtractAddr --> ResolveCity["Prefer address-derived city"]
ResolveCity --> ParseCuisines["Parse cuisines list"]
ParseCuisines --> ParseRating["Parse rating"]
ParseRating --> ParseCost["Parse cost for two"]
ParseCost --> ParseVotes["Parse votes"]
ParseVotes --> BuildFeatures["Build raw_features"]
BuildFeatures --> StableID["Stable restaurant ID"]
StableID --> Dedup["Disambiguate duplicate IDs"]
Dedup --> TEnd(["Normalized Record"])
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/transform.py:36-169](file://src/restaurant_rec/phases/phase1/transform.py#L36-L169)
- [src/restaurant_rec/phases/phase1/transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)

**Section sources**
- [src/restaurant_rec/phases/phase1/transform.py:36-169](file://src/restaurant_rec/phases/phase1/transform.py#L36-L169)
- [src/restaurant_rec/phases/phase1/transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)

### Ingestion Manifest Creation and Metrics Tracking
The pipeline tracks:
- Rows in and out.
- Drop reasons with counts.
- Dataset identity and split.
- Package version and Git SHA (when available).
- Timestamp and output path.

```mermaid
sequenceDiagram
participant Pipe as "Pipeline"
participant FS as "Filesystem"
Pipe->>FS : "Write Parquet"
Pipe->>FS : "Write ingest_manifest.json"
Note over Pipe,FS : "Manifest includes rows_in, rows_out, drop_counts, dataset_id, split, package_version, git_sha, timestamp_utc, output"
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/pipeline.py:68-88](file://src/restaurant_rec/phases/phase1/pipeline.py#L68-L88)
- [data/processed/ingest_manifest.json:1-11](file://data/processed/ingest_manifest.json#L1-L11)

**Section sources**
- [src/restaurant_rec/phases/phase1/pipeline.py:68-88](file://src/restaurant_rec/phases/phase1/pipeline.py#L68-L88)
- [data/processed/ingest_manifest.json:1-11](file://data/processed/ingest_manifest.json#L1-L11)

### Implementation Details by Stage

#### Dataset Loading
- Loads the Hugging Face dataset using configured dataset ID and split.
- Validates presence of required raw columns; raises an error if any are missing.

**Section sources**
- [src/restaurant_rec/phases/phase1/ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [src/restaurant_rec/phases/phase1/columns.py:22-32](file://src/restaurant_rec/phases/phase1/columns.py#L22-L32)

#### Cleaning Operations
- Normalizes names and localities.
- Resolves city preferring address-derived metro aliases.
- Parses cuisines, ratings, costs, and votes with robust fallbacks.

**Section sources**
- [src/restaurant_rec/phases/phase1/mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [src/restaurant_rec/phases/phase1/transform.py:40-169](file://src/restaurant_rec/phases/phase1/transform.py#L40-L169)

#### Schema Enforcement
- Enforces canonical schema fields and types.
- Exposes a flat dictionary suitable for Parquet export.

**Section sources**
- [src/restaurant_rec/phases/phase1/schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)

#### Output Generation
- Writes a Parquet file with canonical columns.
- Writes an ingestion manifest with metrics and metadata.

**Section sources**
- [src/restaurant_rec/phases/phase1/pipeline.py:73-88](file://src/restaurant_rec/phases/phase1/pipeline.py#L73-L88)
- [src/restaurant_rec/phases/phase1/schema.py:22-35](file://src/restaurant_rec/phases/phase1/schema.py#L22-L35)

### Example: Data Flow Transformations
- From raw row to canonical record: see [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68).
- Validation decision tree: see [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21).
- Deduplication strategy: see [transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190).
- Parquet export shape: see [schema.py:22-35](file://src/restaurant_rec/phases/phase1/schema.py#L22-L35).

**Section sources**
- [src/restaurant_rec/phases/phase1/mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [src/restaurant_rec/phases/phase1/validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [src/restaurant_rec/phases/phase1/transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)
- [src/restaurant_rec/phases/phase1/schema.py:22-35](file://src/restaurant_rec/phases/phase1/schema.py#L22-L35)

## Dependency Analysis
The pipeline composes small, focused modules with clear boundaries. The CLI depends on the pipeline; the pipeline depends on ingest, mapping, validation, transform, schema, and config. There are no circular dependencies among these modules.

```mermaid
graph LR
CLI["cli.py"] --> PIPE["pipeline.py"]
PIPE --> ING["ingest.py"]
PIPE --> MAP["mapping.py"]
PIPE --> VAL["validate.py"]
PIPE --> TR["transform.py"]
PIPE --> SCH["schema.py"]
PIPE --> CFG["config.py"]
CFG --> YML["config.yaml"]
MAP --> TR
MAP --> SCH
VAL --> SCH
ING --> COL["columns.py"]
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/cli.py:1-31](file://src/restaurant_rec/phases/phase1/cli.py#L1-L31)
- [src/restaurant_rec/phases/phase1/pipeline.py:1-124](file://src/restaurant_rec/phases/phase1/pipeline.py#L1-L124)
- [src/restaurant_rec/phases/phase1/ingest.py:1-26](file://src/restaurant_rec/phases/phase1/ingest.py#L1-L26)
- [src/restaurant_rec/phases/phase1/mapping.py:1-68](file://src/restaurant_rec/phases/phase1/mapping.py#L1-L68)
- [src/restaurant_rec/phases/phase1/validate.py:1-21](file://src/restaurant_rec/phases/phase1/validate.py#L1-L21)
- [src/restaurant_rec/phases/phase1/transform.py:1-190](file://src/restaurant_rec/phases/phase1/transform.py#L1-L190)
- [src/restaurant_rec/phases/phase1/schema.py:1-36](file://src/restaurant_rec/phases/phase1/schema.py#L1-L36)
- [src/restaurant_rec/phases/phase1/columns.py:1-32](file://src/restaurant_rec/phases/phase1/columns.py#L1-L32)
- [src/restaurant_rec/config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [config.yaml:1-27](file://config.yaml#L1-L27)

**Section sources**
- [src/restaurant_rec/phases/phase1/cli.py:1-31](file://src/restaurant_rec/phases/phase1/cli.py#L1-L31)
- [src/restaurant_rec/phases/phase1/pipeline.py:1-124](file://src/restaurant_rec/phases/phase1/pipeline.py#L1-L124)
- [src/restaurant_rec/phases/phase1/ingest.py:1-26](file://src/restaurant_rec/phases/phase1/ingest.py#L1-L26)
- [src/restaurant_rec/phases/phase1/mapping.py:1-68](file://src/restaurant_rec/phases/phase1/mapping.py#L1-L68)
- [src/restaurant_rec/phases/phase1/validate.py:1-21](file://src/restaurant_rec/phases/phase1/validate.py#L1-L21)
- [src/restaurant_rec/phases/phase1/transform.py:1-190](file://src/restaurant_rec/phases/phase1/transform.py#L1-L190)
- [src/restaurant_rec/phases/phase1/schema.py:1-36](file://src/restaurant_rec/phases/phase1/schema.py#L1-L36)
- [src/restaurant_rec/phases/phase1/columns.py:1-32](file://src/restaurant_rec/phases/phase1/columns.py#L1-L32)
- [src/restaurant_rec/config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [config.yaml:1-27](file://config.yaml#L1-L27)

## Performance Considerations
- Batch conversion: The pipeline converts the Hugging Face dataset to a DataFrame and iterates records, which is efficient for Python processing.
- Memory footprint: Iterative processing minimizes memory overhead compared to in-memory transformations of very large datasets.
- Parsing robustness: Parsing functions handle missing values and malformed inputs gracefully, reducing downstream failures.
- Deduplication cost: Disambiguation runs in O(n) with a set for tracking IDs; acceptable for typical dataset sizes.
- Output efficiency: Writing a single Parquet file with PyArrow is fast and compact for downstream use.
- Dry-run mode: Use the dry-run option to validate transformations without disk I/O.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing required columns: The ingest module validates required columns and raises an error if any are absent. Ensure the dataset split and column names match expectations.
- Validation drops: Review the manifest’s drop_counts to identify frequent reasons (e.g., missing_name, invalid_rating, missing_location).
- No output files: Confirm dry-run is not enabled; otherwise, files are not written.
- Path resolution: Ensure paths in config.yaml are valid and writable; the pipeline creates parent directories as needed.
- Git SHA not recorded: The pipeline attempts to capture the Git SHA; failures are ignored and logged as None.

**Section sources**
- [src/restaurant_rec/phases/phase1/ingest.py:15-21](file://src/restaurant_rec/phases/phase1/ingest.py#L15-L21)
- [src/restaurant_rec/phases/phase1/pipeline.py:68-88](file://src/restaurant_rec/phases/phase1/pipeline.py#L68-L88)
- [src/restaurant_rec/phases/phase1/pipeline.py:110-124](file://src/restaurant_rec/phases/phase1/pipeline.py#L110-L124)

## Conclusion
Phase 1 establishes a robust, deterministic ingestion pipeline that transforms a Hugging Face dataset into a canonical Parquet catalog. It enforces schema and validation rules, normalizes data, and produces a detailed ingestion manifest. The modular design and clear separation of concerns enable maintainability and scalability for future phases.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Configuration Options
- Paths: processed_catalog, raw_snapshot.
- Dataset: huggingface_id, split.
- Filter: max_shortlist_candidates, min_rating_relax_enabled, min_rating_relax_delta.
- LLM: provider, model, temperature, max_tokens, request_timeout_seconds, prompt_version, display_top_k.
- API: cors_origins.

**Section sources**
- [config.yaml:1-27](file://config.yaml#L1-L27)
- [src/restaurant_rec/config.py:10-46](file://src/restaurant_rec/config.py#L10-L46)

### CLI Usage
- Command-line interface supports specifying a config path and enabling dry-run mode.

**Section sources**
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [scripts/ingest_zomato.py:14-18](file://scripts/ingest_zomato.py#L14-L18)

### Test Coverage Highlights
- Rating, cost, and cuisine parsing correctness.
- City inference from address and listed city.
- Validation drop reasons.
- Deterministic stable ID generation.
- Duplicate ID disambiguation.
- Parquet round-trip column support.

**Section sources**
- [tests/test_phase1.py:45-101](file://tests/test_phase1.py#L45-L101)