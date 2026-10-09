import hashlib
from pathlib import Path

import pandas as pd

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
q3_path = (
    repo / "persona3/analysis/integrated/final_delivery"
    / "Persona3_Q3_Candidate_State_Evidence.csv"
)
q2_path = (
    analysis / "outputs/analysis/phase6_15_q2_national_evidence_comparison.csv"
)

paths = [q3_path, q2_path]
before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in paths
}

def read_csv(path):
    return pd.read_csv(
        path, encoding="utf-8-sig", dtype=str, keep_default_na=False
    )

q3 = read_csv(q3_path)
q2 = read_csv(q2_path)

code_col = "ANZSCO_v13_Unit_Group"
keys = [code_col, "State"]

q3_required = keys + [
    "Occupation_v13", "Team_Candidate_Tier",
    "Shortage_Interpretation_Status",
    "Linked_CME_Sector_Count", "Linked_CME_Sectors",
    "Actual_Affected_CME_Organisation_Count",
    "National_Candidate_Sector_Organisation_Context",
    "Top100_Reporting_Status",
]
q2_required = [
    code_col, "Occupation_v13", "Shortage_Interpretation_Status",
    "Linked_CME_Sector_Count", "Linked_CME_Sectors",
    "Q2_Analyst_Review_Type", "Q2_Driver_Interpretation",
    "National_Growth_2025_2035",
    "National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08",
]

for label, frame, required in [
    ("Q3", q3, q3_required), ("Q2", q2, q2_required)
]:
    missing = sorted(set(required) - set(frame.columns))
    if missing:
        raise ValueError(f"{label}: missing columns {missing}")

if len(q3) != 88 or q3.duplicated(keys).any():
    raise ValueError("Unexpected Q3 row count or duplicate keys")
if len(q2) != 39 or q2[code_col].duplicated().any():
    raise ValueError("Unexpected Q2 row count or duplicate codes")

expected_states = {"NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"}
for code, group in q3.groupby(code_col):
    if len(group) != 8 or set(group["State"]) != expected_states:
        raise ValueError(f"Incomplete Q3 state coverage: {code}")

shared_fields = [
    "Occupation_v13", "Shortage_Interpretation_Status",
    "Linked_CME_Sector_Count", "Linked_CME_Sectors",
]
joined = q3.merge(
    q2[[code_col] + shared_fields + [
        "Q2_Analyst_Review_Type", "Q2_Driver_Interpretation"
    ]],
    on=code_col, how="left", validate="many_to_one",
    suffixes=("_q3", "_q2"), indicator=True,
)
if not joined["_merge"].eq("both").all():
    raise ValueError("Q3 candidate absent from Q2")

field_checks = 0
for field in shared_fields:
    if not joined[f"{field}_q3"].eq(joined[f"{field}_q2"]).all():
        raise ValueError(f"Q3/Q2 evidence differs: {field}")
    field_checks += len(joined)

if q3["Actual_Affected_CME_Organisation_Count"].str.strip().ne("").any():
    raise ValueError("Unexpected populated affected-organisation counts")

print(f"Q3 OCCUPATION-STATE ROWS: {len(q3)}")
print(f"Q3 DISTINCT OCCUPATIONS: {q3[code_col].nunique()}")
print(f"Q3/Q2 SHARED FIELDS COMPARED: {field_checks}")
print(
    "TEAM CANDIDATE TIERS, STATE ROWS: "
    f"{q3['Team_Candidate_Tier'].value_counts().to_dict()}"
)
print(
    "Q2 REVIEW TYPES FOR Q3, STATE ROWS: "
    f"{joined['Q2_Analyst_Review_Type'].value_counts().to_dict()}"
)
print(
    "TOP100 REPORTING COVERAGE, STATE ROWS: "
    f"{q3['Top100_Reporting_Status'].value_counts().to_dict()}"
)

print("\nQ3 CANDIDATES: ONE RECORD PER OCCUPATION")
for code, group in joined.groupby(code_col, sort=True):
    constant_fields = [
        "Team_Candidate_Tier",
        "Q2_Analyst_Review_Type",
        "Q2_Driver_Interpretation",
        "National_Candidate_Sector_Organisation_Context",
    ]
    if any(group[field].nunique() != 1 for field in constant_fields):
        raise ValueError(f"Inconsistent candidate context: {code}")
    row = group.iloc[0]
    print(
        f"  {code} | {row['Occupation_v13_q3']} "
        f"| team_tier={row['Team_Candidate_Tier']} "
        f"| analyst_review={row['Q2_Analyst_Review_Type']} "
        f"| driver_use={row['Q2_Driver_Interpretation']} "
        f"| national_sector_org_context="
        f"{row['National_Candidate_Sector_Organisation_Context']}"
    )

q3_codes = set(q3[code_col])
additional_types = {
    "SHORTAGE_WITH_CME_LINK_CONFIRMATION",
    "REGIONAL_EMPLOYER_INVESTIGATION",
    "CLASSIFICATION_HOLD",
}
additional = q2.loc[
    ~q2[code_col].isin(q3_codes)
    & q2["Q2_Analyst_Review_Type"].isin(additional_types)
]

print("\nADDITIONAL Q2 REVIEW OCCUPATIONS OUTSIDE THE TEAM Q3 SHORTLIST")
for row in additional.to_dict("records"):
    print(
        f"  {row[code_col]} | {row['Occupation_v13']} "
        f"| review={row['Q2_Analyst_Review_Type']} "
        f"| driver_use={row['Q2_Driver_Interpretation']}"
    )

changed = [
    path.name for path in paths
    if hashlib.sha256(path.read_bytes()).hexdigest() != before[path]
]
if changed:
    raise ValueError(f"Input files changed: {changed}")

print(f"\nADDITIONAL REVIEW OCCUPATIONS: {len(additional)}")
print("ACTUAL AFFECTED ORGANISATION COUNTS PRESENT: 0")
print("INPUT FILES CHANGED: 0")
print("ISSUES: 0")
print("Q3 EVIDENCE PROFILE: PASSED")
print(
    "BOUNDARY: Team tiers are retained proposals. National sector totals "
    "are context, not affected organisations or state-specific employer reach."
)
print(
    "NEXT: Build explicit recommendation actions, supporting evidence, "
    "implementation conditions and proposed success measures."
)
