from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 7D
# Final NME Feasibility Summary and Contradiction Check
#
# Purpose:
#   Create a concise final feasibility summary for Persona 3
#   and verify that the validated conclusions from Steps 3-7
#   remain internally consistent.
#
# IMPORTANT:
#   - No new source discovery
#   - No new external data
#   - No new feasibility classification
#   - This step is final synthesis + consistency validation
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"

STEP3_FILE = FEAS_DIR / "03_nme_granularity_audit.csv"
STEP5_FILE = FEAS_DIR / "05_nme_persona3_question_feasibility.csv"
STEP6_FILE = FEAS_DIR / "06_nme_external_data_gap_register.csv"
STEP7A_FILE = FEAS_DIR / "07a_nme_final_feasibility_evidence.csv"
STEP7B_FILE = FEAS_DIR / "07b_nme_persona3_final_question_synthesis.csv"
STEP7C_FILE = FEAS_DIR / "07c_nme_overall_fitness_for_purpose.csv"

OUTPUT_FILE = FEAS_DIR / "07_nme_final_feasibility_summary.csv"

# ------------------------------------------------------------
# Check required files
# ------------------------------------------------------------

required_files = [
    STEP3_FILE,
    STEP5_FILE,
    STEP6_FILE,
    STEP7A_FILE,
    STEP7B_FILE,
    STEP7C_FILE,
]

missing_files = [
    str(p)
    for p in required_files
    if not p.exists()
]

if missing_files:
    print("ERROR — required validated files are missing:")
    for p in missing_files:
        print(" -", p)
    sys.exit(1)

# ------------------------------------------------------------
# Read files
# ------------------------------------------------------------

step3 = pd.read_csv(STEP3_FILE, keep_default_na=False)
step5 = pd.read_csv(STEP5_FILE, keep_default_na=False)
step6 = pd.read_csv(STEP6_FILE, keep_default_na=False)
step7a = pd.read_csv(STEP7A_FILE, keep_default_na=False)
step7b = pd.read_csv(STEP7B_FILE, keep_default_na=False)
step7c = pd.read_csv(STEP7C_FILE, keep_default_na=False)

# ------------------------------------------------------------
# Expected final states
# ------------------------------------------------------------

expected_requirement_status = {
    "R01": "FULL",
    "R02": "FULL",
    "R03": "FULL",
    "R04": "FULL",
    "R05": "FULL",
    "R06": "FULL",
    "R07": "FULL",
    "R08": "MISSING",
    "R09": "MISSING",
    "R10": "MISSING",
    "R11": "MISSING",
    "R12": "MISSING",
    "R13": "MISSING",
    "R14": "MISSING",
    "R15": "MISSING",
    "R16": "MISSING",
    "R17": "MISSING",
    "R18": "MISSING",
    "R19": "MISSING",
    "R20": "PARTIAL",
    "R21": "MISSING",
}

expected_question_status = {
    "Q1": "PARTIAL",
    "Q2": "NOT FEASIBLE",
    "Q3": "PARTIAL",
}

# ------------------------------------------------------------
# STEP 3 validation
# ------------------------------------------------------------

step3_status = dict(
    zip(
        step3["Requirement_ID"],
        step3["Final_Status"]
    )
)

step3_pass = (
    step3_status == expected_requirement_status
)

# ------------------------------------------------------------
# STEP 5 validation
# ------------------------------------------------------------

if "NME_Final_Feasibility" in step5.columns:
    step5_feas_col = "NME_Final_Feasibility"
elif "Final_NME_Feasibility" in step5.columns:
    step5_feas_col = "Final_NME_Feasibility"
else:
    print("ERROR — Step 5 feasibility column not found.")
    sys.exit(1)

step5_status = dict(
    zip(
        step5["Question_ID"],
        step5[step5_feas_col]
    )
)

step5_pass = (
    step5_status == expected_question_status
)

# ------------------------------------------------------------
# STEP 6 validation
# ------------------------------------------------------------

step6_count_pass = (
    len(step6) == 13
)

step6_status_pass = (
    (step6["NME_Status"] == "MISSING").sum() == 12
    and
    (step6["NME_Status"] == "PARTIAL").sum() == 1
)

step6_priority_pass = (
    (step6["Priority"] == "CRITICAL").sum() == 7
    and
    (step6["Priority"] == "HIGH").sum() == 5
    and
    (step6["Priority"] == "MEDIUM").sum() == 1
)

# ------------------------------------------------------------
# STEP 7A validation
# ------------------------------------------------------------

step7a_pass = (
    len(step7a) == 23
    and
    step7a["Evidence_ID"].tolist()
    == [f"E{i:02d}" for i in range(1, 24)]
)

# ------------------------------------------------------------
# STEP 7B validation
# ------------------------------------------------------------

step7b_status = dict(
    zip(
        step7b["Question_ID"],
        step7b["Final_NME_Feasibility"]
    )
)

step7b_pass = (
    step7b_status == expected_question_status
)

# ------------------------------------------------------------
# STEP 7C validation
# ------------------------------------------------------------

final_decision_row = step7c[
    step7c["Assessment_Area"]
    == "Final Fitness-for-Purpose Decision"
]

overall_role_row = step7c[
    step7c["Assessment_Area"]
    == "Overall Analytical Role"
]

step7c_final_decision_pass = (
    len(final_decision_row) == 1
    and
    final_decision_row["Final_Assessment"].iloc[0]
    == "RETAIN AND CURATE FOR INTEGRATION"
)

step7c_role_pass = (
    len(overall_role_row) == 1
    and
    "exposure"
    in overall_role_row["Final_Assessment"].iloc[0].lower()
    and
    "workforce-pressure source"
    in overall_role_row["Final_Assessment"].iloc[0].lower()
)

# ------------------------------------------------------------
# Cross-step contradiction checks
# ------------------------------------------------------------

q_status_consistency_pass = (
    step5_status
    == step7b_status
    == expected_question_status
)

requirement_gap_consistency_pass = all(
    step3_status[row["Requirement_ID"]]
    == row["NME_Status"]
    for _, row in step6.iterrows()
)

q1_no_full_claim_pass = (
    step7b.loc[
        step7b["Question_ID"] == "Q1",
        "Final_NME_Feasibility"
    ].iloc[0]
    != "FULL"
)

q2_no_partial_claim_pass = (
    step7b.loc[
        step7b["Question_ID"] == "Q2",
        "Final_NME_Feasibility"
    ].iloc[0]
    == "NOT FEASIBLE"
)

q3_no_full_claim_pass = (
    step7b.loc[
        step7b["Question_ID"] == "Q3",
        "Final_NME_Feasibility"
    ].iloc[0]
    != "FULL"
)

q3_org_count_control_pass = (
    "do not directly represent"
    in step7b.loc[
        step7b["Question_ID"] == "Q3",
        "Key_Limitation"
    ].iloc[0].lower()
)

q2_driver_control_text = (
    step7b.loc[
        step7b["Question_ID"] == "Q2"
    ]
    .astype(str)
    .agg(" ".join, axis=1)
    .iloc[0]
    .lower()
)

q2_driver_control_pass = all(
    term in q2_driver_control_text
    for term in [
        "training",
        "suitability",
        "employee-retention"
    ]
)

q2_no_recruitment_substitution_pass = (
    "recruitment difficulty"
    not in q2_driver_control_text
)

# ------------------------------------------------------------
# Final concise summary
# ------------------------------------------------------------

summary_rows = [

    {
        "Summary_Area": "Overall NME Role",

        "Final_Conclusion":
            "NME is a CME exposure, scale, geography and "
            "economic-context source, not a standalone "
            "workforce-pressure source.",

        "Persona3_Use":
            "Use NME to identify where CME organisations, "
            "employment and economic activity are concentrated.",

        "Required_Next_Action":
            "Retain NME for later integration with external "
            "workforce evidence."
    },

    {
        "Summary_Area": "Q1",

        "Final_Conclusion":
            "PARTIAL",

        "Persona3_Use":
            "NME supports sector/state CME scale, organisation count, "
            "economic significance and employment context, but not the "
            "core workforce-pressure measures.",

        "Required_Next_Action":
            "Integrate occupation shortage, shortage severity, "
            "projected workforce demand and geographic workforce-"
            "pressure evidence."
    },

    {
        "Summary_Area": "Q2",

        "Final_Conclusion":
            "NOT FEASIBLE using NME alone",

        "Persona3_Use":
            "NME provides supporting CME context only because the "
            "occupation-level workforce analytical spine is absent.",

        "Required_Next_Action":
            "Source occupation-by-industry employment, shortage status "
            "and severity, cross-sector occupation coverage, and "
            "training, suitability and retention evidence externally."
    },

    {
        "Summary_Area": "Q3",

        "Final_Conclusion":
            "PARTIAL",

        "Persona3_Use":
            "NME supports CME geography, organisation scale and "
            "potential intervention reach but not actual workforce-"
            "pressure prioritisation.",

        "Required_Next_Action":
            "Map external workforce risk to compatible CME industry "
            "and geographic categories before estimating potentially "
            "affected organisations or priority areas."
    },

    {
        "Summary_Area": "Joinability",

        "Final_Conclusion":
            "CONDITIONAL",

        "Persona3_Use":
            "Selected NME datasets can be combined only with grain, "
            "scope, time and duplication controls.",

        "Required_Next_Action":
            "Preserve scope metadata, standardise industry labels and "
            "avoid naive summation across one-to-many joins."
    },

    {
        "Summary_Area": "External Data Dependency",

        "Final_Conclusion":
            "13 external gaps: 7 CRITICAL, 5 HIGH, 1 MEDIUM",

        "Persona3_Use":
            "The gap register defines the external workforce data "
            "needed for the later Persona 3 workstream.",

        "Required_Next_Action":
            "Use the Step 6 gap register as the sourcing specification "
            "for the external-data workstream."
    },

    {
        "Summary_Area": "Integration Dependency",

        "Final_Conclusion":
            "Industry classification crosswalk required",

        "Persona3_Use":
            "NME sector labels cannot be assumed to match external "
            "workforce industry classifications directly.",

        "Required_Next_Action":
            "Create and validate a controlled industry crosswalk before "
            "industry-based integration."
    },

    {
        "Summary_Area": "Final Fitness for Purpose",

        "Final_Conclusion":
            "RETAIN AND CURATE FOR INTEGRATION",

        "Persona3_Use":
            "NME is valuable as the internal CME context layer for the "
            "eventual integrated Persona 3 analysis.",

        "Required_Next_Action":
            "Proceed to Step 8 and curate only the NME datasets needed "
            "for actual Persona 3 analysis and team use."
    },
]

result = pd.DataFrame(summary_rows)

# ------------------------------------------------------------
# Final summary validation
# ------------------------------------------------------------

expected_summary_areas = [
    "Overall NME Role",
    "Q1",
    "Q2",
    "Q3",
    "Joinability",
    "External Data Dependency",
    "Integration Dependency",
    "Final Fitness for Purpose",
]

summary_structure_pass = (
    result["Summary_Area"].tolist()
    == expected_summary_areas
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

final_summary_status_pass = (
    result.loc[
        result["Summary_Area"] == "Q1",
        "Final_Conclusion"
    ].iloc[0] == "PARTIAL"
    and
    result.loc[
        result["Summary_Area"] == "Q2",
        "Final_Conclusion"
    ].iloc[0] == "NOT FEASIBLE using NME alone"
    and
    result.loc[
        result["Summary_Area"] == "Q3",
        "Final_Conclusion"
    ].iloc[0] == "PARTIAL"
)

final_retention_pass = (
    result.loc[
        result["Summary_Area"]
        == "Final Fitness for Purpose",
        "Final_Conclusion"
    ].iloc[0]
    == "RETAIN AND CURATE FOR INTEGRATION"
)

overall_pass = all(
    [
        step3_pass,
        step5_pass,
        step6_count_pass,
        step6_status_pass,
        step6_priority_pass,
        step7a_pass,
        step7b_pass,
        step7c_final_decision_pass,
        step7c_role_pass,
        q_status_consistency_pass,
        requirement_gap_consistency_pass,
        q1_no_full_claim_pass,
        q2_no_partial_claim_pass,
        q3_no_full_claim_pass,
        q3_org_count_control_pass,
        q2_driver_control_pass,
        q2_no_recruitment_substitution_pass,
        summary_structure_pass,
        all_fields_populated_pass,
        final_summary_status_pass,
        final_retention_pass,
    ]
)

# ------------------------------------------------------------
# Save output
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
print("=" * 112)
print("STEP 7D — FINAL NME FEASIBILITY SUMMARY")
print("=" * 112)

print()
print(
    result.to_string(
        index=False
    )
)

print()
print("=" * 112)
print("CROSS-STEP CONSISTENCY VALIDATION")
print("=" * 112)

checks = [
    ("Step 3 requirement statuses preserved", step3_pass),
    ("Step 5 question statuses preserved", step5_pass),
    ("Step 6 contains 13 gaps", step6_count_pass),
    ("Step 6 status structure 12 MISSING + 1 PARTIAL", step6_status_pass),
    ("Step 6 priority structure 7/5/1", step6_priority_pass),
    ("Step 7A evidence structure preserved", step7a_pass),
    ("Step 7B question statuses preserved", step7b_pass),
    ("Step 7C final decision preserved", step7c_final_decision_pass),
    ("Step 7C source role preserved", step7c_role_pass),
    ("Question statuses consistent across Steps 5 and 7B", q_status_consistency_pass),
    ("Step 3 requirement status matches Step 6 gap status", requirement_gap_consistency_pass),
    ("Q1 not incorrectly classified FULL", q1_no_full_claim_pass),
    ("Q2 remains NOT FEASIBLE", q2_no_partial_claim_pass),
    ("Q3 not incorrectly classified FULL", q3_no_full_claim_pass),
    ("Q3 organisation-count interpretation controlled", q3_org_count_control_pass),
    ("Q2 training/suitability/retention logic preserved", q2_driver_control_pass),
    ("Recruitment difficulty not substituted into Q2", q2_no_recruitment_substitution_pass),
    ("Final summary structure complete", summary_structure_pass),
    ("All final summary fields populated", all_fields_populated_pass),
    ("Final Q1/Q2/Q3 statuses correct", final_summary_status_pass),
    ("Final retain-and-curate decision preserved", final_retention_pass),
]

for label, passed in checks:
    print(
        f"{label}:",
        "PASS" if passed else "FAIL"
    )

print()
print(
    "STEP 7D VALIDATION:",
    "PASS" if overall_pass else "FAIL"
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NEXT: Step 7E will create the final Step 7 audit log, "
    "review the generated files, and prepare a selective "
    "Git commit/push for the completed Step 7."
)

if not overall_pass:
    sys.exit(1)

