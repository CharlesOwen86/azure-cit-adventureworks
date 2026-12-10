-- Serverless SQL pool setup for Power BI DirectQuery.
-- Run in the Synapse workspace built by Bicep/Terraform (enable flags default off).
-- Layer2 parquet lives at: https://<account>.dfs.core.windows.net/layer2/curated/

IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'pbi_reader')
BEGIN
    CREATE USER [pbi_reader] FROM EXTERNAL PROVIDER;
END
GO

GRANT SELECT ON SCHEMA::dbo TO [pbi_reader];
GO
