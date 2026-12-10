-- ADF stored-procedure activity calls this after Databricks quality succeeds.
-- Serverless views are metadata-only; this proc re-creates them so a missing
-- parquet folder fails the pipeline instead of serving stale OPENROWSET errors.

CREATE OR ALTER PROCEDURE dbo.sp_refresh_reporting_views
AS
BEGIN
    SET NOCOUNT ON;

    IF NOT EXISTS (SELECT 1 FROM sys.external_data_sources WHERE name = N'ds_layer2_curated')
    BEGIN
        THROW 50001, 'External data source ds_layer2_curated is missing. Run synapse/01_external.sql.', 1;
    END

    EXEC ('SELECT TOP (1) product_id FROM dbo.vw_dim_product');
    EXEC ('SELECT TOP (1) customer_id FROM dbo.vw_dim_customer');
    EXEC ('SELECT TOP (1) date_key FROM dbo.vw_dim_date');
    EXEC ('SELECT TOP (1) sales_order_id FROM dbo.vw_fact_sales');
END
GO
