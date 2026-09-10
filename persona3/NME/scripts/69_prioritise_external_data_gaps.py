from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 6D
# External Gap Priority, Dependency and Integration Risk
#
# Purpose:
#   Prioritise the 13 validated NME external-data gaps and
#   define dependency order and integration risk.
#
# IMPORTANT:
#   This step still does NOT select external datasets.
#   It only determines which gaps matter most and how they
#   relate to each other for later sourcing and integration.
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"

INPUT_FILE = (
    FEAS_DIR
    / "06c_external_data_sourcing_specifications.csv"
)

OUTPUT_FILE = (
    FEAS_DIR
    / "06d_external_gap_priority_risk.csv"
)

if not INPUT_FILE.exists():
    print("ERROR — Step 6C file not found:")
    print(INPUT_FILE)
    sys.exit(1)

df = pd.read_csv(INPUT_FILE)

# ------------------------------------------------------------
# Validate input
# ------------------------------------------------------------

required_columns = {
    "Gap_ID",
    "Requirement_ID",
    "Requirement",
    "Related_Questions",
    "NME_Status",
    "Required_Grain",
    "Required_Geography",
    "Required_Time_Coverage",
    "Minimum_Required_Fields",
    "Likely_Join_Keys",
    "Integration_Dependency",
    "Sourcing_Objective",
}

missing_cols = required_columns - set(df.columns)

if missing_cols:
    print("ERROR — Step 6C file missing columns:")
    print(sorted(missing_cols))
    sys.exit(1)

if len(df) != 13:
    print(
        f"ERROR — expected 13 gaps, found {len(df)}."
    )
    sys.exit(1)

# ------------------------------------------------------------
# Reviewed BA prioritisation
#
# Priority:
#   CRITICAL = absence blocks a core part of one or more
#              Persona 3 questions or blocks integration.
#   HIGH     = strongly affects completeness/explanatory value.
#   MEDIUM   = strengthens later decision-making but does not
#              independently form the main analytical spine.
#
# Source_Mode:
#   DIRECT_EXTERNAL = must be obtained from external evidence.
#   DERIVED         = preferably calculated after prerequisite
#                     external data are obtained.
#   SUPPLEMENTARY   = additional decision-support evidence.
# ------------------------------------------------------------

CONTROL = {

    "G01": {
        "Priority": "CRITICAL",
        "Source_Mode": "DIRECT_EXTERNAL",
        "Dependency_Order": 1,
        "Depends_On": "None",
        "Integration_Risk": "MEDIUM",
        "Priority_Rationale":
            "Q2 requires an occupation-level analytical dimension. "
            "Occupation identifiers also provide the common spine for "
            "multiple later workforce datasets."
    },

    "G02": {
        "Priority": "CRITICAL",
        "Source_Mode": "DIRECT_EXTERNAL",
        "Dependency_Order": 2,
        "Depends_On": "G01; G13",
        "Integration_Risk": "HIGH",
        "Priority_Rationale":
            "Occupation-by-industry exposure is essential for identifying "
            "occupations shared across CME-relevant sectors. Integration "
            "with NME depends on controlled industry mapping."
    },

    "G03": {
        "Priority": "CRITICAL",
        "Source_Mode": "DIRECT_EXTERNAL",
        "Dependency_Order": 2,
        "Depends_On": "G01",
        "Integration_Risk": "MEDIUM",
        "Priority_Rationale":
            "Q3 requires geographic overlap of workforce risk. "
            "Occupation-by-geography evidence is necessary before workforce "
            "pressure can be connected to NME state-level CME exposure."
    },

    "G04": {
        "Priority": "CRITICAL",
        "Source_Mode": "DIRECT_EXTERNAL",
        "Dependency_Order": 2,
        "Depends_On": "G01",
        "Integration_Risk": "MEDIUM",
        "Priority_Rationale":
            "Shortage status is a direct workforce-pressure component used "
            "across Q1, Q2 and Q3 and is entirely absent from NME."
    },

    "G05": {
        "Priority": "CRITICAL",
        "Source_Mode": "DIRECT_EXTERNAL",
        "Dependency_Order": 3,
        "Depends_On": "G01; G04",
        "Integration_Risk": "MEDIUM",
        "Priority_Rationale":
            "Shortage severity is required to distinguish stronger workforce "
            "pressure from a simple shortage/non-shortage classification and "
            "is explicitly required by Q3."
    },

    "G06": {
        "Priority": "CRITICAL",
        "Source_Mode": "DIRECT_EXTERNAL",
        "Dependency_Order": 3,
        "Depends_On": "G01",
        "Integration_Risk": "HIGH",
        "Priority_Rationale":
            "Projected workforce demand is explicitly required by Q1 and Q3. "
            "Historical NME employment trends cannot substitute for "
            "forward-looking workforce projections."
    },

    "G07": {
        "Priority": "HIGH",
        "Source_Mode": "DIRECT_EXTERNAL",
        "Dependency_Order": 4,
        "Depends_On": "G01; G04",
        "Integration_Risk": "MEDIUM",
        "Priority_Rationale":
            "Training and qualification gaps are one of the three explicit "
            "shortage-driver categories in Q2 and are required to explain "
            "why identified occupations face shortages."
    },

    "G08": {
        "Priority": "HIGH",
        "Source_Mode": "DIRECT_EXTERNAL",
        "Dependency_Order": 4,
        "Depends_On": "G01; G04",
        "Integration_Risk": "MEDIUM",
        "Priority_Rationale":
            "Suitability gaps are one of the three explicit Q2 shortage-driver "
            "categories and are required for driver classification."
    },

    "G09": {
        "Priority": "HIGH",
        "Source_Mode": "DIRECT_EXTERNAL",
        "Dependency_Order": 4,
        "Depends_On": "G01; G04",
        "Integration_Risk": "MEDIUM",
        "Priority_Rationale":
            "Employee-retention evidence is one of the three explicit Q2 "
            "shortage-driver categories. It must remain distinct from NME "
            "financial turnover."
    },

    "G10": {
        "Priority": "HIGH",
        "Source_Mode": "DERIVED",
        "Dependency_Order": 5,
        "Depends_On": "G02; G13",
        "Integration_Risk": "HIGH",
        "Priority_Rationale":
            "Cross-sector occupation coverage is required by Q2 and Q3 but "
            "can be derived from validated occupation-by-industry exposure "
            "after industry classifications are standardised."
    },

    "G11": {
        "Priority": "HIGH",
        "Source_Mode": "DERIVED",
        "Dependency_Order": 5,
        "Depends_On": "G03; G04; G05; G06",
        "Integration_Risk": "HIGH",
        "Priority_Rationale":
            "Geographic workforce pressure is a combined analytical construct. "
            "It should be derived after geographic occupation exposure, "
            "shortage evidence and projected demand are available rather than "
            "assuming one source must provide a ready-made pressure measure."
    },

    "G12": {
        "Priority": "MEDIUM",
        "Source_Mode": "SUPPLEMENTARY",
        "Dependency_Order": 6,
        "Depends_On": "G04; G05; G06; G10; G11",
        "Integration_Risk": "HIGH",
        "Priority_Rationale":
            "Partnership or intervention feasibility is useful after priority "
            "workforce needs are identified. It strengthens the decision layer "
            "of Q3 but should not be sourced before the underlying workforce "
            "priority evidence is established."
    },

    "G13": {
        "Priority": "CRITICAL",
        "Source_Mode": "DIRECT_EXTERNAL",
        "Dependency_Order": 1,
        "Depends_On": "None",
        "Integration_Risk": "HIGH",
        "Priority_Rationale":
            "The industry crosswalk is the main integration bridge between "
            "external workforce industry classifications and NME CME sector "
            "labels. Without controlled mapping, industry-based integration "
            "can produce incorrect matches."
    },
}

# ------------------------------------------------------------
# Validate control coverage
# ------------------------------------------------------------

input_gaps = set(
    df["Gap_ID"].astype(str).str.strip()
)

control_gaps = set(CONTROL.keys())

if input_gaps != control_gaps:
    print("ERROR — priority control does not match Step 6C gaps.")
    print("Input:", sorted(input_gaps))
    print("Control:", sorted(control_gaps))
    sys.exit(1)

control_df = pd.DataFrame(
    [
        {"Gap_ID": gap_id, **values}
        for gap_id, values in CONTROL.items()
    ]
)

result = df.merge(
    control_df,
    on="Gap_ID",
    how="left",
    validate="1:1",
)

# ------------------------------------------------------------
# Dependency groups
# ------------------------------------------------------------

def dependency_stage(order):
    if order == 1:
        return "FOUNDATION"
    elif order in {2, 3}:
        return "CORE WORKFORCE EVIDENCE"
    elif order == 4:
        return "SHORTAGE DRIVER EVIDENCE"
    elif order == 5:
        return "DERIVED ANALYTICS"
    elif order == 6:
        return "DECISION SUPPORT"
    return "REVIEW"

result["Dependency_Stage"] = (
    result["Dependency_Order"]
    .apply(dependency_stage)
)

# ------------------------------------------------------------
# Sort by Gap ID for stable register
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
# Validation
# ------------------------------------------------------------

row_count_pass = (
    len(result) == 13
)

gap_sequence_pass = (
    result["Gap_ID"].tolist()
    == [f"G{i:02d}" for i in range(1, 14)]
)

priority_values_pass = (
    set(result["Priority"])
    <= {"CRITICAL", "HIGH", "MEDIUM"}
)

source_mode_pass = (
    set(result["Source_Mode"])
    <= {"DIRECT_EXTERNAL", "DERIVED", "SUPPLEMENTARY"}
)

risk_values_pass = (
    set(result["Integration_Risk"])
    <= {"LOW", "MEDIUM", "HIGH"}
)

all_fields_pass = all(
    result[col]
    .fillna("")
    .astype(str)
    .str.strip()
    .ne("")
    .all()
    for col in [
        "Priority",
        "Source_Mode",
        "Depends_On",
        "Integration_Risk",
        "Priority_Rationale",
        "Dependency_Stage",
    ]
)

# G01 and G13 must be foundation items.
foundation_pass = (
    set(
        result.loc[
            result["Dependency_Order"] == 1,
            "Gap_ID"
        ]
    )
    == {"G01", "G13"}
)

# G10 and G11 must remain derived rather than being treated
# as automatically requiring standalone external datasets.
derived_pass = (
    set(
        result.loc[
            result["Source_Mode"] == "DERIVED",
            "Gap_ID"
        ]
    )
    == {"G10", "G11"}
)

# G12 should remain downstream supplementary decision evidence.
g12_pass = (
    result.loc[
        result["Gap_ID"] == "G12",
        "Priority"
    ].iloc[0] == "MEDIUM"
    and
    result.loc[
        result["Gap_ID"] == "G12",
        "Source_Mode"
    ].iloc[0] == "SUPPLEMENTARY"
    and
    result.loc[
        result["Gap_ID"] == "G12",
        "Dependency_Order"
    ].iloc[0] == 6
)

# Core shared gaps.
critical_gaps = set(
    result.loc[
        result["Priority"] == "CRITICAL",
        "Gap_ID"
    ]
)

expected_critical = {
    "G01",
    "G02",
    "G03",
    "G04",
    "G05",
    "G06",
    "G13",
}

critical_pass = (
    critical_gaps == expected_critical
)

# Q2 driver gaps must all be HIGH.
driver_priority_pass = all(
    result.loc[
        result["Gap_ID"] == gap,
        "Priority"
    ].iloc[0] == "HIGH"
    for gap in {"G07", "G08", "G09"}
)

# G13 integration risk must be HIGH.
crosswalk_risk_pass = (
    result.loc[
        result["Gap_ID"] == "G13",
        "Integration_Risk"
    ].iloc[0] == "HIGH"
)

overall_pass = all(
    [
        row_count_pass,
        gap_sequence_pass,
        priority_values_pass,
        source_mode_pass,
        risk_values_pass,
        all_fields_pass,
        foundation_pass,
        derived_pass,
        g12_pass,
        critical_pass,
        driver_priority_pass,
        crosswalk_risk_pass,
    ]
)

# ------------------------------------------------------------
# Save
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
# Console output
# ------------------------------------------------------------

print()
print("=" * 108)
print("STEP 6D — EXTERNAL GAP PRIORITY / DEPENDENCY / INTEGRATION RISK")
print("=" * 108)

print()
print(
    result[
        [
            "Gap_ID",
            "Requirement",
            "Related_Questions",
            "Priority",
            "Source_Mode",
            "Dependency_Order",
            "Integration_Risk",
        ]
    ].to_string(index=False)
)

print()
print("Priority counts:")
print(
    result["Priority"]
    .value_counts()
    .to_string()
)

print()
print("Source-mode counts:")
print(
    result["Source_Mode"]
    .value_counts()
    .to_string()
)

print()
print("Dependency stages:")
print(
    result[
        [
            "Gap_ID",
            "Dependency_Order",
            "Dependency_Stage",
            "Depends_On",
        ]
    ].to_string(index=False)
)

print()
print("Validation:")

print(
    "Exactly 13 gaps:",
    "PASS" if row_count_pass else "FAIL",
)

print(
    "Gap sequence G01-G13 preserved:",
    "PASS" if gap_sequence_pass else "FAIL",
)

print(
    "Priority values valid:",
    "PASS" if priority_values_pass else "FAIL",
)

print(
    "Source modes valid:",
    "PASS" if source_mode_pass else "FAIL",
)

print(
    "Integration-risk values valid:",
    "PASS" if risk_values_pass else "FAIL",
)

print(
    "All priority/dependency fields populated:",
    "PASS" if all_fields_pass else "FAIL",
)

print(
    "G01 and G13 are foundation dependencies:",
    "PASS" if foundation_pass else "FAIL",
)

print(
    "G10/G11 correctly treated as derived analytics:",
    "PASS" if derived_pass else "FAIL",
)

print(
    "G12 correctly remains downstream supplementary evidence:",
    "PASS" if g12_pass else "FAIL",
)

print(
    "Critical blocker set preserved:",
    "PASS" if critical_pass else "FAIL",
)

print(
    "Q2 driver gaps G07/G08/G09 prioritised HIGH:",
    "PASS" if driver_priority_pass else "FAIL",
)

print(
    "G13 crosswalk integration risk HIGH:",
    "PASS" if crosswalk_risk_pass else "FAIL",
)

print()
print(
    "STEP 6D VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print("INTERPRETATION:")
print(
    "The priority register defines which NME gaps are most "
    "important to resolve later. It does not identify or "
    "approve any specific external dataset."
)

print()
print(
    "NEXT: Step 6E will consolidate the final Step 6 gap "
    "register, validate the overall NME gap logic, write the "
    "Step 6 audit log, and then prepare the Step 6 Git commit."
)

if not overall_pass:
    sys.exit(1)
