# Global Data Freshness SLA & SLO Runbook (Multi-Region)

## Time Standard
- All pipeline arrival checks, logs, and alerts operate in **UTC** internally. Regional dashboards display local market time zones for business users.

## Per-Market Freshness SLOs (99.5% Monthly Attainment)
| Region (`region_code`) | Local Cutoff Reference | Raw Landing SLO (UTC) | Gold Mart Refresh SLO (UTC) |
| :--- | :--- | :--- | :--- |
| **`IN`** (India) | `06:00 IST` / `08:00 IST` | `00:30 UTC` | `02:30 UTC` |
| **`UK`** (United Kingdom) | `05:00 GMT` / `07:00 GMT` | `05:00 UTC` | `07:00 UTC` |
| **`US`** (United States) | `05:00 EST` / `07:00 EST` | `10:00 UTC` | `12:00 UTC` |
| **`LATAM`** (`BR`, `MX`) | `07:00 BRT` / `09:00 BRT` | `10:00 UTC` | `12:00 UTC` |

## Scoped Quarantine & Quality Thresholds
- Evaluate all thresholds **per `(region_code, batch_date)`** so a bad feed in one region never blocks or falsely alerts other regions.
- **Quarantine Threshold**: Alert if `quarantine_rows / total_rows > 2%` for any `(region_code, batch_date)`.
- **Baseline / Variance Threshold**:
  - Default (`IN`, `UK`, `US`): Alert if Prelim vs. Lift/Liam variance falls outside `[-0.5, +0.5]`.
  - High-volatility override (`LATAM`): Alert outside `[-0.8, +0.8]` (or market-calibrated promo bounds) to reduce false positives during inflation/promo spikes.
- **FX Rate Check**: Alert if `dim_fx_rates` is stale by more than `24 hours` for any active `currency_code`.

## First Action on Breach
1. **Isolate scope**: Identify the affected `run_id`, `region_code`, and `batch_date` (confirm healthy regions continue publishing).
2. **Inspect quarantine**: Check `silver/quarantine/region=<REGION>/` for the dominant `failure_reason` (duplicate keys, negative units, missing SKUs, or unparseable date/currency formats).
3. **Verify schema drift**: Check whether a market added new fields (e.g., `loyalty_tier_v2`) or changed `tax_inclusive_flag` / pack-size units without notice.
4. **Targeted rerun**: Re-run **only** the affected `(region_code, batch_date)` once fixed—never wipe or backfill healthy regions.