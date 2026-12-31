from pathlib import Path

import pandas as pd

from data_gen.generate_fmcg_data import generate_batch
from interop.format_converter import convert_batch


def test_phase_a_outputs(tmp_path: Path) -> None:
    landing = tmp_path / "landing"
    generate_batch(landing, "2026-12-28", include_drift=False)
    generate_batch(landing, "2026-12-29", include_drift=True)

    pos = pd.read_csv(landing / "2026-12-28" / "pos_transactions.csv")
    assert pos["txn_id"].duplicated().sum() == 1
    assert (pos["units"] < 0).sum() == 1
    assert pos["sku_id"].isna().sum() == 1

    stats = convert_batch(landing / "2026-12-28", tmp_path / "converted")
    assert stats["parquet_bytes"] > 0
    assert stats["avro_bytes"] > 0