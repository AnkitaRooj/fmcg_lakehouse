from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd


def generate_batch(out_dir: Path, batch_date: str, seed: int = 42, include_drift: bool = False) -> None:
    rng = np.random.default_rng(seed + sum(ord(c) for c in batch_date))
    day_dir = out_dir / batch_date
    day_dir.mkdir(parents=True, exist_ok=True)

    skus = ["SKU_ATTA_5KG", "SKU_BISCUIT_100G", "SKU_SOAP_3PK", "SKU_TEA_500G", "SKU_OIL_1L"]
    stores = ["STR_VAD_01", "STR_PUN_04", "STR_MUM_12", "STR_BLR_07"]

    # Skewed SKU weights to simulate promo-driven hotspots (#29 / #35 prep)
    sku_probs = np.array([0.55, 0.20, 0.12, 0.08, 0.05])
    n_rows = 200

    pos = pd.DataFrame({
        "txn_id": [f"{batch_date.replace('-', '')}_{i:04d}" for i in range(n_rows)],
        "batch_date": batch_date,
        "store_id": rng.choice(stores, size=n_rows),
        "sku_id": rng.choice(skus, size=n_rows, p=sku_probs),
        "units": rng.integers(1, 8, size=n_rows).astype(float),
        "unit_price": rng.choice([45.0, 20.0, 95.0, 210.0, 165.0], size=n_rows),
        "promo_flag": rng.choice([0, 1], size=n_rows, p=[0.75, 0.25]),
    })

    # Inject realistic dirty data for Phase C quarantine tests
    pos.loc[3, "txn_id"] = pos.loc[2, "txn_id"]          # duplicate key
    pos.loc[7, "units"] = -2.0                          # negative units
    pos.loc[11, "sku_id"] = None                        # missing SKU

    pos.to_csv(day_dir / "pos_transactions.csv", index=False)

    # Consumer panel JSON (with optional schema evolution field)
    panel_records = []
    for h in range(50):
        rec = {
            "household_id": f"HH_{h:03d}",
            "batch_date": batch_date,
            "trips": int(rng.integers(1, 5)),
            "basket_value": round(float(rng.uniform(120, 1800)), 2),
            "prelim_index": round(float(rng.uniform(-0.8, 0.8)), 2),
        }
        if include_drift:
            rec["loyalty_tier_v2"] = "GOLD" if h % 3 == 0 else "SILVER"
        panel_records.append(rec)

    (day_dir / "consumer_panel.json").write_text(json.dumps(panel_records, indent=2), encoding="utf-8")

    # CDC product master feed
    cdc = pd.DataFrame([
        {"sku_id": "SKU_ATTA_5KG", "brand": "Annapurna", "sub_category": "Staples", "pack_size": "5kg", "price": 240.0, "op": "I"},
        {"sku_id": "SKU_BISCUIT_100G", "brand": "Sunfeast", "sub_category": "Snacks", "pack_size": "100g", "price": 22.0 if include_drift else 20.0, "op": "U" if include_drift else "I"},
        {"sku_id": "SKU_SOAP_3PK", "brand": "Dove", "sub_category": "PersonalCare", "pack_size": "3x100g", "price": 180.0, "op": "I"},
    ])
    cdc.to_csv(day_dir / "product_master_cdc.csv", index=False)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", type=Path, default=Path("data_gen/sample_landing"))
    parser.add_argument("--dates", nargs="+", default=["2026-12-28", "2026-12-29", "2026-12-30"])
    args = parser.parse_args()

    for idx, d in enumerate(args.dates):
        generate_batch(args.out_dir, d, include_drift=(idx >= 1))


if __name__ == "__main__":
    main()