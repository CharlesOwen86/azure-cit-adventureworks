# Semantic model

```text
vw_dim_date          vw_dim_customer         vw_dim_product
     │                      │                       │
     └──────────┬───────────┴───────────┬───────────┘
                │                       │
                └──── vw_fact_sales ────┘
```

## DAX (paste in Power BI Desktop)

```dax
Total Sales := SUM ( vw_fact_sales[line_amount] )

Units := SUM ( vw_fact_sales[order_qty] )

Order Count := DISTINCTCOUNT ( vw_fact_sales[sales_order_id] )

Average Order Value :=
DIVIDE ( [Total Sales], [Order Count] )

Discount Amount :=
SUMX (
    vw_fact_sales,
    vw_fact_sales[order_qty] * vw_fact_sales[unit_price] * vw_fact_sales[unit_price_discount]
)

Online Sales % :=
DIVIDE (
    CALCULATE ( [Total Sales], vw_fact_sales[online_order_flag] = 1 ),
    [Total Sales]
)
```

Cancelled on-prem orders (AdventureWorks status `6`) never reach `vw_fact_sales`.
To audit them, query layer2 `SalesOrderHeader` in Databricks, not this model.
