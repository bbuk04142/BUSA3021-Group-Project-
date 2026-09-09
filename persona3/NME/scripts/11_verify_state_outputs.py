from pathlib import Path
import pandas as pd


# =============================================================================
# Paths
# =============================================================================

DATA_DIR = Path("persona3/NME/data/state")

OVERVIEW_PATH = DATA_DIR / "nme_state_overview_2024_25.csv"
TOP100_PATH = DATA_DIR / "nme_state_top100_summary_2024_25.csv"
INDUSTRY_PATH = DATA_DIR / "nme_state_top100_industry_turnover_2024_25.csv"
LEADING_PATH = DATA_DIR / "nme_state_leading_organisations_2024_25.csv"
QUALITY_PATH = DATA_DIR / "nme_state_data_quality_notes_2024_25.csv"
EXCEL_PATH = DATA_DIR / "nme_state_impact_2024_25.xlsx"


# =============================================================================
# Helper functions
# =============================================================================

def million(value):
    return int(round(value * 1_000_000))


def billion(value):
    return int(round(value * 1_000_000_000))


def check_file_exists(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing required file: {path}")


# =============================================================================
# Start verification
# =============================================================================

print("=" * 80)
print("NME STATE / TERRITORY OUTPUT VERIFICATION")
print("=" * 80)


# =============================================================================
# 1. Check that all expected files exist
# =============================================================================

expected_files = [
    OVERVIEW_PATH,
    TOP100_PATH,
    INDUSTRY_PATH,
    LEADING_PATH,
    QUALITY_PATH,
    EXCEL_PATH,
]

for path in expected_files:
    check_file_exists(path)

print("All 6 expected output files exist: PASS")


# =============================================================================
# 2. Load CSV outputs
# =============================================================================

overview = pd.read_csv(OVERVIEW_PATH)
top100 = pd.read_csv(TOP100_PATH)
industry = pd.read_csv(INDUSTRY_PATH)
leading = pd.read_csv(LEADING_PATH)
quality = pd.read_csv(QUALITY_PATH)


# =============================================================================
# 3. Verify State Overview
# =============================================================================

expected_states = {
    "NSW",
    "VIC",
    "SA",
    "WA",
    "QLD",
    "TAS",
    "NT",
    "ACT",
}

assert len(overview) == 8
assert set(overview["State"]) == expected_states
assert not overview["State"].duplicated().any()

expected_overview_columns = [
    "State",
    "State_Name",
    "Total_CME_Count",
    "CME_Count_Change",
    "Combined_Turnover_AUD",
    "Turnover_Change_Pct",
    "Combined_Assets_AUD",
    "Assets_Change_Pct",
    "Combined_Membership",
    "Membership_Change_Pct",
    "SME_Sole_Trader_Membership",
    "SME_Membership_Change_Pct",
    "Direct_Employment",
    "Employment_Change_Pct",
    "Source_Page",
]

assert list(overview.columns) == expected_overview_columns

print("State overview rows, states and columns: PASS")


# =============================================================================
# 4. Verify selected State Overview source values
# =============================================================================

def get_overview_value(state, column):
    return overview.loc[
        overview["State"] == state,
        column
    ].iloc[0]


assert int(get_overview_value("NSW", "Total_CME_Count")) == 741
assert int(get_overview_value("WA", "Total_CME_Count")) == 105
assert int(get_overview_value("VIC", "Total_CME_Count")) == 572
assert int(get_overview_value("QLD", "Total_CME_Count")) == 206
assert int(get_overview_value("SA", "Total_CME_Count")) == 105
assert int(get_overview_value("TAS", "Total_CME_Count")) == 30
assert int(get_overview_value("NT", "Total_CME_Count")) == 31
assert int(get_overview_value("ACT", "Total_CME_Count")) == 20

assert int(get_overview_value("NSW", "Combined_Turnover_AUD")) == billion(18.23)
assert int(get_overview_value("WA", "Combined_Turnover_AUD")) == billion(16.67)
assert int(get_overview_value("VIC", "Combined_Turnover_AUD")) == billion(9.36)
assert int(get_overview_value("QLD", "Combined_Turnover_AUD")) == billion(6.62)
assert int(get_overview_value("SA", "Combined_Turnover_AUD")) == billion(2.78)
assert int(get_overview_value("TAS", "Combined_Turnover_AUD")) == million(821.1)
assert int(get_overview_value("NT", "Combined_Turnover_AUD")) == million(697.5)
assert int(get_overview_value("ACT", "Combined_Turnover_AUD")) == million(195.5)

assert int(get_overview_value("NSW", "Direct_Employment")) == 28_700
assert int(get_overview_value("WA", "Direct_Employment")) == 12_200
assert int(get_overview_value("VIC", "Direct_Employment")) == 27_300
assert int(get_overview_value("QLD", "Direct_Employment")) == 15_600
assert int(get_overview_value("SA", "Direct_Employment")) == 6_000
assert int(get_overview_value("TAS", "Direct_Employment")) == 1_100
assert int(get_overview_value("NT", "Direct_Employment")) == 3_800
assert int(get_overview_value("ACT", "Direct_Employment")) == 221

print("Selected State overview source values: PASS")


# =============================================================================
# 5. Verify expected missing State Overview values
# =============================================================================

for state in ["QLD", "TAS", "NT", "ACT"]:
    value = get_overview_value(
        state,
        "SME_Sole_Trader_Membership"
    )
    assert pd.isna(value)

print("Expected State overview missing values: PASS")


# =============================================================================
# 6. Verify Top 100 summary
# =============================================================================

assert len(top100) == 8
assert set(top100["State"]) == expected_states
assert not top100["State"].duplicated().any()

assert int(top100["Top100_Count"].sum()) == 100

expected_counts = {
    "NSW": 41,
    "VIC": 20,
    "SA": 11,
    "WA": 11,
    "QLD": 10,
    "TAS": 4,
    "NT": 2,
    "ACT": 1,
}

for state, expected_count in expected_counts.items():
    actual = int(
        top100.loc[
            top100["State"] == state,
            "Top100_Count"
        ].iloc[0]
    )
    assert actual == expected_count

print("Top 100 summary structure and count total: PASS")


# =============================================================================
# 7. Verify p17 Top 100 revenue values
# =============================================================================

expected_revenue = {
    "NSW": billion(16.85),
    "VIC": billion(8.31),
    "SA": billion(2.51),
    "WA": billion(16.11),
    "QLD": billion(5.92),
    "TAS": million(701.6),
    "NT": million(277.7),
    "ACT": million(167.0),
}

for state, expected_value in expected_revenue.items():
    actual = int(
        top100.loc[
            top100["State"] == state,
            "Top100_Combined_Revenue_AUD"
        ].iloc[0]
    )
    assert actual == expected_value

print("Page 17 Top 100 revenue values: PASS")


# =============================================================================
# 8. Verify ACT missing Top 100 AUM
# =============================================================================

act_aum = top100.loc[
    top100["State"] == "ACT",
    "Top100_Assets_Under_Management_AUD"
].iloc[0]

assert pd.isna(act_aum)

print("ACT missing Top 100 AUM preserved: PASS")


# =============================================================================
# 9. Verify State Industry data
# =============================================================================

assert len(industry) == 34

expected_industry_states = {
    "NSW",
    "WA",
    "VIC",
    "QLD",
    "SA",
    "TAS",
}

assert set(industry["State"]) == expected_industry_states

assert not industry.duplicated(
    subset=["State", "Industry"]
).any()

print("State industry structure: PASS")


# =============================================================================
# 10. Verify selected industry values
# =============================================================================

def get_industry_turnover(state, industry_name):
    return int(
        industry.loc[
            (industry["State"] == state)
            & (industry["Industry"] == industry_name),
            "Top100_Turnover_AUD"
        ].iloc[0]
    )


assert get_industry_turnover(
    "NSW",
    "Health Insurance"
) == billion(7.08)

assert get_industry_turnover(
    "WA",
    "Agribusiness"
) == billion(6.73)

assert get_industry_turnover(
    "VIC",
    "Financial Services"
) == billion(4.20)

assert get_industry_turnover(
    "QLD",
    "Motoring Services"
) == billion(2.40)

assert get_industry_turnover(
    "SA",
    "Financial Services"
) == million(917.7)

assert get_industry_turnover(
    "TAS",
    "Health Insurance"
) == million(238.1)

print("Selected State industry source values: PASS")


# =============================================================================
# 11. Verify Leading Organisations structure
# =============================================================================

assert len(leading) == 66

expected_leading_counts = {
    "NSW": 10,
    "WA": 10,
    "VIC": 10,
    "QLD": 10,
    "SA": 10,
    "TAS": 10,
    "NT": 3,
    "ACT": 3,
}

actual_leading_counts = (
    leading.groupby("State")
    .size()
    .to_dict()
)

assert actual_leading_counts == expected_leading_counts

assert not leading.duplicated(
    subset=["State", "State_Rank"]
).any()

print("Leading organisations row counts and ranks: PASS")


# =============================================================================
# 12. Verify selected organisation values
# =============================================================================

def find_org(state, organisation):
    rows = leading.loc[
        (leading["State"] == state)
        & (leading["Organisation"] == organisation)
    ]

    assert len(rows) == 1

    return rows.iloc[0]


hcf = find_org("NSW", "HCF")
assert int(hcf["Turnover_AUD"]) == billion(4.43)
assert int(hcf["National_Rank"]) == 2

cbh = find_org("WA", "CBH Group")
assert int(cbh["Turnover_AUD"]) == billion(5.83)
assert int(cbh["National_Rank"]) == 1

australian_unity = find_org("VIC", "Australian Unity")
assert int(australian_unity["Turnover_AUD"]) == billion(2.60)
assert int(australian_unity["National_Rank"]) == 4

racq = find_org("QLD", "RACQ")
assert int(racq["Turnover_AUD"]) == billion(2.40)
assert int(racq["National_Rank"]) == 6

people_first_sa = find_org("SA", "People First Bank")
assert int(people_first_sa["Turnover_AUD"]) == billion(1.39)
assert int(people_first_sa["National_Rank"]) == 8

st_lukes = find_org("TAS", "St.LukesHealth")
assert int(st_lukes["Turnover_AUD"]) == million(238.1)
assert int(st_lukes["National_Rank"]) == 39

arnhem = find_org(
    "NT",
    "Arnhem Land Progress Aboriginal Corporation"
)
assert int(arnhem["Turnover_AUD"]) == million(158.3)
assert int(arnhem["National_Rank"]) == 58

naccho = find_org(
    "ACT",
    "National Aboriginal Community Controlled Health Organisation (NACCHO)"
)
assert int(naccho["Turnover_AUD"]) == million(167.0)
assert int(naccho["National_Rank"]) == 53

print("Selected leading organisation source values: PASS")


# =============================================================================
# 13. Verify known missing organisation values
# =============================================================================

tyrepower = find_org("VIC", "Tyrepower Group")
assert pd.isna(tyrepower["Assets_AUD"])

atsichs = find_org("QLD", "ATSICHS Brisbane")
assert pd.isna(atsichs["Members"])

toosey = find_org("TAS", "Toosey")
assert pd.isna(toosey["Members"])
assert pd.isna(toosey["National_Rank"])

winnunga = find_org(
    "ACT",
    "Winnunga Nimmityjah Aboriginal Health Service"
)
assert pd.isna(winnunga["Members"])
assert pd.isna(winnunga["National_Rank"])

print("Known organisation missing values preserved: PASS")


# =============================================================================
# 14. Cross-check NT Top 100 revenue
# =============================================================================

nt_top100 = leading.loc[
    (leading["State"] == "NT")
    & (pd.to_numeric(
        leading["National_Rank"],
        errors="coerce"
    ).notna())
]

nt_turnover_sum = int(nt_top100["Turnover_AUD"].sum())

assert nt_turnover_sum == million(277.7)

print("NT organisation-to-summary revenue cross-check: PASS")


# =============================================================================
# 15. Cross-check ACT Top 100 revenue
# =============================================================================

act_top100 = leading.loc[
    (leading["State"] == "ACT")
    & (pd.to_numeric(
        leading["National_Rank"],
        errors="coerce"
    ).notna())
]

act_turnover_sum = int(act_top100["Turnover_AUD"].sum())

assert act_turnover_sum == million(167.0)

print("ACT organisation-to-summary revenue cross-check: PASS")


# =============================================================================
# 16. Verify Tasmania rounding issue
# =============================================================================

tas_industry_sum = int(
    industry.loc[
        industry["State"] == "TAS",
        "Top100_Turnover_AUD"
    ].sum()
)

tas_reported_revenue = int(
    top100.loc[
        top100["State"] == "TAS",
        "Top100_Combined_Revenue_AUD"
    ].iloc[0]
)

assert tas_industry_sum == million(701.7)
assert tas_reported_revenue == million(701.6)
assert abs(tas_industry_sum - tas_reported_revenue) == 100_000

print("Tasmania rounding difference documented correctly: PASS")


# =============================================================================
# 17. Verify data quality notes
# =============================================================================

assert len(quality) == 10

required_issue_types = {
    "Scope",
    "Timeliness",
    "Cross-state allocation",
    "Corporate change",
    "Missing value",
    "Rounding",
    "Cross-page discrepancy",
    "Missing summary value",
}

assert required_issue_types.issubset(
    set(quality["Issue_Type"])
)

assert quality["Note"].notna().all()
assert (quality["Note"].str.strip() != "").all()

print("Data quality notes structure: PASS")


# =============================================================================
# 18. Verify Excel workbook sheets
# =============================================================================

excel_file = pd.ExcelFile(EXCEL_PATH)

expected_sheets = [
    "State Overview",
    "Top100 Summary",
    "Industry Turnover",
    "Leading Organisations",
    "Data Quality Notes",
]

assert excel_file.sheet_names == expected_sheets

excel_overview = pd.read_excel(
    EXCEL_PATH,
    sheet_name="State Overview"
)

excel_top100 = pd.read_excel(
    EXCEL_PATH,
    sheet_name="Top100 Summary"
)

excel_industry = pd.read_excel(
    EXCEL_PATH,
    sheet_name="Industry Turnover"
)

excel_leading = pd.read_excel(
    EXCEL_PATH,
    sheet_name="Leading Organisations"
)

excel_quality = pd.read_excel(
    EXCEL_PATH,
    sheet_name="Data Quality Notes"
)

assert len(excel_overview) == len(overview)
assert len(excel_top100) == len(top100)
assert len(excel_industry) == len(industry)
assert len(excel_leading) == len(leading)
assert len(excel_quality) == len(quality)

print("Excel workbook sheets and row counts: PASS")


# =============================================================================
# Final summary
# =============================================================================

print()
print("-" * 80)
print("VERIFICATION SUMMARY")
print("-" * 80)

print(f"State overview rows: {len(overview)}")
print(f"Top100 summary rows: {len(top100)}")
print(f"Industry turnover rows: {len(industry)}")
print(f"Leading organisation rows: {len(leading)}")
print(f"Data quality note rows: {len(quality)}")
print(f"Excel sheets: {len(excel_file.sheet_names)}")

print()
print("=" * 80)
print("FINAL STATE DATA VERIFICATION: PASS")
print("READY FOR GIT REVIEW")
print("=" * 80)
