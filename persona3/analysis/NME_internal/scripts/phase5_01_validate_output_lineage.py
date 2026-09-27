from decimal import Decimal
from pathlib import Path
import csv

# Phase 5, Step 01: trace each final numeric output to its Master row.
# Script location: persona3/analysis/NME_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
analysis_dir = Path(__file__).resolve().parents[1]
output_dir = analysis_dir / "outputs"
master_path = (
    persona_dir / "NME" / "analysis_package"
    / "NME_Persona3_Internal_Analysis_Master.csv"
)

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

master_rows = read_csv(master_path)
master = {row["Record_ID"]: row for row in master_rows}
if len(master) != 138 or len(master) != len(master_rows):
    raise ValueError("Master row count or Record_ID uniqueness failed")

checks = (
    (
        "phase2_industry_cme_context.csv", 5, "Industry",
        (
            ("Total_CME_Organisations", "Total_CME_Organisations"),
            ("Combined_Turnover_AUD", "Combined_Turnover_AUD"),
            ("Combined_Assets_AUD", "Combined_Assets_AUD"),
            ("Direct_Employment_Persons", "Direct_Employment"),
        ),
    ),
    (
        "phase2_state_cme_context.csv", 8, "State",
        (
            ("Total_CME_Organisations", "Total_CME_Organisations"),
            ("Combined_Turnover_AUD", "Combined_Turnover_AUD"),
            ("Combined_Assets_AUD", "Combined_Assets_AUD"),
            ("Direct_Employment_Persons", "Direct_Employment"),
        ),
    ),
)

checked_values = 0

for filename, expected_rows, key_column, metric_pairs in checks:
    rows = read_csv(output_dir / filename)
    if len(rows) != expected_rows:
        raise ValueError(f"Wrong row count: {filename}")

    seen = set()
    for row in rows:
        key = row[key_column]
        if not key or key in seen:
            raise ValueError(f"Blank or duplicate key: {filename}, {key}")
        seen.add(key)

        ids = row["Master_Record_IDs"].split(";")
        if len(ids) != 4 or len(set(ids)) != 4:
            raise ValueError(f"Wrong Master IDs: {filename}, {key}")

        for record_id, (output_metric, master_metric) in zip(
            ids, metric_pairs
        ):
            original = master.get(record_id)
            if original is None:
                raise ValueError(f"Unknown Master ID: {record_id}")
            if original["Metric"] != master_metric:
                raise ValueError(f"Metric mismatch: {record_id}")
            if original[key_column] != key:
                raise ValueError(f"Key mismatch: {record_id}")
            if Decimal(original["Value"]) != Decimal(row[output_metric]):
                raise ValueError(f"Value mismatch: {record_id}")
            if (
                original["Scope"] != row["Scope"]
                or original["Period"] != row["Period"]
                or original["Source_Dataset"] != row["Source_Dataset"]
                or original["Source_Row"] != row["Source_Row"]
                or original["Source_Page"] != row["Source_Page"]
            ):
                raise ValueError(f"Provenance mismatch: {record_id}")
            checked_values += 1

    print(f"PASS: {filename} | {len(rows)} rows")

single_metric_checks = (
    (
        "phase3_top100_industry_counts.csv", 14,
        "Top100_Organisation_Count", "Industry",
        "Top100_Organisation_Count",
    ),
    (
        "phase3_top100_state_counts.csv", 8,
        "Top100_Organisation_Count", "State",
        "Top100_Organisation_Count",
    ),
    (
        "phase3_top100_state_industry_turnover.csv", 28,
        "Top100_Turnover_AUD", "State",
        "Top100_State_Industry_Turnover_AUD",
    ),
)

for filename, expected_rows, value_column, key_column, master_metric in (
    single_metric_checks
):
    rows = read_csv(output_dir / filename)
    if len(rows) != expected_rows:
        raise ValueError(f"Wrong row count: {filename}")

    seen = set()
    for row in rows:
        key = (
            (row["State"], row["Industry"])
            if "Industry" in row and "State" in row
            else row[key_column]
        )
        if key in seen:
            raise ValueError(f"Duplicate key: {filename}, {key}")
        seen.add(key)

        record_id = row["Master_Record_ID"]
        original = master.get(record_id)
        if original is None:
            raise ValueError(f"Unknown Master ID: {record_id}")
        if original["Metric"] != master_metric:
            raise ValueError(f"Metric mismatch: {record_id}")
        if original[key_column] != row[key_column]:
            raise ValueError(f"Key mismatch: {record_id}")
        if "Industry" in row and original["Industry"] != row["Industry"]:
            raise ValueError(f"Industry mismatch: {record_id}")
        if Decimal(original["Value"]) != Decimal(row[value_column]):
            raise ValueError(f"Value mismatch: {record_id}")
        if (
            original["Scope"] != row["Scope"]
            or original["Period"] != row["Period"]
            or original["Source_Dataset"] != row["Source_Dataset"]
            or original["Source_Row"] != row["Source_Row"]
            or original["Source_Page"] != row["Source_Page"]
        ):
            raise ValueError(f"Provenance mismatch: {record_id}")
        checked_values += 1

    print(f"PASS: {filename} | {len(rows)} rows")

print(f"FINAL LINEAGE CHECK: PASS | {checked_values} numeric values")
print("No source, Master or output file was modified.")
