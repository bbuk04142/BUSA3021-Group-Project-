from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
team_path = external / "raw_classmate_provided" / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
ivi_path = external / "outputs" / "prepared" / "phase4_1_ivi_occupation_state.csv"
joined_path = external / "outputs" / "prepared" / "phase4_2_q2_occupation_state_ivi.csv"

key = ["ANZSCO_v13_Unit_Group", "State"]
code_dtype = {"ANZSCO_v13_Unit_Group": str}

q2 = pd.read_excel(team_path, sheet_name="Q2 Occupation State", header=3)
ivi = pd.read_csv(ivi_path, dtype=code_dtype)
joined = pd.read_csv(joined_path, dtype=code_dtype)

for frame in (q2, ivi, joined):
    frame["ANZSCO_v13_Unit_Group"] = (
        frame["ANZSCO_v13_Unit_Group"].astype(str).str.strip()
    )
q2["State"] = q2["State"].astype(str).str.strip()
ivi["Region"] = ivi["Region"].astype(str).str.strip()
joined["State"] = joined["State"].astype(str).str.strip()

states = {"NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"}
ivi_states = ivi.loc[ivi["Region"].isin(states)].rename(
    columns={"Region": "State"}
).copy()

for label, frame in (
    ("Team Q2", q2),
    ("IVI states", ivi_states),
    ("Joined CSV", joined),
):
    if len(frame) != 312 or frame.duplicated(key).any():
        raise ValueError(f"{label}: unexpected row count or duplicate key.")

if set(map(tuple, q2[key].to_numpy())) != set(map(tuple, joined[key].to_numpy())):
    raise ValueError("Joined CSV keys differ from the team Q2 keys.")
if set(map(tuple, ivi_states[key].to_numpy())) != set(
    map(tuple, joined[key].to_numpy())
):
    raise ValueError("Joined CSV keys differ from the prepared IVI state keys.")

q2_columns = list(q2.columns)
ivi_columns = [column for column in ivi_states.columns if column not in key]

q2_sorted = q2.sort_values(key).reset_index(drop=True)
ivi_sorted = ivi_states.sort_values(key).reset_index(drop=True)
joined_sorted = joined.sort_values(key).reset_index(drop=True)

for label, source, columns in (
    ("Team Q2", q2_sorted, q2_columns),
    ("Prepared IVI", ivi_sorted, ivi_columns),
):
    for column in columns:
        if column not in joined_sorted:
            raise ValueError(f"{label}: missing output column {column}")
        try:
            pd.testing.assert_series_equal(
                source[column],
                joined_sorted[column],
                check_dtype=False,
                check_names=False,
                check_exact=False,
                rtol=1e-12,
                atol=1e-9,
            )
        except AssertionError as exc:
            raise ValueError(f"{label}: value mismatch in {column}") from exc

status = joined["IVI_Match_Status"].value_counts(dropna=False).to_dict()
if status != {"MATCHED": 304, "NO_IVI_CODE": 8}:
    raise ValueError(f"Unexpected IVI match status: {status}")

ivi_value_columns = [
    "IVI_3Month_Average_2025_08",
    "IVI_3Month_Average_2026_07",
    "IVI_3Month_Average_2026_08",
]
missing = joined.loc[joined["IVI_Match_Status"].eq("NO_IVI_CODE")]
if set(missing["ANZSCO_v13_Unit_Group"]) != {"4518"}:
    raise ValueError("Unexpected occupation without an IVI code.")
if not missing[ivi_value_columns].isna().all().all():
    raise ValueError("Missing IVI occupation has nonempty IVI values.")

review_codes = (
    joined.loc[joined["Join_Interpretation_Note"].notna(),
               "ANZSCO_v13_Unit_Group"]
    .value_counts()
    .to_dict()
)
expected_review = {code: 8 for code in ("2254", "7211", "1311", "4518")}
if review_codes != expected_review:
    raise ValueError(f"Unexpected review-note coverage: {review_codes}")

print(f"JOINED ROWS: {len(joined)}")
print(f"UNIQUE OCCUPATION-STATE KEYS: {len(joined[key].drop_duplicates())}")
print(f"TEAM Q2 COLUMNS COMPARED: {len(q2_columns)}")
print(f"PREPARED IVI COLUMNS COMPARED: {len(ivi_columns)}")
print(f"IVI NUMERIC CELLS COMPARED: {304 * len(ivi_value_columns)}")
print(f"IVI MATCH STATUS: {status}")
print(f"REVIEW NOTE ROWS BY CODE: {review_codes}")
print("VALUE MISMATCHES: 0")
