import hashlib
from pathlib import Path

import pandas as pd

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
source = analysis / "outputs/analysis/phase6_03_occupation_state_ivi_yoy.csv"
output = analysis / "outputs/analysis/phase6_09_ivi_change_level_review.csv"

before = hashlib.sha256(source.read_bytes()).hexdigest()
df = pd.read_csv(
    source, encoding="utf-8-sig", dtype=str, keep_default_na=False
)

statuses = {
    "OFFICIAL_SHORTAGE_S",
    "REGIONAL_SHORTAGE_R",
    "MIXED_MAPPED_RATINGS_HOLD",
}
fields = [
    "ANZSCO_v13_Unit_Group",
    "Occupation_v13",
    "State",
    "State_Name",
    "Shortage_Interpretation_Status",
    "IVI_3Month_Average_2025_08",
    "IVI_3Month_Average_2026_08",
    "IVI_YoY_Absolute_Change_2025_08_to_2026_08",
    "IVI_YoY_Growth_Fraction_2025_08_to_2026_08",
    "IVI_YoY_Calculation_Status",
    "IVI_Source_File",
    "IVI_Source_Sheet",
    "IVI_Source_Excel_Row",
    "IVI_Source_URL",
    "IVI_YoY_Use_Note",
]
missing = sorted(set(fields) - set(df.columns))
if missing:
    raise ValueError(f"Missing columns: {missing}")

review = df.loc[
    df["Shortage_Interpretation_Status"].isin(statuses), fields
].copy().reset_index(drop=True)

keys = ["ANZSCO_v13_Unit_Group", "State"]
if (
    len(review) != 64
    or review["ANZSCO_v13_Unit_Group"].nunique() != 8
    or review.duplicated(keys).any()
):
    raise ValueError("Unexpected review dimensions or keys")

baseline_col = "IVI_3Month_Average_2025_08"
latest_col = "IVI_3Month_Average_2026_08"
absolute_col = "IVI_YoY_Absolute_Change_2025_08_to_2026_08"
growth_col = "IVI_YoY_Growth_Fraction_2025_08_to_2026_08"

numeric = {}
for field in [baseline_col, latest_col, absolute_col, growth_col]:
    numeric[field] = pd.to_numeric(review[field], errors="raise")
    if numeric[field].isna().any():
        raise ValueError(f"Unexpected unavailable selected value: {field}")

if not review["IVI_YoY_Calculation_Status"].eq("CALCULATED").all():
    raise ValueError("Unexpected calculation status in selected review")

review["Within_Occupation_YoY_Position"] = "OTHER_STATE"

print("OCCUPATION-LEVEL CHANGE EXTREMES")
print("Levels are three-month moving averages, not single-month raw counts.")

for code, group in review.groupby("ANZSCO_v13_Unit_Group", sort=True):
    if len(group) != 8 or group["State"].nunique() != 8:
        raise ValueError(f"Incomplete state coverage: {code}")

    rates = numeric[growth_col].loc[group.index]
    minimum = rates.min()
    maximum = rates.max()

    # Include ties within numerical tolerance.
    min_indices = rates.index[(rates - minimum).abs().le(1e-12)]
    max_indices = rates.index[(rates - maximum).abs().le(1e-12)]

    for i in min_indices:
        review.loc[i, "Within_Occupation_YoY_Position"] = "MINIMUM"
    for i in max_indices:
        previous = review.loc[i, "Within_Occupation_YoY_Position"]
        review.loc[i, "Within_Occupation_YoY_Position"] = (
            "MINIMUM_AND_MAXIMUM" if previous == "MINIMUM" else "MAXIMUM"
        )

    print(f"\n{code} | {group['Occupation_v13'].iloc[0]}")
    for label, indices in [("MINIMUM", min_indices), ("MAXIMUM", max_indices)]:
        for i in indices:
            print(
                f"  {label} | {review.loc[i, 'State']} "
                f"| baseline={numeric[baseline_col][i]:.5f} "
                f"| latest={numeric[latest_col][i]:.5f} "
                f"| absolute_change={numeric[absolute_col][i]:+.5f} "
                f"| YoY={numeric[growth_col][i]:+.2%}"
            )

review["Change_Level_Review_Use"] = (
    "Show baseline, latest level and absolute change alongside growth. "
    "Extremes describe advertisement change, not shortage severity. "
    "No small-baseline threshold or priority ranking has been assigned."
)

review.to_csv(output, index=False, encoding="utf-8-sig")
reloaded = pd.read_csv(
    output, encoding="utf-8-sig", dtype=str, keep_default_na=False
)
if not reloaded.equals(review):
    raise ValueError("Review CSV write/read mismatch")

source_lookup = df.set_index(keys, drop=False)
source_cells = 0
for row in reloaded.to_dict("records"):
    key = tuple(row[field] for field in keys)
    original = source_lookup.loc[key]
    for field in fields:
        if row[field] != original[field]:
            raise ValueError(f"Source field changed: {key} | {field}")
        source_cells += 1

if hashlib.sha256(source.read_bytes()).hexdigest() != before:
    raise ValueError("Source changed during review")

print(f"\nOUTPUT: {output}")
print(f"ROWS: {len(review)}")
print(f"UNIQUE OCCUPATION-STATE KEYS: {len(review.drop_duplicates(keys))}")
print(f"SOURCE FIELDS VERIFIED: {source_cells}")
print(
    "EXTREME POSITION COUNTS: "
    f"{review['Within_Occupation_YoY_Position'].value_counts().to_dict()}"
)
print("INPUT FILES CHANGED: 0")
print("ISSUES: 0")
print("CHANGE LEVEL REVIEW: PASSED")
print("BOUNDARY: Review supports interpretation; it does not rank CME workforce pressure.")
