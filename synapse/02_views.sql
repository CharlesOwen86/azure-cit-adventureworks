-- Reporting views over layer2 curated parquet. Power BI binds to these names.

CREATE OR ALTER VIEW dbo.vw_dim_customer
AS
SELECT *
FROM OPENROWSET(
    BULK 'dim_customer/*.parquet',
    DATA_SOURCE = 'ds_layer2_curated',
    FORMAT = 'PARQUET'
) AS rows;
GO

CREATE OR ALTER VIEW dbo.vw_dim_product
AS
SELECT *
FROM OPENROWSET(
    BULK 'dim_product/*.parquet',
    DATA_SOURCE = 'ds_layer2_curated',
    FORMAT = 'PARQUET'
) AS rows;
GO

CREATE OR ALTER VIEW dbo.vw_dim_date
AS
SELECT *
FROM OPENROWSET(
    BULK 'dim_date/*.parquet',
    DATA_SOURCE = 'ds_layer2_curated',
    FORMAT = 'PARQUET'
) AS rows;
GO

CREATE OR ALTER VIEW dbo.vw_fact_sales
AS
SELECT *
FROM OPENROWSET(
    BULK 'fact_sales/*.parquet',
    DATA_SOURCE = 'ds_layer2_curated',
    FORMAT = 'PARQUET'
) AS rows;
GO

CREATE OR ALTER VIEW dbo.vw_sales_by_product
AS
SELECT
    p.product_id,
    p.name AS product_name,
    p.category_name,
    p.color,
    SUM(f.order_qty) AS units,
    SUM(f.line_amount) AS sales_amount
FROM dbo.vw_fact_sales AS f
INNER JOIN dbo.vw_dim_product AS p
    ON p.product_id = f.product_id
GROUP BY
    p.product_id,
    p.name,
    p.category_name,
    p.color;
GO
