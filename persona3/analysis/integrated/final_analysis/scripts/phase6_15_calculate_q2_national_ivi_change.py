import hashlib
from decimal import Decimal, localcontext
from pathlib import Path

import pandas as pd

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
source = analysis / "outputs/analysis/phase6_13_q2_occupation_review_actions.csv"
output = analysis / "outputs/analysis/phase6_15_q2_national_evidence_comparison.csv"

before = hashlib.sha256(source.read_bytes()).hexdigest()
df = pd.read_csv(
    source, encoding="utf-8-sig", dtype=str, keep_default_na=False
)
original_columns = list(df.columns)

baseline_col = "National_IVI_3Month_Average_2025_08"
latest_col = "National_IVI_3Month_Average_2026_08"
required = [
    "ANZSCO_v13_Unit_Group", "Occupation_v13",
    baseline_col, latest_col, "National_IVI_Match_Status",
    "National_Growth_2025_2035",
    "Q2_Analyst_Review_Type",
]
missing = sorted(set(required) - set(df.columns))
if missing:
    raise ValueError(f"Missing columns: {missing}")
if len(df) != 39 or df["ANZSCO_v13_Unit_Group"].duplicated().any():
    raise ValueError("Unexpected occupation count or duplicate keys")

added_rows = []
numeric_checks = 0

for row in df.to_dict("records"):
    code = row["ANZSCO_v13_Unit_Group"]
    match_status = row["National_IVI_Match_Status"]
    absolute_text = ""
    fraction_text = ""

    if match_status == "NO_IVI_CODE":
        if row[baseline_col].strip() or row[latest_col].strip():
            raise ValueError(f"Unavailable code has values: {code}")
        status = "NO_IVI_CODE"

    elif match_status == "MATCHED":
        baseline = Decimal(row[baseline_col])
        latest = Decimal(row[latest_col])
        if (
            not baseline.is_finite() or not latest.is_finite()
            or baseline < 0 or latest < 0
        ):
            raise ValueError(f"Invalid national IVI values: {code}")

        with localcontext() as context:
            context.prec = 40
            absolute = latest - baseline
            absolute_text = str(absolute)

            if baseline == 0:
                status = "ZERO_BASELINE_NO_PERCENT_CHANGE"
            else:
                fraction = absolute / baseline
                fraction_text = str(fraction)
                status = "CALCULATED"

                reconstructed = baseline * (1 + fraction)
                if abs(reconstructed - latest) > Decimal("1e-25"):
                    raise ValueError(f"Calculation identity failed: {code}")
                numeric_checks += 1
    else:
        raise ValueError(f"Unknown IVI status: {code} | {match_status}")

    projection = Decimal(row["National_Growth_2025_2035"])
    if not projection.is_finite() or projection < -1:
        raise ValueError(f"Invalid employment projection: {code}")

    added_rows.append({
        "National_IVI_YoY_Absolute_Change_2025_08_to_2026_08": absolute_text,
        "National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08": fraction_text,
        "National_IVI_YoY_Calculation_Status": status,
        "Q2_Time_Horizon_Use_Note": (
            "IVI change compares August 2025 and August 2026 "
            "three-month advertisement moving averages. "
            "Employment projection compares May 2025 and May 2035. "
            "These are different measures and horizons; do not subtract "
            "or combine them into a shortage score. Neither is CME-specific."
        ),
    })

annotations = pd.DataFrame(added_rows)
if set(annotations.columns) & set(original_columns):
    raise ValueError("Added columns already exist")

result = pd.concat([df, annotations], axis=1)
result.to_csv(output, index=False, encoding="utf-8-sig")

reloaded = pd.read_csv(
    output, encoding="utf-8-sig", dtype=str, keep_default_na=False
)
if not reloaded.equals(result):
    raise ValueError("CSV write/read mismatch")
if not reloaded[original_columns].equals(df):
    raise ValueError("Original evidence changed")
if hashlib.sha256(source.read_bytes()).hexdigest() != before:
    raise ValueError("Source file changed")

print(f"OUTPUT: {output}")
print(f"ROWS: {len(result)}")
print(f"UNIQUE OCCUPATIONS: {result['ANZSCO_v13_Unit_Group'].nunique()}")
print(f"ORIGINAL COLUMNS RETAINED: {len(original_columns)}")
print(f"ADDED COLUMNS: {len(annotations.columns)}")
print(f"TOTAL COLUMNS: {len(result.columns)}")
print(
    "NATIONAL IVI CALCULATION STATUS: "
    f"{result['National_IVI_YoY_Calculation_Status'].value_counts().to_dict()}"
)
print(f"CALCULATION IDENTITIES CHECKED: {numeric_checks}")

print("\nSHARED SHORTAGE AND SHARED MONITORING OCCUPATIONS")
review_types = {
    "SHARED_SHORTAGE_INVESTIGATION",
    "SHARED_OCCUPATION_DEMAND_MONITORING",
}
for row in result.to_dict("records"):
    if row["Q2_Analyst_Review_Type"] not in review_types:
        continue
    growth = row["National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08"]
    displayed = f"{Decimal(growth):+.2%}" if growth else "NOT_CALCULATED"
    print(
        f"  {row['ANZSCO_v13_Unit_Group']} | {row['Occupation_v13']} "
        f"| national_IVI_YoY={displayed} "
        f"| employment_projection_2025_2035="
        f"{Decimal(row['National_Growth_2025_2035']):+.2%} "
        f"| review={row['Q2_Analyst_Review_Type']}"
    )

print("\nSOURCE FILES CHANGED: 0")
print("ORIGINAL FIELD AND WRITE/READ CHECKS: PASSED")
print("ISSUES: 0")
print("BOUNDARY: Advertisement change and employment projections are separate evidence.")
print("RECOMMENDATION STATUS: PROVISIONAL_FOR_Q3_SYNTHESIS")
