from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
links_path = external / "outputs" / "prepared" / "phase4_3_sector_occupation_link_review.csv"
q2_path = external / "outputs" / "prepared" / "phase4_2_q2_occupation_state_ivi.csv"
destination = external / "outputs" / "prepared" / "phase4_4_q1_sector_occupation_state_detail.csv"

code = "ANZSCO_v13_Unit_Group"
links = pd.read_csv(links_path, dtype={code: str})
q2 = pd.read_csv(q2_path, dtype={code: str})

states = ["NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"]
if len(links) != 60 or links.duplicated(["CME_Sector", code]).any():
    raise ValueError("Unexpected sector-occupation link structure.")
if len(q2) != 312 or q2.duplicated([code, "State"]).any():
    raise ValueError("Unexpected occupation-state structure.")

wanted_q2 = [
    code,
    "State",
    "State_Name",
    "State_In_Shortage",
    "National_In_Shortage",
    "Jurisdictions_In_Shortage",
    "Drivers",
    "Growth_2025_2035",
    "IVI_3Month_Average_2025_08",
    "IVI_3Month_Average_2026_07",
    "IVI_3Month_Average_2026_08",
    "IVI_Match_Status",
    "Title_Match_Status",
    "Source_File",
    "Source_Sheet",
    "Source_Excel_Row",
    "Source_URL",
    "Join_Interpretation_Note",
]
missing_columns = [column for column in wanted_q2 if column not in q2.columns]
if missing_columns:
    raise ValueError(f"Missing Q2 columns: {missing_columns}")

state_table = pd.DataFrame({"State": states})
grid = links.merge(state_table, how="cross")
detail = grid.merge(
    q2[wanted_q2].rename(columns={
        column: f"Q2_{column}"
        for column in wanted_q2 if column not in (code, "State")
    }),
    on=[code, "State"],
    how="left",
    validate="many_to_one",
    indicator=True,
)
if len(detail) != 480 or not detail["_merge"].eq("both").all():
    raise ValueError("Expected 480 fully joined sector-occupation-state rows.")
detail = detail.drop(columns="_merge")

sector_count = links.groupby(code)["CME_Sector"].nunique()
detail["Same_Occupation_Linked_Sector_Count"] = detail[code].map(
    sector_count
)
detail["IVI_Interpretation"] = (
    "Whole-economy online ads for this occupation and state; "
    "not CME vacancies; repeated across linked CME sectors; "
    "do not sum across sectors"
)
detail["CME_Sector_State_Organisation_Count_Status"] = "NOT_AVAILABLE"

detail = detail.sort_values(
    ["CME_Sector", "State", code]
).reset_index(drop=True)
destination.parent.mkdir(parents=True, exist_ok=True)
detail.to_csv(destination, index=False, encoding="utf-8-sig")

print(f"OUTPUT: {destination}")
print(f"ROWS: {len(detail)}")
print(
    "UNIQUE SECTOR-OCCUPATION-STATE KEYS: "
    f"{len(detail[['CME_Sector', code, 'State']].drop_duplicates())}"
)
print("ROWS BY SECTOR:")
print(detail["CME_Sector"].value_counts().to_dict())
print("IVI MATCH STATUS:")
print(detail["Q2_IVI_Match_Status"].value_counts(dropna=False).to_dict())
print(
    "MOTORING HOLD ROWS: "
    f"{detail['Sector_Share_Use'].str.startswith('HOLD').sum()}"
)
print(
    "ROWS REPEATING AN OCCUPATION ACROSS SECTORS: "
    f"{detail['Same_Occupation_Linked_Sector_Count'].gt(1).sum()}"
)
print(f"FILE SIZE: {destination.stat().st_size:,} bytes")
