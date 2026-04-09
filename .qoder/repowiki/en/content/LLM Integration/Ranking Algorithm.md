# Ranking Algorithm

<cite>
**Referenced Files in This Document**
- [rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [parse.py](file://src/restaurant_rec/phases/phase3/parse.py)
- [models.py](file://src/restaurant_rec/phases/phase3/models.py)
- [groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [env_load.py](file://src/restaurant_rec/phases/phase3/env_load.py)
- [filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [app.py](file://src/restaurant_rec/phases/phase4/app.py)
- [models.py](file://src/restaurant_rec/phases/phase4/models.py)
- [config.py](file://src/restaurant_rec/config.py)
- [transform.py](file://src/restaurant_rec/phases/phase1/transform.py)
- [README.md](file://README.md)
- [test_groq_integration.py](file://tests/test_groq_integration.py)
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
This document explains the ranking algorithm that transforms LLM-generated restaurant recommendations into final ranked results. It covers the scoring methodology, weight assignment strategies, ranking criteria, merging of multiple recommendation sources, tie-breaking, confidence scoring, relevance weighting, fairness and diversity considerations, user preference alignment, performance optimizations, and evaluation guidelines. The system integrates a deterministic filtering phase with an LLM-based ranking phase, then merges the LLM output back into the original catalog to produce the final ranked list.

## Project Structure
The ranking pipeline spans four phases:
- Phase 1: Catalog ingestion and normalization
- Phase 2: Filtering and shortlisting based on user preferences
- Phase 3: LLM-based ranking and JSON parsing
- Phase 4: API orchestration and response construction

```mermaid
graph TB
subgraph "Phase 1"
T["transform.py"]
end
subgraph "Phase 2"
F["filter.py"]
P["preferences.py"]
end
subgraph "Phase 3"
R["rank.py"]
G["groq_client.py"]
E["env_load.py"]
PM["parse.py"]
M3["models.py"]
end
subgraph "Phase 4"
RR["routes/recommend.py"]
APP["app.py"]
M4["models.py"]
end
T --> F
F --> R
P --> R
R --> G
E --> G
G --> R
R --> PM
R --> M3
R --> RR
RR --> M4
APP --> RR
```

**Diagram sources**
- [transform.py:1-190](file://src/restaurant_rec/phases/phase1/transform.py#L1-L190)
- [filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [preferences.py:1-66](file://src/restaurant_rec/phases/phase2/preferences.py#L1-L66)
- [rank.py:1-67](file://src/restaurant_rec/phases/phase3/rank.py#L1-L67)
- [groq_client.py:1-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L1-L38)
- [env_load.py:1-54](file://src/restaurant_rec/phases/phase3/env_load.py#L1-L54)
- [parse.py:1-19](file://src/restaurant_rec/phases/phase3/parse.py#L1-L19)
- [models.py:1-15](file://src/restaurant_rec/phases/phase3/models.py#L1-L15)
- [recommend.py:1-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L1-L125)
- [app.py:1-71](file://src/restaurant_rec/phases/phase4/app.py#L1-L71)
- [models.py:1-31](file://src/restaurant_rec/phases/phase4/models.py#L1-L31)

**Section sources**
- [README.md:37-47](file://README.md#L37-L47)

## Core Components
- Shortlist preparation: Converts filtered DataFrame rows into a structured prompt payload for the LLM.
- LLM ranking: Sends a system+user message to Groq to produce a ranked JSON response.
- JSON parsing: Extracts and validates the LLM’s JSON output into typed models.
- Response assembly: Merges LLM rankings with catalog data and constructs the final API response.

Key behaviors:
- Deterministic filtering precedes ranking to ensure reproducible inputs.
- LLM enforces strict constraints on output format and restaurant IDs.
- Fallback to deterministic sorting occurs if LLM calls fail.

**Section sources**
- [rank.py:20-67](file://src/restaurant_rec/phases/phase3/rank.py#L20-L67)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)

## Architecture Overview
End-to-end flow from user preferences to final ranked recommendations:

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI App"
participant Route as "POST /api/v1/recommend"
participant Filter as "filter_restaurants"
participant Rank as "rank_shortlist_with_groq"
participant Groq as "chat_completion"
participant Parse as "extract_json_object"
participant Merge as "Merge with catalog"
Client->>API : "POST /api/v1/recommend"
API->>Route : "Invoke handler"
Route->>Filter : "Filter by preferences"
alt "Shortlist empty"
Route-->>Client : "Empty response with reason"
else "Shortlist not empty"
Route->>Rank : "Prepare payload and call LLM"
Rank->>Groq : "Send messages"
Groq-->>Rank : "Raw response"
Rank->>Parse : "Extract JSON"
Parse-->>Rank : "Parsed dict"
Rank-->>Route : "Typed response"
Route->>Merge : "Map ranks to catalog fields"
Merge-->>Client : "Final ranked items"
end
```

**Diagram sources**
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [groq_client.py:20-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L38)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)

## Detailed Component Analysis

### Scoring Methodology and Weight Assignment
- Deterministic pre-ranking: Phase 2 filters and sorts candidates by rating and votes, producing a deterministic shortlist. This establishes a baseline score ordering.
- LLM post-ranking: The LLM reorders the shortlist according to user preferences and contextual explanations. The LLM’s “explanations” implicitly reflect relevance weighting derived from the prompt constraints.
- No explicit numeric scores are computed in the ranking phase; ranks are integer positions starting at 1.

Implications:
- Preference alignment is achieved through prompt constraints and explicit user preference fields.
- Relevance weighting is implicit in the LLM’s selection process guided by the prompt.

**Section sources**
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [rank.py:14-18](file://src/restaurant_rec/phases/phase3/rank.py#L14-L18)
- [rank.py:45-66](file://src/restaurant_rec/phases/phase3/rank.py#L45-L66)

### Ranking Criteria and Constraints
- Prompt-enforced constraints:
  - Only restaurants whose IDs appear in the provided list may be recommended.
  - Output must be a single JSON object with a summary and a recommendations array.
  - Recommendations must include restaurant_id, rank (starting at 1), and a concise explanation.
  - Top-K is bounded by configuration and the size of the shortlist.
- LLM behavior:
  - The system message instructs the model to cite rating and cost in explanations, aligning relevance with user preferences.

Practical outcomes:
- Strict ID validation prevents hallucinations.
- Consecutive integer ranks ensure deterministic ordering.
- Explanations provide interpretability and confidence cues.

**Section sources**
- [rank.py:14-18](file://src/restaurant_rec/phases/phase3/rank.py#L14-L18)
- [rank.py:45-66](file://src/restaurant_rec/phases/phase3/rank.py#L45-L66)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)

### Tie-Breaking Mechanisms
- Deterministic sorting in Phase 2 uses rating and votes to break ties consistently.
- LLM ranks are consecutive integers starting at 1; ties are not produced by the LLM because explanations must be unique and IDs must be unique.

Fallback tie-breaking:
- If LLM fails, the API falls back to deterministic sorting by rating and votes, preserving a consistent order.

**Section sources**
- [filter.py:149-157](file://src/restaurant_rec/phases/phase2/filter.py#L149-L157)
- [recommend.py:96-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L96-L125)

### Confidence Scoring and Relevance Weighting
- Confidence: Provided implicitly via explanations and the LLM’s adherence to constraints. Longer, more specific explanations may indicate higher confidence.
- Relevance weighting: Encouraged by the prompt requiring explanations to cite rating and cost, aligning recommendations with user preferences.

Note: There is no explicit numeric confidence score computed in the codebase.

**Section sources**
- [rank.py:14-18](file://src/restaurant_rec/phases/phase3/rank.py#L14-L18)
- [recommend.py:77-88](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L77-L88)

### Fairness, Diversity, and User Preference Alignment
- Fairness: Deterministic filtering ensures equal opportunity for candidates meeting criteria before LLM ranking.
- Diversity: The prompt does not explicitly request diverse cuisines; however, the LLM may consider variety implicitly given multiple candidate cuisines.
- Preference alignment: Explicitly passed preferences include location, budget, cuisine, minimum rating, and free-form extras.

Recommendations:
- To promote diversity, consider augmenting the prompt to explicitly request varied cuisines when multiple options exist.
- To improve fairness, consider adding a small diversity bonus during post-processing if multiple candidates share the same locality/cuisine.

**Section sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [rank.py:46-52](file://src/restaurant_rec/phases/phase3/rank.py#L46-L52)

### Merging Multiple Recommendation Sources
- Single-source ranking: The current implementation ranks a single shortlist produced by deterministic filtering.
- Multi-source extension: To merge multiple sources, collect multiple shortlists, combine them with weighted scores (e.g., based on source reliability), then apply the same LLM ranking step.

Current behavior:
- The API merges LLM ranks with catalog data and returns a single ranked list.

**Section sources**
- [recommend.py:58-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L58-L93)

### Example: From Raw LLM Output to Final Ranked List
- Input: Filtered shortlist DataFrame and user preferences.
- LLM output: JSON with summary and recommendations array.
- Parsing: Extract JSON object and validate structure.
- Assembly: Map each recommendation to catalog fields, preserve ranks, and sort by rank.

```mermaid
flowchart TD
Start(["Start"]) --> Prep["Prepare shortlist rows"]
Prep --> Payload["Build user payload with preferences"]
Payload --> CallLLM["Call Groq chat completion"]
CallLLM --> Parse["Extract JSON object"]
Parse --> Validate["Validate typed response"]
Validate --> Merge["Merge with catalog by id"]
Merge --> Sort["Sort by rank"]
Sort --> End(["Final ranked list"])
```

**Diagram sources**
- [rank.py:20-67](file://src/restaurant_rec/phases/phase3/rank.py#L20-L67)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [recommend.py:58-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L58-L93)

**Section sources**
- [test_groq_integration.py:45-98](file://tests/test_groq_integration.py#L45-L98)
- [test_groq_integration.py:101-150](file://tests/test_groq_integration.py#L101-L150)

### Class Model Overview
```mermaid
classDiagram
class UserPreferences {
+string locality
+float budget_max_inr
+string[] cuisine
+float min_rating
+string? extras
}
class LlmRecommendationItem {
+string restaurant_id
+int rank
+string explanation
}
class LlmRecommendationResponse {
+string summary
+LlmRecommendationItem[] recommendations
}
class RecommendItem {
+string id
+string? name
+string[] cuisines
+float? rating
+float? cost_for_two
+string? locality
+string? explanation
+int? rank
}
class RecommendMeta {
+string? prompt_version
+bool degraded
+bool relax_applied
+string? empty_reason
}
class RecommendResponse {
+RecommendItem[] items
+string summary
+RecommendMeta meta
}
UserPreferences --> LlmRecommendationResponse : "used by"
LlmRecommendationResponse --> RecommendResponse : "mapped to"
RecommendItem --> RecommendResponse : "contains"
```

**Diagram sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)

## Dependency Analysis
- External dependencies:
  - Groq client for LLM calls.
  - Environment loading for API keys.
  - Pydantic models for validation.
- Internal dependencies:
  - Phase 2 filter supplies the shortlist to Phase 3.
  - Phase 3 produces a typed response consumed by Phase 4.
  - Phase 4 orchestrates the API and merges results.

```mermaid
graph LR
Config["config.py"] --> Filter["filter.py"]
Filter --> Rank["rank.py"]
Preferences["preferences.py"] --> Rank
Env["env_load.py"] --> Groq["groq_client.py"]
Groq --> Rank
Parse["parse.py"] --> Rank
Rank --> Routes["routes/recommend.py"]
Routes --> Models4["models.py (phase4)"]
```

**Diagram sources**
- [config.py:26-45](file://src/restaurant_rec/config.py#L26-L45)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [env_load.py:50-54](file://src/restaurant_rec/phases/phase3/env_load.py#L50-L54)
- [groq_client.py:20-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L38)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)

**Section sources**
- [app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)

## Performance Considerations
- Shortlist size control:
  - Limit candidates to reduce LLM token usage and latency.
  - Current cap is configurable and bounded by the shortlist size.
- Token budgeting:
  - The LLM call caps max tokens to protect costs and latency.
- Deterministic filtering reduces variability and improves cacheability.
- Fallback to deterministic sorting avoids expensive LLM calls on failure.

Recommendations:
- Tune FilterConfig.max_shortlist_candidates to balance recall vs. latency.
- Monitor LLM token usage and adjust prompt length.
- Consider caching frequently requested shortlists for identical preferences.

**Section sources**
- [config.py:20-24](file://src/restaurant_rec/config.py#L20-L24)
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- [rank.py:43-44](file://src/restaurant_rec/phases/phase3/rank.py#L43-L44)
- [recommend.py:50-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L57)

## Troubleshooting Guide
Common issues and resolutions:
- Missing API key:
  - Ensure GROQ_API_KEY or XAI_API_KEY is set in .env/.evn.
- Empty shortlist:
  - Review EmptyReason mapping and adjust preferences or relax thresholds.
- LLM hallucination:
  - The system validates that recommended IDs exist in the shortlist; unknown IDs are ignored.
- LLM failures:
  - The API falls back to deterministic sorting by rating and votes.

Operational checks:
- Health endpoint confirms catalog load status.
- Tests validate connectivity and JSON parsing.

**Section sources**
- [env_load.py:50-54](file://src/restaurant_rec/phases/phase3/env_load.py#L50-L54)
- [recommend.py:20-26](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L20-L26)
- [recommend.py:64-66](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L64-L66)
- [recommend.py:50-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L57)
- [app.py:56-60](file://src/restaurant_rec/phases/phase4/app.py#L56-L60)
- [test_groq_integration.py:29-42](file://tests/test_groq_integration.py#L29-L42)

## Conclusion
The ranking algorithm combines deterministic filtering with LLM-based re-ranking to produce final, interpretable recommendations. The system enforces strict output constraints, validates IDs, and provides a robust fallback. While explicit numeric scores are not computed, explanations and prompt-driven relevance weighting deliver strong user preference alignment. Future enhancements can introduce explicit diversity and fairness controls, multi-source merging, and confidence scoring.

## Appendices

### Evaluation Guidelines
- Human evaluation:
  - Assess relevance, diversity, and alignment with stated preferences.
  - Measure hit rate at top-K and mean reciprocal rank.
- Automated metrics:
  - JSON validity and rank monotonicity.
  - Hallucination detection by ID validation.
- A/B testing:
  - Compare deterministic fallback vs. LLM ranking under identical inputs.
  - Track latency and cost impact.

**Section sources**
- [test_groq_integration.py:89-98](file://tests/test_groq_integration.py#L89-L98)
- [recommend.py:64-66](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L64-L66)