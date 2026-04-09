# Filter Result Management

<cite>
**Referenced Files in This Document**
- [filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [config.py](file://src/restaurant_rec/config.py)
- [transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [test_phase2.py](file://tests/test_phase2.py)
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
This document explains the FilterResult data structure and the empty reason enumeration system used in Phase 2 of the restaurant recommendation pipeline. It covers the deterministic filtering process, shortlist generation, empty reason classification, and relaxation tracking. It also documents the FilterResult properties and utility methods, enumerates and interprets the EmptyReason values, and provides examples of different filtering outcomes, shortlist size calculations, and result interpretation. Finally, it outlines debugging techniques and optimization strategies for filter configurations.

## Project Structure
The filtering logic resides in the phase2 module alongside preferences and configuration. The filter algorithm transforms user preferences into a deterministic shortlist and records why a filter may have produced no results.

```mermaid
graph TB
subgraph "Phase 2"
F["filter.py<br/>FilterResult, EmptyReason, filter_restaurants()"]
P["preferences.py<br/>UserPreferences"]
C["config.py<br/>FilterConfig"]
T["transform.py<br/>normalize_locality(), parse_cuisine_list(), etc."]
end
F --> P
F --> C
F --> T
```

**Diagram sources**
- [filter.py:18-163](file://src/restaurant_rec/phases/phase2/filter.py#L18-L163)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [transform.py:36-96](file://src/restaurant_rec/phases/phase1/transform.py#L36-L96)

**Section sources**
- [filter.py:18-163](file://src/restaurant_rec/phases/phase2/filter.py#L18-L163)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [transform.py:36-96](file://src/restaurant_rec/phases/phase1/transform.py#L36-L96)

## Core Components
- FilterResult: A frozen dataclass representing the deterministic filtering output. It carries the shortlist DataFrame, the empty reason (if any), and a flag indicating whether a relaxation was applied.
- EmptyReason: An enumeration classifying why a filter produced no results.
- filter_restaurants(): The main filtering function that applies locality, cuisine, rating, and budget constraints in order, sorts by rating and votes, caps the shortlist size, and returns a FilterResult.

Key properties and behaviors:
- shortlist: The filtered and sorted subset of restaurants.
- shortlist_size: A property returning the number of rows in the shortlist.
- empty_reason: One of the EmptyReason values or None if successful.
- relax_applied: Boolean indicating whether a relaxation was applied during the rating step.

**Section sources**
- [filter.py:26-36](file://src/restaurant_rec/phases/phase2/filter.py#L26-L36)
- [filter.py:18-24](file://src/restaurant_rec/phases/phase2/filter.py#L18-L24)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)

## Architecture Overview
The filtering pipeline is deterministic and proceeds through four stages: locality, cuisine, rating, and budget. After each stage, if the intermediate result is empty, the function returns immediately with an appropriate empty reason. If not empty, the pipeline continues. After the budget stage, the remaining candidates are sorted by rating and votes, capped to a configured maximum, and returned as the shortlist.

```mermaid
sequenceDiagram
participant U as "UserPreferences"
participant CFG as "FilterConfig"
participant FR as "filter_restaurants()"
participant DF as "Catalog DataFrame"
participant OUT as "FilterResult"
U->>FR : "Provide locality, cuisine, min_rating, budget_max_inr"
CFG->>FR : "Provide max_shortlist_candidates, relax settings"
FR->>DF : "Apply locality mask"
DF-->>FR : "After locality"
alt "Empty after locality"
FR-->>OUT : "FilterResult(empty_reason=NO_LOCALITY_MATCH)"
else "Not empty"
FR->>DF : "Apply cuisine mask"
DF-->>FR : "After cuisine"
alt "Empty after cuisine"
FR-->>OUT : "FilterResult(empty_reason=NO_CUISINE_MATCH)"
else "Not empty"
FR->>DF : "Apply rating mask"
DF-->>FR : "After rating"
opt "Empty and relax enabled"
FR->>FR : "Lower min_rating by delta"
FR->>DF : "Retry rating mask"
DF-->>FR : "After relaxed rating"
end
alt "Empty after rating"
FR-->>OUT : "FilterResult(empty_reason=NO_RATING_MATCH, relax_applied)"
else "Not empty"
FR->>DF : "Apply budget mask"
DF-->>FR : "After budget"
alt "Empty after budget"
FR-->>OUT : "FilterResult(empty_reason=NO_BUDGET_MATCH, relax_applied)"
else "Not empty"
FR->>DF : "Sort by rating, votes"
FR->>DF : "Cap to max_shortlist_candidates"
FR-->>OUT : "FilterResult(shortlist, relax_applied=None)"
end
end
end
end
```

**Diagram sources**
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [preferences.py:15-19](file://src/restaurant_rec/phases/phase2/preferences.py#L15-L19)

## Detailed Component Analysis

### FilterResult and EmptyReason
- FilterResult is a frozen dataclass with:
  - shortlist: A pandas DataFrame containing the filtered and sorted candidates.
  - empty_reason: An EmptyReason value or None.
  - relax_applied: A boolean flag indicating whether a relaxation was applied during the rating step.
- EmptyReason enumerates:
  - NO_LOCALITY_MATCH: No locality matched after applying normalization and case-insensitive matching.
  - NO_CUISINE_MATCH: No cuisine matched after tokenization and partial/full substring matching.
  - NO_RATING_MATCH: No candidate met the minimum rating threshold; may be resolved by relaxation.
  - NO_BUDGET_MATCH: No candidate satisfied the budget constraint; strict policy excludes unknown cost_for_two.
  - NO_MATCHES: A fallback reason when no prior conditions were met and the result is empty.

Implications:
- Deterministic output: Same inputs produce the same shortlist.
- Debugging: The empty_reason indicates the first stage that eliminated all candidates.
- Relaxation: relax_applied signals whether the rating threshold was relaxed once.

**Section sources**
- [filter.py:26-36](file://src/restaurant_rec/phases/phase2/filter.py#L26-L36)
- [filter.py:18-24](file://src/restaurant_rec/phases/phase2/filter.py#L18-L24)

### Filtering Pipeline and Shortlist Generation
The filter_restaurants() function enforces a strict, deterministic order:
1. Locality: Normalize and case-fold user locality and catalog locality; match sets of tokens.
2. Cuisine: Tokenize cuisines from user input and catalog; match tokens with case-insensitive containment.
3. Rating: Apply strict minimum rating threshold; optionally relax once by a fixed delta if enabled.
4. Budget: Apply strict budget constraint; unknown cost_for_two rows are excluded.
5. Sorting and Capping: Sort by rating (desc) and votes (desc), then cap to max_shortlist_candidates.

Shortlist size calculation:
- shortlist_size is derived from the length of the shortlist DataFrame.
- The cap ensures predictable memory and downstream processing costs.

**Section sources**
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [filter.py:34-36](file://src/restaurant_rec/phases/phase2/filter.py#L34-L36)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)

### Empty Reason Classification
- NO_LOCALITY_MATCH: Triggered when the initial locality filter yields zero results.
- NO_CUISINE_MATCH: Triggered when the cuisine filter yields zero results.
- NO_RATING_MATCH: Triggered when the rating filter yields zero results; relax_applied may be True if relaxation occurred.
- NO_BUDGET_MATCH: Triggered when the budget filter yields zero results; strict policy excludes unknown cost_for_two.
- NO_MATCHES: A general fallback when none of the above apply; typically indicates a system-level issue.

Validation and tests demonstrate these classifications across scenarios.

**Section sources**
- [filter.py:110-147](file://src/restaurant_rec/phases/phase2/filter.py#L110-L147)
- [test_phase2.py:83-148](file://tests/test_phase2.py#L83-L148)

### Utility Methods and Helpers
- shortlist_size: Property returning the count of rows in the shortlist.
- Locality helpers:
  - _user_locality_keys(): Builds normalized, case-folded tokens from user locality.
  - _row_locality_keys(): Extracts normalized locality tokens from a catalog row.
  - _matches_locality(): Checks intersection of user and row locality tokens.
- Cuisine helpers:
  - _cell_cuisines(): Parses cuisines from a cell (string or list), normalizing and filtering empties.
  - _matches_cuisine(): Token-level containment or equality match between user and row cuisines.
- Rating and budget masks:
  - _rating_mask(): Boolean mask for known ratings meeting or exceeding the threshold.
  - _budget_mask(): Strict mask for known cost_for_two less than or equal to budget.
- Sorting and capping:
  - Sort by rating and votes (desc), then take the top N.

**Section sources**
- [filter.py:39-56](file://src/restaurant_rec/phases/phase2/filter.py#L39-L56)
- [filter.py:63-81](file://src/restaurant_rec/phases/phase2/filter.py#L63-L81)
- [filter.py:84-91](file://src/restaurant_rec/phases/phase2/filter.py#L84-L91)
- [filter.py:149-157](file://src/restaurant_rec/phases/phase2/filter.py#L149-L157)

### Examples of Different Filtering Outcomes
- No locality match:
  - Scenario: User in a city/locality with no catalog matches.
  - Outcome: FilterResult with empty_reason=NO_LOCALITY_MATCH and shortlist_size=0.
- No cuisine match:
  - Scenario: User cuisine preferences not found in any catalog record.
  - Outcome: FilterResult with empty_reason=NO_CUISINE_MATCH.
- No rating match:
  - Scenario: All candidates below the minimum rating threshold.
  - Outcome: FilterResult with empty_reason=NO_RATING_MATCH; relax_applied may be True if relaxation was applied.
- No budget match:
  - Scenario: All candidates exceed budget or have unknown cost_for_two.
  - Outcome: FilterResult with empty_reason=NO_BUDGET_MATCH.
- Success path:
  - Scenario: Candidates meet all thresholds.
  - Outcome: FilterResult with empty_reason=None, sorted shortlist, and shortlist_size equal to min(N, total candidates).

These examples are validated by unit tests.

**Section sources**
- [test_phase2.py:83-148](file://tests/test_phase2.py#L83-L148)
- [test_phase2.py:150-181](file://tests/test_phase2.py#L150-L181)
- [test_phase2.py:183-202](file://tests/test_phase2.py#L183-L202)

### Result Interpretation
- If empty_reason is None, interpret the shortlist as the final recommendation set.
- If empty_reason is set, inspect the reason to guide user feedback or configuration adjustments.
- If relax_applied is True, note that the rating threshold was lowered once to produce a non-empty result.

**Section sources**
- [filter.py:110-147](file://src/restaurant_rec/phases/phase2/filter.py#L110-L147)
- [filter.py:158-162](file://src/restaurant_rec/phases/phase2/filter.py#L158-L162)

## Dependency Analysis
The filtering logic depends on:
- UserPreferences for normalized user inputs.
- FilterConfig for policy controls (shortlist cap and rating relaxation).
- Transform utilities for normalization and parsing.

```mermaid
classDiagram
class FilterResult {
+DataFrame shortlist
+EmptyReason empty_reason
+bool relax_applied
+int shortlist_size()
}
class EmptyReason {
+NO_LOCALITY_MATCH
+NO_CUISINE_MATCH
+NO_RATING_MATCH
+NO_BUDGET_MATCH
+NO_MATCHES
}
class UserPreferences {
+string locality
+float budget_max_inr
+string[] cuisine
+float min_rating
+string extras
}
class FilterConfig {
+int max_shortlist_candidates
+bool min_rating_relax_enabled
+float min_rating_relax_delta
}
class filter_restaurants {
+FilterResult(catalog_df, UserPreferences, FilterConfig)
}
FilterResult --> EmptyReason : "uses"
filter_restaurants --> UserPreferences : "reads"
filter_restaurants --> FilterConfig : "reads"
filter_restaurants --> FilterResult : "returns"
```

**Diagram sources**
- [filter.py:26-36](file://src/restaurant_rec/phases/phase2/filter.py#L26-L36)
- [filter.py:18-24](file://src/restaurant_rec/phases/phase2/filter.py#L18-L24)
- [preferences.py:15-19](file://src/restaurant_rec/phases/phase2/preferences.py#L15-L19)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)

**Section sources**
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [preferences.py:15-19](file://src/restaurant_rec/phases/phase2/preferences.py#L15-L19)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)

## Performance Considerations
- Deterministic sorting by rating and votes ensures consistent ordering across runs.
- Strict budget filtering excludes unknown cost_for_two rows, preventing ambiguous matches.
- Shortlist capping limits downstream processing and improves responsiveness.
- The architecture supports in-memory filtering for catalogs up to a few hundred thousand rows; for larger datasets, consider indexing by city/locality or switching to lazy evaluation engines.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and debugging steps:
- Unexpected empty results:
  - Check empty_reason to identify the first failing stage.
  - Verify locality normalization and tokenization.
  - Confirm cuisine tokenization and matching logic.
  - Review rating and budget thresholds.
- Relaxation not applied:
  - Ensure min_rating_relax_enabled is True and min_rating_relax_delta is set appropriately.
  - Confirm relax_applied is True in the returned FilterResult.
- Shortlist unexpectedly small:
  - Increase max_shortlist_candidates in FilterConfig.
  - Adjust min_rating or budget thresholds.
- Unknown cost_for_two exclusions:
  - Understand that strict budget policy excludes unknown cost_for_two rows.

Validation and examples are covered by unit tests.

**Section sources**
- [test_phase2.py:83-148](file://tests/test_phase2.py#L83-L148)
- [test_phase2.py:183-202](file://tests/test_phase2.py#L183-L202)
- [phase-wise-architecture.md:287-329](file://phase-wise-architecture.md#L287-L329)

## Conclusion
The FilterResult and EmptyReason system provides a deterministic, debuggable, and configurable filtering mechanism. By enforcing a strict, ordered pipeline and offering a single relaxation pass, it balances determinism with practical usability. The shortlist is consistently sorted and capped, enabling predictable downstream processing. Use the empty_reason and relax_applied flags to diagnose and tune configurations effectively.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Appendix A: EmptyReason Values and Implications
- NO_LOCALITY_MATCH: Indicates the user’s locality could not be matched to any catalog locality after normalization.
- NO_CUISINE_MATCH: Indicates the user’s cuisine preferences did not match any catalog cuisines.
- NO_RATING_MATCH: Indicates all candidates fell below the minimum rating; relaxation may have been applied.
- NO_BUDGET_MATCH: Indicates all candidates exceeded the budget or had unknown cost_for_two.
- NO_MATCHES: A fallback when no prior conditions were met.

**Section sources**
- [filter.py:18-24](file://src/restaurant_rec/phases/phase2/filter.py#L18-L24)
- [filter.py:110-147](file://src/restaurant_rec/phases/phase2/filter.py#L110-L147)

### Appendix B: Helper Functions Overview
- Locality:
  - _user_locality_keys(): Builds normalized tokens for user locality.
  - _row_locality_keys(): Extracts normalized tokens from catalog locality.
  - _matches_locality(): Performs set intersection for locality matching.
- Cuisine:
  - _cell_cuisines(): Parses cuisines from cells (string or list).
  - _matches_cuisine(): Token-level containment or equality matching.
- Masks:
  - _rating_mask(): Known ratings meeting or exceeding threshold.
  - _budget_mask(): Known cost_for_two within budget.

**Section sources**
- [filter.py:39-56](file://src/restaurant_rec/phases/phase2/filter.py#L39-L56)
- [filter.py:63-81](file://src/restaurant_rec/phases/phase2/filter.py#L63-L81)
- [filter.py:84-91](file://src/restaurant_rec/phases/phase2/filter.py#L84-L91)