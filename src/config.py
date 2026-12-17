"""Shared paths. Everything is relative to the repo root."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
IMAGES = ROOT / "images"
REPORTS = ROOT / "reports"

for _p in (RAW, PROC, IMAGES, REPORTS):
    _p.mkdir(parents=True, exist_ok=True)
