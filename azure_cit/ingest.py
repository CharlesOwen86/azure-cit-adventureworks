"""Layer 1 ingest: on-prem-shaped CSVs land as parquet under lake/layer1/raw.

Mirrors the ADF Copy sink from Chris In Tech Part 3: schema/table folders,
parquet (columnar) files. Credential-like columns are dropped before write.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from azure_cit.catalog import DROP_ON_INGEST, SCHEMA, TABLES
from azure_cit.paths import LAYER1, layer1_table_dir, sample_table_dir


def read_sample_csv(table: str, samples: Path | None = None) -> pd.DataFrame:
    path = (samples or sample_table_dir()) / f"{table}.csv"
    if not path.is_file():
        raise FileNotFoundError(f"missing sample CSV: {path}")
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def drop_restricted_columns(frame: pd.DataFrame) -> pd.DataFrame:
    keep = [col for col in frame.columns if col not in DROP_ON_INGEST]
    return frame.loc[:, keep].copy()


def write_layer1_table(table: str, frame: pd.DataFrame, schema: str = SCHEMA) -> Path:
    out_dir = layer1_table_dir(schema, table)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{table}.parquet"
    drop_restricted_columns(frame).to_parquet(out_path, index=False)
    return out_path


def ingest_all(samples: Path | None = None, schema: str = SCHEMA) -> dict[str, int]:
    LAYER1.mkdir(parents=True, exist_ok=True)
    counts: dict[str, int] = {}
    for spec in TABLES:
        frame = read_sample_csv(spec.name, samples=samples)
        write_layer1_table(spec.name, frame, schema=schema)
        counts[spec.name] = int(len(frame))
    return counts
