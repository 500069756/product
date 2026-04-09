# Data Validation

<cite>
**Referenced Files in This Document**
- [validate.py](file://src/restaurant_rec/phases/phase1/validate.py)
- [schema.py](file://src/restaurant_rec/phases/phase1/schema.py)
- [transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [mapping.py](file://src/restaurant_rec/phases/phase1/mapping.py)
- [pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)
- [columns.py](file://src/restaurant_rec/phases/phase1/columns.py)
- [cli.py](file://src/restaurant_rec/phases/phase1/cli.py)
- [ingest_zomato.py](file://scripts/ingest_zomato.py)
- [test_phase1.py](file://tests/test_phase1.py)
- [config.py](file://src/restaurant_rec/config.py)
- [README.md](file://README.md)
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
This document explains the data validation system used in Phase 1 of the restaurant recommendation pipeline. It focuses on the validation_error_code function and how it identifies invalid records during ingestion. It documents the validation rules applied to restaurant data, the error categorization system, and how validation failures are tracked and reported. It also covers the relationship between validation and the drop counter mechanism, and provides guidance on extending validation rules and adding custom validation logic.

## Project Structure
Phase 1 ingestion is organized around a small set of focused modules:
- Data ingestion and dataset loading
- Row-to-record mapping and normalization
- Canonical record schema definition
- Validation logic and reporting
- Pipeline orchestration and output artifacts

```mermaid
graph TB
subgraph "Phase 1"
A["ingest.py<br/>load_hf_dataset(), dataset_to_dataframe()"]
B["mapping.py<br/>raw_row_to_record()"]
C["transform.py<br/>parse_*(), normalize_*(), collapse_spaces()"]
D["schema.py<br/>RestaurantRecord"]
E["validate.py<br/>validation_error_code()"]
F["pipeline.py<br/>run_ingest(), drop_counter, IngestReport"]
G["columns.py<br/>column constants, REQUIRED_RAW_COLUMNS"]
end
A --> B
B --> C
B --> D
B --> E
E --> F
G --> A
```

**Diagram sources**
- [ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [columns.py:22-32](file://src/restaurant_rec/phases/phase1/columns.py#L22-L32)

**Section sources**
- [README.md:32-36](file://README.md#L32-L36)
- [ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)
- [columns.py:22-32](file://src/restaurant_rec/phases/phase1/columns.py#L22-L32)

## Core Components
- validation_error_code: Determines whether a RestaurantRecord should be dropped and assigns a machine-readable drop reason.
- RestaurantRecord: Canonical schema for restaurant data used across phases.
- Transform helpers: Parsing and normalization functions used during mapping.
- Mapping: Converts raw dataset rows into canonical records.
- Pipeline: Orchestrates ingestion, validation, deduplication, and artifact creation.

Key responsibilities:
- Enforce minimal quality gates for downstream phases.
- Track reasons for dropping rows.
- Produce a clean Parquet catalog and an ingest manifest.

**Section sources**
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)

## Architecture Overview
The ingestion pipeline transforms a Hugging Face dataset into a canonical catalog with validation and reporting.

```mermaid
sequenceDiagram
participant CLI as "CLI"
participant CFG as "Config"
participant ING as "ingest.py"
participant MAP as "mapping.py"
participant TR as "transform.py"
participant VAL as "validate.py"
participant PIPE as "pipeline.py"
participant OUT as "Parquet + Manifest"
CLI->>CFG : load_config()
CLI->>PIPE : run_ingest(config, dry_run, log)
PIPE->>ING : load_hf_dataset(config)
ING-->>PIPE : Dataset
PIPE->>ING : dataset_to_dataframe(ds)
ING-->>PIPE : DataFrame
PIPE->>PIPE : iterate rows
PIPE->>MAP : raw_row_to_record(raw)
MAP->>TR : parse_*(), normalize_*(), collapse_spaces()
TR-->>MAP : normalized values
MAP-->>PIPE : RestaurantRecord
PIPE->>VAL : validation_error_code(rec)
VAL-->>PIPE : drop_reason or None
PIPE->>PIPE : drop_counter[reason] += 1
PIPE->>PIPE : records.append(rec) if not dropped
PIPE->>PIPE : disambiguate_duplicate_ids(records)
PIPE->>OUT : write Parquet + manifest
PIPE-->>CLI : IngestReport
```

**Diagram sources**
- [cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)

## Detailed Component Analysis

### validation_error_code
Purpose:
- Enforces a minimal set of quality rules to ensure downstream systems receive usable data.
- Returns a machine-readable drop reason string when a record fails validation, or None to keep the record.

Rules enforced:
- Missing name: Drop if the name is empty or collapses to nothing after whitespace normalization.
- Invalid rating: Drop if rating is present but outside the acceptable range [0, 5].
- Missing location: Drop if both city and locality are absent.

Drop reasons:
- "missing_name"
- "invalid_rating"
- "missing_location"

Behavior:
- Short-circuits on the first failing condition.
- Returns None if all conditions pass.

```mermaid
flowchart TD
Start(["validation_error_code(rec)"]) --> CheckName["Check name is non-empty"]
CheckName --> NameOK{"Name OK?"}
NameOK --> |No| ReturnMissingName["Return 'missing_name'"]
NameOK --> |Yes| CheckRating["If rating present, check 0 <= rating <= 5"]
CheckRating --> RatingOK{"Rating OK?"}
RatingOK --> |No| ReturnInvalidRating["Return 'invalid_rating'"]
RatingOK --> |Yes| CheckLocation["Check city or locality present"]
CheckLocation --> LocationOK{"Location OK?"}
LocationOK --> |No| ReturnMissingLocation["Return 'missing_location'"]
LocationOK --> |Yes| ReturnNone["Return None"]
```

**Diagram sources**
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)

**Section sources**
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)

### RestaurantRecord Schema
Role:
- Defines the canonical shape of a restaurant record used across ingestion, validation, and downstream phases.

Fields:
- id: Stable identifier derived from name/locality/city.
- name: Restaurant name.
- city: Metro or city inferred from address or listed city.
- locality: Area or neighborhood.
- cuisines: List of cuisine strings.
- rating: Numeric rating in [0, 5] when present.
- cost_for_two: Approximate cost for two people.
- votes: Number of votes.
- address: Raw address string.
- raw_features: Concatenated free-text features.

Behavior:
- Provides a flat dict suitable for Parquet export.

**Section sources**
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)

### Mapping and Transformation
Mapping:
- Converts raw dataset rows into RestaurantRecord instances.
- Uses transform helpers for parsing and normalization.

Normalization and parsing used:
- collapse_spaces: Strips and normalizes whitespace.
- normalize_city: Normalizes city aliases and capitalization.
- normalize_locality: Normalizes locality strings.
- extract_city_from_address: Infers city from trailing address segment if recognized.
- resolve_city: Prefers inferred city from address; falls back to listed city.
- parse_cuisine_list: Splits and deduplicates cuisines.
- parse_rating: Parses "X/5" or standalone numeric ratings in [0, 5].
- parse_cost_inr: Extracts numeric cost from currency-like strings.
- parse_votes: Validates and parses non-negative integer votes.
- stable_restaurant_id: Deterministically derives a short ID from name/locality/city.
- build_raw_features: Builds a compact feature string from restaurant type and liked dishes.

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
class TransformHelpers {
+collapse_spaces(s) string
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
}
RestaurantRecord <-- TransformHelpers : "used by mapping"
```

**Diagram sources**
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)

**Section sources**
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)

### Pipeline Orchestration and Drop Counter
Control flow:
- Loads dataset and validates required columns.
- Converts dataset to DataFrame and iterates rows.
- Maps each row to a RestaurantRecord.
- Applies validation_error_code to decide whether to drop the record.
- Aggregates drop reasons in a Counter.
- Deduplicates IDs and writes Parquet + manifest.

Drop counter:
- Tracks counts for each drop reason.
- Included in the ingest manifest for reproducibility and auditing.

Output:
- Parquet catalog with canonical columns.
- Ingest manifest containing row counts, drop reasons, dataset metadata, and timestamps.

```mermaid
sequenceDiagram
participant P as "pipeline.py"
participant DS as "ingest.py"
participant MAP as "mapping.py"
participant VAL as "validate.py"
participant FS as "Filesystem"
P->>DS : load_hf_dataset(config)
DS-->>P : Dataset
P->>DS : dataset_to_dataframe(ds)
DS-->>P : DataFrame
loop rows
P->>MAP : raw_row_to_record(raw)
MAP-->>P : RestaurantRecord
P->>VAL : validation_error_code(rec)
VAL-->>P : reason or None
alt dropped
P->>P : drop_counter[reason] += 1
else kept
P->>P : records.append(rec)
end
end
P->>P : disambiguate_duplicate_ids(records)
P->>FS : write Parquet + manifest
```

**Diagram sources**
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)

**Section sources**
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)

### Error Categorization and Reporting
Categorization:
- "missing_name": Name is empty or collapses to nothing.
- "invalid_rating": Rating present but outside [0, 5].
- "missing_location": Both city and locality are absent.

Tracking:
- drop_counter accumulates counts per category.
- IngestReport exposes rows_in, rows_out, drop_counts, and durations.
- Manifest JSON includes drop_counts and other metadata.

Resolution strategies:
- For "missing_name": Provide a non-empty name or skip the record.
- For "invalid_rating": Ensure rating is either None or within [0, 5].
- For "missing_location": Provide at least one of city or locality; address parsing can infer city from known metro aliases.

**Section sources**
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [pipeline.py:22-30](file://src/restaurant_rec/phases/phase1/pipeline.py#L22-L30)
- [pipeline.py:76-88](file://src/restaurant_rec/phases/phase1/pipeline.py#L76-L88)

### Relationship Between Validation and Drop Counter
- Each time validation_error_code returns a reason, the pipeline increments drop_counter[reason].
- The final IngestReport and manifest include drop_counts for auditability.
- This mechanism enables quick identification of common data issues and informs remediation.

**Section sources**
- [pipeline.py:54-63](file://src/restaurant_rec/phases/phase1/pipeline.py#L54-L63)
- [pipeline.py:100-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L100-L107)

### Extending Validation Rules and Adding Custom Logic
Guidance:
- Add new validation checks in validation_error_code alongside existing rules.
- Return a new machine-readable reason string for each failure mode.
- Update tests to assert the new behavior.
- Ensure the new rule does not introduce false positives for valid records.

Best practices:
- Keep validation functions pure and deterministic.
- Normalize inputs before validation to reduce false negatives.
- Document each reason in the manifest for traceability.

**Section sources**
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [test_phase1.py:72-75](file://tests/test_phase1.py#L72-L75)

## Dependency Analysis
Module-level dependencies:
- pipeline.py depends on ingest.py, mapping.py, transform.py, validate.py, and schema.py.
- mapping.py depends on transform.py and schema.py.
- validate.py depends on schema.py and transform.py.
- ingest.py depends on columns.py and config.py.
- CLI and scripts depend on pipeline.py.

```mermaid
graph LR
CLI["cli.py"] --> PIPE["pipeline.py"]
SCRIPT["scripts/ingest_zomato.py"] --> CLI
PIPE --> ING["ingest.py"]
PIPE --> MAP["mapping.py"]
PIPE --> VAL["validate.py"]
MAP --> TR["transform.py"]
MAP --> SCHEMA["schema.py"]
VAL --> SCHEMA
ING --> COL["columns.py"]
ING --> CFG["config.py"]
```

**Diagram sources**
- [cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [ingest_zomato.py:14-17](file://scripts/ingest_zomato.py#L14-L17)
- [pipeline.py:16-19](file://src/restaurant_rec/phases/phase1/pipeline.py#L16-L19)
- [mapping.py:5-28](file://src/restaurant_rec/phases/phase1/mapping.py#L5-L28)
- [validate.py:3-4](file://src/restaurant_rec/phases/phase1/validate.py#L3-L4)
- [ingest.py:6-7](file://src/restaurant_rec/phases/phase1/ingest.py#L6-L7)
- [columns.py:22-32](file://src/restaurant_rec/phases/phase1/columns.py#L22-L32)
- [config.py:40-45](file://src/restaurant_rec/config.py#L40-L45)

**Section sources**
- [pipeline.py:16-19](file://src/restaurant_rec/phases/phase1/pipeline.py#L16-L19)
- [mapping.py:5-28](file://src/restaurant_rec/phases/phase1/mapping.py#L5-L28)
- [validate.py:3-4](file://src/restaurant_rec/phases/phase1/validate.py#L3-L4)
- [ingest.py:6-7](file://src/restaurant_rec/phases/phase1/ingest.py#L6-L7)
- [columns.py:22-32](file://src/restaurant_rec/phases/phase1/columns.py#L22-L32)
- [config.py:40-45](file://src/restaurant_rec/config.py#L40-L45)

## Performance Considerations
- validation_error_code is O(1) per record; overhead is negligible compared to parsing and mapping.
- drop_counter is a Counter and efficient for sparse categories.
- Writing Parquet and manifest is I/O bound; batching and avoiding unnecessary copies helps.
- Using collapse_spaces reduces repeated regex work across normalization steps.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common validation errors and resolutions:
- "missing_name":
  - Cause: Empty or whitespace-only name.
  - Resolution: Provide a non-empty name or filter out the record.
- "invalid_rating":
  - Cause: Rating outside [0, 5] or malformed string.
  - Resolution: Ensure ratings are numeric and within bounds; use standardized formats.
- "missing_location":
  - Cause: Both city and locality are None.
  - Resolution: Provide at least one of city or locality; leverage address parsing to infer city.

Verification:
- Tests demonstrate expected behavior for parse_rating, parse_cost_inr, parse_cuisine_list, and validation_error_code.

**Section sources**
- [test_phase1.py:45-69](file://tests/test_phase1.py#L45-L69)
- [test_phase1.py:72-75](file://tests/test_phase1.py#L72-L75)

## Conclusion
The Phase 1 validation system enforces strict quality gates using a small set of clear rules and a robust error categorization scheme. Together with the drop counter and manifest, it provides strong observability and reproducibility. The design cleanly separates concerns across mapping, transformation, validation, and pipeline orchestration, enabling straightforward extension for future validation needs.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### How to Run Ingestion
- From the repository root, run the CLI or script to ingest the dataset and produce the catalog and manifest.

**Section sources**
- [README.md:16-31](file://README.md#L16-L31)
- [cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [ingest_zomato.py:14-17](file://scripts/ingest_zomato.py#L14-L17)