# Preference Processing

<cite>
**Referenced Files in This Document**
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [config.py](file://src/restaurant_rec/config.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [models.py](file://src/restaurant_rec/phases/phase4/models.py)
- [test_phase2.py](file://tests/test_phase2.py)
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
This document explains the user preference processing system in Phase 2 of the restaurant recommendation pipeline. It focuses on the UserPreferences data model, normalization and validation mechanisms, and how user inputs are parsed, normalized, and validated. It covers locality normalization, cuisine tokenization, rating thresholds, and budget constraints. It also documents preference validation rules, default value handling, error conditions, and provides examples and troubleshooting guidance for common validation errors.

## Project Structure
The preference processing system spans several modules:
- Phase 2: UserPreferences model and filtering logic
- Phase 1: Shared normalization utilities used by Phase 2
- Phase 4: API endpoint that consumes UserPreferences and invokes filtering
- Config: Filter configuration controlling relaxation behavior
- Tests: Behavioral validation of preference parsing and filtering

```mermaid
graph TB
subgraph "Phase 1 (Normalization)"
T["transform.py<br/>collapse_spaces, parse_cuisine_list,<br/>normalize_city, normalize_locality"]
end
subgraph "Phase 2 (Preferences & Filtering)"
P["preferences.py<br/>UserPreferences"]
F["filter.py<br/>filter_restaurants, masks"]
end
subgraph "Phase 4 (API)"
R["routes/recommend.py<br/>POST /api/v1/recommend"]
M["models.py<br/>RecommendResponse, RecommendMeta"]
end
CFG["config.py<br/>FilterConfig"]
R --> P
R --> F
F --> P
F --> T
P --> T
R --> M
R --> CFG
```

**Diagram sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [transform.py:36-96](file://src/restaurant_rec/phases/phase1/transform.py#L36-L96)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [models.py:5-24](file://src/restaurant_rec/phases/phase4/models.py#L5-L24)
- [config.py:20-23](file://src/restaurant_rec/config.py#L20-L23)

**Section sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [transform.py:36-96](file://src/restaurant_rec/phases/phase1/transform.py#L36-L96)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [models.py:5-24](file://src/restaurant_rec/phases/phase4/models.py#L5-L24)
- [config.py:20-23](file://src/restaurant_rec/config.py#L20-L23)

## Core Components
- UserPreferences: Pydantic model representing user input with strict validation and normalization.
- filter_restaurants: Applies filters in order (locality → cuisine → rating → budget), with optional rating relaxation.
- Transform utilities: Space collapsing, cuisine parsing, and locality normalization used during preference parsing and filtering.
- FilterConfig: Controls shortlist size and whether rating relaxation is enabled.

Key behaviors:
- Locality normalization: Collapses whitespace and normalizes locality tokens for matching.
- Cuisine normalization: Parses strings into lists, collapses spaces, deduplicates, and enforces non-empty results.
- Rating threshold: Non-negative, up to 5; supports relaxation controlled by FilterConfig.
- Budget constraint: Strict upper bound on cost_for_two; rows with unknown cost_for_two are excluded.

**Section sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [transform.py:36-96](file://src/restaurant_rec/phases/phase1/transform.py#L36-L96)
- [config.py:20-23](file://src/restaurant_rec/config.py#L20-L23)

## Architecture Overview
End-to-end flow from API to filtered recommendations:

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "POST /api/v1/recommend"
participant Model as "UserPreferences"
participant Filter as "filter_restaurants"
participant Catalog as "Catalog DataFrame"
participant LLM as "Ranking (Phase 3)"
participant Resp as "RecommendResponse"
Client->>API : "JSON body with locality, budget_max_inr, cuisine, min_rating, extras"
API->>Model : "Parse and validate UserPreferences"
Model-->>API : "Validated preferences or error"
API->>Filter : "filter_restaurants(catalog, prefs, filter_config)"
Filter->>Catalog : "Apply locality mask"
Filter->>Catalog : "Apply cuisine mask"
Filter->>Catalog : "Apply rating mask (+relax if enabled)"
Filter->>Catalog : "Apply budget mask (strict)"
Filter-->>API : "FilterResult (shortlist, empty_reason, relax_applied)"
alt "Shortlist empty"
API-->>Resp : "Empty response with summary"
else "Shortlist not empty"
API->>LLM : "Rank shortlist"
LLM-->>API : "Ranked items"
API-->>Resp : "RecommendResponse with items"
end
```

**Diagram sources**
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)

## Detailed Component Analysis

### UserPreferences Data Model and Validation
UserPreferences defines the shape and validation rules for user input:
- locality: String with length bounds; normalized by collapsing spaces and rejecting empty results.
- budget_max_inr: Float strictly greater than zero and bounded above.
- cuisine: List of strings with minimum length; accepts either a string or list; normalized and validated.
- min_rating: Float bounded between 0 and 5.
- extras: Optional string with length limit; normalized similarly to locality/extras.

Validation mechanisms:
- Field validators enforce bounds and types.
- Pre-model validator ensures cuisine list is non-empty after normalization.
- Additional post-validation ensures at least one non-empty normalized cuisine remains.

Normalization highlights:
- collapse_spaces removes redundant whitespace and trims input.
- parse_cuisine_list splits strings on common delimiters and deduplicates tokens.
- normalize_locality preserves normalized locality for matching.

```mermaid
classDiagram
class UserPreferences {
+string locality
+float budget_max_inr
+string[] cuisine
+float min_rating
+string? extras
+strip_locality(v) string
+normalize_cuisine(v) string[]
+cuisine_not_empty() UserPreferences
+strip_extras(v) string?
}
class Transform {
+collapse_spaces(s) string
+parse_cuisine_list(raw) string[]
+normalize_locality(s) string?
}
UserPreferences --> Transform : "uses"
```

**Diagram sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [transform.py:36-96](file://src/restaurant_rec/phases/phase1/transform.py#L36-L96)

**Section sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [transform.py:36-96](file://src/restaurant_rec/phases/phase1/transform.py#L36-L96)

### Locality Matching and Normalization
During filtering, locality matching uses:
- collapse_spaces on user input to normalize whitespace.
- normalize_locality on catalog locality entries to produce canonical tokens.
- Case-insensitive set intersection to match user locality against catalog entries.

Edge cases handled:
- Null or NaN locality values are ignored.
- Empty or whitespace-only localities are treated as non-matching.

**Section sources**
- [filter.py:39-60](file://src/restaurant_rec/phases/phase2/filter.py#L39-L60)
- [transform.py:52-56](file://src/restaurant_rec/phases/phase1/transform.py#L52-L56)

### Cuisine Tokenization and Matching
Cuisine normalization and matching:
- normalize_cuisine handles string and list inputs:
  - String input is parsed into tokens using parse_cuisine_list; if empty, falls back to collapsing spaces and single-token list.
  - List input is converted to strings, collapsed, and non-empty tokens are retained.
- Matching uses case-insensitive containment checks; a user token matches if it equals, is contained in, or contains any catalog token.

Validation:
- Cuisine list must not be empty after normalization; otherwise, validation fails.

**Section sources**
- [preferences.py:29-57](file://src/restaurant_rec/phases/phase2/preferences.py#L29-L57)
- [filter.py:63-81](file://src/restaurant_rec/phases/phase2/filter.py#L63-L81)
- [transform.py:82-96](file://src/restaurant_rec/phases/phase1/transform.py#L82-L96)

### Rating Thresholds and Relaxation
Rating filtering:
- Strict mask requires ratings to be non-null and greater than or equal to min_rating.
- If FilterConfig enables min_rating_relax_enabled, the system attempts a relaxed threshold (min_rating − delta) and records whether relaxation was applied.

Behavioral guarantees:
- Deterministic ordering: same catalog and preferences yield the same shortlist.
- Shortlist capped by FilterConfig.max_shortlist_candidates.

**Section sources**
- [filter.py:84-91](file://src/restaurant_rec/phases/phase2/filter.py#L84-L91)
- [filter.py:127-131](file://src/restaurant_rec/phases/phase2/filter.py#L127-L131)
- [config.py:20-23](file://src/restaurant_rec/config.py#L20-L23)

### Budget Constraints
Budget filtering:
- Strict mask requires known cost_for_two and cost_for_two ≤ budget_max_inr.
- Rows with null cost_for_two are excluded from the budget stage.

Implications:
- Unknown budgets are not considered acceptable matches.
- Users specifying higher budgets increase candidate sets.

**Section sources**
- [filter.py:88-90](file://src/restaurant_rec/phases/phase2/filter.py#L88-L90)

### Preference Parsing Examples and Outcomes
Below are concrete examples derived from tests and behavior:

- String cuisine input:
  - Input: "Italian, Pizza"
  - Outcome: Normalized to ["Italian", "Pizza"] tokens.
  - Validation: Passes if tokens are non-empty after normalization.

- Single-item list:
  - Input: ["Italian"]
  - Outcome: Normalized to ["Italian"].

- Mixed-case and whitespace:
  - Input: "  north  indian  "
  - Outcome: Normalized to ["North Indian"].

- Empty or invalid cuisine:
  - Input: "" or ["", "   "]
  - Outcome: Validation error due to empty tokens.

- Locality normalization:
  - Input: "  koramangala  "
  - Outcome: Normalized to "Koramangala".

- Rating relaxation:
  - Input: min_rating=4.5 with relaxation enabled and delta=0.5
  - Outcome: If no matches at 4.5, tries 4.0; marks relax_applied=True.

- Budget exclusion of unknown cost_for_two:
  - Input: budget_max_inr=10000 where cost_for_two is null
  - Outcome: Excluded from budget stage.

These examples are grounded in test coverage and filtering behavior.

**Section sources**
- [test_phase2.py:62-81](file://tests/test_phase2.py#L62-L81)
- [test_phase2.py:183-202](file://tests/test_phase2.py#L183-L202)
- [test_phase2.py:136-148](file://tests/test_phase2.py#L136-L148)
- [filter.py:88-90](file://src/restaurant_rec/phases/phase2/filter.py#L88-L90)

## Dependency Analysis
Key dependencies and relationships:
- UserPreferences depends on transform utilities for normalization.
- filter_restaurants depends on UserPreferences and transform utilities for matching and masking.
- API route depends on UserPreferences and FilterConfig to drive filtering and produce responses.

```mermaid
graph LR
P["preferences.py: UserPreferences"] --> T["transform.py"]
F["filter.py: filter_restaurants"] --> P
F --> T
R["routes/recommend.py"] --> P
R --> F
R --> C["config.py: FilterConfig"]
R --> M["models.py: RecommendResponse"]
```

**Diagram sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [transform.py:36-96](file://src/restaurant_rec/phases/phase1/transform.py#L36-L96)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [models.py:5-24](file://src/restaurant_rec/phases/phase4/models.py#L5-L24)
- [config.py:20-23](file://src/restaurant_rec/config.py#L20-L23)

**Section sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [transform.py:36-96](file://src/restaurant_rec/phases/phase1/transform.py#L36-L96)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [models.py:5-24](file://src/restaurant_rec/phases/phase4/models.py#L5-L24)
- [config.py:20-23](file://src/restaurant_rec/config.py#L20-L23)

## Performance Considerations
- Locality matching uses set intersection on normalized tokens; keep user locality concise to reduce overhead.
- Cuisine normalization deduplicates tokens; avoid extremely long or redundant inputs to minimize processing.
- Rating relaxation adds an extra filtering pass; enable only when necessary to avoid extra computation.
- Budget filtering excludes null cost_for_two rows early; ensure catalog quality to reduce downstream work.

## Troubleshooting Guide
Common validation errors and resolutions:
- Locality empty or only whitespace:
  - Symptom: Validation error indicating locality cannot be empty.
  - Resolution: Provide a non-empty locality string; avoid leading/trailing spaces.

- Cuisine missing or empty:
  - Symptom: Validation error stating cuisine is required or must contain at least one non-empty value.
  - Resolution: Provide cuisine as a non-empty string or list; ensure tokens are not blank.

- Cuisine type mismatch:
  - Symptom: TypeError indicating cuisine must be a string or list of strings.
  - Resolution: Use a single string or a list of strings; avoid numeric or mixed-type inputs.

- Budget out of range:
  - Symptom: Validation error for budget_max_inr bounds.
  - Resolution: Ensure budget is greater than 0 and within the allowed upper bound.

- Rating out of range:
  - Symptom: Validation error for min_rating bounds.
  - Resolution: Ensure rating is between 0 and 5.

- No matches scenarios:
  - Symptoms: Empty shortlist with reasons such as NO_LOCALITY_MATCH, NO_CUISINE_MATCH, NO_RATING_MATCH, NO_BUDGET_MATCH.
  - Resolutions:
    - Adjust locality to an existing area.
    - Broaden cuisine selection or use aliases recognized by parse_cuisine_list.
    - Lower min_rating or enable rating relaxation via FilterConfig.
    - Increase budget_max_inr to include restaurants with known costs.

- Unknown budget exclusion:
  - Symptom: Restaurant excluded due to null cost_for_two.
  - Resolution: Choose restaurants with known cost_for_two or adjust budget expectations.

**Section sources**
- [preferences.py:15-66](file://src/restaurant_rec/phases/phase2/preferences.py#L15-L66)
- [filter.py:109-147](file://src/restaurant_rec/phases/phase2/filter.py#L109-L147)
- [config.py:20-23](file://src/restaurant_rec/config.py#L20-L23)
- [test_phase2.py:83-148](file://tests/test_phase2.py#L83-L148)

## Conclusion
The Phase 2 preference processing system provides robust validation and normalization for user inputs, ensuring reliable filtering against the catalog. By enforcing strict bounds, normalizing inputs consistently, and offering optional rating relaxation, it balances precision with flexibility. Following the validation rules and troubleshooting guidance helps users achieve meaningful recommendations efficiently.