# Pipeline Execution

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
- [tests/test_phase1.py](file://tests/test_phase1.py)
- [scripts/ingest_zomato.py](file://scripts/ingest_zomato.py)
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
This document explains the end-to-end ingestion pipeline for Phase 1, focusing on the run_ingest workflow from dataset loading to Parquet output generation. It documents the IngestReport dataclass and its metrics, the dry-run mode and testing strategies, the ingestion manifest creation and metadata tracking, examples of pipeline execution with different configurations and error scenarios, and guidance on performance monitoring, progress reporting, and resource utilization. Parallel processing and memory management strategies for large datasets are also addressed.

## Project Structure
The Phase 1 ingestion pipeline resides under src/restaurant_rec/phases/phase1 and integrates with shared configuration and CLI entry points. The primary execution path is via the CLI, which loads configuration, invokes run_ingest, and writes artifacts to data/processed.

```mermaid
graph TB
CLI["CLI (cli.py)"] --> PIPE["run_ingest (pipeline.py)"]
PIPE --> CFG["AppConfig (config.py)"]
PIPE --> HF["load_hf_dataset (ingest.py)"]
PIPE --> MAP["raw_row_to_record (mapping.py)"]
PIPE --> VAL["validation_error_code (validate.py)"]
PIPE --> DEDUP["disambiguate_duplicate_ids (transform.py)"]
PIPE --> SCHEMA["RestaurantRecord (schema.py)"]
PIPE --> OUT["Parquet writer (pipeline.py)"]
PIPE --> MAN["Manifest writer (pipeline.py)"]
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [src/restaurant_rec/phases/phase1/ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [src/restaurant_rec/phases/phase1/transform.py:171-189](file://src/restaurant_rec/phases/phase1/transform.py#L171-L189)
- [src/restaurant_rec/phases/phase1/schema.py:8-35](file://src/restaurant_rec/phases/phase1/schema.py#L8-L35)

**Section sources**
- [README.md:1-64](file://README.md#L1-L64)
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)

## Core Components
- AppConfig: Central configuration model for paths, dataset selection, filters, LLM settings, and API CORS origins. Provides load_config and resolve_path helpers.
- IngestReport: Metrics container returned by run_ingest capturing input/output row counts, drop reasons, output and manifest paths, and total runtime.
- run_ingest: Orchestrates dataset loading, conversion to DataFrame, row mapping to canonical records, validation, deduplication, Parquet writing, and manifest creation. Supports dry-run mode and logging.
- CLI: Provides command-line interface with --config and --dry-run flags.

Key behaviors:
- Dataset loading validates required columns and raises if missing.
- Rows are transformed into RestaurantRecord instances and validated per policy.
- Duplicate IDs are resolved deterministically.
- Outputs include Parquet and a JSON manifest with metadata.

**Section sources**
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [src/restaurant_rec/phases/phase1/pipeline.py:22-30](file://src/restaurant_rec/phases/phase1/pipeline.py#L22-L30)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)

## Architecture Overview
The ingestion pipeline follows a linear ETL-like flow: load → map → validate → dedupe → write artifacts. The CLI coordinates configuration and execution, while the pipeline encapsulates timing, logging, and artifact generation.

```mermaid
sequenceDiagram
participant User as "User"
participant CLI as "CLI"
participant Pipe as "run_ingest"
participant Cfg as "AppConfig"
participant HF as "HF Loader"
participant Map as "Mapping"
participant Val as "Validation"
participant Dedup as "Dedup"
participant FS as "Filesystem"
User->>CLI : "ingest-zomato [--config ...] [--dry-run]"
CLI->>Cfg : "load_config()"
CLI->>Pipe : "run_ingest(config, dry_run, log)"
Pipe->>HF : "load_hf_dataset()"
HF-->>Pipe : "Dataset"
Pipe->>Pipe : "to_pandas()"
loop For each row
Pipe->>Map : "raw_row_to_record()"
Map-->>Pipe : "RestaurantRecord"
Pipe->>Val : "validation_error_code()"
Val-->>Pipe : "drop_reason or None"
alt dropped
Pipe->>Pipe : "increment drop counter"
else kept
Pipe->>Pipe : "collect record"
end
end
Pipe->>Dedup : "disambiguate_duplicate_ids()"
Dedup-->>Pipe : "unique records"
alt not dry-run
Pipe->>FS : "write Parquet"
Pipe->>FS : "write ingest_manifest.json"
end
Pipe-->>CLI : "IngestReport"
CLI-->>User : "status messages"
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase1/ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [src/restaurant_rec/phases/phase1/transform.py:171-189](file://src/restaurant_rec/phases/phase1/transform.py#L171-L189)

## Detailed Component Analysis

### IngestReport Dataclass
IngestReport captures ingestion outcomes and metadata:
- rows_in: Number of rows loaded from the source dataset.
- rows_out: Number of rows after validation and deduplication.
- drop_counts: Mapping of validation drop reasons to counts.
- output_path: Path to generated Parquet file (empty in dry-run).
- manifest_path: Path to generated manifest (empty in dry-run).
- duration_seconds: Total wall-clock time for the run.

Usage:
- Returned by run_ingest and printed to stderr when logging is enabled.
- Used to drive progress reporting and performance monitoring.

**Section sources**
- [src/restaurant_rec/phases/phase1/pipeline.py:22-30](file://src/restaurant_rec/phases/phase1/pipeline.py#L22-L30)
- [src/restaurant_rec/phases/phase1/pipeline.py:100-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L100-L107)

### run_ingest Workflow
High-level steps:
1. Load configuration if not provided.
2. Load Hugging Face dataset and validate required columns.
3. Convert Dataset to pandas DataFrame.
4. Iterate rows, map to RestaurantRecord, validate, and collect kept records.
5. Deduplicate IDs deterministically.
6. Write Parquet and manifest (unless dry-run).
7. Record timing and produce IngestReport.

Dry-run behavior:
- Skips writing Parquet and manifest.
- Still performs download, transformation, validation, and deduplication.
- Returns IngestReport with empty output and manifest paths.

Logging:
- Prints row counts, output paths, and drop summary to stderr.
- Includes elapsed time for the run.

```mermaid
flowchart TD
Start(["run_ingest(config, dry_run, log)"]) --> LoadCfg["Load config if needed"]
LoadCfg --> LoadHF["Load HF dataset<br/>validate required columns"]
LoadHF --> ToDF["Convert to pandas DataFrame"]
ToDF --> LoopRows["Iterate rows"]
LoopRows --> Map["Map to RestaurantRecord"]
Map --> Validate["Validate row"]
Validate --> DropCheck{"Drop reason?"}
DropCheck --> |Yes| IncDrop["Increment drop counter"] --> LoopRows
DropCheck --> |No| Keep["Append to records"] --> LoopRows
LoopRows --> DoneIter{"Done?"}
DoneIter --> |No| LoopRows
DoneIter --> |Yes| Dedup["Disambiguate duplicate IDs"]
Dedup --> DryRun{"dry_run?"}
DryRun --> |Yes| Report["Build IngestReport (empty paths)"]
DryRun --> |No| WriteParquet["Write Parquet"]
WriteParquet --> GitSHA["_try_git_sha()"]
GitSHA --> WriteManifest["Write ingest_manifest.json"]
WriteManifest --> Report
Report --> End(["Return IngestReport"])
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase1/ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [src/restaurant_rec/phases/phase1/transform.py:171-189](file://src/restaurant_rec/phases/phase1/transform.py#L171-L189)

**Section sources**
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)

### Dataset Loading and Validation
- load_hf_dataset enforces presence of required columns and raises if any are missing.
- dataset_to_dataframe converts the Dataset to a pandas DataFrame for iteration.

```mermaid
flowchart TD
A["load_hf_dataset(config)"] --> B["load_dataset(huggingface_id, split)"]
B --> C["Check required columns"]
C --> D{"Missing columns?"}
D --> |Yes| E["Raise ValueError"]
D --> |No| F["Return Dataset"]
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [src/restaurant_rec/phases/phase1/columns.py:22-31](file://src/restaurant_rec/phases/phase1/columns.py#L22-L31)

**Section sources**
- [src/restaurant_rec/phases/phase1/ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [src/restaurant_rec/phases/phase1/columns.py:22-31](file://src/restaurant_rec/phases/phase1/columns.py#L22-L31)

### Row Mapping and Canonical Schema
- raw_row_to_record maps raw fields to a normalized RestaurantRecord using:
  - Name normalization and locality normalization.
  - City resolution preferring inferred city from address over listed city.
  - Cuisine parsing supporting multiple separators and de-duplication.
  - Rating parsing enforcing 0–5 range when present.
  - Cost parsing removing currency symbols and extracting digits.
  - Votes parsing with non-negative integer enforcement.
  - Feature extraction building a compact raw_features string.
  - Stable ID generation using a deterministic hash keyed by name/locality/city.
- RestaurantRecord defines canonical columns and a method to serialize to a flat dict suitable for Parquet.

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
class Mapping {
+raw_row_to_record(raw) RestaurantRecord
}
class Transform {
+normalize_city(s) string?
+normalize_locality(s) string?
+extract_city_from_address(addr) string?
+resolve_city(listed_city, address) string?
+parse_cuisine_list(raw) string[]
+parse_rating(raw) float?
+parse_cost_inr(raw) float?
+parse_votes(raw) int?
+stable_restaurant_id(name, locality, city) string
+build_raw_features(rest_type, dish_liked, max_len) string?
+disambiguate_duplicate_ids(records) RestaurantRecord[]
}
Mapping --> RestaurantRecord : "creates"
Mapping --> Transform : "uses"
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/schema.py:8-35](file://src/restaurant_rec/phases/phase1/schema.py#L8-L35)
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)
- [src/restaurant_rec/phases/phase1/transform.py:40-189](file://src/restaurant_rec/phases/phase1/transform.py#L40-L189)

**Section sources**
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)
- [src/restaurant_rec/phases/phase1/transform.py:40-189](file://src/restaurant_rec/phases/phase1/transform.py#L40-L189)
- [src/restaurant_rec/phases/phase1/schema.py:8-35](file://src/restaurant_rec/phases/phase1/schema.py#L8-L35)

### Validation and Dropping Policy
- validation_error_code enforces:
  - Non-empty name.
  - Rating in [0, 5] when present.
  - At least one of city or locality.
- Drops are counted by machine-readable reason codes and reported in the manifest and IngestReport.

**Section sources**
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)

### Manifest Creation and Metadata Tracking
- The manifest includes:
  - rows_in, rows_out, dataset_id, split, package_version, git_sha, timestamp_utc, drop_counts, and output path.
- The manifest is written alongside the Parquet file and is tracked in IngestReport.

**Section sources**
- [src/restaurant_rec/phases/phase1/pipeline.py:76-88](file://src/restaurant_rec/phases/phase1/pipeline.py#L76-L88)
- [data/processed/ingest_manifest.json:1-11](file://data/processed/ingest_manifest.json#L1-L11)

### CLI and Execution Examples
- CLI supports:
  - --config to specify a config.yaml path.
  - --dry-run to skip writing artifacts.
- Example invocations:
  - Using installed CLI: ingest-zomato
  - Without installation: python scripts/ingest_zomato.py
  - With explicit config: ingest-zomato --config path/to/config.yaml
  - Dry-run: ingest-zomato --dry-run

**Section sources**
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [README.md:16-31](file://README.md#L16-L31)
- [scripts/ingest_zomato.py:14-17](file://scripts/ingest_zomato.py#L14-L17)

### Testing Strategies
- Unit tests cover:
  - Rating parsing and edge cases.
  - Cost parsing with commas and currency symbols.
  - Cuisine parsing with separators and de-duplication.
  - City inference from address and locality normalization.
  - Validation drop reasons (e.g., missing name).
  - Deterministic stable ID hashing.
  - Duplicate ID disambiguation.
  - Parquet round-trip column support for lists.

**Section sources**
- [tests/test_phase1.py:45-101](file://tests/test_phase1.py#L45-L101)

## Dependency Analysis
The Phase 1 pipeline composes small, focused modules with clear responsibilities and minimal coupling. The CLI depends on the pipeline, which depends on configuration, dataset loading, mapping, validation, and transformation utilities.

```mermaid
graph LR
CLI["cli.py"] --> PIPE["pipeline.py"]
PIPE --> CFG["config.py"]
PIPE --> ING["ingest.py"]
PIPE --> MAP["mapping.py"]
PIPE --> VAL["validate.py"]
PIPE --> TR["transform.py"]
PIPE --> SCH["schema.py"]
MAP --> TR
MAP --> SCH
VAL --> SCH
TR --> SCH
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [src/restaurant_rec/phases/phase1/ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [src/restaurant_rec/phases/phase1/transform.py:171-189](file://src/restaurant_rec/phases/phase1/transform.py#L171-L189)
- [src/restaurant_rec/phases/phase1/schema.py:8-35](file://src/restaurant_rec/phases/phase1/schema.py#L8-L35)

**Section sources**
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)

## Performance Considerations
- Memory management:
  - The pipeline iterates over rows and collects records in memory before converting to a DataFrame for Parquet writing. For very large datasets, consider streaming batches to reduce peak memory usage.
  - Disambiguation operates on the collected list; avoid unnecessary copies by updating IDs in place where feasible.
- I/O throughput:
  - Parquet writing uses the pyarrow engine; ensure sufficient disk bandwidth and choose appropriate compression if needed.
- CPU-bound stages:
  - Mapping, validation, and deduplication are CPU-bound. For multi-core systems, consider partitioning work by splitting the DataFrame into chunks and processing in parallel, then concatenating results.
- Progress reporting:
  - The pipeline prints elapsed time and drop counts. Extend this by adding periodic row counters during iteration for long runs.
- Resource utilization:
  - Monitor CPU and memory during large runs. Adjust batch sizes and consider chunked processing to keep memory bounded.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing required columns:
  - Symptom: ValueError indicating missing columns.
  - Resolution: Verify dataset_id and split match the expected schema; ensure the dataset includes all required columns.
- Validation drops:
  - Symptom: Non-zero drop_counts for reasons like missing_name, invalid_rating, or missing_location.
  - Resolution: Inspect raw data for malformed entries; adjust parsing rules if necessary.
- Dry-run expectations:
  - Symptom: No Parquet or manifest written.
  - Resolution: Confirm --dry-run flag is set intentionally; otherwise, remove the flag to persist outputs.
- Manifest metadata:
  - Symptom: git_sha is null.
  - Resolution: Ensure git repository context is available; the pipeline attempts to capture HEAD SHA and falls back gracefully.
- CLI invocation:
  - Symptom: Command not found.
  - Resolution: Use python scripts/ingest_zomato.py when not installed; ensure PYTHONPATH includes src.

**Section sources**
- [src/restaurant_rec/phases/phase1/ingest.py:15-21](file://src/restaurant_rec/phases/phase1/ingest.py#L15-L21)
- [src/restaurant_rec/phases/phase1/validate.py:14-20](file://src/restaurant_rec/phases/phase1/validate.py#L14-L20)
- [src/restaurant_rec/phases/phase1/pipeline.py:71-98](file://src/restaurant_rec/phases/phase1/pipeline.py#L71-L98)
- [src/restaurant_rec/phases/phase1/pipeline.py:110-123](file://src/restaurant_rec/phases/phase1/pipeline.py#L110-L123)
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)

## Conclusion
The Phase 1 ingestion pipeline provides a robust, testable, and observable path from a Hugging Face dataset to a canonical Parquet catalog with a detailed manifest. Its modular design enables straightforward extension, improved performance for large datasets, and reliable progress reporting. Dry-run mode and comprehensive tests support safe experimentation and validation.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Configuration Reference
- paths.processed_catalog: Output path for restaurants.parquet.
- dataset.huggingface_id: Dataset identifier to load.
- dataset.split: Split to use (e.g., train).
- filter.*: Filtering parameters for downstream phases.
- llm.*: LLM provider/model settings for later phases.
- api.cors_origins: Allowed origins for API clients.

**Section sources**
- [config.yaml:1-28](file://config.yaml#L1-L28)
- [src/restaurant_rec/config.py:10-45](file://src/restaurant_rec/config.py#L10-L45)

### Example Execution Scenarios
- Standard run:
  - ingest-zomato
- With custom config:
  - ingest-zomato --config path/to/config.yaml
- Dry-run:
  - ingest-zomato --dry-run
- Programmatic usage:
  - From Python, import run_ingest and call with a loaded AppConfig.

**Section sources**
- [README.md:16-31](file://README.md#L16-L31)
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-46](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L46)

### Manifest Fields
- rows_in, rows_out: Input and output row counts.
- dataset_id, split: Source dataset identity and split.
- package_version: Package version at runtime.
- git_sha: Repository commit (short) if available.
- timestamp_utc: UTC timestamp of run completion.
- drop_counts: Mapping of drop reason to count.
- output: Absolute path to generated Parquet.

**Section sources**
- [src/restaurant_rec/phases/phase1/pipeline.py:76-88](file://src/restaurant_rec/phases/phase1/pipeline.py#L76-L88)
- [data/processed/ingest_manifest.json:1-11](file://data/processed/ingest_manifest.json#L1-L11)