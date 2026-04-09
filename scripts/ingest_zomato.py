#!/usr/bin/env python3
"""Run from repo root: `python scripts/ingest_zomato.py` (no pip install required)."""

from __future__ import annotations

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]
_SRC = _ROOT / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from restaurant_rec.phases.phase1.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
