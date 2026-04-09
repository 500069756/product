# Column Mapping

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [config.yaml](file://config.yaml)
- [src/restaurant_rec/config.py](file://src/restaurant_rec/config.py)
- [src/restaurant_rec/phases/phase1/cli.py](file://src/restaurant_rec/phases/phase1/cli.py)
- [src/restaurant_rec/phases/phase1/ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)
- [src/restaurant_rec/phases/phase1/columns.py](file://src/restaurant_rec/phases/phase1/columns.py)
- [src/restaurant_rec/phases/phase1/mapping.py](file://src/restaurant_rec/phases/phase1/mapping.py)
- [src/restaurant_rec/phases/phase1/transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [src/restaurant_rec/phases/phase1/validate.py](file://src/restaurant_rec/phases/phase1/validate.py)
- [src/restaurant_rec/phases/phase1/schema.py](file://src/restaurant_rec/phases/phase1/schema.py)
- [src/restaurant_rec/phases/phase1/pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [tests/test_phase1.py](file://tests/test_phase1.py)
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
This document explains the column mapping system used in Phase 1 to convert raw rows from the source dataset into a canonical record format. It focuses on how the raw_row_to_record function maps source columns to canonical fields, documents supported source formats and their column mappings, describes the mapping configuration system, and outlines how to extend mappings for new datasets. It also covers validation, failure handling, and considerations for case sensitivity, whitespace, and locale-specific formatting.

## Project Structure
Phase 1 ingestion is organized around a small set of focused modules:
- CLI entrypoint and pipeline orchestration
- Dataset loading and validation
- Column constants and required fields
- Mapping from raw to canonical records
- Transformations for normalization and parsing
- Validation and ID stability
- Schema definition for the canonical record

```mermaid
graph TB
CLI["CLI Entrypoint<br/>cli.py"] --> Pipeline["Pipeline<br/>pipeline.py"]
Pipeline --> Ingest["Dataset Loader<br/>ingest.py"]
Ingest --> Columns["Column Constants<br/>columns.py"]
Pipeline --> Mapping["Mapping Function<br/>mapping.py"]
Mapping --> Transform["Transforms<br/>transform.py"]
Mapping --> Schema["Schema<br/>schema.py"]
Pipeline --> Validate["Validation<br/>validate.py"]
Pipeline --> Config["AppConfig<br/>config.py"]
Config --> YAML["config.yaml"]
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase1/ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [src/restaurant_rec/phases/phase1/columns.py:1-32](file://src/restaurant_rec/phases/phase1/columns.py#L1-L32)
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)
- [src/restaurant_rec/phases/phase1/transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [config.yaml:1-28](file://config.yaml#L1-L28)

**Section sources**
- [README.md:1-64](file://README.md#L1-L64)
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase1/ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [src/restaurant_rec/phases/phase1/columns.py:1-32](file://src/restaurant_rec/phases/phase1/columns.py#L1-L32)
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)
- [src/restaurant_rec/phases/phase1/transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [config.yaml:1-28](file://config.yaml#L1-L28)

## Core Components
- Canonical schema: Defines the normalized fields that all records share.
- Column constants: Names of source dataset columns and the required subset.
- Mapping function: Converts a raw row into a canonical record.
- Transformations: Normalize and parse raw values into canonical types.
- Validation: Drops invalid records according to policy.
- Pipeline: Loads dataset, applies mapping and validation, writes artifacts.

Key responsibilities:
- Mapping: raw_row_to_record orchestrates column-to-field mapping and calls transformers.
- Transform: Provides parsing and normalization helpers (e.g., ratings, costs, cuisines).
- Validation: Enforces minimal quality rules to keep the catalog clean.
- Schema: Ensures consistent serialization and downstream consumption.

**Section sources**
- [src/restaurant_rec/phases/phase1/schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [src/restaurant_rec/phases/phase1/columns.py:22-31](file://src/restaurant_rec/phases/phase1/columns.py#L22-L31)
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)
- [src/restaurant_rec/phases/phase1/transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)

## Architecture Overview
The ingestion pipeline follows a linear flow: load dataset → convert to DataFrame → iterate rows → map to canonical → validate → de-duplicate IDs → write Parquet and manifest.

```mermaid
sequenceDiagram
participant CLI as "CLI"
participant Pipeline as "run_ingest"
participant Ingest as "load_hf_dataset"
participant DF as "DataFrame"
participant Map as "raw_row_to_record"
participant Val as "validation_error_code"
participant Dedup as "disambiguate_duplicate_ids"
participant FS as "Parquet + Manifest"
CLI->>Pipeline : "run_ingest(config)"
Pipeline->>Ingest : "load_hf_dataset(config)"
Ingest-->>Pipeline : "Dataset"
Pipeline->>DF : "to_pandas()"
loop "for each raw row"
Pipeline->>Map : "raw_row_to_record(raw)"
Map-->>Pipeline : "RestaurantRecord"
Pipeline->>Val : "validation_error_code(rec)"
Val-->>Pipeline : "drop_reason or None"
end
Pipeline->>Dedup : "disambiguate_duplicate_ids(records)"
Dedup-->>Pipeline : "unique records"
Pipeline->>FS : "write Parquet + manifest"
FS-->>CLI : "report"
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase1/ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [src/restaurant_rec/phases/phase1/transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)

## Detailed Component Analysis

### Canonical Schema
The canonical record defines the stable structure for downstream use. It includes identifiers, location fields, lists, numeric fields, and a free-text feature field.

```mermaid
classDiagram
class RestaurantRecord {
+string id
+string name
+string|None city
+string|None locality
+string[] cuisines
+float|None rating
+float|None cost_for_two
+int|None votes
+string|None address
+string|None raw_features
+model_dump_parquet_row() dict
}
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)

**Section sources**
- [src/restaurant_rec/phases/phase1/schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)

### Column Constants and Required Fields
Source dataset columns are defined as constants. The required subset ensures that mapping can produce a valid canonical record.

- Column constants include name, address, location, listed_in(city), cuisines, rate, votes, approx_cost, and others.
- Required raw columns define the minimal set needed for mapping.

These constants are used by the loader to validate presence and by the mapper to extract values.

**Section sources**
- [src/restaurant_rec/phases/phase1/columns.py:1-32](file://src/restaurant_rec/phases/phase1/columns.py#L1-L32)
- [src/restaurant_rec/phases/phase1/ingest.py:15-20](file://src/restaurant_rec/phases/phase1/ingest.py#L15-L20)

### Mapping Function: raw_row_to_record
The mapping function converts a single raw row into a canonical record. It:
- Extracts and normalizes name, locality, city, address.
- Resolves city preferring address-derived metro inference over listed_in(city).
- Parses cuisines into a deduplicated list.
- Parses rating and cost for two people.
- Parses votes.
- Builds a raw_features string from restaurant type and dish liked.
- Computes a stable, deterministic id.

```mermaid
flowchart TD
Start(["raw_row_to_record(raw)"]) --> Name["Normalize name"]
Name --> Locality["Normalize locality"]
Locality --> ListedCity["Normalize listed_in(city)"]
ListedCity --> Address["Normalize address"]
Address --> ResolveCity["resolve_city(listed_city, address)"]
ResolveCity --> Cuisines["parse_cuisine_list(cuisines)"]
Cuisines --> Rating["parse_rating(rate)"]
Rating --> Cost["parse_cost_inr(approx_cost)"]
Cost --> Votes["parse_votes(votes)"]
Votes --> RestType["Normalize rest_type"]
RestType --> DishLiked["Normalize dish_liked"]
DishLiked --> RawFeatures["build_raw_features(rest_type, dish_liked)"]
RawFeatures --> StableId["stable_restaurant_id(name, locality, city)"]
StableId --> BuildRec["Build RestaurantRecord(...)"]
BuildRec --> End(["Return"])
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)
- [src/restaurant_rec/phases/phase1/transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [src/restaurant_rec/phases/phase1/schema.py:8-21](file://src/restaurant_rec/phases/phase1/schema.py#L8-L21)

**Section sources**
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)

### Transformations and Parsing
Normalization and parsing functions handle:
- Whitespace collapsing and trimming
- City normalization and alias resolution
- Address parsing to infer city
- Cuisine list parsing with deduplication
- Rating parsing supporting “X/Y” and plain forms
- Cost parsing removing currency symbols and commas
- Votes parsing enforcing non-negative integers
- Stable ID hashing with case-insensitive keys
- Feature concatenation with length limits
- Duplicate ID disambiguation

```mermaid
flowchart TD
A["normalize_city(s)"] --> B{"Known metro alias?"}
B --> |Yes| C["Return alias"]
B --> |No| D["Return titlecased"]
E["extract_city_from_address(address)"] --> F["Split by comma, collapse spaces"]
F --> G{"Last part is known metro?"}
G --> |Yes| H["Return alias"]
G --> |No| I["Return None"]
J["parse_cuisine_list(raw)"] --> K["Split by , or |, dedupe, strip"]
L["parse_rating(raw)"] --> M{"Matches X/5 or plain?"}
M --> |Yes| N["Return float"]
M --> |No| O["Return None"]
P["parse_cost_inr(raw)"] --> Q["Remove currency, extract digits, float"]
R["parse_votes(raw)"] --> S{"int >= 0?"}
S --> |Yes| T["Return int"]
S --> |No| U["Return None"]
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/transform.py:40-144](file://src/restaurant_rec/phases/phase1/transform.py#L40-L144)

**Section sources**
- [src/restaurant_rec/phases/phase1/transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)

### Validation and Failure Handling
Validation enforces:
- Non-empty name
- Rating in [0, 5] when present
- At least one of city or locality

Invalid rows are dropped and counted in the manifest. The pipeline aggregates drop reasons and writes a structured manifest.

```mermaid
flowchart TD
VStart(["validation_error_code(rec)"]) --> CheckName{"Name empty?"}
CheckName --> |Yes| DropName["Return 'missing_name'"]
CheckName --> |No| CheckRating{"Rating out of [0,5]?"}
CheckRating --> |Yes| DropRating["Return 'invalid_rating'"]
CheckRating --> |No| CheckLoc{"city OR locality present?"}
CheckLoc --> |No| DropLoc["Return 'missing_location'"]
CheckLoc --> |Yes| Keep["Return None"]
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)

**Section sources**
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [src/restaurant_rec/phases/phase1/pipeline.py:54-66](file://src/restaurant_rec/phases/phase1/pipeline.py#L54-L66)

### Supported Source Dataset Formats and Column Mappings
- Source: Hugging Face dataset ManikaSaini/zomato-restaurant-recommendation
- Required columns validated before mapping
- Mapping targets canonical fields: id, name, city, locality, cuisines, rating, cost_for_two, votes, address, raw_features

The mapping is implemented for the Zomato dataset. Extending to other datasets requires adding new column constants and mapping logic.

**Section sources**
- [README.md:3-36](file://README.md#L3-L36)
- [src/restaurant_rec/phases/phase1/ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [src/restaurant_rec/phases/phase1/columns.py:22-31](file://src/restaurant_rec/phases/phase1/columns.py#L22-L31)
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)

### Extending Mappings for New Datasets
To support a new dataset:
- Define new column constants in the columns module.
- Add dataset-specific validation and mapping logic in mapping.py.
- Update the loader to validate required columns for the new dataset.
- Extend transforms as needed (e.g., new parsers).
- Update tests to cover new scenarios.

Guidance:
- Keep the mapping function pure and deterministic.
- Centralize parsing and normalization in transform.py.
- Use the schema for consistent serialization.

**Section sources**
- [src/restaurant_rec/phases/phase1/columns.py:1-32](file://src/restaurant_rec/phases/phase1/columns.py#L1-L32)
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)
- [src/restaurant_rec/phases/phase1/ingest.py:15-20](file://src/restaurant_rec/phases/phase1/ingest.py#L15-L20)
- [tests/test_phase1.py:28-43](file://tests/test_phase1.py#L28-L43)

### Complex Mapping Scenarios
- Nested field extraction: Not applicable for this dataset; mapping extracts top-level fields.
- Conditional field assignment: City resolution prefers address-derived metro; otherwise falls back to listed_in(city).
- Data aggregation: Cuisines are aggregated into a deduplicated list; raw_features concatenates multiple fields.

Evidence:
- City resolution logic and cuisine deduplication.
- Feature building from multiple fields with truncation.

**Section sources**
- [src/restaurant_rec/phases/phase1/transform.py:70-96](file://src/restaurant_rec/phases/phase1/transform.py#L70-L96)
- [src/restaurant_rec/phases/phase1/transform.py:157-168](file://src/restaurant_rec/phases/phase1/transform.py#L157-L168)

### Case Sensitivity, Whitespace Handling, and Locale-Specific Formatting
- Case sensitivity: Stable ID and normalization use case-insensitive comparisons; city aliases are looked up with lowercased keys.
- Whitespace handling: Leading/trailing spaces are trimmed; internal whitespace is collapsed to single spaces.
- Locale-specific formatting: Currency symbols are stripped before parsing; Indian address segments are used to infer city; metro aliases are mapped to canonical names.

**Section sources**
- [src/restaurant_rec/phases/phase1/transform.py:36-56](file://src/restaurant_rec/phases/phase1/transform.py#L36-L56)
- [src/restaurant_rec/phases/phase1/transform.py:70-79](file://src/restaurant_rec/phases/phase1/transform.py#L70-L79)
- [src/restaurant_rec/phases/phase1/transform.py:119-133](file://src/restaurant_rec/phases/phase1/transform.py#L119-L133)
- [src/restaurant_rec/phases/phase1/transform.py:40-49](file://src/restaurant_rec/phases/phase1/transform.py#L40-L49)

## Dependency Analysis
The mapping system exhibits low coupling and high cohesion:
- mapping.py depends on transform.py and schema.py.
- pipeline.py orchestrates ingestion, mapping, validation, and persistence.
- ingest.py validates required columns and loads the dataset.
- CLI wires configuration and invokes the pipeline.

```mermaid
graph LR
CLI["cli.py"] --> PIPE["pipeline.py"]
PIPE --> ING["ingest.py"]
PIPE --> MAP["mapping.py"]
MAP --> TR["transform.py"]
MAP --> SCH["schema.py"]
PIPE --> VAL["validate.py"]
CFG["config.py"] --> YAML["config.yaml"]
PIPE --> CFG
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/cli.py:10-26](file://src/restaurant_rec/phases/phase1/cli.py#L10-L26)
- [src/restaurant_rec/phases/phase1/pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [src/restaurant_rec/phases/phase1/ingest.py:10-21](file://src/restaurant_rec/phases/phase1/ingest.py#L10-L21)
- [src/restaurant_rec/phases/phase1/mapping.py:31-67](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L67)
- [src/restaurant_rec/phases/phase1/transform.py:36-190](file://src/restaurant_rec/phases/phase1/transform.py#L36-L190)
- [src/restaurant_rec/phases/phase1/validate.py:7-20](file://src/restaurant_rec/phases/phase1/validate.py#L7-L20)
- [src/restaurant_rec/config.py:40-66](file://src/restaurant_rec/config.py#L40-L66)
- [config.yaml:1-28](file://config.yaml#L1-L28)

**Section sources**
- [src/restaurant_rec/phases/phase1/mapping.py:1-28](file://src/restaurant_rec/phases/phase1/mapping.py#L1-L28)
- [src/restaurant_rec/phases/phase1/pipeline.py:14-19](file://src/restaurant_rec/phases/phase1/pipeline.py#L14-L19)

## Performance Considerations
- Mapping is row-wise and linear in the number of rows.
- Deduplication runs in O(n) with hashing and set lookups.
- Parsing uses compiled regular expressions for speed.
- Serialization to Parquet is batched via DataFrame construction.

Recommendations:
- Keep transformations vectorized where possible.
- Avoid repeated regex compilation by precompiling patterns.
- Use efficient data structures (sets) for deduplication.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Missing required columns: The loader raises an error listing missing columns; ensure the dataset split contains all required fields.
- Invalid ratings: Ratings outside [0, 5] or malformed strings are dropped; verify source rating format.
- Missing location: Records without city or locality are dropped; ensure address or listed_in(city) is populated.
- Duplicate IDs: The pipeline detects collisions and appends suffixes; verify stable ID inputs are consistent.
- Currency parsing errors: Ensure cost strings contain digits and optional commas; currency symbols are stripped automatically.

**Section sources**
- [src/restaurant_rec/phases/phase1/ingest.py:15-20](file://src/restaurant_rec/phases/phase1/ingest.py#L15-L20)
- [src/restaurant_rec/phases/phase1/validate.py:14-19](file://src/restaurant_rec/phases/phase1/validate.py#L14-L19)
- [src/restaurant_rec/phases/phase1/transform.py:119-133](file://src/restaurant_rec/phases/phase1/transform.py#L119-L133)
- [src/restaurant_rec/phases/phase1/transform.py:171-190](file://src/restaurant_rec/phases/phase1/transform.py#L171-L190)

## Conclusion
The Phase 1 column mapping system provides a robust, deterministic pipeline to convert raw rows into a canonical catalog. It emphasizes strong validation, normalization, and stable identity computation. The design cleanly separates concerns across modules, enabling straightforward extension to new datasets and maintaining high data quality.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Canonical Record Fields
- id: Deterministic hash derived from name, locality, city
- name: Collapsed and trimmed string
- city: Metro inferred from address or normalized listed_in(city)
- locality: Collapsed and trimmed string
- cuisines: Deduplicated list of cuisines
- rating: Float in [0, 5] when present
- cost_for_two: Numeric cost after stripping currency and commas
- votes: Non-negative integer
- address: Original address string
- raw_features: Concatenated features with length limits

**Section sources**
- [src/restaurant_rec/phases/phase1/schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)

### Example Mapping Behavior
- Address-based city inference takes precedence over listed_in(city).
- Cuisine parsing splits by comma or pipe, deduplicates, and strips whitespace.
- Rating parsing accepts “X/5” and plain “X” forms within bounds.
- Cost parsing removes currency symbols and commas, returning numeric values.
- Votes parsing enforces non-negative integers.

**Section sources**
- [tests/test_phase1.py:61-69](file://tests/test_phase1.py#L61-L69)
- [src/restaurant_rec/phases/phase1/transform.py:70-144](file://src/restaurant_rec/phases/phase1/transform.py#L70-L144)