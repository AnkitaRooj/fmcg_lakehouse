# ADR-001: Multi-Region ELT & ADLS Gen2 Lakehouse Layout

- **Decision**: Use **ELT** with **ADLS Gen2** as the data lake backbone, partitioned by `region_code` and `batch_date` (`YYYY-MM-DD`).
- **Regional Paths**:
  - `landing/region=<REGION>/batch=<YYYY-MM-DD>/` (raw regional drops as received)
  - `bronze/fmcg/region=<REGION>/` (immutable raw + audit metadata: `_ingested_at_utc`, `_source_file`, `_batch_id`, `region_code`)
  - `silver/fmcg/region=<REGION>/` (deduped, typed, ISO/UTC normalized, SCD Type 2)
  - `silver/quarantine/region=<REGION>/` (failed rows isolated per market with `failure_reason` and `run_id`)
  - `gold/fmcg/` (global conformed Star Schema marts + regional aggregate views)
- **Residency & Compliance Strategy**:
  - Keep raw PII-adjacent household panel identifiers inside regional containers/accounts where required by local privacy laws (e.g., UK GDPR, regional consumer rules), and promote only pseudonymized/aggregated metrics to global `gold/fmcg/` marts.
  - Use **regional Bronze/Silver + global Gold** to prevent one market's network transfer lag or compliance restriction from blocking other markets.
- **Why**: Preserves raw regional files for independent replay/backfills, lowers cross-region egress costs, enforces privacy boundaries, and avoids paying for heavy transformation clusters before data lands.