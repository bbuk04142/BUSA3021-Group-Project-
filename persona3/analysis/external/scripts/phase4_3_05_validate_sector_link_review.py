from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
workbook = external / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"
review_path = external / "outputs" / "prepared" / "phase4_3_sector_occupation_link_review.csv"
motoring_path = external / "outputs" / "prepared" / "phase4_3_motoring_link_review.csv"

q2 = pd.read_excel(workbook, sheet_name="Q2_Occupations", header=3)
review = pd.read_csv(review_path, dtype={"ANZSCO_v13_Unit_Group": str})
motoring = pd.read_csv(motoring_path, dtype={"ANZSCO_v13_Unit_Group": str})

q2["ANZSCO_v13_Unit_Group"] = (
    q2["ANZSCO_v13_Unit_Group"].astype(str).str.strip()
)
expected = q2.assign(
    CME_Sector=q2["CME_Sectors"].fillna("").astype(str).str.split(";")
).explode("CME_Sector")
expected["CME_Sector"] = expected["CME_Sector"].str.strip()
expected = expected.loc[expected["CME_Sector"].ne("")].copy()

key = ["CME_Sector", "ANZSCO_v13_Unit_Group"]
if len(review) != 60 or review.duplicated(key).any():
    raise ValueError("Review CSV does not contain 60 unique sector-code keys.")
if set(map(tuple, expected[key].to_numpy())) != set(
    map(tuple, review[key].to_numpy())
):
    raise ValueError("Review CSV sector-code keys differ from team Q2.")

comparison = expected[key + [
    "Occupation_v13", "National_In_Shortage", "Jurisdictions_In_Shortage"
]].merge(review[key + [
    "Occupation_v13",
    "Classmate_National_In_Shortage",
    "Classmate_Jurisdictions_In_Shortage",
]], on=key, validate="one_to_one", suffixes=("_team", "_review"))

if not comparison["Occupation_v13_team"].eq(
    comparison["Occupation_v13_review"]
).all():
    raise ValueError("Occupation titles differ from team Q2.")
if not comparison["National_In_Shortage"].eq(
    comparison["Classmate_National_In_Shortage"]
).all():
    raise ValueError("National shortage flags differ from team Q2.")
if not comparison["Jurisdictions_In_Shortage"].eq(
    comparison["Classmate_Jurisdictions_In_Shortage"]
).all():
    raise ValueError("Jurisdiction counts differ from team Q2.")

motoring_review = review.loc[
    review["CME_Sector"].eq("Motoring Services")
]
source_comparison = motoring_review[[
    "ANZSCO_v13_Unit_Group", "JSA_Source_Division", "JSA_Source_URL"
]].merge(
    motoring[[
        "ANZSCO_v13_Unit_Group", "JSA_Source_Division", "JSA_Source_URL"
    ]],
    on="ANZSCO_v13_Unit_Group",
    validate="one_to_one",
    suffixes=("_all", "_motoring"),
)
if len(source_comparison) != 20:
    raise ValueError("Motoring review does not cover 20 codes.")
for field in ("JSA_Source_Division", "JSA_Source_URL"):
    if not source_comparison[f"{field}_all"].eq(
        source_comparison[f"{field}_motoring"]
    ).all():
        raise ValueError(f"Motoring source mismatch: {field}")

if not motoring_review["Sector_Share_Use"].str.startswith("HOLD").all():
    raise ValueError("Motoring share is not held on every row.")
if review["JSA_Source_URL"].isna().any():
    raise ValueError("Missing JSA source URL.")
if not review["Official_Top10_Code_Match"].eq(True).all():
    raise ValueError("Official top-ten code check status is incomplete.")

print(f"TEAM Q2 LINKS COMPARED: {len(expected)}")
print(f"REVIEW LINKS: {len(review)}")
print(f"UNIQUE REVIEW KEYS: {len(review[key].drop_duplicates())}")
print("TEAM Q2 LINK/TITLE/SHORTAGE MISMATCHES: 0")
print("MOTORING SOURCE COMPARISONS: 20")
print("MOTORING SOURCE MISMATCHES: 0")
print(f"MOTORING HOLD ROWS: {len(motoring_review)}")
print(f"ROWS WITH JSA SOURCE URL: {review['JSA_Source_URL'].notna().sum()}")
print("ISSUES: 0")
