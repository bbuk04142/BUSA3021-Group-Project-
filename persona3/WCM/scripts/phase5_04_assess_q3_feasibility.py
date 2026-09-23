from pathlib import Path
import pandas as pd

print("=" * 100)
print("WCM PHASE 5 - STEP 04")
print("Q3 REQUIREMENT-BY-REQUIREMENT FEASIBILITY ASSESSMENT")
print("=" * 100)

turnover_path = Path(
    "persona3/WCM/cleaned_data/wcm_top300_turnover_cleaned.csv"
)

gdp_path = Path(
    "persona3/WCM/cleaned_data/wcm_top300_turnover_gdp_per_capita_cleaned.csv"
)

turnover = pd.read_csv(turnover_path, dtype=str)
gdp = pd.read_csv(gdp_path, dtype=str)

QUESTION = (
    "Where should BCCM prioritise cross-CME workforce initiatives, "
    "based on shortage severity, geographic overlap, projected demand "
    "and the number of potentially affected organisations?"
)

print("\nQ3:")
print(QUESTION)

all_columns = sorted(
    set(turnover.columns).union(set(gdp.columns))
)

# ---------------------------------------------------------------------
# 1. Direct Q3 field search
# ---------------------------------------------------------------------

print("\n[1] DIRECT Q3 FIELD SEARCH")

search_groups = {
    "Shortage severity": [
        "shortage",
        "severity",
        "workforce_risk",
    ],
    "Geography": [
        "country",
        "region",
        "state",
        "territory",
        "location",
        "postcode",
    ],
    "Projected demand": [
        "projection",
        "projected",
        "forecast",
        "demand",
        "employment_growth",
    ],
    "Organisation identity": [
        "organisation",
    ],
    "Sector / economic activity": [
        "economic_activity",
        "sector",
        "industry",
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
# 2. Inspect geography granularity
# ---------------------------------------------------------------------

print("\n[2] GEOGRAPHIC GRANULARITY CHECK")

print("Turnover geographic fields:")
for field in ["region", "country", "country_standardised"]:
    if field in turnover.columns:
        print(
            f"  {field}: "
            f"{turnover[field].nunique(dropna=True)} unique values"
        )

print("\nGDP geographic fields:")
for field in ["region", "country", "country_standardised"]:
    if field in gdp.columns:
        print(
            f"  {field}: "
            f"{gdp[field].nunique(dropna=True)} unique values"
        )

subnational_fields = [
    column
    for column in all_columns
    if any(
        keyword in column.lower()
        for keyword in [
            "state",
            "territory",
            "postcode",
            "subnational",
        ]
    )
]

print("\nAustralian subnational fields:")
if subnational_fields:
    for field in subnational_fields:
        print(f"  FOUND: {field}")
else:
    print("  NONE")

# ---------------------------------------------------------------------
# 3. Inspect Australian organisation coverage
# ---------------------------------------------------------------------

print("\n[3] AUSTRALIAN ORGANISATION COVERAGE")

turnover_aus = turnover[
    turnover["country_standardised"].eq("Australia")
].copy()

gdp_aus = gdp[
    gdp["country_standardised"].eq("Australia")
].copy()

print(f"Australian turnover-ranking organisations: {len(turnover_aus)}")
print(f"Australian GDP-ranking organisations:      {len(gdp_aus)}")

print("\nAustralian turnover-ranking records:")

print(
    turnover_aus[
        [
            "organisation",
            "economic_activity_standardised",
            "turnover_2023_usd_bn",
        ]
    ].to_string(index=False)
)

print(
    "\nInterpretation: organisation identity exists, but these records "
    "belong to a global Top 300 ranking. They are not a complete "
    "population of Australian CMEs."
)

# ---------------------------------------------------------------------
# 4. Test whether Q3 prioritisation can be constructed
# ---------------------------------------------------------------------

print("\n[4] Q3 PRIORITISATION CONSTRUCTABILITY")

shortage_available = bool(
    field_results["Shortage severity"]
)

projected_demand_available = bool(
    field_results["Projected demand"]
)

organisation_available = bool(
    field_results["Organisation identity"]
)

sector_available = bool(
    field_results["Sector / economic activity"]
)

subnational_geography_available = bool(
    subnational_fields
)

print(
    "Shortage severity available: "
    f"{'YES' if shortage_available else 'NO'}"
)

print(
    "Australian subnational geography available: "
    f"{'YES' if subnational_geography_available else 'NO'}"
)

print(
    "Projected demand available: "
    f"{'YES' if projected_demand_available else 'NO'}"
)

print(
    "Organisation identity available: "
    f"{'YES' if organisation_available else 'NO'}"
)

print(
    "Sector/activity context available: "
    f"{'YES' if sector_available else 'NO'}"
)

priority_constructable = (
    shortage_available
    and subnational_geography_available
    and projected_demand_available
    and organisation_available
)

print(
    "\nQ3 prioritisation constructable from WCM alone: "
    f"{'YES' if priority_constructable else 'NO'}"
)

# ---------------------------------------------------------------------
# 5. Requirement-level feasibility
# ---------------------------------------------------------------------

print("\n[5] Q3 REQUIREMENT-LEVEL FEASIBILITY")

assessment = [
    {
        "requirement":
            "Shortage severity",
        "classification":
            "MISSING",
        "reason":
            (
                "WCM contains no workforce-shortage status or severity "
                "measure."
            ),
    },
    {
        "requirement":
            "Geographic overlap",
        "classification":
            "PARTIAL",
        "reason":
            (
                "WCM provides country and broad world-region geography, "
                "but no Australian state or territory field. It can "
                "identify Australian organisations at country level but "
                "cannot establish subnational geographic overlap needed "
                "for Australian workforce prioritisation."
            ),
    },
    {
        "requirement":
            "Projected workforce demand",
        "classification":
            "MISSING",
        "reason":
            (
                "No workforce-demand projection, employment forecast "
                "or projected-growth field is present."
            ),
    },
    {
        "requirement":
            "Number of potentially affected organisations",
        "classification":
            "NOT COMPARABLE",
        "reason":
            (
                "Organisation identities are available, but WCM is a "
                "global Top 300 ranking. Its three Australian records "
                "cannot be treated as the population or count of "
                "Australian organisations potentially affected by a "
                "workforce issue."
            ),
    },
    {
        "requirement":
            "Cross-CME sector context",
        "classification":
            "PARTIAL",
        "reason":
            (
                "WCM provides organisation identity and broad economic "
                "activity, which can provide contextual evidence across "
                "CME sectors. However, it lacks the workforce variables "
                "needed to determine which organisations share the same "
                "workforce pressure."
            ),
    },
]

for item in assessment:
    print("\nRequirement:")
    print(f"  {item['requirement']}")
    print(f"Classification: {item['classification']}")
    print(f"Reason: {item['reason']}")

# ---------------------------------------------------------------------
# 6. Overall Q3 feasibility
# ---------------------------------------------------------------------

print("\n[6] OVERALL WCM SUPPORT FOR Q3")

print("Provisional classification: PARTIAL")

print(
    "Reason: WCM provides limited organisation, country and economic-"
    "activity context that may support later cross-CME interpretation. "
    "However, it lacks shortage severity, Australian subnational "
    "geography and projected workforce demand, while its global Top 300 "
    "organisation coverage cannot represent the number of potentially "
    "affected Australian CMEs. Therefore Q3 prioritisation cannot be "
    "constructed from WCM alone."
)

print(
    "\nNOTE: The overall PARTIAL classification is provisional. "
    "A consistent overall-classification rule will be applied across "
    "Q1, Q2 and Q3 during the consolidated feasibility step."
)

# ---------------------------------------------------------------------
# 7. Data still required outside WCM
# ---------------------------------------------------------------------

print("\n[7] DATA STILL REQUIRED OUTSIDE WCM")

external_requirements = [
    "Workforce shortage severity",
    "Australian state/territory or other suitable subnational geography",
    "Projected workforce demand or employment growth",
    "Australian CME population/organisation coverage",
    "Linkage between workforce pressure and affected CME sectors/organisations",
]

for item in external_requirements:
    print(f"  - {item}")

print("\n" + "=" * 100)
print("STEP 04 Q3 FEASIBILITY ASSESSMENT COMPLETE")
print("=" * 100)

print("\nRead-only assessment:")
print("- No raw dataset was modified.")
print("- No cleaned dataset was modified.")
print("- No external workforce data was inserted.")
print("- Q3 classifications refer only to WCM support.")
print("- Economic significance was NOT treated as a Q3 requirement.")
