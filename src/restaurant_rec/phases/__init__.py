"""
Phase-scoped implementation packages.

- `phase1` — Hugging Face ingest, canonical schema, Parquet catalog
- `phase2` — User preferences, catalog load, deterministic filter
- `phase3` — LLM / Groq orchestration
- `phase4` — API and presentation (placeholder)

Import examples: ``from restaurant_rec.phases.phase1 import run_ingest``;
``from restaurant_rec.phases.phase2 import filter_restaurants``.
"""
