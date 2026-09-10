from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 7B
# Persona 3 Question-Level Final NME Synthesis
#
# Purpose:
#   Convert validated Step 7A evidence into the final
#   question-level assessment of NME for Q1, Q2 and Q3.
#
# IMPORTANT:
#   - No new source discovery
#   - No external data acquisition
#   - No new feasibility classification
#   - Preserve the validated Step 5 question statuses
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"

EVIDENCE_FILE = (
    FEAS_DIR
    / "07a_nme_final_feasibility_evidence.csv"
)

STEP5_FILE = (
    FEAS_DIR
    / "05_nme_persona3_question_feasibility.csv"
)

OUTPUT_FILE = (
    FEAS_DIR
    / "07b_nme_persona3_final_question_synthesis.csv"
)

# ------------------------------------------------------------
# Required files
# ------------------------------------------------------------

required_files = [
    EVIDENCE_FILE,
    STEP5_FILE,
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

evidence = pd.read_csv(
    EVIDENCE_FILE,
    keep_default_na=False
)

step5 = pd.read_csv(
    STEP5_FILE,
    keep_default_na=False
)

# ------------------------------------------------------------
# Validate Step 7A structure
# ------------------------------------------------------------

required_evidence_cols = {
    "Evidence_ID",
    "Evidence_Category",
    "Evidence_Area",
    "Evidence_Status",
    "Final_Evidence",
    "Analytical_Implication",
}

missing = required_evidence_cols - set(evidence.columns)

if missing:
    print("ERROR — Step 7A file missing columns:")
    print(sorted(missing))
    sys.exit(1)

expected_evidence_ids = [
    f"E{i:02d}"
    for i in range(1, 24)
]

step7a_structure_pass = (
    evidence["Evidence_ID"].tolist()
    == expected_evidence_ids
)

# ------------------------------------------------------------
# Validate Step 5 question statuses
# ------------------------------------------------------------

if "Question_ID" not in step5.columns:
    print("ERROR — Step 5 file missing Question_ID.")
    sys.exit(1)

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

step5_status_pass = (
    question_status == expected_question_status
)

# ------------------------------------------------------------
# Verify question evidence from Step 7A
# ------------------------------------------------------------

expected_question_evidence = {
    "E18": ("Q1", "PARTIAL"),
    "E19": ("Q2", "NOT FEASIBLE"),
    "E20": ("Q3", "PARTIAL"),
}

question_evidence_pass = True

for evidence_id, (area, status) in expected_question_evidence.items():

    rows = evidence[
        evidence["Evidence_ID"] == evidence_id
    ]

    if len(rows) != 1:
        question_evidence_pass = False
        continue

    row = rows.iloc[0]

    if (
        row["Evidence_Area"] != area
        or
        row["Evidence_Status"] != status
    ):
        question_evidence_pass = False

# ------------------------------------------------------------
# Official Persona 3 question wording
# ------------------------------------------------------------

Q1 = (
    "Which Australian CME sectors and states face the greatest "
    "combined workforce pressure, considering occupation shortages, "
    "projected employment growth and the number and economic "
    "significance of CMEs operating in each sector?"
)

Q2 = (
    "Which occupations create the most widespread workforce risk "
    "across multiple CME sectors, and are these shortages primarily "
    "associated with training, suitability or employee-retention gaps?"
)

Q3 = (
    "Where should BCCM prioritise cross-CME workforce initiatives, "
    "based on shortage severity, geographic overlap, projected demand "
    "and the number of potentially affected organisations?"
)

# ------------------------------------------------------------
# Final reviewed synthesis
#
# These assessments preserve the Step 5 feasibility decisions.
# They do not introduce new source evidence.
# ------------------------------------------------------------

rows = [

    # ========================================================
    # Q1
    # ========================================================

    {
        "Question_ID": "Q1",

        "Strategic_Question": Q1,

        "Final_NME_Feasibility": "PARTIAL",

        "NME_Directly_Supports":
            "CME industry/sector, state/territory, organisation count, "
            "turnover/revenue, economic scale and CME employment context.",

        "NME_Cannot_Provide":
            "Occupation shortage status, shortage severity, projected "
            "workforce demand, geographic workforce pressure and a "
            "standard industry classification crosswalk.",

        "NME_Analytical_Role":
            "CME exposure and economic-significance layer.",

        "Integration_Requirement":
            "External occupation shortage, shortage severity, workforce "
            "projection and geographic workforce-pressure evidence must "
            "be integrated with NME using compatible industry, geography "
            "and time definitions.",

        "Final_BA_Judgement":
            "NME is important for identifying where CME organisations "
            "and economic activity are concentrated, but it cannot "
            "independently identify which sectors and states face the "
            "greatest combined workforce pressure. Q1 therefore remains "
            "PARTIAL using NME alone.",

        "Key_Limitation":
            "CME concentration is not equivalent to workforce pressure. "
            "High organisation count, turnover or employment does not "
            "demonstrate that a sector or state is experiencing an "
            "occupation shortage.",

        "Step7A_Evidence":
            "E01; E02; E03; E04; E05; E07; E08; E10; "
            "E12; E13; E14; E15; E16; E17; E18; E21; E22; E23"
    },

    # ========================================================
    # Q2
    # ========================================================

    {
        "Question_ID": "Q2",

        "Strategic_Question": Q2,

        "Final_NME_Feasibility": "NOT FEASIBLE",

        "NME_Directly_Supports":
            "Supporting CME sector, organisational scale, economic "
            "significance and employment context only.",

        "NME_Cannot_Provide":
            "A general occupation dimension, occupation-by-industry "
            "employment, occupation shortage status and severity, "
            "cross-sector occupation coverage, and evidence distinguishing "
            "training, suitability and employee-retention gaps.",

        "NME_Analytical_Role":
            "Supporting CME context after external occupation-level "
            "workforce analysis has identified the actual workforce risks.",

        "Integration_Requirement":
            "Occupation-level external workforce evidence is required, "
            "including occupation exposure by industry, shortage evidence, "
            "shortage severity and the three shortage-driver categories. "
            "An industry classification crosswalk is also required.",

        "Final_BA_Judgement":
            "The analytical spine of Q2 is absent from NME. NME cannot "
            "identify the occupations creating widespread workforce risk "
            "across CME sectors or determine whether those shortages are "
            "primarily associated with training, suitability or retention. "
            "Q2 is therefore NOT FEASIBLE using NME alone.",

        "Key_Limitation":
            "Leadership-role information in NME must not be treated as a "
            "general occupation dataset, and general CME employment totals "
            "cannot be used to infer occupation-level shortages.",

        "Step7A_Evidence":
            "E06; E07; E09; E12; E16; E19; E21; E22; E23"
    },

    # ========================================================
    # Q3
    # ========================================================

    {
        "Question_ID": "Q3",

        "Strategic_Question": Q3,

        "Final_NME_Feasibility": "PARTIAL",

        "NME_Directly_Supports":
            "CME geography, organisation count, organisational scale, "
            "economic context and selected employment context.",

        "NME_Cannot_Provide":
            "Occupation-level geographic overlap, shortage severity, "
            "projected workforce demand, cross-sector occupation coverage "
            "or complete intervention-feasibility evidence.",

        "NME_Analytical_Role":
            "CME geography, scale and potential intervention-reach layer.",

        "Integration_Requirement":
            "External workforce evidence must identify where severe and "
            "growing workforce risks overlap geographically and across "
            "sectors before NME organisation-scale evidence can be used "
            "to support prioritisation.",

        "Final_BA_Judgement":
            "NME can indicate where CME organisations and economic activity "
            "are concentrated, which is useful for estimating potential "
            "reach. However, it cannot independently determine where "
            "workforce initiatives should be prioritised because the core "
            "workforce-pressure criteria are missing. Q3 therefore remains "
            "PARTIAL using NME alone.",

        "Key_Limitation":
            "NME organisation counts are CME scale measures. They do not "
            "directly represent the number of organisations affected by a "
            "specific workforce shortage. Potentially affected organisations "
            "can only be estimated after external workforce risk is mapped "
            "to compatible CME industry and geographic categories.",

        "Step7A_Evidence":
            "E02; E03; E04; E05; E06; E07; E08; E10; E11; E12; "
            "E13; E14; E15; E16; E17; E20; E21; E22; E23"
    },
]

result = pd.DataFrame(rows)

# ------------------------------------------------------------
# Validation
# ------------------------------------------------------------

question_order_pass = (
    result["Question_ID"].tolist()
    == ["Q1", "Q2", "Q3"]
)

final_status_pass = (
    dict(
        zip(
            result["Question_ID"],
            result["Final_NME_Feasibility"]
        )
    )
    == expected_question_status
)

official_wording_pass = (
    result.loc[
        result["Question_ID"] == "Q1",
        "Strategic_Question"
    ].iloc[0] == Q1
    and
    result.loc[
        result["Question_ID"] == "Q2",
        "Strategic_Question"
    ].iloc[0] == Q2
    and
    result.loc[
        result["Question_ID"] == "Q3",
        "Strategic_Question"
    ].iloc[0] == Q3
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

q1_role_pass = (
    "exposure"
    in result.loc[
        result["Question_ID"] == "Q1",
        "NME_Analytical_Role"
    ].iloc[0].lower()
)

q2_role_pass = (
    "supporting"
    in result.loc[
        result["Question_ID"] == "Q2",
        "NME_Analytical_Role"
    ].iloc[0].lower()
)

q3_affected_org_control_pass = (
    "do not directly represent"
    in result.loc[
        result["Question_ID"] == "Q3",
        "Key_Limitation"
    ].iloc[0].lower()
)

q2_driver_control_pass = all(
    term in result.loc[
        result["Question_ID"] == "Q2",
        "NME_Cannot_Provide"
    ].iloc[0].lower()
    for term in [
        "training",
        "suitability",
        "employee-retention"
    ]
)

no_recruitment_difficulty_in_q2_pass = (
    "recruitment difficulty"
    not in result.loc[
        result["Question_ID"] == "Q2"
    ].astype(str).agg(" ".join, axis=1).iloc[0].lower()
)

no_full_claim_pass = (
    "FULL"
    not in set(
        result["Final_NME_Feasibility"]
    )
)

overall_pass = all(
    [
        step7a_structure_pass,
        step5_status_pass,
        question_evidence_pass,
        question_order_pass,
        final_status_pass,
        official_wording_pass,
        all_fields_populated_pass,
        q1_role_pass,
        q2_role_pass,
        q3_affected_org_control_pass,
        q2_driver_control_pass,
        no_recruitment_difficulty_in_q2_pass,
        no_full_claim_pass,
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
# Console output
# ------------------------------------------------------------

print()
print("=" * 112)
print("STEP 7B — PERSONA 3 FINAL QUESTION-LEVEL NME SYNTHESIS")
print("=" * 112)

for _, row in result.iterrows():

    print()
    print("-" * 112)

    print(
        row["Question_ID"],
        "—",
        row["Final_NME_Feasibility"]
    )

    print()
    print("QUESTION:")
    print(row["Strategic_Question"])

    print()
    print("NME DIRECTLY SUPPORTS:")
    print(row["NME_Directly_Supports"])

    print()
    print("NME CANNOT PROVIDE:")
    print(row["NME_Cannot_Provide"])

    print()
    print("NME ANALYTICAL ROLE:")
    print(row["NME_Analytical_Role"])

    print()
    print("FINAL BA JUDGEMENT:")
    print(row["Final_BA_Judgement"])

    print()
    print("KEY LIMITATION:")
    print(row["Key_Limitation"])

print()
print("=" * 112)
print("VALIDATION")
print("=" * 112)

checks = [
    (
        "Step 7A evidence structure preserved",
        step7a_structure_pass
    ),
    (
        "Step 5 feasibility statuses preserved",
        step5_status_pass
    ),
    (
        "Step 7A Q1/Q2/Q3 evidence preserved",
        question_evidence_pass
    ),
    (
        "Question order Q1-Q3",
        question_order_pass
    ),
    (
        "Final statuses PARTIAL / NOT FEASIBLE / PARTIAL",
        final_status_pass
    ),
    (
        "Official Persona 3 question wording preserved",
        official_wording_pass
    ),
    (
        "All final synthesis fields populated",
        all_fields_populated_pass
    ),
    (
        "Q1 defined as CME exposure role",
        q1_role_pass
    ),
    (
        "Q2 defined as supporting-context role",
        q2_role_pass
    ),
    (
        "Q3 affected-organisation interpretation controlled",
        q3_affected_org_control_pass
    ),
    (
        "Q2 explicit training/suitability/retention drivers preserved",
        q2_driver_control_pass
    ),
    (
        "Recruitment difficulty not substituted for Q2 drivers",
        no_recruitment_difficulty_in_q2_pass
    ),
    (
        "No question incorrectly classified FULL",
        no_full_claim_pass
    ),
]

for label, passed in checks:
    print(
        f"{label}:",
        "PASS" if passed else "FAIL"
    )

print()
print(
    "STEP 7B VALIDATION:",
    "PASS" if overall_pass else "FAIL"
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NEXT: Step 7C will define the overall analytical role, "
    "strengths, limitations and final fitness-for-purpose "
    "position of NME across Persona 3."
)

if not overall_pass:
    sys.exit(1)

