# FMCG Lakehouse Data Model

## Grains & Roles
- **POS Transactions (`pos_transactions`)**: One row per receipt line item (`txn_id`, `line_no`). Source-aligned event feed.
- **Consumer Panel (`consumer_panel`)**: One row per household shopping trip (`household_id`, `trip_date`). Supports penetration, repeat rate, and lift checks.
- **Product Master CDC (`product_master_cdc`)**: Change feed (`op` = `I`/`U`/`D`) for SKU attributes (`sku_id`, `brand`, `sub_category`, `pack_size`, `price`).

## Normalization vs. Denormalization
- **Staging / CDC (Normalized)**: Keep `product_master_cdc` separate from sales events so price or pack-size updates do not require rewriting historical receipts.
- **Gold Marts (Denormalized / Star-ready)**: Join `fact_pos_sales` with `dim_product`, `dim_store`, and `dim_date` in Phase D for fast BI and market-science queries.

## OLTP / Source Feed vs. Warehouse
- Source feeds behave like OLTP snapshots/CDC exports; ADLS + Delta Lake acts as the analytical lakehouse layer.