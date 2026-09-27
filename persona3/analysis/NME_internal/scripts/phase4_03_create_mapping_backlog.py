from pathlib import Path
import csv

# Phase 4, Step 03: create a review backlog, not an industry crosswalk.
# Script location: persona3/analysis/NME_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
output_dir = analysis_dir / "outputs"
output_path = output_dir / "phase4_external_mapping_backlog.csv"

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

def read_csv(filename):
    with (output_dir / filename).open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        return list(csv.DictReader(file))

industry_rows = read_csv("phase2_industry_cme_context.csv")
top100_rows = read_csv("phase3_top100_industry_counts.csv")
state_rows = read_csv("phase2_state_cme_context.csv")

if (len(industry_rows), len(top100_rows), len(state_rows)) != (5, 14, 8):
    raise ValueError("Unexpected source output row counts")

records = []

for row in industry_rows:
    records.append({
        "Dimension": "Industry",
        "NME_Label": row["Industry"],
        "NME_Source_Output": "phase2_industry_cme_context.csv",
        "NME_Scope": row["Scope"],
        "NME_Grain": "Industry",
        "Target_Workforce_Classification": "",
        "Proposed_External_Label_or_Code": "",
        "Mapping_Status": "UNMAPPED",
        "Evidence_or_Rule": "",
        "Review_Note": (
            "Five-category NME industry overview; verify definition "
            "and match before joining external occupation data."
        ),
    })

for row in top100_rows:
    records.append({
        "Dimension": "Industry",
        "NME_Label": row["Industry"],
        "NME_Source_Output": "phase3_top100_industry_counts.csv",
        "NME_Scope": row["Scope"],
        "NME_Grain": "Industry",
        "Target_Workforce_Classification": "",
        "Proposed_External_Label_or_Code": "",
        "Mapping_Status": "UNMAPPED",
        "Evidence_or_Rule": "",
        "Review_Note": (
            "Detailed Top 100 industry classification; do not assume "
            "it matches the five-category overview or workforce industries."
        ),
    })

for row in state_rows:
    records.append({
        "Dimension": "Geography",
        "NME_Label": row["State"],
        "NME_Source_Output": "phase2_state_cme_context.csv",
        "NME_Scope": row["Scope"],
        "NME_Grain": "State",
        "Target_Workforce_Classification": "",
        "Proposed_External_Label_or_Code": "",
        "Mapping_Status": "PENDING_EXTERNAL_CHECK",
        "Evidence_or_Rule": "",
        "Review_Note": (
            "Verify state/territory definitions and reference period "
            "in each external workforce dataset."
        ),
    })

keys = [
    (row["Dimension"], row["NME_Label"], row["NME_Source_Output"])
    for row in records
]
if len(set(keys)) != 27:
    raise ValueError("Duplicate mapping backlog entry")

fields = list(records[0])
with output_path.open("x", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(records)

print(f"MAPPING BACKLOG CREATED: {output_path}")
print("NME industry overview labels: 5 - UNMAPPED")
print("Top 100 detailed industry labels: 14 - UNMAPPED")
print("State/territory codes: 8 - PENDING_EXTERNAL_CHECK")
print("TOTAL REVIEW ENTRIES: 27")
print("No mapping to ABS or JSA classifications has been asserted.")
