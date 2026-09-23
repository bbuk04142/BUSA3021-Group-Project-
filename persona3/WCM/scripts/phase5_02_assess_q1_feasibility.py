from pathlib import Path
import pandas as pd

print("=" * 96)
print("WCM PHASE 5 - STEP 02")
print("Q1 REQUIREMENT-BY-REQUIREMENT FEASIBILITY ASSESSMENT")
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
    "Which Australian CME sectors and states face the greatest combined "
    "workforce pressure, considering occupation shortages, projected "
    "employment growth and the number and economic significance of CMEs "
    "operating in each sector?"
)

print("\nQ1:")
print(QUESTION)

# ---------------------------------------------------------------------
# 1. Confirm Australian WCM coverage
# ---------------------------------------------------------------------

turnover_aus = turnover[
    turnover["country_standardised"].eq("Australia")
].copy()

gdp_aus = gdp[
    gdp["country_standardised"].eq("Australia")
].copy()

print("\n[1] AUSTRALIAN WCM COVERAGE")

print(f"Turnover Australian rows: {len(turnover_aus)}")
print(f"GDP Australian rows:      {len(gdp_aus)}")

print("\nAustralian turnover-ranking records:")

print(
    turnover_aus[
        [
            "rank_2023",
            "organisation",
            "economic_activity_standardised",
            "turnover_2023_usd_bn",
            "employees_2023",
        ]
    ].to_string(index=False)
)

# ---------------------------------------------------------------------
# 2. Check whether Q1-required direct fields exist
# ---------------------------------------------------------------------

print("\n[2] DIRECT FIELD CHECK")

all_columns = set(turnover.columns).union(set(gdp.columns))

field_checks = {
    "Australian CME sector/activity":
        "economic_activity_standardised" in all_columns,

    "Country":
        "country_standardised" in all_columns,

    "Australian state/territory":
        any(
            x in all_columns
            for x in [
                "state",
                "state_standardised",
                "territory",
                "postcode",
            ]
        ),

    "Occupation":
        any(
            x in all_columns
            for x in [
                "occupation",
                "occupation_code",
                "anzsco",
            ]
        ),

    "Occupation shortage":
        any(
            "shortage" in str(x).lower()
            for x in all_columns
        ),

    "Projected employment growth/demand":
        any(
            keyword in str(x).lower()
            for x in all_columns
            for keyword in [
                "projected_employment",
                "employment_growth",
                "projection",
                "forecast",
                "workforce_demand",
            ]
        ),

    "Organisation identity":
        "organisation" in all_columns,

    "Turnover":
        "turnover_2023_usd_bn" in all_columns,

    "Turnover/GDP-per-capita ratio":
        "turnover_gdp_per_capita_2023" in all_columns,
}

for requirement, result in field_checks.items():
    print(f"{requirement:<38}: {'FOUND' if result else 'NOT FOUND'}")

# ---------------------------------------------------------------------
# 3. Australian sector coverage
# ---------------------------------------------------------------------

print("\n[3] AUSTRALIAN ECONOMIC-ACTIVITY COVERAGE")

sector_counts = (
    turnover_aus["economic_activity_standardised"]
    .value_counts()
)

print(f"Distinct Australian WCM activities: {len(sector_counts)}")

for sector, count in sector_counts.items():
    print(f"  {sector}: {count}")

# ---------------------------------------------------------------------
# 4. Economic significance evidence
# ---------------------------------------------------------------------

print("\n[4] ECONOMIC-SIGNIFICANCE EVIDENCE")

for _, row in turnover_aus.iterrows():
    print(
        f"  {row['organisation']} | "
        f"{row['economic_activity_standardised']} | "
        f"turnover USD bn={row['turnover_2023_usd_bn']}"
    )

print("\nGDP-per-capita ranking evidence:")

for _, row in gdp_aus.iterrows():
    print(
        f"  {row['organisation']} | "
        f"{row['economic_activity_standardised']} | "
        f"ratio={row['turnover_gdp_per_capita_2023']}"
    )

# ---------------------------------------------------------------------
# 5. Requirement-level feasibility classification
# ---------------------------------------------------------------------

print("\n[5] Q1 REQUIREMENT-LEVEL FEASIBILITY")

assessment = [
    {
        "requirement":
            "Australian CME sector",
        "classification":
            "PARTIAL",
        "reason":
            (
                "WCM provides economic activity for Australian Top 300 "
                "organisations, but only three Australian organisations "
                "are represented and the WCM activity taxonomy is not "
                "an Australian CME population or ANZSIC classification."
            ),
    },
    {
        "requirement":
            "Australian state/territory",
        "classification":
            "MISSING",
        "reason":
            (
                "WCM provides country-level geography but no Australian "
                "state or territory field."
            ),
    },
    {
        "requirement":
            "Occupation shortages",
        "classification":
            "MISSING",
        "reason":
            (
                "No occupation or occupation-shortage field is present "
                "in either cleaned WCM ranking dataset."
            ),
    },
    {
        "requirement":
            "Projected employment growth",
        "classification":
            "MISSING",
        "reason":
            (
                "No employment-growth projection, workforce-demand "
                "projection or forecast field is present."
            ),
    },
    {
        "requirement":
            "Number of CMEs operating in each sector",
        "classification":
            "NOT COMPARABLE",
        "reason":
            (
                "Organisation identities exist, but WCM is a global "
                "Top 300 ranking. Counts of its three Australian records "
                "cannot be interpreted as the number of Australian CMEs "
                "operating in each sector."
            ),
    },
    {
        "requirement":
            "Economic significance of CMEs",
        "classification":
            "PARTIAL",
        "reason":
            (
                "WCM provides turnover and turnover/GDP-per-capita "
                "ranking measures for three Australian organisations, "
                "but this does not provide comprehensive economic "
                "significance for the Australian CME population."
            ),
    },
]

for item in assessment:
    print("\nRequirement:")
    print(f"  {item['requirement']}")
    print(f"Classification: {item['classification']}")
    print(f"Reason: {item['reason']}")

# ---------------------------------------------------------------------
# 6. Overall Q1 feasibility
# ---------------------------------------------------------------------

print("\n[6] OVERALL WCM SUPPORT FOR Q1")

print("Classification: PARTIAL")

print(
    "Reason: WCM contributes limited CME-side evidence on broad economic "
    "activity, organisation identity and economic scale for three Australian "
    "Top 300 organisations. It does not provide Australian state geography, "
    "occupation shortages or projected employment growth, and its Top 300 "
    "organisation counts cannot represent Australian CME sector counts. "
    "Therefore WCM can support selected contextual/economic components of Q1 "
    "but cannot answer Q1 independently."
)

print("\n[7] DATA STILL REQUIRED OUTSIDE WCM")

external_requirements = [
    "Australian CME population/distribution by sector",
    "Australian CME distribution by state/territory",
    "Occupation-to-industry/sector linkage",
    "Current occupation shortage status/severity",
    "Projected employment growth/workforce demand",
    "More comprehensive Australian CME economic significance measures",
]

for item in external_requirements:
    print(f"  - {item}")

print("\n" + "=" * 96)
print("STEP 02 Q1 FEASIBILITY ASSESSMENT COMPLETE")
print("=" * 96)

print("\nRead-only assessment:")
print("- No raw dataset was modified.")
print("- No cleaned dataset was modified.")
print("- No external data was inserted.")
print("- Q1 classifications refer only to WCM support.")
