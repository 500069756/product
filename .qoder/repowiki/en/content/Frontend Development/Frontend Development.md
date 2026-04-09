# Frontend Development

<cite>
**Referenced Files in This Document**
- [layout.tsx](file://frontend/app/layout.tsx)
- [page.tsx](file://frontend/app/page.tsx)
- [globals.css](file://frontend/app/globals.css)
- [page.module.css](file://frontend/app/page.module.css)
- [ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)
- [ConciergeForm.module.css](file://frontend/components/ConciergeForm.module.css)
- [Navbar.tsx](file://frontend/components/Navbar.tsx)
- [Navbar.module.css](file://frontend/components/Navbar.module.css)
- [Sidebar.tsx](file://frontend/components/Sidebar.tsx)
- [Sidebar.module.css](file://frontend/components/Sidebar.module.css)
- [package.json](file://frontend/package.json)
- [tsconfig.json](file://frontend/tsconfig.json)
- [next.config.mjs](file://frontend/next.config.mjs)
- [discovery.py](file://src/restaurant_rec/phases/phase4/routes/discovery.py)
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
10. [Appendices](#appendices)

## Introduction
This document provides comprehensive frontend development guidance for the Next.js-based user interface. It focuses on the component architecture, layout, form handling and validation patterns, state management, user interaction workflows, styling with CSS modules, responsive design and accessibility, cross-browser compatibility, performance optimization, and integration with backend API services. The primary components covered are the main page layout, ConciergeForm for user input, Navbar for navigation, and Sidebar for additional controls.

## Project Structure
The frontend is organized under the Next.js app directory with modular components and CSS modules. The root layout defines global metadata and fonts, while the home page composes the sidebar, navbar, and concierge form. Each component is accompanied by its own CSS module for scoped styling.

```mermaid
graph TB
A["Root Layout<br/>frontend/app/layout.tsx"] --> B["App Shell<br/>frontend/app/page.tsx"]
B --> C["Sidebar<br/>frontend/components/Sidebar.tsx"]
B --> D["Main Content<br/>Header + ConciergeForm"]
D --> E["Navbar<br/>frontend/components/Navbar.tsx"]
D --> F["ConciergeForm<br/>frontend/components/ConciergeForm.tsx"]
A --> G["Global Styles<br/>frontend/app/globals.css"]
B --> H["Page Styles<br/>frontend/app/page.module.css"]
F --> I["Form Styles<br/>frontend/components/ConciergeForm.module.css"]
E --> J["Navbar Styles<br/>frontend/components/Navbar.module.css"]
C --> K["Sidebar Styles<br/>frontend/components/Sidebar.module.css"]
```

**Diagram sources**
- [layout.tsx:1-26](file://frontend/app/layout.tsx#L1-L26)
- [page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)
- [globals.css:1-43](file://frontend/app/globals.css#L1-L43)
- [page.module.css:1-39](file://frontend/app/page.module.css#L1-L39)
- [ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)
- [ConciergeForm.module.css:1-283](file://frontend/components/ConciergeForm.module.css#L1-L283)
- [Navbar.tsx:1-30](file://frontend/components/Navbar.tsx#L1-L30)
- [Navbar.module.css:1-85](file://frontend/components/Navbar.module.css#L1-L85)
- [Sidebar.tsx:1-52](file://frontend/components/Sidebar.tsx#L1-L52)
- [Sidebar.module.css:1-93](file://frontend/components/Sidebar.module.css#L1-L93)

**Section sources**
- [layout.tsx:1-26](file://frontend/app/layout.tsx#L1-L26)
- [page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)
- [globals.css:1-43](file://frontend/app/globals.css#L1-L43)
- [page.module.css:1-39](file://frontend/app/page.module.css#L1-L39)

## Core Components
- Root Layout: Defines metadata and applies global fonts via Next.js font optimization.
- Page Container: Orchestrates the overall layout with a flex container, main content area, header, and form.
- Sidebar: Provides profile and navigation links with an active state indicator and a bottom action button.
- Navbar: Hosts branding, navigation items, and user actions with icons.
- ConciergeForm: Encapsulates user preferences for location, budget, rating threshold, and cuisines, with a submit action.

Key styling system highlights:
- CSS custom properties define theme tokens for colors and typography.
- Component-specific CSS modules encapsulate styles and avoid global conflicts.
- Typography leverages Google Fonts via Next.js font providers.

**Section sources**
- [layout.tsx:1-26](file://frontend/app/layout.tsx#L1-L26)
- [page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)
- [Sidebar.tsx:1-52](file://frontend/components/Sidebar.tsx#L1-L52)
- [Navbar.tsx:1-30](file://frontend/components/Navbar.tsx#L1-L30)
- [ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)
- [globals.css:1-43](file://frontend/app/globals.css#L1-L43)
- [page.module.css:1-39](file://frontend/app/page.module.css#L1-L39)
- [Sidebar.module.css:1-93](file://frontend/components/Sidebar.module.css#L1-L93)
- [Navbar.module.css:1-85](file://frontend/components/Navbar.module.css#L1-L85)
- [ConciergeForm.module.css:1-283](file://frontend/components/ConciergeForm.module.css#L1-L283)

## Architecture Overview
The frontend follows a component-driven architecture with a clear separation of concerns:
- Layout and routing are handled by Next.js app directory conventions.
- Components are self-contained with dedicated CSS modules.
- State is managed locally within components for form inputs.
- Backend APIs are integrated via HTTP requests to FastAPI endpoints.

```mermaid
graph TB
subgraph "Frontend (Next.js)"
L["Root Layout<br/>layout.tsx"]
P["Home Page<br/>page.tsx"]
S["Sidebar<br/>Sidebar.tsx"]
N["Navbar<br/>Navbar.tsx"]
F["ConciergeForm<br/>ConciergeForm.tsx"]
GS["Globals<br/>globals.css"]
PS["Page Styles<br/>page.module.css"]
SS["Sidebar Styles<br/>Sidebar.module.css"]
NS["Navbar Styles<br/>Navbar.module.css"]
FS["Form Styles<br/>ConciergeForm.module.css"]
end
subgraph "Backend (FastAPI)"
R1["/api/v1/localities<br/>discovery.py"]
R2["/api/v1/locations<br/>discovery.py"]
R3["/api/v1/recommend<br/>recommend.py"]
end
L --> P
P --> S
P --> N
P --> F
P --> GS
P --> PS
S --> SS
N --> NS
F --> FS
F --> |"POST /api/v1/recommend"| R3
F --> |"GET /api/v1/localities"| R1
F --> |"GET /api/v1/locations"| R2
```

**Diagram sources**
- [layout.tsx:1-26](file://frontend/app/layout.tsx#L1-L26)
- [page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)
- [Sidebar.tsx:1-52](file://frontend/components/Sidebar.tsx#L1-L52)
- [Navbar.tsx:1-30](file://frontend/components/Navbar.tsx#L1-L30)
- [ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)
- [globals.css:1-43](file://frontend/app/globals.css#L1-L43)
- [page.module.css:1-39](file://frontend/app/page.module.css#L1-L39)
- [Sidebar.module.css:1-93](file://frontend/components/Sidebar.module.css#L1-L93)
- [Navbar.module.css:1-85](file://frontend/components/Navbar.module.css#L1-L85)
- [ConciergeForm.module.css:1-283](file://frontend/components/ConciergeForm.module.css#L1-L283)
- [discovery.py:1-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L1-L32)
- [recommend.py:1-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L1-L125)

## Detailed Component Analysis

### Main Page Layout and Composition
- The root layout injects global fonts and metadata.
- The home page composes the sidebar, navbar, and content area with a header and the ConciergeForm.
- The page module styles provide spacing, typography, and responsive padding.

Usage example references:
- Integrating components in the home page composition: [page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)
- Applying page-level styles: [page.module.css:1-39](file://frontend/app/page.module.css#L1-L39)

**Section sources**
- [layout.tsx:1-26](file://frontend/app/layout.tsx#L1-L26)
- [page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)
- [page.module.css:1-39](file://frontend/app/page.module.css#L1-L39)

### ConciergeForm: State Management and Interaction Patterns
- Local state management:
  - Budget range selection with active state toggling.
  - Minimum rating selection via radio-like click handlers.
  - Cuisine cravings with multi-select toggle and active styling.
  - Location input with a target button.
- Interaction patterns:
  - Grid-based card layout with icon-enhanced titles.
  - Hover and active states for buttons and cards.
  - Gradient submit button with hover elevation.
- Styling:
  - CSS Grid for responsive card arrangement.
  - Custom properties for consistent theming.
  - Pseudo-elements for decorative map visuals.

```mermaid
flowchart TD
Start(["User Opens Form"]) --> LoadDefaults["Load Defaults<br/>Budget, Rating, Cuisines"]
LoadDefaults --> Interact["User Interacts"]
Interact --> BudgetChange{"Change Budget?"}
BudgetChange --> |Yes| SetBudget["Update Budget State"]
BudgetChange --> |No| RatingChange{"Change Rating?"}
RatingChange --> |Yes| SetRating["Update Rating State"]
RatingChange --> |No| CuisineToggle{"Toggle Cuisine?"}
CuisineToggle --> |Yes| ToggleCuisine["Add/Remove Cuisine"]
CuisineToggle --> |No| LocationInput{"Edit Location?"}
LocationInput --> |Yes| UpdateLocation["Update Location Value"]
LocationInput --> |No| Submit{"Click Submit?"}
Submit --> |Yes| Validate["Validate Inputs"]
Validate --> Valid{"Valid?"}
Valid --> |Yes| Request["POST /api/v1/recommend"]
Valid --> |No| ShowErrors["Show Validation Errors"]
Request --> End(["Render Results"])
ShowErrors --> End
SetBudget --> Interact
SetRating --> Interact
ToggleCuisine --> Interact
UpdateLocation --> Interact
```

**Diagram sources**
- [ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)
- [ConciergeForm.module.css:1-283](file://frontend/components/ConciergeForm.module.css#L1-L283)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

Validation and state management references:
- State initialization and setters: [ConciergeForm.tsx:7-14](file://frontend/components/ConciergeForm.tsx#L7-L14)
- Budget selection logic: [ConciergeForm.tsx:42-52](file://frontend/components/ConciergeForm.tsx#L42-L52)
- Rating selection logic: [ConciergeForm.tsx:58-66](file://frontend/components/ConciergeForm.tsx#L58-L66)
- Cuisine toggle logic: [ConciergeForm.tsx:12-14](file://frontend/components/ConciergeForm.tsx#L12-L14)
- Location input: [ConciergeForm.tsx:32-36](file://frontend/components/ConciergeForm.tsx#L32-L36)
- Submit button: [ConciergeForm.tsx:94-96](file://frontend/components/ConciergeForm.tsx#L94-L96)

Styling references:
- Form grid and cards: [ConciergeForm.module.css:1-7](file://frontend/components/ConciergeForm.module.css#L1-L7)
- Location card: [ConciergeForm.module.css:30-102](file://frontend/components/ConciergeForm.module.css#L30-L102)
- Budget card: [ConciergeForm.module.css:104-136](file://frontend/components/ConciergeForm.module.css#L104-L136)
- Rating card: [ConciergeForm.module.css:137-186](file://frontend/components/ConciergeForm.module.css#L137-L186)
- Cuisines grid: [ConciergeForm.module.css:187-257](file://frontend/components/ConciergeForm.module.css#L187-L257)
- Submit button: [ConciergeForm.module.css:258-283](file://frontend/components/ConciergeForm.module.css#L258-L283)

Customization options:
- Adjust grid columns/rows for responsiveness: [ConciergeForm.module.css:2-7](file://frontend/components/ConciergeForm.module.css#L2-L7)
- Modify active states and colors via custom properties: [globals.css:1-10](file://frontend/app/globals.css#L1-L10)
- Extend cuisine list and colors: [ConciergeForm.tsx:16-23](file://frontend/components/ConciergeForm.tsx#L16-L23)

**Section sources**
- [ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)
- [ConciergeForm.module.css:1-283](file://frontend/components/ConciergeForm.module.css#L1-L283)
- [globals.css:1-10](file://frontend/app/globals.css#L1-L10)

### Navbar: Navigation and Actions
- Structure includes logo, navigation links, active indicator, and user actions.
- Styling emphasizes visual hierarchy and interactive feedback.

Usage example references:
- Navbar composition: [Navbar.tsx:5-28](file://frontend/components/Navbar.tsx#L5-L28)
- Styling: [Navbar.module.css:1-85](file://frontend/components/Navbar.module.css#L1-L85)

Customization options:
- Add/remove navigation items: [Navbar.tsx:12-17](file://frontend/components/Navbar.tsx#L12-L17)
- Adjust active state styles: [Navbar.module.css:34-49](file://frontend/components/Navbar.module.css#L34-L49)

**Section sources**
- [Navbar.tsx:1-30](file://frontend/components/Navbar.tsx#L1-L30)
- [Navbar.module.css:1-85](file://frontend/components/Navbar.module.css#L1-L85)

### Sidebar: Profile and Navigation
- Displays profile avatar, status, and a vertical navigation list with an active state.
- Includes a prominent bottom action button.

Usage example references:
- Sidebar composition: [Sidebar.tsx:5-49](file://frontend/components/Sidebar.tsx#L5-L49)
- Styling: [Sidebar.module.css:1-93](file://frontend/components/Sidebar.module.css#L1-L93)

Customization options:
- Modify navigation entries: [Sidebar.tsx:18-44](file://frontend/components/Sidebar.tsx#L18-L44)
- Adjust active link styles: [Sidebar.module.css:71-78](file://frontend/components/Sidebar.module.css#L71-L78)

**Section sources**
- [Sidebar.tsx:1-52](file://frontend/components/Sidebar.tsx#L1-L52)
- [Sidebar.module.css:1-93](file://frontend/components/Sidebar.module.css#L1-L93)

### Backend Integration and API Workflows
- Discovery endpoints:
  - GET /api/v1/localities returns distinct localities.
  - GET /api/v1/locations returns distinct city names.
- Recommendation endpoint:
  - POST /api/v1/recommend accepts UserPreferences and returns ranked recommendations with metadata and optional degraded mode fallback.

```mermaid
sequenceDiagram
participant U as "User"
participant F as "ConciergeForm"
participant API as "FastAPI Backend"
U->>F : "Select Preferences"
F->>API : "POST /api/v1/recommend {UserPreferences}"
API-->>F : "200 OK {items, summary, meta}"
F-->>U : "Display Recommendations"
Note over F,API : "Fallback occurs if LLM ranking fails"
```

**Diagram sources**
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

Integration references:
- Discovery endpoints: [discovery.py:14-31](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L31)
- Recommendation endpoint: [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

**Section sources**
- [discovery.py:1-32](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L1-L32)
- [recommend.py:1-125](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L1-L125)

## Dependency Analysis
- Runtime dependencies include Next.js, React, React DOM, and Lucide icons.
- TypeScript and ESLint configurations support strict type checking and linting.
- No explicit browserlist configuration; defaults apply.

```mermaid
graph TB
Pkg["package.json"] --> N["next"]
Pkg --> R["react"]
Pkg --> RD["react-dom"]
Pkg --> L["lucide-react"]
TS["tsconfig.json"] --> ESL["eslint-config-next"]
CFG["next.config.mjs"] --> Next["Next.js Runtime"]
```

**Diagram sources**
- [package.json:1-26](file://frontend/package.json#L1-L26)
- [tsconfig.json:1-27](file://frontend/tsconfig.json#L1-L27)
- [next.config.mjs:1-5](file://frontend/next.config.mjs#L1-L5)

**Section sources**
- [package.json:1-26](file://frontend/package.json#L1-L26)
- [tsconfig.json:1-27](file://frontend/tsconfig.json#L1-L27)
- [next.config.mjs:1-5](file://frontend/next.config.mjs#L1-L5)

## Performance Considerations
- Prefer CSS custom properties for theming to minimize re-renders and enable efficient dark/light switching.
- Keep component state minimal; lift state only when shared across components.
- Use CSS Grid and Flexbox for layout to reduce JavaScript-driven DOM manipulation.
- Lazy-load images and avoid heavy animations in critical rendering paths.
- Optimize font loading via Next.js font providers to improve Core Web Vitals.
- Minimize bundle size by avoiding unnecessary dependencies and tree-shaking unused icons.

## Troubleshooting Guide
Common issues and resolutions:
- Styling conflicts: Ensure each component uses its dedicated CSS module and avoid global resets that override component styles.
- Active states not updating: Verify state setters update the intended state variable and that active classes are applied conditionally.
- Icon sizing inconsistencies: Use a consistent icon size prop across components.
- Responsive layout breaks: Adjust grid and flex properties in the component’s CSS module for smaller screens.
- Backend errors: Implement error boundaries and user-friendly messages when API calls fail. Consider retry logic and fallback UIs.

## Conclusion
The frontend employs a clean, component-driven architecture with scoped CSS modules, robust state management within components, and clear integration points to backend services. By adhering to the styling and interaction patterns outlined here, developers can maintain consistency, enhance accessibility, and optimize performance across browsers.

## Appendices

### Responsive Design Guidelines
- Use CSS custom properties for scalable units and consistent spacing.
- Implement media queries in component CSS modules for tablet and mobile breakpoints.
- Ensure touch targets meet minimum sizes for mobile usability.
- Test typography scaling across devices to preserve readability.

### Accessibility Compliance Checklist
- Provide semantic HTML and ARIA roles where appropriate.
- Ensure keyboard navigation support for interactive elements.
- Maintain sufficient color contrast for text and interactive states.
- Add alt text for decorative pseudo-elements and icons used as controls.
- Use focus-visible styles for keyboard navigation indicators.

### Cross-Browser Compatibility Notes
- Next.js default transpilation targets modern browsers; verify behavior on older browsers if required.
- Use CSS custom properties for colors and ensure fallbacks where necessary.
- Validate icon rendering across browsers; Lucide React relies on SVG.

### Performance Optimization Techniques
- Enable image optimization via Next.js Image component when adding images.
- Split large CSS into component modules to leverage granular caching.
- Defer non-critical JavaScript and avoid heavy synchronous work in render.