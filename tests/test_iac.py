from __future__ import annotations

from pathlib import Path

FLAG_DEFAULT_FALSE = (
    "enable_storage",
    "enable_key_vault",
    "enable_data_factory",
    "enable_databricks",
    "enable_synapse",
)


def test_terraform_flags_default_off(project_root: Path) -> None:
    text = (project_root / "terraform" / "variables.tf").read_text(encoding="utf-8")
    for flag in FLAG_DEFAULT_FALSE:
        assert flag in text
    assert text.count("default     = false") >= 5


def test_bicep_flags_default_off(project_root: Path) -> None:
    main = (project_root / "bicep" / "main.bicep").read_text(encoding="utf-8")
    assert "param enableStorage bool = false" in main
    assert "param enableDataFactory bool = false" in main
    assert "param enableKeyVault bool = false" in main
    assert "param enableDatabricks bool = false" in main
    assert "param enableSynapse bool = false" in main
    storage = (project_root / "bicep" / "modules" / "storage.bicep").read_text(encoding="utf-8")
    assert "layer1" in storage
    assert "layer2" in storage
    assert "isHnsEnabled: true" in storage


def test_dev_parameters_do_not_enable_azure(project_root: Path) -> None:
    params = (project_root / "bicep" / "parameters.dev.json").read_text(encoding="utf-8")
    assert '"enableStorage": { "value": false }' in params
    assert "AccountKey" not in params
