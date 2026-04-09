# CORS Configuration & Static File Serving

<cite>
**Referenced Files in This Document**
- [app.py](file://src/restaurant_rec/phases/phase4/app.py)
- [config.py](file://src/restaurant_rec/config.py)
- [config.yaml](file://config.yaml)
- [discovery.py](file://src/restaurant_rec/phases/phase4/routes/discovery.py)
- [recommend.py](file://src/restaurant_rec/phases/phase4/routes/recommend.py)
- [index.html](file://web/index.html)
- [style.css](file://web/static/css/style.css)
- [app.js](file://web/static/js/app.js)
- [next.config.mjs](file://frontend/next.config.mjs)
- [package.json](file://frontend/package.json)
- [tsconfig.json](file://frontend/tsconfig.json)
- [page.tsx](file://frontend/app/page.tsx)
- [ConciergeForm.tsx](file://frontend/components/ConciergeForm.tsx)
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
This document explains how Cross-Origin Resource Sharing (CORS) is configured and enforced, and how static assets are served for the web interface. It covers:
- CORS middleware setup, including allowed origins, credentials handling, and header/method allowances
- Static file serving for the web interface, including directory mounting, file path resolution, and caching strategies
- Index.html serving mechanism and fallback behavior
- Configuration examples for different deployment environments
- Security considerations for CORS settings
- Troubleshooting common static file serving issues
- Performance optimization for static assets and CDN integration patterns

## Project Structure
The backend is a FastAPI application that serves both API endpoints and static assets. The frontend is a Next.js application that can be used to develop and build the UI independently. The web assets (CSS, JS, and index.html) are served from the backend under the /static route.

```mermaid
graph TB
subgraph "Backend (FastAPI)"
A["app.py<br/>create_app()"]
B["Static Files Mount<br/>/static -> web/static"]
C["Index Handler<br/>GET / -> web/index.html"]
D["Routes<br/>/api/v1/discovery, /api/v1/recommend"]
end
subgraph "Web Assets"
E["index.html"]
F["static/css/style.css"]
G["static/js/app.js"]
end
subgraph "Frontend (Next.js)"
H["next.config.mjs"]
I["package.json"]
J["tsconfig.json"]
K["app/page.tsx"]
L["components/ConciergeForm.tsx"]
end
A --> B
A --> C
A --> D
B --> E
B --> F
B --> G
H --> I
J --> K
K --> L
```

**Diagram sources**
- [app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [index.html:1-248](file://web/index.html#L1-L248)
- [style.css:1-866](file://web/static/css/style.css#L1-L866)
- [app.js:1-144](file://web/static/js/app.js#L1-L144)
- [next.config.mjs:1-5](file://frontend/next.config.mjs#L1-L5)
- [package.json:1-26](file://frontend/package.json#L1-L26)
- [tsconfig.json:1-27](file://frontend/tsconfig.json#L1-L27)
- [page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)
- [ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)

**Section sources**
- [app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [config.yaml:23-28](file://config.yaml#L23-L28)

## Core Components
- CORS Middleware: Dynamically enabled based on configuration, allowing credentials and all methods/headers.
- Static File Serving: Mounted under /static to serve web/index.html and assets.
- Index Handler: Serves index.html at the root path.
- API Routes: Discovery and recommendation endpoints consume the catalog and return structured responses.

**Section sources**
- [app.py:47-54](file://src/restaurant_rec/phases/phase4/app.py#L47-L54)
- [app.py:64](file://src/restaurant_rec/phases/phase4/app.py#L64)
- [app.py:66-68](file://src/restaurant_rec/phases/phase4/app.py#L66-L68)
- [discovery.py:14-21](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L21)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

## Architecture Overview
The backend FastAPI app initializes configuration, loads the catalog, optionally enables CORS, mounts static assets, and exposes API routes. The frontend Next.js app can be built and deployed separately, while the backend serves the SPA via / and static assets via /static.

```mermaid
sequenceDiagram
participant Client as "Browser"
participant Backend as "FastAPI App"
participant Static as "Static Files"
participant API as "API Routes"
Client->>Backend : GET /
Backend-->>Client : 200 FileResponse(web/index.html)
Client->>Static : GET /static/css/style.css
Static-->>Client : 200 text/css
Client->>Static : GET /static/js/app.js
Static-->>Client : 200 application/javascript
Client->>API : GET /api/v1/localities
API-->>Client : 200 application/json
Client->>API : POST /api/v1/recommend
API-->>Client : 200 application/json
```

**Diagram sources**
- [app.py:66-68](file://src/restaurant_rec/phases/phase4/app.py#L66-L68)
- [app.py:64](file://src/restaurant_rec/phases/phase4/app.py#L64)
- [discovery.py:14-21](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L21)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

## Detailed Component Analysis

### CORS Configuration
- Dynamic Enablement: CORS middleware is added only when configured origins are present.
- Allowed Origins: Controlled via configuration; supports wildcard for development.
- Credentials: Explicitly allowed to support cookie-based auth if needed.
- Methods and Headers: All methods and headers permitted for flexibility.

```mermaid
flowchart TD
Start(["Startup"]) --> LoadCfg["Load Config"]
LoadCfg --> HasOrigins{"cors_origins set?"}
HasOrigins --> |No| SkipCORS["Skip CORS Middleware"]
HasOrigins --> |Yes| AddCORS["Add CORSMiddleware<br/>allow_origins, allow_credentials=True,<br/>allow_methods=[*], allow_headers=[*]"]
AddCORS --> Ready(["App Ready"])
SkipCORS --> Ready
```

**Diagram sources**
- [app.py:47-54](file://src/restaurant_rec/phases/phase4/app.py#L47-L54)
- [config.py:36-38](file://src/restaurant_rec/config.py#L36-L38)
- [config.yaml:23-28](file://config.yaml#L23-L28)

**Section sources**
- [app.py:47-54](file://src/restaurant_rec/phases/phase4/app.py#L47-L54)
- [config.py:36-38](file://src/restaurant_rec/config.py#L36-L38)
- [config.yaml:23-28](file://config.yaml#L23-L28)

### Static File Serving
- Mount Point: /static is mounted to the web/static directory.
- Asset Resolution: CSS and JS are referenced from index.html using absolute paths under /static.
- Index Serving: Root path returns index.html as a FileResponse.

```mermaid
sequenceDiagram
participant Browser as "Browser"
participant App as "FastAPI App"
participant FS as "File System"
Browser->>App : GET /static/css/style.css
App->>FS : open("web/static/css/style.css")
FS-->>App : File Handle
App-->>Browser : 200 text/css
Browser->>App : GET /static/js/app.js
App->>FS : open("web/static/js/app.js")
FS-->>App : File Handle
App-->>Browser : 200 application/javascript
Browser->>App : GET /
App-->>Browser : 200 FileResponse("web/index.html")
```

**Diagram sources**
- [app.py:64](file://src/restaurant_rec/phases/phase4/app.py#L64)
- [app.py:66-68](file://src/restaurant_rec/phases/phase4/app.py#L66-L68)
- [index.html:13](file://web/index.html#L13)
- [index.html:245](file://web/index.html#L245)

**Section sources**
- [app.py:64](file://src/restaurant_rec/phases/phase4/app.py#L64)
- [app.py:66-68](file://src/restaurant_rec/phases/phase4/app.py#L66-L68)
- [index.html:13](file://web/index.html#L13)
- [index.html:245](file://web/index.html#L245)

### Index.html Serving Mechanism
- The root endpoint returns index.html as a FileResponse.
- The HTML references static assets via /static paths.
- The JavaScript in index.html makes API calls to /api/v1/localities and /api/v1/recommend.

```mermaid
sequenceDiagram
participant Client as "Client"
participant App as "FastAPI App"
participant HTML as "index.html"
Client->>App : GET /
App->>HTML : read("web/index.html")
HTML-->>App : bytes
App-->>Client : 200 text/html
Client->>App : GET /api/v1/localities
App-->>Client : 200 application/json
Client->>App : POST /api/v1/recommend
App-->>Client : 200 application/json
```

**Diagram sources**
- [app.py:66-68](file://src/restaurant_rec/phases/phase4/app.py#L66-L68)
- [index.html:13](file://web/index.html#L13)
- [index.html:245](file://web/index.html#L245)
- [discovery.py:14-21](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L21)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

**Section sources**
- [app.py:66-68](file://src/restaurant_rec/phases/phase4/app.py#L66-L68)
- [index.html:13](file://web/index.html#L13)
- [index.html:245](file://web/index.html#L245)
- [discovery.py:14-21](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L21)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

### Frontend Integration Notes
- The frontend Next.js app is separate from the backend and can be built independently.
- The backend serves the SPA at / and static assets at /static.
- The frontend’s own build artifacts are not used by the backend unless explicitly copied into web/static.

**Section sources**
- [next.config.mjs:1-5](file://frontend/next.config.mjs#L1-L5)
- [package.json:1-26](file://frontend/package.json#L1-L26)
- [tsconfig.json:1-27](file://frontend/tsconfig.json#L1-L27)
- [page.tsx:1-28](file://frontend/app/page.tsx#L1-L28)
- [ConciergeForm.tsx:1-101](file://frontend/components/ConciergeForm.tsx#L1-L101)

## Dependency Analysis
- app.py depends on:
  - config.py for loading configuration and resolving paths
  - phase4 routes for API endpoints
  - FastAPI staticfiles and FileResponse for serving assets
- routes depend on:
  - Catalog loader and models
  - Pydantic models for request/response validation
- index.html depends on:
  - style.css and app.js under /static
  - API endpoints under /api/v1

```mermaid
graph LR
CFG["config.py"] --> APP["app.py"]
APP --> DISC["routes/discovery.py"]
APP --> REC["routes/recommend.py"]
APP --> STAT["StaticFiles(/static)"]
STAT --> HTML["index.html"]
HTML --> CSS["static/css/style.css"]
HTML --> JS["static/js/app.js"]
DISC --> API1["/api/v1/localities"]
REC --> API2["/api/v1/recommend"]
```

**Diagram sources**
- [config.py:48-66](file://src/restaurant_rec/config.py#L48-L66)
- [app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [discovery.py:14-21](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L21)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)
- [index.html:13](file://web/index.html#L13)
- [index.html:245](file://web/index.html#L245)

**Section sources**
- [config.py:48-66](file://src/restaurant_rec/config.py#L48-L66)
- [app.py:38-71](file://src/restaurant_rec/phases/phase4/app.py#L38-L71)
- [discovery.py:14-21](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L21)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

## Performance Considerations
- Static asset delivery: Serve /static via a CDN or reverse proxy with compression and cache headers to reduce latency and bandwidth.
- Cache headers: Configure long-lived cache for immutable assets (e.g., hashed filenames) and appropriate cache-control for index.html.
- Minification: Minify CSS and JS to reduce transfer size.
- Bundling: Prefer bundling and minification in a production build pipeline for the frontend if serving from the backend.
- CDN integration: Point CDN origin to the backend /static route and configure cache policies per file type.
- Gzip/Brotli: Enable compression at the web server or CDN level.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide
- CORS errors in browser console:
  - Verify cors_origins in config.yaml includes the frontend origin(s).
  - Ensure allow_credentials is set appropriately if cookies are used.
  - Confirm allow_methods and allow_headers include the requests being made.
  - Reference: [app.py:47-54](file://src/restaurant_rec/phases/phase4/app.py#L47-L54), [config.yaml:23-28](file://config.yaml#L23-L28)

- Static assets not loading:
  - Confirm /static mount exists and points to web/static.
  - Check that index.html references assets with /static paths.
  - Reference: [app.py:64](file://src/restaurant_rec/phases/phase4/app.py#L64), [index.html:13](file://web/index.html#L13), [index.html:245](file://web/index.html#L245)

- index.html not served:
  - Ensure root handler returns FileResponse("web/index.html").
  - Reference: [app.py:66-68](file://src/restaurant_rec/phases/phase4/app.py#L66-L68)

- API calls failing:
  - Validate /api/v1 routes exist and return expected JSON.
  - Reference: [discovery.py:14-21](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L21), [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

**Section sources**
- [app.py:47-54](file://src/restaurant_rec/phases/phase4/app.py#L47-L54)
- [config.yaml:23-28](file://config.yaml#L23-L28)
- [app.py:64](file://src/restaurant_rec/phases/phase4/app.py#L64)
- [app.py:66-68](file://src/restaurant_rec/phases/phase4/app.py#L66-L68)
- [index.html:13](file://web/index.html#L13)
- [index.html:245](file://web/index.html#L245)
- [discovery.py:14-21](file://src/restaurant_rec/phases/phase4/routes/discovery.py#L14-L21)
- [recommend.py:29-93](file://src/restaurant_rec/phases/phase4/routes/recommend.py#L29-L93)

## Conclusion
The backend FastAPI application provides a clean separation between API endpoints and static assets. CORS is configurable and enabled only when origins are specified, ensuring secure defaults. Static assets are served efficiently under /static, and index.html is returned at the root for SPA behavior. For production, pair the backend with a CDN and proper caching strategies to optimize performance and scalability.

[No sources needed since this section summarizes without analyzing specific files]