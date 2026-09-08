import pandas as pd
from pathlib import Path

DATA_DIR = Path("persona3/NME/data/industry")

print("=" * 80)
print("NME INDUSTRY FINAL OUTPUT VERIFICATION")
print("=" * 80)

# ------------------------------------------------------------
# Load final CSV outputs
# ------------------------------------------------------------

industry_count = pd.read_csv(
    DATA_DIR / "nme_top100_industry_count_2024_25.csv"
)

industry_revenue = pd.read_csv(
    DATA_DIR / "nme_top100_industry_revenue_2024_25.csv"
)

industry_overview = pd.read_csv(
    DATA_DIR / "nme_industry_overview_2024_25.csv"
)

state_turnover = pd.read_csv(
    DATA_DIR / "nme_industry_state_turnover_2024_25.csv"
)

leading_orgs = pd.read_csv(
    DATA_DIR / "nme_industry_leading_organisations_2024_25.csv"
)

quality_notes = pd.read_csv(
    DATA_DIR / "nme_industry_data_quality_notes_2024_25.csv"
)

# ------------------------------------------------------------
# 1. Page 16 - Industry count verification
# ------------------------------------------------------------

expected_counts = {
    "Financial Services": 39,
    "Health Insurance": 17,
    "Agribusiness": 11,
    "Motoring Services": 6,
    "Purchasing Services": 6,
    "Medical Services": 5,
    "Health Services": 3,
    "Retailing": 3,
    "Wholesaling": 3,
    "Education and Child Care": 2,
    "Utilities": 2,
    "Community Services": 1,
    "Fishing": 1,
    "Sport and Recreation": 1,
}

actual_counts = dict(
    zip(
        industry_count["Industry"],
        industry_count["Organisation_Count"],
    )
)

assert actual_counts == expected_counts
assert sum(actual_counts.values()) == 100

print("Page 16 industry counts: PASS")

# ------------------------------------------------------------
# 2. Page 16 - Revenue verification
# ------------------------------------------------------------

expected_revenue = {
    "Financial Services": 14_100_000_000,
    "Health Insurance": 12_670_000_000,
    "Agribusiness": 8_560_000_000,
    "Motoring Services": 6_870_000_000,
    "Purchasing Services": 4_840_000_000,
    "Wholesaling": 1_270_000_000,
    "Other": 2_540_000_000,
}

actual_revenue = dict(
    zip(
        industry_revenue["Industry"],
        industry_revenue["Gross_Revenue_AUD"],
    )
)

assert actual_revenue == expected_revenue

print("Page 16 industry revenue: PASS")

# ------------------------------------------------------------
# 3. Pages 25-29 - Industry overview verification
# ------------------------------------------------------------

expected_overview = {
    "Agribusiness and Fisheries": {
        "Total_Organisations": 207,
        "Organisation_Change": 2,
        "Combined_Turnover_AUD": 9_470_000_000,
        "Turnover_Change_pct": 17.8,
        "Combined_Assets_AUD": 7_550_000_000,
        "Assets_Change_pct": 8.0,
        "Membership": 54_400,
        "Membership_Change_pct": 2.7,
        "Direct_Employment": 8_000,
        "Employment_Change_pct": 7.3,
        "Top100_Count": 14,
        "Top100_Combined_Revenue_AUD": 9_130_000_000,
        "Top100_Assets_Under_Management_AUD": 6_800_000_000,
    },
    "Financial Services": {
        "Total_Organisations": 118,
        "Organisation_Change": -4,
        "Combined_Turnover_AUD": 14_900_000_000,
        "Turnover_Change_pct": 8.6,
        "Combined_Assets_AUD": 204_710_000_000,
        "Assets_Change_pct": 6.1,
        "Membership": 5_410_000,
        "Membership_Change_pct": 1.3,
        "Direct_Employment": 25_400,
        "Employment_Change_pct": 1.7,
        "Top100_Count": 39,
        "Top100_Combined_Revenue_AUD": 14_100_000_000,
        "Top100_Assets_Under_Management_AUD": 191_120_000_000,
    },
    "Health Insurance": {
        "Total_Organisations": 21,
        "Organisation_Change": 0,
        "Combined_Turnover_AUD": 12_770_000_000,
        "Turnover_Change_pct": 5.9,
        "Combined_Assets_AUD": 11_020_000_000,
        "Assets_Change_pct": 7.3,
        "Membership": 5_520_000,
        "Membership_Change_pct": -0.6,
        "Direct_Employment": 6_400,
        "Employment_Change_pct": 1.0,
        "Top100_Count": 17,
        "Top100_Combined_Revenue_AUD": 12_670_000_000,
        "Top100_Assets_Under_Management_AUD": 10_890_000_000,
    },
    "Motoring Services": {
        "Total_Organisations": 8,
        "Organisation_Change": 0,
        "Combined_Turnover_AUD": 6_880_000_000,
        "Turnover_Change_pct": 2.6,
        "Combined_Assets_AUD": 15_980_000_000,
        "Assets_Change_pct": 8.3,
        "Membership": 9_820_000,
        "Membership_Change_pct": 1.7,
        "Direct_Employment": 14_100,
        "Employment_Change_pct": 3.3,
        "Top100_Count": 6,
    },
    "Wholesaling and Purchasing Services": {
        "Total_Organisations": 32,
        "Organisation_Change": -1,
        "Combined_Turnover_AUD": 6_360_000_000,
        "Turnover_Change_pct": 1.6,
        "Combined_Assets_AUD": 1_430_000_000,
        "Assets_Change_pct": 7.8,
        "Membership": 45_700,
        "Membership_Change_pct": 8.5,
        "Direct_Employment": 1_355,
        "Employment_Change_pct": 3.5,
        "Top100_Count": 9,
        "Top100_Combined_Revenue_AUD": 6_110_000_000,
        "Top100_Assets_Under_Management_AUD": 1_360_000_000,
    },
}

for industry, expected_values in expected_overview.items():
    row = industry_overview[
        industry_overview["Industry"] == industry
    ].iloc[0]

    for column, expected_value in expected_values.items():
        actual_value = row[column]

        assert actual_value == expected_value, (
            f"{industry} | {column}: "
            f"expected {expected_value}, got {actual_value}"
        )

print("Pages 25-29 industry overview values: PASS")

# ------------------------------------------------------------
# 4. Missing values verification
# ------------------------------------------------------------

motoring = industry_overview[
    industry_overview["Industry"] == "Motoring Services"
].iloc[0]

assert pd.isna(motoring["Top100_Combined_Revenue_AUD"])
assert pd.isna(motoring["Top100_Assets_Under_Management_AUD"])

tyrepower = leading_orgs[
    leading_orgs["Organisation"] == "Tyrepower Group"
].iloc[0]

assert pd.isna(tyrepower["Assets_AUD"])

aant = leading_orgs[
    leading_orgs["Organisation"] == "AANT"
].iloc[0]

assert pd.isna(aant["National_Rank"])

frontline = leading_orgs[
    leading_orgs["Organisation"] == "Frontline Stores Australia"
].iloc[0]

assert pd.isna(frontline["Members"])

australian_united = leading_orgs[
    leading_orgs["Organisation"] == "Australian United Retailers"
].iloc[0]

assert pd.isna(australian_united["Members"])
assert pd.isna(australian_united["National_Rank"])

print("Missing / unavailable source values: PASS")

# ------------------------------------------------------------
# 5. Dataset structure verification
# ------------------------------------------------------------

assert len(industry_count) == 14
assert len(industry_revenue) == 7
assert len(industry_overview) == 5
assert len(state_turnover) == 28
assert len(leading_orgs) == 47
assert len(quality_notes) == 8

print("Dataset row counts: PASS")

# ------------------------------------------------------------
# Final result
# ------------------------------------------------------------

print("\n" + "=" * 80)
print("FINAL INDUSTRY DATA VERIFICATION: PASS")
print("=" * 80)

print("\nVerified:")
print("- Page 16 industry counts")
print("- Page 16 industry revenues")
print("- Pages 25-29 industry overview metrics")
print("- Missing / unavailable values")
print("- Final dataset structures")

print("\nREADY FOR GIT REVIEW")
