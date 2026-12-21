# Andhra Pradesh Gram Panchayat Delimitation (2009–2026)

Official Andhra Pradesh **PRR01 (Panchayat Raj & Rural Development)**
Government Orders (`G.O.Ms.No.`) on Gram Panchayat bifurcation, village
mergers/reassignments, de-notifications, and reconstitutions, archived on
`archive.org`.

## Release Data

| File | Description |
| --- | --- |
| [`data/release/andhra_pradesh_gp_delimitation.parquet`](data/release/andhra_pradesh_gp_delimitation.parquet) | **74 GP boundary/reconstitution orders** (`32` mergers/reassignments, `20` de-notifications/reconstitutions, `14` bifurcations/new GPs, `6` rescissions/restorations, `2` reconstitutions; `60` from 2019–2020) |
| [`data/release/andhra_pradesh_gp_delimitation.csv`](data/release/andhra_pradesh_gp_delimitation.csv) | UTF-8 CSV twin |
| [`data/raw/gazettes/acquisition_manifest.csv`](data/raw/gazettes/acquisition_manifest.csv) | Source URLs, dates, and sizes for all 85 downloaded PRR01 GOs |

## Reproduce & Test

```bash
python3 scripts/download_gazettes.py
python3 scripts/extract_andhra_gazettes.py
pytest -q
```
