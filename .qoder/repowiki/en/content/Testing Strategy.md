# Testing Strategy

<cite>
**Referenced Files in This Document**
- [tests/test_phase1.py](file://tests/test_phase1.py)
- [tests/test_phase2.py](file://tests/test_phase2.py)
- [tests/test_groq_integration.py](file://tests/test_groq_integration.py)
- [src/restaurant_rec/phases/phase1/pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [src/restaurant_rec/phases/phase1/ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)
- [src/restaurant_rec/phases/phase1/cli.py](file://src/restaurant_rec/phases/phase1/cli.py)
- [src/restaurant_rec/phases/phase2/filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [src/restaurant_rec/phases/phase3/groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [src/restaurant_rec/phases/phase3/rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [src/restaurant_rec/phases/phase3/env_load.py](file://src/restaurant_rec/phases/phase3/env_load.py)
- [src/restaurant_rec/config.py](file://src/restaurant_rec/config.py)
- [pyproject.toml](file://pyproject.toml)
- [config.yaml](file://config.yaml)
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
This document defines a comprehensive testing strategy for the restaurant recommendation system. It covers unit testing with pytest, test organization by phase, coverage for data ingestion/validation, filtering logic, and LLM integration. It explains mock strategies for external services (Groq API and Hugging Face datasets), provides concrete examples from existing test files, outlines integration testing approaches, and includes performance testing guidelines. It also documents environment configuration, continuous integration setup, debugging techniques, and best practices for writing reliable tests.

## Project Structure
The repository is organized into:
- src/restaurant_rec/phases: Implementation of four processing phases (ingest, catalog loading, filtering, ranking)
- tests/: Unit and integration tests
- config.yaml: Application configuration
- pyproject.toml: Project metadata, dev dependencies, and pytest configuration

```mermaid
graph TB
subgraph "Tests"
T1["tests/test_phase1.py"]
T2["tests/test_phase2.py"]
T3["tests/test_groq_integration.py"]
end
subgraph "Phase 1"
P1A["phase1/ingest.py"]
P1B["phase1/pipeline.py"]
P1C["phase1/cli.py"]
end
subgraph "Phase 2"
P2A["phase2/filter.py"]
end
subgraph "Phase 3"
P3A["phase3/groq_client.py"]
P3B["phase3/rank.py"]
P3C["phase3/env_load.py"]
end
subgraph "Config"
CFG["config.py"]
YML["config.yaml"]
end
T1 --> P1A
T1 --> P1B
T2 --> P2A
T3 --> P3A
T3 --> P3B
P1A --> CFG
P1B --> CFG
P2A --> CFG
P3A --> CFG
P3B --> CFG
P3C --> YML
```

**Diagram sources**
- [tests/test_phase1.py](file://tests/test_phase1.py)
- [tests/test_phase2.py](file://tests/test_phase2.py)
- [tests/test_groq_integration.py](file://tests/test_groq_integration.py)
- [src/restaurant_rec/phases/phase1/ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)
- [src/restaurant_rec/phases/phase1/pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [src/restaurant_rec/phases/phase1/cli.py](file://src/restaurant_rec/phases/phase1/cli.py)
- [src/restaurant_rec/phases/phase2/filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [src/restaurant_rec/phases/phase3/groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [src/restaurant_rec/phases/phase3/rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [src/restaurant_rec/phases/phase3/env_load.py](file://src/restaurant_rec/phases/phase3/env_load.py)
- [src/restaurant_rec/config.py](file://src/restaurant_rec/config.py)
- [config.yaml](file://config.yaml)

**Section sources**
- [pyproject.toml](file://pyproject.toml)
- [config.yaml](file://config.yaml)

## Core Components
- Phase 1 ingestion and validation: Loads Hugging Face dataset, transforms rows, validates records, deduplicates IDs, writes Parquet and manifest.
- Phase 2 filtering: Applies location/cuisine/rating/budget filters deterministically, supports rating relaxation, sorts candidates, and caps shortlist size.
- Phase 3 ranking: Builds a structured prompt for Groq, invokes chat completion, parses JSON response, and returns ranked recommendations.
- Configuration: Centralized configuration via Pydantic models for paths, dataset, filters, LLM, and API settings.

Key testing areas:
- Data pipeline validation and round-trip Parquet serialization
- Filtering logic edge cases and deterministic sorting
- LLM integration end-to-end with live API and structured parsing

**Section sources**
- [src/restaurant_rec/phases/phase1/pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [src/restaurant_rec/phases/phase1/ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)
- [src/restaurant_rec/phases/phase2/filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [src/restaurant_rec/phases/phase3/rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [src/restaurant_rec/config.py](file://src/restaurant_rec/config.py)

## Architecture Overview
The testing strategy aligns with the four-phase architecture. Tests are grouped by phase and include unit tests for pure logic and integration tests for external services.

```mermaid
graph TB
subgraph "Unit Tests"
U1["tests/test_phase1.py"]
U2["tests/test_phase2.py"]
end
subgraph "Integration Tests"
I1["tests/test_groq_integration.py"]
end
subgraph "Phase 1"
D1["Hugging Face Dataset"]
V1["Validation"]
W1["Parquet Write"]
end
subgraph "Phase 2"
F1["Filter + Sort"]
end
subgraph "Phase 3"
G1["Groq Client"]
R1["JSON Parse"]
end
U1 --> V1
U1 --> W1
U2 --> F1
I1 --> G1
I1 --> R1
D1 --> V1
```

**Diagram sources**
- [tests/test_phase1.py](file://tests/test_phase1.py)
- [tests/test_phase2.py](file://tests/test_phase2.py)
- [tests/test_groq_integration.py](file://tests/test_groq_integration.py)
- [src/restaurant_rec/phases/phase1/ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)
- [src/restaurant_rec/phases/phase2/filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [src/restaurant_rec/phases/phase3/groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [src/restaurant_rec/phases/phase3/rank.py](file://src/restaurant_rec/phases/phase3/rank.py)

## Detailed Component Analysis

### Phase 1: Data Pipeline Validation and Round-Trip
Coverage focuses on:
- Parsing and normalization helpers
- Record validation and error classification
- Stable ID generation and disambiguation
- Parquet round-trip column correctness

Test examples and patterns:
- Rating, cost, and cuisine parsing assertions
- Address-to-city extraction and locality inference
- Validation error code for missing name
- Deterministic stable ID length and equality
- Duplicate ID disambiguation
- Parquet column presence and type correctness

Mock strategies for external services:
- Replace Hugging Face dataset loading with an in-memory DataFrame fixture to avoid network calls and enforce deterministic tests.
- Stub environment-side effects (manifest writing) behind a dry-run flag or patch the write operation.

```mermaid
flowchart TD
Start(["Ingest Pipeline Entry"]) --> LoadHF["Load HF Dataset"]
LoadHF --> ToDF["Convert to Pandas DataFrame"]
ToDF --> ForEachRow["Iterate Rows"]
ForEachRow --> Map["Map to Canonical Record"]
Map --> Validate["Validate Record"]
Validate --> Drop{"Validation Passes?"}
Drop --> |No| CountDrop["Increment Drop Counter"]
CountDrop --> ForEachRow
Drop --> |Yes| Collect["Collect Records"]
Collect --> Dedup["Disambiguate Duplicate IDs"]
Dedup --> WriteParquet["Write Parquet + Manifest"]
WriteParquet --> End(["Ingest Report"])
```

**Diagram sources**
- [src/restaurant_rec/phases/phase1/pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [src/restaurant_rec/phases/phase1/ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)

**Section sources**
- [tests/test_phase1.py](file://tests/test_phase1.py)
- [src/restaurant_rec/phases/phase1/pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [src/restaurant_rec/phases/phase1/ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)

### Phase 2: Filtering Logic and Determinism
Coverage focuses on:
- Location/cuisine/rating/budget masks and combinations
- Deterministic sorting by rating and votes
- Shortlist cap and relaxation behavior
- Empty reasons for no-match scenarios

Test examples and patterns:
- Preference parsing for cuisines as string vs list
- No-match conditions: location, cuisine, rating, budget
- Strict budget exclusion for unknown cost_for_two
- Sorting and capping behavior with configurable candidate limit
- Locality matching with normalization and case-insensitive keys
- Rating relaxation toggle and delta adjustment

```mermaid
flowchart TD
StartF(["Filter Entry"]) --> LocMask["Locality Mask"]
LocMask --> LocEmpty{"Any matches?"}
LocEmpty --> |No| ReturnLoc["Return NO_LOCALITY_MATCH"]
LocEmpty --> |Yes| CuisineMask["Cuisine Mask"]
CuisineMask --> CuisineEmpty{"Any matches?"}
CuisineEmpty --> |No| ReturnCuisine["Return NO_CUISINE_MATCH"]
CuisineEmpty --> |Yes| RatingMask["Rating Mask"]
RatingMask --> RatingEmpty{"Any matches?"}
RatingEmpty --> |No| Relax{"Relax Enabled?"}
Relax --> |Yes| RecalcRelaxed["Recompute with relaxed threshold"]
Relax --> |No| ReturnRating["Return NO_RATING_MATCH"]
RecalcRelaxed --> RatingEmpty2{"Matches after relax?"}
RatingEmpty2 --> |No| ReturnRating2["Return NO_RATING_MATCH"]
RatingEmpty2 --> |Yes| BudgetMask["Budget Mask"]
ReturnLoc --> EndF(["FilterResult"])
ReturnCuisine --> EndF
ReturnRating --> EndF
ReturnRating2 --> EndF
BudgetMask --> BudgetEmpty{"Any matches?"}
BudgetEmpty --> |No| ReturnBudget["Return NO_BUDGET_MATCH"]
BudgetEmpty --> |Yes| SortCap["Sort by Rating & Votes<br/>Cap to Max Candidates"]
SortCap --> EndF
```

**Diagram sources**
- [src/restaurant_rec/phases/phase2/filter.py](file://src/restaurant_rec/phases/phase2/filter.py)

**Section sources**
- [tests/test_phase2.py](file://tests/test_phase2.py)
- [src/restaurant_rec/phases/phase2/filter.py](file://src/restaurant_rec/phases/phase2/filter.py)

### Phase 3: LLM Integration and Structured Parsing
Coverage focuses on:
- Environment-driven API key loading
- Chat completion invocation with model parameters
- End-to-end ranking with structured JSON extraction
- Constraints on recommendations (IDs, ranks, explanations)

Test examples and patterns:
- Live Groq API connectivity check with minimal prompt
- Small shortlist JSON ranking with explicit assertions on summary, recommendations, and ordering
- End-to-end workflow: filter then rank, ensuring recommendations only reference shortlisted IDs

Mock strategies for external services:
- Patch the Groq client initialization and chat completion to return controlled responses.
- Use a small synthetic shortlist and preferences to validate parsing and ranking logic without network calls.

```mermaid
sequenceDiagram
participant Test as "Test Case"
participant Rank as "rank_shortlist_with_groq"
participant Client as "chat_completion"
participant Groq as "Groq API"
Test->>Rank : "Build payload with user prefs + shortlist"
Rank->>Client : "messages, llm config"
Client->>Groq : "Chat Completions"
Groq-->>Client : "Raw response"
Client-->>Rank : "Stripped content"
Rank->>Rank : "Extract JSON object"
Rank-->>Test : "LlmRecommendationResponse"
```

**Diagram sources**
- [src/restaurant_rec/phases/phase3/rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [src/restaurant_rec/phases/phase3/groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)

**Section sources**
- [tests/test_groq_integration.py](file://tests/test_groq_integration.py)
- [src/restaurant_rec/phases/phase3/rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [src/restaurant_rec/phases/phase3/groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [src/restaurant_rec/phases/phase3/env_load.py](file://src/restaurant_rec/phases/phase3/env_load.py)

## Dependency Analysis
- Tests depend on phase modules for pure functions and classes.
- Phase 1 depends on configuration for dataset identifiers and output paths.
- Phase 2 depends on configuration for filter limits and relaxation behavior.
- Phase 3 depends on configuration for LLM model parameters and environment loading for API keys.

```mermaid
graph LR
TP1["tests/test_phase1.py"] --> P1I["phase1/ingest.py"]
TP1 --> P1P["phase1/pipeline.py"]
TP2["tests/test_phase2.py"] --> P2F["phase2/filter.py"]
TG["tests/test_groq_integration.py"] --> P3G["phase3/groq_client.py"]
TG --> P3R["phase3/rank.py"]
P1I --> CFG["config.py"]
P1P --> CFG
P2F --> CFG
P3G --> CFG
P3R --> CFG
P3E["phase3/env_load.py"] --> YML["config.yaml"]
```

**Diagram sources**
- [tests/test_phase1.py](file://tests/test_phase1.py)
- [tests/test_phase2.py](file://tests/test_phase2.py)
- [tests/test_groq_integration.py](file://tests/test_groq_integration.py)
- [src/restaurant_rec/phases/phase1/ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)
- [src/restaurant_rec/phases/phase1/pipeline.py](file://src/restaurant_rec/phases/phase1/pipeline.py)
- [src/restaurant_rec/phases/phase2/filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [src/restaurant_rec/phases/phase3/groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [src/restaurant_rec/phases/phase3/rank.py](file://src/restaurant_rec/phases/phase3/rank.py)
- [src/restaurant_rec/phases/phase3/env_load.py](file://src/restaurant_rec/phases/phase3/env_load.py)
- [src/restaurant_rec/config.py](file://src/restaurant_rec/config.py)
- [config.yaml](file://config.yaml)

**Section sources**
- [pyproject.toml](file://pyproject.toml)
- [src/restaurant_rec/config.py](file://src/restaurant_rec/config.py)

## Performance Considerations
- Prefer synthetic fixtures over real datasets to keep tests fast and deterministic.
- Use small shortlists for ranking tests to reduce latency while validating logic.
- Avoid repeated environment loading in tests; reuse fixtures or patch environment access.
- For ingestion tests, consider dry-run mode to skip file I/O and focus on transformation and validation logic.
- Parameterize tests to cover boundary conditions efficiently (e.g., near thresholds for budget and rating).

## Troubleshooting Guide
Common issues and resolutions:
- Missing API key for Groq: Tests marked with the Groq marker will skip if the key is absent. Ensure environment variables are loaded from .env/.evn or set in the environment.
- Configuration path resolution: Verify config.yaml exists and paths are resolvable; otherwise, defaults apply.
- Catalog file validation: When testing catalog loading, ensure required columns are present and schema matches expectations.
- Environment variable precedence: The environment loader merges simple key=value files and does not override existing environment variables.

Debugging techniques:
- Run targeted tests with markers to isolate Groq-dependent tests.
- Add verbose logging to see intermediate steps (e.g., filter shortlist sizes, drop counts).
- Use pytest fixtures to inject controlled data and configurations.

**Section sources**
- [tests/test_groq_integration.py](file://tests/test_groq_integration.py)
- [src/restaurant_rec/phases/phase3/env_load.py](file://src/restaurant_rec/phases/phase3/env_load.py)
- [src/restaurant_rec/config.py](file://src/restaurant_rec/config.py)

## Conclusion
The testing strategy emphasizes unit tests for pure logic, deterministic filtering, and robust LLM integration with controlled mocks. Integration tests validate end-to-end workflows and environment configuration. By organizing tests by phase, using fixtures and mocks, and leveraging configuration-driven behavior, the suite remains maintainable, fast, and reliable.

## Appendices

### Test Organization by Phase
- Phase 1: Data parsing, validation, ID disambiguation, Parquet round-trip
- Phase 2: Filtering masks, sorting, caps, and empty reasons
- Phase 3: Groq client, chat completion, JSON parsing, and end-to-end ranking

**Section sources**
- [tests/test_phase1.py](file://tests/test_phase1.py)
- [tests/test_phase2.py](file://tests/test_phase2.py)
- [tests/test_groq_integration.py](file://tests/test_groq_integration.py)

### Mock Strategies for External Services
- Groq API: Patch the client initialization and completion method to return predefined responses.
- Hugging Face datasets: Replace dataset loading with a synthetic DataFrame fixture.
- Environment variables: Use the environment loader fixture or monkeypatch environment variables for controlled tests.

**Section sources**
- [src/restaurant_rec/phases/phase3/groq_client.py](file://src/restaurant_rec/phases/phase3/groq_client.py)
- [src/restaurant_rec/phases/phase3/env_load.py](file://src/restaurant_rec/phases/phase3/env_load.py)
- [src/restaurant_rec/phases/phase1/ingest.py](file://src/restaurant_rec/phases/phase1/ingest.py)

### Continuous Integration Setup
- Configure pytest with markers and test paths as defined in the project configuration.
- Gate Groq tests behind a marker and skip them in CI unless secrets are available.
- Use environment variable injection for API keys and configuration paths in CI jobs.

**Section sources**
- [pyproject.toml](file://pyproject.toml)