from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
PARQUET_PATH = REPO_ROOT / "data" / "release" / "andhra_pradesh_gp_delimitation.parquet"
MANIFEST_PATH = REPO_ROOT / "data" / "raw" / "gazettes" / "acquisition_manifest.csv"


def test_andhra_delimitation_invariants() -> None:
    assert PARQUET_PATH.exists()
    assert MANIFEST_PATH.exists()

    df = pd.read_parquet(PARQUET_PATH)
    assert len(df) >= 70
    assert (df["district"].fillna("").str.strip() != "").mean() >= 0.90
    assert df["is_digital_text"].mean() >= 0.95
    assert (df["go_date"].str[:4].isin(["2019", "2020"])).sum() >= 55
