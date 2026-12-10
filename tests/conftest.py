from __future__ import annotations

from pathlib import Path

import pytest

from azure_cit.ingest import ingest_all
from azure_cit.samples import write_sample_csvs
from azure_cit.transform import transform_all

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def project_root() -> Path:
    return ROOT


@pytest.fixture(scope="session")
def lake_ready() -> dict[str, dict[str, int]]:
    write_sample_csvs()
    layer1 = ingest_all()
    layer2 = transform_all()
    return {"layer1": layer1, "layer2": layer2}
