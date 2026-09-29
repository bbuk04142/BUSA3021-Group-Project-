from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
ivi_path = (
    external / "outputs" / "prepared"
    / "phase4_1_ivi_occupation_state.csv"
)
team_path = (
    external / "raw_classmate_provided"
    / "Persona3_External_Workforce_Evidence.xlsx"
)
key = "ANZSCO_v13_Unit_Group"

ivi = pd.read_csv(
    ivi_path, dtype={key: "string"}, keep_default_na=False
)
q2 = pd.read_excel(
    team_path,
    sheet_name="Q2_Occupations",
    header=3,
    dtype={key: "string"},
)
q2 = q2.loc[q2[key].notna()].copy()
q2[key] = q2[key].str.strip()
ivi[key] = ivi[key].str.strip()

required = [
    key, "Occupation_v13", "CME_Sector_Count",
    "CME_Sectors", "National_In_Shortage",
    "National_Ratings", "Jurisdictions_In_Shortage",
    "Drivers", "Crosswalk_Type", "Crosswalk_Confidence",
]
missing = [name for name in required if name not in q2.columns]
if missing:
    raise ValueError(f"Missing Q2 columns: {missing}")

if q2[key].duplicated().any():
    raise ValueError(
        "Duplicate Q2 codes: "
        + str(q2.loc[q2[key].duplicated(False), key].tolist())
    )
if ivi.duplicated([key, "Region"]).any():
    raise ValueError("Duplicate IVI occupation-region keys")

joined = ivi.merge(
    q2[required],
    on=key,
    how="left",
    validate="many_to_one",
    indicator=True,
    suffixes=("_IVI_CSV", "_Q2"),
)

q2_codes = set(q2[key])
ivi_codes = set(ivi[key])
unmatched_join = joined.loc[joined["_merge"] != "both"]
missing_ivi_codes = sorted(
    set(joined.loc[joined["IVI_Match_Status"] == "NO_IVI_CODE", key])
)

title_changed = joined.loc[
    joined["Occupation_v13_Classmate"]
    != joined["Occupation_v13"]
]
crosswalk_changed = joined.loc[
    (joined["Crosswalk_Type_Classmate"].fillna("").astype(str)
     != joined["Crosswalk_Type"].fillna("").astype(str))
    |
    (joined["Crosswalk_Confidence_Classmate"].fillna("").astype(str)
     != joined["Crosswalk_Confidence"].fillna("").astype(str))
]

print(f"Q2 OCCUPATIONS: {len(q2)}")
print(f"IVI CSV ROWS: {len(ivi)}")
print(f"JOINED ROWS: {len(joined)}")
print(f"JOIN FAILURES: {len(unmatched_join)}")
print(f"CODES ONLY IN Q2: {sorted(q2_codes - ivi_codes)}")
print(f"CODES ONLY IN IVI CSV: {sorted(ivi_codes - q2_codes)}")
print(f"CLASSMATE TITLE DISAGREEMENTS: {len(title_changed)} rows")
print(f"CLASSMATE CROSSWALK DISAGREEMENTS: {len(crosswalk_changed)} rows")
print(f"OFFICIAL IVI CODE ABSENT: {missing_ivi_codes}")

review = q2.loc[
    (q2["Crosswalk_Type"].fillna("").astype(str) != "ONE_TO_ONE")
    | (q2["Crosswalk_Confidence"].fillna("").astype(str) != "HIGH"),
    [key, "Occupation_v13", "Crosswalk_Type", "Crosswalk_Confidence",
     "National_Ratings", "National_In_Shortage"],
]
print(f"Q2 CLASSIFICATION REVIEW CODES: {len(review)}")
for item in review.itertuples(index=False, name=None):
    print("  " + " | ".join(str(value) for value in item))

print("SPECIFIC EXCEPTIONS")
for code in ("1311", "2254", "4518", "7331"):
    match = joined.loc[
        (joined[key] == code) & (joined["Region"] == "AUST")
    ]
    if len(match) != 1:
        print(f"  {code}: expected one national row; found {len(match)}")
        continue
    row = match.iloc[0]
    print(
        f"  {code} | Q2={row['Occupation_v13']} "
        f"| IVI={row['IVI_Occupation_Title']!r} "
        f"| IVI_status={row['IVI_Match_Status']} "
        f"| crosswalk={row['Crosswalk_Type']}/"
        f"{row['Crosswalk_Confidence']} "
        f"| shortage={row['National_In_Shortage']}"
    )
