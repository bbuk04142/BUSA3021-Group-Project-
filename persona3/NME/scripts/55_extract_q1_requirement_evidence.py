from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 5A-1
# Q1 Requirement Evidence Extraction
#
# Purpose:
#   Validate the requirements mapped to Persona 3 Question 1
#   against the verified Step 2 and Step 3 feasibility outputs.
#
# This script does NOT make the final Q1 feasibility judgement.
# ============================================================

ROOT = Path("persona3/NME")

STEP2_FILE = ROOT / "feasibility" / "02_persona3_data_requirements.csv"
STEP3_FILE = ROOT / "feasibility" / "03_nme_granularity_audit.csv"

OUTPUT_FILE = (
    ROOT
    / "feasibility"
    / "05a_q1_requirement_evidence.csv"
)

# ------------------------------------------------------------
# Q1 requirement mapping
# ------------------------------------------------------------

Q1_REQUIREMENTS = [
    ("R01", "CORE", "Industry / sector dimension"),
    ("R02", "CORE", "State / territory dimension"),
    ("R03", "SUPPORTING", "CME organisation scale"),
    ("R04", "SUPPORTING", "CME economic scale"),
    ("R07", "CORE", "CME workforce exposure"),
    ("R11", "CORE", "Current workforce shortage status"),
    ("R12", "CORE", "Current workforce shortage severity"),
    ("R13", "CORE", "Projected workforce demand"),
    ("R19", "CORE", "Geographic workforce pressure"),
    (
        "R21",
        "INTEGRATION",
        "Industry classification crosswalk for external workforce integration",
    ),
]

# ------------------------------------------------------------
# Load verified Step 2 / Step 3 evidence
# ------------------------------------------------------------

for path in [STEP2_FILE, STEP3_FILE]:
    if not path.exists():
        print(f"ERROR — required file not found: {path}")
        sys.exit(1)

step2 = pd.read_csv(STEP2_FILE)
step3 = pd.read_csv(STEP3_FILE)

required_step2_columns = {
    "Requirement_ID",
    "Requirement",
}

required_step3_columns = {
    "Requirement_ID",
    "Requirement",
    "Final_Status",
    "Available_Evidence",
    "Granularity_Result",
    "Limitation",
    "Rationale",
    "Evidence_Files",
}

missing_step2 = required_step2_columns - set(step2.columns)
missing_step3 = required_step3_columns - set(step3.columns)

if missing_step2:
    print(
        "ERROR — Step 2 missing required columns:",
        sorted(missing_step2),
    )
    sys.exit(1)

if missing_step3:
    print(
        "ERROR — Step 3 missing required columns:",
        sorted(missing_step3),
    )
    sys.exit(1)

# ------------------------------------------------------------
# Validate Requirement_ID uniqueness
# ------------------------------------------------------------

if step2["Requirement_ID"].duplicated().any():
    print("ERROR — duplicate Requirement_ID found in Step 2.")
    sys.exit(1)

if step3["Requirement_ID"].duplicated().any():
    print("ERROR — duplicate Requirement_ID found in Step 3.")
    sys.exit(1)

step2_ids = set(step2["Requirement_ID"])
step3_ids = set(step3["Requirement_ID"])

q1_ids = [item[0] for item in Q1_REQUIREMENTS]

missing_from_step2 = [rid for rid in q1_ids if rid not in step2_ids]
missing_from_step3 = [rid for rid in q1_ids if rid not in step3_ids]

if missing_from_step2:
    print(
        "ERROR — Q1 requirements missing from Step 2:",
        missing_from_step2,
    )
    sys.exit(1)

if missing_from_step3:
    print(
        "ERROR — Q1 requirements missing from Step 3:",
        missing_from_step3,
    )
    sys.exit(1)

# ------------------------------------------------------------
# Build Q1 evidence table
# ------------------------------------------------------------

rows = []

for requirement_id, q1_role, q1_reason in Q1_REQUIREMENTS:

    s2 = step2.loc[
        step2["Requirement_ID"] == requirement_id
    ].iloc[0]

    s3 = step3.loc[
        step3["Requirement_ID"] == requirement_id
    ].iloc[0]

    step2_name = str(s2["Requirement"]).strip()
    step3_name = str(s3["Requirement"]).strip()

    name_match = step2_name == step3_name

    rows.append(
        {
            "Question_ID": "Q1",
            "Requirement_ID": requirement_id,
            "Requirement": step3_name,
            "Q1_Role": q1_role,
            "Q1_Reason": q1_reason,
            "Step2_Step3_Name_Match": name_match,
            "Step3_Final_Status": s3["Final_Status"],
            "Available_Evidence": s3["Available_Evidence"],
            "Granularity_Result": s3["Granularity_Result"],
            "Limitation": s3["Limitation"],
            "Rationale": s3["Rationale"],
            "Evidence_Files": s3["Evidence_Files"],
        }
    )

result = pd.DataFrame(rows)

# ------------------------------------------------------------
# Validation
# ------------------------------------------------------------

expected_order = q1_ids

order_pass = (
    result["Requirement_ID"].tolist()
    == expected_order
)

row_count_pass = len(result) == len(Q1_REQUIREMENTS)

name_match_pass = result[
    "Step2_Step3_Name_Match"
].all()

valid_statuses = {
    "FULL",
    "PARTIAL",
    "DERIVABLE",
    "MISSING",
}

status_pass = set(
    result["Step3_Final_Status"].dropna().unique()
).issubset(valid_statuses)

# ------------------------------------------------------------
# Save evidence
# ------------------------------------------------------------

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True,
)

result.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig",
)

# ------------------------------------------------------------
# Console report
# ------------------------------------------------------------

print()
print("=" * 72)
print("STEP 5A-1 — Q1 REQUIREMENT EVIDENCE EXTRACTION")
print("=" * 72)

print()
print("Question:")
print("Q1 — Which sector/state has combined workforce pressure?")

print()
print("Q1 requirements checked:", len(result))

print()
print("Requirement status:")
print(
    result[
        [
            "Requirement_ID",
            "Requirement",
            "Q1_Role",
            "Step3_Final_Status",
        ]
    ].to_string(index=False)
)

print()
print("Status counts:")
print(
    result["Step3_Final_Status"]
    .value_counts()
    .to_string()
)

print()
print("Validation:")
print(
    "Q1 requirement row count:",
    "PASS" if row_count_pass else "FAIL",
)
print(
    "Q1 requirement order:",
    "PASS" if order_pass else "FAIL",
)
print(
    "Step 2 ↔ Step 3 requirement names:",
    "PASS" if name_match_pass else "FAIL",
)
print(
    "Step 3 status values:",
    "PASS" if status_pass else "FAIL",
)

overall_pass = all(
    [
        row_count_pass,
        order_pass,
        name_match_pass,
        status_pass,
    ]
)

print()
print(
    "STEP 5A-1 VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NOTE — This output extracts verified evidence only. "
    "It does not determine the final Q1 feasibility status."
)

if not overall_pass:
    sys.exit(1)
