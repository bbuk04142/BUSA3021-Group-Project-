import hashlib
from pathlib import Path

import pandas as pd

repo = Path(__file__).resolve().parents[5]
delivery = repo / "persona3/analysis/integrated/final_delivery"

paths = {
    "context": delivery / "Persona3_Q1_Sector_State_Context.csv",
    "detail": delivery / "Persona3_Q1_Sector_Occupation_State_Detail.csv",
}

before = {
    label: hashlib.sha256(path.read_bytes()).hexdigest()
    for label, path in paths.items()
}

context = pd.read_csv(
    paths["context"], encoding="utf-8-sig",
    dtype=str, keep_default_na=False
)
detail = pd.read_csv(
    paths["detail"], encoding="utf-8-sig",
    dtype=str, keep_default_na=False
)

context_fields = [
    "CME_Sector", "State", "Mapping_Confidence",
    "Top100_Reporting_Status",
    "Sector_State_CME_Organisation_Count",
    "Q1_Workforce_Evidence_Use",
]
detail_fields = [
    "CME_Sector", "State", "ANZSCO_v13_Unit_Group",
    "Shortage_Interpretation_Status", "Sector_Share_Use",
    "JSA_Source_Division", "IVI_Match_Status",
    "State_Shortage_Interpretation",
]

for label, frame, required in [
    ("context", context, context_fields),
    ("detail", detail, detail_fields),
]:
    missing = sorted(set(required) - set(frame.columns))
    if missing:
        raise ValueError(f"{label}: missing columns {missing}")

issues = []
context_keys = set(zip(context["CME_Sector"], context["State"]))
detail_keys = set(zip(detail["CME_Sector"], detail["State"]))

if context_keys != detail_keys:
    issues.append("Context and detail sector-state sets differ")

print("Q1 COMPARISON INPUTS")
print(f"CONTEXT ROWS: {len(context)}")
print(f"DETAIL ROWS: {len(detail)}")

for sector in sorted(context["CME_Sector"].unique()):
    sector_context = context.loc[context["CME_Sector"].eq(sector)]
    sector_detail = detail.loc[detail["CME_Sector"].eq(sector)]

    # A national interpretation must remain constant across state copies.
    consistency_fields = [
        "Shortage_Interpretation_Status",
        "Sector_Share_Use",
        "JSA_Source_Division",
    ]
    grouped = sector_detail.groupby("ANZSCO_v13_Unit_Group")

    for field in consistency_fields:
        varying = grouped[field].nunique()
        varying = varying[varying.gt(1)]
        if not varying.empty:
            issues.append(
                f"{sector}: {field} differs across state copies "
                f"for {list(varying.index)}"
            )

    occupations = sector_detail.drop_duplicates("ANZSCO_v13_Unit_Group")

    print(f"\nSECTOR: {sector}")
    print(f"STATES: {sector_context['State'].nunique()}")
    print(f"LINKED OCCUPATIONS: {len(occupations)}")
    print(
        "MAPPING CONFIDENCE: "
        f"{sorted(sector_context['Mapping_Confidence'].unique())}"
    )
    print(
        "NATIONAL INTERPRETATION COUNTS, UNIQUE LINKED OCCUPATIONS: "
        f"{occupations['Shortage_Interpretation_Status'].value_counts().to_dict()}"
    )
    print(
        "TOP100 REPORTING, SECTOR-STATE ROWS: "
        f"{sector_context['Top100_Reporting_Status'].value_counts().to_dict()}"
    )
    print(
        "IVI AVAILABILITY, OCCUPATION-STATE ROWS: "
        f"{sector_detail['IVI_Match_Status'].value_counts().to_dict()}"
    )

    for field in ["JSA_Source_Division", "Sector_Share_Use"]:
        print(f"{field}:")
        for value in sorted(occupations[field].unique()):
            print(f"  {value}")

print("\nRECORDED Q1 USE RULES")
for value in sorted(context["Q1_Workforce_Evidence_Use"].unique()):
    print(f"  {value}")

print("\nRECORDED STATE SHORTAGE INTERPRETATIONS")
for value in sorted(detail["State_Shortage_Interpretation"].unique()):
    print(f"  {value}")

print("\nSECTOR-STATE CME ORGANISATION COUNTS")
populated = context["Sector_State_CME_Organisation_Count"].str.strip().ne("").sum()
print(f"POPULATED: {populated} / {len(context)}")
if populated:
    issues.append("Unexpected populated sector-state organisation counts")

print("\nAGGREGATION CHECK")
occupation_state_pairs = detail[
    ["ANZSCO_v13_Unit_Group", "State"]
].drop_duplicates()
print(f"DETAIL ROWS WITH SECTOR LINKS: {len(detail)}")
print(f"UNIQUE OCCUPATION-STATE PAIRS: {len(occupation_state_pairs)}")
print("IVI must not be summed across repeated sector links.")
print("National OSL interpretation must not be counted as independent state ratings.")
print("Linked-occupation counts describe the selected broad-industry lists, not CME employment.")
print("No combined pressure score or sector ranking has been calculated.")

changed = [
    label for label, path in paths.items()
    if hashlib.sha256(path.read_bytes()).hexdigest() != before[label]
]
if changed:
    issues.append(f"Inputs changed: {changed}")

print(f"\nINPUT FILES CHANGED: {len(changed)}")
print(f"ISSUES: {len(issues)}")
for issue in issues:
    print(f"  {issue}")

if issues:
    raise ValueError("Q1 comparison-rule profile failed")

print("Q1 COMPARISON PROFILE: PASSED")
print("NEXT: Define permitted Q1 calculations using the recorded evidence boundaries.")
