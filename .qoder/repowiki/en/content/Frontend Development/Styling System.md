# Styling System

<cite>
**Referenced Files in This Document**
- [globals.css](file://frontend/app/globals.css)
- [layout.tsx](file://frontend/app/layout.tsx)
- [page.module.css](file://frontend/app/page.module.css)
- [page.tsx](file://frontend/app/page.tsx)
- [ConciergeForm.module.css](file://frontend/components/ConciergeForm.module.css)
- [ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)
- [Navbar.module.css](file://frontend/components/Navbar.module.css)
- [Navbar.tsx](file://frontend/components/Navbar.tsx)
- [Sidebar.module.css](file://frontend/components/Sidebar.module.css)
- [Sidebar.tsx](file://frontend/components/Sidebar.tsx)
- [next.config.mjs](file://frontend/next.config.mjs)
- [package.json](file://frontend/package.json)
- [tsconfig.json](file://frontend/tsconfig.json)
- [style.css](file://web/static/css/style.css)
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
This document describes the frontend styling system built with CSS Modules and global styles in a Next.js application. It explains how component-scoped CSS Modules are organized and applied, how global styles define the theme and typography, and how responsive design and utility patterns are implemented. It also covers the build integration, browser compatibility considerations, and performance optimization strategies for CSS delivery.

## Project Structure
The styling system is split between:
- Global styles: centralized theme tokens, base resets, and typography via a global stylesheet and Next font variables.
- Component-scoped styles: CSS Modules applied per component to ensure encapsulation and predictable overrides.

```mermaid
graph TB
subgraph "Global Layer"
G1["frontend/app/globals.css"]
G2["frontend/app/layout.tsx<br/>fonts via Next/font"]
end
subgraph "App Shell"
P1["frontend/app/page.module.css"]
P2["frontend/app/page.tsx"]
end
subgraph "Components"
C1["frontend/components/Sidebar.module.css"]
C2["frontend/components/Sidebar.tsx"]
C3["frontend/components/Navbar.module.css"]
C4["frontend/components/Navbar.tsx"]
C5["frontend/components/ConciergeForm.module.css"]
C6["frontend/components/ConciergeForm.tsx"]
end
subgraph "Legacy Web"
W1["web/static/css/style.css"]
end
G2 --> G1
P2 --> P1
C2 --> C1
C4 --> C3
C6 --> C5
P2 --> C2
P2 --> C4
P2 --> C6
W1 -. "separate legacy app" .- P2
```

**Diagram sources**
- [globals.css](file://frontend/app/globals.css)
- [layout.tsx](file://frontend/app/layout.tsx)
- [page.module.css](file://frontend/app/page.module.css)
- [page.tsx](file://frontend/app/page.tsx)
- [Sidebar.module.css](file://frontend/components/Sidebar.module.css)
- [Sidebar.tsx](file://frontend/components/Sidebar.tsx)
- [Navbar.module.css](file://frontend/components/Navbar.module.css)
- [Navbar.tsx](file://frontend/components/Navbar.tsx)
- [ConciergeForm.module.css](file://frontend/components/ConciergeForm.module.css)
- [ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)
- [style.css](file://web/static/css/style.css)

**Section sources**
- [globals.css](file://frontend/app/globals.css)
- [layout.tsx](file://frontend/app/layout.tsx)
- [page.module.css](file://frontend/app/page.module.css)
- [page.tsx](file://frontend/app/page.tsx)
- [Sidebar.module.css](file://frontend/components/Sidebar.module.css)
- [Sidebar.tsx](file://frontend/components/Sidebar.tsx)
- [Navbar.module.css](file://frontend/components/Navbar.module.css)
- [Navbar.tsx](file://frontend/components/Navbar.tsx)
- [ConciergeForm.module.css](file://frontend/components/ConciergeForm.module.css)
- [ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)
- [style.css](file://web/static/css/style.css)

## Core Components
- Global theme and typography:
  - CSS custom properties define primary colors, backgrounds, text colors, borders, radii, shadows, and font families.
  - Next font variables inject Inter and Outfit into the document root for consistent fallbacks and smooth font loading.
- Component-scoped CSS Modules:
  - Each component pairs a .module.css with a .tsx file, importing styles and applying class names to DOM nodes.
  - Styles are locally scoped to avoid conflicts and enable predictable overrides.

Key patterns:
- Naming conventions:
  - Component-level blocks use semantic class names (e.g., card, formGrid, submitBtn).
  - States and modifiers use BEM-like suffixed classes (e.g., active, hover variants).
- Organization patterns:
  - Base layout classes in the app shell (page.module.css) coordinate sidebar, navbar, and content areas.
  - Component modules encapsulate their own layout, spacing, and interactive states.

**Section sources**
- [globals.css](file://frontend/app/globals.css)
- [layout.tsx](file://frontend/app/layout.tsx)
- [page.module.css](file://frontend/app/page.module.css)
- [page.tsx](file://frontend/app/page.tsx)
- [Sidebar.module.css](file://frontend/components/Sidebar.module.css)
- [Sidebar.tsx](file://frontend/components/Sidebar.tsx)
- [Navbar.module.css](file://frontend/components/Navbar.module.css)
- [Navbar.tsx](file://frontend/components/Navbar.tsx)
- [ConciergeForm.module.css](file://frontend/components/ConciergeForm.module.css)
- [ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)

## Architecture Overview
The styling architecture combines global theme tokens with component-scoped CSS Modules. Global styles set baseline fonts, colors, and resets. Component modules apply layout, spacing, and interactive states. The app shell composes these pieces into a cohesive page layout.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant Layout as "RootLayout (layout.tsx)"
participant Body as "Body (globals.css)"
participant Page as "Page (page.tsx)"
participant Sidebar as "Sidebar (Sidebar.tsx)"
participant Navbar as "Navbar (Navbar.tsx)"
participant Form as "ConciergeForm (ConciergeForm.tsx)"
Browser->>Layout : Load HTML with font variables
Layout->>Body : Apply global CSS variables and resets
Layout->>Page : Render children
Page->>Sidebar : Render sidebar component
Page->>Navbar : Render navbar component
Page->>Form : Render form component
Sidebar->>Sidebar : Apply Sidebar.module.css
Navbar->>Navbar : Apply Navbar.module.css
Form->>Form : Apply ConciergeForm.module.css
```

**Diagram sources**
- [layout.tsx](file://frontend/app/layout.tsx)
- [globals.css](file://frontend/app/globals.css)
- [page.tsx](file://frontend/app/page.tsx)
- [Sidebar.tsx](file://frontend/components/Sidebar.tsx)
- [Navbar.tsx](file://frontend/components/Navbar.tsx)
- [ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)

## Detailed Component Analysis

### Global Styles and Theme Tokens
- Purpose:
  - Centralize design tokens (colors, typography, spacing, shadows, radii).
  - Normalize base elements and set body defaults.
  - Provide font families via CSS variables for consistent fallbacks.
- Implementation highlights:
  - CSS custom properties define primary palette, backgrounds, text colors, borders, and radii.
  - Resets target * and common elements to ensure consistent baselines.
  - Body inherits font families from Next font variables.

Best practices:
- Keep tokens in a single place to maintain consistency.
- Use CSS variables for colors and typography to simplify theme switching.
- Prefer rem/em units for scalable layouts.

**Section sources**
- [globals.css](file://frontend/app/globals.css)
- [layout.tsx](file://frontend/app/layout.tsx)

### App Shell Layout (page.module.css and page.tsx)
- Purpose:
  - Compose the main layout: sidebar, navbar, and content area.
- Implementation highlights:
  - Container uses flexbox to arrange sidebar and main content.
  - Content area applies padding, max-width, and spacing.
  - Typography and color tokens are consumed from global variables.

Responsive patterns:
- Use media queries to adapt grid and spacing for smaller screens.
- Maintain readable line lengths and comfortable touch targets.

**Section sources**
- [page.module.css](file://frontend/app/page.module.css)
- [page.tsx](file://frontend/app/page.tsx)

### Sidebar Component (Sidebar.module.css and Sidebar.tsx)
- Purpose:
  - Provide navigation and profile header within a sticky sidebar.
- Implementation highlights:
  - Sticky positioning and rounded corners for modern look.
  - Active state uses primary color for emphasis.
  - Hover states provide subtle feedback.

Accessibility and UX:
- Ensure sufficient contrast for active states.
- Provide clear focus indicators if keyboard navigation is introduced.

**Section sources**
- [Sidebar.module.css](file://frontend/components/Sidebar.module.css)
- [Sidebar.tsx](file://frontend/components/Sidebar.tsx)

### Navbar Component (Navbar.module.css and Navbar.tsx)
- Purpose:
  - Present branding, navigation links, and actions.
- Implementation highlights:
  - Active link underlines primary color.
  - Hover effects scale icons slightly for tactile feedback.
  - Avatar container ensures consistent sizing.

**Section sources**
- [Navbar.module.css](file://frontend/components/Navbar.module.css)
- [Navbar.tsx](file://frontend/components/Navbar.tsx)

### ConciergeForm Component (ConciergeForm.module.css and ConciergeForm.tsx)
- Purpose:
  - Provide a form with grid-based sections for location, budget, rating, cuisines, and submission.
- Implementation highlights:
  - Grid layout organizes related controls.
  - Interactive states for buttons and radio options use active classes.
  - Gradient and shadow utilities create depth and emphasis.
  - Responsive adjustments for mobile layouts.

Responsive patterns:
- Media queries adjust grid columns and spacing for narrow screens.
- Touch-friendly targets and spacing improve usability.

**Section sources**
- [ConciergeForm.module.css](file://frontend/components/ConciergeForm.module.css)
- [ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)

### Legacy Web Styles (style.css)
- Purpose:
  - Separate legacy application styles; not integrated into the Next.js app.
- Observations:
  - Uses similar tokenization with CSS variables.
  - Includes utility classes and media queries for responsiveness.

Integration note:
- The legacy stylesheet is independent of the Next.js app. If integrating, ensure CSS Modules scoping does not conflict with global selectors.

**Section sources**
- [style.css](file://web/static/css/style.css)

## Dependency Analysis
- Build and runtime dependencies:
  - Next.js handles CSS Modules automatically during builds.
  - TypeScript and bundler settings support module resolution and JSX preservation.
- External libraries:
  - Icons are imported from lucide-react and applied as inline SVGs.
- Fonts:
  - Inter and Outfit are loaded via Next/font and exposed as CSS variables.

```mermaid
graph LR
N["Next.js Runtime"]
CM["CSS Modules Loader"]
TS["TypeScript + Bundler"]
L["lucide-react Icons"]
N --> CM
TS --> CM
CM --> P["page.module.css"]
CM --> S["Sidebar.module.css"]
CM --> NA["Navbar.module.css"]
CM --> F["ConciergeForm.module.css"]
L --> P
L --> S
L --> NA
L --> F
```

**Diagram sources**
- [next.config.mjs](file://frontend/next.config.mjs)
- [package.json](file://frontend/package.json)
- [tsconfig.json](file://frontend/tsconfig.json)
- [page.module.css](file://frontend/app/page.module.css)
- [Sidebar.module.css](file://frontend/components/Sidebar.module.css)
- [Navbar.module.css](file://frontend/components/Navbar.module.css)
- [ConciergeForm.module.css](file://frontend/components/ConciergeForm.module.css)

**Section sources**
- [next.config.mjs](file://frontend/next.config.mjs)
- [package.json](file://frontend/package.json)
- [tsconfig.json](file://frontend/tsconfig.json)

## Performance Considerations
- CSS delivery:
  - CSS Modules are bundled and optimized by Next.js; ensure production builds are used for deployment.
  - Minimize unused CSS by scoping styles tightly to components.
- Rendering:
  - Prefer transform and opacity for animations to leverage GPU acceleration.
  - Avoid layout thrashing by batching style reads/writes.
- Fonts:
  - Next/font preloads and subsets reduce font render-blocking; keep subsets minimal.
- Assets:
  - Inline small icons (as used) reduces HTTP requests; larger assets should be optimized and lazy-loaded when appropriate.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- Styles not applying:
  - Verify the component imports the CSS Module and applies class names correctly.
  - Ensure global CSS is included in the root layout.
- Conflicts or specificity issues:
  - Use component-scoped classes and avoid overly specific selectors.
  - Prefer modifier classes (active, hover) over repeated element selectors.
- Responsive breakpoints:
  - Confirm media queries are defined and placed appropriately within component modules.
- Fonts not loading:
  - Check that font variables are attached to the body and that subsets match intended locales.

**Section sources**
- [page.tsx](file://frontend/app/page.tsx)
- [layout.tsx](file://frontend/app/layout.tsx)
- [globals.css](file://frontend/app/globals.css)
- [Sidebar.module.css](file://frontend/components/Sidebar.module.css)
- [Navbar.module.css](file://frontend/components/Navbar.module.css)
- [ConciergeForm.module.css](file://frontend/components/ConciergeForm.module.css)

## Conclusion
The styling system leverages CSS Modules for component encapsulation and a global stylesheet for shared theme tokens and typography. This combination yields predictable, maintainable, and scalable styling across components while enabling responsive design and performance-conscious delivery. By adhering to naming conventions, scoping styles tightly, and optimizing build outputs, teams can maintain a consistent visual design system.

[No sources needed since this section summarizes without analyzing specific files]

## Appendices

### Browser Compatibility Considerations
- CSS custom properties are supported in modern browsers; consider fallbacks for older environments if needed.
- Flexbox and grid are broadly supported; ensure graceful degradation for older browsers.
- Media queries and modern selectors are widely supported; test on target devices.

[No sources needed since this section provides general guidance]