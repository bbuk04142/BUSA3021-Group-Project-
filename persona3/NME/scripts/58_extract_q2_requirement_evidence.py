from pathlib import Path
import pandas as pd
import re
import sys

# ============================================================
# STEP 5B-1
# Q2 Requirement Evidence Extraction
#
# Source-of-truth question:
# Which occupations create the most widespread workforce risk
# across multiple CME sectors, and are these shortages primarily
# associated with training, suitability or employee-retention gaps?
#
# Purpose:
#   Extract and validate the Step 2 / Step 3 requirements that
#   directly support the final wording of Persona 3 Question 2.
#
# Note:
#   Requirement names are compared after light formatting
#   normalisation. For example, "×" and "x" are treated as
#   equivalent. Source files are not modified.
#
# This script does NOT make the final Q2 feasibility judgement.
# ============================================================

ROOT = Path("persona3/NME")

STEP2_FILE = ROOT / "feasibility" / "02_persona3_data_requirements.csv"
STEP3_FILE = ROOT / "feasibility" / "03_nme_granularity_audit.csv"

OUTPUT_FILE = (
    ROOT
    / "feasibility"
    / "05d_q2_requirement_evidence.csv"
)

# ------------------------------------------------------------
# Q2 requirement mapping based on FINAL Q2 wording
# ------------------------------------------------------------

Q2_REQUIREMENTS = [
    (
        "R08",
        "CORE",
        "Occupation is the primary analytical unit required to identify which occupations create workforce risk."
    ),
    (
        "R09",
        "CORE",
        "Occupation × Industry employment is required to determine how occupations are distributed across CME sectors."
    ),
    (
        "R11",
        "CORE",
        "Shortage status is required to determine whether an occupation is currently experiencing workforce shortage."
    ),
    (
        "R12",
        "SUPPORTING",
        "Shortage severity can strengthen comparison of workforce risk across occupations, although the question primarily requires identification of widespread risk."
    ),
    (
        "R15",
        "DRIVER",
        "Training or qualification gaps are one of the three shortage-driver categories explicitly specified in Q2."
    ),
    (
        "R16",
        "DRIVER",
        "Suitability gaps are one of the three shortage-driver categories explicitly specified in Q2."
    ),
    (
        "R17",
        "DRIVER",
        "Employee retention or staff turnover is one of the three shortage-driver categories explicitly specified in Q2."
    ),
    (
        "R18",
        "CORE",
        "Cross-sector occupation coverage is required to determine which occupations create widespread risk across multiple CME sectors."
    ),
    (
        "R21",
        "INTEGRATION",
        "An industry classification crosswalk is required to reliably connect external occupation and industry workforce data with NME CME sector classifications."
    ),
]

# ------------------------------------------------------------
# Light text normalisation for requirement-name comparison
# ------------------------------------------------------------

def normalise_requirement_name(value):
    text = str(value).strip().lower()

    # Treat multiplication sign and letter x as equivalent
    # for requirement labels such as Occupation × Industry.
    text = text.replace("×", "x")

    # Collapse repeated whitespace.
    text = re.sub(r"\s+", " ", text)

    return text


# ------------------------------------------------------------
# Load verified Step 2 and Step 3 evidence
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

q2_ids = [item[0] for item in Q2_REQUIREMENTS]

step2_ids = set(step2["Requirement_ID"])
step3_ids = set(step3["Requirement_ID"])

missing_from_step2 = [
    rid for rid in q2_ids
    if rid not in step2_ids
]

missing_from_step3 = [
    rid for rid in q2_ids
    if rid not in step3_ids
]

if missing_from_step2:
    print(
        "ERROR — Q2 requirements missing from Step 2:",
        missing_from_step2,
    )
    sys.exit(1)

if missing_from_step3:
    print(
        "ERROR — Q2 requirements missing from Step 3:",
        missing_from_step3,
    )
    sys.exit(1)

# ------------------------------------------------------------
# Build Q2 evidence table
# ------------------------------------------------------------

rows = []

for requirement_id, q2_role, q2_reason in Q2_REQUIREMENTS:

    s2 = step2.loc[
        step2["Requirement_ID"] == requirement_id
    ].iloc[0]

    s3 = step3.loc[
        step3["Requirement_ID"] == requirement_id
    ].iloc[0]

    step2_name = str(s2["Requirement"]).strip()
    step3_name = str(s3["Requirement"]).strip()

    exact_match = (
        step2_name == step3_name
    )

    normalised_match = (
        normalise_requirement_name(step2_name)
        == normalise_requirement_name(step3_name)
    )

    rows.append(
        {
            "Question_ID": "Q2",
            "Requirement_ID": requirement_id,
            "Requirement": step2_name,
            "Q2_Role": q2_role,
            "Q2_Reason": q2_reason,
            "Step2_Requirement_Name": step2_name,
            "Step3_Requirement_Name": step3_name,
            "Exact_Name_Match": exact_match,
            "Normalised_Name_Match": normalised_match,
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

row_count_pass = len(result) == 9

order_pass = (
    result["Requirement_ID"].tolist()
    == q2_ids
)

normalised_name_match_pass = (
    result["Normalised_Name_Match"]
    .all()
)

valid_statuses = {
    "FULL",
    "PARTIAL",
    "DERIVABLE",
    "MISSING",
}

status_pass = set(
    result["Step3_Final_Status"]
    .dropna()
    .unique()
).issubset(valid_statuses)

r14_excluded_pass = (
    "R14"
    not in set(result["Requirement_ID"])
)

driver_ids = set(
    result.loc[
        result["Q2_Role"] == "DRIVER",
        "Requirement_ID"
    ]
)

driver_mapping_pass = (
    driver_ids == {"R15", "R16", "R17"}
)

# Confirm that any exact-name mismatch is only a harmless
# formatting difference that passes normalised comparison.
formatting_only_pass = (
    result.loc[
        ~result["Exact_Name_Match"],
        "Normalised_Name_Match"
    ].all()
)

overall_pass = all(
    [
        row_count_pass,
        order_pass,
        normalised_name_match_pass,
        status_pass,
        r14_excluded_pass,
        driver_mapping_pass,
        formatting_only_pass,
    ]
)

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
print("=" * 78)
print("STEP 5B-1 — Q2 REQUIREMENT EVIDENCE EXTRACTION")
print("=" * 78)

print()
print("Source-of-truth Question:")
print(
    "Q2 — Which occupations create the most widespread workforce "
    "risk across multiple CME sectors, and are these shortages "
    "primarily associated with training, suitability or "
    "employee-retention gaps?"
)

print()
print("Q2 requirements checked:", len(result))

print()
print("Requirement status:")
print(
    result[
        [
            "Requirement_ID",
            "Requirement",
            "Q2_Role",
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
print("Name differences:")
differences = result[
    ~result["Exact_Name_Match"]
]

if differences.empty:
    print("None")
else:
    print(
        differences[
            [
                "Requirement_ID",
                "Step2_Requirement_Name",
                "Step3_Requirement_Name",
                "Normalised_Name_Match",
            ]
        ].to_string(index=False)
    )

print()
print("Validation:")
print(
    "Q2 requirement row count:",
    "PASS" if row_count_pass else "FAIL",
)
print(
    "Q2 requirement order:",
    "PASS" if order_pass else "FAIL",
)
print(
    "Step 2 ↔ Step 3 names after normalisation:",
    "PASS" if normalised_name_match_pass else "FAIL",
)
print(
    "Formatting-only name differences:",
    "PASS" if formatting_only_pass else "FAIL",
)
print(
    "Step 3 status values:",
    "PASS" if status_pass else "FAIL",
)
print(
    "R14 Recruitment Difficulty excluded:",
    "PASS" if r14_excluded_pass else "FAIL",
)
print(
    "Q2 explicit drivers = R15/R16/R17:",
    "PASS" if driver_mapping_pass else "FAIL",
)

print()
print(
    "STEP 5B-1 VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NOTE — R09 uses '×' in Step 2 and 'x' in Step 3. "
    "The labels are treated as equivalent after formatting "
    "normalisation; neither source file is modified."
)

print()
print(
    "NOTE — This script extracts verified evidence only. "
    "It does not assign the final Q2 feasibility status."
)

if not overall_pass:
    sys.exit(1)
