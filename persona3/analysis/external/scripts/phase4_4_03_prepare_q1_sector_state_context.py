from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
evidence_path = external / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"
context_path = external / "raw_classmate_provided" / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
destination = external / "outputs" / "prepared" / "phase4_4_q1_sector_state_context.csv"

state = pd.read_excel(evidence_path, sheet_name="Q1_State", header=3)
context = pd.read_excel(context_path, sheet_name="Q1 Context", header=3)
key = ["CME_Sector", "State"]

for data in (state, context):
    for column in key:
        data[column] = data[column].astype(str).str.strip()
    if len(data) != 40 or data.duplicated(key).any():
        raise ValueError("Expected 40 unique sector-state rows in each Q1 sheet.")

state = state.rename(columns={
    column: f"Team_Q1_State_{column}"
    for column in state.columns if column not in key
})
context = context.rename(columns={
    column: f"Team_Q1_Context_{column}"
    for column in context.columns if column not in key
})

prepared = state.merge(
    context,
    on=key,
    how="outer",
    validate="one_to_one",
    indicator=True,
)
if len(prepared) != 40 or not prepared["_merge"].eq("both").all():
    raise ValueError("Q1 sector-state keys did not join exactly.")
prepared = prepared.drop(columns="_merge")

count_column = "Team_Q1_Context_Sector_State_CME_Organisation_Count"
if prepared[count_column].notna().any():
    raise ValueError("A sector-state CME count unexpectedly appeared.")
prepared["Sector_State_CME_Count_Use"] = (
    "MISSING: do not infer from sector-national or all-sector state totals"
)

turnover = "Team_Q1_State_Top100_Sector_State_Turnover_AUD"
prepared["Top100_Turnover_Use"] = prepared[turnover].notna().map({
    True: "OBSERVED: Top 100 organisations only",
    False: "NOT_REPORTED: do not treat as zero",
})

prepared["Team_Shortage_Share_Use"] = prepared["CME_Sector"].map(
    lambda sector: (
        "HOLD: Motoring 5/20 combines broad K and S division lists"
        if sector == "Motoring Services"
        else "BROAD_DIVISION_PROXY_ONLY: not a measured CME shortage rate"
    )
)
prepared["State_CME_Total_Use"] = (
    "ALL CME sectors in this state; repeated across five sector rows; do not sum"
)
prepared["National_Sector_Total_Use"] = (
    "National sector total; repeated across eight state rows; do not sum"
)
prepared["IVI_Integration_Status"] = (
    "NOT_ADDED: occupation-state IVI requires explicit sector-link review"
)

prepared = prepared.sort_values(key).reset_index(drop=True)
destination.parent.mkdir(parents=True, exist_ok=True)
prepared.to_csv(destination, index=False, encoding="utf-8-sig")

print(f"OUTPUT: {destination}")
print(f"ROWS: {len(prepared)}")
print(f"UNIQUE SECTOR-STATE KEYS: {len(prepared[key].drop_duplicates())}")
print(f"COLUMNS: {len(prepared.columns)}")
print(
    "SECTOR-STATE CME COUNTS PRESENT: "
    f"{prepared[count_column].notna().sum()}"
)
print(
    "TOP100 OBSERVED: "
    f"{prepared[turnover].notna().sum()}"
)
print(
    "TOP100 NOT REPORTED: "
    f"{prepared[turnover].isna().sum()}"
)
print(
    "MOTORING SHORTAGE SHARE HELD: "
    f"{prepared['Team_Shortage_Share_Use'].str.startswith('HOLD').sum()}"
)
print(f"FILE SIZE: {destination.stat().st_size:,} bytes")
