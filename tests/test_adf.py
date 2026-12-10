from __future__ import annotations

import json
from pathlib import Path


def _load(project_root: Path, rel: str) -> dict:
    return json.loads((project_root / rel).read_text(encoding="utf-8"))


def test_pipeline_covers_lookup_foreach_databricks_synapse(project_root: Path) -> None:
    pipeline = _load(project_root, "adf/factory/pipelines/pl-cit-adventureworks.json")
    names = {act["name"] for act in pipeline["properties"]["activities"]}
    assert names >= {
        "LookupSalesLtTables",
        "ForEachSalesLtTable",
        "DatabricksMount",
        "DatabricksCurateLayer2",
        "DatabricksQuality",
        "SynapseRefreshViews",
    }
    lookup = next(act for act in pipeline["properties"]["activities"] if act["name"] == "LookupSalesLtTables")
    assert "SalesLT" in lookup["typeProperties"]["source"]["sqlReaderQuery"]
    assert lookup["typeProperties"]["firstRowOnly"] is False


def test_sql_password_comes_from_key_vault_secret_name(project_root: Path) -> None:
    linked = _load(project_root, "adf/factory/linkedServices/ls-onprem-sql.json")
    password = linked["properties"]["typeProperties"]["password"]
    assert password["type"] == "AzureKeyVaultSecret"
    assert "secretName" in password
    blob = json.dumps(linked)
    assert "P@ss" not in blob
    assert "AccountKey=" not in blob


def test_layer1_dataset_uses_schema_table_parameters(project_root: Path) -> None:
    dataset = _load(project_root, "adf/factory/datasets/ds-adls-layer1-parquet.json")
    params = dataset["properties"]["parameters"]
    assert "schemaName" in params
    assert "tableName" in params
    assert "container" in params
    folder = dataset["properties"]["typeProperties"]["location"]["folderPath"]["value"]
    assert "raw/" in folder
    assert "schemaName" in folder


def test_self_hosted_ir_present(project_root: Path) -> None:
    ir = _load(project_root, "adf/factory/integrationRuntimes/ir-onprem-sql.json")
    assert ir["properties"]["type"] == "SelfHosted"


def test_arm_template_is_parameterized(project_root: Path) -> None:
    arm = _load(project_root, "adf/arm/factory.json")
    required = {
        "factoryName",
        "sqlServer",
        "sqlDatabase",
        "keyVaultBaseUrl",
        "storageAccount",
        "sqlPasswordSecretName",
    }
    assert required.issubset(arm["parameters"].keys())
    dumped = json.dumps(arm)
    assert "AccountKey=" not in dumped
