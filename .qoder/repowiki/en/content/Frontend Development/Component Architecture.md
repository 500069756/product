# Component Architecture

<cite>
**Referenced Files in This Document**
- [page.tsx](file://frontend/app/page.tsx)
- [layout.tsx](file://frontend/app/layout.tsx)
- [globals.css](file://frontend/app/globals.css)
- [page.module.css](file://frontend/app/page.module.css)
- [Sidebar.tsx](file://frontend/components/Sidebar.tsx)
- [Sidebar.module.css](file://frontend/components/Sidebar.module.css)
- [Navbar.tsx](file://frontend/components/Navbar.tsx)
- [Navbar.module.css](file://frontend/components/Navbar.module.css)
- [ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)
- [ConciergeForm.module.css](file://frontend/components/ConciergeForm.module.css)
- [package.json](file://frontend/package.json)
- [tsconfig.json](file://frontend/tsconfig.json)
- [next.config.mjs](file://frontend/next.config.mjs)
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
This document describes the Next.js component architecture for the Home page, focusing on the main layout structure with a sidebar, navigation bar, and content area. It explains the component hierarchy starting from the Home page and its integration with the Sidebar, Navbar, and ConciergeForm components. It also covers component composition patterns, prop passing mechanisms, state sharing, CSS Modules usage, and rendering optimization strategies.

## Project Structure
The frontend is organized using Next.js App Router conventions:
- App-level pages and layouts under frontend/app
- Shared components under frontend/components
- Global styles and theme variables under frontend/app
- Component-specific styles under frontend/components

```mermaid
graph TB
subgraph "App Layer"
L["RootLayout<br/>frontend/app/layout.tsx"]
P["Home Page<br/>frontend/app/page.tsx"]
end
subgraph "Components"
S["Sidebar<br/>frontend/components/Sidebar.tsx"]
N["Navbar<br/>frontend/components/Navbar.tsx"]
F["ConciergeForm<br/>frontend/components/ConciergeForm.tsx"]
end
subgraph "Styles"
G["Globals<br/>frontend/app/globals.css"]
PM["Page Module<br/>frontend/app/page.module.css"]
SM["Sidebar Module<br/>frontend/components/Sidebar.module.css"]
NM["Navbar Module<br/>frontend/components/Navbar.module.css"]
FM["Form Module<br/>frontend/components/ConciergeForm.module.css"]
end
L --> P
P --> S
P --> N
P --> F
L --> G
P --> PM
S --> SM
N --> NM
F --> FM
```

**Diagram sources**
- [layout.tsx:13-25](file://frontend/app/layout.tsx#L13-L25)
- [page.tsx:6-27](file://frontend/app/page.tsx#L6-L27)
- [Sidebar.tsx:5-51](file://frontend/components/Sidebar.tsx#L5-L51)
- [Navbar.tsx:5-29](file://frontend/components/Navbar.tsx#L5-L29)
- [ConciergeForm.tsx:7-100](file://frontend/components/ConciergeForm.tsx#L7-L100)
- [globals.css:1-43](file://frontend/app/globals.css#L1-L43)
- [page.module.css:1-39](file://frontend/app/page.module.css#L1-L39)
- [Sidebar.module.css:1-93](file://frontend/components/Sidebar.module.css#L1-L93)
- [Navbar.module.css:1-85](file://frontend/components/Navbar.module.css#L1-L85)
- [ConciergeForm.module.css:1-283](file://frontend/components/ConciergeForm.module.css#L1-L283)

**Section sources**
- [layout.tsx:13-25](file://frontend/app/layout.tsx#L13-L25)
- [page.tsx:6-27](file://frontend/app/page.tsx#L6-L27)
- [globals.css:1-43](file://frontend/app/globals.css#L1-L43)

## Core Components
This section documents the primary components and their roles in the layout.

- Home Page (page.tsx): Renders the main layout container, sidebar, and content area. It imports and composes Sidebar, Navbar, and ConciergeForm.
- Sidebar (Sidebar.tsx): Provides the left navigation panel with profile, links, and a bottom action button.
- Navbar (Navbar.tsx): Provides the top navigation bar with logo, menu items, and user actions.
- ConciergeForm (ConciergeForm.tsx): A client-side form component managing local state for budget, rating, and cuisine preferences.

Key composition patterns:
- Parent-to-child composition: Home page composes Sidebar, Navbar, and ConciergeForm.
- CSS Modules: Each component imports its own module CSS for scoped styling.
- Iconography: Uses lucide-react icons consistently across components.

**Section sources**
- [page.tsx:6-27](file://frontend/app/page.tsx#L6-L27)
- [Sidebar.tsx:5-51](file://frontend/components/Sidebar.tsx#L5-L51)
- [Navbar.tsx:5-29](file://frontend/components/Navbar.tsx#L5-L29)
- [ConciergeForm.tsx:7-100](file://frontend/components/ConciergeForm.tsx#L7-L100)

## Architecture Overview
The architecture follows a strict parent-child composition model:
- RootLayout wraps the entire application and injects global fonts and variables.
- Home page orchestrates the main layout with a fixed sidebar and scrollable content area.
- Navbar sits inside the main content area, while ConciergeForm occupies the content area below the header.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Layout as "RootLayout"
participant Page as "Home Page"
participant Sidebar as "Sidebar"
participant Navbar as "Navbar"
participant Form as "ConciergeForm"
Browser->>Layout : Render HTML with fonts
Layout->>Page : Render children
Page->>Sidebar : Render left navigation
Page->>Navbar : Render top navigation
Page->>Form : Render ConciergeForm
Note over Page,Form : Content area below header
```

**Diagram sources**
- [layout.tsx:13-25](file://frontend/app/layout.tsx#L13-L25)
- [page.tsx:6-27](file://frontend/app/page.tsx#L6-L27)
- [Sidebar.tsx:5-51](file://frontend/components/Sidebar.tsx#L5-L51)
- [Navbar.tsx:5-29](file://frontend/components/Navbar.tsx#L5-L29)
- [ConciergeForm.tsx:7-100](file://frontend/components/ConciergeForm.tsx#L7-L100)

## Detailed Component Analysis

### Home Page Component
Responsibilities:
- Define the main layout container with flexbox.
- Host Sidebar on the left and the content area on the right.
- Compose Navbar and ConciergeForm within the content area.

Composition and props:
- No explicit props passed; relies on child components for internal state and styling.
- Uses page.module.css for layout classes.

Rendering:
- Stateless functional component returning JSX with nested components.

**Section sources**
- [page.tsx:6-27](file://frontend/app/page.tsx#L6-L27)
- [page.module.css:1-39](file://frontend/app/page.module.css#L1-L39)

### Sidebar Component
Responsibilities:
- Display a profile section with avatar and status.
- Provide navigation links with active state styling.
- Offer a prominent bottom action button.

Styling:
- Uses Sidebar.module.css for layout, typography, and interactive states.

Interactivity:
- Links are presentational; no client-side state is managed here.

**Section sources**
- [Sidebar.tsx:5-51](file://frontend/components/Sidebar.tsx#L5-L51)
- [Sidebar.module.css:1-93](file://frontend/components/Sidebar.module.css#L1-L93)

### Navbar Component
Responsibilities:
- Display the brand logo.
- Provide top-level navigation items.
- Present user-related actions (preferences, notifications, settings, avatar).

Styling:
- Uses Navbar.module.css for responsive layout and hover effects.

Interactivity:
- Navigation items are presentational; no client-side state is managed here.

**Section sources**
- [Navbar.tsx:5-29](file://frontend/components/Navbar.tsx#L5-L29)
- [Navbar.module.css:1-85](file://frontend/components/Navbar.module.css#L1-L85)

### ConciergeForm Component
Responsibilities:
- Collect user preferences for location, budget, rating, and cuisines.
- Provide a submit action to generate recommendations.

State management:
- Uses React useState hooks for budget, rating, and cuisines selection.
- Implements a toggle function to add/remove cuisines.

Rendering:
- Grid-based card layout with styled cards for each preference.
- Uses icons from lucide-react for visual cues.

Lifecycle and optimization:
- Marked as client component to enable client-side state and interactivity.
- Local state updates trigger re-renders for affected UI areas.

**Section sources**
- [ConciergeForm.tsx:7-100](file://frontend/components/ConciergeForm.tsx#L7-L100)
- [ConciergeForm.module.css:1-283](file://frontend/components/ConciergeForm.module.css#L1-L283)

### CSS Modules System
Global theme and fonts:
- Theme variables are defined in globals.css and consumed by components.
- RootLayout applies Google Fonts via Inter and Outfit.

Component-scoped styles:
- Each component imports its own module CSS for layout and visuals.
- Classes are applied directly in JSX for clarity and maintainability.

Layout composition:
- Home page uses flexbox to create a sidebar plus content area.
- Content area includes a header and the ConciergeForm grid.

**Section sources**
- [globals.css:1-43](file://frontend/app/globals.css#L1-L43)
- [layout.tsx:5-25](file://frontend/app/layout.tsx#L5-L25)
- [page.module.css:1-39](file://frontend/app/page.module.css#L1-L39)
- [Sidebar.module.css:1-93](file://frontend/components/Sidebar.module.css#L1-L93)
- [Navbar.module.css:1-85](file://frontend/components/Navbar.module.css#L1-L85)
- [ConciergeForm.module.css:1-283](file://frontend/components/ConciergeForm.module.css#L1-L283)

## Dependency Analysis
External dependencies and configuration:
- Next.js runtime and App Router for routing and SSR/SSG.
- React and react-dom for component rendering.
- lucide-react for iconography.
- TypeScript compiler options configured for bundler resolution and JSX preservation.

```mermaid
graph LR
Pkg["package.json"]
TS["tsconfig.json"]
NC["next.config.mjs"]
Pkg --> |"dependencies"| Next["next"]
Pkg --> |"dependencies"| React["react"]
Pkg --> |"dependencies"| Icons["lucide-react"]
TS --> |"moduleResolution"| Bundler["bundler"]
TS --> |"jsx"| Preserve["preserve"]
TS --> |"paths"| Alias["@/*"]
NC --> Next
```

**Diagram sources**
- [package.json:11-24](file://frontend/package.json#L11-L24)
- [tsconfig.json:10-22](file://frontend/tsconfig.json#L10-L22)
- [next.config.mjs:1-4](file://frontend/next.config.mjs#L1-L4)

**Section sources**
- [package.json:11-24](file://frontend/package.json#L11-L24)
- [tsconfig.json:10-22](file://frontend/tsconfig.json#L10-L22)
- [next.config.mjs:1-4](file://frontend/next.config.mjs#L1-L4)

## Performance Considerations
- Client component usage: ConciergeForm is marked as a client component to enable state updates and interactivity without server rendering overhead.
- CSS Modules: Scoped styles reduce specificity conflicts and improve cacheability.
- Flexbox and grid: Efficient layout primitives minimize reflows and repaints.
- Icon library: lucide-react provides lightweight SVG icons suitable for UI.
- Font loading: Google Fonts are applied at the root level to avoid repeated font declarations.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
Common issues and resolutions:
- Styling not applying: Verify CSS module class names match the imported styles and that global variables are defined in globals.css.
- Icons missing: Ensure lucide-react is installed and icons are imported correctly.
- Layout breaks: Confirm flexbox and grid classes are applied as intended and that responsive breakpoints are respected.
- Client state not updating: Ensure the component is marked as a client component and state setters are invoked correctly.

**Section sources**
- [globals.css:1-43](file://frontend/app/globals.css#L1-L43)
- [ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)
- [package.json:11-24](file://frontend/package.json#L11-L24)

## Conclusion
The component architecture centers around a clean separation of concerns: RootLayout manages global context, the Home page composes layout containers, and individual components encapsulate UI and behavior. CSS Modules provide scoped styling, while React state enables interactive experiences in client components. The design emphasizes maintainability, scalability, and a consistent visual language across the application.