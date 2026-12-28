# Andhra Pradesh Gram Panchayat Delimitation (2009–2026)

Official Andhra Pradesh **PRR01 (Panchayat Raj & Rural Development)**
Government Orders (`G.O.Ms.No.`) on Gram Panchayat bifurcation, village
mergers/reassignments, de-notifications, and reconstitutions, archived on
`archive.org`.

## Release Data

| File | Description |
| --- | --- |
| [`data/release/andhra_pradesh_gp_delimitation.parquet`](data/release/andhra_pradesh_gp_delimitation.parquet) | **76 GP boundary/reconstitution orders** (`32` mergers/reassignments, `20` de-notifications/reconstitutions, `14` bifurcations/new GPs, `7` rescissions/restorations, `3` reconstitutions; `61` from 2019–2020) |
| [`data/release/andhra_pradesh_gp_delimitation.csv`](data/release/andhra_pradesh_gp_delimitation.csv) | UTF-8 CSV twin |
| [`data/raw/gazettes/acquisition_manifest.csv`](data/raw/gazettes/acquisition_manifest.csv) | Source URLs, dates, and sizes for all 85 downloaded PRR01 GOs |

Each row represents one order in this archive snapshot. One order can
affect several GPs, and later orders can reverse earlier ones. Coverage
depends on the archive search and includes pre-2014 orders from undivided
Andhra Pradesh. Gaps in years do not imply that no changes occurred.

The [extractor](scripts/extract_andhra_gazettes.py) excludes seven committee
orders, one Mandal Parishad constituency order and a temporary stay.
It assigns one action per order by keyword priority, with two reviewed cases.
Paragraph 6 of [G.O. 250](https://archive.org/download/in.gov.andhra.goir.2020-01-28.E-449422/E-449422.pdf)
restores Pottepalem. The notification on page 2 of scanned
[G.O. 14](https://archive.org/download/in.gov.andhra.goir.2023-03-21.E-493783/E-493783.pdf)
reconstitutes Settipalli as Mangalam. Its abstract was transcribed from page 1.

Location fields are search aids. `n_gps_mentioned` counts distinct extracted
name strings, mainly from the abstract. Lists, spelling variants and labels
such as “Residuary” can cause omissions or repeated references to the same GP.

## Reproduce & Test

Use Python with pandas, pyarrow and pytest, plus Poppler's `pdftotext`.
The downloader reruns a live search and rewrites the manifest. Skip it if
the 85 PDFs are already present. Review any change from the checked-in
manifest before rebuilding the release.

```bash
python3 scripts/download_gazettes.py
python3 scripts/extract_andhra_gazettes.py
pytest -q
```
