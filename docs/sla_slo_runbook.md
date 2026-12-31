# Data Freshness SLA & SLO Runbook

- **Freshness SLO**: Daily POS & panel batches arrive by `06:00 IST`; Gold marts refresh by `08:00 IST` (99.5% monthly attainment).
- **Quarantine Threshold**: Alert if `quarantine_rows / total_rows > 2%` or if Prelim vs. Lift/Liam variance falls outside `[-0.5, +0.5]`.
- **First Action on Breach**: Check `run_id`, inspect `silver/quarantine`, verify whether schema drift occurred, and re-run only the affected `batch_date`.