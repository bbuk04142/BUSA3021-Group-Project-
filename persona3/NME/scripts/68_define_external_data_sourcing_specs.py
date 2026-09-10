from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 6C
# External Data Sourcing Specifications
#
# Purpose:
#   Convert the 13 consolidated NME gaps into explicit
#   external-data sourcing specifications.
#
# IMPORTANT:
#   This step defines WHAT data must be sourced.
#   It does NOT select or claim that a specific external
#   dataset/source satisfies the requirement.
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"

INPUT_FILE = (
    FEAS_DIR
    / "06b_consolidated_external_gap_register.csv"
)

OUTPUT_FILE = (
    FEAS_DIR
    / "06c_external_data_sourcing_specifications.csv"
)

if not INPUT_FILE.exists():
    print("ERROR — Step 6B file not found:")
    print(INPUT_FILE)
    sys.exit(1)

df = pd.read_csv(INPUT_FILE)

# ------------------------------------------------------------
# Validate Step 6B input
# ------------------------------------------------------------

required_columns = {
    "Gap_ID",
    "Requirement_ID",
    "Requirement",
    "Related_Questions",
    "NME_Status",
}

missing = required_columns - set(df.columns)

if missing:
    print("ERROR — Step 6B file missing columns:")
    print(sorted(missing))
    sys.exit(1)

if len(df) != 13:
    print(
        "ERROR — expected 13 consolidated gaps, "
        f"found {len(df)}."
    )
    sys.exit(1)

# ------------------------------------------------------------
# Reviewed sourcing specifications
#
# These specifications describe the minimum analytical form
# required to fill each gap. They do not assert availability
# from any particular external source.
# ------------------------------------------------------------

SPEC = {

    "G01": {
        "Required_Grain":
            "Occupation",
        "Required_Geography":
            "Australia; state/territory preferred where available",
        "Required_Time_Coverage":
            "Current or most recent available period",
        "Minimum_Required_Fields":
            "Occupation identifier; occupation name; occupation classification/code",
        "Likely_Join_Keys":
            "Occupation code",
        "Integration_Dependency":
            "Provides the occupation dimension required by G02-G10.",
        "Sourcing_Objective":
            "Establish a consistent occupation dimension for workforce-risk analysis."
    },

    "G02": {
        "Required_Grain":
            "Occupation x Industry",
        "Required_Geography":
            "Australia; state/territory breakdown desirable",
        "Required_Time_Coverage":
            "Current or most recent available employment period",
        "Minimum_Required_Fields":
            "Occupation code; occupation name; industry code/name; employment count or share",
        "Likely_Join_Keys":
            "Occupation code; industry code",
        "Integration_Dependency":
            "Requires G01 occupation dimension and G13 industry crosswalk for NME integration.",
        "Sourcing_Objective":
            "Measure which occupations are materially represented across CME-relevant industries."
    },

    "G03": {
        "Required_Grain":
            "Occupation x Geography",
        "Required_Geography":
            "State/territory minimum; finer geography desirable if consistently available",
        "Required_Time_Coverage":
            "Current or most recent available period",
        "Minimum_Required_Fields":
            "Occupation code; occupation name; state/territory or geographic identifier; employment or workforce measure",
        "Likely_Join_Keys":
            "Occupation code; state/territory",
        "Integration_Dependency":
            "Requires G01 occupation dimension; geographic labels must be compatible with NME state categories.",
        "Sourcing_Objective":
            "Identify geographic overlap between occupation exposure and CME locations."
    },

    "G04": {
        "Required_Grain":
            "Occupation; occupation x geography preferred",
        "Required_Geography":
            "National and/or state/territory",
        "Required_Time_Coverage":
            "Current or most recent shortage assessment",
        "Minimum_Required_Fields":
            "Occupation code; occupation name; shortage status; geography where available; assessment period",
        "Likely_Join_Keys":
            "Occupation code; geography where applicable",
        "Integration_Dependency":
            "Must join to occupation exposure data before workforce pressure can be linked to CME sectors.",
        "Sourcing_Objective":
            "Determine which occupations are currently assessed as being in shortage."
    },

    "G05": {
        "Required_Grain":
            "Occupation; occupation x geography where available",
        "Required_Geography":
            "National and/or state/territory",
        "Required_Time_Coverage":
            "Current or most recent assessment period",
        "Minimum_Required_Fields":
            "Occupation code; shortage severity indicator, rank, score or comparable intensity measure; geography if available",
        "Likely_Join_Keys":
            "Occupation code; geography where applicable",
        "Integration_Dependency":
            "Must be analytically compatible with G04 shortage status and G03 geographic occupation exposure.",
        "Sourcing_Objective":
            "Differentiate the relative intensity of workforce shortages rather than using a simple shortage/non-shortage flag."
    },

    "G06": {
        "Required_Grain":
            "Occupation; occupation x industry and/or geography preferred",
        "Required_Geography":
            "Australia; state/territory preferred",
        "Required_Time_Coverage":
            "Forward-looking projection horizon with explicit base and target years",
        "Minimum_Required_Fields":
            "Occupation code; projected employment/demand; growth amount and/or growth rate; base year; target year; geography/industry where available",
        "Likely_Join_Keys":
            "Occupation code; industry code and/or geography",
        "Integration_Dependency":
            "Requires occupation and industry/geography compatibility before integration with NME exposure.",
        "Sourcing_Objective":
            "Measure expected future workforce demand rather than historical employment change."
    },

    "G07": {
        "Required_Grain":
            "Occupation",
        "Required_Geography":
            "National; state/territory where available",
        "Required_Time_Coverage":
            "Current or most recent shortage-driver assessment",
        "Minimum_Required_Fields":
            "Occupation code; training or qualification gap indicator; evidence/category describing training-related shortage cause",
        "Likely_Join_Keys":
            "Occupation code",
        "Integration_Dependency":
            "Must align with occupations identified in G04/G05.",
        "Sourcing_Objective":
            "Determine whether identified shortages are associated with insufficient training or qualification supply."
    },

    "G08": {
        "Required_Grain":
            "Occupation",
        "Required_Geography":
            "National; state/territory where available",
        "Required_Time_Coverage":
            "Current or most recent shortage-driver assessment",
        "Minimum_Required_Fields":
            "Occupation code; suitability gap indicator; evidence/category describing applicant or worker suitability constraints",
        "Likely_Join_Keys":
            "Occupation code",
        "Integration_Dependency":
            "Must align with occupations identified in G04/G05.",
        "Sourcing_Objective":
            "Determine whether shortages are associated with worker or applicant suitability constraints."
    },

    "G09": {
        "Required_Grain":
            "Occupation",
        "Required_Geography":
            "National; state/territory where available",
        "Required_Time_Coverage":
            "Current or recent period",
        "Minimum_Required_Fields":
            "Occupation code; retention or employee-turnover indicator; evidence/category describing retention-related workforce pressure",
        "Likely_Join_Keys":
            "Occupation code",
        "Integration_Dependency":
            "Must distinguish employee retention/turnover from NME financial turnover.",
        "Sourcing_Objective":
            "Determine whether shortages or workforce risks are associated with employee-retention problems."
    },

    "G10": {
        "Required_Grain":
            "Occupation x Industry",
        "Required_Geography":
            "Australia; geographic extension desirable",
        "Required_Time_Coverage":
            "Current or most recent compatible period",
        "Minimum_Required_Fields":
            "Occupation code; industry code/name; employment/exposure measure sufficient to count industry coverage",
        "Likely_Join_Keys":
            "Occupation code; industry code",
        "Integration_Dependency":
            "Derived from G02 after industry classifications are standardised through G13.",
        "Sourcing_Objective":
            "Identify occupations whose workforce risk is shared across multiple CME-relevant sectors."
    },

    "G11": {
        "Required_Grain":
            "Occupation x Geography, with shortage/pressure indicator",
        "Required_Geography":
            "State/territory minimum",
        "Required_Time_Coverage":
            "Current shortage period; projection period where combined pressure is assessed",
        "Minimum_Required_Fields":
            "Occupation code; geography; shortage status/severity; employment/exposure and/or projected demand",
        "Likely_Join_Keys":
            "Occupation code; state/territory",
        "Integration_Dependency":
            "Analytically derived from G03-G06 rather than necessarily requiring one standalone source.",
        "Sourcing_Objective":
            "Identify where workforce shortages and future demand overlap geographically."
    },

    "G12": {
        "Required_Grain":
            "Initiative/program/partnership option linked to workforce need",
        "Required_Geography":
            "Relevant state/territory and/or sector",
        "Required_Time_Coverage":
            "Current planning period",
        "Minimum_Required_Fields":
            "Intervention type; target occupation/skill; target geography/sector; delivery capacity or reach; feasibility constraint where available",
        "Likely_Join_Keys":
            "Occupation/skill; industry/sector; geography",
        "Integration_Dependency":
            "Requires workforce priorities from G04-G11 before intervention feasibility can be meaningfully assessed.",
        "Sourcing_Objective":
            "Assess whether high-priority workforce needs can be addressed through realistic cross-CME partnerships or initiatives."
    },

    "G13": {
        "Required_Grain":
            "Industry classification mapping",
        "Required_Geography":
            "Not geography-dependent",
        "Required_Time_Coverage":
            "Classification version compatible with sourced workforce data",
        "Minimum_Required_Fields":
            "External industry code; external industry name; mapped NME CME sector/category; mapping rule or confidence",
        "Likely_Join_Keys":
            "External industry code; standardised industry label",
        "Integration_Dependency":
            "Critical integration bridge between external workforce industry data and NME CME sector labels.",
        "Sourcing_Objective":
            "Create a controlled crosswalk that allows external workforce data to be integrated with NME industry categories."
    },
}

# ------------------------------------------------------------
# Validate specification coverage
# ------------------------------------------------------------

expected_gaps = set(
    df["Gap_ID"].astype(str).str.strip()
)

spec_gaps = set(SPEC.keys())

if expected_gaps != spec_gaps:
    print("ERROR — specification Gap IDs do not match Step 6B.")
    print("Input:", sorted(expected_gaps))
    print("Spec:", sorted(spec_gaps))
    sys.exit(1)

# ------------------------------------------------------------
# Merge specifications onto validated Step 6B register
# ------------------------------------------------------------

spec_df = pd.DataFrame(
    [
        {"Gap_ID": gap_id, **values}
        for gap_id, values in SPEC.items()
    ]
)

result = df.merge(
    spec_df,
    on="Gap_ID",
    how="left",
    validate="1:1",
)

# ------------------------------------------------------------
# Add specification status
# ------------------------------------------------------------

spec_columns = [
    "Required_Grain",
    "Required_Geography",
    "Required_Time_Coverage",
    "Minimum_Required_Fields",
    "Likely_Join_Keys",
    "Integration_Dependency",
    "Sourcing_Objective",
]

result["Sourcing_Spec_Status"] = result[
    spec_columns
].apply(
    lambda row:
        "DEFINED"
        if all(
            pd.notna(v)
            and str(v).strip() != ""
            for v in row
        )
        else "INCOMPLETE",
    axis=1,
)

# ------------------------------------------------------------
# Validation
# ------------------------------------------------------------

row_count_pass = (
    len(result) == 13
)

gap_id_pass = (
    result["Gap_ID"].tolist()
    == [f"G{i:02d}" for i in range(1, 14)]
)

all_defined_pass = (
    set(result["Sourcing_Spec_Status"])
    == {"DEFINED"}
)

required_fields_pass = all(
    result[col]
    .fillna("")
    .astype(str)
    .str.strip()
    .ne("")
    .all()
    for col in spec_columns
)

# Core occupation-related gaps should include occupation
# as part of the required grain.
occupation_grain_gaps = {
    "G01", "G02", "G03", "G04", "G05",
    "G06", "G07", "G08", "G09", "G10", "G11"
}

occupation_grain_pass = all(
    "occupation"
    in result.loc[
        result["Gap_ID"] == gap,
        "Required_Grain"
    ].iloc[0].lower()
    for gap in occupation_grain_gaps
)

# G03 and G11 require state/territory minimum geography.
geo_pass = all(
    "state/territory"
    in result.loc[
        result["Gap_ID"] == gap,
        "Required_Geography"
    ].iloc[0].lower()
    for gap in {"G03", "G11"}
)

# G06 must be explicitly forward-looking.
projection_pass = (
    "forward-looking"
    in result.loc[
        result["Gap_ID"] == "G06",
        "Required_Time_Coverage"
    ].iloc[0].lower()
)

# G13 must be the industry integration bridge.
crosswalk_pass = (
    "crosswalk"
    in result.loc[
        result["Gap_ID"] == "G13",
        "Sourcing_Objective"
    ].iloc[0].lower()
)

# G09 must explicitly distinguish employee turnover from
# NME financial turnover.
retention_control_pass = (
    "financial turnover"
    in result.loc[
        result["Gap_ID"] == "G09",
        "Integration_Dependency"
    ].iloc[0].lower()
)

# G11 should be treated as potentially derived rather than
# incorrectly assuming one source must provide everything.
pressure_derivation_pass = (
    "derived"
    in result.loc[
        result["Gap_ID"] == "G11",
        "Integration_Dependency"
    ].iloc[0].lower()
)

overall_pass = all(
    [
        row_count_pass,
        gap_id_pass,
        all_defined_pass,
        required_fields_pass,
        occupation_grain_pass,
        geo_pass,
        projection_pass,
        crosswalk_pass,
        retention_control_pass,
        pressure_derivation_pass,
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
# Console report
# ------------------------------------------------------------

print()
print("=" * 100)
print("STEP 6C — EXTERNAL DATA SOURCING SPECIFICATIONS")
print("=" * 100)

print()
print(
    result[
        [
            "Gap_ID",
            "Requirement_ID",
            "Requirement",
            "Related_Questions",
            "Required_Grain",
            "Required_Geography",
        ]
    ].to_string(index=False)
)

print()
print("Sourcing specification status:")
print(
    result["Sourcing_Spec_Status"]
    .value_counts()
    .to_string()
)

print()
print("Validation:")

print(
    "Exactly 13 gaps:",
    "PASS" if row_count_pass else "FAIL",
)

print(
    "Gap sequence G01-G13 preserved:",
    "PASS" if gap_id_pass else "FAIL",
)

print(
    "All sourcing specifications DEFINED:",
    "PASS" if all_defined_pass else "FAIL",
)

print(
    "All required specification fields populated:",
    "PASS" if required_fields_pass else "FAIL",
)

print(
    "Occupation grain preserved for workforce gaps:",
    "PASS" if occupation_grain_pass else "FAIL",
)

print(
    "Geographic gaps require state/territory minimum:",
    "PASS" if geo_pass else "FAIL",
)

print(
    "Projection gap explicitly forward-looking:",
    "PASS" if projection_pass else "FAIL",
)

print(
    "Industry crosswalk explicitly defined:",
    "PASS" if crosswalk_pass else "FAIL",
)

print(
    "Employee turnover vs financial turnover control preserved:",
    "PASS" if retention_control_pass else "FAIL",
)

print(
    "Geographic workforce pressure can be derived across sources:",
    "PASS" if pressure_derivation_pass else "FAIL",
)

print()
print(
    "STEP 6C VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NEXT: Step 6D will assign sourcing priority and "
    "criticality, identify dependency order, and classify "
    "integration risk for the 13 external-data gaps."
)

if not overall_pass:
    sys.exit(1)
