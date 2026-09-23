from pathlib import Path
import pandas as pd

print("=" * 96)
print("WCM PHASE 5 - STEP 03")
print("Q2 REQUIREMENT-BY-REQUIREMENT FEASIBILITY ASSESSMENT")
print("=" * 96)

turnover_path = Path(
    "persona3/WCM/cleaned_data/wcm_top300_turnover_cleaned.csv"
)

gdp_path = Path(
    "persona3/WCM/cleaned_data/wcm_top300_turnover_gdp_per_capita_cleaned.csv"
)

turnover = pd.read_csv(turnover_path, dtype=str)
gdp = pd.read_csv(gdp_path, dtype=str)

QUESTION = (
    "Which occupations create the most widespread workforce risk across "
    "multiple CME sectors, and are these shortages primarily associated "
    "with training, suitability or employee-retention gaps?"
)

print("\nQ2:")
print(QUESTION)

all_columns = sorted(
    set(turnover.columns).union(set(gdp.columns))
)

# ---------------------------------------------------------------------
# 1. Search for direct Q2 fields
# ---------------------------------------------------------------------

print("\n[1] DIRECT Q2 FIELD SEARCH")

search_groups = {
    "Occupation identity": [
        "occupation",
        "anzsco",
        "job_title",
        "job_role",
    ],
    "Sector / economic activity": [
        "economic_activity",
        "sector",
        "industry",
    ],
    "Shortage / workforce risk": [
        "shortage",
        "workforce_risk",
        "labour_shortage",
        "skills_shortage",
    ],
    "Training gap": [
        "training",
        "training_gap",
    ],
    "Suitability gap": [
        "suitability",
        "suitability_gap",
    ],
    "Retention gap": [
        "retention",
        "employee_retention",
        "turnover_rate",
        "attrition",
    ],
}

field_results = {}

for requirement, keywords in search_groups.items():

    matches = [
        column
        for column in all_columns
        if any(
            keyword.lower() in column.lower()
            for keyword in keywords
        )
    ]

    field_results[requirement] = matches

    print(f"\n{requirement}:")
    if matches:
        for match in matches:
            print(f"  FOUND: {match}")
    else:
        print("  NO DIRECT FIELD FOUND")

# ---------------------------------------------------------------------
# 2. Confirm what employee data actually means
# ---------------------------------------------------------------------

print("\n[2] EMPLOYEE DATA CHECK")

employee_fields = [
    column
    for column in turnover.columns
    if "employee" in column.lower()
]

print("Employee-related WCM fields:")

for column in employee_fields:
    non_missing = turnover[column].notna().sum()
    print(f"  {column}: non-missing={non_missing}")

print(
    "\nInterpretation check: these fields describe employee count, "
    "reference date, measurement type, source and availability. "
    "They do not directly measure employee retention, attrition, "
    "turnover rate or reasons for workforce shortages."
)

# ---------------------------------------------------------------------
# 3. Confirm sector evidence
# ---------------------------------------------------------------------

print("\n[3] SECTOR / ECONOMIC-ACTIVITY EVIDENCE")

activity_counts = (
    turnover["economic_activity_standardised"]
    .value_counts(dropna=False)
)

print(
    f"Distinct standardised turnover activities: "
    f"{turnover['economic_activity_standardised'].nunique(dropna=True)}"
)

for activity, count in activity_counts.items():
    print(f"  {activity}: {count}")

print(
    "\nWCM can distinguish broad economic activities, but without "
    "occupation data it cannot determine whether the same occupation "
    "creates workforce risk across multiple CME sectors."
)

# ---------------------------------------------------------------------
# 4. Test whether cross-sector occupation risk can be constructed
# ---------------------------------------------------------------------

print("\n[4] CROSS-SECTOR OCCUPATION-RISK CONSTRUCTABILITY")

occupation_available = bool(field_results["Occupation identity"])
shortage_available = bool(field_results["Shortage / workforce risk"])
sector_available = bool(field_results["Sector / economic activity"])

print(f"Occupation field available: {'YES' if occupation_available else 'NO'}")
print(f"Sector/activity field available: {'YES' if sector_available else 'NO'}")
print(f"Shortage/risk field available: {'YES' if shortage_available else 'NO'}")

cross_sector_constructable = (
    occupation_available
    and sector_available
    and shortage_available
)

print(
    "Cross-sector occupation-risk analysis constructable from WCM alone: "
    f"{'YES' if cross_sector_constructable else 'NO'}"
)

# ---------------------------------------------------------------------
# 5. Requirement-level feasibility
# ---------------------------------------------------------------------

print("\n[5] Q2 REQUIREMENT-LEVEL FEASIBILITY")

assessment = [
    {
        "requirement":
            "Occupation identity",
        "classification":
            "MISSING",
        "reason":
            (
                "Neither cleaned WCM ranking contains occupation names, "
                "occupation codes or ANZSCO fields."
            ),
    },
    {
        "requirement":
            "CME sector / economic activity",
        "classification":
            "PARTIAL",
        "reason":
            (
                "WCM provides broad economic-activity classifications "
                "for ranked organisations. However, these are WCM "
                "categories rather than an occupation-linked Australian "
                "CME sector dataset."
            ),
    },
    {
        "requirement":
            "Occupation shortage / workforce risk",
        "classification":
            "MISSING",
        "reason":
            (
                "No occupation-shortage status, shortage severity or "
                "workforce-risk measure is present."
            ),
    },
    {
        "requirement":
            "Cross-sector occurrence of occupation risk",
        "classification":
            "MISSING",
        "reason":
            (
                "WCM has sector/activity information but no occupation "
                "or occupation-shortage fields, so the same occupation "
                "cannot be traced across multiple CME sectors."
            ),
    },
    {
        "requirement":
            "Training gap",
        "classification":
            "MISSING",
        "reason":
            (
                "No training-gap or shortage-driver field is present."
            ),
    },
    {
        "requirement":
            "Suitability gap",
        "classification":
            "MISSING",
        "reason":
            (
                "No suitability-gap or shortage-driver field is present."
            ),
    },
    {
        "requirement":
            "Employee-retention gap",
        "classification":
            "MISSING",
        "reason":
            (
                "WCM contains employee-count metadata for some "
                "organisations, but no retention, attrition, employee "
                "turnover-rate or retention-gap measure."
            ),
    },
]

for item in assessment:
    print("\nRequirement:")
    print(f"  {item['requirement']}")
    print(f"Classification: {item['classification']}")
    print(f"Reason: {item['reason']}")

# ---------------------------------------------------------------------
# 6. Overall Q2 feasibility
# ---------------------------------------------------------------------

print("\n[6] OVERALL WCM SUPPORT FOR Q2")

print("Classification: PARTIAL")

print(
    "Reason: WCM provides CME-side economic-activity context that may "
    "later support sector mapping, but it does not contain occupations, "
    "occupation shortages, cross-sector occupation-risk measures or "
    "training/suitability/retention shortage drivers. Therefore WCM "
    "cannot answer Q2 independently and requires external workforce data."
)

# ---------------------------------------------------------------------
# 7. Data required outside WCM
# ---------------------------------------------------------------------

print("\n[7] DATA STILL REQUIRED OUTSIDE WCM")

external_requirements = [
    "Occupation names and/or occupation codes",
    "Occupation-to-industry/sector linkage",
    "Current occupation shortage status or severity",
    "Evidence of the same occupation affecting multiple CME sectors",
    "Training-gap shortage driver",
    "Suitability-gap shortage driver",
    "Employee-retention shortage driver",
]

for item in external_requirements:
    print(f"  - {item}")

print("\n" + "=" * 96)
print("STEP 03 Q2 FEASIBILITY ASSESSMENT COMPLETE")
print("=" * 96)

print("\nRead-only assessment:")
print("- No raw dataset was modified.")
print("- No cleaned dataset was modified.")
print("- No external workforce data was inserted.")
print("- Q2 classifications refer only to WCM support.")
