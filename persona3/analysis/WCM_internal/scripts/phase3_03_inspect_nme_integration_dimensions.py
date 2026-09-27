from collections import Counter
from pathlib import Path
import csv

# Script location: persona3/analysis/WCM_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
nme_path = (
    persona_dir / "analysis" / "NME_internal" / "final_delivery"
    / "NME_Persona3_Analysis_Master.csv"
)
wcm_path = (
    persona_dir / "WCM" / "analysis_package" / "data"
    / "wcm_persona3_analysis_master.csv"
)

def read_csv(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        return reader.fieldnames, list(reader)

nme_columns, nme = read_csv(nme_path)
wcm_columns, wcm = read_csv(wcm_path)

print(f"NME FINAL MASTER: {nme_path}")
print(f"NME ROWS: {len(nme)}")
print(f"NME COLUMNS: {nme_columns}")

print(f"\nWCM ANALYSIS MASTER: {wcm_path}")
print(f"WCM ROWS: {len(wcm)}")
print(f"WCM COLUMNS: {wcm_columns}")

if "Industry" in nme_columns:
    labels = sorted({
        row["Industry"].strip()
        for row in nme
        if row["Industry"].strip()
    })
    print(f"\nNME INDUSTRY LABELS ({len(labels)}):")
    for label in labels:
        print(f"  {label}")
else:
    labels = []
    print("\nNME 'Industry' column not present; no labels compared.")

if "economic_activity_standardised" not in wcm_columns:
    raise ValueError("WCM economic activity field is missing")

wcm_labels = sorted({
    row["economic_activity_standardised"].strip()
    for row in wcm
    if row["economic_activity_standardised"].strip()
})
print(f"\nWCM ECONOMIC ACTIVITY LABELS ({len(wcm_labels)}):")
for label in wcm_labels:
    print(f"  {label}")

overlap = sorted(set(labels) & set(wcm_labels))
print(f"\nEXACT TEXT OVERLAP ({len(overlap)}):")
for label in overlap:
    print(f"  {label}")
if not overlap:
    print("  [none]")

print("\nWCM COUNTRY COVERAGE:", len({
    row["country_standardised"].strip() for row in wcm
}))
print("WCM AUSTRALIAN ORGANISATION ROWS:", sum(
    row["country_standardised"].strip() == "Australia"
    for row in wcm
))

if "Record_Level" in nme_columns:
    print("\nNME RECORD LEVEL COUNTS:")
    for level, count in sorted(Counter(
        row["Record_Level"].strip() for row in nme
    ).items()):
        print(f"  {level}: {count}")

print(
    "\nThis is a label-and-grain diagnostic only. "
    "No crosswalk, organisation match, or combined metric was created."
)
