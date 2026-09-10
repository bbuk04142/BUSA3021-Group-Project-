from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 5C-3
# Q3 Final Feasibility Judgement
#
# Source-of-truth question:
# Where should BCCM prioritise cross-CME workforce initiatives,
# based on shortage severity, geographic overlap, projected
# demand and the number of potentially affected organisations?
#
# Purpose:
#   Consolidate verified Step 5C-1 and Step 5C-2 evidence and
#   record the reviewed BA judgement for NME's ability to
#   support Persona 3 Question 3.
#
# IMPORTANT:
#   The final status is an explicit reviewed BA judgement.
#   It is not generated from a simple numeric threshold.
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"

REQ_FILE = FEAS_DIR / "05g_q3_requirement_evidence.csv"
DATASET_FILE = FEAS_DIR / "05h_q3_dataset_evidence.csv"
JOIN_FILE = FEAS_DIR / "05h_q3_joinability_evidence.csv"

OUTPUT_FILE = FEAS_DIR / "05i_q3_final_feasibility.csv"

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
# Validate Step 5C-1 requirement evidence
# ------------------------------------------------------------

expected_ids = [
    "R02",
    "R03",
    "R09",
    "R10",
    "R11",
    "R12",
    "R13",
    "R18",
    "R19",
    "R20",
    "R21",
]

requirement_ids_pass = (
    req["Requirement_ID"].tolist() == expected_ids
)

expected_statuses = {
    "R02": "FULL",
    "R03": "FULL",
    "R09": "MISSING",
    "R10": "MISSING",
    "R11": "MISSING",
    "R12": "MISSING",
    "R13": "MISSING",
    "R18": "MISSING",
    "R19": "MISSING",
    "R20": "PARTIAL",
    "R21": "MISSING",
}

status_mapping = dict(
    zip(
        req["Requirement_ID"],
        req["Step3_Final_Status"],
    )
)

requirement_status_pass = (
    status_mapping == expected_statuses
)

full_ids = set(
    req.loc[
        req["Step3_Final_Status"] == "FULL",
        "Requirement_ID"
    ]
)

partial_ids = set(
    req.loc[
        req["Step3_Final_Status"] == "PARTIAL",
        "Requirement_ID"
    ]
)

missing_ids = set(
    req.loc[
        req["Step3_Final_Status"] == "MISSING",
        "Requirement_ID"
    ]
)

full_set_pass = (
    full_ids == {"R02", "R03"}
)

partial_set_pass = (
    partial_ids == {"R20"}
)

expected_missing_ids = {
    "R09",
    "R10",
    "R11",
    "R12",
    "R13",
    "R18",
    "R19",
    "R21",
}

missing_set_pass = (
    missing_ids == expected_missing_ids
)

# ------------------------------------------------------------
# Validate Step 5C-2 dataset evidence
# ------------------------------------------------------------

required_dataset_columns = {
    "Dataset",
    "Q3_Analytical_Role",
    "Direct_Workforce_Pressure_Evidence",
}

missing_dataset_cols = (
    required_dataset_columns - set(datasets.columns)
)

if missing_dataset_cols:
    print(
        "ERROR — Q3 dataset evidence missing columns:",
        sorted(missing_dataset_cols),
    )
    sys.exit(1)

primary_count = (
    datasets["Q3_Analytical_Role"]
    .eq("PRIMARY")
    .sum()
)

supporting_count = (
    datasets["Q3_Analytical_Role"]
    .eq("SUPPORTING")
    .sum()
)

context_count = (
    datasets["Q3_Analytical_Role"]
    .eq("CONTEXT")
    .sum()
)

dataset_roles_pass = (
    len(datasets) == 12
    and primary_count == 4
    and supporting_count == 5
    and context_count == 3
)

no_direct_pressure_pass = (
    datasets[
        "Direct_Workforce_Pressure_Evidence"
    ]
    .eq("NO")
    .all()
)

# ------------------------------------------------------------
# Validate Step 5C-2 join evidence
# ------------------------------------------------------------

expected_join_ids = [
    "J03",
    "J04",
    "J05",
    "J06",
]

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

FINAL_STATUS = "PARTIAL"

FINAL_JUDGEMENT = (
    "NME can partially support Q3 because it provides the CME-side "
    "geographic and organisation-scale evidence needed to show where "
    "CMEs are concentrated and how many organisations may potentially "
    "be exposed. However, NME cannot independently prioritise "
    "cross-CME workforce initiatives because the main workforce-pressure "
    "criteria required by the question are absent, including shortage "
    "severity, occupation-level geographic overlap, projected workforce "
    "demand and cross-sector occupation coverage."
)

NME_ROLE = (
    "Internal CME geography, organisation-scale and economic-context "
    "layer for later prioritisation. NME can identify where CME activity "
    "and organisational exposure are concentrated, but external workforce "
    "data are required to determine whether those locations actually face "
    "severe or growing workforce pressure."
)

EXTERNAL_DATA_REQUIRED = (
    "Yes — external workforce data are required for shortage status and "
    "severity, occupation-by-geography, projected workforce demand and "
    "cross-sector occupation coverage. These external workforce indicators "
    "must then be integrated with NME state, industry and organisation-count "
    "data. A reliable industry classification crosswalk will also be required."
)

SUPPORTED_REQUIREMENTS = (
    "R02 State / Territory — FULL; "
    "R03 CME Organisation Count — FULL; "
    "R20 Partnership / Intervention Feasibility — PARTIAL"
)

MISSING_WORKFORCE_REQUIREMENTS = (
    "R09 Occupation × Industry Employment; "
    "R10 Occupation × Geography; "
    "R11 Shortage Status; "
    "R12 Shortage Severity; "
    "R13 Projected Workforce Demand; "
    "R18 Cross-sector Occupation Coverage; "
    "R19 Geographic Workforce Pressure; "
    "R21 Industry Classification Crosswalk"
)

IMPORTANT_LIMITATION = (
    "NME organisation counts indicate CME scale, but they do not directly "
    "identify the number of organisations affected by a specific workforce "
    "shortage. The 'potentially affected organisations' measure can only be "
    "estimated after external workforce risk is mapped to compatible CME "
    "industry and geographic categories."
)

SCOPE_CONTROL = (
    "Top100 turnover and organisation datasets provide scoped economic "
    "context only and must not be interpreted as representing the entire "
    "Australian CME population. Historical employment change is context "
    "only and must not be treated as projected workforce demand."
)

INTEGRATION_EVIDENCE = (
    "J03, J04, J05 and J06 are all CONDITIONAL. State and industry drill-down "
    "is possible within controlled NME dataset pairs, but scope differences, "
    "one-to-many relationships and inconsistent industry labels mean that "
    "external workforce integration requires explicit mapping and join controls."
)

PRIMARY_DATASETS = "; ".join(
    datasets.loc[
        datasets["Q3_Analytical_Role"] == "PRIMARY",
        "Dataset"
    ].tolist()
)

SUPPORTING_DATASETS = "; ".join(
    datasets.loc[
        datasets["Q3_Analytical_Role"] == "SUPPORTING",
        "Dataset"
    ].tolist()
)

CONTEXT_DATASETS = "; ".join(
    datasets.loc[
        datasets["Q3_Analytical_Role"] == "CONTEXT",
        "Dataset"
    ].tolist()
)

# ------------------------------------------------------------
# Build final record
# ------------------------------------------------------------

result = pd.DataFrame(
    [
        {
            "Question_ID": "Q3",
            "Question": (
                "Where should BCCM prioritise cross-CME workforce "
                "initiatives, based on shortage severity, geographic "
                "overlap, projected demand and the number of potentially "
                "affected organisations?"
            ),
            "NME_Final_Feasibility": FINAL_STATUS,
            "Final_Judgement": FINAL_JUDGEMENT,
            "NME_Analytical_Role": NME_ROLE,
            "External_Data_Required": EXTERNAL_DATA_REQUIRED,
            "Supported_Requirements": SUPPORTED_REQUIREMENTS,
            "Missing_Workforce_Requirements": MISSING_WORKFORCE_REQUIREMENTS,
            "Important_Limitation": IMPORTANT_LIMITATION,
            "Scope_Control": SCOPE_CONTROL,
            "Primary_Dataset_Count": primary_count,
            "Supporting_Dataset_Count": supporting_count,
            "Context_Dataset_Count": context_count,
            "Primary_Datasets": PRIMARY_DATASETS,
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
    == "PARTIAL"
)

final_judgement_pass = (
    isinstance(
        result.loc[0, "Final_Judgement"],
        str
    )
    and len(
        result.loc[0, "Final_Judgement"].strip()
    ) > 0
)

external_data_pass = (
    isinstance(
        result.loc[0, "External_Data_Required"],
        str
    )
    and result.loc[
        0,
        "External_Data_Required"
    ].startswith("Yes")
)

affected_org_limitation_pass = (
    "do not directly identify"
    in result.loc[
        0,
        "Important_Limitation"
    ]
)

overall_pass = all(
    [
        requirement_ids_pass,
        requirement_status_pass,
        full_set_pass,
        partial_set_pass,
        missing_set_pass,
        dataset_roles_pass,
        no_direct_pressure_pass,
        join_ids_pass,
        join_status_pass,
        final_status_pass,
        final_judgement_pass,
        external_data_pass,
        affected_org_limitation_pass,
    ]
)

# ------------------------------------------------------------
# Save final Q3 feasibility record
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
print("STEP 5C-3 — Q3 FINAL FEASIBILITY JUDGEMENT")
print("=" * 78)

print()
print("Source-of-truth Question:")
print(result.loc[0, "Question"])

print()
print("Verified evidence:")
print(f"Q3 requirements checked : {len(req)}")
print(f"FULL requirements       : {len(full_ids)}")
print(f"PARTIAL requirements    : {len(partial_ids)}")
print(f"MISSING requirements    : {len(missing_ids)}")
print(f"PRIMARY NME datasets    : {primary_count}")
print(f"SUPPORTING datasets     : {supporting_count}")
print(f"CONTEXT datasets        : {context_count}")
print("Relevant Step 4 joins   : J03, J04, J05, J06")

print()
print("FINAL NME Q3 FEASIBILITY:")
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
print("Important limitation:")
print(IMPORTANT_LIMITATION)

print()
print("Validation:")

print(
    "Q3 requirement IDs:",
    "PASS" if requirement_ids_pass else "FAIL",
)

print(
    "Q3 requirement statuses preserved:",
    "PASS" if requirement_status_pass else "FAIL",
)

print(
    "FULL set R02/R03:",
    "PASS" if full_set_pass else "FAIL",
)

print(
    "PARTIAL set R20:",
    "PASS" if partial_set_pass else "FAIL",
)

print(
    "MISSING workforce/integration set:",
    "PASS" if missing_set_pass else "FAIL",
)

print(
    "Q3 dataset roles:",
    "PASS" if dataset_roles_pass else "FAIL",
)

print(
    "No direct workforce-pressure evidence:",
    "PASS" if no_direct_pressure_pass else "FAIL",
)

print(
    "J03/J04/J05/J06 evidence preserved:",
    "PASS" if join_ids_pass else "FAIL",
)

print(
    "Joinability statuses preserved:",
    "PASS" if join_status_pass else "FAIL",
)

print(
    "Final status = PARTIAL:",
    "PASS" if final_status_pass else "FAIL",
)

print(
    "BA judgement recorded:",
    "PASS" if final_judgement_pass else "FAIL",
)

print(
    "External data requirement recorded:",
    "PASS" if external_data_pass else "FAIL",
)

print(
    "Potentially affected organisations limitation recorded:",
    "PASS" if affected_org_limitation_pass else "FAIL",
)

print()
print(
    "STEP 5C-3 VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NOTE — PARTIAL means NME provides a meaningful CME-side "
    "prioritisation layer, but external workforce-pressure data "
    "are required before BCCM priority locations can be determined."
)

if not overall_pass:
    sys.exit(1)
