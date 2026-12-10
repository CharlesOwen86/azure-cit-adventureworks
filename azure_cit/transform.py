"""Layer 2 curate: type, snake_case, drop GUIDs, build a small star schema.

If layer2 is bad you can rebuild from layer1 without going back on-prem —
the reason Chris In Tech used two ADLS layers instead of one.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from azure_cit.catalog import (
    DATETIME_COLUMNS,
    DROP_ON_CURATE,
    MONEY_COLUMNS,
    SCHEMA,
    STATUS_CANCELLED,
    TABLES,
)
from azure_cit.naming import to_snake
from azure_cit.paths import LAYER2, layer1_table_dir, layer2_table_dir

SOURCE_SYSTEM = "onprem_sql"
EMPTY_COLOR = "Unknown"


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def read_layer1_table(table: str, schema: str = SCHEMA) -> pd.DataFrame:
    path = layer1_table_dir(schema, table) / f"{table}.parquet"
    if not path.is_file():
        raise FileNotFoundError(f"layer1 missing {schema}.{table}: {path}")
    return pd.read_parquet(path)


def _parse_datetimes(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    snake_dates = {to_snake(col) for col in DATETIME_COLUMNS}
    for col in out.columns:
        if col in DATETIME_COLUMNS or to_snake(col) in snake_dates:
            out[col] = pd.to_datetime(out[col], errors="coerce", utc=True)
    return out


def _parse_money(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    money = {to_snake(col) for col in MONEY_COLUMNS} | set(MONEY_COLUMNS)
    for col in out.columns:
        if col in money or to_snake(col) in money:
            out[col] = pd.to_numeric(out[col], errors="coerce")
    return out


def _blank_to_na(value: object) -> object:
    if isinstance(value, str) and value.strip() == "":
        return pd.NA
    return value


def curate_table(table: str, frame: pd.DataFrame, ingested_at: datetime | None = None) -> pd.DataFrame:
    stamp = ingested_at or _utc_now()
    working = frame.copy()
    working = working.apply(lambda series: series.map(_blank_to_na))
    drop = [col for col in working.columns if col in DROP_ON_CURATE or to_snake(col) in DROP_ON_CURATE]
    working = working.drop(columns=drop, errors="ignore")
    working = _parse_datetimes(working)
    working = _parse_money(working)
    working.columns = [to_snake(col) for col in working.columns]

    if table == "Customer" and "first_name" in working.columns:
        working["first_name"] = working["first_name"].astype("string").str.strip()
    if table == "Product" and "color" in working.columns:
        color = working["color"].astype("string")
        working["color"] = color.where(color.notna() & (color.str.len() > 0), EMPTY_COLOR)

    for col in working.columns:
        if col.endswith("_id") or col in {"status", "revision_number", "order_qty", "online_order_flag"}:
            working[col] = pd.to_numeric(working[col], errors="coerce")

    working["ingested_at"] = pd.Timestamp(stamp)
    working["source_system"] = SOURCE_SYSTEM
    return working


def build_dim_customer(customer: pd.DataFrame, address: pd.DataFrame, bridge: pd.DataFrame) -> pd.DataFrame:
    typed = bridge["address_type"].astype("string").str.lower()
    main = bridge[typed == "main office"]
    fallback = bridge.drop_duplicates(subset=["customer_id"], keep="first")
    missing = ~fallback["customer_id"].isin(main["customer_id"])
    main = pd.concat([main, fallback.loc[missing]], ignore_index=True)
    joined = customer.merge(main, on="customer_id", how="left", suffixes=("", "_bridge"))
    joined = joined.merge(address, on="address_id", how="left", suffixes=("", "_addr"))
    cols = [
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
        "ingested_at",
        "source_system",
    ]
    present = [col for col in cols if col in joined.columns]
    return joined.loc[:, present].drop_duplicates(subset=["customer_id"]).sort_values("customer_id")


def build_dim_product(product: pd.DataFrame, category: pd.DataFrame, model: pd.DataFrame) -> pd.DataFrame:
    cats = category.rename(columns={"name": "category_name"})
    models = model.rename(columns={"name": "model_name"})
    joined = product.merge(
        cats[["product_category_id", "category_name", "parent_product_category_id"]],
        on="product_category_id",
        how="left",
    )
    joined = joined.merge(models[["product_model_id", "model_name"]], on="product_model_id", how="left")
    cols = [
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
        "ingested_at",
        "source_system",
    ]
    present = [col for col in cols if col in joined.columns]
    return joined.loc[:, present].sort_values("product_id")


def build_fact_sales(header: pd.DataFrame, detail: pd.DataFrame) -> pd.DataFrame:
    shipped = header[header["status"] != STATUS_CANCELLED].copy()
    fact = detail.merge(
        shipped,
        on="sales_order_id",
        how="inner",
        suffixes=("_line", "_header"),
    )
    fact["order_date"] = pd.to_datetime(fact["order_date"], utc=True)
    fact["line_amount"] = fact["line_total"]
    fact["date_key"] = fact["order_date"].dt.strftime("%Y%m%d").astype(int)
    cols = [
        "sales_order_id",
        "sales_order_detail_id",
        "customer_id",
        "product_id",
        "ship_to_address_id",
        "order_date",
        "date_key",
        "order_qty",
        "unit_price",
        "unit_price_discount",
        "line_amount",
        "online_order_flag",
        "sales_order_number",
        "ingested_at_header",
        "source_system_header",
    ]
    present = [col for col in cols if col in fact.columns]
    out = fact.loc[:, present].rename(
        columns={
            "ingested_at_header": "ingested_at",
            "source_system_header": "source_system",
            "ship_to_address_id": "address_id",
        }
    )
    return out.sort_values(["sales_order_id", "sales_order_detail_id"])


def build_dim_date(fact: pd.DataFrame) -> pd.DataFrame:
    dates = pd.to_datetime(fact["order_date"], utc=True).drop_duplicates().sort_values()
    frame = pd.DataFrame({"order_date": dates})
    frame["date_key"] = frame["order_date"].dt.strftime("%Y%m%d").astype(int)
    frame["year"] = frame["order_date"].dt.year
    frame["month"] = frame["order_date"].dt.month
    frame["day"] = frame["order_date"].dt.day
    frame["month_name"] = frame["order_date"].dt.strftime("%B")
    frame["quarter"] = frame["order_date"].dt.quarter
    return frame


def write_curated(table: str, frame: pd.DataFrame) -> Path:
    out_dir = layer2_table_dir(table)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{table}.parquet"
    frame.to_parquet(out_path, index=False)
    return out_path


def transform_all(ingested_at: datetime | None = None) -> dict[str, int]:
    LAYER2.mkdir(parents=True, exist_ok=True)
    stamp = ingested_at or _utc_now()
    curated: dict[str, pd.DataFrame] = {}
    counts: dict[str, int] = {}
    for spec in TABLES:
        raw = read_layer1_table(spec.name)
        cleaned = curate_table(spec.name, raw, ingested_at=stamp)
        write_curated(spec.name, cleaned)
        curated[spec.name] = cleaned
        counts[spec.name] = int(len(cleaned))

    dim_customer = build_dim_customer(
        curated["Customer"], curated["Address"], curated["CustomerAddress"]
    )
    dim_product = build_dim_product(
        curated["Product"], curated["ProductCategory"], curated["ProductModel"]
    )
    fact_sales = build_fact_sales(curated["SalesOrderHeader"], curated["SalesOrderDetail"])
    dim_date = build_dim_date(fact_sales)
    write_curated("dim_customer", dim_customer)
    write_curated("dim_product", dim_product)
    write_curated("dim_date", dim_date)
    write_curated("fact_sales", fact_sales)
    counts["dim_customer"] = int(len(dim_customer))
    counts["dim_product"] = int(len(dim_product))
    counts["dim_date"] = int(len(dim_date))
    counts["fact_sales"] = int(len(fact_sales))
    return counts
