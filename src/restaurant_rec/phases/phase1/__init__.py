"""Phase 1: Hugging Face ingest, canonical schema, Parquet catalog."""

from restaurant_rec.phases.phase1.pipeline import IngestReport, run_ingest

__all__ = ["run_ingest", "IngestReport"]
