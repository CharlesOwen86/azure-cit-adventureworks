from __future__ import annotations

from pathlib import Path

from azure_cit.scan import scan_tree


def test_repo_has_no_secrets(project_root: Path) -> None:
    report = scan_tree(project_root)
    assert report.ok, [f"{item.path}:{item.line} {item.kind}" for item in report.findings]
    assert report.files_scanned > 10
