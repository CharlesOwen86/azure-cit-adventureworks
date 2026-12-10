from __future__ import annotations

from azure_cit.naming import to_snake


def test_pascal_to_snake() -> None:
    assert to_snake("SalesOrderID") == "sales_order_id"
    assert to_snake("ProductCategoryID") == "product_category_id"
    assert to_snake("OnlineOrderFlag") == "online_order_flag"
    assert to_snake("rowguid") == "rowguid"
