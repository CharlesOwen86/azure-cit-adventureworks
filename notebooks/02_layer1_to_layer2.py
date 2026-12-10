# Databricks notebook source
# MAGIC %md
# MAGIC # Transform layer1 raw → layer2 curated
# MAGIC
# MAGIC Same rules as `azure_cit.transform` so local pytest and this notebook stay aligned:
# MAGIC snake_case, typed dates/money, drop GUIDs, fill blank product color, star schema
# MAGIC (`dim_customer`, `dim_product`, `dim_date`, `fact_sales`). Cancelled orders
# MAGIC (status = 6) stay in the cleaned header table but never enter `fact_sales`.

# COMMAND ----------

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

spark: SparkSession = SparkSession.builder.getOrCreate()

try:
    dbutils.widgets.text("layer1_root", "")
    dbutils.widgets.text("layer2_root", "")
    dbutils.widgets.text("schema", "SalesLT")
    layer1_root = dbutils.widgets.get("layer1_root") or spark.conf.get("cit.layer1")
    layer2_root = dbutils.widgets.get("layer2_root") or spark.conf.get("cit.layer2")
    schema = dbutils.widgets.get("schema")
except NameError:
    layer1_root = spark.conf.get("cit.layer1", "file:///tmp/cit/layer1/raw")
    layer2_root = spark.conf.get("cit.layer2", "file:///tmp/cit/layer2/curated")
    schema = "SalesLT"

TABLES = [
    "Address",
    "Customer",
    "CustomerAddress",
    "ProductCategory",
    "ProductModel",
    "ProductDescription",
    "ProductModelProductDescription",
    "Product",
    "SalesOrderHeader",
    "SalesOrderDetail",
]
DROP_GUID = {"rowguid", "row_guid"}
STATUS_CANCELLED = 6


def to_snake(name: str) -> str:
    import re

    stepped = re.sub(r"(.)([A-Z][a-z]+)", r"\1_\2", name.replace(" ", "_"))
    stepped = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", stepped)
    return re.sub(r"__+", "_", stepped).strip("_").lower()


def read_raw(table: str):
    return spark.read.parquet(f"{layer1_root}/{schema}/{table}")


def curate(table: str, frame):
    renamed = frame
    for col in frame.columns:
        renamed = renamed.withColumnRenamed(col, to_snake(col))
    keep = [col for col in renamed.columns if col not in DROP_GUID]
    out = renamed.select(*keep)
    if table == "Customer" and "first_name" in out.columns:
        out = out.withColumn("first_name", F.trim(F.col("first_name")))
    if table == "Product" and "color" in out.columns:
        out = out.withColumn(
            "color",
            F.when(F.col("color").isNull() | (F.length(F.trim(F.col("color"))) == 0), F.lit("Unknown")).otherwise(
                F.col("color")
            ),
        )
    return out.withColumn("ingested_at", F.current_timestamp()).withColumn("source_system", F.lit("onprem_sql"))


def write_curated(name: str, frame) -> None:
    frame.write.mode("overwrite").parquet(f"{layer2_root}/{name}")


curated = {}
for table in TABLES:
    cleaned = curate(table, read_raw(table))
    write_curated(table, cleaned)
    curated[table] = cleaned
    print(f"{table}={cleaned.count()}")

customer = curated["Customer"]
address = curated["Address"]
bridge = curated["CustomerAddress"]
main = bridge.filter(F.lower(F.col("address_type")) == "main office")
dim_customer = (
    customer.join(main, "customer_id", "left")
    .join(address, "address_id", "left")
    .select(
        "customer_id",
        "title",
        "first_name",
        "last_name",
        "company_name",
        "email_address",
        "phone",
        "city",
        "state_province",
        "country_region",
        "postal_code",
        "sales_person",
        customer["ingested_at"],
        customer["source_system"],
    )
    .dropDuplicates(["customer_id"])
)

category = curated["ProductCategory"].withColumnRenamed("name", "category_name")
model = curated["ProductModel"].withColumnRenamed("name", "model_name")
dim_product = (
    curated["Product"]
    .join(category.select("product_category_id", "category_name"), "product_category_id", "left")
    .join(model.select("product_model_id", "model_name"), "product_model_id", "left")
    .select(
        "product_id",
        "name",
        "product_number",
        "color",
        "size",
        "weight",
        "standard_cost",
        "list_price",
        "category_name",
        "model_name",
        "sell_start_date",
        curated["Product"]["ingested_at"],
        curated["Product"]["source_system"],
    )
)

header = curated["SalesOrderHeader"].filter(F.col("status") != STATUS_CANCELLED)
fact_sales = (
    curated["SalesOrderDetail"]
    .join(header, "sales_order_id", "inner")
    .withColumn("line_amount", F.col("line_total"))
    .withColumn("date_key", F.date_format(F.col("order_date"), "yyyyMMdd").cast("int"))
    .select(
        "sales_order_id",
        "sales_order_detail_id",
        "customer_id",
        "product_id",
        F.col("ship_to_address_id").alias("address_id"),
        "order_date",
        "date_key",
        "order_qty",
        "unit_price",
        "unit_price_discount",
        "line_amount",
        "online_order_flag",
        "sales_order_number",
        header["ingested_at"],
        header["source_system"],
    )
)

dim_date = (
    fact_sales.select("order_date")
    .dropDuplicates()
    .withColumn("date_key", F.date_format(F.col("order_date"), "yyyyMMdd").cast("int"))
    .withColumn("year", F.year("order_date"))
    .withColumn("month", F.month("order_date"))
    .withColumn("day", F.dayofmonth("order_date"))
    .withColumn("month_name", F.date_format(F.col("order_date"), "MMMM"))
    .withColumn("quarter", F.quarter("order_date"))
)

write_curated("dim_customer", dim_customer)
write_curated("dim_product", dim_product)
write_curated("dim_date", dim_date)
write_curated("fact_sales", fact_sales)
print(f"fact_sales={fact_sales.count()}")
