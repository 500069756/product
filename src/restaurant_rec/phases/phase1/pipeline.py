from __future__ import annotations

import json
import subprocess
import sys
import time
from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from restaurant_rec import __version__
from restaurant_rec.config import AppConfig, load_config, resolve_path
from restaurant_rec.phases.phase1.ingest import dataset_to_dataframe, load_hf_dataset
from restaurant_rec.phases.phase1.mapping import raw_row_to_record
from restaurant_rec.phases.phase1.transform import disambiguate_duplicate_ids
from restaurant_rec.phases.phase1.validate import validation_error_code


@dataclass
class IngestReport:
    rows_in: int
    rows_out: int
    drop_counts: dict[str, int] = field(default_factory=dict)
    output_path: str = ""
    manifest_path: str = ""
    duration_seconds: float = 0.0


def run_ingest(
    config: AppConfig | None = None,
    *,
    config_path: str | Path | None = None,
    dry_run: bool = False,
    log: bool = True,
) -> IngestReport:
    """
    Load HF dataset → canonical rows → validate → dedupe ids → write Parquet + manifest.

    If `dry_run` is True, skips writing files (still downloads data).
    """
    t0 = time.perf_counter()
    if config is None:
        config = load_config(config_path)

    ds = load_hf_dataset(config)
    rows_in = len(ds)
    if log:
        print(f"[ingest] loaded {rows_in} rows from {config.dataset.huggingface_id}", file=sys.stderr)

    df = dataset_to_dataframe(ds)
    drop_counter: Counter[str] = Counter()
    records = []

    for raw in df.to_dict(orient="records"):
        rec = raw_row_to_record(raw)
        err = validation_error_code(rec)
        if err:
            drop_counter[err] += 1
            continue
        records.append(rec)

    records = disambiguate_duplicate_ids(records)
    rows_out = len(records)

    out_path = resolve_path(config, "processed_catalog")
    manifest_path = out_path.with_name("ingest_manifest.json")

    if not dry_run:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_df = pd.DataFrame([r.model_dump_parquet_row() for r in records])
        out_df.to_parquet(out_path, index=False, engine="pyarrow")

        git_sha = _try_git_sha()
        manifest = {
            "rows_in": rows_in,
            "rows_out": rows_out,
            "dataset_id": config.dataset.huggingface_id,
            "split": config.dataset.split,
            "package_version": __version__,
            "git_sha": git_sha,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "drop_counts": dict(drop_counter),
            "output": str(out_path.as_posix()),
        }
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        if log:
            print(f"[ingest] wrote {rows_out} rows -> {out_path}", file=sys.stderr)
            print(f"[ingest] manifest -> {manifest_path}", file=sys.stderr)

    elapsed = time.perf_counter() - t0
    if log:
        print(
            f"[ingest] drops: {dict(drop_counter)} | {elapsed:.1f}s",
            file=sys.stderr,
        )

    return IngestReport(
        rows_in=rows_in,
        rows_out=rows_out,
        drop_counts=dict(drop_counter),
        output_path=str(out_path) if not dry_run else "",
        manifest_path=str(manifest_path) if not dry_run else "",
        duration_seconds=elapsed,
    )


def _try_git_sha() -> str | None:
    try:
        p = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
            cwd=Path.cwd(),
        )
        if p.returncode == 0:
            return p.stdout.strip()[:12]
    except (OSError, subprocess.TimeoutExpired):
        pass
    return None
