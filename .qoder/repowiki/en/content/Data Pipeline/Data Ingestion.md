# Data Ingestion

<cite>
**Referenced Files in This Document**
- [ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)
- [pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [cli.py](file://src/restaurant_rec/phases/phase1/cli.py)
- [mapping.py](file://src/restaurant_rec/phases/phase1/mapping.py)
- [transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [validate.py](file://src/restaurant_rec/phases/phase1/validate.py)
- [schema.py](file://src/restaurant_rec/phases/phase1/schema.py)
- [columns.py](file://src/restaurant_rec/phases/phase1/columns.py)
- [config.py](file://src/restaurant_rec/config.py)
- [config.yaml](file://config.yaml)
- [ingest_zomato.py](file://scripts/ingest_zomato.py)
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
This document describes the data ingestion stage of Phase 1. It covers how the Hugging Face dataset is loaded, validated, transformed into a canonical schema, validated, de-duplicated, and written to Parquet with a manifest. It also documents the CLI interface for manual runs, batch processing via the script wrapper, configuration options, and practical guidance for timeouts and retries. Streaming and memory optimization strategies are discussed with concrete implementation references.

## Project Structure
The ingestion pipeline resides under the Phase 1 module and integrates with shared configuration and schema definitions.

```mermaid
graph TB
subgraph "Phase 1"
CFG["config.py<br/>AppConfig, DatasetConfig"]
ING["ingest.py<br/>load_hf_dataset(), dataset_to_dataframe()"]
MAP["mapping.py<br/>raw_row_to_record()"]
TR["transform.py<br/>normalize, parse, dedup helpers"]
VAL["validate.py<br/>validation_error_code()"]
SCH["schema.py<br/>RestaurantRecord"]
COL["columns.py<br/>HF column names + required columns"]
PIPE["pipeline.py<br/>run_ingest()"]
CLI["cli.py<br/>CLI entrypoint"]
end
subgraph "External"
HF["datasets.load_dataset"]
PD["pandas.DataFrame"]
PQ["pyarrow.parquet"]
end
CLI --> PIPE
PIPE --> ING
ING --> HF
ING --> PD
PIPE --> MAP
MAP --> TR
MAP --> SCH
PIPE --> VAL
PIPE --> PQ
PIPE --> CFG
ING --> COL
```

**Diagram sources**
- [config.py:40-46](file://src/restaurant_rec/config.py#L40-L46)
- [ingest.py:10-25](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L25)
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [columns.py:22-31](file://src/restaurant_rec/phases/phase1/columns.py#L22-L31)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)

**Section sources**
- [config.py:40-46](file://src/restaurant_rec/config.py#L40-L46)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)

## Core Components
- Hugging Face dataset loader: Loads a dataset by ID and split, validates required columns, and returns a Dataset object.
- DataFrame conversion: Converts the Dataset to a pandas DataFrame for iteration.
- Mapping and transformation: Maps raw rows to canonical records, normalizes fields, parses structured values, and builds derived features.
- Validation: Applies a deterministic policy to drop invalid rows.
- De-duplication: Ensures unique canonical IDs by suffixing collisions.
- Write pipeline: Writes a Parquet file and a JSON manifest summarizing the run.

Key configuration options:
- Dataset identifier and split
- Output catalog path
- Filter thresholds and behavior
- LLM-related parameters (used downstream)

**Section sources**
- [ingest.py:10-25](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L25)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [config.py:15-18](file://src/restaurant_rec/config.py#L15-L18)
- [config.py:10-12](file://src/restaurant_rec/config.py#L10-L12)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)

## Architecture Overview
End-to-end ingestion flow from CLI to output.

```mermaid
sequenceDiagram
participant User as "User"
participant Script as "scripts/ingest_zomato.py"
participant CLI as "cli.main()"
participant Pipe as "pipeline.run_ingest()"
participant Cfg as "config.load_config()"
participant HF as "datasets.load_dataset"
participant DF as "Dataset.to_pandas()"
participant Map as "raw_row_to_record()"
participant Val as "validation_error_code()"
participant Dedup as "disambiguate_duplicate_ids()"
participant FS as "Parquet + manifest"
User->>Script : Invoke script
Script->>CLI : main()
CLI->>Cfg : load_config()
CLI->>Pipe : run_ingest(dry_run, log)
Pipe->>HF : load_hf_dataset(config)
HF-->>Pipe : Dataset
Pipe->>DF : dataset_to_dataframe(ds)
DF-->>Pipe : DataFrame
loop For each raw record
Pipe->>Map : raw_row_to_record(raw)
Map-->>Pipe : RestaurantRecord
Pipe->>Val : validation_error_code(rec)
Val-->>Pipe : drop_reason or None
end
Pipe->>Dedup : disambiguate_duplicate_ids(records)
Dedup-->>Pipe : unique records
alt Not dry-run
Pipe->>FS : write Parquet + manifest
end
Pipe-->>CLI : IngestReport
CLI-->>User : exit 0
```

**Diagram sources**
- [ingest_zomato.py:14-17](file://scripts/ingest_zomato.py#L14-L17)
- [cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [ingest.py:10-25](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L25)
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)

## Detailed Component Analysis

### Hugging Face Dataset Loading and Validation
- Loads dataset by configured Hugging Face ID and split.
- Validates presence of required raw columns; raises an error if any are missing.
- Returns a Dataset object ready for conversion to pandas.

```mermaid
flowchart TD
Start(["load_hf_dataset(config)"]) --> Call["Call datasets.load_dataset(id, split)"]
Call --> CheckCols["Check required columns vs dataset.column_names"]
CheckCols --> HasMissing{"Any missing?"}
HasMissing --> |Yes| Raise["Raise ValueError with details"]
HasMissing --> |No| ReturnDS["Return Dataset"]
```

**Diagram sources**
- [ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [columns.py:22-31](file://src/restaurant_rec/phases/phase1/columns.py#L22-L31)

**Section sources**
- [ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [columns.py:22-31](file://src/restaurant_rec/phases/phase1/columns.py#L22-L31)

### Dataset to DataFrame Conversion
- Converts the Dataset to a pandas DataFrame for row-wise iteration.
- The pipeline iterates over records via DataFrame.to_dict(orient="records").

```mermaid
flowchart TD
DS["Dataset"] --> ToPandas["Dataset.to_pandas()"]
ToPandas --> DF["DataFrame"]
DF --> Iterate["to_dict(orient='records') per row"]
```

**Diagram sources**
- [ingest.py:24-25](file://src/restaurant_rec/phases/phase1/ingest.py#L24-L25)
- [pipeline.py:57](file://src/restaurant_rec/phases/phase1/pipeline.py#L57)

**Section sources**
- [ingest.py:24-25](file://src/restaurant_rec/phases/phase1/ingest.py#L24-L25)
- [pipeline.py:57](file://src/restaurant_rec/phases/phase1/pipeline.py#L57)

### Mapping and Transformation Pipeline
- Maps raw fields to canonical fields using normalization and parsing helpers.
- Builds a stable restaurant ID from normalized name/locality/city.
- Produces a canonical record with structured fields and optional free-text features.

```mermaid
flowchart TD
Raw["Raw dict (HF row)"] --> Normalize["Collapse spaces, normalize locality, resolve city"]
Raw --> Parse["Parse cuisines, rating, cost, votes"]
Normalize --> Build["Build raw_features"]
Parse --> Build
Build --> ID["stable_restaurant_id(name, locality, city)"]
ID --> Record["RestaurantRecord"]
```

**Diagram sources**
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [transform.py:36-169](file://src/restaurant_rec/phases/phase1/transform.py#L36-L169)
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)

**Section sources**
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [transform.py:36-169](file://src/restaurant_rec/phases/phase1/transform.py#L36-L169)
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)

### Validation and De-duplication
- Validation enforces:
  - Non-empty name
  - Rating in [0, 5] when present
  - At least one of city or locality
- Drops invalid rows and tracks counts by reason.
- De-duplicates IDs by suffixing collisions with minimal overhead.

```mermaid
flowchart TD
Rec["RestaurantRecord"] --> V1{"Name empty?"}
V1 --> |Yes| Drop["Drop: missing_name"]
V1 --> |No| V2{"Rating present and out of [0,5]?"}
V2 --> |Yes| Drop2["Drop: invalid_rating"]
V2 --> |No| V3{"Neither city nor locality?"}
V3 --> |Yes| Drop3["Drop: missing_location"]
V3 --> |No| Keep["Keep"]
Keep --> Dedup["disambiguate_duplicate_ids()"]
```

**Diagram sources**
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)

**Section sources**
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)

### Writing Output and Manifest
- Writes a Parquet file containing canonical records.
- Creates a JSON manifest with run metadata, counts, and output paths.
- Optionally skips writing for a dry-run.

```mermaid
flowchart TD
Records["List[RestaurantRecord]"] --> DFOut["pd.DataFrame([record.model_dump_parquet_row()...])"]
DFOut --> Parquet["out_df.to_parquet(...)"]
Parquet --> Manifest["Write ingest_manifest.json"]
```

**Diagram sources**
- [pipeline.py:71-91](file://src/restaurant_rec/phases/phase1/pipeline.py#L71-L91)
- [schema.py:22-35](file://src/restaurant_rec/phases/phase1/schema.py#L22-L35)

**Section sources**
- [pipeline.py:71-91](file://src/restaurant_rec/phases/phase1/pipeline.py#L71-L91)
- [schema.py:22-35](file://src/restaurant_rec/phases/phase1/schema.py#L22-L35)

### CLI Interface and Batch Processing
- CLI supports:
  - Config path override
  - Dry-run mode (download and transform without writing)
- A convenience script sets up the Python path and invokes the CLI.

```mermaid
sequenceDiagram
participant User as "User"
participant Script as "scripts/ingest_zomato.py"
participant CLI as "cli.main()"
participant Pipe as "pipeline.run_ingest()"
User->>Script : python scripts/ingest_zomato.py [--config PATH] [--dry-run]
Script->>CLI : main(argv)
CLI->>Pipe : run_ingest(config, dry_run, log)
Pipe-->>CLI : IngestReport
CLI-->>User : exit 0
```

**Diagram sources**
- [cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [ingest_zomato.py:14-17](file://scripts/ingest_zomato.py#L14-L17)

**Section sources**
- [cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [ingest_zomato.py:14-17](file://scripts/ingest_zomato.py#L14-L17)

## Dependency Analysis
High-level dependencies among ingestion components.

```mermaid
graph LR
CLI["cli.py"] --> PIPE["pipeline.py"]
PIPE --> ING["ingest.py"]
PIPE --> MAP["mapping.py"]
MAP --> TR["transform.py"]
MAP --> SCH["schema.py"]
PIPE --> VAL["validate.py"]
ING --> COL["columns.py"]
PIPE --> CFG["config.py"]
```

**Diagram sources**
- [cli.py:6-7](file://src/restaurant_rec/phases/phase1/cli.py#L6-L7)
- [pipeline.py:15-19](file://src/restaurant_rec/phases/phase1/pipeline.py#L15-L19)
- [ingest.py:6-7](file://src/restaurant_rec/phases/phase1/ingest.py#L6-L7)
- [mapping.py:5-28](file://src/restaurant_rec/phases/phase1/mapping.py#L5-L28)
- [validate.py:3](file://src/restaurant_rec/phases/phase1/validate.py#L3)
- [columns.py:3](file://src/restaurant_rec/phases/phase1/columns.py#L3)
- [config.py:40-46](file://src/restaurant_rec/config.py#L40-L46)

**Section sources**
- [cli.py:6-7](file://src/restaurant_rec/phases/phase1/cli.py#L6-L7)
- [pipeline.py:15-19](file://src/restaurant_rec/phases/phase1/pipeline.py#L15-L19)
- [ingest.py:6-7](file://src/restaurant_rec/phases/phase1/ingest.py#L6-L7)
- [mapping.py:5-28](file://src/restaurant_rec/phases/phase1/mapping.py#L5-L28)
- [validate.py:3](file://src/restaurant_rec/phases/phase1/validate.py#L3)
- [columns.py:3](file://src/restaurant_rec/phases/phase1/columns.py#L3)
- [config.py:40-46](file://src/restaurant_rec/config.py#L40-L46)

## Performance Considerations
- Memory footprint:
  - The pipeline converts the Dataset to a pandas DataFrame and iterates row-by-row. For very large splits, this increases memory usage. Consider:
    - Using streaming or chunked processing if available in future extensions.
    - Limiting the dataset split to a subset during development.
- I/O:
  - Parquet writing uses PyArrow; ensure sufficient disk throughput.
  - The manifest is small and inexpensive to write.
- CPU-bound steps:
  - Parsing and normalization are linear in row count; keep transformations efficient.
- Network and retries:
  - The Hugging Face dataset load is performed once per run. There is no built-in retry logic in the ingestion stage; failures are raised immediately. See Troubleshooting Guide for mitigation strategies.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and remedies during ingestion:

- Missing required columns:
  - Symptom: Immediate ValueError listing missing columns.
  - Action: Verify the dataset ID and split; ensure the dataset contains the required columns.
  - Reference: [ingest.py:15-20](file://src/restaurant_rec/phases/phase1/ingest.py#L15-L20), [columns.py:22-31](file://src/restaurant_rec/phases/phase1/columns.py#L22-L31)

- Network failures when loading the dataset:
  - Symptom: Exceptions raised by the Hugging Face library during load.
  - Mitigation: Retry the command; ensure stable connectivity; consider running during off-peak hours.
  - Reference: [ingest.py:11-14](file://src/restaurant_rec/phases/phase1/ingest.py#L11-L14)

- Timeout during manifest write:
  - Symptom: Slow disk or remote filesystem causing delays.
  - Mitigation: Use local storage for output; monitor disk I/O.
  - Reference: [pipeline.py:73-74](file://src/restaurant_rec/phases/phase1/pipeline.py#L73-L74)

- Dry-run mode:
  - Use the --dry-run flag to validate the pipeline without writing output.
  - Reference: [cli.py:17-21](file://src/restaurant_rec/phases/phase1/cli.py#L17-L21)

- Progress tracking:
  - Verbose logs show row counts and timing; drop reasons are aggregated.
  - Reference: [pipeline.py:50-51](file://src/restaurant_rec/phases/phase1/pipeline.py#L50-L51), [pipeline.py:94-98](file://src/restaurant_rec/phases/phase1/pipeline.py#L94-L98)

**Section sources**
- [ingest.py:15-20](file://src/restaurant_rec/phases/phase1/ingest.py#L15-L20)
- [columns.py:22-31](file://src/restaurant_rec/phases/phase1/columns.py#L22-L31)
- [ingest.py:11-14](file://src/restaurant_rec/phases/phase1/ingest.py#L11-L14)
- [pipeline.py:73-74](file://src/restaurant_rec/phases/phase1/pipeline.py#L73-L74)
- [cli.py:17-21](file://src/restaurant_rec/phases/phase1/cli.py#L17-L21)
- [pipeline.py:50-51](file://src/restaurant_rec/phases/phase1/pipeline.py#L50-L51)
- [pipeline.py:94-98](file://src/restaurant_rec/phases/phase1/pipeline.py#L94-L98)

## Conclusion
The Phase 1 ingestion pipeline provides a clear, reproducible path from a Hugging Face dataset to a canonical Parquet catalog with a manifest. It validates inputs, transforms and normalizes data, applies deterministic validation, and ensures unique identifiers. The CLI enables manual runs and dry-runs, while configuration supports dataset selection and output paths. For large datasets, consider iterative or subset processing and local storage for I/O efficiency.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Configuration Options for Ingestion
- Dataset selection
  - huggingface_id: Identifier of the dataset to load
  - split: Which split to load
- Output paths
  - processed_catalog: Target Parquet path for the catalog
- Filter behavior
  - max_shortlist_candidates: Upper bound for candidate lists (used downstream)
  - min_rating_relax_enabled: Whether to relax minimum rating once (downstream)
  - min_rating_relax_delta: Amount to relax rating threshold (downstream)
- LLM parameters (used downstream)
  - provider, model, temperature, max_tokens, request_timeout_seconds, prompt_version, display_top_k

**Section sources**
- [config.py:15-18](file://src/restaurant_rec/config.py#L15-L18)
- [config.py:10-12](file://src/restaurant_rec/config.py#L10-L12)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- [config.yaml:5-7](file://config.yaml#L5-L7)
- [config.yaml:1-2](file://config.yaml#L1-L2)

### Supported Dataset Formats and Column Mapping
- The pipeline expects a Hugging Face dataset with the following required columns:
  - name, location, listed_in(city), cuisines, rate, votes, approx_cost(for two people), address
- These column names are mapped to canonical fields during ingestion.

**Section sources**
- [columns.py:4-31](file://src/restaurant_rec/phases/phase1/columns.py#L4-L31)
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)

### Example CLI Usage
- Manual run:
  - python scripts/ingest_zomato.py
- Dry-run:
  - python scripts/ingest_zomato.py --dry-run
- Custom config:
  - python scripts/ingest_zomato.py --config /path/to/config.yaml

**Section sources**
- [ingest_zomato.py:14-17](file://scripts/ingest_zomato.py#L14-L17)
- [cli.py:17-21](file://src/restaurant_rec/phases/phase1/cli.py#L17-L21)