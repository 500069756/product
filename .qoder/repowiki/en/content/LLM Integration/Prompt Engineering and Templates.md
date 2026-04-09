# Prompt Engineering and Templates

<cite>
**Referenced Files in This Document**
- [README.md](file://README.md)
- [config.py](file://src/restaurant_rec/config.py)
- [app.py](file://src/restaurant_rec/phases/phase4/app.py)
- [models.py](file://src/restaurant_rec/phases/phase4/models.py)
- [deps.py](file://src/restaurant_rec/phases/phase4/deps.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [discovery.py](file://src/restaurant_rec/phases/phase4/routes/discovery.py)
- [groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [models.py](file://src/restaurant_rec/phases/phase3/models.py)
- [parse.py](file://src/restaurant_rec/phases/phase3/parse.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [catalog_loader.py](file://src/restaurant_rec/phases/phase2/catalog_loader.py)
- [ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)
- [page.tsx](file://frontend/app/page.tsx)
- [layout.tsx](file://frontend/app/layout.tsx)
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
This document explains the prompt engineering strategies used in the restaurant recommendation system. It covers how prompt templates are constructed, how messages are formatted for chat completions, and how parameters are injected from user preferences and filtered restaurant data. It also documents concrete examples of effective prompt templates, optimization techniques for token efficiency, response quality assessment, safety and bias mitigation, ethical considerations, and practical guidelines for testing and iteration.

## Project Structure
The recommendation pipeline is organized into four major phases:
- Phase 1: Catalog ingestion and canonicalization
- Phase 2: Filtering and user preference alignment
- Phase 3: Ranking via LLM with structured JSON output
- Phase 4: API orchestration and response shaping

```mermaid
graph TB
subgraph "Frontend"
FE_Page["Next.js Page<br/>page.tsx"]
FE_Form["ConciergeForm.tsx"]
end
subgraph "API Server (Phase 4)"
APP["FastAPI App<br/>app.py"]
DEPS["Dependencies<br/>deps.py"]
DISC["Discovery Routes<br/>discovery.py"]
REC["Recommend Route<br/>recommend.py"]
MODELS4["Response Models<br/>models.py"]
end
subgraph "Phase 2"
PREF["UserPreferences<br/>preferences.py"]
FILTER["Filter Pipeline<br/>filter.py"]
CAT["Catalog Loader<br/>catalog_loader.py"]
end
subgraph "Phase 3"
RANK["Ranking with LLM<br/>rank.py"]
GROQ["Chat Completion<br/>groq_client.py"]
PARSE["JSON Extraction<br/>parse.py"]
MODELS3["LLM Response Model<br/>models.py"]
end
FE_Page --> FE_Form
FE_Form --> APP
APP --> DEPS
APP --> DISC
APP --> REC
REC --> PREF
REC --> FILTER
REC --> CAT
REC --> RANK
RANK --> GROQ
RANK --> PARSE
RANK --> MODELS3
REC --> MODELS4
```

**Diagram sources**
- [app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [groq_client.py:20-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L38)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:12-15](file://src/restaurant_rec/phases/phase3/models.py#L12-L15)
- [models.py:21-31](file://src/restaurant_rec/phases/phase4/models.py#L21-L31)

**Section sources**
- [README.md:37-47](file://README.md#L37-L47)
- [app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)

## Core Components
- Configuration: Centralizes LLM provider/model settings, token limits, temperature, and prompt versioning.
- Discovery API: Supplies locality and city lists for user selection.
- Recommendation API: Applies deterministic filters, then delegates ranking to the LLM with a structured prompt.
- LLM Ranking: Builds a system + user message payload, invokes the chat completion endpoint, and parses a strict JSON schema.
- Response Models: Enforce output shapes for recommendations and metadata.

Key responsibilities:
- Prompt construction: System role defines constraints and required JSON schema; user message carries structured payload.
- Parameter injection: User preferences and filtered candidate set are serialized into the user message.
- Safety and quality: System role forbids hallucinations; JSON schema validation ensures robust parsing.

**Section sources**
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- [discovery.py:14-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L32)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [rank.py:14-18](file://src/restaurant_rec/phases/phase3/rank.py#L14-L18)
- [rank.py:45-63](file://src/restaurant_rec/phases/phase3/rank.py#L45-L63)
- [models.py:12-15](file://src/restaurant_rec/phases/phase3/models.py#L12-L15)
- [models.py:21-31](file://src/restaurant_rec/phases/phase4/models.py#L21-L31)

## Architecture Overview
The recommendation flow integrates user input, filtering, and LLM ranking into a cohesive pipeline.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI App<br/>app.py"
participant Rec as "Recommend Route<br/>recommend.py"
participant Pref as "UserPreferences<br/>preferences.py"
participant Fil as "Filter<br/>filter.py"
participant Cat as "Catalog Loader<br/>catalog_loader.py"
participant Rank as "Ranking<br/>rank.py"
participant GQ as "Groq Client<br/>groq_client.py"
participant Parse as "JSON Parse<br/>parse.py"
Client->>API : "POST /api/v1/recommend"
API->>Rec : "Dispatch with UserPreferences"
Rec->>Pref : "Validate and normalize preferences"
Rec->>Cat : "Load canonical catalog"
Rec->>Fil : "Filter candidates by locality/cuisine/rating/budget"
alt "Shortlist empty"
Rec-->>Client : "Empty summary + meta"
else "Shortlist exists"
Rec->>Rank : "Build structured prompt + payload"
Rank->>GQ : "chat.completions.create(messages)"
GQ-->>Rank : "Raw text"
Rank->>Parse : "extract_json_object()"
Parse-->>Rank : "Parsed JSON"
Rank-->>Rec : "LlmRecommendationResponse"
Rec-->>Client : "RecommendResponse (items, summary, meta)"
end
```

**Diagram sources**
- [app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [groq_client.py:20-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L38)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)

## Detailed Component Analysis

### Prompt Template Construction
- System role: Defines the assistant’s persona, constraints, and required JSON schema. It explicitly forbids hallucinations and requires a single JSON object with a summary and a ranked list of recommendations.
- User message: Serialized JSON payload containing user preferences and the shortlisted restaurants. It includes explicit instructions to return JSON only and to match restaurant IDs from the provided list.

```mermaid
flowchart TD
Start(["Build Prompt"]) --> Sys["Define System Role<br/>- Persona<br/>- Constraints<br/>- Required JSON Schema"]
Sys --> Payload["Serialize Payload<br/>- user_preferences<br/>- restaurants[]"]
Payload --> Msg["Compose Messages<br/>- system: Sys<br/>- user: Payload + Instructions"]
Msg --> Call["Invoke Chat Completion"]
Call --> Parse["Extract JSON Object"]
Parse --> Validate["Validate Against Pydantic Model"]
Validate --> End(["Structured Recommendations"])
```

**Diagram sources**
- [rank.py:14-18](file://src/restaurant_rec/phases/phase3/rank.py#L14-L18)
- [rank.py:45-63](file://src/restaurant_rec/phases/phase3/rank.py#L45-L63)
- [rank.py:64-67](file://src/restaurant_rec/phases/phase3/rank.py#L64-L67)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:12-15](file://src/restaurant_rec/phases/phase3/models.py#L12-L15)

**Section sources**
- [rank.py:14-18](file://src/restaurant_rec/phases/phase3/rank.py#L14-L18)
- [rank.py:45-63](file://src/restaurant_rec/phases/phase3/rank.py#L45-L63)
- [rank.py:64-67](file://src/restaurant_rec/phases/phase3/rank.py#L64-L67)

### Message Formatting for Chat Completions
- Messages array includes:
  - System message: Fixed template with placeholders for top-K and strict JSON requirements.
  - User message: Single string combining serialized payload and explicit instructions to return JSON and match IDs.
- The user message is constructed from a JSON object containing:
  - user_preferences: location, budget_max_inr, cuisine, min_rating, extras
  - restaurants: list of candidate rows with id, name, cuisines, rating, cost_for_two, locality

```mermaid
classDiagram
class LlmConfig {
+string provider
+string model
+float temperature
+int max_tokens
+string prompt_version
+int display_top_k
}
class UserPreferences {
+string locality
+float budget_max_inr
+string[] cuisine
+float min_rating
+string extras
}
class ShortlistRow {
+string id
+string name
+string[] cuisines
+float rating
+float cost_for_two
+string locality
}
class Messages {
+dict[] roles_and_content
}
LlmConfig <.. Messages : "used by"
UserPreferences <.. Messages : "serialized into"
ShortlistRow <.. Messages : "serialized into"
```

**Diagram sources**
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [rank.py:20-33](file://src/restaurant_rec/phases/phase3/rank.py#L20-L33)
- [rank.py:55-63](file://src/restaurant_rec/phases/phase3/rank.py#L55-L63)

**Section sources**
- [rank.py:20-33](file://src/restaurant_rec/phases/phase3/rank.py#L20-L33)
- [rank.py:55-63](file://src/restaurant_rec/phases/phase3/rank.py#L55-L63)

### Parameter Injection Techniques
- User preferences normalization:
  - locality: stripped and normalized spaces
  - cuisine: parsed from string or list, normalized, validated non-empty
  - extras: stripped and normalized
- Candidate serialization:
  - Rows are transformed to a minimal dictionary with id, name, cuisines, rating, cost_for_two, locality
- Prompt injection:
  - The entire payload is JSON-serialized and appended with explicit instructions to return JSON and match IDs

```mermaid
flowchart TD
Prefs["UserPreferences"] --> Normalize["Normalize locality/cuisine/extras"]
Normalize --> BuildPayload["Build Payload JSON"]
Candidates["Filtered Shortlist"] --> Rows["Transform to ShortlistRow[]"]
Rows --> BuildPayload
BuildPayload --> Inject["Inject into User Message"]
```

**Diagram sources**
- [preferences.py:21-66](file://src/restaurant_rec/phases/phase2/preferences.py#L21-L66)
- [rank.py:20-33](file://src/restaurant_rec/phases/phase3/rank.py#L20-L33)
- [rank.py:55-63](file://src/restaurant_rec/phases/phase3/rank.py#L55-L63)

**Section sources**
- [preferences.py:21-66](file://src/restaurant_rec/phases/phase2/preferences.py#L21-L66)
- [rank.py:20-33](file://src/restaurant_rec/phases/phase3/rank.py#L20-L33)
- [rank.py:55-63](file://src/restaurant_rec/phases/phase3/rank.py#L55-L63)

### Structuring User Preferences, Filtered Data, and Context
- User preferences:
  - location, budget_max_inr, cuisine (list), min_rating, extras
- Filtered restaurant data:
  - id, name, cuisines, rating, cost_for_two, locality
- Contextual information:
  - prompt_version from configuration
  - display_top_k influences ranking scope
  - relax_applied indicates whether rating relaxation was applied during filtering

```mermaid
classDiagram
class RecommendMeta {
+string prompt_version
+bool degraded
+bool relax_applied
+string empty_reason
}
class RecommendItem {
+string id
+string name
+string[] cuisines
+float rating
+float cost_for_two
+string locality
+string explanation
+int rank
}
class RecommendResponse {
+RecommendItem[] items
+string summary
+RecommendMeta meta
}
RecommendResponse --> RecommendItem : "contains"
RecommendResponse --> RecommendMeta : "contains"
```

**Diagram sources**
- [models.py:15-25](file://src/restaurant_rec/phases/phase4/models.py#L15-L25)
- [recommend.py:38-47](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L38-L47)

**Section sources**
- [models.py:15-25](file://src/restaurant_rec/phases/phase4/models.py#L15-L25)
- [recommend.py:38-47](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L38-L47)

### Concrete Examples of Effective Prompt Templates
- System template:
  - Defines persona and constraints
  - Requires a single JSON object with summary and recommendations
  - Enforces ID matching from the provided list
  - Limits top-K picks based on configuration
- User message:
  - Serialized JSON payload with user_preferences and restaurants
  - Explicit instruction to return JSON only and match restaurant IDs

These templates ensure:
- Deterministic JSON output
- Strict adherence to candidate IDs
- Clear ranking semantics

**Section sources**
- [rank.py:14-18](file://src/restaurant_rec/phases/phase3/rank.py#L14-L18)
- [rank.py:55-63](file://src/restaurant_rec/phases/phase3/rank.py#L55-L63)

### Prompt Optimization Techniques and Token Efficiency
- Top-K capping: The system caps recommendations to the smaller of display_top_k, shortlist size, and a fixed upper bound to reduce token usage.
- Minimal payload: Only essential fields are included in the serialized candidate list.
- Strict JSON schema: Reduces ambiguity and parsing overhead.
- Instructional suffix: Keeps instructions concise while preserving correctness.

```mermaid
flowchart TD
A["Shortlist Size"] --> B["display_top_k"]
B --> C["Upper Bound (e.g., 5)"]
C --> D["Use min(A,B,C) for top_k"]
D --> E["Smaller JSON payload"]
E --> F["Fewer tokens consumed"]
```

**Diagram sources**
- [rank.py:43-44](file://src/restaurant_rec/phases/phase3/rank.py#L43-L44)

**Section sources**
- [rank.py:43-44](file://src/restaurant_rec/phases/phase3/rank.py#L43-L44)

### Response Quality Assessment Methods
- JSON extraction and validation:
  - Extract first JSON object from raw output
  - Validate against Pydantic model to ensure shape and types
- Hallucination detection:
  - Reject recommendations whose IDs are not present in the shortlist
- Fallback mechanism:
  - On LLM failure, return a rating/popularity-based ordering up to top-K

```mermaid
flowchart TD
Start(["LLM Response"]) --> Extract["extract_json_object()"]
Extract --> Validate["Pydantic Validation"]
Validate --> Pass{"Valid JSON?"}
Pass --> |No| Fallback["Fallback to Rating-Based Sort"]
Pass --> |Yes| CheckIDs["Verify restaurant_id in shortlist"]
CheckIDs --> Valid{"All IDs valid?"}
Valid --> |No| Warn["Log warning and skip invalid"]
Valid --> |Yes| Accept["Accept structured recommendations"]
Warn --> Accept
Fallback --> End(["Response"])
Accept --> End
```

**Diagram sources**
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:12-15](file://src/restaurant_rec/phases/phase3/models.py#L12-L15)
- [recommend.py:62-68](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L62-L68)
- [recommend.py:96-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L96-L125)

**Section sources**
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:12-15](file://src/restaurant_rec/phases/phase3/models.py#L12-L15)
- [recommend.py:62-68](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L62-L68)
- [recommend.py:96-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L96-L125)

### Prompt Safety Measures, Bias Mitigation, and Ethical Considerations
- Safety measures:
  - System role forbids hallucinations and mandates matching IDs from the provided list
  - Strict JSON schema reduces ambiguity
  - Fallback to deterministic sorting if LLM fails
- Bias mitigation:
  - Deterministic filtering (location → cuisine → rating → budget) before ranking
  - Sorting by rating and votes to avoid randomization
  - Optional rating relaxation controlled by configuration
- Ethical considerations:
  - Transparent fallback behavior indicated via meta.degraded
  - Explanations are constrained to cited ratings and costs from the dataset

**Section sources**
- [rank.py:14-18](file://src/restaurant_rec/phases/phase3/rank.py#L14-L18)
- [filter.py:127-131](file://src/restaurant_rec/phases/phase2/filter.py#L127-L131)
- [recommend.py:54-56](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L54-L56)

### Guidelines for Testing and Iterating on Prompt Effectiveness
- Unit tests for JSON extraction and model validation
- Integration tests invoking the LLM with curated payloads
- A/B comparisons of prompt versions via prompt_version configuration
- Manual smoke tests with known-good inputs and expected outputs
- Monitor meta fields (degraded, relax_applied, empty_reason) for operational insights

**Section sources**
- [config.py:32](file://src/restaurant_rec/config.py#L32)
- [models.py:15-25](file://src/restaurant_rec/phases/phase4/models.py#L15-L25)
- [recommend.py:40-47](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L40-L47)

## Dependency Analysis
```mermaid
graph LR
Config["LlmConfig<br/>config.py"] --> Groq["chat_completion<br/>groq_client.py"]
Config --> Rank["rank_shortlist_with_groq<br/>rank.py"]
Pref["UserPreferences<br/>preferences.py"] --> Rec["/api/v1/recommend<br/>recommend.py"]
Filter["filter_restaurants<br/>filter.py"] --> Rec
Cat["load_catalog<br/>catalog_loader.py"] --> Rec
Rec --> Groq
Groq --> Parse["extract_json_object<br/>parse.py"]
Parse --> Models3["LlmRecommendationResponse<br/>models.py"]
Rec --> Models4["RecommendResponse<br/>models.py"]
```

**Diagram sources**
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- [groq_client.py:20-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L38)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:93-163](file://src/restaurant_rec/phases/phase2/filter.py#L93-L163)
- [catalog_loader.py:21-35](file://src/restaurant_rec/phases/phase2/catalog_loader.py#L21-L35)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:12-15](file://src/restaurant_rec/phases/phase3/models.py#L12-L15)
- [models.py:21-31](file://src/restaurant_rec/phases/phase4/models.py#L21-L31)

**Section sources**
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)

## Performance Considerations
- Reduce token usage by limiting top-K and minimizing candidate fields.
- Keep system and user instructions concise but precise.
- Validate early to avoid unnecessary LLM calls.
- Use deterministic fallback to maintain responsiveness under failures.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Missing API key:
  - The Groq client raises a runtime error if the key is not found.
- Empty recommendations:
  - The route maps specific empty reasons and returns a summary; inspect meta.empty_reason.
- LLM failures:
  - The route catches exceptions and falls back to a rating/popularity-based ordering.
- Hallucinated IDs:
  - Items with IDs not present in the shortlist are skipped with a warning.

**Section sources**
- [groq_client.py:11-17](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L17)
- [recommend.py:43-47](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L43-L47)
- [recommend.py:52-56](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L52-L56)
- [recommend.py:65-66](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L65-L66)

## Conclusion
The system employs a robust, structured prompt engineering strategy: a strict system role, a compact JSON payload, and a deterministic fallback. This combination yields reliable, safe, and interpretable recommendations while enabling iterative improvement through configuration-driven prompt versions and careful validation.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices
- Frontend integration:
  - The Next.js page composes the sidebar, navbar, and concierge form.
  - The concierge form collects location, budget range, minimum rating, and cuisines, which are then submitted to the recommendation API.

**Section sources**
- [page.tsx:6-27](file://frontend/app/page.tsx#L6-L27)
- [layout.tsx:8-25](file://frontend/app/layout.tsx#L8-L25)
- [ConciergeForm.tsx:7-101](file://frontend/components/ConciergeForm.tsx#L7-L101)