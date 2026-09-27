from collections import Counter
from pathlib import Path
import csv

# Script location: persona3/analysis/NME_WCM_integration/scripts/
analysis_root = Path(__file__).resolve().parents[2]
sources = (
    (
        "NME",
        analysis_root / "NME_internal" / "outputs"
        / "phase4_external_mapping_backlog.csv",
    ),
    (
        "WCM",
        analysis_root / "WCM_internal" / "outputs"
        / "phase3_wcm_nme_integration_review_backlog.csv",
    ),
)

for label, path in sources:
    if not path.is_file():
        raise FileNotFoundError(path)

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames
        rows = list(reader)

    if not columns:
        raise ValueError(f"No header: {path}")

    print("\n" + "=" * 72)
    print(f"SOURCE: {label}")
    print(f"ROWS: {len(rows)}")
    print(f"COLUMNS: {columns}")

    for column in columns:
        if "status" in column.casefold() or "type" in column.casefold():
            counts = Counter(
                (row[column] or "").strip() for row in rows
            )
            if len(counts) <= 15:
                print(f"{column} VALUES: {dict(sorted(counts.items()))}")

    print("\nFIRST FIVE REVIEW ENTRIES:")
    for index, row in enumerate(rows[:5], start=1):
        print(f"\n  ENTRY {index}")
        for column in columns:
            print(f"    {column}: {(row[column] or '').strip() or '[blank]'}")

print("\nNo mapping or cross-source match was approved.")
