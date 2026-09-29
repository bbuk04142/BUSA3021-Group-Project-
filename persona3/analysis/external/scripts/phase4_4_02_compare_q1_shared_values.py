from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
evidence_path = external / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"
context_path = external / "raw_classmate_provided" / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"

state = pd.read_excel(evidence_path, sheet_name="Q1_State", header=3)
context = pd.read_excel(context_path, sheet_name="Q1 Context", header=3)

key = ["CME_Sector", "State"]
metric = "Top100_Sector_State_Turnover_AUD"
for data in (state, context):
    for column in key:
        data[column] = data[column].astype(str).str.strip()

paired = state[key + [metric]].merge(
    context[key + [metric]],
    on=key,
    how="outer",
    validate="one_to_one",
    indicator=True,
    suffixes=("_state", "_context"),
)
if len(paired) != 40 or not paired["_merge"].eq("both").all():
    raise ValueError("Q1 keys did not pair one-to-one.")

left = pd.to_numeric(paired[f"{metric}_state"], errors="coerce")
right = pd.to_numeric(paired[f"{metric}_context"], errors="coerce")
both_present = left.notna() & right.notna()
both_missing = left.isna() & right.isna()
one_missing = left.isna() != right.isna()
value_mismatch = both_present & (left - right).abs().gt(0.01)

print(f"PAIRED SECTOR-STATE ROWS: {len(paired)}")
print(f"TOP100 VALUES PRESENT IN BOTH: {both_present.sum()}")
print(f"TOP100 VALUES MISSING IN BOTH: {both_missing.sum()}")
print(f"PRESENT IN ONE FILE ONLY: {one_missing.sum()}")
print(f"NUMERIC VALUE MISMATCHES: {value_mismatch.sum()}")

if one_missing.any() or value_mismatch.any():
    problem = paired.loc[one_missing | value_mismatch, key + [
        f"{metric}_state", f"{metric}_context"
    ]]
    print("PROBLEM ROWS:")
    print(problem.to_string(index=False))
    raise ValueError("Q1 Top 100 shared values differ.")

print("ISSUES: 0")
