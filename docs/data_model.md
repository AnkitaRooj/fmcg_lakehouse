# Global FMCG Lakehouse Data Model (Multi-Region)

## Supported Markets
- **`region_code` (ISO / Market Key)**: `IN` (India), `UK` (United Kingdom), `US` (United States), `LATAM` (e.g., `BR`, `MX` sub-markets via `country_code`).
- All transactional and panel tables include `region_code` and `country_code` in their grain or primary keys to prevent cross-market collisions.

## Grains & Roles
- **POS Transactions (`pos_transactions`)**: One row per receipt line item (`region_code`, `country_code`, `txn_id`, `line_no`). Source-aligned event feed.
- **Consumer Panel (`consumer_panel`)**: One row per household shopping trip (`region_code`, `country_code`, `household_id`, `trip_date`). Supports penetration, repeat rate, and lift checks per market.
- **Product Master CDC (`product_master_cdc`)**: Change feed (`op` = `I`/`U`/`D`) for SKU attributes (`region_code`, `sku_id`, `brand`, `sub_category`, `pack_size_raw`, `pack_size_std_g_ml`, `local_price`, `currency_code`).
- **FX & Reference Rates (`dim_fx_rates`)**: One row per `(currency_code, rate_date)` storing daily conversion rate to `USD` (`fx_rate_to_usd`) for global rollups.

## Multi-Region Standardization Rules
- **Currency & Tax**: Store **both** local values (`local_price`, `local_basket_value`, `currency_code`, `tax_inclusive_flag`) and standardized reporting values (`reporting_value_usd`) so UK VAT, US pre-tax prices, and LATAM inflation/multi-tax invoices remain auditable.
- **Units & Pack Sizes**: Preserve `pack_size_raw` (e.g., `16 fl_oz`, `2 lb`, `5 kg`) alongside standardized metric values (`pack_size_std_g_ml`) for cross-market volume comparisons.
- **Dates & Calendars**: Normalize all incoming dates (`DD/MM/YYYY` in `IN`/`UK`/`LATAM`, `MM/DD/YYYY` in `US`) to ISO-8601 `YYYY-MM-DD` and timestamps to `UTC` in Silver. Preserve `local_fiscal_week` in `dim_date`.
- **Market-Specific Extensions**: Place country-only fields (e.g., `loyalty_tier_v2`, regional promo codes) in nullable columns or a `market_attributes` map/JSON column so they do not break core global facts.

## Normalization vs. Denormalization
- **Staging / CDC (Normalized)**: Keep `product_master_cdc` and `dim_fx_rates` separate from sales events so price, pack-size, or FX updates do not require rewriting historical receipts.
- **Gold Marts (Denormalized / Star-ready)**: Join `fact_pos_sales` with `dim_product`, `dim_store`, `dim_date`, and `dim_fx_rates` in Phase D for fast BI and market-science queries across markets.

## OLTP / Source Feed vs. Warehouse
- Regional source feeds behave like OLTP snapshots/CDC exports; ADLS Gen2 + Delta Lake acts as the analytical lakehouse layer.