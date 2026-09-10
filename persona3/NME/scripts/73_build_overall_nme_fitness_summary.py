from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 7C
# Overall NME Analytical Role and Fitness-for-Purpose Summary
#
# Purpose:
#   Produce the final source-level assessment of NME for
#   Persona 3 by synthesising the validated question-level
#   findings from Step 7B and the evidence base from Step 7A.
#
# IMPORTANT:
#   - No new extraction
#   - No new source discovery
#   - No external data acquisition
#   - No new question feasibility classification
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"

STEP7A_FILE = (
    FEAS_DIR
    / "07a_nme_final_feasibility_evidence.csv"
)

STEP7B_FILE = (
    FEAS_DIR
    / "07b_nme_persona3_final_question_synthesis.csv"
)

STEP6_FILE = (
    FEAS_DIR
    / "06_nme_external_data_gap_register.csv"
)

OUTPUT_FILE = (
    FEAS_DIR
    / "07c_nme_overall_fitness_for_purpose.csv"
)

# ------------------------------------------------------------
# Required files
# ------------------------------------------------------------

required_files = [
    STEP7A_FILE,
    STEP7B_FILE,
    STEP6_FILE,
]

missing_files = [
    str(p)
    for p in required_files
    if not p.exists()
]

if missing_files:
    print("ERROR — required validated evidence is missing:")
    for p in missing_files:
        print(" -", p)
    sys.exit(1)

# ------------------------------------------------------------
# Read validated inputs
# ------------------------------------------------------------

step7a = pd.read_csv(
    STEP7A_FILE,
    keep_default_na=False
)

step7b = pd.read_csv(
    STEP7B_FILE,
    keep_default_na=False
)

step6 = pd.read_csv(
    STEP6_FILE,
    keep_default_na=False
)

# ------------------------------------------------------------
# Input validation
# ------------------------------------------------------------

expected_question_status = {
    "Q1": "PARTIAL",
    "Q2": "NOT FEASIBLE",
    "Q3": "PARTIAL",
}

step7b_status = dict(
    zip(
        step7b["Question_ID"],
        step7b["Final_NME_Feasibility"]
    )
)

question_status_pass = (
    step7b_status == expected_question_status
)

step7a_count_pass = (
    len(step7a) == 23
)

step6_gap_count_pass = (
    len(step6) == 13
)

priority_pass = (
    (step6["Priority"] == "CRITICAL").sum() == 7
    and
    (step6["Priority"] == "HIGH").sum() == 5
    and
    (step6["Priority"] == "MEDIUM").sum() == 1
)

# ------------------------------------------------------------
# Final reviewed source-level synthesis
# ------------------------------------------------------------

rows = [

    {
        "Assessment_Area": "Overall Analytical Role",

        "Final_Assessment":
            "NME should be treated primarily as a CME exposure, scale, "
            "geography and economic-context source rather than as a "
            "workforce-pressure source.",

        "Evidence_Basis":
            "NME provides sector, state, organisation count, turnover/"
            "revenue, assets, membership and employment context, while "
            "the core occupation, shortage, severity, projection and "
            "workforce-driver evidence required by Persona 3 is absent.",

        "Implication_for_Persona3":
            "Use NME to establish where CME organisations and economic "
            "activity are concentrated, then integrate external workforce "
            "evidence to determine whether those areas actually face "
            "workforce pressure.",

        "Source_Steps":
            "Steps 3, 5, 7A, 7B"
    },

    {
        "Assessment_Area": "Primary Strength",

        "Final_Assessment":
            "NME has strong value for describing the CME-side context "
            "of Persona 3.",

        "Evidence_Basis":
            "Validated NME evidence includes industry/sector, all eight "
            "states and territories, organisation counts, economic scale "
            "and employment-related context.",

        "Implication_for_Persona3":
            "This evidence is useful for measuring CME exposure, relative "
            "scale and potential reach after external workforce risks have "
            "been identified.",

        "Source_Steps":
            "Steps 3, 5, 7A"
    },

    {
        "Assessment_Area": "Primary Limitation",

        "Final_Assessment":
            "NME does not contain the workforce analytical spine required "
            "to independently answer Persona 3's strategic questions.",

        "Evidence_Basis":
            "Occupation structure, occupation-by-industry employment, "
            "occupation-by-geography, shortage status, shortage severity, "
            "projected workforce demand, shortage drivers and geographic "
            "workforce pressure are missing.",

        "Implication_for_Persona3":
            "Workforce risk must be sourced or derived externally before "
            "NME can be used in the final integrated analysis.",

        "Source_Steps":
            "Steps 3, 5, 6, 7A, 7B"
    },

    {
        "Assessment_Area": "Q1 Fitness for Purpose",

        "Final_Assessment":
            "PARTIAL",

        "Evidence_Basis":
            "NME supplies CME sector/state scale, organisation count, "
            "economic significance and employment context but lacks "
            "shortage, severity, projected demand and geographic "
            "workforce-pressure evidence.",

        "Implication_for_Persona3":
            "Retain NME as the CME exposure layer for Q1 and integrate "
            "external workforce-pressure data later.",

        "Source_Steps":
            "Steps 5, 7A, 7B"
    },

    {
        "Assessment_Area": "Q2 Fitness for Purpose",

        "Final_Assessment":
            "NOT FEASIBLE using NME alone",

        "Evidence_Basis":
            "NME lacks the occupation-level analytical spine and the "
            "training, suitability and employee-retention evidence "
            "explicitly required by Q2.",

        "Implication_for_Persona3":
            "Use external occupation-level workforce data as the primary "
            "analytical source. NME may only provide supporting CME context "
            "after the workforce risks have been identified.",

        "Source_Steps":
            "Steps 5, 7A, 7B"
    },

    {
        "Assessment_Area": "Q3 Fitness for Purpose",

        "Final_Assessment":
            "PARTIAL",

        "Evidence_Basis":
            "NME provides CME geography, organisation scale and economic "
            "context but does not provide shortage severity, projected "
            "demand, occupation geographic overlap or complete "
            "intervention-feasibility evidence.",

        "Implication_for_Persona3":
            "NME can support the exposure and potential-reach side of "
            "prioritisation after external workforce-pressure evidence "
            "has been mapped to compatible CME categories.",

        "Source_Steps":
            "Steps 5, 7A, 7B"
    },

    {
        "Assessment_Area": "Joinability Position",

        "Final_Assessment":
            "Usable with controls, not unrestricted.",

        "Evidence_Basis":
            "The Step 4 join audit found conditional joins due to "
            "one-to-many relationships, scope differences, label "
            "inconsistency and incomplete explicit time fields.",

        "Implication_for_Persona3":
            "Curated NME datasets must preserve grain, scope and time "
            "metadata, and higher-level measures must not be duplicated "
            "through naive joins.",

        "Source_Steps":
            "Step 4, Step 7A"
    },

    {
        "Assessment_Area": "External Data Dependency",

        "Final_Assessment":
            "External workforce data are essential.",

        "Evidence_Basis":
            "Step 6 identified 13 unique external-data gaps, including "
            "7 CRITICAL, 5 HIGH and 1 MEDIUM priority gaps.",

        "Implication_for_Persona3":
            "The later external-data workstream should be requirement-driven "
            "by this gap register rather than based on open-ended searching.",

        "Source_Steps":
            "Step 6, Step 7A"
    },

    {
        "Assessment_Area": "Integration Dependency",

        "Final_Assessment":
            "A controlled industry classification crosswalk is required.",

        "Evidence_Basis":
            "NME industry labels are internally variable and no explicit "
            "standard industry classification field or crosswalk is provided.",

        "Implication_for_Persona3":
            "External workforce data should not be joined directly to NME "
            "industry labels until a reviewed crosswalk has been created.",

        "Source_Steps":
            "Steps 3, 4, 6, 7A"
    },

    {
        "Assessment_Area": "Final Fitness-for-Purpose Decision",

        "Final_Assessment":
            "RETAIN AND CURATE FOR INTEGRATION",

        "Evidence_Basis":
            "NME is insufficient as a standalone workforce-analysis source, "
            "but it provides important CME-side sector, geographic, "
            "organisational, economic and employment context required for "
            "later integrated Persona 3 analysis.",

        "Implication_for_Persona3":
            "Proceed to Step 8 and curate only the NME datasets that are "
            "useful for Persona 3 analysis and later integration. Preserve "
            "the wider extraction and feasibility outputs as the audit and "
            "reproducibility layer.",

        "Source_Steps":
            "Steps 1-7"
    },
]

result = pd.DataFrame(rows)

# ------------------------------------------------------------
# Validation
# ------------------------------------------------------------

expected_areas = [
    "Overall Analytical Role",
    "Primary Strength",
    "Primary Limitation",
    "Q1 Fitness for Purpose",
    "Q2 Fitness for Purpose",
    "Q3 Fitness for Purpose",
    "Joinability Position",
    "External Data Dependency",
    "Integration Dependency",
    "Final Fitness-for-Purpose Decision",
]

assessment_structure_pass = (
    result["Assessment_Area"].tolist()
    == expected_areas
)

all_fields_populated_pass = all(
    result[col]
    .fillna("")
    .astype(str)
    .str.strip()
    .ne("")
    .all()
    for col in result.columns
)

q1_pass = (
    result.loc[
        result["Assessment_Area"]
        == "Q1 Fitness for Purpose",
        "Final_Assessment"
    ].iloc[0]
    == "PARTIAL"
)

q2_pass = (
    result.loc[
        result["Assessment_Area"]
        == "Q2 Fitness for Purpose",
        "Final_Assessment"
    ].iloc[0]
    == "NOT FEASIBLE using NME alone"
)

q3_pass = (
    result.loc[
        result["Assessment_Area"]
        == "Q3 Fitness for Purpose",
        "Final_Assessment"
    ].iloc[0]
    == "PARTIAL"
)

final_decision_pass = (
    result.loc[
        result["Assessment_Area"]
        == "Final Fitness-for-Purpose Decision",
        "Final_Assessment"
    ].iloc[0]
    == "RETAIN AND CURATE FOR INTEGRATION"
)

nme_role_text = result.loc[
    result["Assessment_Area"]
    == "Overall Analytical Role",
    "Final_Assessment"
].iloc[0].lower()

role_pass = (
    "exposure" in nme_role_text
    and
    "workforce-pressure source" in nme_role_text
)

external_gap_text = result.loc[
    result["Assessment_Area"]
    == "External Data Dependency",
    "Evidence_Basis"
].iloc[0]

external_gap_summary_pass = all(
    item in external_gap_text
    for item in [
        "13",
        "7 CRITICAL",
        "5 HIGH",
        "1 MEDIUM"
    ]
)

q2_driver_text = result.loc[
    result["Assessment_Area"]
    == "Q2 Fitness for Purpose"
].astype(str).agg(" ".join, axis=1).iloc[0].lower()

q2_driver_pass = all(
    term in q2_driver_text
    for term in [
        "training",
        "suitability",
        "employee-retention"
    ]
)

no_q2_recruitment_substitution_pass = (
    "recruitment difficulty"
    not in q2_driver_text
)

final_decision_text = result.loc[
    result["Assessment_Area"]
    == "Final Fitness-for-Purpose Decision",
    "Implication_for_Persona3"
].iloc[0].lower()

step8_handoff_pass = (
    "step 8" in final_decision_text
    and
    "curate" in final_decision_text
)

overall_pass = all(
    [
        question_status_pass,
        step7a_count_pass,
        step6_gap_count_pass,
        priority_pass,
        assessment_structure_pass,
        all_fields_populated_pass,
        q1_pass,
        q2_pass,
        q3_pass,
        final_decision_pass,
        role_pass,
        external_gap_summary_pass,
        q2_driver_pass,
        no_q2_recruitment_substitution_pass,
        step8_handoff_pass,
    ]
)

# ------------------------------------------------------------
# Save
# ------------------------------------------------------------

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

result.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ------------------------------------------------------------
# Console report
# ------------------------------------------------------------

print()
print("=" * 110)
print("STEP 7C — NME OVERALL ANALYTICAL ROLE AND FITNESS FOR PURPOSE")
print("=" * 110)

for _, row in result.iterrows():

    print()
    print("-" * 110)
    print(row["Assessment_Area"])
    print()

    print("FINAL ASSESSMENT:")
    print(row["Final_Assessment"])

    print()
    print("EVIDENCE BASIS:")
    print(row["Evidence_Basis"])

    print()
    print("PERSONA 3 IMPLICATION:")
    print(row["Implication_for_Persona3"])

print()
print("=" * 110)
print("VALIDATION")
print("=" * 110)

checks = [
    (
        "Step 7B Q1/Q2/Q3 statuses preserved",
        question_status_pass
    ),
    (
        "Step 7A contains 23 evidence rows",
        step7a_count_pass
    ),
    (
        "Step 6 contains 13 external gaps",
        step6_gap_count_pass
    ),
    (
        "External gap priority structure 7/5/1 preserved",
        priority_pass
    ),
    (
        "Assessment structure complete",
        assessment_structure_pass
    ),
    (
        "All final assessment fields populated",
        all_fields_populated_pass
    ),
    (
        "Q1 remains PARTIAL",
        q1_pass
    ),
    (
        "Q2 remains NOT FEASIBLE using NME alone",
        q2_pass
    ),
    (
        "Q3 remains PARTIAL",
        q3_pass
    ),
    (
        "NME overall role defined correctly",
        role_pass
    ),
    (
        "External gap summary preserved",
        external_gap_summary_pass
    ),
    (
        "Q2 training/suitability/retention logic preserved",
        q2_driver_pass
    ),
    (
        "Recruitment difficulty not substituted into Q2",
        no_q2_recruitment_substitution_pass
    ),
    (
        "Final decision is RETAIN AND CURATE FOR INTEGRATION",
        final_decision_pass
    ),
    (
        "Step 8 handoff explicitly preserved",
        step8_handoff_pass
    ),
]

for label, passed in checks:
    print(
        f"{label}:",
        "PASS" if passed else "FAIL"
    )

print()
print(
    "STEP 7C VALIDATION:",
    "PASS" if overall_pass else "FAIL"
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NEXT: Step 7D will create the concise final NME feasibility "
    "summary and confirm that Steps 3-7 contain no contradictory "
    "final conclusions."
)

if not overall_pass:
    sys.exit(1)

