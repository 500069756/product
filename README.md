# Restaurant recommendation — Phase 1

Ingests [ManikaSaini/zomato-restaurant-recommendation](https://huggingface.co/datasets/ManikaSaini/zomato-restaurant-recommendation) into a canonical Parquet catalog (`data/processed/restaurants.parquet`).

## Setup

```powershell
cd path\to\docs
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

For Phase 3 (Groq), copy `.env.example` to `.env` and set `GROQ_API_KEY` ([Groq console](https://console.groq.com/)). If you use a typo filename `.evn`, that is loaded too. Prefer **`GROQ_API_KEY`**; `XAI_API_KEY` is also accepted if that is where your key is stored.

## Run ingest

From this directory (with `config.yaml` present):

```powershell
ingest-zomato
```

Or without installing the package:

```powershell
python scripts\ingest_zomato.py
```

Options: `--config path\to\config.yaml`, `--dry-run` (no files written).

## Output

- `data/processed/restaurants.parquet` — canonical columns: `id`, `name`, `city`, `locality`, `cuisines`, `rating`, `cost_for_two`, `votes`, `address`, `raw_features`
- `data/processed/ingest_manifest.json` — row counts, drop reasons, timestamp

## Source layout

```text
src/restaurant_rec/
  config.py                 # shared AppConfig / YAML
  phases/
    phase1/                 # catalog ingest
    phase2/                 # preferences + filter
    phase3/                 # Groq ranking + JSON parse
    phase4/                 # API (placeholder)
```

Imports use the `phases` package, for example:
`from restaurant_rec.phases.phase1 import run_ingest` and
`from restaurant_rec.phases.phase2 import filter_restaurants`.

## Tests

```powershell
pytest
```

Live Groq checks (need a real key in `.env` or `.evn`; skipped automatically if missing):

```powershell
pytest tests/test_groq_integration.py -v
```
