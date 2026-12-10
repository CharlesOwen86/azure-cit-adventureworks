-- External data source pointing at ADLS Gen2 layer2 curated parquet.
-- Credential uses the Synapse workspace managed identity (no account keys).

IF NOT EXISTS (SELECT 1 FROM sys.symmetric_keys WHERE name = N'##MS_DatabaseMasterKey##')
BEGIN
    CREATE MASTER KEY;
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.database_scoped_credentials WHERE name = N'cred_layer2_msi')
BEGIN
    CREATE DATABASE SCOPED CREDENTIAL cred_layer2_msi
    WITH IDENTITY = 'Managed Identity';
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.external_data_sources WHERE name = N'ds_layer2_curated')
BEGIN
    CREATE EXTERNAL DATA SOURCE ds_layer2_curated
    WITH (
        LOCATION   = 'https://stcitawdev.dfs.core.windows.net/layer2/curated',
        CREDENTIAL = cred_layer2_msi
    );
END
GO

IF NOT EXISTS (SELECT 1 FROM sys.external_file_formats WHERE name = N'ff_parquet')
BEGIN
    CREATE EXTERNAL FILE FORMAT ff_parquet
    WITH (FORMAT_TYPE = PARQUET);
END
GO
