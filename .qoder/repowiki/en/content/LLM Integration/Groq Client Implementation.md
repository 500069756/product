# Groq Client Implementation

<cite>
**Referenced Files in This Document**
- [config.py](file://src/restaurant_rec/config.py)
- [env_load.py](file://src/restaurant_rec/phases/phase3/env_load.py)
- [groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [parse.py](file://src/restaurant_rec/phases/phase3/parse.py)
- [models.py](file://src/restaurant_rec/phases/phase3/models.py)
- [app.py](file://src/restaurant_rec/phases/phase4/app.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [deps.py](file://src/restaurant_rec/phases/phase4/deps.py)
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
8. [Security Considerations](#security-considerations)
9. [Troubleshooting Guide](#troubleshooting-guide)
10. [Conclusion](#conclusion)

## Introduction
This document provides comprehensive technical documentation for the Groq client implementation within the restaurant recommendation system. It covers client initialization, API key management, authentication mechanisms, and the chat completion function that handles Large Language Model (LLM) requests. The documentation explains how LlmConfig integrates with client configuration, outlines security considerations for API key storage, and provides troubleshooting guidance for common initialization and runtime issues.

## Project Structure
The Groq client implementation spans several modules:
- Configuration and environment loading: LlmConfig and environment variable handling
- Client creation and chat completion: Groq client wrapper
- Recommendation pipeline: orchestration of filtering and ranking
- API integration: FastAPI endpoints that utilize the Groq client
- Testing: integration tests validating client behavior

```mermaid
graph TB
subgraph "Configuration Layer"
CFG["config.py<br/>LlmConfig, AppConfig"]
ENV["env_load.py<br/>Environment loading"]
YAML["config.yaml<br/>YAML configuration"]
end
subgraph "Client Layer"
GC["groq_client.py<br/>get_client(), chat_completion()"]
PARSE["parse.py<br/>extract_json_object()"]
MODELS["models.py<br/>LlmRecommendationItem, LlmRecommendationResponse"]
end
subgraph "Pipeline Layer"
RANK["rank.py<br/>rank_shortlist_with_groq()"]
end
subgraph "API Layer"
APP["app.py<br/>FastAPI app lifecycle"]
RECOMMEND["routes/recommend.py<br/>/api/v1/recommend endpoint"]
DEPS["deps.py<br/>Dependency injection"]
end
CFG --> GC
ENV --> GC
YAML --> CFG
GC --> RANK
RANK --> PARSE
RANK --> MODELS
APP --> RECOMMEND
DEPS --> RECOMMEND
RECOMMEND --> RANK
```

**Diagram sources**
- [config.py:26-45](file://src/restaurant_rec/config.py#L26-L45)
- [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- [app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [config.yaml:14-21](file://config.yaml#L14-L21)

**Section sources**
- [config.py:26-45](file://src/restaurant_rec/config.py#L26-L45)
- [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- [app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [config.yaml:14-21](file://config.yaml#L14-L21)

## Core Components
This section documents the primary components involved in Groq client functionality and their roles in the recommendation pipeline.

- LlmConfig: Defines LLM provider, model, temperature, token limits, timeouts, prompt version, and display preferences. It serves as the central configuration object for LLM behavior.
- Environment loader: Loads environment variables from .env and .evn files and provides a unified API key retrieval mechanism.
- Groq client wrapper: Creates a Groq client instance using the validated API key and exposes a chat completion function with configurable parameters.
- Recommendation pipeline: Orchestrates filtering and ranking, invoking the Groq client for LLM-powered recommendations.
- API integration: FastAPI routes that depend on configuration and catalog data, integrating the recommendation pipeline.

Key implementation references:
- LlmConfig definition and defaults: [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- Environment loading and API key retrieval: [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- Client creation and chat completion: [groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- Ranking orchestration: [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- JSON parsing for structured outputs: [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- Response models: [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- API application lifecycle: [app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)
- Recommendation endpoint: [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)

**Section sources**
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- [app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)

## Architecture Overview
The Groq client architecture follows a layered design:
- Configuration layer: Provides typed configuration objects and loads environment variables.
- Client layer: Wraps the external Groq SDK with internal convenience functions.
- Pipeline layer: Implements recommendation logic using the client.
- API layer: Exposes endpoints that depend on configuration and catalog data.

```mermaid
sequenceDiagram
participant Client as "Client"
participant API as "FastAPI Route"
participant Config as "AppConfig"
participant Catalog as "Catalog DataFrame"
participant Rank as "rank_shortlist_with_groq"
participant Groq as "chat_completion"
participant Env as "get_client"
participant SDK as "Groq SDK"
Client->>API : POST /api/v1/recommend
API->>Config : get_config()
API->>Catalog : get_catalog()
API->>Rank : rank_shortlist_with_groq(shortlist, prefs, llm)
Rank->>Groq : chat_completion(messages, llm, max_tokens)
Groq->>Env : get_client()
Env->>Env : groq_api_key()
Env->>SDK : Groq(api_key)
SDK-->>Groq : client instance
Groq->>SDK : chat.completions.create(...)
SDK-->>Groq : response
Groq-->>Rank : content
Rank-->>API : LlmRecommendationResponse
API-->>Client : RecommendResponse
```

**Diagram sources**
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [config.py:40-45](file://src/restaurant_rec/config.py#L40-L45)

**Section sources**
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [config.py:40-45](file://src/restaurant_rec/config.py#L40-L45)

## Detailed Component Analysis

### LlmConfig and Client Configuration Relationship
LlmConfig defines the LLM behavior and is consumed by the client wrapper and recommendation pipeline. The configuration supports:
- Provider selection (Groq)
- Model identifier
- Temperature for randomness
- Maximum tokens for generation
- Request timeout
- Prompt version
- Display top-k recommendations

The client wrapper reads LlmConfig to configure chat completion requests. When not explicitly provided, a default LlmConfig is used.

```mermaid
classDiagram
class LlmConfig {
+string provider
+string model
+float temperature
+int max_tokens
+int request_timeout_seconds
+string prompt_version
+int display_top_k
}
class AppConfig {
+PathsConfig paths
+DatasetConfig dataset
+FilterConfig filter
+LlmConfig llm
+ApiConfig api
}
class GroqClientWrapper {
+get_client() Groq
+chat_completion(messages, llm, max_tokens) string
}
class EnvironmentLoader {
+load_project_dotenv() void
+groq_api_key() string?
}
AppConfig --> LlmConfig : "contains"
GroqClientWrapper --> LlmConfig : "uses"
GroqClientWrapper --> EnvironmentLoader : "depends on"
```

**Diagram sources**
- [config.py:26-45](file://src/restaurant_rec/config.py#L26-L45)
- [groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)

**Section sources**
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- [config.py:40-45](file://src/restaurant_rec/config.py#L40-L45)
- [groq_client.py:20-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L38)
- [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)

### Client Initialization and Authentication
The client initialization process validates the presence of an API key and raises a clear error if missing. The environment loader supports both standard and alternative environment variable names for Groq keys.

```mermaid
flowchart TD
Start(["Initialize Groq Client"]) --> LoadEnv["Load project .env/.evn"]
LoadEnv --> GetKey["Retrieve GROQ_API_KEY or XAI_API_KEY"]
GetKey --> HasKey{"API key present?"}
HasKey --> |No| RaiseError["Raise RuntimeError with guidance"]
HasKey --> |Yes| CreateClient["Instantiate Groq client with api_key"]
CreateClient --> Ready(["Client Ready"])
RaiseError --> End(["Initialization Failed"])
Ready --> End
```

**Diagram sources**
- [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [groq_client.py:11-18](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L18)

**Section sources**
- [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [groq_client.py:11-18](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L18)

### Chat Completion Function
The chat completion function accepts a list of message dictionaries, an optional LlmConfig, and an optional max_tokens override. It constructs a request using the configured parameters and returns the extracted content from the first choice.

```mermaid
sequenceDiagram
participant Caller as "Caller"
participant Wrapper as "chat_completion"
participant Client as "Groq Client"
participant SDK as "Groq SDK"
Caller->>Wrapper : chat_completion(messages, llm?, max_tokens?)
Wrapper->>Wrapper : cfg = llm or LlmConfig()
Wrapper->>Client : get_client()
Client->>SDK : Groq(api_key)
SDK-->>Client : client
Wrapper->>SDK : chat.completions.create(model, messages, temperature, max_tokens)
SDK-->>Wrapper : response
Wrapper->>Wrapper : choice = resp.choices[0]
Wrapper-->>Caller : choice.message.content.strip() or ""
```

**Diagram sources**
- [groq_client.py:20-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L38)

**Section sources**
- [groq_client.py:20-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L20-L38)

### Recommendation Pipeline Integration
The ranking function composes a system message and user payload, then invokes the chat completion function. It parses the resulting JSON and validates it against the expected Pydantic model.

```mermaid
flowchart TD
Start(["rank_shortlist_with_groq"]) --> BuildPrompt["Build system and user messages"]
BuildPrompt --> CallChat["Call chat_completion(messages, llm, max_tokens)"]
CallChat --> ParseJSON["Extract JSON from response"]
ParseJSON --> ValidateModel["Validate against LlmRecommendationResponse"]
ValidateModel --> ReturnResp["Return LlmRecommendationResponse"]
ReturnResp --> End(["Done"])
```

**Diagram sources**
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:12-15](file://src/restaurant_rec/phases/phase3/models.py#L12-L15)

**Section sources**
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:12-15](file://src/restaurant_rec/phases/phase3/models.py#L12-L15)

### API Endpoint Integration
The FastAPI route orchestrates filtering and ranking, with graceful degradation if LLM calls fail. It depends on configuration and catalog data injected via dependency functions.

```mermaid
sequenceDiagram
participant Client as "Client"
participant Router as "/api/v1/recommend"
participant Deps as "Dependencies"
participant Filter as "filter_restaurants"
participant Rank as "rank_shortlist_with_groq"
Client->>Router : POST /api/v1/recommend
Router->>Deps : get_config(), get_catalog()
Router->>Filter : filter_restaurants(catalog, prefs, filter_config)
alt Shortlist empty
Router-->>Client : Empty response with meta
else Shortlist not empty
Router->>Rank : rank_shortlist_with_groq(shortlist, prefs, llm)
alt LLM fails
Router-->>Client : Fallback sorted shortlist with degraded flag
else LLM succeeds
Router-->>Client : Merged recommendations with meta
end
end
```

**Diagram sources**
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)

**Section sources**
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)

## Dependency Analysis
The Groq client implementation exhibits clear separation of concerns:
- Configuration dependencies: LlmConfig and AppConfig define behavior and defaults.
- Environment dependencies: Environment loader provides API key resolution.
- External SDK dependencies: Groq SDK is encapsulated within the client wrapper.
- Internal dependencies: Ranking and parsing modules depend on the client wrapper.

```mermaid
graph LR
CFG["config.py"] --> GC["groq_client.py"]
ENV["env_load.py"] --> GC
GC --> RANK["rank.py"]
RANK --> PARSE["parse.py"]
RANK --> MODELS["models.py"]
APP["app.py"] --> RECOMMEND["routes/recommend.py"]
RECOMMEND --> RANK
DEPS["deps.py"] --> RECOMMEND
YAML["config.yaml"] --> CFG
```

**Diagram sources**
- [config.py:26-45](file://src/restaurant_rec/config.py#L26-L45)
- [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- [app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [config.yaml:14-21](file://config.yaml#L14-L21)

**Section sources**
- [config.py:26-45](file://src/restaurant_rec/config.py#L26-L45)
- [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [groq_client.py:11-38](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L38)
- [rank.py:36-67](file://src/restaurant_rec/phases/phase3/rank.py#L36-L67)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [models.py:6-15](file://src/restaurant_rec/phases/phase3/models.py#L6-L15)
- [app.py:19-71](file://src/restaurant_rec/phases/phase4/app.py#L19-L71)
- [recommend.py:29-94](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L94)
- [deps.py:9-17](file://src/restaurant_rec/phases/phase4/deps.py#L9-L17)
- [config.yaml:14-21](file://config.yaml#L14-L21)

## Performance Considerations
- Token limits: Configure max_tokens appropriately to balance response quality and cost. The ranking function caps tokens to a safe upper bound when invoking chat completion.
- Timeout configuration: LlmConfig includes a request timeout setting that can be tuned for network conditions.
- Model selection: Choose a model that balances speed and quality for the recommendation workload.
- Structured output parsing: The JSON extraction logic ensures robust parsing of LLM responses, reducing downstream processing overhead.

[No sources needed since this section provides general guidance]

## Security Considerations
- API key storage: The environment loader supports both standard and alternative environment variable names for Groq keys. Store API keys in project root .env or .evn files to prevent exposure in logs or code repositories.
- Environment precedence: The loader merges simple key-value files and avoids overriding existing environment variables, preventing accidental credential leakage.
- Error messaging: The client raises explicit errors when API keys are missing, guiding users to set credentials without exposing sensitive information.
- CORS configuration: The API application sets CORS origins from configuration, ensuring secure cross-origin access policies.

**Section sources**
- [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [groq_client.py:11-18](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L18)
- [app.py:47-54](file://src/restaurant_rec/phases/phase4/app.py#L47-L54)

## Troubleshooting Guide
Common initialization and runtime issues:

- Missing API key:
  - Symptom: RuntimeError indicating missing API key during client initialization.
  - Resolution: Set GROQ_API_KEY or XAI_API_KEY in .env or .evn at project root. Verify environment loading by checking the environment loader behavior.
  - References: [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54), [groq_client.py:11-18](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L18)

- Network failures or timeouts:
  - Symptom: Exceptions raised during chat completion or ranking.
  - Resolution: Increase request timeout in LlmConfig, retry with reduced token limits, and verify network connectivity. The API route includes a fallback mechanism that returns a sorted shortlist when LLM calls fail.
  - References: [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34), [recommend.py:50-56](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L56)

- Rate limiting:
  - Symptom: API responses indicating rate limit exceeded or throttled requests.
  - Resolution: Reduce request frequency, increase timeout, or adjust model/token settings. Monitor API quotas and consider caching or batching strategies.
  - References: [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)

- Structured output parsing errors:
  - Symptom: ValueError indicating no JSON object found in model output.
  - Resolution: Adjust prompts to enforce JSON-only responses and ensure the LLM adheres to the expected format. Validate the parsing logic and consider adding retry logic with stricter prompts.
  - References: [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)

- Integration testing:
  - Use the provided integration tests to validate client behavior end-to-end. These tests skip when no API key is present and demonstrate proper configuration and error handling.
  - References: [test_groq_integration.py:24-42](file://tests/test_groq_integration.py#L24-L42), [test_groq_integration.py:44-98](file://tests/test_groq_integration.py#L44-L98), [test_groq_integration.py:100-150](file://tests/test_groq_integration.py#L100-L150)

**Section sources**
- [env_load.py:41-54](file://src/restaurant_rec/phases/phase3/env_load.py#L41-L54)
- [groq_client.py:11-18](file://src/restaurant_rec/phases/phase3/groq_client.py#L11-L18)
- [config.py:26-34](file://src/restaurant_rec/config.py#L26-L34)
- [recommend.py:50-56](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L50-L56)
- [parse.py:8-19](file://src/restaurant_rec/phases/phase3/parse.py#L8-L19)
- [test_groq_integration.py:24-42](file://tests/test_groq_integration.py#L24-L42)
- [test_groq_integration.py:44-98](file://tests/test_groq_integration.py#L44-L98)
- [test_groq_integration.py:100-150](file://tests/test_groq_integration.py#L100-L150)

## Conclusion
The Groq client implementation provides a robust, configurable interface for LLM-powered restaurant recommendations. It integrates tightly with the application’s configuration system, supports flexible environment-based API key management, and offers structured output parsing for reliable recommendation generation. The API layer includes graceful fallback mechanisms to ensure system resilience under various failure modes. Proper configuration, security practices, and monitoring are essential for maintaining reliable performance and user satisfaction.

[No sources needed since this section summarizes without analyzing specific files]