from pathlib import Path
import pandas as pd

BASE = Path("persona3/NME")
FEASIBILITY_DIR = BASE / "feasibility"
OUT = FEASIBILITY_DIR / "03_nme_granularity_audit.csv"

FEASIBILITY_DIR.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------
# Final manually reviewed R01-R21 audit decisions
#
# These classifications are based on the completed evidence inspections
# in Step 3B. This script consolidates those reviewed findings; it does
# not automatically infer new feasibility classifications.
# ---------------------------------------------------------------------

rows = [
    {
        "Requirement_ID": "R01",
        "Requirement": "CME Industry / Sector",
        "Requirement_Group": "CME Context",
        "Final_Status": "FULL",
        "Available_Evidence": (
            "Industry/Sector fields occur across 8 structured NME datasets. "
            "Industry information exists at industry, State x industry, "
            "and organisation x industry levels."
        ),
        "Granularity_Result": (
            "Industry; State x Industry; Organisation x State x Industry"
        ),
        "Limitation": (
            "Industry labels are not fully harmonised across datasets; "
            "classification variation is handled separately under R21."
        ),
        "Rationale": (
            "The Industry/Sector dimension is directly available at multiple "
            "analytically useful granularities."
        ),
        "Evidence_Files": (
            "03b_r01_industry_sector_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R02",
        "Requirement": "State / Territory",
        "Requirement_Group": "CME Context",
        "Final_Status": "FULL",
        "Available_Evidence": (
            "State/Territory appears across 11 structured datasets and all "
            "8 Australian States/Territories are represented overall."
        ),
        "Granularity_Result": (
            "State; Organisation x State; State x Industry"
        ),
        "Limitation": (
            "Some scope-specific tables omit particular States/Territories, "
            "but complete national geographic coverage exists across the "
            "structured NME data."
        ),
        "Rationale": (
            "The geographic dimension is directly available with complete "
            "8/8 Australian State/Territory coverage."
        ),
        "Evidence_Files": (
            "03c_r02_state_territory_evidence.csv | "
            "03c_r02_state_territory_coverage.csv"
        ),
    },
    {
        "Requirement_ID": "R03",
        "Requirement": "CME Organisation Count",
        "Requirement_Group": "CME Context",
        "Final_Status": "FULL",
        "Available_Evidence": (
            "Direct organisation-count measures exist by State and Industry, "
            "including Total_CME_Count, Total_Organisations, "
            "Organisation_Count and Top100_Count."
        ),
        "Granularity_Result": (
            "State; selected Industry; Top 100 Industry; Top 100 State"
        ),
        "Limitation": (
            "Total-CME and Top-100 counts represent different scopes. "
            "A complete total-CME State x Industry count matrix is not "
            "directly available."
        ),
        "Rationale": (
            "Direct organisation-count measures are available at the main "
            "State and Industry levels required for CME scale context."
        ),
        "Evidence_Files": (
            "03d_r03_organisation_count_direct_evidence.csv | "
            "03d_r03_organisation_count_derived_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R04",
        "Requirement": "Turnover / Revenue",
        "Requirement_Group": "CME Context",
        "Final_Status": "FULL",
        "Available_Evidence": (
            "Direct turnover/revenue measures exist across organisation, "
            "State and Industry datasets, including total-CME and Top-100 "
            "measures."
        ),
        "Granularity_Result": (
            "Organisation; State; Industry; State x Industry"
        ),
        "Limitation": (
            "Total-CME, Top-100 and superannuation measures have different "
            "population scopes. State x Industry turnover is scope-limited."
        ),
        "Rationale": (
            "Turnover/revenue is directly available at multiple useful "
            "CME scale granularities."
        ),
        "Evidence_Files": (
            "03e_r04_turnover_revenue_evidence.csv | "
            "03e_r04_turnover_revenue_coverage.csv"
        ),
    },
    {
        "Requirement_ID": "R05",
        "Requirement": "Assets",
        "Requirement_Group": "CME Context",
        "Final_Status": "FULL",
        "Available_Evidence": (
            "Direct asset measures exist at organisation, State and Industry "
            "levels across total-CME, Top-100 and superannuation datasets."
        ),
        "Granularity_Result": (
            "Organisation; State; Industry"
        ),
        "Limitation": (
            "Asset measures have different scopes across total-CME, Top-100 "
            "and superannuation datasets and must not be treated as one "
            "population."
        ),
        "Rationale": (
            "Assets are directly available at multiple useful granularities "
            "for assessing CME scale."
        ),
        "Evidence_Files": (
            "03f_r05_assets_evidence.csv | "
            "03f_r05_assets_coverage.csv"
        ),
    },
    {
        "Requirement_ID": "R06",
        "Requirement": "Membership",
        "Requirement_Group": "CME Context",
        "Final_Status": "FULL",
        "Available_Evidence": (
            "Membership measures exist at national, State, Industry and "
            "organisation levels, including combined membership, SME members "
            "and organisation-level members."
        ),
        "Granularity_Result": (
            "National; State; Industry; Organisation"
        ),
        "Limitation": (
            "Combined membership, SME/business membership and superannuation "
            "membership have different meanings. A complete aggregated "
            "State x Industry membership matrix is not available."
        ),
        "Rationale": (
            "Membership is directly available across several useful CME "
            "coverage levels, with semantic scope requiring careful handling."
        ),
        "Evidence_Files": (
            "03g_r06_membership_evidence.csv | "
            "03g_r06_membership_coverage.csv"
        ),
    },
    {
        "Requirement_ID": "R07",
        "Requirement": "CME Employment",
        "Requirement_Group": "CME Context",
        "Final_Status": "FULL",
        "Available_Evidence": (
            "Direct CME employment is available nationally, by State and "
            "for five industry snapshots. Five-year national/Top-100 "
            "employment context is also available."
        ),
        "Granularity_Result": (
            "National; State; selected Industry; historical national series"
        ),
        "Limitation": (
            "No State x Industry or organisation-level employment is "
            "available. State employment sums differ from the reported "
            "national direct-employment total by 40, and the five-year trend "
            "is affected by changing reporting participation."
        ),
        "Rationale": (
            "Direct CME employment exists at national, geographic and "
            "selected industry levels, sufficient for CME employment context."
        ),
        "Evidence_Files": (
            "03h_r07_cme_employment_evidence.csv | "
            "03h_r07_cme_employment_coverage.csv"
        ),
    },
    {
        "Requirement_ID": "R08",
        "Requirement": "Occupation",
        "Requirement_Group": "Workforce Structure",
        "Final_Status": "MISSING",
        "Available_Evidence": (
            "No general occupation or ANZSCO field was identified across "
            "the 22 structured NME datasets."
        ),
        "Granularity_Result": "No occupation granularity available",
        "Limitation": (
            "Leadership roles such as Directors, Chairs and CEOs are not a "
            "general workforce occupation dimension."
        ),
        "Rationale": (
            "The occupation dimension required for Persona 3 workforce "
            "analysis is absent and cannot be derived from NME alone."
        ),
        "Evidence_Files": (
            "03i_r08_occupation_search_audit.csv | "
            "03i_r08_occupation_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R09",
        "Requirement": "Occupation x Industry Employment",
        "Requirement_Group": "Workforce Structure",
        "Final_Status": "MISSING",
        "Available_Evidence": (
            "Industry-level employment exists, but no dataset contains an "
            "occupation dimension or Occupation x Industry employment."
        ),
        "Granularity_Result": (
            "Industry employment available; Occupation x Industry absent"
        ),
        "Limitation": (
            "Industry employment totals cannot be allocated to occupations "
            "without external occupation data or unsupported assumptions."
        ),
        "Rationale": (
            "The occupation key is absent, so Occupation x Industry "
            "employment cannot be directly obtained or derived."
        ),
        "Evidence_Files": (
            "03j_r09_occupation_industry_employment_audit.csv | "
            "03j_r09_occupation_industry_employment_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R10",
        "Requirement": "Occupation x Geography",
        "Requirement_Group": "Workforce Structure",
        "Final_Status": "MISSING",
        "Available_Evidence": (
            "Geographic State/Territory information is widely available, "
            "but no occupation dimension exists."
        ),
        "Granularity_Result": (
            "State/Territory available; Occupation x Geography absent"
        ),
        "Limitation": (
            "Complete 8/8 geographic coverage cannot compensate for the "
            "absence of an occupation identifier."
        ),
        "Rationale": (
            "Occupation-specific geographic analysis cannot be produced "
            "from NME alone."
        ),
        "Evidence_Files": (
            "03k_r10_occupation_geography_audit.csv | "
            "03k_r10_occupation_geography_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R11",
        "Requirement": "Shortage Status",
        "Requirement_Group": "Workforce Pressure",
        "Final_Status": "MISSING",
        "Available_Evidence": (
            "No shortage-status or equivalent workforce-pressure field was "
            "identified across the 22 datasets."
        ),
        "Granularity_Result": "No shortage-status granularity available",
        "Limitation": (
            "Generic data-quality issue/challenge fields are not labour "
            "shortage indicators."
        ),
        "Rationale": (
            "NME does not directly measure whether occupations or workforce "
            "segments are in shortage."
        ),
        "Evidence_Files": (
            "03l_r11_shortage_status_audit.csv | "
            "03l_r11_shortage_status_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R12",
        "Requirement": "Shortage Severity",
        "Requirement_Group": "Workforce Pressure",
        "Final_Status": "MISSING",
        "Available_Evidence": (
            "No shortage-severity field or shortage-related measure was "
            "identified."
        ),
        "Granularity_Result": "No shortage-severity granularity available",
        "Limitation": (
            "Existing ranks, scores or financial measures are unrelated to "
            "labour shortage severity."
        ),
        "Rationale": (
            "NME cannot quantify or rank workforce shortage severity."
        ),
        "Evidence_Files": (
            "03m_r12_shortage_severity_audit.csv | "
            "03m_r12_shortage_severity_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R13",
        "Requirement": "Projected Workforce Demand",
        "Requirement_Group": "Workforce Pressure",
        "Final_Status": "MISSING",
        "Available_Evidence": (
            "No projected, forecast or future workforce-demand field was "
            "identified."
        ),
        "Granularity_Result": "No future workforce-demand granularity available",
        "Limitation": (
            "Historical employment levels and changes are not source-provided "
            "future workforce projections."
        ),
        "Rationale": (
            "Future workforce demand cannot be directly obtained or "
            "defensibly derived from NME alone."
        ),
        "Evidence_Files": (
            "03n_r13_projected_workforce_demand_audit.csv | "
            "03n_r13_projected_workforce_demand_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R14",
        "Requirement": "Recruitment Difficulty",
        "Requirement_Group": "Workforce Pressure",
        "Final_Status": "MISSING",
        "Available_Evidence": (
            "No recruitment-, hiring- or vacancy-related measure was "
            "identified."
        ),
        "Granularity_Result": "No recruitment-difficulty granularity available",
        "Limitation": (
            "Employment size and historical employment change do not measure "
            "difficulty recruiting workers."
        ),
        "Rationale": (
            "Recruitment difficulty cannot be assessed at occupation, "
            "industry or geographic level using NME alone."
        ),
        "Evidence_Files": (
            "03o_r14_recruitment_difficulty_audit.csv | "
            "03o_r14_recruitment_difficulty_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R15",
        "Requirement": "Training / Qualification Gap",
        "Requirement_Group": "Workforce Drivers",
        "Final_Status": "MISSING",
        "Available_Evidence": (
            "No direct training-, qualification- or skills-gap field was "
            "identified."
        ),
        "Granularity_Result": "No training/qualification-gap granularity available",
        "Limitation": (
            "Existing employment measures describe workforce size rather "
            "than unmet training, qualification or skills requirements."
        ),
        "Rationale": (
            "NME cannot identify training or qualification gaps as drivers "
            "of workforce pressure."
        ),
        "Evidence_Files": (
            "03p_r15_training_qualification_gap_audit.csv | "
            "03p_r15_training_qualification_gap_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R16",
        "Requirement": "Suitability Gap",
        "Requirement_Group": "Workforce Drivers",
        "Final_Status": "MISSING",
        "Available_Evidence": (
            "No worker/applicant suitability, match or mismatch measure was "
            "identified."
        ),
        "Granularity_Result": "No suitability-gap granularity available",
        "Limitation": (
            "Employment levels do not indicate whether available workers or "
            "applicants are suitable for particular occupations."
        ),
        "Rationale": (
            "Suitability gaps cannot be identified from NME alone."
        ),
        "Evidence_Files": (
            "03q_r16_suitability_gap_audit.csv | "
            "03q_r16_suitability_gap_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R17",
        "Requirement": "Retention / Staff Turnover",
        "Requirement_Group": "Workforce Drivers",
        "Final_Status": "MISSING",
        "Available_Evidence": (
            "No employee retention, attrition, resignation, exit, separation "
            "or staff-turnover measure was identified."
        ),
        "Granularity_Result": "No employee-retention granularity available",
        "Limitation": (
            "Financial turnover/revenue fields are not employee turnover. "
            "Employment change does not directly measure retention."
        ),
        "Rationale": (
            "NME cannot assess retention or staff turnover as a workforce "
            "pressure driver."
        ),
        "Evidence_Files": (
            "03r_r17_retention_staff_turnover_audit.csv | "
            "03r_r17_retention_staff_turnover_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R18",
        "Requirement": "Cross-sector Occupation Coverage",
        "Requirement_Group": "Integration / Decision",
        "Final_Status": "MISSING",
        "Available_Evidence": (
            "Industry/Sector information exists across 8 datasets and "
            "employment information exists, but no occupation field or "
            "Occupation x Industry structure exists."
        ),
        "Granularity_Result": (
            "Industry available; Occupation x Industry coverage absent"
        ),
        "Limitation": (
            "Industry-level employment cannot reveal which occupations are "
            "shared across multiple CME sectors."
        ),
        "Rationale": (
            "Cross-sector occupation coverage cannot be directly obtained "
            "or derived because the occupation spine is absent."
        ),
        "Evidence_Files": (
            "03s_r18_cross_sector_occupation_coverage_audit.csv | "
            "03s_r18_cross_sector_occupation_coverage_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R19",
        "Requirement": "Geographic Workforce Pressure",
        "Requirement_Group": "Integration / Decision",
        "Final_Status": "MISSING",
        "Available_Evidence": (
            "NME provides strong geographic workforce context: geography "
            "appears in 11 datasets, all 8 States/Territories are represented, "
            "and State-level employment is available."
        ),
        "Granularity_Result": (
            "State x Employment context available; "
            "State x Workforce Pressure absent"
        ),
        "Limitation": (
            "No explicit shortage, recruitment difficulty, vacancy, "
            "projected demand or retention-pressure measure exists, and "
            "occupation is absent."
        ),
        "Rationale": (
            "NME can describe geographic CME workforce exposure but cannot "
            "measure geographic workforce pressure itself."
        ),
        "Evidence_Files": (
            "03t_r19_geographic_workforce_pressure_audit.csv | "
            "03t_r19_geographic_workforce_pressure_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R20",
        "Requirement": "Partnership / Intervention Feasibility",
        "Requirement_Group": "Integration / Decision",
        "Final_Status": "PARTIAL",
        "Available_Evidence": (
            "Strong prioritisation context exists: 19 datasets contain CME "
            "context, including State x scale, Industry x scale and "
            "Organisation x scale information."
        ),
        "Granularity_Result": (
            "State-level, Industry-level and Organisation-level "
            "prioritisation context available"
        ),
        "Limitation": (
            "No direct partner availability, training-provider availability, "
            "capacity/readiness, intervention cost/funding, workforce program "
            "or explicit feasibility measure was identified."
        ),
        "Rationale": (
            "NME can support where partnerships may have greater reach or "
            "potential impact, but cannot independently determine whether "
            "an intervention is practically feasible."
        ),
        "Evidence_Files": (
            "03u_r20_partnership_intervention_feasibility_audit.csv | "
            "03u_r20_partnership_intervention_feasibility_evidence.csv"
        ),
    },
    {
        "Requirement_ID": "R21",
        "Requirement": "Industry Classification Crosswalk",
        "Requirement_Group": "Integration / Decision",
        "Final_Status": "MISSING",
        "Available_Evidence": (
            "Industry/Sector information exists across 8 datasets with "
            "22 distinct original labels, but no explicit standard "
            "classification or crosswalk is provided."
        ),
        "Granularity_Result": (
            "Source Industry/Sector labels available; "
            "standard classification mapping absent"
        ),
        "Limitation": (
            "Internal label variation exists. No ANZSIC/standard industry "
            "code, standard classification field or explicit crosswalk "
            "structure was identified."
        ),
        "Rationale": (
            "A defensible industry-classification crosswalk cannot be "
            "obtained or derived from NME alone; externally supported "
            "classification mapping is required."
        ),
        "Evidence_Files": (
            "03v_r21_industry_classification_crosswalk_audit.csv | "
            "03v_r21_industry_classification_crosswalk_evidence.csv | "
            "03v_r21_industry_label_inventory.csv"
        ),
    },
]


# ---------------------------------------------------------------------
# Build final dataframe
# ---------------------------------------------------------------------

df = pd.DataFrame(rows)

column_order = [
    "Requirement_ID",
    "Requirement",
    "Requirement_Group",
    "Final_Status",
    "Available_Evidence",
    "Granularity_Result",
    "Limitation",
    "Rationale",
    "Evidence_Files",
]

df = df[column_order]


# ---------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------

expected_ids = [f"R{i:02d}" for i in range(1, 22)]

id_check = df["Requirement_ID"].tolist() == expected_ids
row_check = len(df) == 21
duplicate_check = not df["Requirement_ID"].duplicated().any()

allowed_statuses = {
    "FULL",
    "PARTIAL",
    "DERIVABLE",
    "MISSING",
}

status_check = set(df["Final_Status"]).issubset(
    allowed_statuses
)

required_text_columns = [
    "Requirement",
    "Requirement_Group",
    "Available_Evidence",
    "Granularity_Result",
    "Limitation",
    "Rationale",
    "Evidence_Files",
]

text_check = True

for col in required_text_columns:
    if df[col].isna().any():
        text_check = False

    if (df[col].astype(str).str.strip() == "").any():
        text_check = False


# ---------------------------------------------------------------------
# Verify that every referenced evidence file exists
# ---------------------------------------------------------------------

missing_evidence = []

for _, row in df.iterrows():

    evidence_files = [
        item.strip()
        for item in row["Evidence_Files"].split("|")
    ]

    for filename in evidence_files:

        path = FEASIBILITY_DIR / filename

        if not path.exists():
            missing_evidence.append(
                (
                    row["Requirement_ID"],
                    filename,
                )
            )

evidence_check = len(missing_evidence) == 0


# ---------------------------------------------------------------------
# Save final audit
# ---------------------------------------------------------------------

df.to_csv(
    OUT,
    index=False,
    encoding="utf-8-sig",
)


# ---------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------

status_counts = (
    df["Final_Status"]
    .value_counts()
    .reindex(
        ["FULL", "PARTIAL", "DERIVABLE", "MISSING"],
        fill_value=0,
    )
)

group_status = pd.crosstab(
    df["Requirement_Group"],
    df["Final_Status"],
)

print("=" * 108)
print("STEP 3 — FINAL NME GRANULARITY / COVERAGE AUDIT")
print("=" * 108)

print(f"Requirements consolidated: {len(df)}")
print()

print("FINAL STATUS COUNTS")
for status, count in status_counts.items():
    print(f"  {status}: {count}")

print()
print("STATUS BY REQUIREMENT GROUP")
print(group_status.to_string())

print()
print("=" * 108)
print("VALIDATION")
print("=" * 108)

print(
    "21 requirements present: "
    + ("PASS" if row_check else "FAIL")
)

print(
    "Requirement IDs R01-R21 in order: "
    + ("PASS" if id_check else "FAIL")
)

print(
    "Duplicate Requirement IDs: "
    + ("PASS" if duplicate_check else "FAIL")
)

print(
    "Allowed status values only: "
    + ("PASS" if status_check else "FAIL")
)

print(
    "Required explanatory fields populated: "
    + ("PASS" if text_check else "FAIL")
)

print(
    "All referenced evidence files exist: "
    + ("PASS" if evidence_check else "FAIL")
)

if missing_evidence:
    print()
    print("MISSING EVIDENCE FILES:")

    for requirement_id, filename in missing_evidence:
        print(
            f"  {requirement_id}: {filename}"
        )

print()
print("=" * 108)

all_pass = all([
    row_check,
    id_check,
    duplicate_check,
    status_check,
    text_check,
    evidence_check,
])

if all_pass:
    print("FINAL STEP 3 CONSOLIDATION VALIDATION: PASS")
else:
    print("FINAL STEP 3 CONSOLIDATION VALIDATION: FAIL")

print("=" * 108)

print()
print("Final consolidated audit saved to:")
print(OUT)

print()
print("IMPORTANT:")
print("- This file consolidates the manually reviewed R01-R21 Step 3 findings.")
print("- It does not modify any existing NME source dataset.")
print("- FULL does not mean every possible granularity exists; limitations are preserved explicitly.")
print("- MISSING means the requirement itself cannot be directly obtained or defensibly derived from NME alone.")
print("- PARTIAL means NME provides material support for part of the requirement but not the complete decision need.")
print("- No Git staging, commit or push has been performed.")
