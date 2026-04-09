# Response Parsing and Validation

<cite>
**Referenced Files in This Document**
- [parse.py](file://src/restaurant_rec/phases/phase3/parse.py)
- [rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [env_load.py](file://src/restaurant_rec/phases/phase3/env_load.py)
- [models.py](file://src/restaurant_rec/phases/phase3/models.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [models.py](file://src/restaurant_rec/phases/phase4/models.py)
- [config.py](file://src/restaurant_rec/config.py)
- [filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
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

## Introduction
This document explains the response parsing and validation mechanisms used to extract structured recommendation data from unstructured LLM outputs in the restaurant recommendation pipeline. It covers:
- Parsing algorithms that locate and extract JSON from LLM responses
- Validation rules ensuring response integrity, format consistency, and data completeness
- Concrete examples of transforming raw LLM outputs into standardized recommendation objects
- Error handling strategies for malformed responses, incomplete data, and parsing failures
- Edge cases in response interpretation and fallback mechanisms
- Debugging techniques and performance considerations for large-scale processing

## Project Structure
The response parsing and validation logic spans three primary areas:
- Phase 3: LLM prompting, client invocation, and JSON extraction/validation
- Phase 4: API orchestration, merging parsed results with catalog data, and fallback handling
- Shared configuration and Pydantic models that define expected shapes and constraints

```mermaid
graph TB
subgraph "Phase 3"
R["rank.py<br/>rank_shortlist_with_groq()"]
P["parse.py<br/>extract_json_object()"]
G["groq_client.py<br/>chat_completion()"]
E["env_load.py<br/>groq_api_key()"]
M3["models.py<br/>LlmRecommendationResponse"]
end
subgraph "Phase 4"
RC["routes/recommend.py<br/>recommend()"]
M4["models.py<br/>RecommendResponse"]
F["filter.py<br/>filter_restaurants()"]
U["preferences.py<br/>UserPreferences"]
end
subgraph "Shared"
CFG["config.py<br/>LlmConfig/AppConfig"]
end
U --> R
F --> R
R --> G
G --> P
P --> M3
M3 --> RC
RC --> M4
CFG --> R
CFG --> RC
E --> G
```

**Diagram sources**
- [rank.py:36-66](file://src/restaurant_rec/phases/phase3/rank.py#L36-L66)
- [parse.py:8-18](file://src/restaurant_rec/phases/phase3/parse.py#L8-L18)
- [groq_client.py:20-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L37)
- [env_load.py:50-54](file://src/restaurant_rec/phases/phase3/env_load.py#L50-L54)
- [models.py:6-14](file://src/restaurant_rec/phases/phase3/models.py#L6-L14)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [models.py:5-24](file://src/restaurant_rec/phases/phase4/models.py#L5-L24)
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [config.py:26-45](file://src/restaurant_rec/config.py#L26-L45)

**Section sources**
- [rank.py:36-66](file://src/restaurant_rec/phases/phase3/rank.py#L36-L66)
- [parse.py:8-18](file://src/restaurant_rec/phases/phase3/parse.py#L8-L18)
- [groq_client.py:20-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L37)
- [env_load.py:50-54](file://src/restaurant_rec/phases/phase3/env_load.py#L50-L54)
- [models.py:6-14](file://src/restaurant_rec/phases/phase3/models.py#L6-L14)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [models.py:5-24](file://src/restaurant_rec/phases/phase4/models.py#L5-L24)
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [config.py:26-45](file://src/restaurant_rec/config.py#L26-L45)

## Core Components
- JSON extraction and parsing: A robust algorithm that strips optional markdown fences and extracts the first JSON object from LLM output.
- LLM response models: Pydantic models that enforce shape, types, and constraints for recommendation summaries and items.
- LLM client and environment loading: Securely loads API keys and invokes the LLM with a strict system prompt and user payload.
- API orchestration and fallback: Merges parsed recommendations with catalog data, validates IDs, and falls back to deterministic sorting when LLM calls fail.

Key responsibilities:
- Parse unstructured LLM text into structured JSON
- Validate JSON against Pydantic models
- Merge with catalog data and produce standardized response objects
- Handle errors gracefully with fallbacks and warnings

**Section sources**
- [parse.py:8-18](file://src/restaurant_rec/phases/phase3/parse.py#L8-L18)
- [models.py:6-14](file://src/restaurant_rec/phases/phase3/models.py#L6-L14)
- [models.py:5-24](file://src/restaurant_rec/phases/phase4/models.py#L5-L24)
- [groq_client.py:20-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L37)
- [env_load.py:50-54](file://src/restaurant_rec/phases/phase3/env_load.py#L50-L54)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

## Architecture Overview
The end-to-end flow from user preferences to standardized recommendations:

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "recommend() route"
participant Filter as "filter_restaurants()"
participant Rank as "rank_shortlist_with_groq()"
participant LLM as "chat_completion()"
participant Parse as "extract_json_object()"
participant Validate as "LlmRecommendationResponse.model_validate()"
participant Merge as "Merge with catalog"
participant Resp as "RecommendResponse"
Client->>API : POST /api/v1/recommend
API->>Filter : filter_restaurants(catalog, prefs, config.filter)
alt Shortlist empty
API-->>Client : {items=[], summary, meta(empty_reason)}
else Shortlist not empty
API->>Rank : rank_shortlist_with_groq(shortlist, prefs, llm)
Rank->>LLM : chat_completion(messages)
LLM-->>Rank : raw text
Rank->>Parse : extract_json_object(raw)
Parse-->>Rank : dict
Rank->>Validate : LlmRecommendationResponse.model_validate(dict)
Validate-->>Rank : LlmRecommendationResponse
Rank-->>API : LlmRecommendationResponse
API->>Merge : map restaurant_id to catalog rows
Merge-->>API : list[RecommendItem]
API-->>Client : RecommendResponse(items, summary, meta)
end
```

**Diagram sources**
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [rank.py:36-66](file://src/restaurant_rec/phases/phase3/rank.py#L36-L66)
- [groq_client.py:20-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L37)
- [parse.py:8-18](file://src/restaurant_rec/phases/phase3/parse.py#L8-L18)
- [models.py:6-14](file://src/restaurant_rec/phases/phase3/models.py#L6-L14)
- [models.py:5-24](file://src/restaurant_rec/phases/phase4/models.py#L5-L24)

## Detailed Component Analysis

### JSON Extraction and Parsing
The extraction algorithm:
- Strips optional markdown fences around JSON
- Locates the first opening and closing braces
- Parses the substring as JSON
- Raises a clear error if no JSON object is found

```mermaid
flowchart TD
Start(["Function Entry"]) --> Strip["Strip leading/trailing whitespace"]
Strip --> Fence{"Markdown fence found?"}
Fence --> |Yes| Extract["Extract content inside fence"]
Fence --> |No| Keep["Keep original text"]
Extract --> Locate["Find first '{' and last '}'"]
Keep --> Locate
Locate --> Bounds{"Bounds valid?"}
Bounds --> |No| Raise["Raise ValueError('No JSON object found')"]
Bounds --> |Yes| Parse["json.loads(substring)"]
Parse --> Return(["Return parsed dict"])
```

**Diagram sources**
- [parse.py:8-18](file://src/restaurant_rec/phases/phase3/parse.py#L8-L18)

Validation rules enforced by Pydantic models:
- LlmRecommendationItem enforces:
  - restaurant_id: string
  - rank: integer ≥ 1
  - explanation: string with max length constraint
- LlmRecommendationResponse enforces:
  - summary: string (default empty)
  - recommendations: list of LlmRecommendationItem

These constraints ensure:
- Response integrity: only valid fields are accepted
- Format consistency: numeric and string constraints are enforced
- Data completeness: required fields are validated during deserialization

**Section sources**
- [parse.py:8-18](file://src/restaurant_rec/phases/phase3/parse.py#L8-L18)
- [models.py:6-14](file://src/restaurant_rec/phases/phase3/models.py#L6-L14)

### LLM Client and Prompt Construction
Prompt construction ensures:
- Strict system message requiring JSON-only output with a specific shape
- Explicit constraints: only IDs from the provided list are allowed
- Consecutive ranks starting at 1, with a cap on top-K picks

Client behavior:
- Loads API key from environment (.env or .evn)
- Invokes chat completion with configured model, temperature, and token limits
- Returns raw content or raises runtime error if key is missing

```mermaid
sequenceDiagram
participant Caller as "rank_shortlist_with_groq()"
participant Env as "groq_api_key()"
participant Client as "get_client()"
participant LLM as "chat.completions.create()"
Caller->>Env : groq_api_key()
Env-->>Caller : API key or None
Caller->>Client : get_client()
Client-->>Caller : Groq client
Caller->>LLM : create(messages, temperature, max_tokens)
LLM-->>Caller : response content
```

**Diagram sources**
- [rank.py:56-64](file://src/restaurant_rec/phases/phase3/rank.py#L56-L64)
- [env_load.py:50-54](file://src/restaurant_rec/phases/phase3/env_load.py#L50-L54)
- [groq_client.py:20-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L37)

**Section sources**
- [rank.py:14-17](file://src/restaurant_rec/phases/phase3/rank.py#L14-L17)
- [rank.py:56-64](file://src/restaurant_rec/phases/phase3/rank.py#L56-L64)
- [groq_client.py:20-37](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L37)
- [env_load.py:50-54](file://src/restaurant_rec/phases/phase3/env_load.py#L50-L54)

### API Orchestration and Fallback Mechanisms
The API route:
- Filters catalog by user preferences
- On empty shortlist, returns a structured response with an empty reason
- On success, calls the ranking function and merges results with catalog data
- Validates each recommendation’s restaurant_id against the catalog
- Logs warnings for hallucinated IDs and continues processing
- Sorts items by rank and constructs a standardized response

Fallback behavior:
- If LLM ranking fails, sets degraded flag and returns a deterministic top-K sorted by rating/popularity

```mermaid
flowchart TD
A["POST /api/v1/recommend"] --> B["Filter catalog by preferences"]
B --> C{"Shortlist empty?"}
C --> |Yes| D["Build empty response with meta.empty_reason"]
C --> |No| E["rank_shortlist_with_groq()"]
E --> F{"Exception raised?"}
F --> |Yes| G["Set meta.degraded=true<br/>fallback_recommendation()"]
F --> |No| H["Map recommendations to catalog rows"]
H --> I{"All restaurant_id valid?"}
I --> |No| J["Log warning for hallucinated ID<br/>skip invalid item"]
I --> |Yes| K["Sort by rank and build response"]
J --> K
D --> L["Return RecommendResponse"]
G --> L
K --> L
```

**Diagram sources**
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [recommend.py:96-124](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L96-L124)

**Section sources**
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [recommend.py:96-124](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L96-L124)

### Data Model Definitions
Pydantic models define the canonical shapes for recommendations and metadata.

```mermaid
classDiagram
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
+string name
+string[] cuisines
+float rating
+float cost_for_two
+string locality
+string explanation
+int rank
}
class RecommendMeta {
+string prompt_version
+bool degraded
+bool relax_applied
+string empty_reason
}
class RecommendResponse {
+RecommendItem[] items
+string summary
+RecommendMeta meta
}
LlmRecommendationResponse --> LlmRecommendationItem : "contains"
RecommendResponse --> RecommendItem : "contains"
RecommendResponse --> RecommendMeta : "has"
```

**Diagram sources**
- [models.py:6-14](file://src/restaurant_rec/phases/phase3/models.py#L6-L14)
- [models.py:5-24](file://src/restaurant_rec/phases/phase4/models.py#L5-L24)

**Section sources**
- [models.py:6-14](file://src/restaurant_rec/phases/phase3/models.py#L6-L14)
- [models.py:5-24](file://src/restaurant_rec/phases/phase4/models.py#L5-L24)

### Concrete Examples: From Raw LLM Output to Standardized Objects
- Raw LLM output: A string containing a fenced JSON block with a summary and a list of recommendations, each with a restaurant_id, rank, and explanation.
- Extraction: The parser removes fences and parses the first JSON object.
- Validation: The parsed dictionary is validated against LlmRecommendationResponse, ensuring correct types and constraints.
- Merging: Each recommendation is matched to a catalog row by restaurant_id, and fields like cuisines are normalized to lists.
- Final response: A standardized RecommendResponse with items, summary, and metadata.

Example transformations are demonstrated in tests that assert:
- Non-empty summary and recommendations
- All restaurant_id values are from the shortlist
- Ranks are consecutive and ordered

**Section sources**
- [test_groq_integration.py:45-98](file://tests/test_groq_integration.py#L45-L98)
- [test_groq_integration.py:101-149](file://tests/test_groq_integration.py#L101-L149)

## Dependency Analysis
Key dependencies and their roles:
- rank.py depends on:
  - groq_client.py for LLM calls
  - parse.py for JSON extraction
  - models.py for response validation
  - config.py for LLM settings
- recommend.py depends on:
  - filter.py for pre-filtering
  - rank.py for LLM ranking
  - models.py for response shaping
  - config.py for configuration
- env_load.py provides secure API key loading

```mermaid
graph LR
rank_py["rank.py"] --> groq_client_py["groq_client.py"]
rank_py --> parse_py["parse.py"]
rank_py --> models3_py["models.py (phase3)"]
rank_py --> config_py["config.py"]
recommend_py["routes/recommend.py"] --> filter_py["filter.py"]
recommend_py --> rank_py
recommend_py --> models4_py["models.py (phase4)"]
recommend_py --> config_py
groq_client_py --> env_load_py["env_load.py"]
```

**Diagram sources**
- [rank.py:10-12](file://src/restaurant_rec/phases/phase3/rank.py#L10-L12)
- [recommend.py:10-14](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L10-L14)
- [env_load.py:50-54](file://src/restaurant_rec/phases/phase3/env_load.py#L50-L54)

**Section sources**
- [rank.py:10-12](file://src/restaurant_rec/phases/phase3/rank.py#L10-L12)
- [recommend.py:10-14](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L10-L14)
- [env_load.py:50-54](file://src/restaurant_rec/phases/phase3/env_load.py#L50-L54)

## Performance Considerations
- Prompt size and token limits: The system caps max_tokens and top-K to keep prompts concise and responses predictable.
- Deterministic filtering: Phase 2 produces a fixed-size shortlist, reducing variability in downstream processing.
- Minimal parsing overhead: The extraction algorithm performs a single pass to locate braces and parse JSON.
- Batch-friendly design: While individual requests are processed, the same logic applies uniformly across large volumes.
- Logging and fallback: Graceful degradation prevents cascading failures and maintains service availability.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and remedies:
- Missing API key:
  - Symptom: Runtime error indicating missing key
  - Fix: Ensure GROQ_API_KEY or XAI_API_KEY is set in .env or .evn
- Empty LLM response:
  - Symptom: Empty string returned from chat completion
  - Fix: Verify model availability and network connectivity; consider retry logic
- Malformed JSON:
  - Symptom: ValueError from extraction or validation failure
  - Fix: Review system prompt constraints; ensure LLM returns JSON-only output
- Hallucinated restaurant_id:
  - Symptom: Warning logged for unknown ID
  - Fix: Validate IDs against the shortlist; consider stricter filtering
- Degraded mode:
  - Symptom: meta.degraded is true
  - Fix: Investigate LLM call failures; fall back to deterministic ranking

Debugging techniques:
- Inspect raw LLM output before parsing to identify formatting issues
- Validate Pydantic model errors to pinpoint missing or invalid fields
- Log and track meta.empty_reason for empty shortlist scenarios
- Use tests to reproduce and verify expected behavior under controlled conditions

**Section sources**
- [groq_client.py:11-17](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L17)
- [recommend.py:50-56](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L56)
- [recommend.py:65](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L65)
- [test_groq_integration.py:29-41](file://tests/test_groq_integration.py#L29-L41)

## Conclusion
The response parsing and validation pipeline combines robust JSON extraction, strict Pydantic validation, and resilient fallback mechanisms to transform unstructured LLM outputs into standardized recommendation objects. By enforcing constraints at the boundaries and providing clear fallbacks, the system maintains reliability and consistency across diverse inputs and environments.