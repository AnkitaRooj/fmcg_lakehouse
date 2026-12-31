# ADR-001: ELT & ADLS Gen2 Lakehouse Layout

- **Decision**: Use **ELT** with **ADLS Gen2** as the data lake backbone.
- **Paths**:
  - `landing/batch/YYYY-MM-DD/` (raw drops)
  - `bronze/fmcg/` (immutable raw + audit metadata)
  - `silver/fmcg/` (deduped, typed, SCD2) + `silver/quarantine/`
  - `gold/fmcg/` (analytics marts)
- **Why**: Preserves raw files for replay/backfills and avoids paying for heavy transformation clusters before data lands.