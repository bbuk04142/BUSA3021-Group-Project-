from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
code = "ANZSCO_v13_Unit_Group"
links = pd.read_csv(
    external / "outputs/prepared/phase4_3_sector_occupation_link_review.csv",
    dtype={code: str},
)
q2 = pd.read_csv(
    external / "outputs/prepared/phase4_2_q2_occupation_state_ivi.csv",
    dtype={code: str},
)
detail = pd.read_csv(
    external / "outputs/prepared/phase4_4_q1_sector_occupation_state_detail.csv",
    dtype={code: str},
)

key = ["CME_Sector", "State", code]
if len(detail) != 480 or detail.duplicated(key).any():
    raise ValueError("Detail must have 480 unique sector-state-code keys.")
if len(links) != 60 or len(q2) != 312:
    raise ValueError("Input row counts changed.")

source_links = links.merge(
    pd.DataFrame({"State": [
        "NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"
    ]}),
    how="cross",
)
source_links = source_links.sort_values(key).reset_index(drop=True)
output = detail.sort_values(key).reset_index(drop=True)

if not source_links[key].equals(output[key]):
    raise ValueError("Detail keys differ from the expected 60 x 8 grid.")

for column in links.columns:
    if column in ("CME_Sector", code):
        continue
    try:
        pd.testing.assert_series_equal(
            source_links[column],
            output[column],
            check_dtype=False,
            check_names=False,
            check_exact=False,
            rtol=1e-12,
            atol=1e-9,
        )
    except AssertionError as exc:
        raise ValueError(f"Sector-link value differs: {column}") from exc

q2_key = [code, "State"]
q2_columns = [
    "State_Name", "State_In_Shortage", "National_In_Shortage",
    "Jurisdictions_In_Shortage", "Drivers", "Growth_2025_2035",
    "IVI_3Month_Average_2025_08",
    "IVI_3Month_Average_2026_07",
    "IVI_3Month_Average_2026_08",
    "IVI_Match_Status", "Title_Match_Status",
    "Source_File", "Source_Sheet", "Source_Excel_Row",
    "Source_URL", "Join_Interpretation_Note",
]
expected_q2 = source_links[key].merge(
    q2[q2_key + q2_columns],
    on=q2_key,
    how="left",
    validate="many_to_one",
)
expected_q2 = expected_q2.sort_values(key).reset_index(drop=True)

for column in q2_columns:
    output_column = "Q2_" + column
    try:
        pd.testing.assert_series_equal(
            expected_q2[column],
            output[output_column],
            check_dtype=False,
            check_names=False,
            check_exact=False,
            rtol=1e-12,
            atol=1e-9,
        )
    except AssertionError as exc:
        raise ValueError(f"Q2/IVI value differs: {column}") from exc

if output["Q2_IVI_Match_Status"].value_counts().to_dict() != {
    "MATCHED": 472, "NO_IVI_CODE": 8
}:
    raise ValueError("Unexpected IVI coverage.")
if output["Sector_Share_Use"].str.startswith("HOLD").sum() != 160:
    raise ValueError("Unexpected Motoring hold coverage.")

print(f"DETAIL ROWS: {len(output)}")
print(f"UNIQUE KEYS: {len(output[key].drop_duplicates())}")
print(f"SECTOR-LINK COLUMNS VERIFIED: {len(links.columns) - 2}")
print(f"Q2/IVI COLUMNS VERIFIED: {len(q2_columns)}")
print("IVI MATCHED/UNAVAILABLE: 472/8")
print("MOTORING HOLD ROWS: 160")
print("SOURCE VALUE MISMATCHES: 0")
print("ISSUES: 0")
