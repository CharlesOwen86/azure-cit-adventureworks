from __future__ import annotations

from pathlib import Path


def test_notebooks_are_databricks_source_and_two_layer(project_root: Path) -> None:
    names = [
        "01_mount_adls.py",
        "02_layer1_to_layer2.py",
        "03_quality_checks.py",
    ]
    for name in names:
        text = (project_root / "notebooks" / name).read_text(encoding="utf-8")
        assert text.startswith("# Databricks notebook source")
        assert "layer1" in text.lower() or "layer2" in text.lower()


def test_transform_notebook_skips_cancelled_status(project_root: Path) -> None:
    text = (project_root / "notebooks" / "02_layer1_to_layer2.py").read_text(encoding="utf-8")
    assert "STATUS_CANCELLED = 6" in text
    assert "fact_sales" in text
    assert "to_snake" in text
