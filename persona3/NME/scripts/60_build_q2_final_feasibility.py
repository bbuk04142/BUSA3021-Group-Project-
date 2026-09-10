from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 5B-3
# Q2 Final Feasibility Judgement
#
# Source-of-truth question:
# Which occupations create the most widespread workforce risk
# across multiple CME sectors, and are these shortages primarily
# associated with training, suitability or employee-retention gaps?
#
# Purpose:
#   Consolidate verified Step 5B-1 and Step 5B-2 evidence and
#   record the reviewed Business Analyst feasibility judgement
#   for NME's ability to support Persona 3 Question 2.
#
# IMPORTANT:
#   The final status below is an explicit reviewed BA judgement.
#   It is not generated from a simplistic numeric scoring rule.
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"

REQ_FILE = FEAS_DIR / "05d_q2_requirement_evidence.csv"
DATASET_FILE = FEAS_DIR / "05e_q2_context_dataset_evidence.csv"
JOIN_FILE = FEAS_DIR / "05e_q2_integration_join_evidence.csv"

OUTPUT_FILE = FEAS_DIR / "05f_q2_final_feasibility.csv"

# ------------------------------------------------------------
# Load verified evidence
# ------------------------------------------------------------

for path in [REQ_FILE, DATASET_FILE, JOIN_FILE]:
    if not path.exists():
        print(f"ERROR — required evidence file not found: {path}")
        sys.exit(1)

req = pd.read_csv(REQ_FILE)
datasets = pd.read_csv(DATASET_FILE)
joins = pd.read_csv(JOIN_FILE)

# ------------------------------------------------------------
# Validate Step 5B-1 requirement evidence
# ------------------------------------------------------------

expected_ids = [
    "R08",
    "R09",
    "R11",
    "R12",
    "R15",
    "R16",
    "R17",
    "R18",
    "R21",
]

requirement_ids_pass = (
    req["Requirement_ID"].tolist() == expected_ids
)

all_missing_pass = (
    req["Step3_Final_Status"]
    .eq("MISSING")
    .all()
)

expected_missing_set = set(expected_ids)

actual_missing_set = set(
    req.loc[
        req["Step3_Final_Status"] == "MISSING",
        "Requirement_ID"
    ]
)

missing_set_pass = (
    actual_missing_set == expected_missing_set
)

# ------------------------------------------------------------
# Validate Step 5B-2 dataset evidence
# ------------------------------------------------------------

required_dataset_columns = {
    "Dataset",
    "Q2_Analytical_Role",
    "Direct_Q2_Core_Support",
}

missing_dataset_cols = (
    required_dataset_columns
    - set(datasets.columns)
)

if missing_dataset_cols:
    print(
        "ERROR — Q2 dataset evidence missing columns:",
        sorted(missing_dataset_cols),
    )
    sys.exit(1)

primary_count = (
    datasets["Q2_Analytical_Role"]
    .eq("PRIMARY")
    .sum()
)

supporting_count = (
    datasets["Q2_Analytical_Role"]
    .eq("SUPPORTING")
    .sum()
)

context_count = (
    datasets["Q2_Analytical_Role"]
    .eq("CONTEXT")
    .sum()
)

dataset_roles_pass = (
    len(datasets) == 7
    and primary_count == 0
    and supporting_count == 4
    and context_count == 3
)

no_direct_core_support_pass = (
    datasets["Direct_Q2_Core_Support"]
    .eq("NO")
    .all()
)

# ------------------------------------------------------------
# Validate Step 5B-2 join evidence
# ------------------------------------------------------------

expected_join_ids = ["J05", "J06"]

join_ids_pass = (
    joins["Join_ID"].tolist()
    == expected_join_ids
)

join_status_pass = True

if "Final_Joinability" in joins.columns:
    join_status_pass = (
        joins["Final_Joinability"]
        .eq("CONDITIONAL")
        .all()
    )

# ------------------------------------------------------------
# Explicit reviewed BA judgement
# ------------------------------------------------------------

FINAL_STATUS = "NOT FEASIBLE"

FINAL_JUDGEMENT = (
    "NME cannot independently answer Q2 because the core analytical "
    "spine required by the question is absent. It does not provide a "
    "general occupation dimension, occupation-by-industry employment, "
    "occupation shortage status, shortage severity, or evidence that "
    "distinguishes training, suitability and employee-retention gaps. "
    "Therefore, NME cannot identify which occupations create the most "
    "widespread workforce risk across multiple CME sectors or determine "
    "the primary drivers of those shortages."
)

NME_ROLE = (
    "Supporting CME sector, organisation-scale, economic-significance "
    "and employment context only. NME may be used after external "
    "occupation and shortage analysis to interpret the significance of "
    "identified workforce risks across CME sectors, but it is not the "
    "primary analytical source for Q2."
)

EXTERNAL_DATA_REQUIRED = (
    "Yes — occupation-level workforce data are required externally, "
    "including occupation-by-industry employment or exposure, shortage "
    "status and severity, and evidence on training/qualification gaps, "
    "worker suitability gaps and employee-retention gaps. A reliable "
    "industry classification crosswalk is also required to integrate "
    "external workforce data with NME CME sector classifications."
)

CORE_ABSENCE = (
    "R08 Occupation; "
    "R09 Occupation × Industry Employment; "
    "R11 Shortage Status; "
    "R12 Shortage Severity; "
    "R15 Training / Qualification Gap; "
    "R16 Suitability Gap; "
    "R17 Retention / Staff Turnover; "
    "R18 Cross-sector Occupation Coverage; "
    "R21 Industry Classification Crosswalk"
)

SUPPORTING_DATASETS = "; ".join(
    datasets.loc[
        datasets["Q2_Analytical_Role"] == "SUPPORTING",
        "Dataset"
    ].tolist()
)

CONTEXT_DATASETS = "; ".join(
    datasets.loc[
        datasets["Q2_Analytical_Role"] == "CONTEXT",
        "Dataset"
    ].tolist()
)

INTEGRATION_EVIDENCE = (
    "J05 and J06 remain CONDITIONAL. Internal NME industry-label "
    "alignment cannot be assumed across all datasets, so external "
    "occupation-by-industry data will require an explicit industry "
    "crosswalk before integration."
)

# ------------------------------------------------------------
# Build final record
# ------------------------------------------------------------

result = pd.DataFrame(
    [
        {
            "Question_ID": "Q2",
            "Question": (
                "Which occupations create the most widespread workforce "
                "risk across multiple CME sectors, and are these shortages "
                "primarily associated with training, suitability or "
                "employee-retention gaps?"
            ),
            "NME_Final_Feasibility": FINAL_STATUS,
            "Final_Judgement": FINAL_JUDGEMENT,
            "NME_Analytical_Role": NME_ROLE,
            "External_Data_Required": EXTERNAL_DATA_REQUIRED,
            "Missing_Core_Requirements": CORE_ABSENCE,
            "Direct_Q2_Primary_Datasets": primary_count,
            "Supporting_Dataset_Count": supporting_count,
            "Context_Dataset_Count": context_count,
            "Supporting_Datasets": SUPPORTING_DATASETS,
            "Context_Datasets": CONTEXT_DATASETS,
            "Integration_Evidence": INTEGRATION_EVIDENCE,
        }
    ]
)

# ------------------------------------------------------------
# Final validation
# ------------------------------------------------------------

final_status_pass = (
    result.loc[0, "NME_Final_Feasibility"]
    == "NOT FEASIBLE"
)

final_judgement_recorded_pass = (
    isinstance(
        result.loc[0, "Final_Judgement"],
        str
    )
    and len(
        result.loc[0, "Final_Judgement"].strip()
    ) > 0
)

external_requirement_recorded_pass = (
    isinstance(
        result.loc[0, "External_Data_Required"],
        str
    )
    and result.loc[
        0,
        "External_Data_Required"
    ].startswith("Yes")
)

overall_pass = all(
    [
        requirement_ids_pass,
        all_missing_pass,
        missing_set_pass,
        dataset_roles_pass,
        no_direct_core_support_pass,
        join_ids_pass,
        join_status_pass,
        final_status_pass,
        final_judgement_recorded_pass,
        external_requirement_recorded_pass,
    ]
)

# ------------------------------------------------------------
# Save final Q2 feasibility record
# ------------------------------------------------------------

result.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig",
)

# ------------------------------------------------------------
# Console report
# ------------------------------------------------------------

print()
print("=" * 78)
print("STEP 5B-3 — Q2 FINAL FEASIBILITY JUDGEMENT")
print("=" * 78)

print()
print("Source-of-truth Question:")
print(result.loc[0, "Question"])

print()
print("Verified evidence:")
print(f"Q2 requirements checked : {len(req)}")
print(f"Missing requirements    : {len(actual_missing_set)}")
print(f"PRIMARY NME datasets    : {primary_count}")
print(f"SUPPORTING datasets     : {supporting_count}")
print(f"CONTEXT datasets        : {context_count}")
print("Relevant Step 4 joins   : J05, J06")

print()
print("FINAL NME Q2 FEASIBILITY:")
print(FINAL_STATUS)

print()
print("BA judgement:")
print(FINAL_JUDGEMENT)

print()
print("NME role:")
print(NME_ROLE)

print()
print("External data required:")
print(EXTERNAL_DATA_REQUIRED)

print()
print("Validation:")
print(
    "Q2 requirement IDs:",
    "PASS" if requirement_ids_pass else "FAIL",
)

print(
    "All Q2 requirements MISSING:",
    "PASS" if all_missing_pass else "FAIL",
)

print(
    "Missing requirement set:",
    "PASS" if missing_set_pass else "FAIL",
)

print(
    "Q2 dataset roles:",
    "PASS" if dataset_roles_pass else "FAIL",
)

print(
    "No direct Q2 core-support dataset:",
    "PASS" if no_direct_core_support_pass else "FAIL",
)

print(
    "J05/J06 evidence preserved:",
    "PASS" if join_ids_pass else "FAIL",
)

print(
    "Joinability statuses preserved:",
    "PASS" if join_status_pass else "FAIL",
)

print(
    "Final status = NOT FEASIBLE:",
    "PASS" if final_status_pass else "FAIL",
)

print(
    "BA judgement recorded:",
    "PASS" if final_judgement_recorded_pass else "FAIL",
)

print(
    "External data requirement recorded:",
    "PASS" if external_requirement_recorded_pass else "FAIL",
)

print()
print(
    "STEP 5B-3 VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NOTE — NOT FEASIBLE means NME alone cannot provide the "
    "core analytical evidence needed to answer Q2. It does not "
    "mean NME has no contextual value for the later integrated analysis."
)

if not overall_pass:
    sys.exit(1)
