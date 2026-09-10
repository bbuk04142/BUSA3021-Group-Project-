from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 7A
# NME Final Feasibility Evidence Consolidation
#
# Purpose:
#   Consolidate already validated evidence from Steps 3-6
#   into one traceable evidence table for the final NME
#   feasibility synthesis.
#
# IMPORTANT:
#   This is NOT a new extraction, discovery or feasibility
#   assessment.
#
#   No external data are used.
#   No new source claims are introduced.
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"
LOG_DIR = ROOT / "logs"

STEP3_FILE = (
    FEAS_DIR
    / "03_nme_granularity_audit.csv"
)

STEP5_FILE = (
    FEAS_DIR
    / "05_nme_persona3_question_feasibility.csv"
)

STEP6_FILE = (
    FEAS_DIR
    / "06_nme_external_data_gap_register.csv"
)

STEP4_LOG = (
    LOG_DIR
    / "04_NME_Joinability_Audit_Log.md"
)

OUTPUT_FILE = (
    FEAS_DIR
    / "07a_nme_final_feasibility_evidence.csv"
)

# ------------------------------------------------------------
# Check required validated evidence
# ------------------------------------------------------------

required_files = [
    STEP3_FILE,
    STEP5_FILE,
    STEP6_FILE,
    STEP4_LOG,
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
# Read validated evidence
# ------------------------------------------------------------

step3 = pd.read_csv(
    STEP3_FILE,
    keep_default_na=False
)

step5 = pd.read_csv(
    STEP5_FILE,
    keep_default_na=False
)

step6 = pd.read_csv(
    STEP6_FILE,
    keep_default_na=False
)

# ------------------------------------------------------------
# Validate Step 3 status structure
# ------------------------------------------------------------

required_step3_cols = {
    "Requirement_ID",
    "Requirement",
    "Final_Status",
}

missing = required_step3_cols - set(step3.columns)

if missing:
    print("ERROR — Step 3 file missing columns:")
    print(sorted(missing))
    sys.exit(1)

step3_status = dict(
    zip(
        step3["Requirement_ID"],
        step3["Final_Status"]
    )
)

expected_step3 = {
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

step3_pass = (
    step3_status == expected_step3
)

# ------------------------------------------------------------
# Validate Step 5 question-level feasibility
# ------------------------------------------------------------

if "Question_ID" not in step5.columns:
    print("ERROR — Step 5 file missing Question_ID.")
    sys.exit(1)

# Support both historical column naming styles.
if "NME_Final_Feasibility" in step5.columns:
    feasibility_col = "NME_Final_Feasibility"
elif "Final_NME_Feasibility" in step5.columns:
    feasibility_col = "Final_NME_Feasibility"
else:
    print(
        "ERROR — Step 5 file has no recognised "
        "final feasibility column."
    )
    sys.exit(1)

question_status = dict(
    zip(
        step5["Question_ID"],
        step5[feasibility_col]
    )
)

expected_question_status = {
    "Q1": "PARTIAL",
    "Q2": "NOT FEASIBLE",
    "Q3": "PARTIAL",
}

step5_pass = (
    question_status == expected_question_status
)

# ------------------------------------------------------------
# Validate Step 6 gap structure
# ------------------------------------------------------------

required_step6_cols = {
    "Gap_ID",
    "Requirement_ID",
    "NME_Status",
    "Priority",
    "Source_Mode",
}

missing = required_step6_cols - set(step6.columns)

if missing:
    print("ERROR — Step 6 file missing columns:")
    print(sorted(missing))
    sys.exit(1)

step6_gap_count_pass = (
    len(step6) == 13
)

step6_status_count_pass = (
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

step6_mode_pass = (
    set(
        step6.loc[
            step6["Source_Mode"] == "DERIVED",
            "Gap_ID"
        ]
    )
    == {"G10", "G11"}
    and
    set(
        step6.loc[
            step6["Source_Mode"] == "SUPPLEMENTARY",
            "Gap_ID"
        ]
    )
    == {"G12"}
)

# ------------------------------------------------------------
# Consolidated reviewed evidence
#
# These rows do NOT create new findings.
# They summarise findings already validated in Steps 3-6.
# ------------------------------------------------------------

evidence_rows = [

    # ========================================================
    # A. WHAT NME PROVIDES
    # ========================================================

    {
        "Evidence_ID": "E01",
        "Evidence_Category": "NME Strength",
        "Evidence_Area": "Industry / Sector",
        "Related_Requirements": "R01",
        "Related_Questions": "Q1; Q3",
        "Evidence_Status": "SUPPORTED",
        "Final_Evidence":
            "NME provides usable CME industry/sector information "
            "across multiple structured datasets.",
        "Analytical_Implication":
            "NME can identify the sector context in which CME "
            "economic and organisational activity is concentrated.",
        "Primary_Source_Step": "Step 3",
        "Evidence_File":
            "03_nme_granularity_audit.csv"
    },

    {
        "Evidence_ID": "E02",
        "Evidence_Category": "NME Strength",
        "Evidence_Area": "State / Territory",
        "Related_Requirements": "R02",
        "Related_Questions": "Q1; Q3",
        "Evidence_Status": "SUPPORTED",
        "Final_Evidence":
            "NME provides state and territory information covering "
            "all eight Australian states and territories in the "
            "validated state-level evidence.",
        "Analytical_Implication":
            "NME can provide the geographic CME exposure layer "
            "needed for later workforce integration.",
        "Primary_Source_Step": "Step 3",
        "Evidence_File":
            "03_nme_granularity_audit.csv"
    },

    {
        "Evidence_ID": "E03",
        "Evidence_Category": "NME Strength",
        "Evidence_Area": "CME Organisation Count",
        "Related_Requirements": "R03",
        "Related_Questions": "Q1; Q3",
        "Evidence_Status": "SUPPORTED",
        "Final_Evidence":
            "NME contains direct CME organisation-count evidence "
            "at industry and state-related levels.",
        "Analytical_Implication":
            "NME can represent CME organisational scale, but "
            "organisation count alone is not the number of "
            "organisations affected by a specific workforce shortage.",
        "Primary_Source_Step": "Step 3; Step 5",
        "Evidence_File":
            "03_nme_granularity_audit.csv; "
            "05_nme_persona3_question_feasibility.csv"
    },

    {
        "Evidence_ID": "E04",
        "Evidence_Category": "NME Strength",
        "Evidence_Area": "Economic Significance",
        "Related_Requirements": "R04; R05; R06",
        "Related_Questions": "Q1; Q3",
        "Evidence_Status": "SUPPORTED",
        "Final_Evidence":
            "NME provides turnover/revenue, assets and membership "
            "evidence that can be used to describe CME economic scale.",
        "Analytical_Implication":
            "NME can provide the economic-significance component "
            "of CME exposure analysis.",
        "Primary_Source_Step": "Step 3",
        "Evidence_File":
            "03_nme_granularity_audit.csv"
    },

    {
        "Evidence_ID": "E05",
        "Evidence_Category": "NME Strength",
        "Evidence_Area": "CME Employment",
        "Related_Requirements": "R07",
        "Related_Questions": "Q1; Q3",
        "Evidence_Status": "SUPPORTED",
        "Final_Evidence":
            "NME provides direct CME employment information, "
            "including national and selected state/industry context.",
        "Analytical_Implication":
            "NME can describe CME employment exposure but does not "
            "provide the occupation-level workforce structure needed "
            "for Persona 3 workforce-risk analysis.",
        "Primary_Source_Step": "Step 3; Step 5",
        "Evidence_File":
            "03_nme_granularity_audit.csv; "
            "05_nme_persona3_question_feasibility.csv"
    },

    # ========================================================
    # B. WHAT NME DOES NOT PROVIDE
    # ========================================================

    {
        "Evidence_ID": "E06",
        "Evidence_Category": "NME Limitation",
        "Evidence_Area": "Occupation Structure",
        "Related_Requirements": "R08; R09; R10; R18",
        "Related_Questions": "Q2; Q3",
        "Evidence_Status": "MISSING",
        "Final_Evidence":
            "NME does not provide a general occupation dimension, "
            "occupation-by-industry employment, occupation-by-"
            "geography evidence or cross-sector occupation coverage.",
        "Analytical_Implication":
            "NME cannot independently identify which occupations "
            "create workforce risk across multiple CME sectors.",
        "Primary_Source_Step": "Step 3; Step 5; Step 6",
        "Evidence_File":
            "03_nme_granularity_audit.csv; "
            "05_nme_persona3_question_feasibility.csv; "
            "06_nme_external_data_gap_register.csv"
    },

    {
        "Evidence_ID": "E07",
        "Evidence_Category": "NME Limitation",
        "Evidence_Area": "Workforce Shortage",
        "Related_Requirements": "R11; R12",
        "Related_Questions": "Q1; Q2; Q3",
        "Evidence_Status": "MISSING",
        "Final_Evidence":
            "NME contains neither occupation shortage status nor "
            "shortage severity measures.",
        "Analytical_Implication":
            "NME cannot independently measure the shortage component "
            "of workforce pressure.",
        "Primary_Source_Step": "Step 3; Step 5; Step 6",
        "Evidence_File":
            "03_nme_granularity_audit.csv; "
            "05_nme_persona3_question_feasibility.csv; "
            "06_nme_external_data_gap_register.csv"
    },

    {
        "Evidence_ID": "E08",
        "Evidence_Category": "NME Limitation",
        "Evidence_Area": "Projected Workforce Demand",
        "Related_Requirements": "R13",
        "Related_Questions": "Q1; Q3",
        "Evidence_Status": "MISSING",
        "Final_Evidence":
            "NME does not provide forward-looking workforce demand "
            "projections.",
        "Analytical_Implication":
            "Historical NME employment change must not be relabelled "
            "or used as projected workforce demand.",
        "Primary_Source_Step": "Step 3; Step 5; Step 6",
        "Evidence_File":
            "03_nme_granularity_audit.csv; "
            "05_nme_persona3_question_feasibility.csv; "
            "06_nme_external_data_gap_register.csv"
    },

    {
        "Evidence_ID": "E09",
        "Evidence_Category": "NME Limitation",
        "Evidence_Area": "Shortage Drivers",
        "Related_Requirements": "R15; R16; R17",
        "Related_Questions": "Q2",
        "Evidence_Status": "MISSING",
        "Final_Evidence":
            "NME does not provide evidence that distinguishes "
            "training/qualification gaps, suitability gaps and "
            "employee-retention gaps.",
        "Analytical_Implication":
            "NME cannot independently explain the three explicit "
            "shortage-driver categories required by Q2.",
        "Primary_Source_Step": "Step 3; Step 5; Step 6",
        "Evidence_File":
            "03_nme_granularity_audit.csv; "
            "05_nme_persona3_question_feasibility.csv; "
            "06_nme_external_data_gap_register.csv"
    },

    {
        "Evidence_ID": "E10",
        "Evidence_Category": "NME Limitation",
        "Evidence_Area": "Geographic Workforce Pressure",
        "Related_Requirements": "R19",
        "Related_Questions": "Q1; Q3",
        "Evidence_Status": "MISSING",
        "Final_Evidence":
            "NME provides geographic CME context but does not "
            "provide a geographic workforce-pressure measure.",
        "Analytical_Implication":
            "Geographic workforce pressure must later be derived "
            "from compatible external occupation, shortage and "
            "projection evidence.",
        "Primary_Source_Step": "Step 3; Step 5; Step 6",
        "Evidence_File":
            "03_nme_granularity_audit.csv; "
            "05_nme_persona3_question_feasibility.csv; "
            "06_nme_external_data_gap_register.csv"
    },

    {
        "Evidence_ID": "E11",
        "Evidence_Category": "NME Limitation",
        "Evidence_Area": "Intervention Feasibility",
        "Related_Requirements": "R20",
        "Related_Questions": "Q3",
        "Evidence_Status": "PARTIAL",
        "Final_Evidence":
            "NME provides context for where CME scale and exposure "
            "are concentrated, but it does not directly provide "
            "training-provider capacity, partnership readiness, "
            "program availability, cost or equivalent intervention-"
            "feasibility evidence.",
        "Analytical_Implication":
            "NME can help identify where intervention may have reach, "
            "but not whether a specific workforce initiative is feasible.",
        "Primary_Source_Step": "Step 3; Step 6",
        "Evidence_File":
            "03_nme_granularity_audit.csv; "
            "06_nme_external_data_gap_register.csv"
    },

    {
        "Evidence_ID": "E12",
        "Evidence_Category": "NME Limitation",
        "Evidence_Area": "Industry Classification Integration",
        "Related_Requirements": "R21",
        "Related_Questions": "Q1; Q2; Q3",
        "Evidence_Status": "MISSING",
        "Final_Evidence":
            "NME does not provide an explicit standard industry-code "
            "crosswalk linking its CME sector labels to external "
            "workforce industry classifications.",
        "Analytical_Implication":
            "A controlled industry crosswalk is required before "
            "industry-based NME and workforce data can be safely integrated.",
        "Primary_Source_Step": "Step 3; Step 4; Step 6",
        "Evidence_File":
            "03_nme_granularity_audit.csv; "
            "04_NME_Joinability_Audit_Log.md; "
            "06_nme_external_data_gap_register.csv"
    },

    # ========================================================
    # C. JOINABILITY / SCOPE LIMITATIONS
    # ========================================================

    {
        "Evidence_ID": "E13",
        "Evidence_Category": "Joinability Limitation",
        "Evidence_Area": "Conditional Joins",
        "Related_Requirements": "R01; R02; R03; R04",
        "Related_Questions": "Q1; Q3",
        "Evidence_Status": "CONDITIONAL",
        "Final_Evidence":
            "The validated Step 4 join audit found that the six "
            "reviewed NME dataset relationships require conditional "
            "use rather than unrestricted joining.",
        "Analytical_Implication":
            "NME datasets can be combined for selected purposes, "
            "but scope, grain and duplication controls must be "
            "applied before aggregation.",
        "Primary_Source_Step": "Step 4",
        "Evidence_File":
            "04_NME_Joinability_Audit_Log.md"
    },

    {
        "Evidence_ID": "E14",
        "Evidence_Category": "Joinability Limitation",
        "Evidence_Area": "One-to-Many Aggregation Risk",
        "Related_Requirements": "R01; R02; R03; R04",
        "Related_Questions": "Q1; Q3",
        "Evidence_Status": "CONDITIONAL",
        "Final_Evidence":
            "State-to-state×industry and industry-to-industry×state "
            "relationships contain one-to-many structures.",
        "Analytical_Implication":
            "Higher-level state or industry measures may repeat after "
            "joining and must not be naively summed.",
        "Primary_Source_Step": "Step 4",
        "Evidence_File":
            "04_NME_Joinability_Audit_Log.md"
    },

    {
        "Evidence_ID": "E15",
        "Evidence_Category": "Joinability Limitation",
        "Evidence_Area": "Coverage / Scope Mismatch",
        "Related_Requirements": "R02; R03; R04",
        "Related_Questions": "Q1; Q3",
        "Evidence_Status": "CONDITIONAL",
        "Final_Evidence":
            "Several NME relationships combine broader CME context "
            "with Top100-only datasets.",
        "Analytical_Implication":
            "Top100 measures must not be interpreted as representing "
            "the full CME population.",
        "Primary_Source_Step": "Step 4",
        "Evidence_File":
            "04_NME_Joinability_Audit_Log.md"
    },

    {
        "Evidence_ID": "E16",
        "Evidence_Category": "Joinability Limitation",
        "Evidence_Area": "Industry Label Consistency",
        "Related_Requirements": "R01; R21",
        "Related_Questions": "Q1; Q2; Q3",
        "Evidence_Status": "CONDITIONAL",
        "Final_Evidence":
            "Industry naming varies across NME datasets and there is "
            "no explicit standard industry classification field.",
        "Analytical_Implication":
            "Industry labels require controlled standardisation before "
            "external workforce integration.",
        "Primary_Source_Step": "Step 3; Step 4",
        "Evidence_File":
            "03_nme_granularity_audit.csv; "
            "04_NME_Joinability_Audit_Log.md"
    },

    {
        "Evidence_ID": "E17",
        "Evidence_Category": "Joinability Limitation",
        "Evidence_Area": "Time Compatibility",
        "Related_Requirements": "R01; R02; R03; R04; R07",
        "Related_Questions": "Q1; Q3",
        "Evidence_Status": "REVIEW",
        "Final_Evidence":
            "Some NME datasets contain explicit FY2024-25 periods, "
            "while other datasets do not contain an explicit period "
            "field.",
        "Analytical_Implication":
            "Absence of an explicit period field should be treated as "
            "a review requirement rather than assumed temporal alignment.",
        "Primary_Source_Step": "Step 4",
        "Evidence_File":
            "04_NME_Joinability_Audit_Log.md"
    },

    # ========================================================
    # D. QUESTION FEASIBILITY
    # ========================================================

    {
        "Evidence_ID": "E18",
        "Evidence_Category": "Question Feasibility",
        "Evidence_Area": "Q1",
        "Related_Requirements":
            "R01; R02; R03; R04; R07; R11; R12; R13; R19; R21",
        "Related_Questions": "Q1",
        "Evidence_Status": "PARTIAL",
        "Final_Evidence":
            "NME supports the CME sector/state scale and economic-"
            "significance components of Q1, but does not provide "
            "shortage status, shortage severity, projected workforce "
            "demand or geographic workforce pressure.",
        "Analytical_Implication":
            "Q1 is PARTIAL using NME alone. NME should act as the "
            "CME exposure layer for later integration with external "
            "workforce-pressure data.",
        "Primary_Source_Step": "Step 5",
        "Evidence_File":
            "05_nme_persona3_question_feasibility.csv"
    },

    {
        "Evidence_ID": "E19",
        "Evidence_Category": "Question Feasibility",
        "Evidence_Area": "Q2",
        "Related_Requirements":
            "R08; R09; R11; R12; R15; R16; R17; R18; R21",
        "Related_Questions": "Q2",
        "Evidence_Status": "NOT FEASIBLE",
        "Final_Evidence":
            "NME lacks the occupation-level analytical spine required "
            "for Q2, including occupation exposure, shortage evidence "
            "and the three explicit shortage-driver categories.",
        "Analytical_Implication":
            "Q2 is NOT FEASIBLE using NME alone. NME can only provide "
            "supporting CME sector/economic context after external "
            "occupation analysis is completed.",
        "Primary_Source_Step": "Step 5",
        "Evidence_File":
            "05_nme_persona3_question_feasibility.csv"
    },

    {
        "Evidence_ID": "E20",
        "Evidence_Category": "Question Feasibility",
        "Evidence_Area": "Q3",
        "Related_Requirements":
            "R02; R03; R09; R10; R11; R12; R13; R18; R19; R20; R21",
        "Related_Questions": "Q3",
        "Evidence_Status": "PARTIAL",
        "Final_Evidence":
            "NME provides CME geography and organisational-scale "
            "context but lacks the workforce-pressure evidence needed "
            "to independently prioritise cross-CME workforce initiatives.",
        "Analytical_Implication":
            "Q3 is PARTIAL using NME alone. NME supports the exposure "
            "and reach side of prioritisation, while external workforce "
            "evidence is required for actual pressure and demand.",
        "Primary_Source_Step": "Step 5",
        "Evidence_File":
            "05_nme_persona3_question_feasibility.csv"
    },

    # ========================================================
    # E. EXTERNAL GAP SYNTHESIS
    # ========================================================

    {
        "Evidence_ID": "E21",
        "Evidence_Category": "External Gap Summary",
        "Evidence_Area": "External Requirement Set",
        "Related_Requirements":
            "R08; R09; R10; R11; R12; R13; R15; R16; R17; "
            "R18; R19; R20; R21",
        "Related_Questions": "Q1; Q2; Q3",
        "Evidence_Status": "13 GAPS",
        "Final_Evidence":
            "Step 6 consolidated the NME limitations into 13 unique "
            "external-data gaps: 12 MISSING and one PARTIAL.",
        "Analytical_Implication":
            "The later external-data workstream can be driven by a "
            "defined requirement register rather than open-ended searching.",
        "Primary_Source_Step": "Step 6",
        "Evidence_File":
            "06_nme_external_data_gap_register.csv"
    },

    {
        "Evidence_ID": "E22",
        "Evidence_Category": "External Gap Summary",
        "Evidence_Area": "Critical External Dependencies",
        "Related_Requirements":
            "R08; R09; R10; R11; R12; R13; R21",
        "Related_Questions": "Q1; Q2; Q3",
        "Evidence_Status": "CRITICAL",
        "Final_Evidence":
            "Seven Step 6 gaps are classified as CRITICAL: occupation, "
            "occupation-by-industry employment, occupation-by-geography, "
            "shortage status, shortage severity, projected workforce "
            "demand and industry classification crosswalk.",
        "Analytical_Implication":
            "These gaps form the main workforce and integration spine "
            "that must later be resolved before full Persona 3 analysis.",
        "Primary_Source_Step": "Step 6",
        "Evidence_File":
            "06_nme_external_data_gap_register.csv"
    },

    {
        "Evidence_ID": "E23",
        "Evidence_Category": "External Gap Summary",
        "Evidence_Area": "Derived Workforce Measures",
        "Related_Requirements": "R18; R19",
        "Related_Questions": "Q1; Q2; Q3",
        "Evidence_Status": "DERIVED",
        "Final_Evidence":
            "Cross-sector occupation coverage and geographic workforce "
            "pressure were classified as derived analytics rather than "
            "standalone external datasets.",
        "Analytical_Implication":
            "These measures should be calculated only after their "
            "underlying occupation, industry, geography, shortage and "
            "projection evidence has been sourced and standardised.",
        "Primary_Source_Step": "Step 6",
        "Evidence_File":
            "06_nme_external_data_gap_register.csv"
    },
]

result = pd.DataFrame(evidence_rows)

# ------------------------------------------------------------
# Validation
# ------------------------------------------------------------

expected_ids = [
    f"E{i:02d}"
    for i in range(1, 24)
]

evidence_count_pass = (
    len(result) == 23
)

evidence_sequence_pass = (
    result["Evidence_ID"].tolist()
    == expected_ids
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

question_evidence_pass = (
    result.loc[
        result["Evidence_ID"] == "E18",
        "Evidence_Status"
    ].iloc[0] == "PARTIAL"
    and
    result.loc[
        result["Evidence_ID"] == "E19",
        "Evidence_Status"
    ].iloc[0] == "NOT FEASIBLE"
    and
    result.loc[
        result["Evidence_ID"] == "E20",
        "Evidence_Status"
    ].iloc[0] == "PARTIAL"
)

external_gap_pass = (
    len(step6) == 13
    and
    (step6["Priority"] == "CRITICAL").sum() == 7
)

no_external_source_selection_pass = (
    not result["Final_Evidence"]
    .str.lower()
    .str.contains(
        r"\b(abs|jobs and skills australia|jsa)\b",
        regex=True
    )
    .any()
)

overall_pass = all(
    [
        step3_pass,
        step5_pass,
        step6_gap_count_pass,
        step6_status_count_pass,
        step6_priority_pass,
        step6_mode_pass,
        evidence_count_pass,
        evidence_sequence_pass,
        all_fields_populated_pass,
        question_evidence_pass,
        external_gap_pass,
        no_external_source_selection_pass,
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
print("=" * 108)
print("STEP 7A — NME FINAL FEASIBILITY EVIDENCE CONSOLIDATION")
print("=" * 108)

print()
print(
    result[
        [
            "Evidence_ID",
            "Evidence_Category",
            "Evidence_Area",
            "Evidence_Status",
            "Related_Questions",
        ]
    ].to_string(index=False)
)

print()
print("Evidence-category counts:")
print(
    result["Evidence_Category"]
    .value_counts()
    .to_string()
)

print()
print("Validated question feasibility:")
for q in ["Q1", "Q2", "Q3"]:
    print(
        q,
        "=",
        question_status.get(q)
    )

print()
print("Step 6 external-gap summary:")
print("Total gaps:", len(step6))
print(
    "CRITICAL:",
    (step6["Priority"] == "CRITICAL").sum()
)
print(
    "HIGH:",
    (step6["Priority"] == "HIGH").sum()
)
print(
    "MEDIUM:",
    (step6["Priority"] == "MEDIUM").sum()
)

print()
print("Validation:")

print(
    "Step 3 final requirement statuses preserved:",
    "PASS" if step3_pass else "FAIL"
)

print(
    "Step 5 Q1/Q2/Q3 feasibility preserved:",
    "PASS" if step5_pass else "FAIL"
)

print(
    "Step 6 contains exactly 13 gaps:",
    "PASS" if step6_gap_count_pass else "FAIL"
)

print(
    "Step 6 status structure 12 MISSING + 1 PARTIAL:",
    "PASS" if step6_status_count_pass else "FAIL"
)

print(
    "Step 6 priority structure 7/5/1:",
    "PASS" if step6_priority_pass else "FAIL"
)

print(
    "Step 6 derived/supplementary logic preserved:",
    "PASS" if step6_mode_pass else "FAIL"
)

print(
    "Exactly 23 consolidated evidence rows:",
    "PASS" if evidence_count_pass else "FAIL"
)

print(
    "Evidence sequence E01-E23:",
    "PASS" if evidence_sequence_pass else "FAIL"
)

print(
    "All evidence fields populated:",
    "PASS" if all_fields_populated_pass else "FAIL"
)

print(
    "Question evidence statuses correct:",
    "PASS" if question_evidence_pass else "FAIL"
)

print(
    "13 external gaps / 7 critical preserved:",
    "PASS" if external_gap_pass else "FAIL"
)

print(
    "No external source selected in Step 7A:",
    "PASS" if no_external_source_selection_pass else "FAIL"
)

print()
print(
    "STEP 7A VALIDATION:",
    "PASS" if overall_pass else "FAIL"
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NEXT: Step 7B will convert this validated evidence into "
    "the final question-level NME synthesis for Q1, Q2 and Q3."
)

if not overall_pass:
    sys.exit(1)
