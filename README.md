# Azure end-to-end — AdventureWorks (Chris In Tech)

Recreate the **two-layer Azure lake** Chris In Tech walks in [End to End Azure Data Engineering Project - Part 1: Project Overview](https://www.youtube.com/watch?v=4RMH2ihP6HI) (`4RMH2ihP6HI`) on the playlist [A Real-Time End-to-End Azure Data Engineering Project Demo](https://www.youtube.com/watch?v=4RMH2ihP6HI&list=PL1Y-7gc8KedNINs1-H2c7dskbVKnDEkkS).

This repository is **original code**, not a copy of paid/Udemy sources and not Microsoft’s AdventureWorks backup. Sample rows are a tiny **Ridgeway Cycles** shop that uses the well-known `SalesLT` table names so the ADF Lookup / ForEach pattern still maps. Sibling of the AWS folders under `C:\Users\thoma\OneDrive\Documents\data-projects` — do not mix the trees.

Local path: **no Azure apply**. Terraform and Bicep `enable_*` flags default **false**. GitHub Actions runs **ruff, pytest, a secret scan, a local lake run, and `terraform fmt` + `validate`**. It never runs `plan` or `apply`.

## Playlist map

Chris split the series into seven segments (from Part 1). Known public IDs:

| Part | Topic | Video |
| --- | --- | --- |
| 1 | Project overview | [4RMH2ihP6HI](https://www.youtube.com/watch?v=4RMH2ihP6HI) |
| 2 | On-prem + cloud setup | playlist |
| 3 | Data extraction (ADF + SHIR → layer1 parquet) | [7uQALXfKj-E](https://www.youtube.com/watch?v=7uQALXfKj-E) |
| 4 | Data transformation (Databricks → layer2) | playlist |
| 5 | Data loading (Synapse) | playlist |
| 6 | Data reporting (Power BI) | playlist |
| 7 | Pipeline testing and automation | playlist |

On-prem restore still uses Microsoft’s [AdventureWorks install](https://learn.microsoft.com/en-us/sql/samples/adventureworks-install-configure) when you point ADF at a real SQL Server. This repo’s CSVs are a stand-in so the pipeline can be tested without that backup.

## Architecture

```mermaid
flowchart LR
  subgraph OnPrem["On-prem SQL Server"]
    AW["AdventureWorks LT / SalesLT"]
    SHIR["Self-hosted IR"]
  end

  subgraph ADF["Azure Data Factory"]
    Lookup["Lookup sys.tables"]
    Copy["ForEach Copy parquet"]
    Notebooks["Databricks notebooks"]
    Proc["Synapse stored proc"]
  end

  subgraph Lake["ADLS Gen2"]
    L1["layer1 / raw / schema / table"]
    L2["layer2 / curated / tables + star"]
  end

  subgraph Compute["Transform and serve"]
    DBX["Databricks PySpark"]
    Syn["Synapse serverless SQL"]
    PBI["Power BI DirectQuery"]
  end

  subgraph Secrets["Key Vault"]
    KV["secret names only"]
  end

  AW --> SHIR --> Lookup --> Copy --> L1
  L1 --> Notebooks --> DBX --> L2
  L2 --> Proc --> Syn --> PBI
  KV -.-> Lookup
  KV -.-> Notebooks
  L1 -.->|rebuild if curated fails| DBX
```

Layer1 is the raw copy from SQL. Layer2 is cleaned data plus `dim_customer`, `dim_product`, `dim_date`, and `fact_sales`. If curated data is wrong you rebuild from layer1; you do not go back on-prem.

## How to run locally without Azure

Unit tests and the file-lake demo need only Python 3.11 (3.10 works on this machine). **No ADF, Databricks, Synapse, Key Vault, or keys.**

```powershell
cd C:\Users\thoma\OneDrive\Documents\data-projects\azure-cit-adventureworks
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements-dev.txt
copy .env.example .env
python -m pytest
python -m azure_cit run
```

That writes `data/samples/SalesLT/*.csv`, copies them to `data/lake/layer1/raw/SalesLT/<Table>/<Table>.parquet`, curates `data/lake/layer2/curated/`, and runs quality + secret scan.

Individual steps:

```powershell
python -m azure_cit generate
python -m azure_cit ingest
python -m azure_cit transform
python -m azure_cit quality
python -m azure_cit scan
```

Cancelled order `SO71703` stays in the cleaned header table and is **dropped from `fact_sales`**. Blank product color becomes `Unknown`. Customer first names are trimmed.

## Azure artifacts (parameterized, no secrets)

| Path | Role |
| --- | --- |
| `adf/factory/` | Linked services, datasets, pipeline, SHIR, daily trigger |
| `adf/arm/` | ARM template + parameters (Key Vault **secret names**) |
| `adf/sql/list-tables.sql` | Lookup query for `SalesLT` |
| `bicep/` | Storage (HNS, layer1/layer2), ADF, Key Vault, Databricks, Synapse |
| `terraform/` | Same resources, `enable_*` default false |
| `notebooks/` | Databricks source: mount, layer1→layer2, quality |
| `synapse/` | External data source, reporting views, refresh proc |
| `powerbi/` | DirectQuery notes and DAX |

Passwords and PATs belong in Key Vault. Linked services reference `secretName` expressions only.

Terraform on a machine that has the CLI (CI installs it):

```powershell
cd terraform
terraform init -backend=false
terraform fmt
terraform validate
# terraform apply is opt-in after you flip enable_* in a private tfvars file
```

## Tests

`pytest` covers sample CSVs, ingest counts, curated star schema, ADF JSON parameterization, Bicep/Terraform flags, Synapse SQL objects, notebooks, Power BI notes, the MIT license, and the GitHub Actions workflow.

## License

MIT. See `LICENSE`.
