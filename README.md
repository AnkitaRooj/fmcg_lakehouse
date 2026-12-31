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

#### Phase 1 : Data Ingestion
1. Notebook reads data from azure blob storage /landing folder where all the raw files are present using parameters & widgets .
![alt text](image-1.png)
![alt text](image-2.png)