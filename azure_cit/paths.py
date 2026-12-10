from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "data" / "samples"
LAKE = ROOT / "data" / "lake"
LAYER1 = LAKE / "layer1"
LAYER2 = LAKE / "layer2"
SCHEMA = "SalesLT"


def sample_table_dir() -> Path:
    return SAMPLES / SCHEMA


def layer1_table_dir(schema: str, table: str) -> Path:
    return LAYER1 / "raw" / schema / table


def layer2_table_dir(table: str) -> Path:
    return LAYER2 / "curated" / table
