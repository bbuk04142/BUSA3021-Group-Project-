from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 5A-3
# Persona 3 Q1 Final Feasibility Judgement
#
# Purpose:
#   Consolidate verified Q1 evidence from Step 5A-1 and 5A-2
#   and record the reviewed Business Analyst judgement for:
#
#   Q1 — Which sector/state has combined workforce pressure?
#
# IMPORTANT:
#   The final feasibility status is NOT calculated from a
#   numeric threshold. It is an explicit analytical judgement
#   based on whether the core components of the business
#   question are supported by NME.
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"

REQ_FILE = FEAS_DIR / "05a_q1_requirement_evidence.csv"
DATASET_FILE = FEAS_DIR / "05b_q1_dataset_evidence.csv"
JOIN_FILE = FEAS_DIR / "05b_q1_joinability_evidence.csv"

OUTPUT_FILE = FEAS_DIR / "05c_q1_final_feasibility.csv"

# ------------------------------------------------------------
# Load verified Step 5A evidence
# ------------------------------------------------------------

required_files = [
    REQ_FILE,
    DATASET_FILE,
    JOIN_FILE,
]

for path in required_files:
    if not path.exists():
        print(f"ERROR — required evidence file not found: {path}")
        sys.exit(1)

req = pd.read_csv(REQ_FILE)
datasets = pd.read_csv(DATASET_FILE)
joins = pd.read_csv(JOIN_FILE)

# ------------------------------------------------------------
# Validate requirement evidence
# ------------------------------------------------------------

required_req_columns = {
    "Question_ID",
    "Requirement_ID",
    "Requirement",
    "Q1_Role",
    "Step3_Final_Status",
}

missing_req_cols = required_req_columns - set(req.columns)

if missing_req_cols:
    print(
        "ERROR — requirement evidence missing columns:",
        sorted(missing_req_cols),
    )
    sys.exit(1)

expected_req_ids = [
    "R01",
    "R02",
    "R03",
    "R04",
    "R07",
    "R11",
    "R12",
    "R13",
    "R19",
    "R21",
]

req_ids_pass = (
    req["Requirement_ID"].tolist()
    == expected_req_ids
)

expected_status = {
    "R01": "FULL",
    "R02": "FULL",
    "R03": "FULL",
    "R04": "FULL",
    "R07": "FULL",
    "R11": "MISSING",
    "R12": "MISSING",
    "R13": "MISSING",
    "R19": "MISSING",
    "R21": "MISSING",
}

status_check = {
    row["Requirement_ID"]: row["Step3_Final_Status"]
    for _, row in req.iterrows()
}

requirement_status_pass = (
    status_check == expected_status
)

# ------------------------------------------------------------
# Validate dataset evidence
# ------------------------------------------------------------

required_dataset_columns = {
    "Dataset",
    "Q1_Analytical_Role",
    "Q1_Requirement_IDs",
}

missing_dataset_cols = (
    required_dataset_columns - set(datasets.columns)
)

if missing_dataset_cols:
    print(
        "ERROR — dataset evidence missing columns:",
        sorted(missing_dataset_cols),
    )
    sys.exit(1)

role_counts = (
    datasets["Q1_Analytical_Role"]
    .value_counts()
    .to_dict()
)

dataset_role_pass = (
    role_counts.get("PRIMARY", 0) == 7
    and role_counts.get("SUPPORTING", 0) == 2
    and role_counts.get("CONTEXT", 0) == 3
)

# ------------------------------------------------------------
# Validate joinability evidence
# ------------------------------------------------------------

required_join_columns = {
    "Join_ID",
    "Final_Joinability",
    "Q1_Join_Role",
}

missing_join_cols = (
    required_join_columns - set(joins.columns)
)

if missing_join_cols:
    print(
        "ERROR — joinability evidence missing columns:",
        sorted(missing_join_cols),
    )
    sys.exit(1)

expected_join_ids = ["J03", "J04", "J05"]

join_ids_pass = (
    joins["Join_ID"].tolist()
    == expected_join_ids
)

join_status_pass = (
    joins["Final_Joinability"]
    .eq("CONDITIONAL")
    .all()
)

# ------------------------------------------------------------
# Separate supported and missing Q1 components
# ------------------------------------------------------------

supported = req[
    req["Step3_Final_Status"] == "FULL"
].copy()

missing = req[
    req["Step3_Final_Status"] == "MISSING"
].copy()

supported_ids = supported["Requirement_ID"].tolist()
missing_ids = missing["Requirement_ID"].tolist()

# ------------------------------------------------------------
# Explicit BA judgement
# ------------------------------------------------------------
#
# This is deliberately NOT:
#   "5 FULL + 5 MISSING = PARTIAL"
#
# The judgement is based on the analytical role of the
# requirements:
#
# NME supports:
#   - sector
#   - state
#   - organisation scale
#   - economic scale
#   - CME employment exposure
#
# NME does not support:
#   - current shortage
#   - shortage severity
#   - projected workforce demand
#   - geographic workforce pressure
#
# Therefore NME can identify CME exposure and scale, but it
# cannot independently identify combined workforce pressure.
#
# External workforce data is required to complete Q1.
# ------------------------------------------------------------

FINAL_STATUS = "PARTIAL"

NME_SUPPORTED_COMPONENT = (
    "NME provides the CME-side exposure layer required for Q1, "
    "including Industry/Sector, State/Territory, organisation count, "
    "turnover/revenue and CME employment."
)

NME_MISSING_COMPONENT = (
    "NME does not provide the workforce-pressure layer required for "
    "Q1, including shortage status, shortage severity, projected "
    "workforce demand and geographic workforce pressure."
)

JOINABILITY_LIMITATION = (
    "Relevant NME joins are conditional. State and Industry overview "
    "measures can be connected to State×Industry Top100 turnover, "
    "but the key joins include 1:M relationships, scope differences "
    "and incomplete geographic coverage. Repeated higher-level "
    "measures must not be aggregated after joining."
)

INTEGRATION_LIMITATION = (
    "NME does not provide an explicit industry classification "
    "crosswalk for integration with external workforce datasets."
)

FINAL_RATIONALE = (
    "Q1 is PARTIAL because NME can identify where CME economic and "
    "employment exposure is concentrated by sector and state, but "
    "it cannot independently determine where combined workforce "
    "pressure exists. The core workforce-pressure indicators must "
    "be sourced externally and then integrated with the NME "
    "exposure layer."
)

EXTERNAL_DATA_REQUIRED = (
    "Yes — external workforce shortage, shortage severity, "
    "workforce projection and geographic workforce-pressure data "
    "are required. An industry classification crosswalk will also "
    "be required for reliable integration."
)

NME_ROLE_IN_Q1 = (
    "Internal CME exposure and scale layer for later integration "
    "with external workforce-pressure data."
)

# ------------------------------------------------------------
# Build final Q1 feasibility record
# ------------------------------------------------------------

result = pd.DataFrame(
    [
        {
            "Question_ID": "Q1",
            "Question": (
                "Which sector/state has combined workforce pressure?"
            ),
            "Final_NME_Feasibility": FINAL_STATUS,
            "Supported_Requirement_IDs": "; ".join(supported_ids),
            "Missing_Requirement_IDs": "; ".join(missing_ids),
            "NME_Supported_Component": NME_SUPPORTED_COMPONENT,
            "NME_Missing_Component": NME_MISSING_COMPONENT,
            "Joinability_Limitation": JOINABILITY_LIMITATION,
            "Integration_Limitation": INTEGRATION_LIMITATION,
            "External_Data_Required": EXTERNAL_DATA_REQUIRED,
            "NME_Role_in_Final_Analysis": NME_ROLE_IN_Q1,
            "Final_Rationale": FINAL_RATIONALE,
            "Primary_Dataset_Count": role_counts.get("PRIMARY", 0),
            "Supporting_Dataset_Count": role_counts.get("SUPPORTING", 0),
            "Context_Dataset_Count": role_counts.get("CONTEXT", 0),
            "Relevant_Join_IDs": "; ".join(
                joins["Join_ID"].tolist()
            ),
            "Evidence_Files": (
                "05a_q1_requirement_evidence.csv | "
                "05b_q1_dataset_evidence.csv | "
                "05b_q1_joinability_evidence.csv"
            ),
        }
    ]
)

# ------------------------------------------------------------
# Final validation
# ------------------------------------------------------------

supported_expected = {
    "R01",
    "R02",
    "R03",
    "R04",
    "R07",
}

missing_expected = {
    "R11",
    "R12",
    "R13",
    "R19",
    "R21",
}

supported_pass = set(supported_ids) == supported_expected
missing_pass = set(missing_ids) == missing_expected

final_status_pass = (
    result.loc[0, "Final_NME_Feasibility"]
    == "PARTIAL"
)

overall_pass = all(
    [
        req_ids_pass,
        requirement_status_pass,
        dataset_role_pass,
        join_ids_pass,
        join_status_pass,
        supported_pass,
        missing_pass,
        final_status_pass,
    ]
)

# ------------------------------------------------------------
# Save final Q1 feasibility record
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
print("STEP 5A-3 — Q1 FINAL NME FEASIBILITY JUDGEMENT")
print("=" * 78)

print()
print("Question:")
print("Q1 — Which sector/state has combined workforce pressure?")

print()
print("Supported by NME:")
for _, row in supported.iterrows():
    print(
        f"  {row['Requirement_ID']} — "
        f"{row['Requirement']}"
    )

print()
print("Missing from NME:")
for _, row in missing.iterrows():
    print(
        f"  {row['Requirement_ID']} — "
        f"{row['Requirement']}"
    )

print()
print("Q1-relevant NME datasets:")
print("  PRIMARY   :", role_counts.get("PRIMARY", 0))
print("  SUPPORTING:", role_counts.get("SUPPORTING", 0))
print("  CONTEXT   :", role_counts.get("CONTEXT", 0))

print()
print("Q1-relevant verified joins:")
for _, row in joins.iterrows():
    print(
        f"  {row['Join_ID']} — "
        f"{row['Final_Joinability']} "
        f"({row['Q1_Join_Role']})"
    )

print()
print("-" * 78)
print("FINAL NME FEASIBILITY FOR Q1:", FINAL_STATUS)
print("-" * 78)

print()
print("Reason:")
print(FINAL_RATIONALE)

print()
print("NME role:")
print(NME_ROLE_IN_Q1)

print()
print("External data required:")
print(EXTERNAL_DATA_REQUIRED)

print()
print("Validation:")
print(
    "Q1 requirement IDs:",
    "PASS" if req_ids_pass else "FAIL",
)
print(
    "Step 3 statuses preserved:",
    "PASS" if requirement_status_pass else "FAIL",
)
print(
    "Dataset role evidence:",
    "PASS" if dataset_role_pass else "FAIL",
)
print(
    "Q1 joins J03/J04/J05:",
    "PASS" if join_ids_pass else "FAIL",
)
print(
    "Joinability statuses preserved:",
    "PASS" if join_status_pass else "FAIL",
)
print(
    "Supported requirement set:",
    "PASS" if supported_pass else "FAIL",
)
print(
    "Missing requirement set:",
    "PASS" if missing_pass else "FAIL",
)
print(
    "Final Q1 judgement recorded:",
    "PASS" if final_status_pass else "FAIL",
)

print()
print(
    "STEP 5A-3 VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NOTE — PARTIAL is an explicit reviewed BA judgement, "
    "not a score calculated from the number of available "
    "or missing requirements."
)

if not overall_pass:
    sys.exit(1)
