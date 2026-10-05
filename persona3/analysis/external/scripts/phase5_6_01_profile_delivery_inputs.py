import csv
from collections import Counter
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]

files = {
    "Q1 sector-state context with NME trace":
        external / "outputs/prepared/phase5_2_q1_sector_state_nme_trace.csv",
    "Q1 sector-occupation-state detail":
        external / "outputs/prepared/phase4_4_q1_sector_occupation_state_detail.csv",
    "Q2 occupation summary with official OSL interpretation":
        external / "outputs/prepared/phase5_5_q2_official_rating_review.csv",
    "Q2 occupation-state IVI":
        external / "outputs/prepared/phase4_2_q2_occupation_state_ivi.csv",
    "Q3 candidate-state context with NME trace":
        external / "outputs/prepared/phase5_3_q3_candidate_state_nme_trace.csv",
    "WCM Australian organisation context":
        repo / "persona3/analysis/WCM_internal/final_delivery/WCM_Persona3_Analysis_Master.csv",
}

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames, list(reader)

for label, path in files.items():
    columns, rows = read_csv(path)
    print(f"\nINPUT: {label}")
    print(f"FILE: {path.name}")
    print(f"ROWS: {len(rows)} | COLUMNS: {len(columns)}")
    print("COLUMN NAMES:")
    for column in columns:
        print(f"  {column}")
    if label.startswith("WCM"):
        australian = [
            row for row in rows
            if row.get("Record_Level") == "Organisation"
            and row.get("Country") == "Australia"
        ]
        print(f"AUSTRALIAN ORGANISATION RECORDS: {len(australian)}")
        for row in australian:
            print(
                f"  {row.get('Analysis_Record_ID', '<ID COLUMN REVIEW>')} | "
                f"{row.get('Organisation', '<NAME COLUMN REVIEW>')} | "
                f"{row.get('Metric', '<METRIC COLUMN REVIEW>')} | "
                f"{row.get('Value', '<VALUE COLUMN REVIEW>')}"
            )

print("\nDELIVERY GRAIN RULES")
print("Q1 context: one CME sector and state per row.")
print("Q1 detail: one CME sector, occupation and state per row.")
print("Q2 summary: one occupation per row.")
print("Q2 state evidence: one occupation and state per row.")
print("Q3 candidates: one candidate occupation and state per row.")
print("WCM examples: separate named-organisation context; not a workforce join.")
