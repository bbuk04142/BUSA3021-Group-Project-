from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
team_path = external / "raw_classmate_provided" / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
ivi_path = external / "outputs" / "prepared" / "phase4_1_ivi_occupation_state.csv"
destination = external / "outputs" / "prepared" / "phase4_2_q2_occupation_state_ivi.csv"

q2 = pd.read_excel(team_path, sheet_name="Q2 Occupation State", header=3)
ivi = pd.read_csv(ivi_path, dtype={"ANZSCO_v13_Unit_Group": str})

q2["ANZSCO_v13_Unit_Group"] = q2["ANZSCO_v13_Unit_Group"].astype(str).str.strip()
q2["State"] = q2["State"].astype(str).str.strip()
ivi["ANZSCO_v13_Unit_Group"] = ivi["ANZSCO_v13_Unit_Group"].astype(str).str.strip()
ivi["Region"] = ivi["Region"].astype(str).str.strip()

states = {"NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"}
if len(q2) != 312 or set(q2["State"]) != states:
    raise ValueError("Unexpected Q2 occupation-state coverage.")
if q2.duplicated(["ANZSCO_v13_Unit_Group", "State"]).any():
    raise ValueError("Duplicate Q2 occupation-state keys.")

ivi_states = ivi.loc[ivi["Region"].isin(states)].copy()
if len(ivi_states) != 312:
    raise ValueError(f"Unexpected IVI state rows: {len(ivi_states)}")
if ivi_states.duplicated(["ANZSCO_v13_Unit_Group", "Region"]).any():
    raise ValueError("Duplicate IVI occupation-region keys.")

joined = q2.merge(
    ivi_states,
    left_on=["ANZSCO_v13_Unit_Group", "State"],
    right_on=["ANZSCO_v13_Unit_Group", "Region"],
    how="left",
    validate="one_to_one",
    indicator=True,
)

if len(joined) != len(q2) or not joined["_merge"].eq("both").all():
    raise ValueError("Q2-to-IVI join did not preserve all 312 rows.")

joined = joined.drop(columns=["Region", "_merge"])

def review_note(row):
    code = row["ANZSCO_v13_Unit_Group"]
    notes = []
    if code == "2254":
        notes.append(
            "Mixed ANZSCO correspondence: official 2254 is NS while mapped 2341 is S; "
            "the classmate shortage flag must not be attributed to all of 2254."
        )
    if code == "7211":
        notes.append(
            "Official national rating is R (regional shortage); do not relabel it as S."
        )
    if row["IVI_Match_Status"] == "NO_IVI_CODE":
        notes.append("No matching official IVI occupation code; IVI values remain missing.")
    if row["Title_Match_Status"] == "TITLE_DIFFERENCE":
        notes.append("Occupation titles differ between the classmate file and IVI; code matched.")
    return " ".join(notes)

joined["Join_Interpretation_Note"] = joined.apply(review_note, axis=1)

destination.parent.mkdir(parents=True, exist_ok=True)
joined.to_csv(destination, index=False, encoding="utf-8-sig")

print(f"OUTPUT: {destination}")
print(f"ROWS: {len(joined)}")
print(f"DISTINCT OCCUPATIONS: {joined['ANZSCO_v13_Unit_Group'].nunique()}")
print(f"STATES: {joined['State'].nunique()}")
print("IVI MATCH STATUS:")
print(joined["IVI_Match_Status"].value_counts(dropna=False).to_dict())
print("REVIEW NOTE ROWS:")
print(joined.loc[joined["Join_Interpretation_Note"].ne(""),
                 "ANZSCO_v13_Unit_Group"].value_counts().to_dict())
print(f"FILE SIZE: {destination.stat().st_size:,} bytes")
