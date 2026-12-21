#!/usr/bin/env python3
"""Extract structured Gram Panchayat bifurcation, merger, reconstitution, and
de-notification records from Andhra Pradesh PRR01 Government Orders (PDFs
archived on archive.org).
"""

import re
import subprocess
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = REPO_ROOT / "data" / "raw" / "gazettes"
OUT_DIR = REPO_ROOT / "data" / "release"
OUT_CSV = OUT_DIR / "andhra_pradesh_gp_delimitation.csv"
OUT_PARQUET = OUT_DIR / "andhra_pradesh_gp_delimitation.parquet"

FIELDNAMES = [
    "source_pdf",
    "go_date",
    "go_number",
    "action_type",
    "district",
    "mandal",
    "gram_panchayats_mentioned",
    "n_gps_mentioned",
    "is_digital_text",
    "abstract",
]

GO_NO_RE = re.compile(r"G\.O\.\s*(?:Ms|Rt|MS|RT)\.?\s*No\.?\s*([0-9A-Za-z/-]+)", re.I)
ABSTRACT_RE = re.compile(
    r"ABSTRACT\s*\n(.*?)(?:\n\s*[-=]{5,}|\n\s*PANCHAYAT\s+RAJ|\n\s*G\.O\.)", re.S | re.I
)
DIST_RE = re.compile(
    r"\b((?:West|East|Sri|Y\.?S\.?R\.?|Alluri|Dr\.?\s*B\.?R\.?)?\s*"
    r"[A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)?)\s+District\b"
)
MANDAL_RE = re.compile(r"\b([A-Z][A-Za-z.-]+(?:\s+[A-Z][A-Za-z.-]+)?)\s+(?:Mandal|\(M\))\b")
GP_NAME_RE = re.compile(
    r"\b([A-Z][A-Za-z0-9.-]+(?:\s+[A-Z][A-Za-z0-9.-]+){0,2})\s+"
    r"(?:Grama?\s+Panchayats?|Grampanchayats?|GP)\b"
)

STOP_PREFIX_RE = re.compile(
    r"^(?:of|the|in|to|from|into|and|by|for|new|erstwhile|existing|namely|viz\.?|reconstitution|"
    r"bifurcation|constitution|formation|de-notification|merger|restoration|earlier|three|two|"
    r"certain|all|proposed|said|above|following|as|with|duly|thereby)\s+",
    re.I,
)


def clean_ws(s: str) -> str:
    return " ".join(str(s or "").split()).strip(" ,.-;:")


def clean_entity(raw: str) -> str:
    s = clean_ws(raw)
    for _ in range(4):
        s2 = STOP_PREFIX_RE.sub("", s).strip(" ,.-;:")
        if s2 == s:
            break
        s = s2
    return s


def classify_action(text: str) -> str:
    low = text.lower()
    if "rescission" in low or "restoration" in low:
        return "rescission_restoration"
    if "de-notification" in low or "denotification" in low:
        return "denotification_reconstitution"
    if "bifurcat" in low or "formation of" in low or "constitution of new" in low:
        return "bifurcation_new_gp"
    if "merger" in low or "amalgamation" in low or "merging" in low:
        return "merger_reassignment"
    if "reconstitution" in low or "re-constitution" in low:
        return "reconstitution"
    return "other"


def parse_pdf(pdf_path: Path) -> dict:
    m_date = re.search(r"(\d{4}-\d{2}-\d{2})", pdf_path.name)
    go_date = m_date.group(1) if m_date else ""
    txt = subprocess.check_output(["pdftotext", str(pdf_path), "-"], text=True)
    is_digital = len(txt.strip()) >= 300

    go_m = GO_NO_RE.search(txt[:2500])
    go_no = clean_ws(go_m.group(1)) if go_m else ""

    ab_m = ABSTRACT_RE.search(txt[:3000])
    abstract = clean_ws(ab_m.group(1)) if ab_m else clean_ws(txt[:600])

    # Extract District and Mandal primarily from the Abstract (cleanest signal).
    search_zone = abstract if len(abstract) > 40 else txt[:2000]
    dists = [clean_entity(m.group(1)) for m in DIST_RE.finditer(search_zone)]
    dists = [
        d
        for d in dists
        if d and d.lower() not in {"panchayat", "rural", "andhra", "pradesh", "the"}
    ]
    district = dists[0] if dists else ""

    mandals = [clean_entity(m.group(1)) for m in MANDAL_RE.finditer(search_zone)]
    mandals = [m for m in mandals if m and len(m) >= 3]
    mandal = mandals[0] if mandals else ""

    gps_raw = [clean_entity(m.group(1)) for m in GP_NAME_RE.finditer(search_zone)]
    gps_unique: list[str] = []
    seen_low: set[str] = set()
    for g in gps_raw:
        # Take only the final phrase after punctuation if regex grabbed too much.
        g = re.split(r"[,;–—-]", g)[-1].strip()
        g = clean_entity(g)
        if not g or len(g) < 2 or g.lower() in {"gram", "grama", "new", "one", "two", "three"}:
            continue
        if g.lower() not in seen_low:
            seen_low.add(g.lower())
            gps_unique.append(g)

    return {
        "source_pdf": pdf_path.name,
        "go_date": go_date,
        "go_number": go_no,
        "action_type": classify_action(abstract),
        "district": district,
        "mandal": mandal,
        "gram_panchayats_mentioned": "; ".join(gps_unique),
        "n_gps_mentioned": len(gps_unique),
        "is_digital_text": is_digital,
        "abstract": abstract[:800],
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pdfs = sorted(RAW_DIR.glob("*.pdf"))
    rows = [parse_pdf(p) for p in pdfs]
    # Keep actual GP boundary/reconstitution orders (drop generic committee GOs).
    df = pd.DataFrame(rows, columns=FIELDNAMES)
    df = df[df["action_type"] != "other"].reset_index(drop=True)
    df.to_csv(OUT_CSV, index=False)
    df.to_parquet(OUT_PARQUET, index=False)
    print(f"Parsed {len(df):,} Andhra Pradesh PRR01 GOs -> {OUT_PARQUET}", flush=True)
    print("\nBy action_type:")
    print(df["action_type"].value_counts().to_string())
    print("\nBy year:")
    print(df["go_date"].str[:4].value_counts().sort_index().to_string())
    dist_fill = (df["district"] != "").sum()
    mandal_fill = (df["mandal"] != "").sum()
    print(f"\nDistrict fill: {dist_fill}/{len(df)} | Mandal fill: {mandal_fill}/{len(df)}")
    print("\nSample rows:")
    print(
        df[
            [
                "go_date",
                "go_number",
                "action_type",
                "district",
                "mandal",
                "gram_panchayats_mentioned",
            ]
        ]
        .head(10)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
