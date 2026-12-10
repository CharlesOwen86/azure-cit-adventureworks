# Databricks notebook source
# MAGIC %md
# MAGIC # Mount ADLS Gen2 (layer1 raw, layer2 curated)
# MAGIC
# MAGIC Chris In Tech Part 4 uses Databricks against the same lake ADF just filled.
# MAGIC Prefer **abfss** + a storage credential (Unity Catalog or service principal)
# MAGIC over mounting with an account key. Key Vault holds the secret **name** only.
# MAGIC
# MAGIC Widgets (ADF Databricks activity maps these):
# MAGIC - `storage_account`
# MAGIC - `layer1_container` (default `layer1`)
# MAGIC - `layer2_container` (default `layer2`)

# COMMAND ----------

from pyspark.sql import SparkSession

spark: SparkSession = SparkSession.builder.getOrCreate()

try:
    dbutils.widgets.text("storage_account", "")
    dbutils.widgets.text("layer1_container", "layer1")
    dbutils.widgets.text("layer2_container", "layer2")
    storage_account = dbutils.widgets.get("storage_account")
    layer1_container = dbutils.widgets.get("layer1_container")
    layer2_container = dbutils.widgets.get("layer2_container")
except NameError:
    storage_account = ""
    layer1_container = "layer1"
    layer2_container = "layer2"


def abfss(container: str, account: str, path: str = "") -> str:
    suffix = path.lstrip("/")
    base = f"abfss://{container}@{account}.dfs.core.windows.net"
    return f"{base}/{suffix}" if suffix else base


layer1_root = abfss(layer1_container, storage_account, "raw")
layer2_root = abfss(layer2_container, storage_account, "curated")

spark.conf.set("cit.layer1", layer1_root)
spark.conf.set("cit.layer2", layer2_root)

print(f"layer1={layer1_root}")
print(f"layer2={layer2_root}")
