import hashlib
from pathlib import Path

import pandas as pd

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
source = (
    repo / "persona3/analysis/integrated/final_delivery"
    / "Persona3_Q2_Occupation_Summary.csv"
)
output = analysis / "outputs/analysis/phase6_13_q2_occupation_review_actions.csv"

before = hashlib.sha256(source.read_bytes()).hexdigest()
df = pd.read_csv(
    source, encoding="utf-8-sig", dtype=str, keep_default_na=False
)
original_columns = list(df.columns)

if len(df) != 39 or df["ANZSCO_v13_Unit_Group"].duplicated().any():
    raise ValueError("Unexpected source dimensions or duplicate occupations")

allowed_ratings = {
    "OFFICIAL_SHORTAGE_S",
    "REGIONAL_SHORTAGE_R",
    "OFFICIAL_NO_SHORTAGE_NS",
    "MIXED_MAPPED_RATINGS_HOLD",
    "NO_OFFICIAL_ROW",
    "PARTIAL_OFFICIAL_COVERAGE",
}
if set(df["Shortage_Interpretation_Status"]) - allowed_ratings:
    raise ValueError("Unknown official interpretation")

annotations = []
for row in df.to_dict("records"):
    rating = row["Shortage_Interpretation_Status"]
    count = int(row["Linked_CME_Sector_Count"])
    driver = row["Team_Driver"].strip()
    driver_status = row["Team_Driver_Status"].strip()

    if rating == "MIXED_MAPPED_RATINGS_HOLD":
        review_type = "CLASSIFICATION_HOLD"
        action = (
            "Resolve split classification before making a whole-group "
            "shortage or intervention claim."
        )
    elif rating in {"NO_OFFICIAL_ROW", "PARTIAL_OFFICIAL_COVERAGE"}:
        review_type = "OFFICIAL_COVERAGE_REVIEW"
        action = (
            "Clarify unassessed or missing mapped-code coverage; "
            "do not interpret missing evidence as NS."
        )
    elif rating == "REGIONAL_SHORTAGE_R":
        review_type = "REGIONAL_EMPLOYER_INVESTIGATION"
        action = (
            "Locate relevant regional CME employers and verify occupation "
            "demand and local recruitment difficulties."
        )
    elif rating == "OFFICIAL_SHORTAGE_S" and count > 1:
        review_type = "SHARED_SHORTAGE_INVESTIGATION"
        action = (
            "Investigate shared demand with linked-sector CME employers "
            "before choosing a joint intervention."
        )
    elif rating == "OFFICIAL_SHORTAGE_S":
        review_type = "SHORTAGE_WITH_CME_LINK_CONFIRMATION"
        action = (
            "Confirm actual CME employment and demand for this occupation; "
            "broad-industry presence alone does not establish sector exposure."
        )
    elif count > 1:
        review_type = "SHARED_OCCUPATION_DEMAND_MONITORING"
        action = (
            "Monitor projected demand and employer recruitment experience "
            "across linked sectors; current official interpretation is NS."
        )
    else:
        review_type = "SELECTED_OCCUPATION_MONITORING"
        action = (
            "Retain as selected-industry context and monitor employer evidence; "
            "current official interpretation is NS."
        )

    # Driver interpretation is separate from the official shortage category.
    if driver_status == "AVAILABLE" and driver == "Uncertain":
        driver_use = "CAUSE_UNRESOLVED"
        response = (
            "Diagnose causes with employers; no specific training or retention "
            "response follows from this label."
        )
    elif driver_status == "AVAILABLE" and driver == "Long training gap":
        driver_use = "TRAINING_HYPOTHESIS_REQUIRES_CME_CONFIRMATION"
        response = (
            "Assess qualification lead times, training capacity and employer "
            "demand before proposing a training partnership."
        )
    elif driver_status == "AVAILABLE" and driver == "Retention gap":
        driver_use = "RETENTION_HYPOTHESIS_REQUIRES_CME_CONFIRMATION"
        response = (
            "Investigate turnover and working conditions before proposing "
            "a retention initiative."
        )
    elif driver_status == "NOT APPLICABLE" and not driver:
        driver_use = "NO_APPLICABLE_DRIVER_EVIDENCE"
        response = (
            "No causal intervention is inferred from the retained driver data."
        )
    else:
        raise ValueError(
            f"Unrecognised driver combination: "
            f"{row['ANZSCO_v13_Unit_Group']} | {driver_status} | {driver}"
        )

    if rating == "MIXED_MAPPED_RATINGS_HOLD":
        response = (
            "Classification must be resolved first. " + response
        )
    elif rating in {"NO_OFFICIAL_ROW", "PARTIAL_OFFICIAL_COVERAGE"}:
        response = (
            "Official coverage must be clarified first. " + response
        )

    annotations.append({
        "Q2_Analyst_Review_Type": review_type,
        "Q2_Proposed_Next_Action": action,
        "Q2_Driver_Interpretation": driver_use,
        "Q2_Driver_Response_To_Assess": response,
        "Q2_Recommendation_Status": "PROVISIONAL_FOR_Q3_SYNTHESIS",
        "Q2_Analysis_Use_Note": (
            "Analyst review categories, not official severity rankings. "
            "National growth projections are not current shortages or "
            "CME-specific forecasts. Classification and sector-link "
            "limitations remain applicable."
        ),
    })

annotation_df = pd.DataFrame(annotations)
if set(annotation_df.columns) & set(original_columns):
    raise ValueError("Annotation columns overlap source columns")

result = pd.concat([df, annotation_df], axis=1)
result.to_csv(output, index=False, encoding="utf-8-sig")

reloaded = pd.read_csv(
    output, encoding="utf-8-sig", dtype=str, keep_default_na=False
)
if not reloaded.equals(result):
    raise ValueError("Write/read mismatch")
if not reloaded[original_columns].equals(df):
    raise ValueError("Original evidence fields changed")
if hashlib.sha256(source.read_bytes()).hexdigest() != before:
    raise ValueError("Source file changed")

print(f"OUTPUT: {output}")
print(f"ROWS: {len(result)}")
print(f"UNIQUE OCCUPATIONS: {result['ANZSCO_v13_Unit_Group'].nunique()}")
print(f"ORIGINAL COLUMNS RETAINED: {len(original_columns)}")
print(f"ADDED COLUMNS: {len(annotation_df.columns)}")
print(f"TOTAL COLUMNS: {len(result.columns)}")
print(
    "ANALYST REVIEW TYPES: "
    f"{result['Q2_Analyst_Review_Type'].value_counts().to_dict()}"
)
print(
    "DRIVER INTERPRETATIONS: "
    f"{result['Q2_Driver_Interpretation'].value_counts().to_dict()}"
)
print(f"ORIGINAL SOURCE CELLS VERIFIED: {len(df) * len(original_columns)}")
print("SOURCE FILES CHANGED: 0")
print("WRITE/READ CHECK: PASSED")
print("ISSUES: 0")
print("STATUS: PROVISIONAL_FOR_Q3_SYNTHESIS")
print(
    "BOUNDARY: Action categories are analyst proposals; "
    "intervention feasibility and CME-specific causes are not established."
)
