# Cuisine Matching Algorithm

<cite>
**Referenced Files in This Document**
- [filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [config.py](file://src/restaurant_rec/config.py)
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

## Introduction
This document explains the cuisine matching algorithm that processes user cuisine preferences against restaurant offerings. It focuses on the `_matches_cuisine` function, detailing how case-insensitive matching, substring matching, and partial word matching are implemented. It also documents the cuisine tokenization process from user input and restaurant cuisine lists, provides examples of matching scenarios, and offers performance optimization guidance for large datasets along with strategies for handling ambiguous cuisine names.

## Project Structure
The cuisine matching logic resides in the phase 2 filtering pipeline:
- User preferences normalization and tokenization occur in the preferences module.
- The core matching function and filtering pipeline live in the filter module.
- Tokenization utilities and normalization helpers are provided by the transform module.
- Configuration for filter behavior is defined in the config module.
- Tests demonstrate expected behavior and edge cases.

```mermaid
graph TB
subgraph "Phase 2 Filtering"
P["preferences.py<br/>UserPreferences normalization"]
F["filter.py<br/>_matches_cuisine + filter_restaurants"]
end
subgraph "Phase 1 Utilities"
T["transform.py<br/>parse_cuisine_list + collapse_spaces"]
end
subgraph "Config"
C["config.py<br/>FilterConfig"]
end
subgraph "Tests"
TP["test_phase2.py<br/>Matching scenarios"]
end
P --> F
T --> P
T --> F
C --> F
TP --> F
```

**Diagram sources**
- [filter.py:71-81](file://src/restaurant_rec/phases/phase2/filter.py#L71-L81)
- [preferences.py:29-51](file://src/restaurant_rec/phases/phase2/preferences.py#L29-L51)
- [transform.py:82-96](file://src/restaurant_rec/phases/phase1/transform.py#L82-L96)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [test_phase2.py:62-108](file://tests/test_phase2.py#L62-L108)

**Section sources**
- [README.md:37-47](file://README.md#L37-L47)

## Core Components
- UserPreferences normalization: Converts user-provided cuisine input (string or list) into a normalized list of tokens using tokenization utilities.
- Cuisine tokenization: Splits and cleans user input and restaurant cuisine lists using whitespace collapsing and delimiter splitting.
- Matching engine: Implements case-insensitive matching with equality, substring containment, and reverse substring containment.
- Filtering pipeline: Applies locality, cuisine, rating, and budget filters deterministically, then sorts and caps the shortlist.

Key implementation references:
- UserPreferences.normalize_cuisine validator and collapse_spaces usage.
- parse_cuisine_list for splitting and deduplicating restaurant cuisines.
- _matches_cuisine for case-insensitive matching with equality, substring, and reverse substring checks.
- filter_restaurants orchestrating the pipeline and applying masks.

**Section sources**
- [preferences.py:29-51](file://src/restaurant_rec/phases/phase2/preferences.py#L29-L51)
- [transform.py:82-96](file://src/restaurant_rec/phases/phase1/transform.py#L82-L96)
- [filter.py:71-81](file://src/restaurant_rec/phases/phase2/filter.py#L71-L81)
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)

## Architecture Overview
The cuisine matching algorithm is part of a deterministic filtering pipeline that:
1. Normalizes user preferences (including cuisine tokens).
2. Normalizes restaurant cuisines (splitting and deduplication).
3. Matches user tokens against restaurant cuisines using flexible string comparisons.
4. Applies subsequent filters (rating, budget) and sorts candidates.

```mermaid
sequenceDiagram
participant U as "User Preferences"
participant P as "preferences.py"
participant T as "transform.py"
participant F as "filter.py"
U->>P : "cuisine input (string or list)"
P->>T : "collapse_spaces + parse_cuisine_list"
T-->>P : "normalized user tokens"
P-->>F : "UserPreferences.cuisine tokens"
F->>F : "_cell_cuisines(row.cuisines)"
F->>F : "_matches_cuisine(user_tokens, row_cuisines)"
F-->>U : "filtered shortlist"
```

**Diagram sources**
- [preferences.py:29-51](file://src/restaurant_rec/phases/phase2/preferences.py#L29-L51)
- [transform.py:82-96](file://src/restaurant_rec/phases/phase1/transform.py#L82-L96)
- [filter.py:63-81](file://src/restaurant_rec/phases/phase2/filter.py#L63-L81)

## Detailed Component Analysis

### _matches_cuisine Implementation
The core matching function performs:
- Extracts and normalizes restaurant cuisines from either a list or a delimited string.
- Converts both user tokens and restaurant cuisines to lowercase for case-insensitive comparison.
- Checks for exact equality, substring containment (user token in restaurant cuisine), and reverse substring containment (restaurant cuisine in user token).
- Returns true upon the first successful match.

```mermaid
flowchart TD
Start(["_matches_cuisine(row, user_tokens)"]) --> GetCuisines["_cell_cuisines(row.cuisines)"]
GetCuisines --> HasTokens{"user_tokens empty?"}
HasTokens --> |Yes| ReturnFalse["Return False"]
HasTokens --> |No| Lower["Lowercase user tokens and row cuisines"]
Lower --> LoopUT["For each user token u"]
LoopUT --> LoopRC["For each row cuisine rc"]
LoopRC --> CompareEq{"u == rc?"}
CompareEq --> |Yes| ReturnTrue["Return True"]
CompareEq --> |No| CompareInU{"u in rc?"}
CompareInU --> |Yes| ReturnTrue
CompareInU --> |No| CompareInR{"rc in u?"}
CompareInR --> |Yes| ReturnTrue
CompareInR --> |No| NextRC["Next rc"]
NextRC --> LoopRC
LoopRC --> DoneUT["Next user token"]
DoneUT --> LoopUT
LoopUT --> NoMatch["No matches found"]
NoMatch --> ReturnFalse
```

**Diagram sources**
- [filter.py:71-81](file://src/restaurant_rec/phases/phase2/filter.py#L71-L81)
- [filter.py:63-68](file://src/restaurant_rec/phases/phase2/filter.py#L63-L68)

**Section sources**
- [filter.py:71-81](file://src/restaurant_rec/phases/phase2/filter.py#L71-L81)

### Cuisine Tokenization Process
- User input normalization:
  - String input is parsed into tokens using parse_cuisine_list, then collapsed and deduplicated.
  - List input is validated and normalized by collapsing spaces and filtering empty entries.
- Restaurant cuisine normalization:
  - If cuisines is a list, it is filtered to non-null, non-empty strings.
  - If cuisines is a string, it is split by delimiters (comma, pipe, slash), collapsed, deduplicated, and lowercased for matching.

```mermaid
flowchart TD
A["User Input (string or list)"] --> B["collapse_spaces"]
B --> C{"Is string?"}
C --> |Yes| D["parse_cuisine_list"]
C --> |No| E["Filter non-empty strings"]
D --> F["Normalize tokens"]
E --> F
F --> G["User Tokens"]
R["Row.cuisines (list or string)"] --> H{"Is list?"}
H --> |Yes| I["Filter non-null, non-empty strings"]
H --> |No| J["parse_cuisine_list"]
I --> K["Normalize cuisines"]
J --> K
K --> L["Row Cuisines"]
```

**Diagram sources**
- [preferences.py:29-51](file://src/restaurant_rec/phases/phase2/preferences.py#L29-L51)
- [transform.py:82-96](file://src/restaurant_rec/phases/phase1/transform.py#L82-L96)
- [filter.py:63-68](file://src/restaurant_rec/phases/phase2/filter.py#L63-L68)

**Section sources**
- [preferences.py:29-51](file://src/restaurant_rec/phases/phase2/preferences.py#L29-L51)
- [transform.py:82-96](file://src/restaurant_rec/phases/phase1/transform.py#L82-L96)
- [filter.py:63-68](file://src/restaurant_rec/phases/phase2/filter.py#L63-L68)

### Matching Scenarios and Examples
The tests illustrate several matching scenarios:
- Exact matches: A user preference token exactly equals a restaurant cuisine token.
- Partial matches: A user preference token is a substring of a restaurant cuisine token.
- Reverse partial matches: A restaurant cuisine token is a substring of a user preference token.
- Multi-token preferences: Multiple tokens are matched against restaurant cuisines.
- Delimited cuisines: Restaurant cuisines are split by commas, pipes, or slashes.

Example references:
- String-to-list normalization and multi-cuisine parsing.
- No-cuisine-match scenario when no tokens match.
- Locality and rating/budget filtering behavior.

**Section sources**
- [test_phase2.py:62-108](file://tests/test_phase2.py#L62-L108)
- [test_phase2.py:150-166](file://tests/test_phase2.py#L150-L166)

### Algorithmic Complexity
- Tokenization:
  - parse_cuisine_list splits by delimiters and deduplicates using a set; time complexity proportional to total characters in input plus number of tokens.
  - collapse_spaces runs in O(n) for string length n.
- Matching:
  - _matches_cuisine iterates over user tokens and restaurant cuisines, performing constant-time case-folding and substring checks.
  - Worst-case complexity is O(U × R) where U is the number of user tokens and R is the number of restaurant cuisines per row.
- Pipeline:
  - filter_restaurants applies masks and sorting; dominated by pandas operations and the matching step.

**Section sources**
- [transform.py:82-96](file://src/restaurant_rec/phases/phase1/transform.py#L82-L96)
- [filter.py:71-81](file://src/restaurant_rec/phases/phase2/filter.py#L71-L81)
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)

## Dependency Analysis
The cuisine matching pipeline depends on:
- preferences.py for user input normalization and tokenization.
- transform.py for parsing and cleaning cuisines.
- filter.py for the matching function and filtering pipeline.
- config.py for filter behavior configuration.

```mermaid
graph LR
Pref["preferences.py"] --> Match["_matches_cuisine (filter.py)"]
Trans["transform.py"] --> Pref
Trans --> Match
Conf["config.py"] --> Filter["filter_restaurants (filter.py)"]
Test["test_phase2.py"] --> Filter
```

**Diagram sources**
- [preferences.py:29-51](file://src/restaurant_rec/phases/phase2/preferences.py#L29-L51)
- [transform.py:82-96](file://src/restaurant_rec/phases/phase1/transform.py#L82-L96)
- [filter.py:71-81](file://src/restaurant_rec/phases/phase2/filter.py#L71-L81)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [test_phase2.py:62-108](file://tests/test_phase2.py#L62-L108)

**Section sources**
- [preferences.py:29-51](file://src/restaurant_rec/phases/phase2/preferences.py#L29-L51)
- [transform.py:82-96](file://src/restaurant_rec/phases/phase1/transform.py#L82-L96)
- [filter.py:71-81](file://src/restaurant_rec/phases/phase2/filter.py#L71-L81)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [test_phase2.py:62-108](file://tests/test_phase2.py#L62-L108)

## Performance Considerations
- Reduce redundant computations:
  - Precompute lowercase versions of user tokens and restaurant cuisines once per row.
  - Cache normalized tokens if the same user preferences are reused frequently.
- Early exit:
  - Short-circuit matching when either user tokens or restaurant cuisines are empty.
- Efficient data structures:
  - Use sets for deduplication during tokenization.
  - Consider indexing or hashing strategies if scaling to very large catalogs.
- Vectorization:
  - Leverage pandas vectorized operations for mask creation and filtering.
- Configuration tuning:
  - Adjust FilterConfig.max_shortlist_candidates to limit downstream processing.
  - Enable min_rating_relax only when necessary to avoid extra filtering passes.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Empty cuisine matches:
  - Ensure user cuisine input is not empty and contains valid tokens after normalization.
  - Verify that restaurant cuisines are not null or empty strings.
- Ambiguous cuisine names:
  - Normalize inputs consistently using collapse_spaces and parse_cuisine_list.
  - Prefer explicit multi-token preferences (e.g., “North Indian” vs. “Indian”) to reduce false negatives.
- Case sensitivity:
  - Matching is case-insensitive by design; confirm that both user tokens and restaurant cuisines are lowercased before comparison.
- Delimiter handling:
  - Restaurant cuisines are split by commas, pipes, and slashes; ensure consistent formatting in the catalog.
- Performance bottlenecks:
  - Monitor the O(U × R) matching complexity; consider reducing U or pre-filtering candidates by locality or rating.

**Section sources**
- [filter.py:71-81](file://src/restaurant_rec/phases/phase2/filter.py#L71-L81)
- [transform.py:82-96](file://src/restaurant_rec/phases/phase1/transform.py#L82-L96)
- [test_phase2.py:62-108](file://tests/test_phase2.py#L62-L108)

## Conclusion
The cuisine matching algorithm combines robust tokenization with flexible case-insensitive matching to reliably connect user preferences with restaurant offerings. By normalizing inputs, deduplicating tokens, and applying substring and equality checks, it achieves practical accuracy across varied cuisines. For large-scale deployments, careful configuration and preprocessing can mitigate performance costs while maintaining deterministic behavior.