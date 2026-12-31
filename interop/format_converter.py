from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd
from fastavro import parse_schema, writer

AVRO_SCHEMA = parse_schema({
    "doc": "Global FMCG POS event schema",
    "name": "PosEvent",
    "namespace": "fmcg.events",
    "type": "record",
    "fields": [
        {"name": "region_code", "type": "string"},
        {"name": "country_code", "type": "string"},
        {"name": "txn_id", "type": "string"},
        {"name": "line_no", "type": "int"},
        {"name": "batch_date", "type": "string"},
        {"name": "store_id", "type": "string"},
        {"name": "sku_id", "type": ["null", "string"], "default": None},
        {"name": "units", "type": "double"},
        {"name": "local_price", "type": "double"},
        {"name": "currency_code", "type": "string"},
        {"name": "tax_inclusive_flag", "type": "boolean"},
        {"name": "promo_flag", "type": "int"},
    ],
})

def convert_batch(day_dir: Path, out_dir: Path) -> dict[str, int]:
    out_dir.mkdir(parents=True, exist_ok=True)
    pos_df = pd.read_csv(day_dir / "pos_transactions.csv")

    parquet_path = out_dir / "pos_transactions.parquet"
    pos_df.to_parquet(parquet_path, index=False)

    avro_path = out_dir / "pos_events.avro"
    records = [
        {
            "region_code": str(r["region_code"]),
            "country_code": str(r["country_code"]),
            "txn_id": str(r["txn_id"]),
            "line_no": int(r["line_no"]),
            "batch_date": str(r["batch_date"]),
            "store_id": str(r["store_id"]),
            "sku_id": None if pd.isna(r["sku_id"]) else str(r["sku_id"]),
            "units": float(r["units"]),
            "local_price": float(r["local_price"]),
            "currency_code": str(r["currency_code"]),
            "tax_inclusive_flag": bool(r["tax_inclusive_flag"]),
            "promo_flag": int(r["promo_flag"]),
        }
        for _, r in pos_df.iterrows()
    ]
    with avro_path.open("wb") as f:
        writer(f, AVRO_SCHEMA, records)

    # Note: ORC writes are verified in Databricks/Spark (PySpark orc writer) if pyarrow ORC writer isn't built locally.
    panel_json = json.loads((day_dir / "consumer_panel.json").read_text(encoding="utf-8"))
    return {
        "parquet_bytes": parquet_path.stat().st_size,
        "avro_bytes": avro_path.stat().st_size,
        "panel_records": len(panel_json),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--day-dir", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    stats = convert_batch(args.day_dir, args.out_dir)
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()