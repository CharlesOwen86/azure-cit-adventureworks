from __future__ import annotations

from pathlib import Path


def test_powerbi_notes_use_directquery_and_dax(project_root: Path) -> None:
    notes = (project_root / "powerbi" / "README.md").read_text(encoding="utf-8")
    model = (project_root / "powerbi" / "model.md").read_text(encoding="utf-8")
    assert "DirectQuery" in notes
    assert "vw_fact_sales" in notes
    assert "Total Sales" in model
    assert "pbix" not in notes.lower() or "no `.pbix`" in notes.lower()
