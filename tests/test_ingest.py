from __future__ import annotations

from azure_cit.catalog import DROP_ON_INGEST, TABLES
from azure_cit.paths import layer1_table_dir
from azure_cit.samples import TABLE_ROWS


def test_layer1_parquet_counts(lake_ready: dict[str, dict[str, int]]) -> None:
    for spec in TABLES:
        assert lake_ready["layer1"][spec.name] == len(TABLE_ROWS[spec.name])
        path = layer1_table_dir("SalesLT", spec.name) / f"{spec.name}.parquet"
        assert path.is_file()


def test_restricted_columns_never_defined_on_samples() -> None:
    for rows in TABLE_ROWS.values():
        for row in rows:
            assert DROP_ON_INGEST.isdisjoint(row.keys())
