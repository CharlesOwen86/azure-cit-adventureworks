# Databricks notebook source
# MAGIC %md
# MAGIC # Layer2 quality checks
# MAGIC
# MAGIC Fails the Databricks activity (and therefore the ADF pipeline) when a gate fails.
# MAGIC Rebuild layer2 from layer1 if this notebook errors — do not re-copy from on-prem.

# COMMAND ----------

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark: SparkSession = SparkSession.builder.getOrCreate()

try:
    layer2_root = spark.conf.get("cit.layer2")
except Exception:
    layer2_root = "file:///tmp/cit/layer2/curated"

fact = spark.read.parquet(f"{layer2_root}/fact_sales")
products = spark.read.parquet(f"{layer2_root}/dim_product")
customers = spark.read.parquet(f"{layer2_root}/dim_customer")

failures = []
if fact.count() == 0:
    failures.append("fact_sales is empty")
if fact.filter(F.col("sales_order_id") == 71703).count() > 0:
    failures.append("cancelled order 71703 leaked into fact_sales")
orphans = fact.join(products, "product_id", "left_anti").count()
if orphans:
    failures.append(f"{orphans} fact rows missing dim_product")
cust_orphans = fact.join(customers, "customer_id", "left_anti").count()
if cust_orphans:
    failures.append(f"{cust_orphans} fact rows missing dim_customer")
if fact.filter(F.col("line_amount") < 0).count() > 0:
    failures.append("negative line_amount")

if failures:
    raise ValueError("quality failed: " + "; ".join(failures))

print(f"quality ok fact_rows={fact.count()}")
