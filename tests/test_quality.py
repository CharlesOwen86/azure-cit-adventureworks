from __future__ import annotations

from azure_cit.quality import evaluate


def test_quality_gates_pass_on_seed(lake_ready: dict[str, dict[str, int]]) -> None:
    del lake_ready
    report = evaluate()
    failed = [gate.name for gate in report.gates if not gate.ok]
    assert report.ok, failed
