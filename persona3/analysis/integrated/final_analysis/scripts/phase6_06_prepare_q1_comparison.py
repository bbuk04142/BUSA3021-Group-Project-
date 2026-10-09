import hashlib
from pathlib import Path

import pandas as pd

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
context_path = (
    repo / "persona3/analysis/integrated/final_delivery"
    / "Persona3_Q1_Sector_State_Context.csv"
)
detail_path = (
    analysis / "outputs/analysis/phase6_05_q1_detail_with_ivi_yoy.csv"
)
output = analysis / "outputs/analysis/phase6_06_q1_sector_state_comparison.csv"

paths = [context_path, detail_path]
before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in paths
}

def read_csv(path):
    return pd.read_csv(
        path, encoding="utf-8-sig", dtype=str, keep_default_na=False
    )

context = read_csv(context_path)
detail = read_csv(detail_path)
keys = ["CME_Sector", "State"]
occupation = "ANZSCO_v13_Unit_Group"

rating_columns = {
    "OFFICIAL_SHORTAGE_S": "Linked_Occupations_National_S_Count",
    "REGIONAL_SHORTAGE_R": "Linked_Occupations_National_R_Count",
    "OFFICIAL_NO_SHORTAGE_NS": "Linked_Occupations_National_NS_Count",
    "MIXED_MAPPED_RATINGS_HOLD": "Linked_Occupations_Mixed_Ratings_Hold_Count",
    "NO_OFFICIAL_ROW": "Linked_Occupations_No_Official_Row_Count",
    "PARTIAL_OFFICIAL_COVERAGE": "Linked_Occupations_Partial_Coverage_Count",
}
yoy_columns = {
    "CALCULATED": "Linked_Occupations_IVI_YoY_Calculated_Count",
    "ZERO_BASELINE_NO_PERCENT_CHANGE": "Linked_Occupations_IVI_Zero_Baseline_Count",
    "NO_IVI_CODE": "Linked_Occupations_No_IVI_Code_Count",
}

if len(context) != 40 or context.duplicated(keys).any():
    raise ValueError("Invalid context row count or keys")
if len(detail) != 480 or detail.duplicated(keys + [occupation]).any():
    raise ValueError("Invalid detail row count or keys")

unknown_ratings = set(detail["Shortage_Interpretation_Status"]) - set(rating_columns)
unknown_yoy = set(detail["IVI_YoY_Calculation_Status"]) - set(yoy_columns)
if unknown_ratings or unknown_yoy:
    raise ValueError(f"Unknown statuses: {unknown_ratings} | {unknown_yoy}")

# National classifications must be consistent across state copies.
for field in ["Shortage_Interpretation_Status", "Sector_Share_Use"]:
    varying = detail.groupby(["CME_Sector", occupation])[field].nunique()
    if varying.gt(1).any():
        raise ValueError(f"Inconsistent national or sector-use field: {field}")

records = []
for (sector, state), group in detail.groupby(keys, sort=True):
    rating_counts = group["Shortage_Interpretation_Status"].value_counts()
    yoy_counts = group["IVI_YoY_Calculation_Status"].value_counts()

    record = {
        "CME_Sector": sector,
        "State": state,
        "Selected_Linked_Occupation_Count": group[occupation].nunique(),
    }
    for status, column in rating_columns.items():
        record[column] = int(rating_counts.get(status, 0))
    for status, column in yoy_columns.items():
        record[column] = int(yoy_counts.get(status, 0))

    count = record["Selected_Linked_Occupation_Count"]
    if sum(record[column] for column in rating_columns.values()) != count:
        raise ValueError(f"Rating counts do not reconcile: {sector} | {state}")
    if sum(record[column] for column in yoy_columns.values()) != count:
        raise ValueError(f"IVI counts do not reconcile: {sector} | {state}")

    hold = group["Sector_Share_Use"].str.startswith("HOLD:")
    if hold.any() and not hold.all():
        raise ValueError(f"Inconsistent sector hold: {sector} | {state}")

    record["Q1_Comparison_Use_Status"] = (
        "HOLD_COMPOSITE_SECTOR_AGGREGATE"
        if hold.all()
        else "SELECTED_BROAD_INDUSTRY_LINK_CONTEXT_ONLY"
    )
    record["National_Rating_Count_Use"] = (
        "Counts of selected linked occupations by official national interpretation; "
        "repeated across states; not state shortage counts or CME shortage rates."
    )
    record["IVI_Availability_Count_Use"] = (
        "Coverage of selected linked occupations in this state; "
        "not a vacancy total or workforce-pressure score."
    )
    records.append(record)

summary = pd.DataFrame(records)
if set(map(tuple, summary[keys].values)) != set(map(tuple, context[keys].values)):
    raise ValueError("Context and summary key sets differ")

result = context.merge(
    summary, on=keys, how="left", validate="one_to_one", sort=False
)
if len(result) != 40 or not result[list(context.columns)].equals(context):
    raise ValueError("Context values or row order changed")
if result.isna().any().any():
    raise ValueError("Unexpected missing values after join")

result.to_csv(output, index=False, encoding="utf-8-sig")
reloaded = read_csv(output)
if not reloaded[list(context.columns)].equals(context):
    raise ValueError("Original context changed on CSV reload")

added = [column for column in result.columns if column not in context.columns]
for column in added:
    expected = result[column].astype(str).reset_index(drop=True)
    if not reloaded[column].equals(expected):
        raise ValueError(f"Write/read mismatch: {column}")

changed = [
    path.name for path in paths
    if hashlib.sha256(path.read_bytes()).hexdigest() != before[path]
]
if changed:
    raise ValueError(f"Inputs changed: {changed}")

print(f"OUTPUT: {output}")
print(f"ROWS: {len(result)}")
print(f"UNIQUE SECTOR-STATE KEYS: {len(result.drop_duplicates(keys))}")
print(f"ORIGINAL CONTEXT COLUMNS RETAINED: {len(context.columns)}")
print(f"ADDED COLUMNS: {len(added)}")
print(f"TOTAL COLUMNS: {len(result.columns)}")
print(
    "COMPARISON USE STATUS: "
    f"{result['Q1_Comparison_Use_Status'].value_counts().to_dict()}"
)

print("\nNATIONAL RATING COMPOSITION: ONE ROW PER SECTOR")
for sector, group in result.groupby("CME_Sector", sort=True):
    row = group.iloc[0]
    print(
        f"  {sector} | linked={row['Selected_Linked_Occupation_Count']} "
        f"| S={row['Linked_Occupations_National_S_Count']} "
        f"| R={row['Linked_Occupations_National_R_Count']} "
        f"| NS={row['Linked_Occupations_National_NS_Count']} "
        f"| mixed_hold={row['Linked_Occupations_Mixed_Ratings_Hold_Count']} "
        f"| no_row={row['Linked_Occupations_No_Official_Row_Count']} "
        f"| partial={row['Linked_Occupations_Partial_Coverage_Count']}"
    )

print("\nINPUT FILES CHANGED: 0")
print("COUNT RECONCILIATION AND WRITE/READ CHECKS: PASSED")
print("ISSUES: 0")
print(
    "BOUNDARY: Descriptive evidence comparison only. "
    "No sector ranking, CME shortage rate or summed sector IVI was calculated."
)
