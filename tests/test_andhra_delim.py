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


def test_inventory_and_order_headers():
    manifest = pd.read_csv(MANIFEST_PATH).set_index("pdf_filename")
    df = pd.read_parquet(PARQUET_PATH).set_index("source_pdf")
    csv = pd.read_csv(
        PARQUET_PATH.with_suffix(".csv"),
        dtype={"go_number": str},
        keep_default_na=False,
    )
    pd.testing.assert_frame_equal(df, csv.set_index("source_pdf"), check_dtype=False)
    assert manifest.index.is_unique and df.index.is_unique
    assert len(manifest) == 85
    assert len(df) == 76
    assert set(manifest.index) - set(df.index) == {
        "in.gov.andhra.goir." + suffix + ".pdf"
        for suffix in [
            "2009-08-01.E-81775",
            "2009-09-08.E-86642",
            "2009-09-24.E-88646",
            "2013-01-22.E-257936",
            "2013-03-26.E-267559",
            "2018-01-02.E-401874",
            "2018-01-12.E-402624",
            "2018-07-16.E-415001",
            "2019-03-05.E-431927",
        ]
    }
    source = manifest.loc[df.index]
    assert (df.go_number == source.title.str.split().str[-1]).all()
    assert (df.go_date == source.date).all()
    assert df.go_date.str[:4].isin(["2019", "2020"]).sum() == 61
    assert (
        df.loc["in.gov.andhra.goir.2020-01-28.E-449422.pdf", "action_type"]
        == "rescission_restoration"
    )
    names = df.gram_panchayats_mentioned
    assert names["in.gov.andhra.goir.2012-05-04.E-222620.pdf"].endswith(
        "Angadipeta “X” Roads"
    )
    assert (
        names["in.gov.andhra.goir.2019-11-29.E-445816.pdf"] == "Cherlopalli; Ramapuram"
    )
    scan = df.loc["in.gov.andhra.goir.2023-03-21.E-493783.pdf"]
    assert scan.action_type == "reconstitution"
    assert not scan.is_digital_text
    assert scan.gram_panchayats_mentioned == "Settipalli; Mangalam"


def test_missing_inventory_preserves_release(tmp_path):
    import subprocess
    import sys
    from shutil import copy

    script = tmp_path / "scripts" / "extract_andhra_gazettes.py"
    manifest = tmp_path / MANIFEST_PATH.relative_to(REPO_ROOT)
    parquet = tmp_path / PARQUET_PATH.relative_to(REPO_ROOT)
    for path in [script, manifest, parquet]:
        path.parent.mkdir(parents=True, exist_ok=True)
        copy(REPO_ROOT / path.relative_to(tmp_path), path)
    csv = parquet.with_suffix(".csv")
    csv.write_bytes(b"unchanged")
    result = subprocess.run(
        [sys.executable, str(script)], capture_output=True, text=True
    )
    assert result.returncode != 0
    assert "inventory" in result.stderr
    assert csv.read_bytes() == b"unchanged"
    assert parquet.read_bytes() == PARQUET_PATH.read_bytes()


def test_review_unrecognized_scan(monkeypatch):
    import runpy

    import pytest

    parser = runpy.run_path(str(REPO_ROOT / "scripts" / "extract_andhra_gazettes.py"))
    monkeypatch.setattr("subprocess.check_output", lambda *args, **kwargs: "Page 1")
    with pytest.raises(ValueError, match="Review sparse text"):
        parser["parse_pdf"](Path("unreviewed.pdf"))
