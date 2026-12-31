from pathlib import Path

import pandas as pd

from data_gen.generate_fmcg_data import generate_fx_rates, generate_region_batch
from interop.format_converter import convert_batch


def test_phase_a_multiregion_outputs(tmp_path: Path) -> None:
    landing = tmp_path / "landing"
    dates = ["2026-12-28", "2026-12-29"]
    generate_fx_rates(landing, dates)

    for region in ["IN", "UK", "US", "LATAM"]:
        generate_region_batch(landing, region, "2026-12-28", include_drift=False)
        generate_region_batch(landing, region, "2026-12-29", include_drift=True)

        day_dir = landing / f"region={region}" / "batch=2026-12-28"
        pos = pd.read_csv(day_dir / "pos_transactions.csv")
        assert pos["txn_id"].duplicated().sum() == 1
        assert (pos["units"] < 0).sum() == 1
        assert pos["sku_id"].isna().sum() == 1
        assert (pos["region_code"] == region).all()

        cdc_day2 = pd.read_csv(
            landing / f"region={region}" / "batch=2026-12-29" / "product_master_cdc.csv"
        )
        assert set(cdc_day2["op"]).issuperset({"I", "U", "D"})

        stats = convert_batch(day_dir, tmp_path / "converted" / region / "2026-12-28")
        assert stats["parquet_bytes"] > 0
        assert stats["avro_bytes"] > 0
        assert stats["panel_records"] == 50

    fx_path = landing / "reference" / "fx_rates" / "dim_fx_rates.csv"
    assert fx_path.exists()
    fx_df = pd.read_csv(fx_path)
    assert {"INR", "GBP", "USD", "BRL", "MXN"}.issubset(set(fx_df["currency_code"]))