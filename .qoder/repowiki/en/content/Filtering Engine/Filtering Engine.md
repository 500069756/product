# Filtering Engine

<cite>
**Referenced Files in This Document**
- [filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [catalog_loader.py](file://src/restaurant_rec/phases/phase2/catalog_loader.py)
- [config.py](file://src/restaurant_rec/config.py)
- [transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [mapping.py](file://src/restaurant_rec/phases/phase1/mapping.py)
- [schema.py](file://src/restaurant_rec/phases/phase1/schema.py)
- [pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [test_phase2.py](file://tests/test_phase2.py)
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
This document describes the filtering engine for Phase 2 of the restaurant recommendation system. It explains the deterministic filtering algorithm that processes user preferences against the canonical restaurant catalog, including location-based filtering, cuisine matching, budget enforcement, and rating-based sorting. It also documents the catalog loader, data access patterns, and how Phase 2 integrates with the data pipeline and Phase 3 LLM ranking. Practical examples are drawn from the test suite to illustrate filter rule behavior and shortlist generation.

## Project Structure
The filtering engine lives under Phase 2 and interacts with Phase 1 (ingestion and schema), Phase 3 (ranking), and Phase 4 (API). The key files are:
- Phase 2: preferences, filter, catalog loader
- Phase 1: schema, mapping, transform, pipeline
- Phase 3: ranking with LLM
- Phase 4: API route that orchestrates Phase 2 and Phase 3

```mermaid
graph TB
subgraph "Phase 1 (Ingestion)"
P1_Pipeline["pipeline.py"]
P1_Mapping["mapping.py"]
P1_Transform["transform.py"]
P1_Schema["schema.py"]
end
subgraph "Phase 2 (Filtering)"
P2_Catalog["catalog_loader.py"]
P2_Filter["filter.py"]
P2_Prefs["preferences.py"]
P2_Config["config.py"]
end
subgraph "Phase 3 (Ranking)"
P3_Rank["rank.py"]
end
subgraph "Phase 4 (API)"
P4_Recommend["routes/recommend.py"]
end
P1_Pipeline --> P1_Mapping --> P1_Transform --> P1_Schema
P1_Schema --> P2_Catalog
P2_Catalog --> P2_Filter
P2_Prefs --> P2_Filter
P2_Config --> P2_Filter
P2_Filter --> P3_Rank
P3_Rank --> P4_Recommend
```

**Diagram sources**
- [pipeline.py:1-124](file://src/restaurant_rec/phases/phase1/pipeline.py#L1-L124)
- [mapping.py:1-68](file://src/restaurant_rec/phases/phase1/mapping.py#L1-L68)
- [transform.py:1-190](file://src/restaurant_rec/phases/phase1/transform.py#L1-L190)
- [schema.py:1-36](file://src/restaurant_rec/phases/phase1/schema.py#L1-L36)
- [catalog_loader.py:1-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L1-L35)
- [filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [preferences.py:1-66](file://src/restaurant_rec/phases/phase2/preferences.py#L1-L66)
- [config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [rank.py:1-67](file://src/restaurant_rec/phases/phase3/rank.py#L1-L67)
- [recommend.py:1-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L1-L125)

**Section sources**
- [README.md:32-47](file://README.md#L32-L47)

## Core Components
- Catalog loader: Loads the canonical Parquet catalog and validates required columns.
- Preferences model: Validates and normalizes user input (location, cuisines, budget, rating threshold).
- Filter engine: Applies deterministic filters (location → cuisine → rating → budget) and sorts candidates.
- Ranking: Uses LLM to refine ordering and produce final recommendations.
- API route: Orchestrates Phase 2 and Phase 3, handles fallbacks and error messaging.

Key responsibilities:
- Deterministic filtering ensures same inputs yield same outputs.
- Strict budget enforcement excludes unknown costs.
- Rating relaxation is configurable and tracked.
- Shortlist is capped and sorted by rating and votes.

**Section sources**
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)

## Architecture Overview
The filtering engine is a deterministic pipeline that transforms a canonical catalog and user preferences into a ranked shortlist. It integrates with the ingestion pipeline and the LLM ranking phase.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "API Route"
participant Filter as "Filter Engine"
participant Catalog as "Catalog Loader"
participant LLM as "Ranking (LLM)"
Client->>API : POST /api/v1/recommend
API->>Catalog : load_catalog(processed_catalog)
Catalog-->>API : pd.DataFrame
API->>Filter : filter_restaurants(catalog, prefs, filter_cfg)
Filter-->>API : FilterResult(shortlist, empty_reason, relax_applied)
alt shortlist empty
API-->>Client : 200 with empty_reason and message
else shortlist not empty
API->>LLM : rank_shortlist_with_groq(shortlist, prefs, llm_cfg)
LLM-->>API : LlmRecommendationResponse
API-->>Client : 200 with recommendations and metadata
end
```

**Diagram sources**
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)

## Detailed Component Analysis

### Preferences Model
The preferences model validates and normalizes user input:
- Location normalization trims whitespace and collapses multiple spaces.
- Cuisine normalization accepts a string or list, parsing comma/slash/pipe-delimited strings and collapsing spaces.
- Budget and rating bounds are enforced.
- Extras are trimmed similarly.

Behavioral highlights:
- Empty or invalid cuisines raise errors.
- Location must be non-empty after trimming.
- Extras are optional and normalized.

**Section sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [transform.py:36-96](file://src/restaurant_rec/phases/phase1/transform.py#L36-L96)

### Catalog Loader
The catalog loader reads a canonical Parquet file and enforces required columns:
- Required columns: id, name, city, locality, cuisines, rating, cost_for_two, votes.
- Raises FileNotFoundError if the path does not exist.
- Raises ValueError if any required column is missing.

Data access pattern:
- Reads Parquet via pandas.
- Validates schema before returning.

**Section sources**
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)

### Filter Engine
The filter engine applies deterministic rules in order:
1. Location matching
   - User location is normalized and collapsed.
   - Catalog locality is normalized and collapsed.
   - Matching uses casefolded sets; early exit if no matches.
2. Cuisine matching
   - Cuisines are parsed from lists or strings.
   - Matching allows exact equality or substring containment.
   - Early exit if no matches.
3. Rating filter
   - Strict mask requires known ratings ≥ threshold.
   - If disabled by config, attempts relaxation by subtracting a delta.
4. Budget filter
   - Strict mask requires known cost_for_two ≤ budget.
   - Rows with null cost_for_two are excluded.
5. Sorting and capping
   - Sort by rating desc, then votes desc (nulls last).
   - Cap to configured max candidates.

Outputs:
- FilterResult with shortlist, empty_reason, and relax_applied flag.

```mermaid
flowchart TD
Start(["Start filter_restaurants"]) --> LocKeys["Normalize user location<br/>and build keys"]
LocKeys --> LocMask["Build locality mask"]
LocMask --> AfterLoc{"Any matches?"}
AfterLoc --> |No| NoLoc["Return NO_LOCALITY_MATCH"]
AfterLoc --> |Yes| CuisineMask["Build cuisine mask"]
CuisineMask --> AfterCuisine{"Any matches?"}
AfterCuisine --> |No| NoCuisine["Return NO_CUISINE_MATCH"]
AfterCuisine --> RatingMask["Build rating mask (strict)"]
RatingMask --> AfterRating{"Any matches?"}
AfterRating --> |Yes| BudgetMask["Build budget mask (strict)"]
AfterRating --> |No| RelaxCheck{"Relax enabled?"}
RelaxCheck --> |Yes| RelaxRating["Lower min_rating by delta"] --> RatingMask
RelaxCheck --> |No| NoRating["Return NO_RATING_MATCH"]
BudgetMask --> AfterBudget{"Any matches?"}
AfterBudget --> |No| NoBudget["Return NO_BUDGET_MATCH"]
AfterBudget --> SortCap["Sort by rating, votes<br/>Cap to max candidates"]
SortCap --> Done(["Return FilterResult"])
```

**Diagram sources**
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)

**Section sources**
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)

### Data Pipeline and Schema
The ingestion pipeline produces the canonical catalog consumed by Phase 2:
- Loads dataset, converts to DataFrame, maps to canonical records, validates, deduplicates IDs, writes Parquet and manifest.
- Mapping layer normalizes city/locality, parses cuisines, ratings, cost, votes, and builds stable IDs.
- Transform utilities collapse spaces, normalize localities, parse cuisines, ratings, and costs.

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
}
class Mapping {
+raw_row_to_record(raw) RestaurantRecord
}
class Transform {
+collapse_spaces(s) string
+normalize_locality(s) string|None
+parse_cuisine_list(raw) string[]
+parse_rating(raw) float|None
+parse_cost_inr(raw) float|None
+parse_votes(raw) int|None
+resolve_city(listed_city, address) string|None
}
Mapping --> RestaurantRecord : "creates"
Mapping --> Transform : "uses"
```

**Diagram sources**
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [transform.py:36-144](file://src/restaurant_rec/phases/phase1/transform.py#L36-L144)

**Section sources**
- [pipeline.py:32-107](file://src/restaurant_rec/phases/phase1/pipeline.py#L32-L107)
- [mapping.py:31-68](file://src/restaurant_rec/phases/phase1/mapping.py#L31-L68)
- [transform.py:36-144](file://src/restaurant_rec/phases/phase1/transform.py#L36-L144)
- [schema.py:8-36](file://src/restaurant_rec/phases/phase1/schema.py#L8-L36)

### LLM Ranking Integration
After filtering, Phase 3 ranks the shortlist using an LLM:
- Builds a compact prompt payload with user preferences and restaurant attributes.
- Calls the LLM client and parses the structured JSON response.
- Merges results back with the catalog to produce final recommendations.

Fallback behavior:
- If LLM calls fail, the API returns a sorted shortlist directly.

**Section sources**
- [rank.py:20-67](file://src/restaurant_rec/phases/phase3/rank.py#L20-L67)
- [recommend.py:49-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L49-L93)

## Dependency Analysis
- Phase 2 depends on:
  - Phase 1 schema and transform utilities for normalization and parsing.
  - Config for filter behavior (relaxation, cap).
- Phase 3 depends on:
  - Phase 2 preferences and shortlist.
  - LLM configuration and client.
- Phase 4 depends on:
  - Phase 2 filter results and Phase 3 rankings.
  - Provides user-facing API and error handling.

```mermaid
graph LR
P1_Schema["schema.py"] --> P2_Filter["filter.py"]
P1_Transform["transform.py"] --> P2_Filter
P2_Config["config.py"] --> P2_Filter
P2_Filter --> P3_Rank["rank.py"]
P2_Prefs["preferences.py"] --> P2_Filter
P2_Catalog["catalog_loader.py"] --> P2_Filter
P2_Filter --> P4_Recommend["routes/recommend.py"]
P3_Rank --> P4_Recommend
```

**Diagram sources**
- [filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [preferences.py:1-66](file://src/restaurant_rec/phases/phase2/preferences.py#L1-L66)
- [catalog_loader.py:1-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L1-L35)
- [config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [transform.py:1-190](file://src/restaurant_rec/phases/phase1/transform.py#L1-L190)
- [schema.py:1-36](file://src/restaurant_rec/phases/phase1/schema.py#L1-L36)
- [rank.py:1-67](file://src/restaurant_rec/phases/phase3/rank.py#L1-L67)
- [recommend.py:1-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L1-L125)

**Section sources**
- [filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [preferences.py:1-66](file://src/restaurant_rec/phases/phase2/preferences.py#L1-L66)
- [catalog_loader.py:1-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L1-L35)
- [config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [transform.py:1-190](file://src/restaurant_rec/phases/phase1/transform.py#L1-L190)
- [schema.py:1-36](file://src/restaurant_rec/phases/phase1/schema.py#L1-L36)
- [rank.py:1-67](file://src/restaurant_rec/phases/phase3/rank.py#L1-L67)
- [recommend.py:1-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L1-L125)

## Performance Considerations
- Vectorized operations:
  - Masks are computed using pandas Series operations and apply/loc for filtering.
  - Sorting uses a single sort with multiple keys and null handling.
- Early exits:
  - The filter stops as soon as a stage yields no matches, minimizing downstream work.
- Memory footprint:
  - Intermediate masks and filtered subsets are used; keep max shortlist candidates reasonable.
- Cost-for-two strictness:
  - Unknown costs are excluded, preventing unnecessary LLM calls for Phase 3.
- Recommendations:
  - Cap shortlist early to reduce LLM payload size and latency.
  - Use stable IDs to avoid repeated lookups.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common scenarios and diagnostics:
- No locality match:
  - Verify location normalization and alias mapping.
  - Check that the catalog locality values are normalized consistently.
- No cuisine match:
  - Confirm cuisine parsing and normalization.
  - Ensure user input is not empty and contains at least one token.
- No rating match:
  - Check rating thresholds and whether relaxation is enabled.
  - Validate that ratings are numeric and within bounds.
- No budget match:
  - Ensure budget_max_inr is set appropriately.
  - Remember that unknown cost_for_two values are excluded.
- Catalog loading failures:
  - Confirm file path and required columns.
  - Validate Parquet integrity and column types.

Debugging tips:
- Inspect intermediate masks and shapes during filtering.
- Log empty_reason and relax_applied to understand why a shortlist is empty.
- Validate preferences normalization and transformations.
- Use small test catalogs to reproduce issues quickly.

Concrete examples from tests:
- Location mismatch, cuisine mismatch, rating mismatch, budget mismatch, strict budget exclusion, success with sorting and capping, and rating relaxation behavior.

**Section sources**
- [test_phase2.py:83-214](file://tests/test_phase2.py#L83-L214)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)

## Conclusion
The Phase 2 filtering engine provides a deterministic, robust pipeline that transforms user preferences into a curated shortlist from the canonical catalog. Its design emphasizes strict enforcement of constraints, early exits, and deterministic sorting. Integration with the ingestion pipeline and LLM ranking completes the recommendation workflow, while the API route adds resilience via fallbacks and clear error messaging.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Filter Rules Reference
- Location: Casefolded locality keys from user input vs. normalized locality in catalog.
- Cuisine: Token-based matching allowing exact equality or substring containment.
- Rating: Strict mask with optional relaxation controlled by configuration.
- Budget: Strict mask requiring known cost_for_two ≤ budget.
- Sorting: By rating descending, then votes descending, with nulls last.
- Capping: Controlled by configuration to limit shortlist size.

**Section sources**
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)

### Data Access Patterns
- Catalog loading: Parquet read with required column validation.
- Filtering: Mask-based selection and early exits.
- Ranking: Prompt construction from shortlist and preferences, structured JSON parsing.

**Section sources**
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [rank.py:20-67](file://src/restaurant_rec/phases/phase3/rank.py#L20-L67)