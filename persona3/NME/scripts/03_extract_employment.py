import pandas as pd
from pathlib import Path

# -------------------------------------------------------------------
# Output directory
# -------------------------------------------------------------------

OUTPUT_DIR = Path("persona3/NME/data/employment")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# -------------------------------------------------------------------
# Page 37 - Direct employment: five-year review
# -------------------------------------------------------------------

employment_five_year = pd.DataFrame(
    [
        {"Year": 2021, "Sector_Employment": 73056, "Top100_Employment": 50521},
        {"Year": 2022, "Sector_Employment": 77191, "Top100_Employment": 52031},
        {"Year": 2023, "Sector_Employment": 89046, "Top100_Employment": 60465},
        {"Year": 2024, "Sector_Employment": 94421, "Top100_Employment": 58470},
        {"Year": 2025, "Sector_Employment": 94961, "Top100_Employment": 62701},
    ]
)


# -------------------------------------------------------------------
# Page 37 - Direct employment 2025
# -------------------------------------------------------------------

employment_2025 = pd.DataFrame(
    [
        {
            "Year": 2025,
            "Total_Direct_Employment": 94961,
            "Full_Time_pct": 64.4,
            "Part_Time_Casual_pct": 35.6,
        }
    ]
)


# -------------------------------------------------------------------
# Page 38 - Indirect employment and impact 2025
# -------------------------------------------------------------------

employment_impact_2025 = pd.DataFrame(
    [
        {
            "Year": 2025,
            "Direct_Employment": 94961,
            "SME_Members": 369955,
            "Additional_Employment_Supported": 268802,
            "Total_Employment_Work_Impact": 363763,
        }
    ]
)


# -------------------------------------------------------------------
# Page 38 - Top 100 workforce gender diversity 2025
# -------------------------------------------------------------------

employment_gender_2025 = pd.DataFrame(
    [
        {
            "Year": 2025,
            "Category": "Total workforce",
            "Female_pct": 63.2,
            "Male_pct": 36.8,
        },
        {
            "Year": 2025,
            "Category": "Full time",
            "Female_pct": 55.9,
            "Male_pct": 44.1,
        },
        {
            "Year": 2025,
            "Category": "Part-time casual",
            "Female_pct": 76.4,
            "Male_pct": 23.5,
        },
    ]
)


# -------------------------------------------------------------------
# Page 39 - Top 100 leadership gender diversity 2025
# -------------------------------------------------------------------

leadership_gender_2025 = pd.DataFrame(
    [
        {
            "Year": 2025,
            "Role": "Directors (Average)",
            "Female_pct": 39.5,
            "Male_pct": 60.5,
        },
        {
            "Year": 2025,
            "Role": "Chairs",
            "Female_pct": 32.0,
            "Male_pct": 68.0,
        },
        {
            "Year": 2025,
            "Role": "CEOs",
            "Female_pct": 20.0,
            "Male_pct": 80.0,
        },
    ]
)


# -------------------------------------------------------------------
# Page 39 - Leadership gender diversity: five-year review
# Values verified manually against the original Page 39 chart
# -------------------------------------------------------------------

leadership_gender_five_year = pd.DataFrame(
    [
        {
            "Year": 2021,
            "Top100_Female_Chair_pct": 21.0,
            "Top100_Female_CEO_pct": 17.0,
            "ASX200_Female_Chair_pct": 10.5,
            "ASX200_Female_CEO_pct": 5.0,
        },
        {
            "Year": 2022,
            "Top100_Female_Chair_pct": 25.0,
            "Top100_Female_CEO_pct": 23.0,
            "ASX200_Female_Chair_pct": 9.5,
            "ASX200_Female_CEO_pct": 7.0,
        },
        {
            "Year": 2023,
            "Top100_Female_Chair_pct": 27.0,
            "Top100_Female_CEO_pct": 19.0,
            "ASX200_Female_Chair_pct": 10.0,
            "ASX200_Female_CEO_pct": 9.5,
        },
        {
            "Year": 2024,
            "Top100_Female_Chair_pct": 29.0,
            "Top100_Female_CEO_pct": 20.0,
            "ASX200_Female_Chair_pct": 12.6,
            "ASX200_Female_CEO_pct": 10.0,
        },
        {
            "Year": 2025,
            "Top100_Female_Chair_pct": 32.0,
            "Top100_Female_CEO_pct": 20.0,
            "ASX200_Female_Chair_pct": 12.5,
            "ASX200_Female_CEO_pct": 10.0,
        },
    ]
)


# -------------------------------------------------------------------
# Validation
# -------------------------------------------------------------------

assert employment_five_year["Year"].tolist() == [
    2021, 2022, 2023, 2024, 2025
]

assert leadership_gender_five_year["Year"].tolist() == [
    2021, 2022, 2023, 2024, 2025
]

assert len(employment_2025) == 1
assert len(employment_gender_2025) == 3
assert len(leadership_gender_2025) == 3
assert len(leadership_gender_five_year) == 5

# Page 37 employment type percentages must equal 100%
assert round(
    employment_2025.loc[0, "Full_Time_pct"]
    + employment_2025.loc[0, "Part_Time_Casual_pct"],
    1,
) == 100.0

# Page 38 workforce gender percentages
# The report shows 76.4% female + 23.5% male for part-time/casual,
# which totals 99.9% due to reported rounding.
workforce_gender_totals = (
    employment_gender_2025["Female_pct"]
    + employment_gender_2025["Male_pct"]
)

assert workforce_gender_totals.between(99.9, 100.0).all()

# Page 39 leadership gender percentages must equal 100%
leadership_gender_totals = (
    leadership_gender_2025["Female_pct"]
    + leadership_gender_2025["Male_pct"]
)

assert leadership_gender_totals.eq(100.0).all()

# Page 39 five-year chart checks against verified 2025 values
assert leadership_gender_five_year.loc[
    leadership_gender_five_year["Year"] == 2025,
    "Top100_Female_Chair_pct",
].iloc[0] == 32.0

assert leadership_gender_five_year.loc[
    leadership_gender_five_year["Year"] == 2025,
    "Top100_Female_CEO_pct",
].iloc[0] == 20.0

assert leadership_gender_five_year.loc[
    leadership_gender_five_year["Year"] == 2025,
    "ASX200_Female_Chair_pct",
].iloc[0] == 12.5

assert leadership_gender_five_year.loc[
    leadership_gender_five_year["Year"] == 2025,
    "ASX200_Female_CEO_pct",
].iloc[0] == 10.0


# -------------------------------------------------------------------
# CSV export
# -------------------------------------------------------------------

csv_files = {
    "nme_employment_five_year.csv": employment_five_year,
    "nme_employment_2025.csv": employment_2025,
    "nme_employment_impact_2025.csv": employment_impact_2025,
    "nme_employment_gender_2025.csv": employment_gender_2025,
    "nme_leadership_gender_2025.csv": leadership_gender_2025,
    "nme_leadership_gender_five_year.csv": leadership_gender_five_year,
}

for filename, dataframe in csv_files.items():
    dataframe.to_csv(
        OUTPUT_DIR / filename,
        index=False,
    )


# -------------------------------------------------------------------
# Remove old ambiguous CSV filename if it exists
# -------------------------------------------------------------------

old_leadership_file = OUTPUT_DIR / "nme_leadership_gender.csv"

if old_leadership_file.exists():
    old_leadership_file.unlink()


# -------------------------------------------------------------------
# Combined Excel workbook
# -------------------------------------------------------------------

excel_path = OUTPUT_DIR / "nme_employment_workforce_2025.xlsx"

with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:

    employment_five_year.to_excel(
        writer,
        sheet_name="Employment 5 Year",
        index=False,
    )

    employment_2025.to_excel(
        writer,
        sheet_name="Employment 2025",
        index=False,
    )

    employment_impact_2025.to_excel(
        writer,
        sheet_name="Employment Impact",
        index=False,
    )

    employment_gender_2025.to_excel(
        writer,
        sheet_name="Workforce Gender",
        index=False,
    )

    leadership_gender_2025.to_excel(
        writer,
        sheet_name="Leadership 2025",
        index=False,
    )

    leadership_gender_five_year.to_excel(
        writer,
        sheet_name="Leadership 5 Year",
        index=False,
    )


# -------------------------------------------------------------------
# Final summary
# -------------------------------------------------------------------

print("=" * 80)
print("NME EMPLOYMENT AND WORKFORCE FINAL EXPORT COMPLETE")
print("=" * 80)

print("\nCreated CSV files:")

for filename in csv_files:
    print(f"- {OUTPUT_DIR / filename}")

print("\nCreated Excel workbook:")
print(f"- {excel_path}")

print("\nValidation:")
print("Employment five-year structure: PASS")
print("Leadership five-year structure: PASS")
print("Employment type percentages: PASS")
print("Workforce gender percentages: PASS")
print("Leadership gender percentages: PASS")
print("Page 39 five-year chart verification values: PASS")

print("\nFINAL DATASETS: 6 CSV + 1 XLSX")
print("DONE")
