from pathlib import Path
import pandas as pd
import re
import sys

# ============================================================
# STEP 5C-1
# Q3 Requirement Evidence Extraction
#
# Source-of-truth question:
# Where should BCCM prioritise cross-CME workforce initiatives,
# based on shortage severity, geographic overlap, projected
# demand and the number of potentially affected organisations?
#
# Purpose:
#   Extract and validate the Step 2 / Step 3 requirements that
#   directly support the final wording of Persona 3 Question 3.
#
# IMPORTANT:
#   This script extracts verified evidence only.
#   It does NOT assign the final Q3 feasibility judgement.
# ============================================================

ROOT = Path("persona3/NME")

STEP2_FILE = ROOT / "feasibility" / "02_persona3_data_requirements.csv"
STEP3_FILE = ROOT / "feasibility" / "03_nme_granularity_audit.csv"

OUTPUT_FILE = (
    ROOT
    / "feasibility"
    / "05g_q3_requirement_evidence.csv"
)

# ------------------------------------------------------------
# Q3 requirement mapping based on FINAL Q3 wording
# ------------------------------------------------------------

Q3_REQUIREMENTS = [
    (
        "R02",
        "CORE",
        "State / Territory is required to locate and compare geographic areas for workforce initiative prioritisation."
    ),
    (
        "R03",
        "CORE",
        "CME organisation count provides the CME-side scale needed to estimate how many organisations may potentially be affected. It does not by itself identify affected organisations."
    ),
    (
        "R09",
        "SUPPORTING",
        "Occupation × Industry employment helps connect occupation-level workforce exposure to CME sectors when assessing cross-CME impact."
    ),
    (
        "R10",
        "CORE",
        "Occupation × Geography is required to identify geographic overlap in occupation-level workforce risk."
    ),
    (
        "R11",
        "SUPPORTING",
        "Shortage status is required to identify which occupations or workforce groups are actually in shortage before comparing severity."
    ),
    (
        "R12",
        "CORE",
        "Shortage severity is explicitly required by Q3 as a prioritisation factor."
    ),
    (
        "R13",
        "CORE",
        "Projected workforce demand is explicitly required by Q3 to identify where future pressure may increase."
    ),
    (
        "R18",
        "CORE",
        "Cross-sector occupation coverage is required to determine whether a workforce issue affects multiple CME sectors and therefore warrants a cross-CME initiative."
    ),
    (
        "R19",
        "CORE",
        "Geographic workforce pressure is required to assess where workforce risks overlap or concentrate geographically."
    ),
    (
        "R20",
        "DECISION",
        "Partnership / intervention feasibility supports the decision about where BCCM initiatives may be practical and have meaningful reach."
    ),
    (
        "R21",
        "INTEGRATION",
        "An industry classification crosswalk is required to reliably integrate external workforce-sector data with NME CME sector classifications."
    ),
]

# ------------------------------------------------------------
# Light normalisation for requirement-name comparison
# ------------------------------------------------------------

def normalise_requirement_name(value):
    text = str(value).strip().lower()
    text = text.replace("×", "x")
    text = re.sub(r"\s+", " ", text)
    return text


# ------------------------------------------------------------
# Load Step 2 and Step 3 evidence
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

q3_ids = [item[0] for item in Q3_REQUIREMENTS]

step2_ids = set(step2["Requirement_ID"])
step3_ids = set(step3["Requirement_ID"])

missing_from_step2 = [
    rid for rid in q3_ids
    if rid not in step2_ids
]

missing_from_step3 = [
    rid for rid in q3_ids
    if rid not in step3_ids
]

if missing_from_step2:
    print(
        "ERROR — Q3 requirements missing from Step 2:",
        missing_from_step2,
    )
    sys.exit(1)

if missing_from_step3:
    print(
        "ERROR — Q3 requirements missing from Step 3:",
        missing_from_step3,
    )
    sys.exit(1)

# ------------------------------------------------------------
# Build Q3 evidence table
# ------------------------------------------------------------

rows = []

for requirement_id, q3_role, q3_reason in Q3_REQUIREMENTS:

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
            "Question_ID": "Q3",
            "Requirement_ID": requirement_id,
            "Requirement": step2_name,
            "Q3_Role": q3_role,
            "Q3_Reason": q3_reason,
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

row_count_pass = len(result) == 11

order_pass = (
    result["Requirement_ID"].tolist()
    == q3_ids
)

normalised_name_match_pass = (
    result["Normalised_Name_Match"].all()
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

formatting_only_pass = (
    result.loc[
        ~result["Exact_Name_Match"],
        "Normalised_Name_Match"
    ].all()
)

# Explicitly verify the four factors named in Q3.
explicit_factor_ids = {
    "R03",  # potentially affected organisations
    "R10",  # geographic overlap
    "R12",  # shortage severity
    "R13",  # projected demand
}

mapped_ids = set(result["Requirement_ID"])

explicit_factors_pass = (
    explicit_factor_ids.issubset(mapped_ids)
)

# Cross-CME and decision/integration requirements.
cross_cme_decision_ids = {
    "R18",
    "R19",
    "R20",
    "R21",
}

cross_cme_decision_pass = (
    cross_cme_decision_ids.issubset(mapped_ids)
)

overall_pass = all(
    [
        row_count_pass,
        order_pass,
        normalised_name_match_pass,
        status_pass,
        formatting_only_pass,
        explicit_factors_pass,
        cross_cme_decision_pass,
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
print("STEP 5C-1 — Q3 REQUIREMENT EVIDENCE EXTRACTION")
print("=" * 78)

print()
print("Source-of-truth Question:")
print(
    "Q3 — Where should BCCM prioritise cross-CME workforce "
    "initiatives, based on shortage severity, geographic overlap, "
    "projected demand and the number of potentially affected "
    "organisations?"
)

print()
print("Q3 requirements checked:", len(result))

print()
print("Requirement status:")
print(
    result[
        [
            "Requirement_ID",
            "Requirement",
            "Q3_Role",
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
print("Role counts:")
print(
    result["Q3_Role"]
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
    "Q3 requirement row count:",
    "PASS" if row_count_pass else "FAIL",
)

print(
    "Q3 requirement order:",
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
    "Explicit Q3 factors R03/R10/R12/R13 mapped:",
    "PASS" if explicit_factors_pass else "FAIL",
)

print(
    "Cross-CME / decision / integration requirements mapped:",
    "PASS" if cross_cme_decision_pass else "FAIL",
)

print()
print(
    "STEP 5C-1 VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NOTE — R03 provides organisation-count scale but does not "
    "by itself identify which organisations are affected by a "
    "specific workforce shortage."
)

print()
print(
    "NOTE — This output extracts verified evidence only. "
    "It does not assign the final Q3 feasibility status."
)

if not overall_pass:
    sys.exit(1)
