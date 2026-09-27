from collections import Counter
from decimal import Decimal
from pathlib import Path
import csv

# Phase 6, Step 02: create one traceable, long-form NME analysis Master.
# Script location: persona3/analysis/NME_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
analysis_dir = Path(__file__).resolve().parents[1]
output_dir = analysis_dir / "outputs"
delivery_dir = analysis_dir / "final_delivery"

original_master_path = (
    persona_dir / "NME" / "analysis_package"
    / "NME_Persona3_Internal_Analysis_Master.csv"
)
final_path = delivery_dir / "NME_Persona3_Analysis_Master.csv"

if final_path.exists():
    raise FileExistsError(f"Final Master already exists: {final_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

original_rows = read_csv(original_master_path)
by_id = {row["Record_ID"]: row for row in original_rows}
if len(by_id) != 138 or len(original_rows) != 138:
    raise ValueError("Original Master IDs are not unique")

inputs = (
    (
        "phase2_industry_cme_context.csv",
        "Industry",
        (
            ("Total_CME_Organisations", "Total_CME_Organisations"),
            ("Combined_Turnover_AUD", "Combined_Turnover_AUD"),
            ("Combined_Assets_AUD", "Combined_Assets_AUD"),
            ("Direct_Employment_Persons", "Direct_Employment"),
        ),
    ),
    (
        "phase2_state_cme_context.csv",
        "State",
        (
            ("Total_CME_Organisations", "Total_CME_Organisations"),
            ("Combined_Turnover_AUD", "Combined_Turnover_AUD"),
            ("Combined_Assets_AUD", "Combined_Assets_AUD"),
            ("Direct_Employment_Persons", "Direct_Employment"),
        ),
    ),
    (
        "phase3_top100_industry_counts.csv",
        "Industry",
        (("Top100_Organisation_Count", "Top100_Organisation_Count"),),
    ),
    (
        "phase3_top100_state_counts.csv",
        "State",
        (("Top100_Organisation_Count", "Top100_Organisation_Count"),),
    ),
    (
        "phase3_top100_state_industry_turnover.csv",
        "State x Industry",
        (("Top100_Turnover_AUD", "Top100_State_Industry_Turnover_AUD"),),
    ),
)

fields = [
    "Record_ID",
    "Record_Level",
    "State",
    "State_Name",
    "Industry",
    "Metric",
    "Value",
    "Unit",
    "Period",
    "Scope",
    "Coverage",
    "Relevant_Questions",
    "Source_Dataset",
    "Source_Row",
    "Source_Page",
    "Secondary_Source_Page",
    "Interpretation_Note",
    "Analysis_Source_Output",
]

final_rows = []
seen_ids = set()

for filename, expected_level, metric_pairs in inputs:
    input_rows = read_csv(output_dir / filename)

    for input_row in input_rows:
        ids = (
            input_row["Master_Record_IDs"].split(";")
            if "Master_Record_IDs" in input_row
            else [input_row["Master_Record_ID"]]
        )
        if len(ids) != len(metric_pairs):
            raise ValueError(f"Wrong number of IDs in {filename}")

        for record_id, (value_column, expected_metric) in zip(
            ids, metric_pairs
        ):
            if record_id in seen_ids:
                raise ValueError(f"Duplicate Master Record ID: {record_id}")
            seen_ids.add(record_id)

            original = by_id.get(record_id)
            if original is None:
                raise ValueError(f"Unknown Master Record ID: {record_id}")

            if original["Metric"] != expected_metric:
                raise ValueError(f"Metric mismatch: {record_id}")
            if original["Record_Level"] != expected_level:
                raise ValueError(f"Grain mismatch: {record_id}")
            if Decimal(original["Value"]) != Decimal(input_row[value_column]):
                raise ValueError(f"Value mismatch: {record_id}")

            for column in (
                "Period", "Scope", "Source_Dataset",
                "Source_Row", "Source_Page"
            ):
                if original[column] != input_row[column]:
                    raise ValueError(f"{column} mismatch: {record_id}")

            for column in ("State", "Industry"):
                if column in input_row and original[column] != input_row[column]:
                    raise ValueError(f"{column} mismatch: {record_id}")

            if (
                "Secondary_Source_Page" in input_row
                and original["Secondary_Source_Page"]
                != input_row["Secondary_Source_Page"]
            ):
                raise ValueError(f"Secondary page mismatch: {record_id}")

            result = {column: original[column] for column in fields[:-1]}
            result["Analysis_Source_Output"] = filename
            final_rows.append(result)

if len(final_rows) != 102 or len(seen_ids) != 102:
    raise ValueError("Expected 102 unique final observations")

expected_metrics = {
    "Total_CME_Organisations",
    "Combined_Turnover_AUD",
    "Combined_Assets_AUD",
    "Direct_Employment",
    "Top100_Organisation_Count",
    "Top100_State_Industry_Turnover_AUD",
}
if {row["Metric"] for row in final_rows} != expected_metrics:
    raise ValueError("Unexpected final metric set")

delivery_dir.mkdir(parents=True, exist_ok=True)
with final_path.open("x", encoding="utf-8-sig", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(final_rows)

print(f"FINAL MASTER CREATED: {final_path}")
print(f"ROWS: {len(final_rows)}")
print(f"UNIQUE RECORD IDS: {len(seen_ids)}")
print(f"METRICS: {len(expected_metrics)}")
print("RECORD LEVELS:")
for level, count in sorted(Counter(
    row["Record_Level"] for row in final_rows
).items()):
    print(f"  {level}: {count}")
print("SCOPE COUNTS:")
for scope, count in sorted(Counter(
    row["Scope"] for row in final_rows
).items()):
    print(f"  {scope}: {count}")
print("VALUE AND PROVENANCE MATCH: 102/102")
