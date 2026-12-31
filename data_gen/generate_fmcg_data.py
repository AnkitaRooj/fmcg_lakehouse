from __future__ import annotations

import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pandas as pd

MARKETS: dict[str, dict] = {
    "IN": {
        "countries": ["IN"],
        "currency": "INR",
        "fx_to_usd": 0.012,
        "tax_inclusive": True,
        "date_fmt": "%d/%m/%Y",
        "stores": ["STR_IN_PUN_04", "STR_IN_MUM_12", "STR_IN_BLR_07", "STR_IN_VAD_01"],
        "pack_map": {
            "SKU_ATTA_5KG": ("5 kg", 5000.0),
            "SKU_BISCUIT_100G": ("100 g", 100.0),
            "SKU_SOAP_3PK": ("3x100 g", 300.0),
            "SKU_TEA_500G": ("500 g", 500.0),
            "SKU_OIL_1L": ("1 L", 1000.0),
        },
        "base_prices": [240.0, 20.0, 180.0, 210.0, 165.0],
        "prelim_range": (-0.75, 0.75),
    },
    "UK": {
        "countries": ["GB"],
        "currency": "GBP",
        "fx_to_usd": 1.27,
        "tax_inclusive": True,
        "date_fmt": "%d/%m/%Y",
        "stores": ["STR_UK_LDN_01", "STR_UK_MAN_03", "STR_UK_BIR_02"],
        "pack_map": {
            "SKU_ATTA_5KG": ("5 kg", 5000.0),
            "SKU_BISCUIT_100G": ("100 g", 100.0),
            "SKU_SOAP_3PK": ("3x100 g", 300.0),
            "SKU_TEA_500G": ("500 g", 500.0),
            "SKU_OIL_1L": ("1 L", 1000.0),
        },
        "base_prices": [5.50, 1.20, 3.80, 4.10, 3.25],
        "prelim_range": (-0.70, 0.70),
    },
    "US": {
        "countries": ["US"],
        "currency": "USD",
        "fx_to_usd": 1.0,
        "tax_inclusive": False,
        "date_fmt": "%m/%d/%Y",
        "stores": ["STR_US_NYC_01", "STR_US_CHI_05", "STR_US_DAL_08"],
        "pack_map": {
            "SKU_ATTA_5KG": ("11 lb", 4989.5),
            "SKU_BISCUIT_100G": ("3.5 oz", 99.2),
            "SKU_SOAP_3PK": ("10.5 oz", 297.7),
            "SKU_TEA_500G": ("17.6 oz", 498.9),
            "SKU_OIL_1L": ("33.8 fl_oz", 1000.0),
        },
        "base_prices": [7.99, 1.99, 5.49, 6.29, 4.99],
        "prelim_range": (-0.70, 0.70),
    },
    "LATAM": {
        "countries": ["BR", "MX"],
        "currency": "BRL",
        "fx_to_usd": 0.19,
        "tax_inclusive": True,
        "date_fmt": "%d/%m/%Y",
        "stores": ["STR_BR_SAO_02", "STR_BR_RIO_06", "STR_MX_CDMX_01"],
        "pack_map": {
            "SKU_ATTA_5KG": ("5 kg", 5000.0),
            "SKU_BISCUIT_100G": ("100 g", 100.0),
            "SKU_SOAP_3PK": ("3x100 g", 300.0),
            "SKU_TEA_500G": ("500 g", 500.0),
            "SKU_OIL_1L": ("1 L", 1000.0),
        },
        "base_prices": [28.0, 4.50, 19.0, 24.0, 12.50],
        "prelim_range": (-1.10, 1.10),
    },
}

SKUS = [
    ("SKU_ATTA_5KG", "Annapurna", "Staples"),
    ("SKU_BISCUIT_100G", "Sunfeast", "Snacks"),
    ("SKU_SOAP_3PK", "Dove", "PersonalCare"),
    ("SKU_TEA_500G", "TajMahal", "Beverages"),
    ("SKU_OIL_1L", "Fortune", "CookingOil"),
]


def _format_local_date(iso_date: str, fmt: str) -> str:
    return datetime.strptime(iso_date, "%Y-%m-%d").strftime(fmt)


def generate_fx_rates(out_dir: Path, dates: list[str], seed: int = 42) -> None:
    fx_dir = out_dir / "reference" / "fx_rates"
    fx_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(seed)

    base_fx = {"INR": 0.012, "GBP": 1.27, "USD": 1.0, "BRL": 0.19, "MXN": 0.056}
    rows = []
    for d in dates:
        for curr, rate in base_fx.items():
            jitter = 1.0 if curr == "USD" else float(rng.uniform(0.985, 1.015))
            rows.append(
                {
                    "currency_code": curr,
                    "rate_date": d,
                    "fx_rate_to_usd": round(rate * jitter, 6),
                    "updated_at_utc": f"{d}T00:15:00Z",
                }
            )
    pd.DataFrame(rows).to_csv(fx_dir / "dim_fx_rates.csv", index=False)


def generate_region_batch(
    out_dir: Path,
    region: str,
    batch_date: str,
    seed: int = 42,
    include_drift: bool = False,
) -> None:
    cfg = MARKETS[region]
    rng = np.random.default_rng(seed + sum(ord(c) for c in f"{region}_{batch_date}"))
    day_dir = out_dir / f"region={region}" / f"batch={batch_date}"
    day_dir.mkdir(parents=True, exist_ok=True)

    sku_ids = [s[0] for s in SKUS]
    sku_probs = np.array([0.55, 0.20, 0.12, 0.08, 0.05])
    n_rows = 200
    local_date_str = _format_local_date(batch_date, cfg["date_fmt"])
    now_utc = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

    chosen_skus = rng.choice(sku_ids, size=n_rows, p=sku_probs)
    price_lookup = {s[0]: cfg["base_prices"][i] for i, s in enumerate(SKUS)}
    stores = rng.choice(cfg["stores"], size=n_rows)
    countries = [
        "MX" if "_MX_" in s else ("BR" if "_BR_" in s else cfg["countries"][0])
        for s in stores
    ]
    currencies = ["MXN" if c == "MX" else cfg["currency"] for c in countries]
    local_prices = [round(price_lookup[s], 2) for s in chosen_skus]

    pos = pd.DataFrame(
        {
            "region_code": region,
            "country_code": countries,
            "txn_id": [f"{region}_{batch_date.replace('-', '')}_{i:04d}" for i in range(n_rows)],
            "line_no": 1,
            "batch_date_raw": local_date_str,
            "batch_date": batch_date,
            "store_id": stores,
            "sku_id": chosen_skus,
            "units": rng.integers(1, 8, size=n_rows).astype(float),
            "local_price": local_prices,
            "currency_code": currencies,
            "tax_inclusive_flag": cfg["tax_inclusive"],
            "promo_flag": rng.choice([0, 1], size=n_rows, p=[0.75, 0.25]),
            "ingested_at_utc": now_utc,
        }
    )

    # Inject deterministic dirty rows for Phase C quarantine tests
    pos.loc[3, "txn_id"] = pos.loc[2, "txn_id"]  # duplicate business key
    pos.loc[7, "units"] = -2.0                   # impossible negative units
    pos.loc[11, "sku_id"] = None                 # missing SKU

    pos.to_csv(day_dir / "pos_transactions.csv", index=False)

    # Consumer panel JSON (with optional day-2 schema drift)
    low_idx, high_idx = cfg["prelim_range"]
    panel_records = []
    for h in range(50):
        country = cfg["countries"][h % len(cfg["countries"])]
        curr = "MXN" if country == "MX" else cfg["currency"]
        rec = {
            "region_code": region,
            "country_code": country,
            "household_id": f"{region}_HH_{h:03d}",
            "trip_date": batch_date,
            "trips": int(rng.integers(1, 5)),
            "local_basket_value": round(float(rng.uniform(40, 600)), 2),
            "currency_code": curr,
            "prelim_index": round(float(rng.uniform(low_idx, high_idx)), 2),
        }
        if include_drift:
            rec["loyalty_tier_v2"] = "GOLD" if h % 3 == 0 else "SILVER"
        panel_records.append(rec)

    (day_dir / "consumer_panel.json").write_text(
        json.dumps(panel_records, indent=2), encoding="utf-8"
    )

    # CDC product master feed (I / U / D)
    cdc_rows = []
    for i, (sku_id, brand, sub_cat) in enumerate(SKUS[:4]):
        pack_raw, pack_std = cfg["pack_map"][sku_id]
        base_price = cfg["base_prices"][i]
        op = "I"
        price = base_price

        if include_drift and sku_id == "SKU_BISCUIT_100G":
            op = "U"
            price = round(base_price * 1.10, 2)  # 10% price update
        elif include_drift and sku_id == "SKU_TEA_500G":
            op = "D"  # discontinued SKU soft-delete test

        cdc_rows.append(
            {
                "region_code": region,
                "sku_id": sku_id,
                "brand": brand,
                "sub_category": sub_cat,
                "pack_size_raw": pack_raw,
                "pack_size_std_g_ml": pack_std,
                "local_price": price,
                "currency_code": cfg["currency"],
                "op": op,
                "effective_date": batch_date,
            }
        )

    pd.DataFrame(cdc_rows).to_csv(day_dir / "product_master_cdc.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path, default=Path("data_gen/sample_landing"))
    parser.add_argument(
        "--regions",
        nargs="+",
        default=["IN", "UK", "US", "LATAM"],
        choices=list(MARKETS.keys()),
    )
    parser.add_argument(
        "--dates",
        nargs="+",
        default=["2026-12-28", "2026-12-29", "2026-12-30"],
    )
    args = parser.parse_args()

    generate_fx_rates(args.out_dir, args.dates)
    for region in args.regions:
        for idx, d in enumerate(args.dates):
            generate_region_batch(args.out_dir, region, d, include_drift=(idx >= 1))


if __name__ == "__main__":
    main()