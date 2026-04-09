"""Load `.env` then `.evn` from project root (supports common `.env` typo)."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


def project_root() -> Path:
    """Directory containing `pyproject.toml`, walking up from *start* or cwd."""
    start = Path.cwd()
    for p in [start, *start.parents]:
        if (p / "pyproject.toml").is_file():
            return p
    return start


def _merge_simple_env_file(path: Path) -> None:
    """Parse `KEY=value` lines (UTF-8 with BOM ok); does not override existing os.environ."""
    if not path.is_file():
        return
    raw = path.read_bytes()
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        text = raw.decode("utf-16", errors="replace")
    else:
        text = raw.decode("utf-8-sig", errors="replace")
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if "=" not in s:
            continue
        key, _, val = s.partition("=")
        key, val = key.strip(), val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


def load_project_dotenv() -> None:
    """Populate os.environ from `.env` and `.evn` if present (does not override existing vars)."""
    root = project_root()
    load_dotenv(root / ".env", override=False)
    load_dotenv(root / ".evn", override=False)
    _merge_simple_env_file(root / ".env")
    _merge_simple_env_file(root / ".evn")


def groq_api_key() -> str | None:
    """Groq expects `GROQ_API_KEY`; also accept `XAI_API_KEY` if user stored key there."""
    load_project_dotenv()
    return os.environ.get("GROQ_API_KEY") or os.environ.get("XAI_API_KEY")
