from pathlib import Path
import pandas as pd


# =============================================================================
# Paths
# =============================================================================

OUTPUT_DIR = Path("persona3/NME/data/state")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# =============================================================================
# Helper functions
# =============================================================================

def million(value):
    """Convert millions of AUD to integer AUD."""
    if value is None:
        return pd.NA
    return int(round(value * 1_000_000))


def billion(value):
    """Convert billions of AUD to integer AUD."""
    if value is None:
        return pd.NA
    return int(round(value * 1_000_000_000))


def number(value):
    """Return numeric value or pandas NA."""
    if value is None:
        return pd.NA
    return value


# =============================================================================
# 1. State / Territory overview
# Source: NME Report 2026, physical PDF pages 18-24
# =============================================================================

state_overview = pd.DataFrame([
    {
        "State": "NSW",
        "State_Name": "New South Wales",
        "Total_CME_Count": 741,
        "CME_Count_Change": -21,
        "Combined_Turnover_AUD": billion(18.23),
        "Turnover_Change_Pct": 3.0,
        "Combined_Assets_AUD": billion(95.49),
        "Assets_Change_Pct": 5.9,
        "Combined_Membership": 8_980_000,
        "Membership_Change_Pct": 0.6,
        "SME_Sole_Trader_Membership": 169_300,
        "SME_Membership_Change_Pct": 4.0,
        "Direct_Employment": 28_700,
        "Employment_Change_Pct": -3.4,
        "Source_Page": 18,
    },
    {
        "State": "WA",
        "State_Name": "Western Australia",
        "Total_CME_Count": 105,
        "CME_Count_Change": 0,
        "Combined_Turnover_AUD": billion(16.67),
        "Turnover_Change_Pct": 14.1,
        "Combined_Assets_AUD": billion(21.38),
        "Assets_Change_Pct": 8.5,
        "Combined_Membership": 2_860_000,
        "Membership_Change_Pct": -0.6,
        "SME_Sole_Trader_Membership": 89_300,
        "SME_Membership_Change_Pct": -8.2,
        "Direct_Employment": 12_200,
        "Employment_Change_Pct": 4.0,
        "Source_Page": 19,
    },
    {
        "State": "VIC",
        "State_Name": "Victoria",
        "Total_CME_Count": 572,
        "CME_Count_Change": -9,
        "Combined_Turnover_AUD": billion(9.36),
        "Turnover_Change_Pct": 9.2,
        "Combined_Assets_AUD": billion(48.57),
        "Assets_Change_Pct": 5.8,
        "Combined_Membership": 4_450_000,
        "Membership_Change_Pct": 1.5,
        "SME_Sole_Trader_Membership": 65_500,
        "SME_Membership_Change_Pct": 10.3,
        "Direct_Employment": 27_300,
        "Employment_Change_Pct": 4.5,
        "Source_Page": 20,
    },
    {
        "State": "QLD",
        "State_Name": "Queensland",
        "Total_CME_Count": 206,
        "CME_Count_Change": 1,
        "Combined_Turnover_AUD": billion(6.62),
        "Turnover_Change_Pct": 7.3,
        "Combined_Assets_AUD": billion(60.91),
        "Assets_Change_Pct": 5.6,
        "Combined_Membership": 3_280_000,
        "Membership_Change_Pct": 0.7,
        "SME_Sole_Trader_Membership": pd.NA,
        "SME_Membership_Change_Pct": pd.NA,
        "Direct_Employment": 15_600,
        "Employment_Change_Pct": 4.6,
        "Source_Page": 21,
    },
    {
        "State": "SA",
        "State_Name": "South Australia",
        "Total_CME_Count": 105,
        "CME_Count_Change": 2,
        "Combined_Turnover_AUD": billion(2.78),
        "Turnover_Change_Pct": -4.2,
        "Combined_Assets_AUD": billion(17.99),
        "Assets_Change_Pct": 9.2,
        "Combined_Membership": 1_730_000,
        "Membership_Change_Pct": -4.2,
        "SME_Sole_Trader_Membership": 43_600,
        "SME_Membership_Change_Pct": 6.6,
        "Direct_Employment": 6_000,
        "Employment_Change_Pct": 2.5,
        "Source_Page": 22,
    },
    {
        "State": "TAS",
        "State_Name": "Tasmania",
        "Total_CME_Count": 30,
        "CME_Count_Change": 0,
        "Combined_Turnover_AUD": million(821.1),
        "Turnover_Change_Pct": 11.9,
        "Combined_Assets_AUD": billion(2.76),
        "Assets_Change_Pct": 13.3,
        "Combined_Membership": 372_800,
        "Membership_Change_Pct": 2.6,
        "SME_Sole_Trader_Membership": pd.NA,
        "SME_Membership_Change_Pct": pd.NA,
        "Direct_Employment": 1_100,
        "Employment_Change_Pct": -3.6,
        "Source_Page": 23,
    },
    {
        "State": "NT",
        "State_Name": "Northern Territory",
        "Total_CME_Count": 31,
        "CME_Count_Change": -1,
        "Combined_Turnover_AUD": million(697.5),
        "Turnover_Change_Pct": 14.2,
        "Combined_Assets_AUD": million(764.7),
        "Assets_Change_Pct": 20.2,
        "Combined_Membership": 35_660,
        "Membership_Change_Pct": 1.1,
        "SME_Sole_Trader_Membership": pd.NA,
        "SME_Membership_Change_Pct": pd.NA,
        "Direct_Employment": 3_800,
        "Employment_Change_Pct": 4.5,
        "Source_Page": 24,
    },
    {
        "State": "ACT",
        "State_Name": "Australian Capital Territory",
        "Total_CME_Count": 20,
        "CME_Count_Change": -1,
        "Combined_Turnover_AUD": million(195.5),
        "Turnover_Change_Pct": 11.6,
        "Combined_Assets_AUD": million(292.6),
        "Assets_Change_Pct": 42.3,
        "Combined_Membership": 20_100,
        "Membership_Change_Pct": 0.0,
        "SME_Sole_Trader_Membership": pd.NA,
        "SME_Membership_Change_Pct": pd.NA,
        "Direct_Employment": 221,
        "Employment_Change_Pct": 18.8,
        "Source_Page": 24,
    },
])


# =============================================================================
# 2. State / Territory Top 100 summary
# p17 provides the national state summary.
# p18-24 provide state snapshot cross-checks.
# =============================================================================

state_top100 = pd.DataFrame([
    ["NSW", 41, billion(16.85), billion(87.87), 17, 18],
    ["VIC", 20, billion(8.31), billion(42.4), 17, 20],
    ["SA", 11, billion(2.51), billion(16.71), 17, 22],
    ["WA", 11, billion(16.11), billion(20.89), 17, 19],
    ["QLD", 10, billion(5.92), billion(56.97), 17, 21],
    ["TAS", 4, million(701.6), billion(2.61), 17, 23],
    ["NT", 2, million(277.7), million(264.4), 17, 24],
    ["ACT", 1, million(167.0), pd.NA, 17, 24],
], columns=[
    "State",
    "Top100_Count",
    "Top100_Combined_Revenue_AUD",
    "Top100_Assets_Under_Management_AUD",
    "Summary_Source_Page",
    "Snapshot_Source_Page",
])


# =============================================================================
# 3. State Top 100 industry turnover
# Industry breakdowns include only state-based CMEs ranked in the Top 100.
# =============================================================================

industry_rows = [
    # NSW - p18
    ["NSW", "Motoring Services", billion(1.05), 18],
    ["NSW", "Wholesaling", billion(1.90), 18],
    ["NSW", "Agribusiness", billion(1.61), 18],
    ["NSW", "Health Insurance", billion(7.08), 18],
    ["NSW", "Financial Services", billion(5.36), 18],
    ["NSW", "Other", million(672.5), 18],

    # WA - p19
    ["WA", "Health Insurance", billion(2.62), 19],
    ["WA", "Motoring Services", billion(1.91), 19],
    ["WA", "Purchasing Services", billion(3.97), 19],
    ["WA", "Medical Services", million(74.6), 19],
    ["WA", "Financial Services", million(807.8), 19],
    ["WA", "Agribusiness", billion(6.73), 19],

    # VIC - p20
    ["VIC", "Motoring Services", billion(1.03), 20],
    ["VIC", "Health Insurance", billion(1.97), 20],
    ["VIC", "Purchasing Services", million(494.3), 20],
    ["VIC", "Other", million(424.6), 20],
    ["VIC", "Financial Services", billion(4.20), 20],
    ["VIC", "Wholesaling", million(186.8), 20],

    # QLD - p21
    ["QLD", "Medical & Health Services", million(370.8), 21],
    ["QLD", "Health Insurance", million(234.1), 21],
    ["QLD", "Agribusiness", million(133.5), 21],
    ["QLD", "Motoring Services", billion(2.40), 21],
    ["QLD", "Financial Services", billion(2.70), 21],
    ["QLD", "Sport & Recreation", million(86.6), 21],

    # SA - p22
    ["SA", "Health Insurance", million(522.4), 22],
    ["SA", "Medical & Health Services", million(305.0), 22],
    ["SA", "Agribusiness", million(311.9), 22],
    ["SA", "Motoring Services", million(263.6), 22],
    ["SA", "Financial Services", million(917.7), 22],
    ["SA", "Other", million(189.5), 22],

    # TAS - p23
    ["TAS", "Health Insurance", million(238.1), 23],
    ["TAS", "Purchasing Services", million(120.6), 23],
    ["TAS", "Financial Services", million(110.5), 23],
    ["TAS", "Motoring Services", million(232.5), 23],
]

state_industry = pd.DataFrame(industry_rows, columns=[
    "State",
    "Industry",
    "Top100_Turnover_AUD",
    "Source_Page",
])


# =============================================================================
# 4. Leading organisations by State / Territory
# These tables are not limited to national Top 100 organisations.
# =============================================================================

leading_rows = [
    # NSW - p18
    ["NSW", 1, "HCF", "Health Insurance", billion(4.43), billion(3.38), 2_060_000, 2, 18],
    ["NSW", 2, "Newcastle Greater Mutual Group", "Financial Services", billion(1.18), billion(23.12), 635_000, 9, 18],
    ["NSW", 3, "Teachers Health", "Health Insurance", billion(1.08), million(861.3), 440_300, 11, 18],
    ["NSW", 4, "NRMA", "Motoring Services", billion(1.05), billion(2.57), 3_400_000, 12, 18],
    ["NSW", 5, "Avant Mutual Group", "Financial Services", million(863.3), billion(2.69), 95_000, 14, 18],
    ["NSW", 6, "Norco Co-operative", "Agribusiness", million(788.0), million(289.7), 262, 15, 18],
    ["NSW", 7, "CBHS Health Fund", "Health Insurance", million(648.3), million(564.6), 271_100, 19, 18],
    ["NSW", 8, "Teachers Mutual Bank Limited", "Financial Services", million(574.1), billion(11.49), 220_000, 21, 18],
    ["NSW", 9, "ILG Distribution Co-op", "Wholesaling", million(548.7), million(57.2), 1_764, 22, 18],
    ["NSW", 10, "ILG Suppliers Co-op", "Wholesaling", million(537.1), million(88.9), 1_764, 23, 18],

    # WA - p19
    ["WA", 1, "CBH Group", "Agribusiness", billion(5.83), billion(4.31), 3_500, 1, 19],
    ["WA", 2, "Capricorn Society", "Purchasing", billion(3.97), million(932.3), 31_800, 3, 19],
    ["WA", 3, "HBF Health", "Health Insurance", billion(2.42), billion(2.03), 1_200_000, 5, 19],
    ["WA", 4, "RAC", "Motoring Services", billion(1.91), billion(2.99), 1_300_000, 7, 19],
    ["WA", 5, "P&N Group", "Financial Services", million(508.6), billion(9.39), 201_900, 25, 19],
    ["WA", 6, "WAMMCO International", "Agribusiness", million(504.3), million(225.6), 836, 26, 19],
    ["WA", 7, "Geraldton Fishermen's Co-op", "Fishing", million(396.5), million(153.0), 313, 29, 19],
    ["WA", 8, "HIF Australia", "Health Insurance", million(196.9), million(192.1), 95_900, 47, 19],
    ["WA", 9, "Capricorn Mutual", "Financial Services", million(158.8), million(109.1), 13_200, 57, 19],
    ["WA", 10, "MDA National", "Financial Services", million(140.3), million(485.0), 35_000, 64, 19],

    # VIC - p20
    ["VIC", 1, "Australian Unity", "Financial Services", billion(2.60), billion(10.50), 375_000, 4, 20],
    ["VIC", 2, "RACV", "Motoring Services", billion(1.03), billion(3.32), 2_300_000, 13, 20],
    ["VIC", 3, "Defence Health", "Health Insurance", million(757.8), million(728.3), 293_300, 16, 20],
    ["VIC", 4, "GMHBA", "Health Insurance", million(703.7), million(705.6), 316_100, 17, 20],
    ["VIC", 5, "Bank Australia", "Financial Services", million(703.0), billion(12.32), 196_100, 18, 20],
    ["VIC", 6, "Tyrepower Group", "Purchasing", million(415.6), pd.NA, 260, 28, 20],
    ["VIC", 7, "Latrobe Health Services", "Health Insurance", million(276.9), million(277.2), 110_000, 36, 20],
    ["VIC", 8, "Defence Bank", "Financial Services", million(216.1), billion(4.35), 81_500, 44, 20],
    ["VIC", 9, "Bank First", "Financial Services", million(209.8), billion(3.83), 90_000, 45, 20],
    ["VIC", 10, "Associated Retailers Limited", "Wholesaling", million(186.8), million(51.5), 278, 49, 20],

    # QLD - p21
    ["QLD", 1, "RACQ", "Motoring Services", billion(2.40), billion(5.95), 1_750_000, 6, 21],
    ["QLD", 2, "People First Bank", "Financial Services", billion(1.39), billion(25.33), 751_400, 8, 21],
    ["QLD", 3, "Great Southern Bank", "Financial Services", billion(1.10), billion(21.13), 420_000, 10, 21],
    ["QLD", 4, "TUH Health Fund", "Health Insurance", million(234.1), million(217.0), 86_300, 41, 21],
    ["QLD", 5, "Queensland Country Bank", "Financial Services", million(219.6), billion(3.86), 123_100, 43, 21],
    ["QLD", 6, "Institute for Urban Indigenous Health", "Medical Services", million(187.1), million(142.4), 4, 48, 21],
    ["QLD", 7, "Isis Central Sugar Mill Company", "Agribusiness", million(133.5), million(55.0), 200, 67, 21],
    ["QLD", 8, "Bundaberg Friendly Society Medical Institute", "Health Services", million(99.5), million(80.9), 15_700, 78, 21],
    ["QLD", 9, "Cowboys Leagues Club", "Sport & Recreation", million(86.6), million(97.2), 43_500, 90, 21],
    ["QLD", 10, "ATSICHS Brisbane", "Medical Services", million(84.2), million(107.7), pd.NA, 91, 21],

    # SA - p22
    ["SA", 1, "People First Bank", "Financial Services", billion(1.39), billion(25.33), 751_400, 8, 22],
    ["SA", 2, "Beyond Bank Australia", "Financial Services", million(599.0), billion(11.05), 334_800, 20, 22],
    ["SA", 3, "Almondco Australia", "Agribusiness", million(311.7), million(158.8), 150, 32, 22],
    ["SA", 4, "National Pharmacies", "Health Services", million(304.9), million(161.0), 150_000, 33, 22],
    ["SA", 5, "Police Health", "Health Insurance", million(284.9), million(127.3), 103_100, 35, 22],
    ["SA", 6, "RAA", "Motoring Services", million(263.6), million(808.0), 834_000, 38, 22],
    ["SA", 7, "Health Partners", "Health Insurance", million(237.5), million(312.4), 95_600, 40, 22],
    ["SA", 8, "MIGA Insurance", "Financial Services", million(117.9), million(425.2), 40_900, 71, 22],
    ["SA", 9, "Credit Union SA", "Financial Services", million(116.9), billion(2.06), 54_000, 72, 22],
    ["SA", 10, "Master Butchers Co-op", "Purchasing Services", million(106.5), million(59.1), 422, 76, 22],

    # TAS - p23
    ["TAS", 1, "St.LukesHealth", "Health Insurance", million(238.1), million(183.9), 97_100, 39, 23],
    ["TAS", 2, "RACT", "Motoring Services", million(232.5), million(334.2), 221_400, 42, 23],
    ["TAS", 3, "Tasmanian Independent Retailers Co-op", "Purchasing Services", million(120.6), million(75.4), 70, 68, 23],
    ["TAS", 4, "Bank of us", "Financial Services", million(110.5), billion(2.01), 36_000, 74, 23],
    ["TAS", 5, "Yolla Producers Co-operative Society", "Retailing", million(38.2), million(15.3), 1_650, pd.NA, 23],
    ["TAS", 6, "Health Care Insurance", "Health Insurance", million(35.6), million(38.5), 13_800, pd.NA, 23],
    ["TAS", 7, "Tasmanian Aboriginal Corporation", "Medical Services", million(28.4), million(59.5), 1_932, pd.NA, 23],
    ["TAS", 8, "Toosey", "Community Services", million(13.9), million(30.4), pd.NA, pd.NA, 23],
    ["TAS", 9, "Resource Work Co-op Society", "Employment Services", million(1.92), million(1.14), 38, pd.NA, 23],
    ["TAS", 10, "Neighbourhood Houses Tasmania", "Housing", million(1.42), million(1.77), pd.NA, pd.NA, 23],

    # NT - p24
    ["NT", 1, "Arnhem Land Progress Aboriginal Corporation", "Retailing", million(158.3), million(156.1), 1_280, 58, 24],
    ["NT", 2, "Central Australian Aboriginal Congress", "Medical Services", million(119.4), million(108.3), 1_005, 69, 24],
    ["NT", 3, "Miwatj Health", "Medical Services", million(61.2), million(48.3), 124, pd.NA, 24],

    # ACT - p24
    ["ACT", 1, "National Aboriginal Community Controlled Health Organisation (NACCHO)", "Medical Services", million(167.0), million(223.9), 148, 53, 24],
    ["ACT", 2, "Winnunga Nimmityjah Aboriginal Health Service", "Medical Services", million(19.5), million(45.6), pd.NA, pd.NA, 24],
    ["ACT", 3, "Service One Mutual", "Financial Services", million(10.0), million(23.1), 20_000, pd.NA, 24],
]

leading_organisations = pd.DataFrame(leading_rows, columns=[
    "State",
    "State_Rank",
    "Organisation",
    "Industry",
    "Turnover_AUD",
    "Assets_AUD",
    "Members",
    "National_Rank",
    "Source_Page",
])


# =============================================================================
# 5. Data quality / interpretation notes
# =============================================================================

quality_notes = pd.DataFrame([
    {
        "State": "ALL",
        "Source_Page": "18-23",
        "Issue_Type": "Scope",
        "Note": (
            "Industry breakdown includes only state-based co-operatives and "
            "mutuals ranked among the Top 100."
        ),
    },
    {
        "State": "ALL",
        "Source_Page": "18-23",
        "Issue_Type": "Scope",
        "Note": (
            "Combined turnover and asset data exclude member-owned "
            "superannuation funds."
        ),
    },
    {
        "State": "QLD",
        "Source_Page": 21,
        "Issue_Type": "Timeliness",
        "Note": (
            "FY2024-25 data was not obtained from the Queensland Registrar "
            "for Co-operatives. The total number of co-operatives and mutuals "
            "in Queensland is based on data retrieved for the previous period."
        ),
    },
    {
        "State": "SA",
        "Source_Page": 22,
        "Issue_Type": "Cross-state allocation",
        "Note": (
            "People First Bank appears in the South Australia leading "
            "organisations table because it maintains co-headquarters in "
            "Adelaide. To avoid duplication, its figures are assigned to "
            "Queensland in totals and aggregated data, and South Australian "
            "totals exclude People First Bank."
        ),
    },
    {
        "State": "SA",
        "Source_Page": 22,
        "Issue_Type": "Corporate change",
        "Note": (
            "RAA sold 100% of its shares in RAA Insurance to Allianz Australia "
            "Insurance Limited on 1 July 2025. Consolidated financial results "
            "for RAA reflect continuing operations."
        ),
    },
    {
        "State": "VIC",
        "Source_Page": 20,
        "Issue_Type": "Missing value",
        "Note": (
            "Tyrepower Group assets are shown as unavailable in the source "
            "and are retained as missing rather than zero."
        ),
    },
    {
        "State": "TAS",
        "Source_Page": 23,
        "Issue_Type": "Rounding",
        "Note": (
            "Displayed Top 100 industry turnover values sum to approximately "
            "$701.7 million, while the reported combined Top 100 revenue is "
            "$701.6 million. The difference is consistent with rounding of "
            "displayed industry values."
        ),
    },
    {
        "State": "VIC",
        "Source_Page": "17,20",
        "Issue_Type": "Rounding",
        "Note": (
            "Page 17 reports Victoria Top 100 combined revenue as $8.31 billion, "
            "while page 20 displays $8.3 billion. The more precise page 17 "
            "value is retained in the Top 100 summary dataset."
        ),
    },
    {
        "State": "SA",
        "Source_Page": "22,25",
        "Issue_Type": "Cross-page discrepancy",
        "Note": (
            "The South Australia leading organisations table reports Almondco "
            "Australia turnover as $311.7 million, while the agribusiness "
            "snapshot reports $311.9 million. Values are retained according "
            "to their respective source pages rather than silently reconciled."
        ),
    },
    {
        "State": "ACT",
        "Source_Page": 24,
        "Issue_Type": "Missing summary value",
        "Note": (
            "The ACT snapshot identifies one Top 100 mutual and its $167.0 "
            "million turnover, but does not separately state a Top 100 "
            "assets-under-management summary value."
        ),
    },
])


# =============================================================================
# Validation
# =============================================================================

print("=" * 80)
print("NME STATE / TERRITORY DATA EXTRACTION")
print("=" * 80)

expected_states = {"NSW", "VIC", "SA", "WA", "QLD", "TAS", "NT", "ACT"}

assert set(state_overview["State"]) == expected_states
assert len(state_overview) == 8

assert set(state_top100["State"]) == expected_states
assert len(state_top100) == 8

# Page 17 Top 100 organisation counts must total 100.
assert int(state_top100["Top100_Count"].sum()) == 100

# Cross-check known page 17 values.
expected_top100_counts = {
    "NSW": 41,
    "VIC": 20,
    "SA": 11,
    "WA": 11,
    "QLD": 10,
    "TAS": 4,
    "NT": 2,
    "ACT": 1,
}

for state, expected_count in expected_top100_counts.items():
    actual_count = int(
        state_top100.loc[
            state_top100["State"] == state,
            "Top100_Count"
        ].iloc[0]
    )
    assert actual_count == expected_count

# Expected number of leading organisations:
# NSW 10 + WA 10 + VIC 10 + QLD 10 + SA 10 + TAS 10 + NT 3 + ACT 3 = 66
assert len(leading_organisations) == 66

# State ranks must not be duplicated within a state.
assert not leading_organisations.duplicated(
    subset=["State", "State_Rank"]
).any()

# National ranks, where available, must be between 1 and 100.
national_ranks = pd.to_numeric(
    leading_organisations["National_Rank"],
    errors="coerce"
).dropna()

assert national_ranks.between(1, 100).all()

# Known missing values must remain missing.
tyrepower_assets = leading_organisations.loc[
    leading_organisations["Organisation"] == "Tyrepower Group",
    "Assets_AUD"
].iloc[0]

assert pd.isna(tyrepower_assets)

atsichs_members = leading_organisations.loc[
    leading_organisations["Organisation"] == "ATSICHS Brisbane",
    "Members"
].iloc[0]

assert pd.isna(atsichs_members)

act_top100_aum = state_top100.loc[
    state_top100["State"] == "ACT",
    "Top100_Assets_Under_Management_AUD"
].iloc[0]

assert pd.isna(act_top100_aum)

# NT Top 100 turnover cross-check.
nt_top100_org_turnover = leading_organisations.loc[
    (leading_organisations["State"] == "NT")
    & (pd.to_numeric(
        leading_organisations["National_Rank"],
        errors="coerce"
    ).notna()),
    "Turnover_AUD"
].sum()

assert int(nt_top100_org_turnover) == million(277.7)

# ACT Top 100 turnover cross-check.
act_top100_org_turnover = leading_organisations.loc[
    (leading_organisations["State"] == "ACT")
    & (pd.to_numeric(
        leading_organisations["National_Rank"],
        errors="coerce"
    ).notna()),
    "Turnover_AUD"
].sum()

assert int(act_top100_org_turnover) == million(167.0)

print("State overview structure: PASS")
print("State Top 100 structure: PASS")
print("Top 100 organisation count total = 100: PASS")
print("Leading organisations structure: PASS")
print("Known missing values preserved: PASS")
print("NT Top 100 turnover cross-check: PASS")
print("ACT Top 100 turnover cross-check: PASS")


# =============================================================================
# Export CSV files
# =============================================================================

overview_path = OUTPUT_DIR / "nme_state_overview_2024_25.csv"
top100_path = OUTPUT_DIR / "nme_state_top100_summary_2024_25.csv"
industry_path = OUTPUT_DIR / "nme_state_top100_industry_turnover_2024_25.csv"
leading_path = OUTPUT_DIR / "nme_state_leading_organisations_2024_25.csv"
quality_path = OUTPUT_DIR / "nme_state_data_quality_notes_2024_25.csv"

state_overview.to_csv(overview_path, index=False)
state_top100.to_csv(top100_path, index=False)
state_industry.to_csv(industry_path, index=False)
leading_organisations.to_csv(leading_path, index=False)
quality_notes.to_csv(quality_path, index=False)


# =============================================================================
# Export Excel workbook
# =============================================================================

excel_path = OUTPUT_DIR / "nme_state_impact_2024_25.xlsx"

with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
    state_overview.to_excel(
        writer,
        sheet_name="State Overview",
        index=False
    )

    state_top100.to_excel(
        writer,
        sheet_name="Top100 Summary",
        index=False
    )

    state_industry.to_excel(
        writer,
        sheet_name="Industry Turnover",
        index=False
    )

    leading_organisations.to_excel(
        writer,
        sheet_name="Leading Organisations",
        index=False
    )

    quality_notes.to_excel(
        writer,
        sheet_name="Data Quality Notes",
        index=False
    )


# =============================================================================
# Final output summary
# =============================================================================

print()
print("-" * 80)
print("OUTPUT FILES")
print("-" * 80)

for path in [
    overview_path,
    top100_path,
    industry_path,
    leading_path,
    quality_path,
    excel_path,
]:
    print(path)

print()
print(f"State overview rows: {len(state_overview)}")
print(f"State Top100 summary rows: {len(state_top100)}")
print(f"Industry turnover rows: {len(state_industry)}")
print(f"Leading organisation rows: {len(leading_organisations)}")
print(f"Data quality note rows: {len(quality_notes)}")

print()
print("=" * 80)
print("STATE / TERRITORY EXTRACTION COMPLETE")
print("=" * 80)
