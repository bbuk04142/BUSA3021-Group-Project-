import pandas as pd
from pathlib import Path

OUTPUT_DIR = Path("persona3/NME/data/industry")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# 1. PAGE 16 - TOP 100 ORGANISATIONS BY INDUSTRY
# ============================================================

top100_industry_count = pd.DataFrame(
    [
        {"Industry": "Financial Services", "Organisation_Count": 39},
        {"Industry": "Health Insurance", "Organisation_Count": 17},
        {"Industry": "Agribusiness", "Organisation_Count": 11},
        {"Industry": "Motoring Services", "Organisation_Count": 6},
        {"Industry": "Purchasing Services", "Organisation_Count": 6},
        {"Industry": "Medical Services", "Organisation_Count": 5},
        {"Industry": "Health Services", "Organisation_Count": 3},
        {"Industry": "Retailing", "Organisation_Count": 3},
        {"Industry": "Wholesaling", "Organisation_Count": 3},
        {"Industry": "Education and Child Care", "Organisation_Count": 2},
        {"Industry": "Utilities", "Organisation_Count": 2},
        {"Industry": "Community Services", "Organisation_Count": 1},
        {"Industry": "Fishing", "Organisation_Count": 1},
        {"Industry": "Sport and Recreation", "Organisation_Count": 1},
    ]
)

top100_industry_count["Source_Page"] = 16
top100_industry_count["Period"] = "FY2024-25"


# ============================================================
# 2. PAGE 16 - COMBINED GROSS REVENUE BY INDUSTRY
# Values stored in AUD
# ============================================================

top100_industry_revenue = pd.DataFrame(
    [
        {"Industry": "Financial Services", "Gross_Revenue_AUD": 14_100_000_000},
        {"Industry": "Health Insurance", "Gross_Revenue_AUD": 12_670_000_000},
        {"Industry": "Agribusiness", "Gross_Revenue_AUD": 8_560_000_000},
        {"Industry": "Motoring Services", "Gross_Revenue_AUD": 6_870_000_000},
        {"Industry": "Purchasing Services", "Gross_Revenue_AUD": 4_840_000_000},
        {"Industry": "Wholesaling", "Gross_Revenue_AUD": 1_270_000_000},
        {"Industry": "Other", "Gross_Revenue_AUD": 2_540_000_000},
    ]
)

top100_industry_revenue["Source_Page"] = 16
top100_industry_revenue["Period"] = "FY2024-25"


# ============================================================
# 3. PAGES 25-29 - INDUSTRY SECTOR OVERVIEW
# ============================================================

industry_overview = pd.DataFrame(
    [
        {
            "Industry": "Agribusiness and Fisheries",
            "Source_Page": 25,
            "Total_Organisations": 207,
            "Organisation_Change": 2,
            "Combined_Turnover_AUD": 9_470_000_000,
            "Turnover_Change_pct": 17.8,
            "Combined_Assets_AUD": 7_550_000_000,
            "Assets_Change_pct": 8.0,
            "Membership": 54_400,
            "Membership_Type": "Combined SME membership",
            "Membership_Change_pct": 2.7,
            "Direct_Employment": 8_000,
            "Employment_Change_pct": 7.3,
            "Top100_Count": 14,
            "Top100_Combined_Revenue_AUD": 9_130_000_000,
            "Top100_Assets_Under_Management_AUD": 6_800_000_000,
        },
        {
            "Industry": "Financial Services",
            "Source_Page": 26,
            "Total_Organisations": 118,
            "Organisation_Change": -4,
            "Combined_Turnover_AUD": 14_900_000_000,
            "Turnover_Change_pct": 8.6,
            "Combined_Assets_AUD": 204_710_000_000,
            "Assets_Change_pct": 6.1,
            "Membership": 5_410_000,
            "Membership_Type": "Combined membership",
            "Membership_Change_pct": 1.3,
            "Direct_Employment": 25_400,
            "Employment_Change_pct": 1.7,
            "Top100_Count": 39,
            "Top100_Combined_Revenue_AUD": 14_100_000_000,
            "Top100_Assets_Under_Management_AUD": 191_120_000_000,
        },
        {
            "Industry": "Health Insurance",
            "Source_Page": 27,
            "Total_Organisations": 21,
            "Organisation_Change": 0,
            "Combined_Turnover_AUD": 12_770_000_000,
            "Turnover_Change_pct": 5.9,
            "Combined_Assets_AUD": 11_020_000_000,
            "Assets_Change_pct": 7.3,
            "Membership": 5_520_000,
            "Membership_Type": "Combined membership",
            "Membership_Change_pct": -0.6,
            "Direct_Employment": 6_400,
            "Employment_Change_pct": 1.0,
            "Top100_Count": 17,
            "Top100_Combined_Revenue_AUD": 12_670_000_000,
            "Top100_Assets_Under_Management_AUD": 10_890_000_000,
        },
        {
            "Industry": "Motoring Services",
            "Source_Page": 28,
            "Total_Organisations": 8,
            "Organisation_Change": 0,
            "Combined_Turnover_AUD": 6_880_000_000,
            "Turnover_Change_pct": 2.6,
            "Combined_Assets_AUD": 15_980_000_000,
            "Assets_Change_pct": 8.3,
            "Membership": 9_820_000,
            "Membership_Type": "Combined membership",
            "Membership_Change_pct": 1.7,
            "Direct_Employment": 14_100,
            "Employment_Change_pct": 3.3,
            "Top100_Count": 6,
            "Top100_Combined_Revenue_AUD": pd.NA,
            "Top100_Assets_Under_Management_AUD": pd.NA,
        },
        {
            "Industry": "Wholesaling and Purchasing Services",
            "Source_Page": 29,
            "Total_Organisations": 32,
            "Organisation_Change": -1,
            "Combined_Turnover_AUD": 6_360_000_000,
            "Turnover_Change_pct": 1.6,
            "Combined_Assets_AUD": 1_430_000_000,
            "Assets_Change_pct": 7.8,
            "Membership": 45_700,
            "Membership_Type": "Combined SME membership",
            "Membership_Change_pct": 8.5,
            "Direct_Employment": 1_355,
            "Employment_Change_pct": 3.5,
            "Top100_Count": 9,
            "Top100_Combined_Revenue_AUD": 6_110_000_000,
            "Top100_Assets_Under_Management_AUD": 1_360_000_000,
        },
    ]
)

industry_overview["Period"] = "FY2024-25"


# ============================================================
# 4. PAGES 25-29 - TOP 100 TURNOVER BY STATE
# ============================================================

industry_state_turnover = pd.DataFrame(
    [
        # Page 25 - Agribusiness and Fisheries
        {"Industry": "Agribusiness and Fisheries", "State": "WA", "Turnover_AUD": 6_730_000_000, "Source_Page": 25},
        {"Industry": "Agribusiness and Fisheries", "State": "NSW", "Turnover_AUD": 1_790_000_000, "Source_Page": 25},
        {"Industry": "Agribusiness and Fisheries", "State": "SA", "Turnover_AUD": 311_900_000, "Source_Page": 25},
        {"Industry": "Agribusiness and Fisheries", "State": "VIC", "Turnover_AUD": 171_100_000, "Source_Page": 25},
        {"Industry": "Agribusiness and Fisheries", "State": "QLD", "Turnover_AUD": 133_500_000, "Source_Page": 25},

        # Page 26 - Financial Services
        {"Industry": "Financial Services", "State": "NSW", "Turnover_AUD": 5_360_000_000, "Source_Page": 26},
        {"Industry": "Financial Services", "State": "VIC", "Turnover_AUD": 4_200_000_000, "Source_Page": 26},
        {"Industry": "Financial Services", "State": "QLD", "Turnover_AUD": 2_700_000_000, "Source_Page": 26},
        {"Industry": "Financial Services", "State": "SA", "Turnover_AUD": 917_700_000, "Source_Page": 26},
        {"Industry": "Financial Services", "State": "WA", "Turnover_AUD": 807_800_000, "Source_Page": 26},
        {"Industry": "Financial Services", "State": "TAS", "Turnover_AUD": 110_500_000, "Source_Page": 26},

        # Page 27 - Health Insurance
        {"Industry": "Health Insurance", "State": "NSW", "Turnover_AUD": 7_080_000_000, "Source_Page": 27},
        {"Industry": "Health Insurance", "State": "WA", "Turnover_AUD": 2_620_000_000, "Source_Page": 27},
        {"Industry": "Health Insurance", "State": "VIC", "Turnover_AUD": 1_970_000_000, "Source_Page": 27},
        {"Industry": "Health Insurance", "State": "SA", "Turnover_AUD": 522_400_000, "Source_Page": 27},
        {"Industry": "Health Insurance", "State": "TAS", "Turnover_AUD": 238_100_000, "Source_Page": 27},
        {"Industry": "Health Insurance", "State": "QLD", "Turnover_AUD": 234_100_000, "Source_Page": 27},

        # Page 28 - Motoring Services
        {"Industry": "Motoring Services", "State": "QLD", "Turnover_AUD": 2_400_000_000, "Source_Page": 28},
        {"Industry": "Motoring Services", "State": "WA", "Turnover_AUD": 1_910_000_000, "Source_Page": 28},
        {"Industry": "Motoring Services", "State": "NSW", "Turnover_AUD": 1_050_000_000, "Source_Page": 28},
        {"Industry": "Motoring Services", "State": "VIC", "Turnover_AUD": 1_030_000_000, "Source_Page": 28},
        {"Industry": "Motoring Services", "State": "SA", "Turnover_AUD": 263_600_000, "Source_Page": 28},
        {"Industry": "Motoring Services", "State": "TAS", "Turnover_AUD": 232_500_000, "Source_Page": 28},

        # Page 29 - Wholesaling and Purchasing Services
        {"Industry": "Wholesaling and Purchasing Services", "State": "WA", "Turnover_AUD": 3_970_000_000, "Source_Page": 29},
        {"Industry": "Wholesaling and Purchasing Services", "State": "NSW", "Turnover_AUD": 1_230_000_000, "Source_Page": 29},
        {"Industry": "Wholesaling and Purchasing Services", "State": "VIC", "Turnover_AUD": 681_100_000, "Source_Page": 29},
        {"Industry": "Wholesaling and Purchasing Services", "State": "TAS", "Turnover_AUD": 120_600_000, "Source_Page": 29},
        {"Industry": "Wholesaling and Purchasing Services", "State": "SA", "Turnover_AUD": 106_500_000, "Source_Page": 29},
    ]
)

industry_state_turnover["Period"] = "FY2024-25"
industry_state_turnover["Coverage"] = "Top 100 organisations only"


# ============================================================
# 5. PAGES 25-29 - LEADING ORGANISATIONS
# ============================================================

leading_organisations = pd.DataFrame(
    [
        # ----------------------------------------------------
        # Page 25 - Agribusiness and Fisheries
        # ----------------------------------------------------
        ["Agribusiness and Fisheries", 1, "CBH Group", "WA", 5_830_000_000, 4_310_000_000, 3505, 1, 25],
        ["Agribusiness and Fisheries", 2, "Norco Co-operative", "NSW", 788_000_000, 289_700_000, 262, 15, 25],
        ["Agribusiness and Fisheries", 3, "WAMMCO International", "WA", 504_300_000, 225_600_000, 836, 26, 25],
        ["Agribusiness and Fisheries", 4, "Geraldton Fishermen's Co-op", "WA", 396_500_000, 153_000_000, 313, 29, 25],
        ["Agribusiness and Fisheries", 5, "Almondco Australia", "SA", 311_900_000, 158_800_000, 150, 32, 25],
        ["Agribusiness and Fisheries", 6, "OZ Group Co-op", "NSW", 276_700_000, 36_000_000, 126, 37, 25],
        ["Agribusiness and Fisheries", 7, "Australian Dairy Farmers Corporation", "VIC", 171_100_000, 15_700_000, 138, 52, 25],
        ["Agribusiness and Fisheries", 8, "New South Wales Sugar Milling Co-op", "NSW", 162_800_000, 53_000_000, 462, 56, 25],
        ["Agribusiness and Fisheries", 9, "Marquis Macadamias", "NSW", 140_900_000, 79_300_000, 250, 63, 25],
        ["Agribusiness and Fisheries", 10, "Yenda Producers Co-op", "NSW", 139_700_000, 103_700_000, 2614, 65, 25],

        # ----------------------------------------------------
        # Page 26 - Financial Services
        # ----------------------------------------------------
        ["Financial Services", 1, "Australian Unity", "VIC", 2_600_000_000, 10_500_000_000, 375000, 4, 26],
        ["Financial Services", 2, "People First Bank", "QLD", 1_390_000_000, 25_330_000_000, 751400, 8, 26],
        ["Financial Services", 3, "Newcastle Greater Mutual Group", "NSW", 1_180_000_000, 23_120_000_000, 635000, 9, 26],
        ["Financial Services", 4, "Great Southern Bank", "QLD", 1_100_000_000, 21_130_000_000, 419900, 10, 26],
        ["Financial Services", 5, "Avant Mutual Group", "NSW", 863_300_000, 2_690_000_000, 95000, 14, 26],
        ["Financial Services", 6, "Bank Australia", "VIC", 703_000_000, 12_320_000_000, 196200, 18, 26],
        ["Financial Services", 7, "Beyond Bank Australia", "SA", 599_000_000, 11_050_000_000, 334800, 20, 26],
        ["Financial Services", 8, "Teachers Mutual Bank Limited", "NSW", 574_100_000, 11_490_000_000, 220000, 21, 26],
        ["Financial Services", 9, "P&N Group", "WA", 508_600_000, 9_390_000_000, 201800, 25, 26],
        ["Financial Services", 10, "IMB Bank", "NSW", 470_400_000, 8_470_000_000, 227000, 27, 26],

        # ----------------------------------------------------
        # Page 27 - Health Insurance
        # ----------------------------------------------------
        ["Health Insurance", 1, "HCF", "NSW", 4_430_000_000, 3_380_000_000, 2_100_000, 2, 27],
        ["Health Insurance", 2, "HBF Health", "WA", 2_420_000_000, 2_030_000_000, 1_200_000, 5, 27],
        ["Health Insurance", 3, "Teachers Health", "NSW", 1_080_000_000, 861_300_000, 440300, 11, 27],
        ["Health Insurance", 4, "Defence Health", "VIC", 757_800_000, 728_300_000, 293300, 16, 27],
        ["Health Insurance", 5, "GMHBA", "VIC", 703_700_000, 705_600_000, 316100, 17, 27],
        ["Health Insurance", 6, "CBHS Health Fund", "NSW", 648_300_000, 564_600_000, 271100, 19, 27],
        ["Health Insurance", 7, "Peoplecare Health Insurance", "NSW", 508_900_000, 589_600_000, 74600, 24, 27],
        ["Health Insurance", 8, "Westfund Health", "NSW", 330_100_000, 300_000_000, 140000, 31, 27],
        ["Health Insurance", 9, "Police Health", "SA", 284_900_000, 127_300_000, 103100, 35, 27],
        ["Health Insurance", 10, "Latrobe Health Services", "VIC", 277_000_000, 277_300_000, 110000, 36, 27],

        # ----------------------------------------------------
        # Page 28 - Motoring Services
        # ----------------------------------------------------
        ["Motoring Services", 1, "RACQ", "QLD", 2_400_000_000, 5_950_000_000, 1_750_000, 6, 28],
        ["Motoring Services", 2, "RAC", "WA", 1_910_000_000, 2_990_000_000, 1_300_000, 7, 28],
        ["Motoring Services", 3, "NRMA", "NSW", 1_050_000_000, 2_570_000_000, 3_400_000, 12, 28],
        ["Motoring Services", 4, "RACV", "VIC", 1_030_000_000, 3_320_000_000, 2_290_000, 13, 28],
        ["Motoring Services", 5, "RAA", "SA", 263_600_000, 808_000_000, 834000, 38, 28],
        ["Motoring Services", 6, "RACT", "TAS", 232_500_000, 334_200_000, 221400, 42, 28],
        ["Motoring Services", 7, "AANT", "NT", 7_050_000, 9_340_000, 21900, pd.NA, 28],

        # ----------------------------------------------------
        # Page 29 - Wholesaling and Purchasing Services
        # ----------------------------------------------------
        ["Wholesaling and Purchasing Services", 1, "Capricorn Society", "WA", 3_970_000_000, 932_300_000, 31800, 3, 29],
        ["Wholesaling and Purchasing Services", 2, "ILG Distribution Co-operative", "NSW", 548_700_000, 57_200_000, 1764, 22, 29],
        ["Wholesaling and Purchasing Services", 3, "ILG Suppliers Co-operative", "NSW", 537_100_000, 89_000_000, 1764, 23, 29],
        ["Wholesaling and Purchasing Services", 4, "Tyrepower Group", "VIC", 415_600_000, pd.NA, 260, 28, 29],
        ["Wholesaling and Purchasing Services", 5, "Associated Retailers Limited (arl)", "VIC", 186_800_000, 51_500_000, 278, 49, 29],
        ["Wholesaling and Purchasing Services", 6, "Plumbers Supplies Co-operative", "NSW", 142_200_000, 73_300_000, 6357, 62, 29],
        ["Wholesaling and Purchasing Services", 7, "Tasmanian Independent Retailers Co-op", "TAS", 120_600_000, 75_400_000, 70, 68, 29],
        ["Wholesaling and Purchasing Services", 8, "Master Butchers Co-operative", "SA", 106_500_000, 59_100_000, 422, 76, 29],
        ["Wholesaling and Purchasing Services", 9, "Frontline Stores Australia", "VIC", 78_700_000, 17_900_000, pd.NA, 94, 29],
        ["Wholesaling and Purchasing Services", 10, "Australian United Retailers", "VIC", 63_700_000, 41_000_000, pd.NA, pd.NA, 29],
    ],
    columns=[
        "Industry",
        "Industry_Rank",
        "Organisation",
        "State",
        "Turnover_AUD",
        "Assets_AUD",
        "Members",
        "National_Rank",
        "Source_Page",
    ],
)

leading_organisations["Period"] = "FY2024-25"


# ============================================================
# 6. DATA QUALITY NOTES
# ============================================================

data_quality_notes = pd.DataFrame(
    [
        {
            "Source_Page": 25,
            "Industry": "Agribusiness and Fisheries",
            "Note": (
                "Agribusiness and Fisheries includes co-operatives and mutuals "
                "in agriculture, fisheries, rural supply and irrigation sectors."
            ),
        },
        {
            "Source_Page": 25,
            "Industry": "Agribusiness and Fisheries",
            "Note": "State breakdown includes only organisations ranked among the Top 100.",
        },
        {
            "Source_Page": 26,
            "Industry": "Financial Services",
            "Note": "State breakdown includes only organisations ranked among the Top 100.",
        },
        {
            "Source_Page": 27,
            "Industry": "Health Insurance",
            "Note": "State breakdown includes only organisations ranked among the Top 100.",
        },
        {
            "Source_Page": 28,
            "Industry": "Motoring Services",
            "Note": "State breakdown includes only organisations ranked among the Top 100.",
        },
        {
            "Source_Page": 28,
            "Industry": "Motoring Services",
            "Note": (
                "On 1 July 2025, RAA sold 100% of its shares in RAA Insurance "
                "to Allianz Australia Insurance Limited. Consolidated financial "
                "results for RAA reflect continuing operations."
            ),
        },
        {
            "Source_Page": 29,
            "Industry": "Wholesaling and Purchasing Services",
            "Note": "State breakdown includes only organisations ranked among the Top 100.",
        },
        {
            "Source_Page": 29,
            "Industry": "Wholesaling and Purchasing Services",
            "Note": (
                "FY2024-25 annual returns for Plumbers Supplies Co-operative "
                "were not obtainable. FY2023-24 data were used as proximate estimates."
            ),
        },
    ]
)


# ============================================================
# 7. DATA TYPE CLEANING
# ============================================================

integer_columns_overview = [
    "Total_Organisations",
    "Organisation_Change",
    "Membership",
    "Direct_Employment",
    "Top100_Count",
]

for column in integer_columns_overview:
    industry_overview[column] = industry_overview[column].astype("Int64")

for column in [
    "Combined_Turnover_AUD",
    "Combined_Assets_AUD",
    "Top100_Combined_Revenue_AUD",
    "Top100_Assets_Under_Management_AUD",
]:
    industry_overview[column] = industry_overview[column].astype("Int64")

top100_industry_count["Organisation_Count"] = (
    top100_industry_count["Organisation_Count"].astype("Int64")
)

top100_industry_revenue["Gross_Revenue_AUD"] = (
    top100_industry_revenue["Gross_Revenue_AUD"].astype("Int64")
)

industry_state_turnover["Turnover_AUD"] = (
    industry_state_turnover["Turnover_AUD"].astype("Int64")
)

for column in ["Turnover_AUD", "Assets_AUD", "Members", "National_Rank"]:
    leading_organisations[column] = leading_organisations[column].astype("Int64")


# ============================================================
# 8. VALIDATION
# ============================================================

assert top100_industry_count["Organisation_Count"].sum() == 100
assert len(top100_industry_count) == 14
assert len(top100_industry_revenue) == 7
assert len(industry_overview) == 5

expected_pages = {25, 26, 27, 28, 29}
assert set(industry_overview["Source_Page"]) == expected_pages

expected_leading_rows = {
    "Agribusiness and Fisheries": 10,
    "Financial Services": 10,
    "Health Insurance": 10,
    "Motoring Services": 7,
    "Wholesaling and Purchasing Services": 10,
}

actual_leading_rows = (
    leading_organisations.groupby("Industry")
    .size()
    .to_dict()
)

assert actual_leading_rows == expected_leading_rows

# Specific source verification checks
assert industry_overview.loc[
    industry_overview["Industry"] == "Financial Services",
    "Top100_Combined_Revenue_AUD",
].iloc[0] == 14_100_000_000

assert industry_overview.loc[
    industry_overview["Industry"] == "Health Insurance",
    "Membership_Change_pct",
].iloc[0] == -0.6

assert industry_overview.loc[
    industry_overview["Industry"] == "Motoring Services",
    "Top100_Combined_Revenue_AUD",
].isna().iloc[0]

assert leading_organisations.loc[
    leading_organisations["Organisation"] == "Tyrepower Group",
    "Assets_AUD",
].isna().iloc[0]

assert leading_organisations.loc[
    leading_organisations["Organisation"] == "AANT",
    "National_Rank",
].isna().iloc[0]


# ============================================================
# 9. EXPORT CSV FILES
# ============================================================

csv_outputs = {
    "nme_top100_industry_count_2024_25.csv": top100_industry_count,
    "nme_top100_industry_revenue_2024_25.csv": top100_industry_revenue,
    "nme_industry_overview_2024_25.csv": industry_overview,
    "nme_industry_state_turnover_2024_25.csv": industry_state_turnover,
    "nme_industry_leading_organisations_2024_25.csv": leading_organisations,
    "nme_industry_data_quality_notes_2024_25.csv": data_quality_notes,
}

for filename, dataframe in csv_outputs.items():
    output_path = OUTPUT_DIR / filename
    dataframe.to_csv(output_path, index=False)


# ============================================================
# 10. EXPORT EXCEL WORKBOOK
# ============================================================

excel_path = OUTPUT_DIR / "nme_industry_impact_2024_25.xlsx"

with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
    top100_industry_count.to_excel(
        writer,
        sheet_name="Top100 Industry Count",
        index=False,
    )

    top100_industry_revenue.to_excel(
        writer,
        sheet_name="Top100 Revenue",
        index=False,
    )

    industry_overview.to_excel(
        writer,
        sheet_name="Industry Overview",
        index=False,
    )

    industry_state_turnover.to_excel(
        writer,
        sheet_name="State Turnover",
        index=False,
    )

    leading_organisations.to_excel(
        writer,
        sheet_name="Leading Organisations",
        index=False,
    )

    data_quality_notes.to_excel(
        writer,
        sheet_name="Data Quality Notes",
        index=False,
    )


# ============================================================
# 11. FINAL OUTPUT
# ============================================================

print("=" * 80)
print("NME INDUSTRY DATA FINAL EXPORT COMPLETE")
print("=" * 80)

print("\nCreated CSV files:")

for filename in csv_outputs:
    print(f"- {OUTPUT_DIR / filename}")

print("\nCreated Excel workbook:")
print(f"- {excel_path}")

print("\nValidation:")
print("Page 16 industry count total = 100: PASS")
print("Page 16 industry revenue structure: PASS")
print("Pages 25-29 industry overview structure: PASS")
print("Leading organisation row counts: PASS")
print("Missing source values preserved as missing: PASS")
print("Source-specific verification checks: PASS")

print(
    f"\nFINAL DATASETS: "
    f"{len(csv_outputs)} CSV + 1 XLSX"
)

print("\nDONE")
