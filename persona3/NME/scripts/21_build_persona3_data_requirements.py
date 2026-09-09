from pathlib import Path
import pandas as pd

# ---------------------------------------------------------
# NME Persona 3 Feasibility Audit
# Step 2: Define Persona 3 data requirements
#
# IMPORTANT:
# This step is source-neutral.
# It defines what data the Persona 3 questions require.
# It does NOT assess whether NME contains the data.
# ---------------------------------------------------------

OUTPUT_DIR = Path("persona3/NME/feasibility")
OUTPUT_FILE = OUTPUT_DIR / "02_persona3_data_requirements.csv"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


requirements = [

    # =====================================================
    # CME CONTEXT
    # =====================================================

    {
        "Requirement_ID": "R01",
        "Requirement": "CME Industry / Sector",
        "Requirement_Group": "CME Context",
        "Definition": (
            "Industry or sector classification used to segment Australian "
            "co-operatives and mutual enterprises."
        ),
        "Required_Granularity": "Industry / Sector",
        "Direct_or_Derived": "Direct",
        "Required_Q1": "Yes",
        "Required_Q2": "Yes",
        "Required_Q3": "Yes",
        "Criticality": "Critical",
        "Preferred_Join_Dimensions": "Industry",
        "Why_Needed": (
            "Required to compare CME scale and workforce pressure across sectors "
            "and to identify cross-sector occupation risks."
        ),
    },

    {
        "Requirement_ID": "R02",
        "Requirement": "State / Territory",
        "Requirement_Group": "CME Context",
        "Definition": (
            "Australian State or Territory associated with CME activity."
        ),
        "Required_Granularity": "State / Territory",
        "Direct_or_Derived": "Direct",
        "Required_Q1": "Yes",
        "Required_Q2": "No",
        "Required_Q3": "Yes",
        "Criticality": "Critical",
        "Preferred_Join_Dimensions": "State",
        "Why_Needed": (
            "Required to compare CME concentration and workforce pressure "
            "geographically."
        ),
    },

    {
        "Requirement_ID": "R03",
        "Requirement": "CME Organisation Count",
        "Requirement_Group": "CME Context",
        "Definition": (
            "Number of CME organisations within a defined sector or geography."
        ),
        "Required_Granularity": "Industry and/or State",
        "Direct_or_Derived": "Direct or aggregated",
        "Required_Q1": "Yes",
        "Required_Q2": "No",
        "Required_Q3": "Yes",
        "Criticality": "High",
        "Preferred_Join_Dimensions": "Industry | State",
        "Why_Needed": (
            "Provides one measure of CME scale and organisational coverage."
        ),
    },

    {
        "Requirement_ID": "R04",
        "Requirement": "Turnover / Revenue",
        "Requirement_Group": "CME Context",
        "Definition": (
            "Gross turnover or revenue used as an indicator of CME economic scale."
        ),
        "Required_Granularity": "Industry and/or State and/or Organisation",
        "Direct_or_Derived": "Direct",
        "Required_Q1": "Yes",
        "Required_Q2": "No",
        "Required_Q3": "Yes",
        "Criticality": "High",
        "Preferred_Join_Dimensions": "Industry | State | Organisation",
        "Why_Needed": (
            "Supports assessment of the economic significance of CME sectors "
            "and locations."
        ),
    },

    {
        "Requirement_ID": "R05",
        "Requirement": "Assets",
        "Requirement_Group": "CME Context",
        "Definition": (
            "Gross assets used as an additional indicator of CME economic scale."
        ),
        "Required_Granularity": "Industry and/or State and/or Organisation",
        "Direct_or_Derived": "Direct",
        "Required_Q1": "Supporting",
        "Required_Q2": "No",
        "Required_Q3": "Supporting",
        "Criticality": "Medium",
        "Preferred_Join_Dimensions": "Industry | State | Organisation",
        "Why_Needed": (
            "Provides a supplementary measure of sector and organisational scale."
        ),
    },

    {
        "Requirement_ID": "R06",
        "Requirement": "Membership",
        "Requirement_Group": "CME Context",
        "Definition": (
            "Number of memberships or members associated with CME activity."
        ),
        "Required_Granularity": "Industry and/or State",
        "Direct_or_Derived": "Direct",
        "Required_Q1": "Supporting",
        "Required_Q2": "No",
        "Required_Q3": "Yes",
        "Criticality": "Medium",
        "Preferred_Join_Dimensions": "Industry | State",
        "Why_Needed": (
            "Provides an indicator of CME reach and potential partnership coverage."
        ),
    },

    {
        "Requirement_ID": "R07",
        "Requirement": "CME Employment",
        "Requirement_Group": "CME Context",
        "Definition": (
            "Direct employment or workforce headcount associated with CME activity."
        ),
        "Required_Granularity": "Industry and/or State",
        "Direct_or_Derived": "Direct",
        "Required_Q1": "Yes",
        "Required_Q2": "Supporting",
        "Required_Q3": "Yes",
        "Criticality": "Critical",
        "Preferred_Join_Dimensions": "Industry | State",
        "Why_Needed": (
            "Measures the workforce exposure of CME sectors and geographic areas."
        ),
    },

    # =====================================================
    # WORKFORCE STRUCTURE
    # =====================================================

    {
        "Requirement_ID": "R08",
        "Requirement": "Occupation",
        "Requirement_Group": "Workforce Structure",
        "Definition": (
            "A defined occupation or occupational group within the labour market."
        ),
        "Required_Granularity": "Occupation",
        "Direct_or_Derived": "Direct",
        "Required_Q1": "Yes",
        "Required_Q2": "Yes",
        "Required_Q3": "Yes",
        "Criticality": "Critical",
        "Preferred_Join_Dimensions": "Occupation",
        "Why_Needed": (
            "Provides the core workforce unit required to identify specific "
            "labour shortages and workforce risks."
        ),
    },

    {
        "Requirement_ID": "R09",
        "Requirement": "Occupation × Industry Employment",
        "Requirement_Group": "Workforce Structure",
        "Definition": (
            "Employment of an occupation within one or more industries."
        ),
        "Required_Granularity": "Occupation × Industry",
        "Direct_or_Derived": "Direct or derived",
        "Required_Q1": "Yes",
        "Required_Q2": "Yes",
        "Required_Q3": "Yes",
        "Criticality": "Critical",
        "Preferred_Join_Dimensions": "Occupation | Industry",
        "Why_Needed": (
            "Required to connect labour-market occupations to CME sectors and "
            "identify occupations shared across sectors."
        ),
    },

    {
        "Requirement_ID": "R10",
        "Requirement": "Occupation × Geography",
        "Requirement_Group": "Workforce Structure",
        "Definition": (
            "Occupation-level workforce data disaggregated by Australian geography."
        ),
        "Required_Granularity": "Occupation × State / Territory",
        "Direct_or_Derived": "Direct",
        "Required_Q1": "Yes",
        "Required_Q2": "Supporting",
        "Required_Q3": "Yes",
        "Criticality": "Critical",
        "Preferred_Join_Dimensions": "Occupation | State",
        "Why_Needed": (
            "Required to align occupation-level workforce conditions with "
            "state-level CME activity."
        ),
    },

    # =====================================================
    # WORKFORCE PRESSURE
    # =====================================================

    {
        "Requirement_ID": "R11",
        "Requirement": "Shortage Status",
        "Requirement_Group": "Workforce Pressure",
        "Definition": (
            "Indicator showing whether an occupation is currently in shortage."
        ),
        "Required_Granularity": "Occupation and preferably Occupation × Geography",
        "Direct_or_Derived": "Direct",
        "Required_Q1": "Yes",
        "Required_Q2": "Yes",
        "Required_Q3": "Yes",
        "Criticality": "Critical",
        "Preferred_Join_Dimensions": "Occupation | State",
        "Why_Needed": (
            "Provides the core indicator for identifying current workforce pressure."
        ),
    },

    {
        "Requirement_ID": "R12",
        "Requirement": "Shortage Severity",
        "Requirement_Group": "Workforce Pressure",
        "Definition": (
            "Comparable measure indicating how severe workforce shortage is "
            "across occupations or locations."
        ),
        "Required_Granularity": "Occupation and preferably Occupation × Geography",
        "Direct_or_Derived": "Direct or derived",
        "Required_Q1": "Yes",
        "Required_Q2": "Yes",
        "Required_Q3": "Yes",
        "Criticality": "High",
        "Preferred_Join_Dimensions": "Occupation | State",
        "Why_Needed": (
            "Allows workforce pressures to be prioritised rather than treated "
            "as equally important."
        ),
    },

    {
        "Requirement_ID": "R13",
        "Requirement": "Projected Workforce Demand",
        "Requirement_Group": "Workforce Pressure",
        "Definition": (
            "Forward-looking employment growth, demand or workforce projection."
        ),
        "Required_Granularity": (
            "Occupation and preferably Occupation × State and/or Industry"
        ),
        "Direct_or_Derived": "Direct",
        "Required_Q1": "Yes",
        "Required_Q2": "Supporting",
        "Required_Q3": "Yes",
        "Criticality": "Critical",
        "Preferred_Join_Dimensions": "Occupation | State | Industry | Time",
        "Why_Needed": (
            "Distinguishes current shortages from occupations likely to face "
            "increasing future workforce pressure."
        ),
    },

    {
        "Requirement_ID": "R14",
        "Requirement": "Recruitment Difficulty",
        "Requirement_Group": "Workforce Pressure",
        "Definition": (
            "Evidence that employers experience difficulty recruiting workers "
            "for an occupation or workforce category."
        ),
        "Required_Granularity": "Occupation and/or Industry",
        "Direct_or_Derived": "Direct",
        "Required_Q1": "Supporting",
        "Required_Q2": "Yes",
        "Required_Q3": "Yes",
        "Criticality": "High",
        "Preferred_Join_Dimensions": "Occupation | Industry",
        "Why_Needed": (
            "Provides evidence that workforce pressure reflects real recruitment "
            "constraints rather than workforce size alone."
        ),
    },

    # =====================================================
    # WORKFORCE DRIVERS
    # =====================================================

    {
        "Requirement_ID": "R15",
        "Requirement": "Training / Qualification Gap",
        "Requirement_Group": "Workforce Driver",
        "Definition": (
            "Evidence that workforce shortage is related to training capacity, "
            "qualifications or skill-development constraints."
        ),
        "Required_Granularity": "Occupation and/or Industry",
        "Direct_or_Derived": "Direct or derived",
        "Required_Q1": "No",
        "Required_Q2": "Yes",
        "Required_Q3": "Yes",
        "Criticality": "High",
        "Preferred_Join_Dimensions": "Occupation | Industry",
        "Why_Needed": (
            "Helps identify whether training or qualification interventions "
            "could address a shortage."
        ),
    },

    {
        "Requirement_ID": "R16",
        "Requirement": "Suitability Gap",
        "Requirement_Group": "Workforce Driver",
        "Definition": (
            "Evidence that available workers do not adequately match employer "
            "requirements, skills, experience or job suitability."
        ),
        "Required_Granularity": "Occupation and/or Industry",
        "Direct_or_Derived": "Direct or derived",
        "Required_Q1": "No",
        "Required_Q2": "Yes",
        "Required_Q3": "Yes",
        "Criticality": "High",
        "Preferred_Join_Dimensions": "Occupation | Industry",
        "Why_Needed": (
            "Distinguishes a labour supply problem from a worker-job matching "
            "or suitability problem."
        ),
    },

    {
        "Requirement_ID": "R17",
        "Requirement": "Retention / Staff Turnover",
        "Requirement_Group": "Workforce Driver",
        "Definition": (
            "Evidence of employee retention difficulty, staff turnover or "
            "workforce exits."
        ),
        "Required_Granularity": "Occupation and/or Industry",
        "Direct_or_Derived": "Direct or derived",
        "Required_Q1": "No",
        "Required_Q2": "Yes",
        "Required_Q3": "Yes",
        "Criticality": "High",
        "Preferred_Join_Dimensions": "Occupation | Industry",
        "Why_Needed": (
            "Helps determine whether workforce pressure is caused by retention "
            "rather than recruitment or training alone."
        ),
    },

    # =====================================================
    # INTEGRATION / DECISION REQUIREMENTS
    # =====================================================

    {
        "Requirement_ID": "R18",
        "Requirement": "Cross-sector Occupation Coverage",
        "Requirement_Group": "Integration / Decision",
        "Definition": (
            "Number or range of relevant sectors in which the same occupation "
            "has material workforce exposure."
        ),
        "Required_Granularity": "Occupation × Industry",
        "Direct_or_Derived": "Derived",
        "Required_Q1": "Supporting",
        "Required_Q2": "Yes",
        "Required_Q3": "Yes",
        "Criticality": "High",
        "Preferred_Join_Dimensions": "Occupation | Industry",
        "Why_Needed": (
            "Identifies occupations where a workforce intervention could benefit "
            "multiple CME sectors."
        ),
    },

    {
        "Requirement_ID": "R19",
        "Requirement": "Geographic Workforce Pressure",
        "Requirement_Group": "Integration / Decision",
        "Definition": (
            "Combined workforce pressure for an occupation within a geographic area."
        ),
        "Required_Granularity": "Occupation × State / Territory",
        "Direct_or_Derived": "Derived",
        "Required_Q1": "Yes",
        "Required_Q2": "Supporting",
        "Required_Q3": "Yes",
        "Criticality": "Critical",
        "Preferred_Join_Dimensions": "Occupation | State",
        "Why_Needed": (
            "Allows workforce shortages to be aligned with geographic CME exposure."
        ),
    },

    {
        "Requirement_ID": "R20",
        "Requirement": "Partnership / Intervention Feasibility",
        "Requirement_Group": "Integration / Decision",
        "Definition": (
            "Evidence or indicators showing whether a proposed workforce "
            "partnership or intervention is practically feasible and sufficiently "
            "broad in coverage."
        ),
        "Required_Granularity": (
            "Occupation and/or Industry and/or Geography depending on intervention"
        ),
        "Direct_or_Derived": "Direct or derived",
        "Required_Q1": "No",
        "Required_Q2": "Supporting",
        "Required_Q3": "Yes",
        "Criticality": "High",
        "Preferred_Join_Dimensions": "Occupation | Industry | State",
        "Why_Needed": (
            "Q3 requires prioritisation based not only on workforce pressure "
            "but also on whether an intervention can realistically reach the "
            "relevant CME workforce."
        ),
    },

    {
        "Requirement_ID": "R21",
        "Requirement": "Industry Classification Crosswalk",
        "Requirement_Group": "Integration / Decision",
        "Definition": (
            "A documented mapping between NME CME sector categories and industry "
            "classifications used by external workforce datasets."
        ),
        "Required_Granularity": "Industry classification mapping",
        "Direct_or_Derived": "Derived / technical",
        "Required_Q1": "Yes",
        "Required_Q2": "Yes",
        "Required_Q3": "Yes",
        "Criticality": "Critical",
        "Preferred_Join_Dimensions": "Industry",
        "Why_Needed": (
            "External workforce data may use different industry classifications. "
            "A defensible crosswalk is required before joining those datasets "
            "to NME sector data."
        ),
    },
]


df = pd.DataFrame(requirements)


# ---------------------------------------------------------
# Validation
# ---------------------------------------------------------

expected_columns = [
    "Requirement_ID",
    "Requirement",
    "Requirement_Group",
    "Definition",
    "Required_Granularity",
    "Direct_or_Derived",
    "Required_Q1",
    "Required_Q2",
    "Required_Q3",
    "Criticality",
    "Preferred_Join_Dimensions",
    "Why_Needed",
]

if list(df.columns) != expected_columns:
    raise ValueError("Unexpected requirements table schema.")

if len(df) != 21:
    raise ValueError(
        f"Expected 21 requirements, but found {len(df)}."
    )

expected_ids = [f"R{i:02d}" for i in range(1, 22)]

if df["Requirement_ID"].tolist() != expected_ids:
    raise ValueError(
        "Requirement IDs are not continuous from R01 to R21."
    )

if df["Requirement_ID"].duplicated().any():
    raise ValueError("Duplicate Requirement_ID detected.")

if df["Requirement"].duplicated().any():
    raise ValueError("Duplicate Requirement name detected.")

valid_groups = {
    "CME Context",
    "Workforce Structure",
    "Workforce Pressure",
    "Workforce Driver",
    "Integration / Decision",
}

unexpected_groups = set(df["Requirement_Group"]) - valid_groups

if unexpected_groups:
    raise ValueError(
        f"Unexpected requirement groups: {unexpected_groups}"
    )


# ---------------------------------------------------------
# Export
# ---------------------------------------------------------

df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)


# ---------------------------------------------------------
# Console summary
# ---------------------------------------------------------

print("=" * 80)
print("PERSONA 3 DATA REQUIREMENTS — STEP 2")
print("=" * 80)

print(f"Requirements defined: {len(df)}")
print()

print("Requirement groups:")
for group, count in (
    df["Requirement_Group"]
    .value_counts()
    .sort_index()
    .items()
):
    print(f"  {group}: {count}")

print()

print("Criticality:")
for level, count in (
    df["Criticality"]
    .value_counts()
    .items()
):
    print(f"  {level}: {count}")

print()

for question in ["Required_Q1", "Required_Q2", "Required_Q3"]:
    count = df[question].isin(["Yes", "Supporting"]).sum()
    print(f"{question}: {count} relevant requirements")

print()

print("Validation:")
print("  Schema: PASS")
print("  Requirement count = 21: PASS")
print("  IDs R01-R21 continuous: PASS")
print("  Duplicate IDs: NONE")
print("  Duplicate requirement names: NONE")
print("  Requirement groups: PASS")

print()

print("Output saved to:")
print(OUTPUT_FILE)

print()
print("IMPORTANT:")
print("- This file defines Persona 3 analytical data requirements.")
print("- It does NOT assess NME availability yet.")
print("- It does NOT modify any existing NME structured data.")
print("- NME availability and granularity will be tested in Step 3.")
