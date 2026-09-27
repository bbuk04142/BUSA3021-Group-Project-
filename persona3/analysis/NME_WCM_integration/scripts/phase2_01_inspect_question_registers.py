from pathlib import Path
import csv

# Script location: persona3/analysis/NME_WCM_integration/scripts/
analysis_root = Path(__file__).resolve().parents[2]
sources = (
    (
        "NME",
        analysis_root / "NME_internal" / "outputs"
        / "phase4_question_evidence_register.csv",
    ),
    (
        "WCM",
        analysis_root / "WCM_internal" / "outputs"
        / "phase3_wcm_question_evidence_register.csv",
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
    print(f"FILE: {path}")
    print(f"ROWS: {len(rows)}")
    print(f"COLUMNS: {columns}")

    for index, row in enumerate(rows, start=1):
        print(f"\n{label} ENTRY {index}")
        for column in columns:
            value = (row[column] or "").strip()
            print(f"  {column}: {value if value else '[blank]'}")

print("\nNo evidence register was modified.")
