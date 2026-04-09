# ConciergeForm Component

<cite>
**Referenced Files in This Document**
- [ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)
- [ConciergeForm.module.css](file://frontend/components/ConciergeForm.module.css)
- [page.tsx](file://frontend/app/page.tsx)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [filter.py](file://src/restaurant_rec/phases/phase2/filter.py)
- [preferences.py](file://src/restaurant_rec/phases/phase2/preferences.py)
- [models.py](file://src/restaurant_rec/phases/phase4/models.py)
- [config.py](file://src/restaurant_rec/config.py)
- [deps.py](file://src/restaurant_rec/phases/phase4/deps.py)
- [index.html](file://web/index.html)
- [app.js](file://web/static/js/app.js)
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
This document provides comprehensive documentation for the ConciergeForm component, the primary user input interface for restaurant recommendations. It explains the form structure (location input, cuisine preferences, budget constraints, and rating filters), state management patterns, validation logic, and submission handling. It also covers the end-to-end user experience from form submission to recommendation display, along with accessibility considerations, error handling, and loading states during API requests.

## Project Structure
The ConciergeForm is part of a Next.js frontend application and integrates with a FastAPI backend service. The frontend renders the form and handles user interactions, while the backend validates inputs, filters and ranks restaurants, and returns curated recommendations.

```mermaid
graph TB
subgraph "Frontend (Next.js)"
Page["page.tsx<br/>Renders ConciergeForm"]
Form["ConciergeForm.tsx<br/>Form UI + State"]
Styles["ConciergeForm.module.css<br/>Styling"]
end
subgraph "Backend (FastAPI)"
Router["routes/recommend.py<br/>POST /api/v1/recommend"]
Pref["preferences.py<br/>UserPreferences model"]
Filter["filter.py<br/>filter_restaurants()"]
Models["models.py<br/>RecommendResponse"]
Config["config.py<br/>AppConfig + FilterConfig"]
Deps["deps.py<br/>get_catalog(), get_config()"]
end
Page --> Form
Form --> Router
Router --> Pref
Router --> Filter
Router --> Models
Router --> Deps
Deps --> Config
```

**Diagram sources**
- [page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)
- [ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)
- [ConciergeForm.module.css:1-283](file://frontend/components/ConciergeForm.module.css#L1-L283)
- [recommend.py:1-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L1-L125)
- [preferences.py:1-66](file://src/restaurant_rec/phases/phase2/preferences.py#L1-L66)
- [filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [models.py:1-31](file://src/restaurant_rec/phases/phase4/models.py#L1-L31)
- [config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [deps.py:1-17](file://src/restaurant_rec/phases/phase4/deps.py#L1-L17)

**Section sources**
- [page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)
- [ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)
- [ConciergeForm.module.css:1-283](file://frontend/components/ConciergeForm.module.css#L1-L283)
- [recommend.py:1-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L1-L125)
- [preferences.py:1-66](file://src/restaurant_rec/phases/phase2/preferences.py#L1-L66)
- [filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [models.py:1-31](file://src/restaurant_rec/phases/phase4/models.py#L1-L31)
- [config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [deps.py:1-17](file://src/restaurant_rec/phases/phase4/deps.py#L1-L17)

## Core Components
- ConciergeForm (React component): Manages form state for budget, rating, and cuisines, renders form cards, and triggers submission.
- Styling (CSS module): Defines responsive grid layout, card styles, interactive states, and visual feedback.
- Backend recommendation endpoint: Validates inputs via Pydantic models, filters restaurants, optionally ranks with LLM, and returns structured results.

Key responsibilities:
- Form rendering and user interactions
- Local state updates for selections
- Submission to backend endpoint
- Display of loading, errors, and recommendations

**Section sources**
- [ConciergeForm.tsx:7-101](file://frontend/components/ConciergeForm.tsx#L7-L101)
- [ConciergeForm.module.css:1-283](file://frontend/components/ConciergeForm.module.css#L1-L283)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

## Architecture Overview
The user submits preferences from the ConciergeForm. The backend validates and processes the request through filtering and optional ranking phases, returning a structured response consumed by the frontend.

```mermaid
sequenceDiagram
participant U as "User"
participant F as "ConciergeForm.tsx"
participant B as "FastAPI /api/v1/recommend"
U->>F : "Select location, budget, rating, cuisines"
F->>B : "POST /api/v1/recommend with UserPreferences"
B->>B : "Validate with UserPreferences"
B->>B : "Filter catalog by locality/cuisine/rating/budget"
alt "Shortlist empty"
B-->>F : "RecommendResponse(items=[], summary, meta)"
else "Shortlist exists"
B->>B : "Rank with LLM (optional fallback)"
B-->>F : "RecommendResponse(items[], summary, meta)"
end
F-->>U : "Render recommendations and metadata"
```

**Diagram sources**
- [ConciergeForm.tsx:7-101](file://frontend/components/ConciergeForm.tsx#L7-L101)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [preferences.py:10-20](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L20)
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)

## Detailed Component Analysis

### Form Structure and Fields
The ConciergeForm organizes inputs into four interactive cards:
- Current Location: Text input with a target button and a map visualization area.
- Budget Range: Four budget buttons ($, $$, $$$, $$$$) with active selection styling.
- Minimum Rating: Two radio options (4.5+, 4.0+) with visual selection indicator.
- Cuisine Cravings: Grid of selectable cuisine cards with multi-selection support.

State management:
- Budget: Controlled via a single state variable storing the selected budget string.
- Rating: Controlled via a single state variable storing the selected threshold.
- Cuisines: Controlled via an array state supporting toggling selections.

Accessibility:
- Buttons and cards use semantic roles and keyboard-friendly interactions.
- Visual focus states and hover effects improve usability.
- Icons are decorative; ensure screen reader compatibility by relying on text labels.

**Section sources**
- [ConciergeForm.tsx:25-99](file://frontend/components/ConciergeForm.tsx#L25-L99)
- [ConciergeForm.module.css:30-283](file://frontend/components/ConciergeForm.module.css#L30-L283)

### Validation Patterns
Backend validation uses Pydantic models:
- UserPreferences enforces:
  - locality: non-empty, length limits
  - budget_max_inr: positive, bounded
  - cuisine: non-empty list
  - min_rating: within 0–5 range
  - extras: optional, length-limited

Filtering logic:
- Filters by locality, cuisine, minimum rating, and budget.
- Supports relaxing rating threshold based on configuration.
- Sorts candidates by rating and votes, then caps the shortlist size.

```mermaid
flowchart TD
Start(["POST /api/v1/recommend"]) --> Validate["Validate UserPreferences"]
Validate --> Filter["filter_restaurants()"]
Filter --> Empty{"Shortlist empty?"}
Empty --> |Yes| Reason["Set empty_reason"]
Reason --> ReturnEmpty["Return empty items + summary"]
Empty --> |No| Rank["rank_shortlist_with_groq()"]
Rank --> Merge["Merge with catalog and build items"]
Merge --> Sort["Sort by rank"]
Sort --> ReturnFull["Return items + summary"]
```

**Diagram sources**
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [preferences.py:10-20](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L20)
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)

**Section sources**
- [preferences.py:10-66](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L66)
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

### State Management and Submission Handling
Current frontend implementation:
- State is managed locally within the component.
- The submit button is present but does not trigger a fetch in the current component.
- The existing HTML/JS prototype demonstrates a complete submission flow:
  - Collects form data (location, budget, cuisines, rating, extras)
  - Sends a POST request to /api/v1/recommend
  - Handles loading, errors, and renders results

Integration suggestion:
- Wire the submit button to dispatch a request to the backend with the current state values.
- Add loading state and error handling similar to the prototype.

```mermaid
sequenceDiagram
participant U as "User"
participant F as "ConciergeForm.tsx"
participant P as "Prototype app.js"
participant B as "FastAPI /api/v1/recommend"
U->>F : "Click submit"
F->>P : "Dispatch fetch with current state"
P->>B : "POST /api/v1/recommend"
B-->>P : "RecommendResponse"
P-->>U : "Render results and summary"
```

**Diagram sources**
- [ConciergeForm.tsx:94-96](file://frontend/components/ConciergeForm.tsx#L94-L96)
- [app.js:44-107](file://web/static/js/app.js#L44-L107)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

**Section sources**
- [ConciergeForm.tsx:7-101](file://frontend/components/ConciergeForm.tsx#L7-L101)
- [app.js:44-107](file://web/static/js/app.js#L44-L107)
- [index.html:89-224](file://web/index.html#L89-L224)

### API Integration Details
Endpoint definition:
- POST /api/v1/recommend with request body aligned to UserPreferences
- Returns a structured response (RecommendResponse) containing items, summary, and metadata

Request payload mapping:
- locality ← location input
- budget_max_inr ← selected budget value
- cuisine ← selected cuisine list
- min_rating ← selected rating threshold
- extras ← optional free-text input

Response handling:
- Empty shortlist returns items=[], summary, and empty_reason in meta
- Successful response returns ranked items with explanations and metadata

**Section sources**
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [models.py:21-24](file://src/restaurant_rec/phases/phase4/models.py#L21-L24)
- [preferences.py:10-20](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L20)

### User Experience Flow
From form submission to recommendation display:
1. User selects preferences and clicks submit.
2. Frontend collects current state and sends a request to the backend.
3. Backend validates inputs, filters candidates, optionally ranks with LLM, and returns results.
4. Frontend displays a summary, loading spinner during request, and renders restaurant cards with metadata and explanations.

```mermaid
flowchart TD
S(["Open ConciergeForm"]) --> I["Input Preferences"]
I --> C["Click Submit"]
C --> L["Show Loading Spinner"]
L --> R["Receive Recommendations"]
R --> D["Display Cards + Summary"]
D --> E(["Explore Recommendations"])
```

[No sources needed since this diagram shows conceptual workflow, not actual code structure]

## Dependency Analysis
The backend depends on configuration, catalog, and preference models. The recommendation route orchestrates filtering and optional ranking.

```mermaid
graph LR
Pref["UserPreferences"] --> Rec["/api/v1/recommend"]
Filter["filter_restaurants()"] --> Rec
Models["RecommendResponse"] --> Rec
Config["AppConfig + FilterConfig"] --> Rec
Deps["get_catalog(), get_config()"] --> Rec
```

**Diagram sources**
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [preferences.py:10-20](file://src/restaurant_rec/phases/phase2/preferences.py#L10-L20)
- [filter.py:93-162](file://src/restaurant_rec/phases/phase2/filter.py#L93-L162)
- [models.py:21-24](file://src/restaurant_rec/phases/phase4/models.py#L21-L24)
- [config.py:40-46](file://src/restaurant_rec/config.py#L40-L46)
- [deps.py:9-16](file://src/restaurant_rec/phases/phase4/deps.py#L9-L16)

**Section sources**
- [recommend.py:1-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L1-L125)
- [preferences.py:1-66](file://src/restaurant_rec/phases/phase2/preferences.py#L1-L66)
- [filter.py:1-163](file://src/restaurant_rec/phases/phase2/filter.py#L1-L163)
- [models.py:1-31](file://src/restaurant_rec/phases/phase4/models.py#L1-L31)
- [config.py:1-66](file://src/restaurant_rec/config.py#L1-L66)
- [deps.py:1-17](file://src/restaurant_rec/phases/phase4/deps.py#L1-L17)

## Performance Considerations
- Filtering and sorting are deterministic and operate on a preloaded catalog. Keep the catalog optimized for quick lookups.
- Shortlist size is capped by configuration to limit downstream processing.
- LLM ranking is optional and falls back to a deterministic sort if unavailable.
- Frontend rendering should avoid unnecessary re-renders by using stable keys and memoization where appropriate.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- No recommendations returned:
  - Verify location matches catalog entries and normalization rules.
  - Adjust rating threshold or budget to relax constraints.
  - Check empty_reason in response metadata for specific reasons.

- Validation errors:
  - Ensure locality is non-empty and within length limits.
  - Confirm budget_max_inr is a positive number within configured bounds.
  - Ensure at least one cuisine is selected.

- Network or LLM failures:
  - The backend applies a fallback to deterministic ranking if LLM calls fail.
  - Inspect logs for exceptions and confirm LLM provider availability.

- Frontend loading and errors:
  - Implement loading indicators and error messages during fetch.
  - Display user-friendly summaries when no items are returned.

**Section sources**
- [recommend.py:44-56](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L44-L56)
- [preferences.py:15-18](file://src/restaurant_rec/phases/phase2/preferences.py#L15-L18)
- [filter.py:110-147](file://src/restaurant_rec/phases/phase2/filter.py#L110-L147)

## Conclusion
The ConciergeForm provides a clean, accessible interface for capturing user preferences and initiating restaurant recommendations. Its integration with backend validation, filtering, and optional LLM ranking ensures robust and flexible recommendation delivery. Extending the component to wire up submission and enhance error/loading UX will complete the end-to-end experience.