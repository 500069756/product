# LLM Integration

<cite>
**Referenced Files in This Document**
- [groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [env_load.py](file://src/restaurant_rec/phases/phase3/env_load.py)
- [parse.py](file://src/restaurant_rec/phases/phase3/parse.py)
- [rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [models.py](file://src/restaurant_rec/phases/phase3/models.py)
- [config.py](file://src/restaurant_rec/config.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [models.py](file://src/restaurant_rec/phases/phase4/models.py)
- [config.yaml](file://config.yaml)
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
This document explains the LLM integration for Phase 3 of the restaurant recommendation system. It covers the Groq API client, prompt engineering strategies, response parsing and validation, the ranking algorithm, environment configuration and API key management, and the end-to-end flow from filtered results to final ranked recommendations. It also documents fallback mechanisms, error handling, and practical troubleshooting guidance grounded in the codebase.

## Project Structure
Phase 3 integrates three primary modules:
- Environment and API key management
- Groq client and chat completion
- Prompt construction, LLM invocation, response parsing, and validation

These feed into the FastAPI route that orchestrates filtering (Phase 2) and ranking (Phase 3), returning structured recommendations with a graceful fallback.

```mermaid
graph TB
subgraph "Phase 3"
ENV["env_load.py<br/>Environment loader"]
GROQ["groq_client.py<br/>Chat completion"]
PARSE["parse.py<br/>JSON extraction"]
RANK["rank.py<br/>Prompt + LLM + Validation"]
MODELS["models.py<br/>Pydantic models"]
end
subgraph "Phase 2"
PREF["preferences.py<br/>UserPreferences"]
end
subgraph "Phase 4"
ROUTE["routes/recommend.py<br/>FastAPI endpoint"]
P4MODELS["phase4/models.py<br/>Response models"]
end
CFG["config.py<br/>LlmConfig"]
CONFYAML["config.yaml<br/>YAML config"]
PREF --> RANK
CFG --> RANK
CONFYAML --> CFG
ENV --> GROQ
GROQ --> RANK
PARSE --> RANK
MODELS --> RANK
RANK --> ROUTE
ROUTE --> P4MODELS
```

**Diagram sources**
- [env_load.py:1-54](file://src/restaurant_rec/phases/phase3/env_load.py#L1-L54)
- [groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [models.py:5-31](file://src/restaurant_rec/phases/phase4/models.py#L5-L31)
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- [config.yaml:14-22](file://config.yaml#L14-L22)

**Section sources**
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- [config.yaml:14-22](file://config.yaml#L14-L22)

## Core Components
- Environment and API key management: Loads environment variables from .env/.evn and resolves GROQ/XAI keys.
- Groq client: Creates a Groq client and performs chat completions with configurable model, temperature, and token limits.
- Prompt engineering: Constructs a system message and user payload with explicit JSON schema constraints and top-K limits.
- Response parsing and validation: Strips markdown fences, extracts the first JSON object, and validates against Pydantic models.
- Ranking algorithm: Builds a compact payload from filtered results, invokes the LLM, parses and validates the response, and returns a strongly typed result.
- Route orchestration: Calls the ranking function, handles exceptions, and falls back to a deterministic ranking when LLM fails.

**Section sources**
- [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- [rank.py:14-18](file://src/restaurant_rec/phases/phase3/rank.py#L14-L18)
- [rank.py:45-66](file://src/restaurant_rec/phases/phase3/rank.py#L45-L66)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- [recommend.py:49-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L49-L57)

## Architecture Overview
The end-to-end flow from filtered results to ranked recommendations:

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI /api/v1/recommend"
participant Filter as "Phase 2 Filter"
participant Rank as "Phase 3 rank_shortlist_with_groq"
participant Groq as "Groq API"
participant Parse as "extract_json_object"
participant Models as "Pydantic Validation"
Client->>API : "POST /api/v1/recommend"
API->>Filter : "filter_restaurants(catalog, prefs, config.filter)"
Filter-->>API : "FilterResult(shortlist, empty_reason)"
API->>Rank : "rank_shortlist_with_groq(shortlist, prefs, llm=config.llm)"
Rank->>Rank : "Build system/user messages"
Rank->>Groq : "chat.completions.create(...)"
Groq-->>Rank : "raw JSON string"
Rank->>Parse : "extract_json_object(raw)"
Parse-->>Rank : "dict"
Rank->>Models : "LlmRecommendationResponse.model_validate(dict)"
Models-->>Rank : "LlmRecommendationResponse"
Rank-->>API : "LlmRecommendationResponse"
API->>API : "Fallback if exception"
API-->>Client : "RecommendResponse"
```

**Diagram sources**
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [groq_client.py:20-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L38)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:12-15](file://src/restaurant_rec/phases/phase3/models.py#L12-L15)

## Detailed Component Analysis

### Environment Configuration and API Key Management
- Loads .env and .evn from the project root, preferring the project root over current working directory.
- Supports UTF-8 and UTF-16 encoded files and ignores comments and malformed lines.
- Resolves GROQ_API_KEY or falls back to XAI_API_KEY if present.
- Does not override existing environment variables.

Key behaviors:
- Project root detection via pyproject.toml presence.
- Safe parsing of KEY=VALUE lines with quoting support.
- Non-blocking when files are missing.

**Section sources**
- [env_load.py:11-17](file://src/restaurant_rec/phases/phase3/env_load.py#L11-L17)
- [env_load.py:20-47](file://src/restaurant_rec/phases/phase3/env_load.py#L20-L47)
- [env_load.py:50-54](file://src/restaurant_rec/phases/phase3/env_load.py#L50-L54)

### Groq API Client
- Validates presence of API key and raises a clear runtime error if missing.
- Creates a Groq client with the resolved key.
- Performs chat completion with:
  - Model from LlmConfig
  - Temperature and max_tokens from LlmConfig (with optional override)
  - Returns stripped content or empty string if no content returned

Error handling:
- Raises a descriptive error when the API key is absent.
- Delegates network-level errors to the underlying Groq client.

**Section sources**
- [groq_client.py:11-17](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L17)
- [groq_client.py:20-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L38)

### Prompt Engineering Strategies
- System message constrains the assistant to only recommend restaurants whose IDs appear in the provided list.
- Enforces a single JSON response with a strict schema:
  - summary: one short sentence
  - recommendations: array of objects with restaurant_id, rank, explanation
- Consecutive ranks starting at 1 and capped by top_K.
- Explicit instruction to return JSON only and to match restaurant_id with the input list.

User payload structure:
- user_preferences: location, budget_max_inr, cuisine, min_rating, extras
- restaurants: id, name, cuisines, rating, cost_for_two, locality

Top-K selection:
- Uses min(display_top_k, shortlist length, 5) to cap recommendations.

**Section sources**
- [rank.py:14-18](file://src/restaurant_rec/phases/phase3/rank.py#L14-L18)
- [rank.py:45-63](file://src/restaurant_rec/phases/phase3/rank.py#L45-L63)
- [rank.py:42-44](file://src/restaurant_rec/phases/phase3/rank.py#L42-L44)

### Response Parsing and Validation
- Strips optional markdown fences (including ```json ... ```) and extracts the first JSON object.
- Raises a ValueError if no JSON object is found.
- Validates the parsed dictionary against LlmRecommendationResponse (summary, recommendations).
- Recommendations are validated to ensure rank >= 1 and explanation length constraints.

**Section sources**
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)

### Ranking Algorithm
- Transforms the filtered DataFrame into a compact list of restaurant rows suitable for prompting.
- Builds a JSON payload with user preferences and restaurant candidates.
- Sends a two-message conversation: system (constraints and schema) and user (payload + JSON-only instruction).
- Invokes chat_completion with constrained max_tokens.
- Parses and validates the response into a strongly typed model.

```mermaid
flowchart TD
Start(["Start rank_shortlist_with_groq"]) --> TopK["Compute top_K = min(display_top_k, len(shortlist), 5)"]
TopK --> Rows["Transform DataFrame to rows for prompt"]
Rows --> Payload["Build payload: user_preferences + restaurants"]
Payload --> Messages["Compose system + user messages"]
Messages --> CallLLM["Call chat_completion(...)"]
CallLLM --> Parse["extract_json_object(raw)"]
Parse --> Validate["LlmRecommendationResponse.model_validate(data)"]
Validate --> End(["Return LlmRecommendationResponse"])
```

**Diagram sources**
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:12-15](file://src/restaurant_rec/phases/phase3/models.py#L12-L15)

**Section sources**
- [rank.py:20-33](file://src/restaurant_rec/phases/phase3/rank.py#L20-L33)
- [rank.py:41-66](file://src/restaurant_rec/phases/phase3/rank.py#L41-L66)

### Relationship Between Filtered Results and LLM Processing
- Phase 2 produces a shortlist and an empty_reason if none remain.
- Phase 3 consumes only the shortlist; if empty, the route returns early with a summary mapped from empty_reason.
- If the shortlist is non-empty, Phase 3 runs the ranking algorithm and merges results back with the catalog to enrich fields.

**Section sources**
- [recommend.py:35-47](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L35-L47)
- [recommend.py:49-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L49-L94)

### Route Orchestration and Fallback Mechanisms
- On LLM failure, logs the exception and returns a fallback response:
  - Sorts the shortlist by rating
  - Produces top_K items with a deterministic explanation
  - Marks degraded mode in metadata

Additionally, the route warns on hallucinated restaurant IDs and skips them.

**Section sources**
- [recommend.py:49-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L49-L57)
- [recommend.py:96-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L96-L125)
- [recommend.py:62-66](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L62-L66)

## Dependency Analysis
- LlmConfig drives model, temperature, max_tokens, prompt_version, and display_top_k.
- UserPreferences defines the user intent consumed by the ranking function.
- The route depends on the ranking function and returns a structured response model.

```mermaid
graph LR
LlmCfg["LlmConfig (config.py)"] --> Rank["rank_shortlist_with_groq (rank.py)"]
Pref["UserPreferences (preferences.py)"] --> Rank
Env["env_load.groq_api_key (env_load.py)"] --> Groq["chat_completion (groq_client.py)"]
Groq --> Rank
Parse["extract_json_object (parse.py)"] --> Rank
Rank --> Models["LlmRecommendationResponse (models.py)"]
Models --> Route["FastAPI route (recommend.py)"]
Route --> P4Models["RecommendResponse (phase4/models.py)"]
```

**Diagram sources**
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [env_load.py:50-54](file://src/restaurant_rec/phases/phase3/env_load.py#L50-L54)
- [groq_client.py:20-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L38)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:12-15](file://src/restaurant_rec/phases/phase3/models.py#L12-L15)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [models.py:21-25](file://src/restaurant_rec/phases/phase4/models.py#L21-L25)

**Section sources**
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)

## Performance Considerations
- Token limits: The ranking function caps max_tokens to avoid oversized prompts and reduce latency.
- Top-K capping: Limits the number of recommendations to minimize LLM cost and latency.
- Deterministic fallback: When LLM fails, the route returns a quick, deterministic ranking based on rating.
- Configurable timeouts: LlmConfig includes a request timeout to bound request duration.

Recommendations:
- Monitor token usage per prompt and adjust max_tokens accordingly.
- Keep display_top_k aligned with user expectations and downstream rendering costs.
- Consider caching or rate limiting at the application level if repeated requests occur.

**Section sources**
- [rank.py:42-44](file://src/restaurant_rec/phases/phase3/rank.py#L42-L44)
- [rank.py:64](file://src/restaurant_rec/phases/phase3/rank.py#L64)
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)

## Troubleshooting Guide
Common issues and remedies:
- Missing API key
  - Symptom: Runtime error indicating missing API key.
  - Fix: Set GROQ_API_KEY or XAI_API_KEY in .env or .evn at the project root.
  - Evidence: [groq_client.py:13-16](file://src/restaurant_rec/phases/phase3/groq_client.py#L13-L16), [env_load.py:50-54](file://src/restaurant_rec/phases/phase3/env_load.py#L50-L54)

- Empty or malformed LLM output
  - Symptom: ValueError indicating no JSON object found.
  - Fix: Ensure the system message enforces JSON-only output and the user payload is valid JSON.
  - Evidence: [parse.py:16-18](file://src/restaurant_rec/phases/phase3/parse.py#L16-L18), [rank.py:61](file://src/restaurant_rec/phases/phase3/rank.py#L61)

- LLM exception during recommendation
  - Symptom: Route logs an exception and returns fallback recommendations.
  - Fix: Retry after verifying connectivity and quota; review logs for transient errors.
  - Evidence: [recommend.py:50-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L57)

- Hallucinated restaurant ID
  - Symptom: Warning logged for unknown restaurant_id; item skipped.
  - Fix: Verify IDs originate from the shortlist; ensure filtering is applied before ranking.
  - Evidence: [recommend.py:62-66](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L62-L66)

- Live integration tests
  - Run targeted tests to validate connectivity and JSON ranking behavior.
  - Evidence: [test_groq_integration.py:29-42](file://tests/test_groq_integration.py#L29-L42), [test_groq_integration.py:44-98](file://tests/test_groq_integration.py#L44-L98), [test_groq_integration.py:100-150](file://tests/test_groq_integration.py#L100-L150)

**Section sources**
- [groq_client.py:13-16](file://src/restaurant_rec/phases/phase3/groq_client.py#L13-L16)
- [env_load.py:50-54](file://src/restaurant_rec/phases/phase3/env_load.py#L50-L54)
- [parse.py:16-18](file://src/restaurant_rec/phases/phase3/parse.py#L16-L18)
- [rank.py:61](file://src/restaurant_rec/phases/phase3/rank.py#L61)
- [recommend.py:50-57](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L57)
- [recommend.py:62-66](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L62-L66)
- [test_groq_integration.py:29-42](file://tests/test_groq_integration.py#L29-L42)
- [test_groq_integration.py:44-98](file://tests/test_groq_integration.py#L44-L98)
- [test_groq_integration.py:100-150](file://tests/test_groq_integration.py#L100-L150)

## Conclusion
Phase 3’s LLM integration centers on a robust environment loader, a concise Groq client wrapper, a strict JSON-constrained prompt, resilient parsing and validation, and a deterministic fallback. Together, these components deliver reliable, ranked recommendations while gracefully handling failures and maintaining strong typing across the pipeline.

## Appendices

### Configuration Reference
- LlmConfig fields used by Phase 3:
  - provider, model, temperature, max_tokens, request_timeout_seconds, prompt_version, display_top_k

- Example YAML configuration:
  - Provider, model, temperature, max_tokens, request_timeout_seconds, prompt_version, display_top_k

**Section sources**
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- [config.yaml:14-22](file://config.yaml#L14-L22)