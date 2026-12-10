-- Lookup query for ADF pipeline pl_copy_saleslt.
-- Returns one row per user table in SalesLT so ForEach can copy each one.
-- Parameterize the schema name in the dataset if you add HumanResources later.

SELECT
    sch.name AS schema_name,
    tbl.name AS table_name
FROM sys.tables AS tbl
INNER JOIN sys.schemas AS sch
    ON sch.schema_id = tbl.schema_id
WHERE sch.name = N'SalesLT'
  AND tbl.is_ms_shipped = 0
ORDER BY sch.name, tbl.name;
