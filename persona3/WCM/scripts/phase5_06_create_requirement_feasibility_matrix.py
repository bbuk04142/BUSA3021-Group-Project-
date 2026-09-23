from pathlib import Path
import pandas as pd

print("=" * 104)
print("WCM PHASE 5 - STEP 06")
print("CREATE PERSONA 3 REQUIREMENT-LEVEL FEASIBILITY MATRIX")
print("=" * 104)

output_dir = Path("persona3/WCM/feasibility_results")
output_dir.mkdir(parents=True, exist_ok=True)

output_path = output_dir / "wcm_persona3_requirement_feasibility.csv"

rows = [
    # -----------------------------------------------------------------
    # Q1
    # -----------------------------------------------------------------
    {
        "question_id": "Q1",
        "requirement": "Australian CME sector",
        "requirement_role": "CORE",
        "wcm_classification": "PARTIAL",
        "wcm_evidence": (
            "economic_activity and economic_activity_standardised; "
            "three Australian Top 300 organisations span Agriculture "
            "and food industries, Insurance, and Wholesale and retail trade"
        ),
        "limitation": (
            "Only three Australian organisations are represented and "
            "WCM economic-activity categories are not a complete "
            "Australian CME population or ANZSIC classification."
        ),
        "external_data_needed": (
            "Australian CME sector population/distribution and "
            "sector mapping suitable for Australian workforce data"
        ),
    },
    {
        "question_id": "Q1",
        "requirement": "Australian state/territory",
        "requirement_role": "CORE",
        "wcm_classification": "MISSING",
        "wcm_evidence": (
            "WCM provides region, country and country_standardised only."
        ),
        "limitation": (
            "No Australian state or territory field is present."
        ),
        "external_data_needed": (
            "Australian CME state/territory location data"
        ),
    },
    {
        "question_id": "Q1",
        "requirement": "Occupation shortages",
        "requirement_role": "CORE",
        "wcm_classification": "MISSING",
        "wcm_evidence": (
            "No occupation or occupation-shortage field is present."
        ),
        "limitation": (
            "WCM cannot identify current occupation shortages."
        ),
        "external_data_needed": (
            "Occupation codes/names and current shortage status or severity"
        ),
    },
    {
        "question_id": "Q1",
        "requirement": "Projected employment growth",
        "requirement_role": "CORE",
        "wcm_classification": "MISSING",
        "wcm_evidence": (
            "No employment-growth projection, workforce-demand "
            "projection or forecast field is present."
        ),
        "limitation": (
            "WCM cannot measure future workforce demand."
        ),
        "external_data_needed": (
            "Employment projections or projected workforce demand"
        ),
    },
    {
        "question_id": "Q1",
        "requirement": "Number of CMEs operating in each sector",
        "requirement_role": "CORE",
        "wcm_classification": "NOT COMPARABLE",
        "wcm_evidence": (
            "Organisation identity is available; three Australian "
            "organisations occur in the global Top 300 turnover ranking."
        ),
        "limitation": (
            "Global Top 300 organisation counts cannot represent the "
            "number of Australian CMEs operating in each sector."
        ),
        "external_data_needed": (
            "Australian CME population and organisation counts by sector"
        ),
    },
    {
        "question_id": "Q1",
        "requirement": "Economic significance of CMEs",
        "requirement_role": "CORE",
        "wcm_classification": "PARTIAL",
        "wcm_evidence": (
            "turnover_2023_usd_bn and turnover_gdp_per_capita_2023 "
            "are available for three Australian ranked organisations."
        ),
        "limitation": (
            "The three Australian Top 300 organisations do not provide "
            "comprehensive economic significance for the Australian "
            "CME population. Turnover/GDP-per-capita is a contextual "
            "ratio, not national GDP contribution."
        ),
        "external_data_needed": (
            "More comprehensive Australian CME economic-significance data"
        ),
    },

    # -----------------------------------------------------------------
    # Q2
    # -----------------------------------------------------------------
    {
        "question_id": "Q2",
        "requirement": "Occupation identity",
        "requirement_role": "CORE",
        "wcm_classification": "MISSING",
        "wcm_evidence": (
            "No occupation name, occupation code or ANZSCO field is present."
        ),
        "limitation": (
            "Occupations cannot be identified from WCM."
        ),
        "external_data_needed": (
            "Occupation names and/or occupation codes"
        ),
    },
    {
        "question_id": "Q2",
        "requirement": "CME sector / economic activity",
        "requirement_role": "CONTEXT",
        "wcm_classification": "PARTIAL",
        "wcm_evidence": (
            "economic_activity and economic_activity_standardised "
            "provide broad WCM activity categories."
        ),
        "limitation": (
            "WCM activity categories are not directly linked to "
            "occupation-level Australian workforce data."
        ),
        "external_data_needed": (
            "Occupation-to-industry/sector linkage and mapping"
        ),
    },
    {
        "question_id": "Q2",
        "requirement": "Occupation shortage / workforce risk",
        "requirement_role": "CORE",
        "wcm_classification": "MISSING",
        "wcm_evidence": (
            "No occupation-shortage status, severity or workforce-risk "
            "measure is present."
        ),
        "limitation": (
            "WCM cannot determine which occupations are in shortage."
        ),
        "external_data_needed": (
            "Occupation shortage status and/or shortage severity"
        ),
    },
    {
        "question_id": "Q2",
        "requirement": "Cross-sector occurrence of occupation risk",
        "requirement_role": "CORE",
        "wcm_classification": "MISSING",
        "wcm_evidence": (
            "Sector/activity information exists, but occupation and "
            "occupation-shortage fields do not."
        ),
        "limitation": (
            "The same occupation cannot be traced across multiple "
            "CME sectors using WCM alone."
        ),
        "external_data_needed": (
            "Occupation-to-sector linkage combined with shortage evidence"
        ),
    },
    {
        "question_id": "Q2",
        "requirement": "Training gap",
        "requirement_role": "CORE",
        "wcm_classification": "MISSING",
        "wcm_evidence": (
            "No training-gap or shortage-driver field is present."
        ),
        "limitation": (
            "Training cannot be assessed as a shortage driver."
        ),
        "external_data_needed": (
            "Training-gap shortage-driver evidence"
        ),
    },
    {
        "question_id": "Q2",
        "requirement": "Suitability gap",
        "requirement_role": "CORE",
        "wcm_classification": "MISSING",
        "wcm_evidence": (
            "No suitability-gap or shortage-driver field is present."
        ),
        "limitation": (
            "Suitability cannot be assessed as a shortage driver."
        ),
        "external_data_needed": (
            "Suitability-gap shortage-driver evidence"
        ),
    },
    {
        "question_id": "Q2",
        "requirement": "Employee-retention gap",
        "requirement_role": "CORE",
        "wcm_classification": "MISSING",
        "wcm_evidence": (
            "Employee-count metadata exists for 154 organisations, "
            "but no retention, attrition or employee-turnover-rate "
            "measure is present."
        ),
        "limitation": (
            "Employee counts cannot be interpreted as employee-retention "
            "evidence."
        ),
        "external_data_needed": (
            "Employee-retention shortage-driver evidence"
        ),
    },

    # -----------------------------------------------------------------
    # Q3
    # -----------------------------------------------------------------
    {
        "question_id": "Q3",
        "requirement": "Shortage severity",
        "requirement_role": "CORE",
        "wcm_classification": "MISSING",
        "wcm_evidence": (
            "No workforce-shortage status or severity measure is present."
        ),
        "limitation": (
            "WCM cannot measure shortage severity."
        ),
        "external_data_needed": (
            "Workforce or occupation shortage severity"
        ),
    },
    {
        "question_id": "Q3",
        "requirement": "Geographic overlap",
        "requirement_role": "CORE",
        "wcm_classification": "PARTIAL",
        "wcm_evidence": (
            "WCM provides region, country and country_standardised."
        ),
        "limitation": (
            "No Australian state or territory field is present, so "
            "subnational geographic overlap cannot be established."
        ),
        "external_data_needed": (
            "Australian state/territory or other suitable "
            "subnational geography"
        ),
    },
    {
        "question_id": "Q3",
        "requirement": "Projected workforce demand",
        "requirement_role": "CORE",
        "wcm_classification": "MISSING",
        "wcm_evidence": (
            "No workforce-demand projection, employment forecast "
            "or projected-growth field is present."
        ),
        "limitation": (
            "Future workforce demand cannot be estimated from WCM."
        ),
        "external_data_needed": (
            "Projected workforce demand or employment growth"
        ),
    },
    {
        "question_id": "Q3",
        "requirement": "Number of potentially affected organisations",
        "requirement_role": "CORE",
        "wcm_classification": "NOT COMPARABLE",
        "wcm_evidence": (
            "Organisation identity exists and three Australian "
            "organisations appear in the global Top 300."
        ),
        "limitation": (
            "The global Top 300 cannot represent the Australian CME "
            "population or the number of organisations potentially "
            "affected by a workforce issue."
        ),
        "external_data_needed": (
            "Australian CME population/organisation coverage linked "
            "to relevant sectors or locations"
        ),
    },
    {
        "question_id": "Q3",
        "requirement": "Cross-CME sector context",
        "requirement_role": "CONTEXT",
        "wcm_classification": "PARTIAL",
        "wcm_evidence": (
            "Organisation identity and broad economic activity are available."
        ),
        "limitation": (
            "WCM lacks the workforce variables required to determine "
            "which organisations share the same workforce pressure."
        ),
        "external_data_needed": (
            "Linkage between workforce pressure and affected "
            "CME sectors/organisations"
        ),
    },
]

df = pd.DataFrame(rows)

# ---------------------------------------------------------------------
# Validate matrix before writing
# ---------------------------------------------------------------------

print("\n[1] PRE-WRITE VALIDATION")

expected_counts = {
    "Q1": 6,
    "Q2": 7,
    "Q3": 5,
}

actual_counts = df["question_id"].value_counts().to_dict()

print(f"Rows: {len(df)}")
print(f"Columns: {len(df.columns)}")
print(f"Question counts: {actual_counts}")

assert len(df) == 18
assert actual_counts == expected_counts

allowed_classifications = {
    "AVAILABLE",
    "PARTIAL",
    "MISSING",
    "NOT COMPARABLE",
    "DEFINITION MISMATCH",
}

assert set(df["wcm_classification"]).issubset(
    allowed_classifications
)

assert df.isna().sum().sum() == 0

print("Expected row counts: PASS")
print("Classification domain: PASS")
print("Missing cells: PASS")

# ---------------------------------------------------------------------
# Write CSV
# ---------------------------------------------------------------------

df.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig",
)

print("\n[2] FILE WRITTEN")
print(output_path)

# ---------------------------------------------------------------------
# Reload and verify
# ---------------------------------------------------------------------

reloaded = pd.read_csv(
    output_path,
    dtype=str,
    encoding="utf-8-sig",
)

print("\n[3] RELOAD QA")

print(f"Reloaded rows: {len(reloaded)}")
print(f"Reloaded columns: {len(reloaded.columns)}")

assert reloaded.shape == df.shape
assert reloaded.equals(df.astype(str))

print("Shape preserved: PASS")
print("Content preserved: PASS")

print("\n[4] CLASSIFICATION SUMMARY")

summary = (
    reloaded
    .groupby(
        ["question_id", "wcm_classification"]
    )
    .size()
    .reset_index(name="requirement_count")
)

print(summary.to_string(index=False))

print("\n[5] IMPORTANT SCOPE CHECKS")

q3_requirements = set(
    reloaded.loc[
        reloaded["question_id"].eq("Q3"),
        "requirement"
    ]
)

assert "Economic significance of CMEs" not in q3_requirements

print("Q3 economic-significance contamination: NONE — PASS")

retention_row = reloaded[
    reloaded["requirement"].eq("Employee-retention gap")
].iloc[0]

assert retention_row["wcm_classification"] == "MISSING"

print("Employee count not treated as retention evidence: PASS")

print("\n" + "=" * 104)
print("STEP 06 FEASIBILITY MATRIX CREATION COMPLETE")
print("=" * 104)

print("\nOutput:")
print(f"- {output_path}")

print("\nData protection:")
print("- Raw WCM datasets were not modified.")
print("- Cleaned WCM datasets were not modified.")
print("- No external data was inserted.")
print("- Matrix contains only the WCM feasibility findings validated in Steps 01-05.")
