from __future__ import annotations

import argparse
import sys

from restaurant_rec.config import load_config
from restaurant_rec.phases.phase1.pipeline import run_ingest


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Ingest Zomato HF dataset into canonical Parquet catalog.")
    p.add_argument(
        "--config",
        default=None,
        help="Path to config.yaml (default: ./config.yaml if present)",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Download and transform but do not write Parquet/manifest",
    )
    args = p.parse_args(argv)

    cfg = load_config(args.config)
    run_ingest(cfg, config_path=args.config, dry_run=args.dry_run, log=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
