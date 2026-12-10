from __future__ import annotations

from pathlib import Path


def test_github_actions_lints_tests_scans_and_validates_terraform(project_root: Path) -> None:
    workflow = (project_root / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    assert "ruff check" in workflow
    assert "pytest" in workflow
    assert "python -m azure_cit scan" in workflow
    assert "python -m azure_cit run" in workflow
    assert "terraform fmt" in workflow
    assert "terraform validate" in workflow
    assert "terraform init -backend=false" in workflow
    assert "terraform apply" not in workflow
    assert "terraform plan" not in workflow
    assert "az deployment" not in workflow


def test_readme_has_mermaid_and_playlist(project_root: Path) -> None:
    readme = (project_root / "README.md").read_text(encoding="utf-8")
    assert "```mermaid" in readme
    assert "4RMH2ihP6HI" in readme
    assert "PL1Y-7gc8KedNINs1-H2c7dskbVKnDEkkS" in readme
    assert "layer1" in readme
    assert "layer2" in readme
    assert "MIT" in readme


def test_license_is_mit(project_root: Path) -> None:
    license_text = (project_root / "LICENSE").read_text(encoding="utf-8")
    assert license_text.startswith("MIT License")
