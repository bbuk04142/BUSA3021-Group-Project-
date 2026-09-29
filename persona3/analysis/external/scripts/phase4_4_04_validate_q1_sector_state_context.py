from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
evidence_path = external / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"
context_path = external / "raw_classmate_provided" / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
prepared_path = external / "outputs" / "prepared" / "phase4_4_q1_sector_state_context.csv"

state = pd.read_excel(evidence_path, sheet_name="Q1_State", header=3)
context = pd.read_excel(context_path, sheet_name="Q1 Context", header=3)
prepared = pd.read_csv(prepared_path)

key = ["CME_Sector", "State"]
for frame in (state, context, prepared):
    for column in key:
        frame[column] = frame[column].astype(str).str.strip()
    if len(frame) != 40 or frame.duplicated(key).any():
        raise ValueError("Unexpected Q1 row count or duplicate key.")

prepared = prepared.sort_values(key).reset_index(drop=True)

for label, original, prefix in (
    ("Q1_State", state, "Team_Q1_State_"),
    ("Q1 Context", context, "Team_Q1_Context_"),
):
    original = original.sort_values(key).reset_index(drop=True)
    if not original[key].equals(prepared[key]):
        raise ValueError(f"{label}: sector-state keys differ.")

    checked = 0
    for column in original.columns:
        if column in key:
            continue
        output_column = prefix + column
        if output_column not in prepared.columns:
            raise ValueError(f"{label}: missing output column {output_column}")
        try:
            pd.testing.assert_series_equal(
                original[column],
                prepared[output_column],
                check_dtype=False,
                check_names=False,
                check_exact=False,
                rtol=1e-12,
                atol=1e-9,
            )
        except AssertionError as exc:
            raise ValueError(
                f"{label}: value mismatch in {column}"
            ) from exc
        checked += 1
    print(f"{label} NON-KEY COLUMNS VERIFIED: {checked}")

count = "Team_Q1_Context_Sector_State_CME_Organisation_Count"
turnover = "Team_Q1_State_Top100_Sector_State_Turnover_AUD"
if prepared[count].notna().any():
    raise ValueError("Sector-state CME counts unexpectedly populated.")
if prepared[turnover].notna().sum() != 28:
    raise ValueError("Unexpected Top 100 reporting coverage.")
if prepared["Team_Shortage_Share_Use"].str.startswith("HOLD").sum() != 8:
    raise ValueError("Motoring hold coverage is not eight rows.")
if prepared["IVI_Integration_Status"].ne(
    "NOT_ADDED: occupation-state IVI requires explicit sector-link review"
).any():
    raise ValueError("Unexpected IVI integration status.")

print(f"PREPARED ROWS: {len(prepared)}")
print(f"UNIQUE SECTOR-STATE KEYS: {len(prepared[key].drop_duplicates())}")
print(f"TOP100 OBSERVED/MISSING: {prepared[turnover].notna().sum()}/{prepared[turnover].isna().sum()}")
print("ORIGINAL VALUE MISMATCHES: 0")
print("ISSUES: 0")
