# End-to-End Azure Data Engineering: FMCG Retail & Consumer Panel Lakehouse
To appeal directly to Retail Analysts, Market Scientists, and Business Analysts, build an Automated FMCG Omnichannel Retail & Panel Data Lakehouse.

### The Business Problem
An FMCG manufacturer receives daily Point-of-Sale (POS) data from retail partners, household consumer panel data, and product master catalogs. Currently, market scientists and business analysts spend hours manually reconciling discrepancies (like negative quantities, missing store codes, or baseline variances) in Excel. Your pipeline automates ingestion, enforces data quality, and serves clean marts.

### Azure Architecture Stack
Ingestion & Orchestration: Azure Data Factory (ADF)

Storage: Azure Data Lake Storage Gen2 (ADLS) + Delta Lake

Transformation & Quality: Azure Databricks (PySpark & Spark SQL)

Analytics & BI: Power BI

CI/CD: GitHub Actions


### Implementation

#### Phase 1: Data Ingestion
- **ADLS Gen2 Medallion Filesystems (`stfmcglakehousedev01`):**
    ![Azure Data Lake Storage containers](assets/adls_containers.png)
     - `landing`: Raw multi-region drops (`IN`, `UK`, `US`, `LATAM`) partitioned by date/batch, plus `reference/fx_rates/dim_fx_rates.csv`.
     ![Azure Data Lake Storage containers](assets/adls_landing_latam.png)
     - `bronze`: Immutable raw ingestion layer storing regional Delta tables with audit metadata.
     - `silver`: Deduplicated, typed, SCD2-tracked tables ready for downstream modeling.
     - `gold`: Denormalized star-ready marts for BI and market-science queries.
     - `quarantine`: Isolated records failing schema, key, or data-quality checks.

-   `01_bronze_ingest` parameterizes `storage_account` (`stfmcglakehousedev01`), `regions` (`IN,UK,US,LATAM`), `dates`, and `run_id` using Databricks widgets, then verifies `abfss://landing@...` and `abfss://bronze@...` via `dbutils.fs.ls`.

    ![Databricks 01_bronze_ingest setup and ADLS check](assets/databricks_bronze_cell1.png)

    Reads back the `pos_transactions` and `consumer_panel` Delta tables from `bronze` to verify row counts per region and date
    ![Databricks 01_bronze_ingest validation and schema check](assets/databricks_bronze_cell3.png)

-   Confirms all four ingested Delta tables landed inside `stfmcglakehousedev01/bronze` — `consumer_panel`, `dim_fx_rates`, `pos_transactions`, and `product_master_cdc`[cite: 7].
    ![Azure Data Lake Storage containers](assets/adls_bronze.png)
    Data in bronze layer are stored in parquet file formats
    ![Azure Data Lake Storage containers](assets/adls_bronze_latam_pq.png)

    

