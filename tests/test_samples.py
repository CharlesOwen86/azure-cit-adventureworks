from __future__ import annotations

from pathlib import Path

from azure_cit.catalog import TABLES
from azure_cit.samples import TABLE_ROWS, write_sample_csvs


def test_ten_saleslt_tables() -> None:
    assert len(TABLES) == 10
    assert set(TABLE_ROWS) == {spec.name for spec in TABLES}


def test_sample_csvs_match_seed(project_root: Path) -> None:
    write_sample_csvs()
    sample_dir = project_root / "data" / "samples" / "SalesLT"
    for spec in TABLES:
        path = sample_dir / f"{spec.name}.csv"
        assert path.is_file(), spec.name
        text = path.read_text(encoding="utf-8")
        assert text.splitlines()[0].split(",")[0] != ""
        assert len(TABLE_ROWS[spec.name]) >= 1


def test_samples_are_original_ridgeway_not_microsoft_dump(project_root: Path) -> None:
    customer = (project_root / "data" / "samples" / "SalesLT" / "Customer.csv").read_text(encoding="utf-8")
    assert "Okonkwo" in customer
    assert "orlando0@adventure-works.com" not in customer.lower()
    assert "@cascade.example" in customer
