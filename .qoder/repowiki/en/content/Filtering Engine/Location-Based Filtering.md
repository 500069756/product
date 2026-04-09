# Location-Based Filtering

<cite>
**Referenced Files in This Document**
- [filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [config.py](file://src/restaurant_rec/config.py)
- [schema.py](file://src/restaurant_rec/phases/phase1/schema.py)
- [catalog_loader.py](file://src/restaurant_rec/phases/phase2/catalog_loader.py)
- [test_phase2.py](file://tests/test_phase2.py)
- [test_phase1.py](file://tests/test_phase1.py)
- [columns.py](file://src/restaurant_rec/phases/phase1/columns.py)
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
This document explains the location-based filtering algorithm used in Phase 2 of the recommendation pipeline. It focuses on locality matching, normalization and space-collapsing transformations, key-generation helpers for matching, and the end-to-end filtering process. It also covers fuzzy matching for cuisines, strict budget filtering, sorting, and practical guidance for performance and debugging.

## Project Structure
The location-based filtering lives in the Phase 2 pipeline and relies on normalization utilities from Phase 1 and user preference parsing from Phase 2.

```mermaid
graph TB
subgraph "Phase 1 (Normalization)"
T["transform.py<br/>normalize_locality, normalize_city,<br/>collapse_spaces, parse_cuisine_list"]
end
subgraph "Phase 2 (Filtering)"
F["filter.py<br/>filter_restaurants,<br/>_user_locality_keys,<br/>_row_locality_keys,<br/>_matches_locality"]
P["preferences.py<br/>UserPreferences"]
CL["catalog_loader.py<br/>load_catalog"]
CFG["config.py<br/>FilterConfig"]
end
subgraph "Data Model"
S["schema.py<br/>RestaurantRecord"]
C["columns.py<br/>Column names"]
end
P --> F
CFG --> F
CL --> F
T --> F
S --> F
C --> F
```

**Diagram sources**
- [filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [transform.py:1-190](file://src/restaurant_rec/phases/phase1/transform.py#L1-L190)
- [preferences.py:1-66](file://src/restaurant_rec/phases/phase2/preferences.py#L1-L66)
- [config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [schema.py:1-36](file://src/restaurant_rec/phases/phase1/schema.py#L1-L36)
- [catalog_loader.py:1-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L1-L35)
- [columns.py:1-32](file://src/restaurant_rec/phases/phase1/columns.py#L1-L32)

**Section sources**
- [filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [transform.py:1-190](file://src/restaurant_rec/phases/phase1/transform.py#L1-L190)
- [preferences.py:1-66](file://src/restaurant_rec/phases/phase2/preferences.py#L1-L66)
- [config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [schema.py:1-36](file://src/restaurant_rec/phases/phase1/schema.py#L1-L36)
- [catalog_loader.py:1-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L1-L35)
- [columns.py:1-32](file://src/restaurant_rec/phases/phase1/columns.py#L1-L32)

## Core Components
- Locality normalization and key generation:
  - User-side key generation: [_user_locality_keys:39-46](file://src/restaurant_rec/phases/phase2/filter.py#L39-L46)
  - Catalog-side key extraction: [_row_locality_keys:49-56](file://src/restaurant_rec/phases/phase2/filter.py#L49-L56)
  - Locality matching: [_matches_locality:59-60](file://src/restaurant_rec/phases/phase2/filter.py#L59-L60)
- Normalization utilities:
  - Space collapsing: [collapse_spaces:36-37](file://src/restaurant_rec/phases/phase1/transform.py#L36-L37)
  - Locality normalization: [normalize_locality:52-56](file://src/restaurant_rec/phases/phase1/transform.py#L52-L56)
  - City normalization: [normalize_city:40-49](file://src/restaurant_rec/phases/phase1/transform.py#L40-L49)
- Cuisine matching:
  - Tokenization and fuzzy containment: [_cell_cuisines:63-68](file://src/restaurant_rec/phases/phase2/filter.py#L63-L68), [_matches_cuisine:71-81](file://src/restaurant_rec/phases/phase2/filter.py#L71-L81)
- Budget and rating filters:
  - Rating mask: [_rating_mask:84-85](file://src/restaurant_rec/phases/phase2/filter.py#L84-L85)
  - Budget mask: [_budget_mask:88-90](file://src/restaurant_rec/phases/phase2/filter.py#L88-L90)
- Main filter orchestration:
  - [filter_restaurants:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)

**Section sources**
- [filter.py:39-162](file://src/restaurant_rec/phases/phase2/filter.py#L39-L162)
- [transform.py:36-56](file://src/restaurant_rec/phases/phase1/transform.py#L36-L56)

## Architecture Overview
End-to-end flow from user preferences to filtered shortlist, with emphasis on locality normalization and matching.

```mermaid
sequenceDiagram
participant U as "UserPreferences"
participant FR as "filter_restaurants"
participant ULK as "_user_locality_keys"
participant CL as "Catalog (DataFrame)"
participant RLK as "_row_locality_keys"
participant MC as "_matches_cuisine"
participant RM as "_rating_mask"
participant BM as "_budget_mask"
U->>FR : "locality, cuisine, min_rating, budget_max_inr"
FR->>ULK : "user locality"
ULK-->>FR : "set of normalized keys (casefolded)"
FR->>CL : "apply _matches_locality(row) for each row"
CL-->>FR : "rows with locality match"
FR->>MC : "apply cuisine matching on rows"
MC-->>FR : "rows with cuisine match"
FR->>RM : "rating >= min_rating (strict)"
RM-->>FR : "rows with rating match"
FR->>BM : "cost_for_two <= budget_max_inr (strict)"
BM-->>FR : "rows with budget match"
FR-->>U : "shortlist top-N by rating,votes"
```

**Diagram sources**
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [filter.py:39-60](file://src/restaurant_rec/phases/phase2/filter.py#L39-L60)
- [filter.py:84-90](file://src/restaurant_rec/phases/phase2/filter.py#L84-L90)

## Detailed Component Analysis

### Locality Matching System
- Case-insensitive matching:
  - Keys are generated via casefold to enable case-insensitive comparison.
- Normalization and space collapsing:
  - User locality is collapsed and normalized before key generation.
  - Catalog locality is normalized and normalized keys are casefolded for matching.
- Key generation:
  - User keys: [_user_locality_keys:39-46](file://src/restaurant_rec/phases/phase2/filter.py#L39-L46)
  - Catalog keys: [_row_locality_keys:49-56](file://src/restaurant_rec/phases/phase2/filter.py#L49-L56)
- Matching:
  - Set intersection determines match: [_matches_locality:59-60](file://src/restaurant_rec/phases/phase2/filter.py#L59-L60)

```mermaid
flowchart TD
Start(["Start"]) --> CleanUser["Collapse spaces in user locality"]
CleanUser --> NormalizeUser["Normalize locality (no-op for now)"]
NormalizeUser --> MakeUserKeys["Add casefolded keys"]
MakeUserKeys --> CleanRow["Get row locality if present and non-empty"]
CleanRow --> NormalizeRow["Normalize locality (no-op for now)"]
NormalizeRow --> MakeRowKeys["Add casefolded keys"]
MakeRowKeys --> Intersect{"Intersection non-empty?"}
Intersect --> |Yes| Match["Locality match"]
Intersect --> |No| NoMatch["No locality match"]
Match --> End(["End"])
NoMatch --> End
```

**Diagram sources**
- [filter.py:39-60](file://src/restaurant_rec/phases/phase2/filter.py#L39-L60)
- [transform.py:36-56](file://src/restaurant_rec/phases/phase1/transform.py#L36-L56)

**Section sources**
- [filter.py:39-60](file://src/restaurant_rec/phases/phase2/filter.py#L39-L60)
- [transform.py:36-56](file://src/restaurant_rec/phases/phase1/transform.py#L36-L56)

### Normalization Functions
- collapse_spaces:
  - Removes redundant whitespace and trims edges.
  - Used in normalization and preference parsing.
- normalize_locality:
  - Collapses spaces and returns the value if non-empty.
  - Keeps original casing; matching is case-insensitive via casefold.
- normalize_city:
  - Maps aliases to a canonical metro name and title-cases the result.
  - Useful for city-level disambiguation in ingestion; locality matching here uses locality-specific normalization.

**Section sources**
- [transform.py:36-56](file://src/restaurant_rec/phases/phase1/transform.py#L36-L56)

### Key Generation Helpers
- _user_locality_keys:
  - Input: user locality string.
  - Steps: collapse spaces, casefold, normalize locality, union both forms, filter empty.
  - Output: set of casefolded keys.
- _row_locality_keys:
  - Input: a DataFrame row.
  - Steps: get locality, normalize, casefold, ensure non-empty.
  - Output: set of casefolded keys for that row.

```mermaid
flowchart TD
A["_user_locality_keys(user_locality)"] --> B["collapse_spaces(user_locality)"]
B --> C["casefold()"]
C --> D["normalize_locality(...)"]
D --> E{"Non-empty?"}
E --> |Yes| F["add normalized casefolded key"]
E --> |No| G["skip"]
F --> H["return non-empty keys"]
G --> H
subgraph "Row-side"
R1["_row_locality_keys(row)"] --> R2["get locality"]
R2 --> R3{"not null/empty?"}
R3 --> |Yes| R4["normalize_locality(...)"]
R4 --> R5{"non-empty?"}
R5 --> |Yes| R6["casefold()"]
R5 --> |No| R7["empty set"]
R6 --> R8["return set"]
end
```

**Diagram sources**
- [filter.py:39-56](file://src/restaurant_rec/phases/phase2/filter.py#L39-L56)
- [transform.py:52-56](file://src/restaurant_rec/phases/phase1/transform.py#L52-L56)

**Section sources**
- [filter.py:39-56](file://src/restaurant_rec/phases/phase2/filter.py#L39-L56)
- [transform.py:52-56](file://src/restaurant_rec/phases/phase1/transform.py#L52-L56)

### Cuisine Matching and Fuzzy Containment
- Tokenization:
  - Converts cuisines cell to a list of tokens, collapsing spaces and deduplicating case-insensitively.
- Fuzzy matching:
  - Case-insensitive equality or containment (substring inclusion) between user tokens and row tokens.
- Behavior:
  - If any user token matches any row token (equality or containment), the row passes cuisine filter.

```mermaid
flowchart TD
StartC(["Start"]) --> Tokens["Tokenize user cuisine list"]
Tokens --> RowC["Tokenize row cuisines"]
RowC --> LoopU{"For each user token"}
LoopU --> LoopR{"For each row token"}
LoopR --> Compare{"Equal or substring?"}
Compare --> |Yes| Pass["Pass cuisine filter"]
Compare --> |No| NextR["Next row token"]
NextR --> LoopR
Pass --> EndC(["End"])
LoopR --> |Done| NextU["Next user token"]
NextU --> LoopU
LoopU --> |Done| Fail["Fail cuisine filter"]
Fail --> EndC
```

**Diagram sources**
- [filter.py:63-81](file://src/restaurant_rec/phases/phase2/filter.py#L63-L81)
- [transform.py:82-96](file://src/restaurant_rec/phases/phase1/transform.py#L82-L96)

**Section sources**
- [filter.py:63-81](file://src/restaurant_rec/phases/phase2/filter.py#L63-L81)
- [transform.py:82-96](file://src/restaurant_rec/phases/phase1/transform.py#L82-L96)

### Budget and Rating Filters
- Rating:
  - Strict threshold: rows must have a non-null rating greater than or equal to the minimum.
  - Optional relaxation controlled by configuration.
- Budget:
  - Strict threshold: rows must have a non-null cost_for_two less than or equal to the budget cap.
  - Null cost_for_two rows are excluded from passing budget.

```mermaid
flowchart TD
RStart(["Rating filter"]) --> CheckNA["Is rating null?"]
CheckNA --> |Yes| DropR["Exclude row"]
CheckNA --> |No| CheckMin["rating >= min_rating?"]
CheckMin --> |Yes| KeepR["Keep row"]
CheckMin --> |No| DropR
KeepR --> REnd(["End"])
BStart(["Budget filter"]) --> CheckCostNA["Is cost_for_two null?"]
CheckCostNA --> |Yes| DropB["Exclude row"]
CheckCostNA --> |No| CheckBudget["cost_for_two <= budget_max?"]
CheckBudget --> |Yes| KeepB["Keep row"]
CheckBudget --> |No| DropB
KeepB --> BEnd(["End"])
```

**Diagram sources**
- [filter.py:84-90](file://src/restaurant_rec/phases/phase2/filter.py#L84-L90)

**Section sources**
- [filter.py:84-90](file://src/restaurant_rec/phases/phase2/filter.py#L84-L90)

### Sorting and Shortlisting
- Sort by rating (desc) and votes (desc), with nulls placed last.
- Cap to top N candidates based on configuration.

**Section sources**
- [filter.py:149-157](file://src/restaurant_rec/phases/phase2/filter.py#L149-L157)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)

## Dependency Analysis
- filter_restaurants depends on:
  - UserPreferences for normalized locality and cuisine tokens.
  - FilterConfig for thresholds and relaxation.
  - transform utilities for normalization and tokenization.
  - Catalog DataFrame with required columns.

```mermaid
graph LR
UP["UserPreferences"] --> FR["filter_restaurants"]
FC["FilterConfig"] --> FR
TR["transform.py"] --> FR
CL["catalog_loader.py"] --> FR
DF["DataFrame (catalog)"] --> FR
FR --> OUT["Shortlist"]
```

**Diagram sources**
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [transform.py:1-190](file://src/restaurant_rec/phases/phase1/transform.py#L1-L190)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)

**Section sources**
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [transform.py:1-190](file://src/restaurant_rec/phases/phase1/transform.py#L1-L190)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)

## Performance Considerations
- DataFrames and vectorized operations:
  - Locality matching uses apply with a per-row predicate; for very large catalogs, consider precomputing normalized keys once and storing them in a new column to avoid repeated normalization.
- Indexing:
  - If locality is frequently queried, consider adding a normalized locality index to accelerate filtering.
- Tokenization costs:
  - Cuisine tokenization is O(U × R) comparisons worst-case; consider indexing tokens or using approximate set operations for large vocabularies.
- Budget and rating masks:
  - These are vectorized and efficient; keep them as-is.
- Sorting:
  - Sorting by rating and votes is O(N log N); capped by max_shortlist_candidates to limit work.
- Memory:
  - Avoid materializing intermediate masks unnecessarily; chain conditions as done to minimize copies.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and debugging techniques for location matching:

- No locality match:
  - Verify user locality normalization and key generation.
  - Confirm catalog locality values are non-empty and normalized.
  - Check case-insensitive matching by inspecting casefolded keys.
  - See test coverage for no-match scenarios: [test_no_location_match:83-94](file://tests/test_phase2.py#L83-L94).
- Edge cases in location specification:
  - Extra spaces, mixed casing, or empty/null values are handled by collapse_spaces and normalization.
  - Ensure the locality column exists and is populated in the catalog.
  - See required columns: [load_catalog:7-18](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L7-L18).
- Fuzzy matching expectations:
  - Cuisine matching uses equality or containment; adjust user input to match token boundaries.
  - See tokenization and matching logic: [_cell_cuisines:63-68](file://src/restaurant_rec/phases/phase2/filter.py#L63-L68), [_matches_cuisine:71-81](file://src/restaurant_rec/phases/phase2/filter.py#L71-L81).
- Budget exclusions:
  - Rows with null cost_for_two are excluded by design; confirm budget_max is sufficient.
  - See strict budget mask: [_budget_mask:88-90](file://src/restaurant_rec/phases/phase2/filter.py#L88-L90).
- Rating relaxation:
  - Enable and tune min_rating_relax if needed; see configuration: [FilterConfig:20-24](file://src/restaurant_rec/config.py#L20-L24).
- Validation and loading:
  - Catalog must include required columns; otherwise, loading fails early.
  - See validation: [load_catalog:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35).
- Preference parsing:
  - Locality and cuisine are normalized during preference construction.
  - See validators: [UserPreferences:21-57](file://src/restaurant_rec/phases/phase2/preferences.py#L21-L57).

**Section sources**
- [test_phase2.py:83-94](file://tests/test_phase2.py#L83-L94)
- [catalog_loader.py:7-18](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L7-L18)
- [filter.py:63-81](file://src/restaurant_rec/phases/phase2/filter.py#L63-L81)
- [filter.py:88-90](file://src/restaurant_rec/phases/phase2/filter.py#L88-L90)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [preferences.py:21-57](file://src/restaurant_rec/phases/phase2/preferences.py#L21-L57)

## Conclusion
The locality filtering pipeline leverages robust normalization and space-collapsing to produce case-insensitive, deterministic keys for matching. The design separates user-side and catalog-side key generation, enabling precise locality filtering before applying cuisine, rating, and budget constraints. While the current implementation is deterministic and strict, optional rating relaxation and configurable shortlisting support practical tuning. For large catalogs, pre-normalization and indexing can improve performance, and the included tests provide reliable baselines for validating behavior.