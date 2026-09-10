from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 6E
# Final NME External Data Gap Register + Audit Log
#
# Purpose:
#   Consolidate validated Step 6A-6D outputs into one final
#   external-data gap register and write the Step 6 audit log.
#
# IMPORTANT:
#   This step still does NOT select external datasets.
#   It records what NME cannot provide and what must later be
#   sourced or derived outside the NME workstream.
#
# FIX:
#   keep_default_na=False prevents legitimate text values such
#   as "None" in Depends_On from being converted to NaN.
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"
LOG_DIR = ROOT / "logs"

INPUT_FILE = (
    FEAS_DIR
    / "06d_external_gap_priority_risk.csv"
)

FINAL_FILE = (
    FEAS_DIR
    / "06_nme_external_data_gap_register.csv"
)

LOG_FILE = (
    LOG_DIR
    / "06_NME_External_Data_Gap_Register_Log.md"
)

if not INPUT_FILE.exists():
    print("ERROR — Step 6D file not found:")
    print(INPUT_FILE)
    sys.exit(1)

# Preserve literal strings such as "None".
df = pd.read_csv(
    INPUT_FILE,
    keep_default_na=False
)

# ------------------------------------------------------------
# Required columns
# ------------------------------------------------------------

required_columns = {
    "Gap_ID",
    "Requirement_ID",
    "Requirement",
    "Related_Questions",
    "Question_Roles",
    "NME_Status",
    "Gap_Type",
    "Question_Count",
    "Required_Grain",
    "Required_Geography",
    "Required_Time_Coverage",
    "Minimum_Required_Fields",
    "Likely_Join_Keys",
    "Integration_Dependency",
    "Sourcing_Objective",
    "Sourcing_Spec_Status",
    "Priority",
    "Source_Mode",
    "Dependency_Order",
    "Integration_Risk",
    "Priority_Rationale",
    "Dependency_Stage",
    "Depends_On",
}

missing_cols = required_columns - set(df.columns)

if missing_cols:
    print("ERROR — Step 6D file missing columns:")
    print(sorted(missing_cols))
    sys.exit(1)

# ------------------------------------------------------------
# Final register ordering
# ------------------------------------------------------------

final_columns = [
    "Gap_ID",
    "Requirement_ID",
    "Requirement",
    "Related_Questions",
    "Question_Roles",
    "NME_Status",
    "Gap_Type",
    "Priority",
    "Source_Mode",
    "Dependency_Order",
    "Dependency_Stage",
    "Depends_On",
    "Required_Grain",
    "Required_Geography",
    "Required_Time_Coverage",
    "Minimum_Required_Fields",
    "Likely_Join_Keys",
    "Integration_Dependency",
    "Integration_Risk",
    "Sourcing_Objective",
    "Priority_Rationale",
]

result = df[final_columns].copy()

# ------------------------------------------------------------
# Stable ordering
# ------------------------------------------------------------

result["Gap_Num"] = (
    result["Gap_ID"]
    .str.extract(r"(\d+)")
    .astype(int)
)

result = (
    result
    .sort_values("Gap_Num")
    .drop(columns=["Gap_Num"])
    .reset_index(drop=True)
)

# ------------------------------------------------------------
# Expected controls
# ------------------------------------------------------------

EXPECTED_GAPS = [
    f"G{i:02d}"
    for i in range(1, 14)
]

EXPECTED_STATUS = {
    "G01": "MISSING",
    "G02": "MISSING",
    "G03": "MISSING",
    "G04": "MISSING",
    "G05": "MISSING",
    "G06": "MISSING",
    "G07": "MISSING",
    "G08": "MISSING",
    "G09": "MISSING",
    "G10": "MISSING",
    "G11": "MISSING",
    "G12": "PARTIAL",
    "G13": "MISSING",
}

EXPECTED_PRIORITY = {
    "G01": "CRITICAL",
    "G02": "CRITICAL",
    "G03": "CRITICAL",
    "G04": "CRITICAL",
    "G05": "CRITICAL",
    "G06": "CRITICAL",
    "G07": "HIGH",
    "G08": "HIGH",
    "G09": "HIGH",
    "G10": "HIGH",
    "G11": "HIGH",
    "G12": "MEDIUM",
    "G13": "CRITICAL",
}

EXPECTED_SOURCE_MODE = {
    "G01": "DIRECT_EXTERNAL",
    "G02": "DIRECT_EXTERNAL",
    "G03": "DIRECT_EXTERNAL",
    "G04": "DIRECT_EXTERNAL",
    "G05": "DIRECT_EXTERNAL",
    "G06": "DIRECT_EXTERNAL",
    "G07": "DIRECT_EXTERNAL",
    "G08": "DIRECT_EXTERNAL",
    "G09": "DIRECT_EXTERNAL",
    "G10": "DERIVED",
    "G11": "DERIVED",
    "G12": "SUPPLEMENTARY",
    "G13": "DIRECT_EXTERNAL",
}

# ------------------------------------------------------------
# Validation
# ------------------------------------------------------------

row_count_pass = (
    len(result) == 13
)

gap_sequence_pass = (
    result["Gap_ID"].tolist()
    == EXPECTED_GAPS
)

status_map = dict(
    zip(
        result["Gap_ID"],
        result["NME_Status"]
    )
)

status_pass = (
    status_map == EXPECTED_STATUS
)

priority_map = dict(
    zip(
        result["Gap_ID"],
        result["Priority"]
    )
)

priority_pass = (
    priority_map == EXPECTED_PRIORITY
)

source_mode_map = dict(
    zip(
        result["Gap_ID"],
        result["Source_Mode"]
    )
)

source_mode_pass = (
    source_mode_map
    == EXPECTED_SOURCE_MODE
)

# Treat only truly empty strings as unpopulated.
all_populated_pass = all(
    result[col]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
    for col in final_columns
)

critical_count_pass = (
    len(
        result[
            result["Priority"] == "CRITICAL"
        ]
    )
    == 7
)

high_count_pass = (
    len(
        result[
            result["Priority"] == "HIGH"
        ]
    )
    == 5
)

medium_count_pass = (
    len(
        result[
            result["Priority"] == "MEDIUM"
        ]
    )
    == 1
)

derived_pass = (
    set(
        result.loc[
            result["Source_Mode"] == "DERIVED",
            "Gap_ID"
        ]
    )
    == {"G10", "G11"}
)

supplementary_pass = (
    set(
        result.loc[
            result["Source_Mode"]
            == "SUPPLEMENTARY",
            "Gap_ID"
        ]
    )
    == {"G12"}
)

foundation_pass = (
    set(
        result.loc[
            result["Dependency_Stage"]
            == "FOUNDATION",
            "Gap_ID"
        ]
    )
    == {"G01", "G13"}
)

# Explicitly verify that foundation gaps have no prerequisite.
foundation_dependency_pass = all(
    str(
        result.loc[
            result["Gap_ID"] == gap,
            "Depends_On"
        ].iloc[0]
    ).strip().lower()
    == "none"
    for gap in {"G01", "G13"}
)

q1_gaps = set(
    result.loc[
        result["Related_Questions"]
        .str.contains("Q1"),
        "Gap_ID"
    ]
)

q2_gaps = set(
    result.loc[
        result["Related_Questions"]
        .str.contains("Q2"),
        "Gap_ID"
    ]
)

q3_gaps = set(
    result.loc[
        result["Related_Questions"]
        .str.contains("Q3"),
        "Gap_ID"
    ]
)

question_dependency_pass = (
    len(q1_gaps) == 5
    and len(q2_gaps) == 9
    and len(q3_gaps) == 9
)

overall_pass = all(
    [
        row_count_pass,
        gap_sequence_pass,
        status_pass,
        priority_pass,
        source_mode_pass,
        all_populated_pass,
        critical_count_pass,
        high_count_pass,
        medium_count_pass,
        derived_pass,
        supplementary_pass,
        foundation_pass,
        foundation_dependency_pass,
        question_dependency_pass,
    ]
)

# ------------------------------------------------------------
# Save final register
# ------------------------------------------------------------

FINAL_FILE.parent.mkdir(
    parents=True,
    exist_ok=True,
)

result.to_csv(
    FINAL_FILE,
    index=False,
    encoding="utf-8-sig",
)

# ------------------------------------------------------------
# Build audit log
# ------------------------------------------------------------

step_status = (
    "COMPLETE"
    if overall_pass
    else "FAILED"
)

validation_status = (
    "PASS"
    if overall_pass
    else "FAIL"
)

log_text = f"""# NME External Data Gap Register Audit Log

## Step

Step 6 — External Data Gap Register

## Objective

Translate the limitations identified in the NME Report 2026
feasibility assessment into an explicit and traceable set of
external-data requirements for Persona 3.

This step remains part of the NME internal workstream.

It does not search for, select, approve or harvest external
datasets.

Instead, it defines what evidence is missing from NME, why it
is required, what analytical grain is needed, how it may later
connect to NME, and how important each gap is to the three
Persona 3 questions.

---

## Source Evidence

Step 6 is based on validated outputs from:

- Step 2 — Persona 3 Data Requirements
- Step 3 — NME Granularity and Coverage Audit
- Step 4 — NME Joinability Audit
- Step 5 — Persona 3 Q1/Q2/Q3 Feasibility Test

No new external data were used in Step 6.

---

# Step 6A — Candidate Gap Extraction

Step 6A extracted only requirements that were MISSING or
PARTIAL in NME and that were required by the final Persona 3
questions.

Results:

- Q1 candidate gaps: 5
- Q2 candidate gaps: 9
- Q3 candidate gaps: 9
- Question-level candidate rows: 23
- Unique requirements: 13

R20 Partnership / Intervention Feasibility was the only
PARTIAL requirement.

All other retained gaps were MISSING.

R14 Recruitment Difficulty was intentionally excluded because
the final Q2 wording specifically focuses on training,
suitability and employee-retention gaps.

---

# Step 6B — Consolidated Gap Register

The 23 question-level candidate rows were consolidated into
13 unique requirement-level gaps.

## Final Gap IDs

- G01 — Occupation
- G02 — Occupation × Industry Employment
- G03 — Occupation × Geography
- G04 — Shortage Status
- G05 — Shortage Severity
- G06 — Projected Workforce Demand
- G07 — Training / Qualification Gap
- G08 — Suitability Gap
- G09 — Retention / Staff Turnover
- G10 — Cross-sector Occupation Coverage
- G11 — Geographic Workforce Pressure
- G12 — Partnership / Intervention Feasibility
- G13 — Industry Classification Crosswalk

Repeated requirements were preserved as one gap with multiple
related Persona 3 questions.

Examples:

- G04 supports Q1, Q2 and Q3
- G05 supports Q1, Q2 and Q3
- G13 supports Q1, Q2 and Q3

---

# Step 6C — Sourcing Specification

Each gap was translated into a minimum sourcing
specification.

The specification includes:

- required analytical grain
- required geography
- required time coverage
- minimum required fields
- likely join keys
- integration dependencies
- sourcing objective

These specifications describe what later external evidence
must look like.

They do not identify or approve a preferred external dataset.

Important controls include:

- Occupation × Industry data require occupation and industry
  identifiers plus an employment/exposure measure.
- Occupation × Geography requires at least state/territory
  compatibility.
- Workforce projections must be forward-looking.
- Employee turnover must remain distinct from NME financial
  turnover.
- Industry mapping requires a controlled crosswalk between
  external classifications and NME CME sector labels.

---

# Step 6D — Priority, Dependency and Integration Risk

## CRITICAL

- G01 Occupation
- G02 Occupation × Industry Employment
- G03 Occupation × Geography
- G04 Shortage Status
- G05 Shortage Severity
- G06 Projected Workforce Demand
- G13 Industry Classification Crosswalk

## HIGH

- G07 Training / Qualification Gap
- G08 Suitability Gap
- G09 Retention / Staff Turnover
- G10 Cross-sector Occupation Coverage
- G11 Geographic Workforce Pressure

## MEDIUM

- G12 Partnership / Intervention Feasibility

---

# Source Mode

## Direct External Evidence

Ten gaps require direct external evidence later.

## Derived Analytics

- G10 Cross-sector Occupation Coverage
- G11 Geographic Workforce Pressure

These should be derived after their prerequisite workforce
data are obtained rather than assuming that one external
dataset must contain the complete analytical measure.

## Supplementary Evidence

- G12 Partnership / Intervention Feasibility

This is downstream decision-support evidence.

---

# Dependency Order

## Foundation

- G01 Occupation
- G13 Industry Classification Crosswalk

## Core Workforce Evidence

- G02 Occupation × Industry Employment
- G03 Occupation × Geography
- G04 Shortage Status
- G05 Shortage Severity
- G06 Projected Workforce Demand

## Shortage Driver Evidence

- G07 Training / Qualification Gap
- G08 Suitability Gap
- G09 Retention / Staff Turnover

## Derived Analytics

- G10 Cross-sector Occupation Coverage
- G11 Geographic Workforce Pressure

## Decision Support

- G12 Partnership / Intervention Feasibility

---

# Key Integration Risks

1. External industry classifications may not align directly
   with NME CME industry labels.
2. Industry mapping therefore requires an explicit crosswalk.
3. Occupation identifiers must remain consistent across
   employment, shortage, driver and projection datasets.
4. Geographic labels must be standardised before state-level
   integration.
5. Different datasets may refer to different time periods.
6. Derived pressure measures must not combine incompatible
   definitions or periods.
7. NME Top100 scope must not be interpreted as full-CME
   coverage.
8. NME organisation counts must not automatically be treated
   as the number of organisations affected by a workforce
   shortage.

---

# Final Interpretation

NME provides the internal CME context layer but does not
provide the occupation-level workforce evidence needed to
fully answer Persona 3's strategic questions.

The final Step 6 register therefore specifies:

- what is missing from NME
- which question requires it
- required analytical grain
- required geography
- required fields
- likely integration keys
- source/derivation mode
- dependency order
- priority
- integration risk

No specific external source or dataset has been selected in
this step.

---

# Step 6 Outputs

## Feasibility Outputs

- `feasibility/06a_external_gap_candidates.csv`
- `feasibility/06b_consolidated_external_gap_register.csv`
- `feasibility/06c_external_data_sourcing_specifications.csv`
- `feasibility/06d_external_gap_priority_risk.csv`
- `feasibility/06_nme_external_data_gap_register.csv`

## Scripts

- `scripts/66_extract_external_gap_candidates.py`
- `scripts/67_build_consolidated_external_gap_register.py`
- `scripts/68_define_external_data_sourcing_specs.py`
- `scripts/69_prioritise_external_data_gaps.py`
- `scripts/70_finalize_external_gap_register.py`

---

# Validation Outcome

- 13 unique external-data gaps preserved: {"PASS" if row_count_pass else "FAIL"}
- 12 MISSING + 1 PARTIAL preserved: {"PASS" if status_pass else "FAIL"}
- Q1 dependency count = 5: {"PASS" if len(q1_gaps) == 5 else "FAIL"}
- Q2 dependency count = 9: {"PASS" if len(q2_gaps) == 9 else "FAIL"}
- Q3 dependency count = 9: {"PASS" if len(q3_gaps) == 9 else "FAIL"}
- Priority structure preserved: {"PASS" if priority_pass else "FAIL"}
- G10/G11 remain derived: {"PASS" if derived_pass else "FAIL"}
- G12 remains supplementary: {"PASS" if supplementary_pass else "FAIL"}
- G01/G13 remain foundation dependencies: {"PASS" if foundation_pass else "FAIL"}
- Foundation prerequisite values preserved as literal None: {"PASS" if foundation_dependency_pass else "FAIL"}

**STEP 6 VALIDATION: {validation_status}**

**STEP 6 STATUS: {step_status}**

---

# Next Step

Step 7 — NME Final Feasibility Summary

Step 7 will synthesise:

- what NME provides
- what NME cannot provide
- NME support for Q1/Q2/Q3
- major granularity limitations
- major joinability limitations
- external-data gaps identified in Step 6
- the correct role of NME in later integrated analysis

Step 7 is a synthesis step, not a new data-discovery exercise.
"""

LOG_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

LOG_FILE.write_text(
    log_text,
    encoding="utf-8",
)

# ------------------------------------------------------------
# Console report
# ------------------------------------------------------------

print()
print("=" * 100)
print("STEP 6E — FINAL NME EXTERNAL DATA GAP REGISTER")
print("=" * 100)

print()
print(
    result[
        [
            "Gap_ID",
            "Requirement",
            "Related_Questions",
            "NME_Status",
            "Priority",
            "Source_Mode",
            "Integration_Risk",
        ]
    ].to_string(index=False)
)

print()
print("Final counts:")
print("Total gaps:", len(result))
print(
    "MISSING:",
    len(
        result[
            result["NME_Status"] == "MISSING"
        ]
    )
)
print(
    "PARTIAL:",
    len(
        result[
            result["NME_Status"] == "PARTIAL"
        ]
    )
)
print(
    "CRITICAL:",
    len(
        result[
            result["Priority"] == "CRITICAL"
        ]
    )
)
print(
    "HIGH:",
    len(
        result[
            result["Priority"] == "HIGH"
        ]
    )
)
print(
    "MEDIUM:",
    len(
        result[
            result["Priority"] == "MEDIUM"
        ]
    )
)

print()
print("Question dependencies:")
print("Q1:", len(q1_gaps))
print("Q2:", len(q2_gaps))
print("Q3:", len(q3_gaps))

print()
print("Foundation prerequisite values:")
print(
    result.loc[
        result["Gap_ID"].isin(["G01", "G13"]),
        ["Gap_ID", "Depends_On"]
    ].to_string(index=False)
)

print()
print("Validation:")

print(
    "Exactly 13 final gaps:",
    "PASS" if row_count_pass else "FAIL",
)

print(
    "Gap sequence G01-G13:",
    "PASS" if gap_sequence_pass else "FAIL",
)

print(
    "NME status mapping preserved:",
    "PASS" if status_pass else "FAIL",
)

print(
    "Priority mapping preserved:",
    "PASS" if priority_pass else "FAIL",
)

print(
    "Source-mode mapping preserved:",
    "PASS" if source_mode_pass else "FAIL",
)

print(
    "All final fields populated:",
    "PASS" if all_populated_pass else "FAIL",
)

print(
    "Priority counts 7/5/1:",
    "PASS"
    if (
        critical_count_pass
        and high_count_pass
        and medium_count_pass
    )
    else "FAIL",
)

print(
    "G10/G11 remain DERIVED:",
    "PASS" if derived_pass else "FAIL",
)

print(
    "G12 remains SUPPLEMENTARY:",
    "PASS" if supplementary_pass else "FAIL",
)

print(
    "G01/G13 remain FOUNDATION:",
    "PASS" if foundation_pass else "FAIL",
)

print(
    "G01/G13 Depends_On = None preserved:",
    "PASS"
    if foundation_dependency_pass
    else "FAIL",
)

print(
    "Question dependency counts 5/9/9:",
    "PASS"
    if question_dependency_pass
    else "FAIL",
)

print()
print(
    "STEP 6E VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Final register:")
print(FINAL_FILE)

print()
print("Audit log:")
print(LOG_FILE)

print()
print(
    "STEP 6 STATUS:",
    step_status
)

print()
print(
    "NEXT: If PASS, inspect Git status before selective "
    "staging and committing Step 6."
)

if not overall_pass:
    sys.exit(1)
