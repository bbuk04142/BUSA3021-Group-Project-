from collections import Counter
from decimal import Decimal
from pathlib import Path
import csv
import re

# Phase 6, Step 04: independently validate the two team-facing files.
# Script location: persona3/analysis/NME_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
analysis_dir = Path(__file__).resolve().parents[1]
delivery_dir = analysis_dir / "final_delivery"

final_path = delivery_dir / "NME_Persona3_Analysis_Master.csv"
brief_path = delivery_dir / "NME_Persona3_Team_Brief.md"
original_path = (
    persona_dir / "NME" / "analysis_package"
    / "NME_Persona3_Internal_Analysis_Master.csv"
)

actual_files = {path.name for path in delivery_dir.iterdir() if path.is_file()}
expected_files = {final_path.name, brief_path.name}
if actual_files != expected_files:
    raise ValueError(
        f"Delivery folder must contain exactly two files: {actual_files}"
    )

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

final_rows = read_csv(final_path)
original_rows = read_csv(original_path)

final_by_id = {row["Record_ID"]: row for row in final_rows}
original_by_id = {row["Record_ID"]: row for row in original_rows}

if len(final_rows) != 102 or len(final_by_id) != 102:
    raise ValueError("Final Master must contain 102 unique Record IDs")

compare_fields = (
    "Record_Level", "State", "State_Name", "Industry",
    "Metric", "Unit", "Period", "Scope", "Coverage",
    "Relevant_Questions", "Source_Dataset", "Source_Row",
    "Source_Page", "Secondary_Source_Page", "Interpretation_Note",
)

for record_id, row in final_by_id.items():
    original = original_by_id.get(record_id)
    if original is None:
        raise ValueError(f"Unknown original Master ID: {record_id}")
    if Decimal(row["Value"]) != Decimal(original["Value"]):
        raise ValueError(f"Value mismatch: {record_id}")
    for field in compare_fields:
        if row[field] != original[field]:
            raise ValueError(f"{field} mismatch: {record_id}")
    output_name = row["Analysis_Source_Output"]
    if not (analysis_dir / "outputs" / output_name).is_file():
        raise ValueError(f"Missing analysis source output: {output_name}")

expected_grains = {
    "Industry": 34,
    "State": 40,
    "State x Industry": 28,
}
expected_scopes = {
    "NME industry overview": 20,
    "NME state overview": 32,
    "Top 100": 50,
}
if Counter(row["Record_Level"] for row in final_rows) != expected_grains:
    raise ValueError("Unexpected grain counts")
if Counter(row["Scope"] for row in final_rows) != expected_scopes:
    raise ValueError("Unexpected scope counts")
if {row["Period"] for row in final_rows} != {"FY2024-25"}:
    raise ValueError("Unexpected final period")

brief = brief_path.read_text(encoding="utf-8")
referenced_ids = set(re.findall(r"NME-\d{4}", brief))
if not referenced_ids:
    raise ValueError("No Master Record IDs cited in Team Brief")
if not referenced_ids <= set(final_by_id):
    raise ValueError(
        f"Brief cites absent IDs: {referenced_ids - set(final_by_id)}"
    )

required_phrases = (
    "Q1", "Q2", "Q3",
    "not a complete",
    "Top 100 turnover",
    "not a confirmed zero",
    "No occupation-level answer",
    "External-data search order",
)
normalised_brief = " ".join(brief.split()).lower()
for phrase in required_phrases:
    if phrase.lower() not in normalised_brief:
        raise ValueError(f"Missing brief safeguard: {phrase}")

print("FINAL DELIVERY VALIDATION: PASS")
print("DELIVERY FILES: exactly 2")
print("FINAL MASTER: 102 unique observations")
print("MASTER-TO-ORIGINAL VALUE AND METADATA MATCH: 102/102")
print(f"TEAM BRIEF MASTER IDS CHECKED: {len(referenced_ids)}")
print("GRAIN, SCOPE, PERIOD AND SAFEGUARD CHECKS: PASS")
