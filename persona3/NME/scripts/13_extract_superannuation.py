from pathlib import Path
import pandas as pd

OUTPUT_DIR = Path("persona3/NME/data/superannuation")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TURNOVER_CSV = OUTPUT_DIR / "nme_superannuation_top10_turnover_2024_25.csv"
ASSETS_CSV = OUTPUT_DIR / "nme_superannuation_top10_assets_2024_25.csv"
EXCEL_FILE = OUTPUT_DIR / "nme_superannuation_top10_2024_25.xlsx"

SOURCE_PAGE = 44


turnover_data = [
    {
        "Rank": 1,
        "Name": "AustralianSuper",
        "State": "VIC",
        "Gross_Turnover_AUD": 37179000000,
        "ABBT_AUD": 35500000000,
        "ABAT_AUD": 33385000000,
        "Gross_Assets_AUD": 412301000000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 2,
        "Name": "Australian Retirement Trust",
        "State": "QLD",
        "Gross_Turnover_AUD": 34751000000,
        "ABBT_AUD": 33504000000,
        "ABAT_AUD": 31320000000,
        "Gross_Assets_AUD": 363649000000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 3,
        "Name": "Aware Super",
        "State": "NSW",
        "Gross_Turnover_AUD": 21462000000,
        "ABBT_AUD": 20526000000,
        "ABAT_AUD": 18952000000,
        "Gross_Assets_AUD": 206801000000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 4,
        "Name": "UniSuper",
        "State": "VIC",
        "Gross_Turnover_AUD": 16922000000,
        "ABBT_AUD": 16246000000,
        "ABAT_AUD": 15336000000,
        "Gross_Assets_AUD": 162298000000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 5,
        "Name": "Hostplus",
        "State": "VIC",
        "Gross_Turnover_AUD": 13109016000,
        "ABBT_AUD": 12881368000,
        "ABAT_AUD": 12952440000,
        "Gross_Assets_AUD": 136233269000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 6,
        "Name": "Construction & Building Superannuation (CBUS)",
        "State": "VIC",
        "Gross_Turnover_AUD": 10526111000,
        "ABBT_AUD": 9738345000,
        "ABAT_AUD": 9168420000,
        "Gross_Assets_AUD": 106026769000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 7,
        "Name": "Health Employee's Superannuation Trust Australia (HESTA)",
        "State": "VIC",
        "Gross_Turnover_AUD": 10052150000,
        "ABBT_AUD": 9554500000,
        "ABAT_AUD": 8787708000,
        "Gross_Assets_AUD": 100042105000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 8,
        "Name": "Retail Employee's Superannuation Trust (REST)",
        "State": "NSW",
        "Gross_Turnover_AUD": 9846000000,
        "ABBT_AUD": 9152000000,
        "ABAT_AUD": 8519000000,
        "Gross_Assets_AUD": 101612000000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 9,
        "Name": "CareSuper",
        "State": "VIC",
        "Gross_Turnover_AUD": 4729026000,
        "ABBT_AUD": 4465749000,
        "ABAT_AUD": 4149966000,
        "Gross_Assets_AUD": 61145021000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 10,
        "Name": "Togethr (Equipsuper & Catholic Super)",
        "State": "VIC",
        "Gross_Turnover_AUD": 3835908000,
        "ABBT_AUD": 3685429000,
        "ABAT_AUD": 3458806000,
        "Gross_Assets_AUD": 38150982000,
        "Source_Page": SOURCE_PAGE,
    },
]


assets_data = [
    {
        "Rank": 1,
        "Name": "AustralianSuper",
        "State": "VIC",
        "Gross_Assets_AUD": 412301000000,
        "Liabilities_AUD": 23004000000,
        "Equity_AUD": 389297000000,
        "Members": 3670000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 2,
        "Name": "Australian Retirement Trust",
        "State": "QLD",
        "Gross_Assets_AUD": 363649000000,
        "Liabilities_AUD": 12955000000,
        "Equity_AUD": 350694000000,
        "Members": 2450000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 3,
        "Name": "Aware Super",
        "State": "NSW",
        "Gross_Assets_AUD": 206801000000,
        "Liabilities_AUD": 6494000000,
        "Equity_AUD": 200307000000,
        "Members": 1240000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 4,
        "Name": "UniSuper",
        "State": "VIC",
        "Gross_Assets_AUD": 162298000000,
        "Liabilities_AUD": 4328000000,
        "Equity_AUD": 157970000000,
        "Members": 705800,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 5,
        "Name": "Hostplus",
        "State": "VIC",
        "Gross_Assets_AUD": 136233269000,
        "Liabilities_AUD": 1685571000,
        "Equity_AUD": 134547698000,
        "Members": 1870000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 6,
        "Name": "Construction & Building Superannuation (CBUS)",
        "State": "VIC",
        "Gross_Assets_AUD": 106026769000,
        "Liabilities_AUD": 3637310000,
        "Equity_AUD": 102389459000,
        "Members": 913500,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 7,
        "Name": "Retail Employee's Superannuation Trust (REST)",
        "State": "NSW",
        "Gross_Assets_AUD": 101612000000,
        "Liabilities_AUD": 2962000000,
        "Equity_AUD": 98650000000,
        "Members": 2150000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 8,
        "Name": "Health Employee's Superannuation Trust Australia (HESTA)",
        "State": "VIC",
        "Gross_Assets_AUD": 100042105000,
        "Liabilities_AUD": 3313285000,
        "Equity_AUD": 96728820000,
        "Members": 1100000,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 9,
        "Name": "CareSuper",
        "State": "VIC",
        "Gross_Assets_AUD": 61145021000,
        "Liabilities_AUD": 2302232000,
        "Equity_AUD": 58842789000,
        "Members": 605100,
        "Source_Page": SOURCE_PAGE,
    },
    {
        "Rank": 10,
        "Name": "Togethr (Equipsuper & Catholic Super)",
        "State": "VIC",
        "Gross_Assets_AUD": 38150982000,
        "Liabilities_AUD": 1233174000,
        "Equity_AUD": 36917808000,
        "Members": 142900,
        "Source_Page": SOURCE_PAGE,
    },
]


turnover_df = pd.DataFrame(turnover_data)
assets_df = pd.DataFrame(assets_data)


def validate():
    assert len(turnover_df) == 10
    assert len(assets_df) == 10

    assert turnover_df["Rank"].tolist() == list(range(1, 11))
    assert assets_df["Rank"].tolist() == list(range(1, 11))

    assert turnover_df["Rank"].is_unique
    assert assets_df["Rank"].is_unique

    assert set(turnover_df["Name"]) == set(assets_df["Name"])

    # Gross assets should agree between both source tables.
    turnover_assets = (
        turnover_df[["Name", "Gross_Assets_AUD"]]
        .set_index("Name")
        .sort_index()
    )

    asset_assets = (
        assets_df[["Name", "Gross_Assets_AUD"]]
        .set_index("Name")
        .sort_index()
    )

    assert turnover_assets.equals(asset_assets)

    # Accounting identity in the assets table.
    assert (
        assets_df["Gross_Assets_AUD"]
        == assets_df["Liabilities_AUD"] + assets_df["Equity_AUD"]
    ).all()

    # Source ranking checks.
    assert turnover_df.loc[turnover_df["Rank"] == 7, "Name"].iloc[0].startswith(
        "Health Employee"
    )
    assert turnover_df.loc[turnover_df["Rank"] == 8, "Name"].iloc[0].startswith(
        "Retail Employee"
    )

    assert assets_df.loc[assets_df["Rank"] == 7, "Name"].iloc[0].startswith(
        "Retail Employee"
    )
    assert assets_df.loc[assets_df["Rank"] == 8, "Name"].iloc[0].startswith(
        "Health Employee"
    )

    print("Turnover Top 10 structure: PASS")
    print("Assets Top 10 structure: PASS")
    print("Organisation sets match: PASS")
    print("Gross assets cross-table check: PASS")
    print("Assets = liabilities + equity: PASS")
    print("Turnover and asset ranking differences preserved: PASS")


def export():
    turnover_df.to_csv(TURNOVER_CSV, index=False)
    assets_df.to_csv(ASSETS_CSV, index=False)

    notes_df = pd.DataFrame(
        [
            {
                "Source_Page": SOURCE_PAGE,
                "Note": "ABBT = allocation of benefits before tax."
            },
            {
                "Source_Page": SOURCE_PAGE,
                "Note": "ABAT = allocation of benefits after tax."
            },
            {
                "Source_Page": SOURCE_PAGE,
                "Note": "All monetary values are reported in AUD."
            },
            {
                "Source_Page": SOURCE_PAGE,
                "Note": "Member values displayed in millions in the source were converted to whole-member numeric values."
            },
        ]
    )

    with pd.ExcelWriter(EXCEL_FILE, engine="openpyxl") as writer:
        turnover_df.to_excel(
            writer,
            sheet_name="Top10 Turnover",
            index=False,
        )
        assets_df.to_excel(
            writer,
            sheet_name="Top10 Assets",
            index=False,
        )
        notes_df.to_excel(
            writer,
            sheet_name="Notes",
            index=False,
        )

    print()
    print(f"Created: {TURNOVER_CSV}")
    print(f"Created: {ASSETS_CSV}")
    print(f"Created: {EXCEL_FILE}")


def main():
    validate()
    export()

    print()
    print(f"Turnover rows: {len(turnover_df)}")
    print(f"Assets rows: {len(assets_df)}")
    print()
    print("SUPERANNUATION TOP 10 EXTRACTION COMPLETE")


if __name__ == "__main__":
    main()
