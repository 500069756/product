# Schema Transformation

<cite>
**Referenced Files in This Document**
- [schema.py](file://src/restaurant_rec/phases/phase1/schema.py)
- [transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [mapping.py](file://src/restaurant_rec/phases/phase1/mapping.py)
- [validate.py](file://src/restaurant_rec/phases/phase1/validate.py)
- [pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)
- [columns.py](file://src/restaurant_rec/phases/phase1/columns.py)
- [cli.py](file://src/restaurant_rec/phases/phase1/cli.py)
- [config.py](file://src/restaurant_rec/config.py)
- [test_phase1.py](file://tests/test_phase1.py)
- [README.md](file://README.md)
- [phase-wise-architecture.md](file://phase-wise-architecture.md)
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
This document explains the schema transformation process in Phase 1 of the restaurant recommendation pipeline. It covers the canonical schema definition, how raw dataset records are converted into standardized RestaurantRecord objects, normalization and parsing rules, duplicate handling, validation, and Parquet serialization. It also documents schema evolution strategies, backward compatibility considerations, and performance optimizations for large-scale transformations.

## Project Structure
Phase 1 is organized around a small set of focused modules:
- schema.py defines the canonical RestaurantRecord model and Parquet serialization helper.
- transform.py implements normalization, parsing, and deduplication helpers.
- mapping.py maps raw dataset rows to RestaurantRecord instances.
- validate.py applies validation rules to keep only high-quality rows.
- pipeline.py orchestrates ingestion, transformation, validation, deduplication, and output.
- ingest.py loads the Hugging Face dataset and ensures required columns are present.
- columns.py enumerates raw column names and required columns.
- cli.py exposes a command-line entry point.
- config.py defines configuration shapes and path resolution.

```mermaid
graph TB
subgraph "Phase 1"
A["ingest.py"]
B["columns.py"]
C["mapping.py"]
D["transform.py"]
E["validate.py"]
F["schema.py"]
G["pipeline.py"]
H["cli.py"]
end
A --> B
A --> G
G --> C
C --> D
C --> F
G --> E
G --> F
G --> H
```

**Diagram sources**
- [ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)
- [columns.py:1-32](file://src/restaurant_rec/phases/phase1/columns.py#L1-L32)
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [cli.py:10-31](file://src/restaurant_rec/phases/phase1/cli.py#L10-L31)

**Section sources**
- [README.md:32-36](file://README.md#L32-L36)
- [phase-wise-architecture.md:170-250](file://phase-wise-architecture.md#L170-L250)

## Core Components
- Canonical schema: RestaurantRecord defines the internal, stable representation used across downstream phases.
- Transformation helpers: normalize_city, normalize_locality, parse_cuisine_list, parse_rating, parse_cost_inr, parse_votes, collapse_spaces, resolve_city, build_raw_features, stable_restaurant_id.
- Mapping: raw_row_to_record converts a raw dataset row into a RestaurantRecord.
- Validation: validation_error_code enforces quality gates.
- Deduplication: disambiguate_duplicate_ids ensures unique ids by appending suffixes.
- Pipeline: run_ingest coordinates ingestion, mapping, validation, deduplication, and Parquet output.
- Configuration: AppConfig and path resolution control dataset selection and output locations.

**Section sources**
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)

## Architecture Overview
The Phase 1 pipeline transforms a Hugging Face dataset into a canonical Parquet catalog with a manifest. The flow is:
- Load dataset and validate required columns.
- Convert each row to a RestaurantRecord via mapping and transformation.
- Apply validation rules to drop low-quality rows.
- Disambiguate duplicate ids.
- Serialize to Parquet and write a manifest.

```mermaid
sequenceDiagram
participant CLI as "CLI"
participant CFG as "Config"
participant ING as "load_hf_dataset"
participant DF as "DataFrame"
participant MAP as "raw_row_to_record"
participant VAL as "validation_error_code"
participant DEDUP as "disambiguate_duplicate_ids"
participant OUT as "Parquet + Manifest"
CLI->>CFG : load_config()
CLI->>ING : load_hf_dataset(config)
ING-->>CLI : Dataset
CLI->>DF : dataset_to_dataframe(Dataset)
loop for each raw row
CLI->>MAP : raw_row_to_record(raw)
MAP-->>CLI : RestaurantRecord
CLI->>VAL : validation_error_code(record)
VAL-->>CLI : drop_code or None
end
CLI->>DEDUP : disambiguate_duplicate_ids(records)
DEDUP-->>CLI : unique records
CLI->>OUT : write parquet + manifest
```

**Diagram sources**
- [cli.py:10-31](file://src/restaurant_rec/phases/phase1/cli.py#L10-L31)
- [ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)

## Detailed Component Analysis

### Canonical Schema Definition
RestaurantRecord is the single source of truth for the canonical schema. It defines:
- id: stable identifier generated deterministically from name, locality, and city.
- name: normalized restaurant name.
- city and locality: normalized city and locality; either can be None but at least one must be present.
- cuisines: list of normalized cuisine strings.
- rating: float in [0, 5] when present.
- cost_for_two: numeric cost for two people.
- votes: integer number of votes.
- address: raw address string.
- raw_features: concatenated feature string built from rest_type and dish_liked.

model_dump_parquet_row returns a flat dictionary suitable for pandas and PyArrow, preserving lists for cuisines.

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
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)

**Section sources**
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [test_phase1.py:94-101](file://tests/test_phase1.py#L94-L101)

### Raw Dataset to Canonical Mapping
The mapping layer translates raw dataset fields into the canonical schema:
- Name: stripped and collapsed spaces.
- Locality: normalized using normalize_locality.
- City: derived from resolve_city(listed_city, address), preferring metro inferred from address tail.
- Cuisines: parsed by parse_cuisine_list, splitting on commas, pipes, or slashes, deduplicating, and trimming.
- Rating: parsed by parse_rating, accepting forms like "4.1/5" or standalone numbers in [0, 5].
- Cost for two: parsed by parse_cost_inr, stripping currency symbols and commas, extracting digits.
- Votes: parsed by parse_votes, converting to int and rejecting negatives.
- Address: preserved as-is.
- Raw features: built by build_raw_features from rest_type and dish_liked.

```mermaid
flowchart TD
Start(["Raw row"]) --> Name["Normalize name"]
Name --> Locality["Normalize locality"]
Locality --> City["Resolve city from address or listed_city"]
City --> Cuisines["Parse cuisines list"]
Cuisines --> Rating["Parse rating"]
Rating --> Cost["Parse cost for two"]
Cost --> Votes["Parse votes"]
Votes --> Features["Build raw_features"]
Features --> Id["Generate stable id"]
Id --> Record["Create RestaurantRecord"]
Record --> End(["Canonical record"])
```

**Diagram sources**
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [transform.py:36-169](file://src/restaurant_rec/phases/phase1/transform.py#L36-L169)

**Section sources**
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [transform.py:36-169](file://src/restaurant_rec/phases/phase1/transform.py#L36-L169)

### Normalization and Parsing Functions
Normalization and parsing functions ensure robust conversion and cleaning:
- collapse_spaces: strips leading/trailing whitespace and collapses internal runs of whitespace.
- normalize_city: resolves aliases (e.g., Bengaluru/Bangalore) and title-cases normalized tokens.
- normalize_locality: collapses spaces and returns None for empty strings.
- extract_city_from_address: infers city from the trailing segment of a comma-separated address if it matches a known metro alias.
- resolve_city: prefers inferred city from address; falls back to normalized listed_city.
- parse_cuisine_list: splits on ",", "|", "/", trims, deduplicates (case-insensitive), preserves original case.
- parse_rating: accepts "X/5" or plain X; validates range [0, 5]; returns None otherwise.
- parse_cost_inr: strips currency symbols and commas, extracts digits, parses float.
- parse_votes: converts to int, rejects negatives.
- build_raw_features: concatenates rest_type and dish_liked with a separator; truncates long values.
- stable_restaurant_id: deterministically hashes a normalized key composed of name|locality|city and returns a 16-character hex prefix.

**Section sources**
- [transform.py:36-169](file://src/restaurant_rec/phases/phase1/transform.py#L36-L169)

### Duplicate Handling and Disambiguation
The disambiguate_duplicate_ids function ensures unique ids:
- It tracks occupied ids and iterates through records.
- On collision, it appends "_2", "_3", etc., until a unique id is found.
- It updates the record id using model_copy with an update.

```mermaid
flowchart TD
S(["Start with list of records"]) --> Init["occupied = {}"]
Init --> Loop{"For each record"}
Loop --> Check{"id in occupied?"}
Check --> |No| Add["Add id to occupied<br/>Append record to output"]
Check --> |Yes| Gen["n=2<br/>While occupied contains id_n, n++<br/>new_id = id_n"]
Gen --> Update["occupied.add(new_id)<br/>Append record with update(id=new_id)"]
Add --> Next["Next record"]
Update --> Next
Next --> Loop
Loop --> |Done| Out["Return output list"]
```

**Diagram sources**
- [transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)

**Section sources**
- [transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)
- [test_phase1.py:84-92](file://tests/test_phase1.py#L84-L92)

### Validation Rules
validation_error_code enforces:
- Non-empty name after collapsing spaces.
- Rating in [0, 5] when present.
- At least one of city or locality must be present.

It returns a machine-readable drop reason or None if the record passes.

**Section sources**
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [test_phase1.py:72-75](file://tests/test_phase1.py#L72-L75)

### Parquet Serialization and Manifest
The pipeline writes:
- A Parquet file containing the canonical schema with cuisines as lists.
- An ingest manifest with row counts, drop reasons, dataset metadata, and timestamps.

model_dump_parquet_row produces a flat dict compatible with pandas and PyArrow, enabling efficient serialization.

**Section sources**
- [schema.py:22-36](file://src/restaurant_rec/phases/phase1/schema.py#L22-L36)
- [pipeline.py:73-89](file://src/restaurant_rec/phases/phase1/pipeline.py#L73-L89)
- [README.md:32-36](file://README.md#L32-L36)

### Examples of Before/After Transformations
- Name normalization: strips extra spaces and collapses runs of whitespace.
- City inference: "942, 21st Main Road, Banashankari, Bangalore" yields city "Bangalore" and locality "Banashankari".
- Cuisines parsing: "North Indian, Mughlai, Chinese" becomes ["North Indian", "Mughlai", "Chinese"].
- Rating parsing: "4.1/5" becomes 4.1; "-" or "NEW" become None.
- Cost parsing: "₹2,500" becomes 2500.0; "1,200" becomes 1200.0.
- Votes parsing: "775" becomes 775; negative values become None.
- Raw features: "Casual Dining | Pasta, Biryani" becomes a concatenated string.

These behaviors are validated by tests.

**Section sources**
- [test_phase1.py:45-69](file://tests/test_phase1.py#L45-L69)
- [test_phase1.py:94-101](file://tests/test_phase1.py#L94-L101)

### Schema Evolution and Backward Compatibility
- Maintain canonical schema fields and types in RestaurantRecord.
- Preserve stable id generation semantics; if changed, ensure deterministic hashing and disambiguation remain robust.
- Keep validation rules explicit and documented; evolve policies with clear migration notes.
- Maintain Parquet compatibility: lists in cuisines are supported by PyArrow; ensure downstream consumers handle schema changes gracefully.
- Update mapping and parsing functions to handle new raw fields without breaking existing logic.

**Section sources**
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [transform.py:146-154](file://src/restaurant_rec/phases/phase1/transform.py#L146-L154)
- [phase-wise-architecture.md:170-250](file://phase-wise-architecture.md#L170-L250)

## Dependency Analysis
The modules are loosely coupled and focused:
- mapping depends on transform and schema.
- validate depends on schema and transform.
- pipeline depends on ingest, mapping, transform, validate, and schema.
- ingest depends on config and columns.
- CLI depends on config and pipeline.

```mermaid
graph LR
ingest["ingest.py"] --> columns["columns.py"]
ingest --> pipeline["pipeline.py"]
pipeline --> mapping["mapping.py"]
mapping --> transform["transform.py"]
mapping --> schema["schema.py"]
pipeline --> validate["validate.py"]
pipeline --> schema
cli["cli.py"] --> pipeline
config["config.py"] --> pipeline
```

**Diagram sources**
- [ingest.py:10-26](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L26)
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [validate.py:7-21](file://src/restaurant_rec/phases/phase1/validate.py#L7-L21)
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [cli.py:10-31](file://src/restaurant_rec/phases/phase1/cli.py#L10-L31)
- [config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)

**Section sources**
- [mapping.py:18-28](file://src/restaurant_rec/phases/phase1/mapping.py#L18-L28)
- [pipeline.py:16-19](file://src/restaurant_rec/phases/phase1/pipeline.py#L16-L19)

## Performance Considerations
- Vectorized operations: Use pandas DataFrame operations where possible; convert records to a DataFrame once and serialize to Parquet in one step.
- Memory efficiency: For large catalogs, consider chunked processing or streaming to reduce peak memory usage.
- Deterministic hashing: stable_restaurant_id uses SHA-256; ensure hashing overhead is acceptable for your dataset size.
- Deduplication: disambiguate_duplicate_ids performs linear scans; for very large datasets, consider precomputing id sets or using a more efficient collision resolution strategy.
- I/O throughput: Choose Parquet compression (e.g., ZSTD) and ensure filesystem performance is adequate for large files.
- Validation: Early filtering reduces downstream processing; keep validation rules concise and fast.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing required columns: The loader raises an error if any required column is absent; verify dataset split and column names.
- Invalid ratings: Ratings outside [0, 5] or malformed strings are dropped; adjust expectations or preprocessing.
- Missing name or location: Records without a non-empty name or at least one of city/locality are dropped; ensure data quality.
- Duplicate ids: If collisions occur, disambiguate_duplicate_ids appends suffixes; verify id uniqueness post-processing.
- Parquet write failures: Ensure output directory exists and permissions are correct; check disk space.

**Section sources**
- [ingest.py:15-21](file://src/restaurant_rec/phases/phase1/ingest.py#L15-L21)
- [validate.py:14-20](file://src/restaurant_rec/phases/phase1/validate.py#L14-L20)
- [pipeline.py:71-91](file://src/restaurant_rec/phases/phase1/pipeline.py#L71-L91)

## Conclusion
Phase 1 establishes a robust, deterministic transformation pipeline from the Hugging Face dataset to a canonical Parquet catalog. The schema is stable, validation is explicit, normalization is comprehensive, and deduplication ensures unique identifiers. The design supports schema evolution and backward compatibility while remaining performant for large-scale datasets.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Canonical Schema Fields and Types
- id: string (16-character hex prefix of stable hash)
- name: string
- city: string or null
- locality: string or null
- cuisines: list of strings
- rating: float or null
- cost_for_two: float or null
- votes: int or null
- address: string or null
- raw_features: string or null

**Section sources**
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)

### Required Raw Columns
- name, location, listed_in(city), cuisines, rate, votes, approx_cost(for two people), address

**Section sources**
- [columns.py:22-31](file://src/restaurant_rec/phases/phase1/columns.py#L22-L31)

### CLI and Configuration
- CLI entry point: ingest-zomato with optional --config and --dry-run flags.
- Configuration: AppConfig controls dataset id/split and output paths.

**Section sources**
- [cli.py:10-31](file://src/restaurant_rec/phases/phase1/cli.py#L10-L31)
- [config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)