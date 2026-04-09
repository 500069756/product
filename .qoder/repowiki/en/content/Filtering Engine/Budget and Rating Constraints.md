# Budget and Rating Constraints

<cite>
**Referenced Files in This Document**
- [filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [config.py](file://src/restaurant_rec/config.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [models.py](file://src/restaurant_rec/phases/phase4/models.py)
- [test_phase2.py](file://tests/test_phase2.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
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
This document explains the budget and rating constraint enforcement system used in Phase 2 filtering. It covers:
- Strict budget filtering using cost_for_two
- Minimum rating requirements and the relaxation mechanism
- Sorting by rating and votes
- Examples of constraint violations, relaxation scenarios, and sorting outcomes
- Edge cases with missing rating/votes data
- Performance optimization tips for large datasets

## Project Structure
The filtering logic resides in the Phase 2 module and integrates with configuration, preferences, and the API layer.

```mermaid
graph TB
subgraph "Phase 2"
F["filter.py<br/>filter_restaurants(), masks"]
P["preferences.py<br/>UserPreferences"]
Cfg["config.py<br/>FilterConfig"]
end
subgraph "Phase 4"
R["routes/recommend.py<br/>/api/v1/recommend"]
M["models.py<br/>RecommendMeta"]
end
P --> F
Cfg --> F
F --> R
R --> M
```

**Diagram sources**
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [models.py:15-25](file://src/restaurant_rec/phases/phase4/models.py#L15-L25)

**Section sources**
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

## Core Components
- Budget mask: strict filtering requiring known cost_for_two and cost <= budget
- Rating mask: filtering by minimum rating with optional relaxation
- Sorting: deterministic ordering by rating (then votes) with explicit NA handling
- API integration: exposes relax_applied and empty_reason in the response metadata

**Section sources**
- [filter.py:84-91](file://src/restaurant_rec/phases/phase2/filter.py#L84-L91)
- [filter.py:123-131](file://src/restaurant_rec/phases/phase2/filter.py#L123-L131)
- [filter.py:149-155](file://src/restaurant_rec/phases/phase2/filter.py#L149-L155)
- [recommend.py:38-47](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L38-L47)

## Architecture Overview
End-to-end flow from preferences to filtered shortlist and API response.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "/api/v1/recommend"
participant Filter as "filter_restaurants()"
participant Masks as "rating/budget masks"
participant Sort as "sort by rating and votes"
participant Meta as "RecommendMeta"
Client->>API : POST with UserPreferences
API->>Filter : catalog, prefs, FilterConfig
Filter->>Masks : apply rating mask
alt rating empty and relaxation enabled
Filter->>Masks : apply relaxed rating mask
Masks-->>Filter : candidates
else rating not empty
Masks-->>Filter : candidates
end
Filter->>Masks : apply budget mask (strict)
Masks-->>Filter : candidates
Filter->>Sort : sort by rating desc, votes desc
Sort-->>Filter : ordered candidates
Filter-->>API : FilterResult(shortlist, relax_applied)
API->>Meta : populate meta fields
API-->>Client : RecommendResponse
```

**Diagram sources**
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

## Detailed Component Analysis

### Budget Mask Enforcement
- Purpose: Strict budget filtering using cost_for_two
- Behavior: Excludes rows where cost_for_two is unknown; only rows satisfying cost_for_two <= budget_max are retained
- Edge case: Rows with null cost_for_two are excluded even if budget allows

```mermaid
flowchart TD
Start(["Start Budget Mask"]) --> CheckKnown["Check cost_for_two is known"]
CheckKnown --> Known{"Known?"}
Known --> |No| Exclude["Exclude from candidates"]
Known --> |Yes| Compare["Compare cost_for_two <= budget_max"]
Compare --> Pass{"Passes?"}
Pass --> |Yes| Keep["Keep candidate"]
Pass --> |No| Exclude
Exclude --> End(["End"])
Keep --> End
```

**Diagram sources**
- [filter.py:88-91](file://src/restaurant_rec/phases/phase2/filter.py#L88-L91)

**Section sources**
- [filter.py:88-91](file://src/restaurant_rec/phases/phase2/filter.py#L88-L91)
- [test_phase2.py:136-147](file://tests/test_phase2.py#L136-L147)

### Rating Mask and Relaxation Mechanism
- Purpose: Enforce minimum rating threshold; optionally relax when no candidates remain
- Configuration:
  - min_rating_relax_enabled: toggles relaxation
  - min_rating_relax_delta: amount to reduce min_rating when relaxing
- Behavior:
  - Apply strict rating mask first
  - If empty and relaxation enabled, compute relaxed threshold = max(0, min_rating - delta)
  - Re-apply mask with relaxed threshold
  - Track relax_applied flag

```mermaid
flowchart TD
Start(["Start Rating Mask"]) --> ApplyStrict["Apply rating >= min_rating"]
ApplyStrict --> Empty{"Candidates remain?"}
Empty --> |Yes| Done(["Done"])
Empty --> |No| RelaxedEnabled{"Relaxation enabled?"}
RelaxedEnabled --> |No| Done
RelaxedEnabled --> |Yes| ComputeRelaxed["relaxed = max(0, min_rating - delta)"]
ComputeRelaxed --> ApplyRelaxed["Apply rating >= relaxed"]
ApplyRelaxed --> Done
```

**Diagram sources**
- [filter.py:123-131](file://src/restaurant_rec/phases/phase2/filter.py#L123-L131)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)

**Section sources**
- [filter.py:123-131](file://src/restaurant_rec/phases/phase2/filter.py#L123-L131)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [test_phase2.py:183-202](file://tests/test_phase2.py#L183-L202)

### Sorting by Rating and Votes
- Priority: rating (descending), then votes (descending)
- Missing votes treated as zero for sorting
- NA positions: rating and votes placed last when NA
- Deterministic: same inputs yield same ordering

```mermaid
flowchart TD
Start(["Start Sorting"]) --> FillVotes["Fill NA votes with 0"]
FillVotes --> AssignTemp["Assign temporary sort column"]
AssignTemp --> Sort["Sort by rating desc, votes desc,<br/>NA last"]
Sort --> SelectTop["Select top N candidates"]
SelectTop --> End(["Shortlist"])
```

**Diagram sources**
- [filter.py:149-155](file://src/restaurant_rec/phases/phase2/filter.py#L149-L155)

**Section sources**
- [filter.py:149-155](file://src/restaurant_rec/phases/phase2/filter.py#L149-L155)
- [test_phase2.py:150-166](file://tests/test_phase2.py#L150-L166)

### API Integration and Metadata
- The API captures relax_applied and empty_reason from FilterResult
- EmptyReason values reflect the stage at which filtering failed
- Meta fields are returned in the response for client awareness

```mermaid
classDiagram
class FilterResult {
+DataFrame shortlist
+EmptyReason empty_reason
+bool relax_applied
+int shortlist_size
}
class RecommendMeta {
+str prompt_version
+bool degraded
+bool relax_applied
+str empty_reason
}
FilterResult --> RecommendMeta : "populated by API"
```

**Diagram sources**
- [filter.py:26-37](file://src/restaurant_rec/phases/phase2/filter.py#L26-L37)
- [recommend.py:38-47](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L38-L47)
- [models.py:15-25](file://src/restaurant_rec/phases/phase4/models.py#L15-L25)

**Section sources**
- [filter.py:26-37](file://src/restaurant_rec/phases/phase2/filter.py#L26-L37)
- [recommend.py:38-47](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L38-L47)
- [models.py:15-25](file://src/restaurant_rec/phases/phase4/models.py#L15-L25)

## Dependency Analysis
- filter_restaurants depends on:
  - UserPreferences for thresholds (min_rating, budget_max_inr)
  - FilterConfig for relaxation controls and shortlist cap
  - Pandas Series masks for vectorized filtering
- API layer depends on FilterResult metadata to construct response

```mermaid
graph LR
Pref["UserPreferences"] --> FR["filter_restaurants()"]
FCfg["FilterConfig"] --> FR
FR --> API["/api/v1/recommend"]
API --> Meta["RecommendMeta"]
```

**Diagram sources**
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

**Section sources**
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

## Performance Considerations
- Vectorized masks: rating and budget filters use pandas boolean indexing, which is efficient for large datasets
- Early exits: filtering stops at the first stage that yields no candidates, avoiding unnecessary work
- Sorting cost: O(n log n) per sort; capped by max_shortlist_candidates
- Recommendations:
  - Prefer pre-filtering on inexpensive columns (e.g., locality/cuisine) before applying rating/budget masks
  - Ensure cost_for_two is populated; otherwise strict budget filtering will exclude many rows
  - Tune max_shortlist_candidates to balance relevance and latency
  - For very large catalogs, consider indexing or partitioning strategies outside the current implementation

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common scenarios and their outcomes:

- No restaurants meet minimum rating requirement
  - Outcome: empty_reason = NO_RATING_MATCH; if relaxation enabled, relax_applied = True
  - Example reference: [test_no_rating_match:110-121](file://tests/test_phase2.py#L110-L121), [test_min_rating_relax:183-202](file://tests/test_phase2.py#L183-L202)

- No restaurants meet budget requirement
  - Outcome: empty_reason = NO_BUDGET_MATCH
  - Example reference: [test_no_budget_match:123-134](file://tests/test_phase2.py#L123-L134), [strict_budget_excludes_unknown_cost:136-147](file://tests/test_phase2.py#L136-L147)

- Strict budget excludes unknown cost_for_two
  - Behavior: rows with null cost_for_two are excluded even if budget would otherwise allow them
  - Example reference: [strict_budget_excludes_unknown_cost:136-147](file://tests/test_phase2.py#L136-L147)

- Sorting outcome with missing votes
  - Behavior: missing votes treated as 0; restaurants without votes are sorted later than those with votes
  - Example reference: [test_success_sort_and_cap:150-166](file://tests/test_phase2.py#L150-L166)

- API metadata
  - relax_applied and empty_reason are surfaced in the response meta for client awareness
  - Example reference: [recommend route:38-47](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L38-L47)

**Section sources**
- [test_phase2.py:110-147](file://tests/test_phase2.py#L110-L147)
- [test_phase2.py:150-166](file://tests/test_phase2.py#L150-L166)
- [test_phase2.py:183-202](file://tests/test_phase2.py#L183-L202)
- [recommend.py:38-47](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L38-L47)

## Conclusion
The filtering pipeline enforces strict budget constraints via cost_for_two and applies a configurable relaxation for minimum ratings when no candidates remain. Sorting prioritizes rating and votes deterministically, with explicit handling of missing data. Together, these mechanisms produce reproducible, explainable recommendations while providing metadata to inform clients about empty outcomes and whether relaxation was applied.

[No sources needed since this section summarizes without analyzing specific files]