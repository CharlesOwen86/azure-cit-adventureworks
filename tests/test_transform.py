from __future__ import annotations

import pandas as pd

from azure_cit.paths import layer2_table_dir
from azure_cit.transform import EMPTY_COLOR, SOURCE_SYSTEM


def _read(name: str) -> pd.DataFrame:
    return pd.read_parquet(layer2_table_dir(name) / f"{name}.parquet")


def test_customer_first_name_trimmed(lake_ready: dict[str, dict[str, int]]) -> None:
    del lake_ready
    customer = _read("Customer")
    maya = customer.loc[customer["customer_id"] == 1001].iloc[0]
    assert maya["first_name"] == "Maya"


def test_blank_product_color_becomes_unknown(lake_ready: dict[str, dict[str, int]]) -> None:
    del lake_ready
    product = _read("Product")
    fork = product.loc[product["product_id"] == 7003].iloc[0]
    assert fork["color"] == EMPTY_COLOR


def test_star_schema_excludes_cancelled_order(lake_ready: dict[str, dict[str, int]]) -> None:
    assert lake_ready["layer2"]["fact_sales"] == 8
    fact = _read("fact_sales")
    assert 71703 not in set(fact["sales_order_id"].tolist())
    assert set(fact["source_system"].unique()) == {SOURCE_SYSTEM}


def test_guid_columns_dropped(lake_ready: dict[str, dict[str, int]]) -> None:
    del lake_ready
    header = _read("SalesOrderHeader")
    assert "rowguid" not in header.columns
    assert "row_guid" not in header.columns
