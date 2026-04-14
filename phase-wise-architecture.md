# Phase-Wise Architecture: AI-Powered Restaurant Recommendation System

**Detailed build specification** for the Zomato-style recommendation service described in `problemstatement.md`. This revision adds sequence flows, interface contracts, configuration shapes, error semantics, and operational guidance beyond the summary-level plan.

**Document version:** 2.4  
**Aligned with:** problem statement v1.9 (localities dropdown, `budget_max_inr` numerical value, fixed LLM restaurant count). All improvements.md have been successfully verified and integrated into backend/frontend layer. **Phase 3 LLM:** **Groq** (GroqCloud); API key in **`.env`** (see §Configuration reference).

**Recent Improvements (from improvements.md):**
1. ✅ Location dropdown - Single locality selector populated from API
2. ✅ Budget numerical value - Direct INR input instead of low/medium/high categories
3. ✅ Fixed restaurant count - Always send top 10 restaurants to LLM, return top 5 recommendations
4. ✅ Removed shortlist size from prompts - Simplified prompt structure

---

## Table of contents

1. [Executive summary](#executive-summary)
2. [Glossary](#glossary)
3. [System architecture (logical view)](#system-architecture-logical-view)
4. [Runtime sequence](#runtime-sequence)
5. [Configuration reference](#configuration-reference)
6. [Phase 1 — Catalog (detailed)](#phase-1--catalog-detailed)
7. [Phase 2 — Preferences and filtering (detailed)](#phase-2--preferences-and-filtering-detailed)
8. [Phase 3 — Groq integration (detailed)](#phase-3--groq-integration-detailed)
9. [Phase 4 — API and UI (detailed)](#phase-4--api-and-ui-detailed)
10. [Phase 5 — Hardening (detailed)](#phase-5--hardening-detailed)
11. [Cross-phase contracts](#cross-phase-contracts)
12. [Risks and limitations](#risks-and-limitations)
13. [Traceability](#traceability-to-problem-statement)
14. [Related documents](#related-documents)
15. [Deployment strategy](#deployment-strategy)

---

## Executive summary

The system is a **read-heavy pipeline**: a **versioned offline catalog** (Phase 1) is loaded into memory (or memory-mapped) at API startup. Each recommendation request **validates preferences** (Phase 2), **filters** to a **shortlist** bounded by configuration, **calls Groq** (GroqCloud / Groq API) with a structured prompt (Phase 3), then **merges** LLM rankings and explanations with **authoritative catalog fields** for the response (Phase 4). Phase 5 adds caching, structured logging, tests, and deployment discipline.

**Data is not loaded from Hugging Face on every request** unless you explicitly build that behavior. The intended pattern is: run **ingestion once** (or on schedule) → write `data/processed/restaurants.parquet` → the app **reads that file** at startup.

---

## Glossary

| Term | Meaning |
|------|---------|
| **Catalog** | Full set of cleaned restaurant rows in canonical schema. |
| **Shortlist** | Subset of catalog rows after deterministic filters, **fixed at 10 restaurants** for LLM ranking. |
| **Canonical schema** | Internal field names and types; stable across ingest, filter, prompt, and API. |
| **Merge** | Join LLM output (`restaurant_id`, `rank`, `explanation`) with catalog rows for display numerics and labels. |
| **Locality** | Fine-grained area string in the dataset; primary source for dropdown population. |
| **Budget** | Numerical INR value for maximum cost for two people (direct input, no categories). |

---

## System architecture (logical view)

```mermaid
flowchart TB
  subgraph offline["Offline / CI"]
    HF[Hugging Face dataset]
    ING[Ingest + validate + transform]
    ART[(restaurants.parquet)]
    HF --> ING --> ART
  end

  subgraph online["Online — FastAPI process"]
    LD[Catalog loader]
    API[HTTP API]
    F[Filter engine]
    LLM[Groq client]
    ORC[Recommend orchestrator]
    ART --> LD
    LD --> F
    API --> ORC
    ORC --> F
    ORC --> LLM
    F --> ORC
  end

  subgraph clients["Clients"]
    WEB[web/ static]
    NEXT[web-next/ Next.js]
    WEB --> API
    NEXT --> API
  end
```

**Boundary rule:** Phases 1–2 never call the network (except ingest script to HF). Phase 3 is the only routine production path that calls the **Groq** API.

---

## Runtime sequence

```mermaid
sequenceDiagram
  participant U as User / UI
  participant API as FastAPI
  participant F as Filter Phase 2
  participant G as Groq Phase 3
  participant C as Catalog in memory

  U->>API: POST /api/v1/recommend
  API->>API: Validate body → UserPreferences
  API->>F: filter_restaurants(catalog, prefs)
  F->>C: read rows
  F-->>API: FilterResult shortlist + empty_reason

  alt shortlist empty
    API-->>U: 200 items=[] summary=human message meta
  else shortlist non-empty
    API->>G: recommend(shortlist, prefs, prompt_version)
    G->>G: render template + HTTP call
    G-->>API: LLM JSON + parse
    API->>API: merge catalog facts by restaurant_id
    API-->>U: 200 items + summary + meta
  end
```

---

## Configuration reference

Use a single **`config.yaml`** (or layered env overrides) so ingest, tests, and API share tuning constants.

**Suggested shape (illustrative — names may match your repo):**

```yaml
paths:
  processed_catalog: data/processed/restaurants.parquet

dataset:
  huggingface_id: ManikaSaini/zomato-restaurant-recommendation
  split: train  # or as provided by dataset card

filter:
  # Fixed: Always send top 10 restaurants to LLM for ranking
  max_shortlist_candidates: 10
  # Optional: relax min_rating step if shortlist < k
  # min_rating_relax_delta: 0.5
  # min_rating_relax_max_attempts: 1

llm:
  provider: groq
  model: llama-3.3-70b-versatile  # example; confirm current Groq model IDs
  temperature: 0.3
  max_tokens: 2048
  request_timeout_seconds: 60
  prompt_version: v1
  # Fixed: Always return top 5 recommendations
  display_top_k: 5

api:
  cors_origins:
    - http://127.0.0.1:3000
    - http://localhost:3000
```

**Environment (secrets):**

| Variable | Required when | Notes |
|----------|----------------|-------|
| `GROQ_API_KEY` | Phase 3 / recommend | **Groq** API key (GroqCloud). Store in a **`.env`** file at the **project root** (or the directory your app loads env from). Load at runtime with `python-dotenv` or your framework’s equivalent so it becomes an environment variable. Add **`.env` to `.gitignore`**; commit only **`.env.example`** (placeholder values). Never commit real keys. Confirm naming in [Groq API documentation](https://console.groq.com/docs). |

**`.env` (project root, not committed):**

```env
GROQ_API_KEY=your_key_here
```

**`.env.example` (committed):**

```env
GROQ_API_KEY=
```

---

## Phase 1 — Catalog (detailed)

### 1.1 Objectives (expanded)

- **Reproducibility:** Same dataset revision + same script version → byte-identical or schema-identical output (document if non-deterministic).
- **Observability:** Log counts at each stage: raw rows → validated → transformed → written.
- **Contract stability:** Downstream phases depend only on canonical names in code, not HF column names.

### 1.2 Dataset source and load strategy

- **URI:** [ManikaSaini/zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation)
- **Libraries:** `datasets.load_dataset(...)` or download + Parquet export if offline builds are required.
- **Splits:** Use the split documented on the dataset card; fail fast if expected split is missing.

### 1.3 Column discovery and mapping

Before coding the final mapper, run a **one-off exploration** (notebook or script) that prints:

- Column names and dtypes
- Sample rows
- Null rates per column

Then maintain an explicit **mapping table** in code or YAML:

| Raw HF column (example placeholder) | Canonical field | Transform |
|--------------------------------------|-----------------|-----------|
| *(discovered)* | `name` | strip, collapse spaces |
| *(discovered)* | `city` / `location` | `normalize_city()` |
| *(discovered)* | `locality` | same normalization rules |
| *(discovered)* | `cuisines` | `parse_cuisine_list()` |
| *(discovered)* | `rating` | float, clip or drop invalid |
| *(discovered)* | `cost` / `approx_cost` | parse INR number → `cost_for_two` |

**Rule:** If the HF schema differs from assumptions, update this table once; do not scatter string column names across Phase 2–4.

### 1.4 Stable `id` generation

If the dataset provides no stable ID:

```
id = sha256( normalized_name + "|" + normalized_locality + "|" + normalized_city )[:16]
```

Document collision handling (extremely rare): if collision, append disambiguator from row index.

### 1.5 Validation rules (suggested)

| Check | Action on failure |
|-------|-------------------|
| Missing `name` | Drop row; increment counter `drop_missing_name` |
| Missing both city and locality | Drop or quarantine; document policy |
| `rating` outside [0, 5] (or dataset scale) | Drop or nullify per policy |
| `cost_for_two` unparseable | Set null; Phase 2 excludes from strict budget filter if policy says so |

### 1.6 Normalization functions (contract)

- **`normalize_city(s)` / `normalize_locality(s)`:** Unicode normalize, trim, title case, apply alias map (e.g. `Bengaluru` → `Bangalore`).
- **`parse_cuisine_list(s)`:** Split on `|`, `,`, `/`; trim; dedupe; case-fold for matching only (preserve display case in catalog if desired).

### 1.7 Artifact and provenance

- **Output:** `data/processed/restaurants.parquet` (Snappy or ZSTD compression).
- **Optional:** Write `data/processed/ingest_manifest.json` with `{ "rows_in", "rows_out", "dataset_id", "git_sha", "timestamp", "drop_counts" }` for audit.

### 1.8 Module layout (detailed)

| Path | Contents |
|------|----------|
| `restaurant_rec/phases/phase1/schema.py` | Pydantic/dataclass `RestaurantRecord`; JSON schema export optional |
| `restaurant_rec/phases/phase1/ingest.py` | HF load, column select |
| `restaurant_rec/phases/phase1/transform.py` | Normalizers, cuisine parser, id hash |
| `restaurant_rec/phases/phase1/validate.py` | Row validators; aggregated reports |
| `scripts/ingest_zomato.py` | CLI entry: `python scripts/ingest_zomato.py [--config config.yaml]` |

### 1.9 Exit criteria (detailed)

- [ ] Example canonical row documented as JSON in README or this doc’s appendix.
- [ ] Single CLI reproduces Parquet from HF.
- [ ] Logged table of drop reasons with counts ≥ 95% of removed rows explained.

---

## Phase 2 — Preferences and filtering (detailed)

### 2.1 Objectives (expanded)

- **Determinism:** Same catalog + same preferences → same shortlist (no randomness).
- **Bounded LLM input:** Shortlist row count ≤ `filter.max_shortlist_candidates` always.
- **Explainable empties:** UI can show *why* no results (location, cuisine, rating, budget).

### 2.2 Pydantic model (detailed constraints)

Illustrative API model for **POST /api/v1/recommend** (align field names with OpenAPI):

| Field | Python type | Validation | Notes |
|-------|---------------|------------|-------|
| `location` | `str` | `min_length=1`, strip | Matches catalog locality **or** city after same normalization as Phase 1 |
| `budget_max_inr` | `float` or `int` | `gt=0`, reasonable upper cap optional (e.g. ≤ 50000) | Business rule |
| `cuisine` | `str` or `list[str]` | non-empty after normalization | Accept comma-separated in UI if you coerce server-side |
| `min_rating` | `float` | `ge=0`, `le=5` (or dataset max) | |
| `extras` | `str \| None` | max length (e.g. 500) | Prompt injection mitigation: length limit only; no execution |

### 2.3 Empty reason codes (machine-readable)

Use an enum or string constants for `FilterResult.empty_reason`:

| Code | When |
|------|------|
| `NO_LOCATION_MATCH` | No rows match normalized `location` |
| `NO_CUISINE_MATCH` | Location OK but no cuisine match |
| `NO_RATING_MATCH` | Stricter filters eliminate all |
| `NO_BUDGET_MATCH` | No row with known `cost_for_two ≤ budget_max_inr` |
| `NO_MATCHES` | Generic after all filters |
| `null` | Shortlist non-empty |

API may map these to user-facing strings in Phase 4.

### 2.4 Filter algorithm (pseudocode)

```
df = catalog
df = df[ matches_location(df, prefs.location) ]
if df.empty: return FilterResult([], NO_LOCATION_MATCH)

df = df[ matches_cuisine(df, prefs.cuisine) ]
if df.empty: return FilterResult([], NO_CUISINE_MATCH)

df = df[ df.rating >= prefs.min_rating ]
if df.empty: return FilterResult([], NO_RATING_MATCH)

df = df[ cost_known(df) & (df.cost_for_two <= prefs.budget_max_inr) ]
# If policy allows unknown cost: OR include unknown; document clearly
if df.empty: return FilterResult([], NO_BUDGET_MATCH)

df = sort(df, by=[rating desc, votes desc])
# Fixed: Always return top 10 restaurants for LLM ranking
df = head(df, n=10)
return FilterResult(df, null)
```

**Policy decision (document in code comments):** Rows with **missing** `cost_for_two` — exclude from budget filter (strict) or include (lenient). Pick one and test both.

### 2.5 Optional relax pass

If product requires “always something”:

1. If shortlist empty and `min_rating_relax` enabled, lower `min_rating` by `delta` once and retry **only** the rating step.
2. Log `relax_applied: true` in `meta` for debugging.

### 2.6 Performance

- For catalogs &lt; ~200k rows, pandas/Polars in-memory filter is sufficient.
- For larger catalogs, consider Polars lazy scan, categorical dtypes for city/locality, or pre-index by city.

### 2.7 Exit criteria (detailed)

- [ ] Unit tests: each empty code path; full path with known fixture DataFrame.
- [ ] Benchmark log line optional: `filter_ms` for N rows in CI threshold.

---

## Phase 3 — Groq integration (detailed)

Phase 3 uses **Groq** (Groq LLM via **GroqCloud** / **Groq API**) for ranking, explanations, and optional summaries.

### 3.1 Objectives (expanded)

- **Grounding:** Model must only rank IDs present in the shortlist payload.
- **Structured output:** JSON first; degraded path documented.
- **Operational safety:** Timeouts, token limits, no key in logs.

### 3.2 Client setup and secrets

- **API key:** Keep the **Groq** API key in a **`.env`** file at the project root (or the directory the application loads environment variables from). Use `python-dotenv` (or FastAPI/pydantic-settings, etc.) so `GROQ_API_KEY` is available as `os.environ["GROQ_API_KEY"]` at runtime. **Do not commit** `.env`; commit only `.env.example` with an empty or placeholder value for `GROQ_API_KEY`.
- **SDK / HTTP:** Use the official **`groq`** Python package or an **OpenAI-compatible** client with `base_url` set to Groq’s OpenAI-compatible endpoint (see [Groq API docs](https://console.groq.com/docs)).
- **Auth:** Read the key from the environment (populated from `.env` in development): e.g. `api_key=os.environ["GROQ_API_KEY"]`.

### 3.3 Prompt structure (detailed outline)

**System message (fixed template + version id):**

- Role: expert dining recommender for Indian cities.
- Hard rules: Use **only** restaurants whose `id` appears in the provided JSON array. Do not invent venues. If the list is empty, output fixed JSON shape with empty recommendations.
- Style: concise, friendly, factual; cite rating and cost from the data when explaining.

**User message sections:**

1. **Preferences (human-readable):** locality/city, max budget for two in INR, cuisine, minimum rating, extras verbatim.
2. **Shortlist JSON:** Array of minimal objects sent to the model, e.g.  
   `{ "id", "name", "cuisines", "rating", "cost_for_two", "locality" }`  
   Omit long text fields to save tokens.

**Anti-hallucination:** Explicit line: “If you cannot justify a pick from the fields given, omit that restaurant.”

### 3.4 Example shortlist payload fragment (for prompt)

**Fixed:** Always sends exactly 10 restaurants (or fewer if filter results are limited).

```json
{
  "restaurants": [
    {
      "id": "a1b2c3d4",
      "name": "Example Diner",
      "cuisines": ["Italian", "Continental"],
      "rating": 4.2,
      "cost_for_two": 1200,
      "locality": "Koramangala"
    }
    // ... up to 10 restaurants total
  ],
  "task": "Return top 5 by fit. Output JSON only matching schema version v1."
}
```

### 3.5 Response parsing pipeline

1. Extract content from Groq chat completion.
2. Strip markdown fences if present (```json ... ```).
3. `json.loads` → validate with Pydantic model `LlmRecommendationResponse`.
4. On failure: **Retry once** with user message append: “Reply with valid JSON only, no markdown.”
5. On second failure: **Fallback** — sort shortlist by rating and assign generic explanation string; set `meta.degraded: true`.

### 3.6 Merge algorithm (display)

Input: validated `LlmRecommendationResponse`, catalog shortlist rows as dict keyed by `id`.

```
items = []
for rec in llm.recommendations sorted by rank:
    row = catalog_by_id.get(rec.restaurant_id)
    if row is None: log warning; skip  # model hallucinated id
    items.append({
      id, name, cuisines, rating, cost from row,
      explanation from rec,
      rank from rec
    })
```

Sort `items` by `rank`. Fill `summary` from LLM or default string if empty.

### 3.7 Error handling matrix

| Condition | Behavior |
|-----------|----------|
| Missing `GROQ_API_KEY` at runtime (not set after loading `.env`) | 503 or 500 with safe message; log error code |
| HTTP timeout | Retry 0–1 times; then fallback or 504 |
| Rate limit (429) | Backoff once; then error |
| Invalid JSON from model | Retry then fallback |

### 3.8 Exit criteria (detailed)

- [ ] ~10 manual or golden profiles documented.
- [ ] p50/p95 `duration_llm_ms` recorded for shortlist sizes 10, 40.
- [ ] Token estimate per call noted for cost planning.

---

## Phase 4 — API and UI (detailed)

### 4.1 REST contract summary

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/v1/health` or `/health` | Liveness; optional catalog loaded flag |
| GET | `/api/v1/localities` | Distinct localities for dropdown |
| GET | `/api/v1/locations` | Distinct cities (optional) |
| POST | `/api/v1/recommend` | Main recommendation |

### 4.2 POST `/api/v1/recommend` (OpenAPI-level detail)

- **Content-Type:** `application/json`
- **Success:** `200 OK` — even when `items` is empty (filters matched nothing).
- **Validation error:** `422 Unprocessable Entity` — FastAPI default `detail` array.
- **Server / LLM failure:** `502`/`503` as appropriate; never return stack traces to client in production.

**Response headers (optional):** `X-Prompt-Version`, `X-Request-Id` (UUID) for support.

### 4.3 Discovery endpoints

- **GET `/api/v1/localities`**
  - **200:** `{ "localities": ["...", "..."] }` sorted alphabetically.
  - **Source:** distinct non-null `locality` from catalog; if locality often null, document fallback to city list only.
- **GET `/api/v1/locations`**
  - **200:** `{ "locations": ["...", "..."] }` distinct cities.

### 4.4 FastAPI application structure (suggested)

| Router / module | Responsibility |
|-----------------|----------------|
| `phases/phase4/app.py` | Create app, lifespan: load catalog, load config |
| `phases/phase4/routes/recommend.py` | POST recommend |
| `phases/phase4/routes/discovery.py` | GET localities, locations |
| `phases/phase4/deps.py` | Injected `CatalogStore`, `Settings` |

**Lifespan:** On startup, load Parquet into DataFrame or Arrow table; fail fast if file missing with clear log (points user to Phase 1 CLI).

### 4.5 Static UI (`web/`)

- **Mount:** `app.mount("/static", StaticFiles(directory="web/static"), name="static")` and serve `index.html` at `/` or use `FileResponse`.
- **Behavior:** Form fields: locality (select from GET localities), budget, cuisine, min rating, extras. `fetch(POST /api/v1/recommend)`; render cards; empty state uses `summary` or mapped `empty_reason`.

### 4.6 Next.js UI (`web-next/`)

- **Dev:** Next.js dev server on port 3000; **proxy** API calls to FastAPI (`rewrites` in `next.config.js` or explicit `NEXT_PUBLIC_API_URL`).
- **CORS:** Allow local Next origin in `config.yaml` `api.cors_origins`.
- **Parity:** Same JSON body as static UI; shared TypeScript types optional.

### 4.7 Exit criteria (detailed)

- [ ] OpenAPI `/docs` shows all endpoints.
- [ ] Two manual test cases + one empty-locality case recorded.
- [ ] Empty and error copy reviewed.

---

## Phase 5 — Hardening (detailed)

### 5.1 Caching design

- **Key:** `SHA256( canonical_json(prefs) + "|" + hash_shortlist_ids + "|" + prompt_version + "|" + model )`
- **Backend:** In-process `functools.lru_cache` for demos; Redis for multi-worker deployments.
- **TTL:** Short (e.g. 60–300s) for demos to avoid stale catalog confusion after re-ingest.

### 5.2 Structured logging schema (per request)

```json
{
  "event": "recommend_complete",
  "request_id": "uuid",
  "shortlist_size": 35,
  "duration_filter_ms": 12,
  "duration_llm_ms": 420,
  "outcome": "success",
  "degraded": false,
  "prompt_version": "v1"
}
```

Do not log full prompts or API keys. Truncate `extras` if logged at all.

### 5.3 Testing matrix (expanded)

| Layer | What to test | Tooling |
|-------|----------------|---------|
| Phase 1 | Row counts, schema, id stability | pytest + temp dir |
| Phase 2 | Filter matrix, empty codes | pytest + DataFrame fixtures |
| Phase 3 | Template render snapshot | pytest + golden file |
| Phase 4 | OpenAPI contract, status codes | httpx `TestClient` |
| Phase 3 integration | Real Groq call | pytest `-m groq` optional, skipped in CI |

### 5.4 Deployment runbook (checklist)

1. Build container image; `COPY` app code; **do not** COPY `.env`.
2. Mount volume or bake `restaurants.parquet` for demo.
3. Set `GROQ_API_KEY` in orchestrator secrets (same value as in `.env` for local dev).
4. Health check hits `/health` and verifies catalog loaded.
5. On catalog update: rolling restart after new Parquet deploy.

### 5.5 Security checklist

- [ ] `.env` in `.gitignore`; pre-commit or CI secret scan.
- [ ] Rate limit public endpoints.
- [ ] Validate and bound string lengths on `extras` and free text.
- [ ] Dependency updates for `fastapi`, `httpx`, `groq`.

### 5.6 Exit criteria (detailed)

- [ ] Runbook committed as `docs/runbook.md` or section in README.
- [ ] One load test note (e.g. 10 concurrent users, p95 latency).

---

## Cross-phase contracts

### Restaurant record (canonical JSON shape)

Illustrative single row used internally and in prompts:

```json
{
  "id": "a1b2c3d4e5f67890",
  "name": "Example Diner",
  "city": "Bangalore",
  "locality": "Koramangala",
  "cuisines": ["Italian", "Pizza"],
  "rating": 4.2,
  "cost_for_two": 1200,
  "votes": 842
}
```

### End-to-end data flow

```
HF → ingest → Parquet → [startup load] → in-memory catalog
POST prefs → filter → shortlist → prompt → Groq → parse → merge → JSON response → UI
```

---

## Risks and limitations

| Risk | Mitigation |
|------|------------|
| LLM invents `restaurant_id` | Merge step drops unknown IDs; log warnings; optional re-prompt |
| Stale or biased dataset | Version manifest; periodic re-ingest; disclaimer in UI |
| Cost / rate limits on Groq | Cache, cap shortlist size, lower `max_tokens` |
| Prompt injection via `extras` | Length limits; treat as untrusted text; no tool execution |

---

## Traceability to problem statement

| Problem statement item | Phase(s) |
|------------------------|----------|
| Load HF Zomato dataset, extract fields | 1 |
| User preferences (locality/city, budget INR, cuisine, rating, extras) | 2, 4 |
| Filter + prepare data for LLM | 2, 3 |
| Prompt for reasoning and ranking | 3 |
| LLM rank + explanations + summary | 3 |
| Display name, cuisine, rating, cost, explanation | 4 |

---

## Related documents

- `problemstatement.md` — original problem statement and prompt history.
- `improvements.md` — tracked improvements (if present in repo).

---

## Appendix: Ingest command (placeholder)

Until the implementation exists, the exact command is project-specific. Target interface:

```bash
python scripts/ingest_zomato.py --config config.yaml
```

**Prerequisite:** Python env with `datasets`, `pandas` or `polars`, `pyarrow`. **Output:** `data/processed/restaurants.parquet` as configured in `paths.processed_catalog`.

---

## 15. Deployment Strategy

The system follows a **split-hosting architecture** to maximize the strengths of each platform, separating the compute-intensive recommendation engine from the high-performance user interface.

### 15.1 Deployment Architecture Overview

| Component | Platform | Purpose |
|-----------|----------|---------|
| **Backend API** | Streamlit Cloud | FastAPI server with LLM integration |
| **Frontend UI** | Vercel | Static HTML/JS frontend |
| **LLM Service** | Groq Cloud | Restaurant ranking and explanations |
| **Data Store** | Embedded | `restaurants.parquet` (51K restaurants) |

### 15.2 Deployment Architecture Diagram

```mermaid
graph TD
    subgraph Vercel_Cloud ["Frontend: Vercel"]
        UI[Static HTML/JS App]
        V_ENV[NEXT_PUBLIC_API_URL]
    end

    subgraph Streamlit_Cloud ["Backend: Streamlit"]
        ST[FastAPI on Streamlit]
        DATA[(restaurants.parquet)]
        S_ENV[GROQ_API_KEY]
    end

    subgraph External_Services ["Managed Services"]
        GRQ[Groq Cloud API]
    end

    User --> UI
    UI -- "HTTPS / REST API" --> ST
    ST -- "HTTPS / JSON" --> GRQ
    ST -- "Local File" --> DATA
```

---

## 16. Backend Deployment: Streamlit Cloud

### 16.1 Why Streamlit Cloud?
- **Free tier** for public repositories
- **GitHub integration** for automatic deployments
- **Python-native** environment (perfect for FastAPI + pandas)
- **Secrets management** built-in
- **Persistent** in-memory data across requests

### 16.2 Repository Structure for Streamlit

```
repo/
├── .streamlit/
│   └── secrets.toml          # Secrets (not committed)
├── src/
│   └── restaurant_rec/       # Main package
├── data/
│   └── processed/
│       └── restaurants.parquet  # Catalog data
├── app.py                    # Streamlit entry point
├── requirements.txt          # Python dependencies
└── README.md
```

### 16.3 Streamlit Configuration

**`.streamlit/config.toml`**:
```toml
[server]
headless = true
enableCORS = true
enableXsrfProtection = false

[browser]
serverAddress = "0.0.0.0"
serverPort = 8501
```

**`.streamlit/secrets.toml`** (local development):
```toml
GROQ_API_KEY = "your_groq_api_key_here"
```

**Streamlit Cloud Secrets** (production):
- Go to Streamlit Cloud dashboard → App → Settings → Secrets
- Add: `GROQ_API_KEY = your_groq_api_key_here`

### 16.4 Backend Entry Point (app.py)

```python
"""Streamlit entry point that runs FastAPI server."""
import streamlit as st
import uvicorn
from restaurant_rec.phases.phase4.app import create_app

# Load secrets
GROQ_API_KEY = st.secrets.get("GROQ_API_KEY", "")
if GROQ_API_KEY:
    import os
    os.environ["GROQ_API_KEY"] = GROQ_API_KEY

# Run FastAPI
app = create_app()

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8501)
```

### 16.5 CORS Configuration for Vercel

Update `config.yaml` to allow Vercel domain:

```yaml
api:
  cors_origins:
    - "https://your-app.vercel.app"
    - "https://your-app-git-main-yourname.vercel.app"
    - "http://localhost:3000"  # For local testing
```

### 16.6 Deployment Steps (Backend)

1. **Push code to GitHub**
   ```bash
   git add .
   git commit -m "Ready for Streamlit deployment"
   git push origin main
   ```

2. **Connect to Streamlit Cloud**
   - Go to [share.streamlit.io](https://share.streamlit.io)
   - Sign in with GitHub
   - Click "New app"
   - Select repository, branch, and main file path (`app.py`)
   - Click "Deploy"

3. **Add Secrets**
   - In Streamlit Cloud dashboard, go to app Settings → Secrets
   - Add `GROQ_API_KEY`
   - Restart the app

4. **Get Public URL**
   - App will be available at: `https://your-app-name.streamlit.app`
   - Note this URL for frontend configuration

---

## 17. Frontend Deployment: Vercel

### 17.1 Why Vercel?
- **Free tier** with generous limits
- **Global CDN** for fast static asset delivery
- **Automatic HTTPS**
- **GitHub integration** with preview deployments
- **Edge network** for low latency

### 17.2 Repository Structure for Vercel

```
repo/
├── web/                      # Frontend directory
│   ├── index.html           # Main HTML file
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css
│   │   └── js/
│   │       └── app.js
│   └── vercel.json          # Vercel configuration
├── vercel.json              # Root config (if needed)
└── README.md
```

### 17.3 Vercel Configuration

**`web/vercel.json`**:
```json
{
  "version": 2,
  "name": "restaurant-rec-frontend",
  "builds": [
    {
      "src": "index.html",
      "use": "@vercel/static"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "/index.html"
    }
  ],
  "env": {
    "NEXT_PUBLIC_API_URL": "https://your-backend.streamlit.app"
  }
}
```

### 17.4 Frontend API Configuration

Update `web/static/js/app.js` to use environment variable or hardcoded URL:

```javascript
// API Base URL - change this to your Streamlit backend URL
const API_BASE_URL = "https://your-backend.streamlit.app";

// Fetch localities
fetch(`${API_BASE_URL}/api/v1/locations`)
    .then(res => res.json())
    .then(data => { ... });
```

### 17.5 Deployment Steps (Frontend)

1. **Install Vercel CLI** (optional):
   ```bash
   npm i -g vercel
   ```

2. **Deploy via GitHub Integration** (Recommended):
   - Push frontend code to GitHub
   - Go to [vercel.com](https://vercel.com)
   - Sign in with GitHub
   - Click "Add New Project"
   - Import your repository
   - Set root directory to `web/`
   - Framework preset: "Other" (static)
   - Click "Deploy"

3. **Configure Environment Variables**:
   - In Vercel dashboard → Project → Settings → Environment Variables
   - Add: `NEXT_PUBLIC_API_URL = https://your-backend.streamlit.app`
   - Redeploy

4. **Alternative: CLI Deployment**:
   ```bash
   cd web
   vercel --prod
   ```

---

## 18. Integration Checklist

### 18.1 Pre-Deployment

- [ ] Backend runs locally with `uvicorn`
- [ ] Frontend connects to local backend successfully
- [ ] All API endpoints tested (locations, recommend)
- [ ] GROQ_API_KEY is valid and has quota
- [ ] CORS origins configured for production domains

### 18.2 Backend Deployment

- [ ] GitHub repo is public (for Streamlit Cloud free tier)
- [ ] `app.py` entry point configured
- [ ] `requirements.txt` includes all dependencies
- [ ] `restaurants.parquet` is in `data/processed/`
- [ ] Secrets added in Streamlit Cloud dashboard
- [ ] Backend URL is accessible and returns health check

### 18.3 Frontend Deployment

- [ ] API_BASE_URL updated to Streamlit backend URL
- [ ] `vercel.json` configured correctly
- [ ] Environment variable set in Vercel dashboard
- [ ] Frontend loads without errors
- [ ] Dropdown populates with localities
- [ ] Recommendation request succeeds

### 18.4 Post-Deployment Testing

- [ ] Full user flow works end-to-end
- [ ] Error handling works (empty results, API errors)
- [ ] Performance is acceptable (< 3s for recommendations)
- [ ] Mobile responsiveness verified

---

## 19. Troubleshooting

### 19.1 CORS Errors

**Symptom**: Frontend shows "Network Error" or CORS errors in console

**Solution**:
1. Check `config.yaml` cors_origins includes Vercel domain
2. Verify Streamlit app is running (not sleeping)
3. Check browser console for exact error message

### 19.2 Streamlit App Sleeping

**Symptom**: First request takes 30+ seconds

**Solution**:
- Streamlit Cloud free tier apps sleep after inactivity
- Consider upgrading or using a keep-alive service
- Add loading state in frontend to handle cold starts

### 19.3 Groq API Errors

**Symptom**: Recommendations return empty or error

**Solution**:
1. Check GROQ_API_KEY is set correctly in secrets
2. Verify API key has available quota
3. Check Streamlit logs for error details

---

## 20. Cost Estimates

| Service | Tier | Cost | Notes |
|---------|------|------|-------|
| **Streamlit Cloud** | Free | $0 | Public repos only, sleeps after inactivity |
| **Streamlit Cloud** | Teams | $25/mo | Private repos, always-on |
| **Vercel** | Hobby | $0 | Generous limits for static sites |
| **Vercel** | Pro | $20/mo | Team features, more bandwidth |
| **Groq API** | Pay-as-you-go | ~$0.001-0.01/request | Depends on model and tokens |

**Estimated Monthly Cost (Free Tier)**:
- Streamlit Cloud: $0
- Vercel: $0
- Groq API: $0-5 (depending on usage)
- **Total: $0-5/month**
