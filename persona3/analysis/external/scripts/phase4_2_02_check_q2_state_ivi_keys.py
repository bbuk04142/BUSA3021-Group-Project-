from collections import Counter
from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
team_path = (
    external / "raw_classmate_provided"
    / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
)
ivi_path = (
    external / "outputs" / "prepared"
    / "phase4_1_ivi_occupation_state.csv"
)
sheet_name = "Q2 Occupation State"
key = "ANZSCO_v13_Unit_Group"
states = {"NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"}

preview = pd.read_excel(
    team_path, sheet_name=sheet_name, header=None, nrows=12
)
header_rows = [
    index for index, row in preview.iterrows()
    if key in set(row.dropna().astype(str).str.strip())
    and "State" in set(row.dropna().astype(str).str.strip())
]
if len(header_rows) != 1:
    raise ValueError(f"Q2 header row not uniquely identified: {header_rows}")

header_row = header_rows[0]
q2 = pd.read_excel(
    team_path,
    sheet_name=sheet_name,
    header=header_row,
    dtype={key: "string", "State": "string"},
)
q2 = q2.loc[q2[key].notna() & q2["State"].notna()].copy()
q2[key] = q2[key].str.strip()
q2["State"] = q2["State"].str.strip()

ivi = pd.read_csv(
    ivi_path,
    dtype={key: "string", "Region": "string"},
    keep_default_na=False,
)
ivi = ivi.loc[ivi["Region"].isin(states)].copy()
ivi[key] = ivi[key].str.strip()

if q2.duplicated([key, "State"]).any():
    raise ValueError("Duplicate Q2 occupation-state keys")
if ivi.duplicated([key, "Region"]).any():
    raise ValueError("Duplicate IVI occupation-state keys")

joined = q2.merge(
    ivi,
    left_on=[key, "State"],
    right_on=[key, "Region"],
    how="left",
    validate="one_to_one",
    indicator=True,
    suffixes=("_Q2", "_IVI"),
)
missing_joins = joined.loc[joined["_merge"] != "both"]
missing_values = joined.loc[
    joined["IVI_Match_Status"] == "NO_IVI_CODE"
]
title_differences = joined.loc[
    joined["Title_Match_Status"] == "TITLE_DIFFERENCE"
]

print(f"Q2 HEADER EXCEL ROW: {header_row + 1}")
print(f"Q2 OCCUPATION-STATE ROWS: {len(q2)}")
print(f"Q2 DISTINCT OCCUPATIONS: {q2[key].nunique()}")
print(f"Q2 STATE COUNTS: {dict(sorted(Counter(q2['State']).items()))}")
print(f"IVI STATE ROWS: {len(ivi)}")
print(f"JOINED ROWS: {len(joined)}")
print(f"UNMATCHED JOIN KEYS: {len(missing_joins)}")
for row in missing_joins[[key, "State"]].head(10).itertuples(index=False):
    print(f"  unmatched: {row[0]} | {row[1]}")

print(f"ROWS WITHOUT OFFICIAL IVI CODE: {len(missing_values)}")
print(
    "  codes="
    + str(sorted(missing_values[key].dropna().unique().tolist()))
)
print(f"ROWS WITH IVI TITLE DIFFERENCE: {len(title_differences)}")
print(
    "  codes="
    + str(sorted(title_differences[key].dropna().unique().tolist()))
)
print(
    "NATIONAL IVI ROWS INCLUDED: "
    + str((joined["Region"] == "AUST").sum())
)

print("TRUCK DRIVERS: STATE MATCH EXAMPLES")
truck = joined.loc[
    joined[key] == "7331",
    ["State", "IVI_Match_Status", "IVI_3Month_Average_2026_08"],
]
for row in truck.head(8).itertuples(index=False, name=None):
    print(f"  {row[0]} | {row[1]} | {row[2]}")

if len(q2) != 312 or len(ivi) != 312 or len(joined) != 312:
    raise ValueError("Expected 312 occupation-state rows in each dataset")
