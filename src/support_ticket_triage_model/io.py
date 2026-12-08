"""Paths and small helpers shared by the scripts."""

from __future__ import annotations

import json
import os
import platform
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
PREDS = ROOT / "data" / "preds"
RESULTS = ROOT / "results"
DATASETS = ("banking77", "bitext")


def threads() -> int:
    return int(os.environ.get("TRIAGE_THREADS", "2"))


def write_json(name: str, payload: dict) -> Path:
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / name
    path.write_text(json.dumps(payload, indent=2, sort_keys=False) + "\n")
    return path


def environment() -> dict:
    return {
        "python": platform.python_version(),
        "machine": platform.machine(),
        "threads": threads(),
        "packages": {p: version(p) for p in ("scikit-learn", "numpy", "pandas", "sentence-transformers", "torch")},
    }
