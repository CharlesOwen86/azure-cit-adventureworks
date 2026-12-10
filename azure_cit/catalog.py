"""AdventureWorks LT-style catalog used by ingest, transform, ADF, and Synapse.

Table names follow the well-known SalesLT schema so the ADF Lookup / ForEach
pattern in the Chris In Tech series maps 1:1. Rows in data/samples are original.
"""

from __future__ import annotations

from dataclasses import dataclass

SCHEMA = "SalesLT"

# Columns that must never land in the lake even if a source table has them.
DROP_ON_INGEST = frozenset(
    {
        "PasswordHash",
        "PasswordSalt",
        "ThumbNailPhoto",
        "CreditCardApprovalCode",
    }
)

# GUID columns are useful on-prem, not for Power BI star-schema reporting.
DROP_ON_CURATE = frozenset({"rowguid", "row_guid"})

DATETIME_COLUMNS = frozenset(
    {
        "ModifiedDate",
        "OrderDate",
        "DueDate",
        "ShipDate",
        "SellStartDate",
        "SellEndDate",
        "DiscontinuedDate",
    }
)

MONEY_COLUMNS = frozenset(
    {
        "StandardCost",
        "ListPrice",
        "SubTotal",
        "TaxAmt",
        "Freight",
        "TotalDue",
        "UnitPrice",
        "UnitPriceDiscount",
        "LineTotal",
    }
)


@dataclass(frozen=True)
class TableSpec:
    name: str
    primary_key: tuple[str, ...]
    required: tuple[str, ...]


TABLES: tuple[TableSpec, ...] = (
    TableSpec("Address", ("AddressID",), ("AddressID", "City", "CountryRegion")),
    TableSpec("Customer", ("CustomerID",), ("CustomerID", "FirstName", "LastName")),
    TableSpec(
        "CustomerAddress",
        ("CustomerID", "AddressID"),
        ("CustomerID", "AddressID", "AddressType"),
    ),
    TableSpec("ProductCategory", ("ProductCategoryID",), ("ProductCategoryID", "Name")),
    TableSpec("ProductModel", ("ProductModelID",), ("ProductModelID", "Name")),
    TableSpec(
        "ProductDescription",
        ("ProductDescriptionID",),
        ("ProductDescriptionID", "Description"),
    ),
    TableSpec(
        "ProductModelProductDescription",
        ("ProductModelID", "ProductDescriptionID", "Culture"),
        ("ProductModelID", "ProductDescriptionID", "Culture"),
    ),
    TableSpec("Product", ("ProductID",), ("ProductID", "Name", "ProductNumber", "ListPrice")),
    TableSpec(
        "SalesOrderHeader",
        ("SalesOrderID",),
        ("SalesOrderID", "CustomerID", "OrderDate", "Status"),
    ),
    TableSpec(
        "SalesOrderDetail",
        ("SalesOrderID", "SalesOrderDetailID"),
        ("SalesOrderID", "SalesOrderDetailID", "ProductID", "OrderQty"),
    ),
)

TABLE_BY_NAME = {spec.name: spec for spec in TABLES}

# SalesOrderHeader.Status values from AdventureWorks documentation.
STATUS_SHIPPED = 5
STATUS_CANCELLED = 6

LOOKUP_SQL = """\
SELECT
    sch.name AS schema_name,
    tbl.name AS table_name
FROM sys.tables AS tbl
INNER JOIN sys.schemas AS sch
    ON sch.schema_id = tbl.schema_id
WHERE sch.name = N'SalesLT'
  AND tbl.is_ms_shipped = 0
ORDER BY sch.name, tbl.name;
"""
