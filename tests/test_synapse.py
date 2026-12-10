from __future__ import annotations

from pathlib import Path


def test_synapse_sql_defines_external_source_and_views(project_root: Path) -> None:
    external = (project_root / "synapse" / "01_external.sql").read_text(encoding="utf-8")
    views = (project_root / "synapse" / "02_views.sql").read_text(encoding="utf-8")
    proc = (project_root / "synapse" / "03_sp_refresh.sql").read_text(encoding="utf-8")
    assert "ds_layer2_curated" in external
    assert "Managed Identity" in external
    assert "PARQUET" in external
    for name in ("vw_dim_customer", "vw_dim_product", "vw_dim_date", "vw_fact_sales"):
        assert name in views
    assert "sp_refresh_reporting_views" in proc
    assert "OPENROWSET" in views
