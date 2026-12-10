# Power BI notes (Chris In Tech Part 6)

Connect to **Synapse serverless SQL** with DirectQuery so a source change that
lands through ADF → layer1 → Databricks layer2 → `sp_refresh_reporting_views`
shows up without a dataset refresh of imported rows.

This folder is notes only. There is no `.pbix` in git (binary, often contains
connection strings). Build the model in Power BI Desktop against the views.

## Connection

| Setting | Value |
| --- | --- |
| Source | Azure Synapse Analytics (SQL) |
| Server | `syn-<prefix>-<env>-ondemand.sql.azuresynapse.net` |
| Database | `saleslt` (or the serverless `master` if you created views there) |
| Mode | DirectQuery |
| Auth | Microsoft Entra ID (the `pbi_reader` user from `synapse/00_setup.sql`) |

Do **not** paste SQL passwords into the report. Use Entra ID.

## Tables

Import (DirectQuery) these views:

- `dbo.vw_fact_sales`
- `dbo.vw_dim_customer`
- `dbo.vw_dim_product`
- `dbo.vw_dim_date`
- `dbo.vw_sales_by_product` (optional aggregated table for a product card)

Relationships (star):

```
vw_fact_sales[customer_id]  →  vw_dim_customer[customer_id]
vw_fact_sales[product_id]   →  vw_dim_product[product_id]
vw_fact_sales[date_key]     →  vw_dim_date[date_key]
```

Hide `ingested_at` and `source_system` from the report view.

## Measures

See `model.md`. Suggested starter visuals:

1. Card: Total Sales, Order Count, Average Order Value
2. Bar: Sales by product category
3. Map or table: Sales by city / state (from `vw_dim_customer`)
4. Line: Sales by order date
5. Slicer: year / month from `vw_dim_date`, online vs sales-rep flag

## Automation

ADF trigger `tr-daily` runs at 07:00 UTC. After it succeeds, DirectQuery reads
the new parquet. If you later switch the dataset to Import mode, add a Power BI
dataflow or dataset refresh on the same schedule — do not store a refresh
credential in this repo.
