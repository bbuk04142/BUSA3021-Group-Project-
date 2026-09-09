from pathlib import Path
import pandas as pd

DATA_DIR = Path("persona3/NME/data/superannuation")

TURNOVER_CSV = DATA_DIR / "nme_superannuation_top10_turnover_2024_25.csv"
ASSETS_CSV = DATA_DIR / "nme_superannuation_top10_assets_2024_25.csv"
EXCEL_FILE = DATA_DIR / "nme_superannuation_top10_2024_25.xlsx"

EXPECTED_FILES = [
    TURNOVER_CSV,
    ASSETS_CSV,
    EXCEL_FILE,
]


def check(condition, message):
    if condition:
        print(f"{message}: PASS")
    else:
        raise AssertionError(f"{message}: FAIL")


def main():
    # 1. File existence
    check(
        all(path.exists() for path in EXPECTED_FILES),
        "All 3 expected output files exist",
    )

    # 2. Read exported CSVs
    turnover_df = pd.read_csv(TURNOVER_CSV)
    assets_df = pd.read_csv(ASSETS_CSV)

    # 3. Expected schemas
    expected_turnover_columns = [
        "Rank",
        "Name",
        "State",
        "Gross_Turnover_AUD",
        "ABBT_AUD",
        "ABAT_AUD",
        "Gross_Assets_AUD",
        "Source_Page",
    ]

    expected_assets_columns = [
        "Rank",
        "Name",
        "State",
        "Gross_Assets_AUD",
        "Liabilities_AUD",
        "Equity_AUD",
        "Members",
        "Source_Page",
    ]

    check(
        turnover_df.columns.tolist() == expected_turnover_columns,
        "Turnover CSV schema",
    )

    check(
        assets_df.columns.tolist() == expected_assets_columns,
        "Assets CSV schema",
    )

    # 4. Row count and rank checks
    check(
        len(turnover_df) == 10,
        "Turnover CSV row count",
    )

    check(
        len(assets_df) == 10,
        "Assets CSV row count",
    )

    check(
        turnover_df["Rank"].tolist() == list(range(1, 11)),
        "Turnover ranks 1-10",
    )

    check(
        assets_df["Rank"].tolist() == list(range(1, 11)),
        "Assets ranks 1-10",
    )

    # 5. Source page
    check(
        (turnover_df["Source_Page"] == 44).all(),
        "Turnover source page = 44",
    )

    check(
        (assets_df["Source_Page"] == 44).all(),
        "Assets source page = 44",
    )

    # 6. Organisation sets
    check(
        set(turnover_df["Name"]) == set(assets_df["Name"]),
        "Organisation sets match across both tables",
    )

    # 7. Selected turnover source values
    australian_super = turnover_df.loc[
        turnover_df["Name"] == "AustralianSuper"
    ].iloc[0]

    check(
        australian_super["Rank"] == 1
        and australian_super["State"] == "VIC"
        and australian_super["Gross_Turnover_AUD"] == 37179000000
        and australian_super["ABBT_AUD"] == 35500000000
        and australian_super["ABAT_AUD"] == 33385000000
        and australian_super["Gross_Assets_AUD"] == 412301000000,
        "AustralianSuper turnover-table source values",
    )

    tog = turnover_df.loc[
        turnover_df["Name"] == "Togethr (Equipsuper & Catholic Super)"
    ].iloc[0]

    check(
        tog["Rank"] == 10
        and tog["Gross_Turnover_AUD"] == 3835908000
        and tog["Gross_Assets_AUD"] == 38150982000,
        "Togethr turnover-table source values",
    )

    # 8. Selected assets-table source values
    art = assets_df.loc[
        assets_df["Name"] == "Australian Retirement Trust"
    ].iloc[0]

    check(
        art["Rank"] == 2
        and art["State"] == "QLD"
        and art["Gross_Assets_AUD"] == 363649000000
        and art["Liabilities_AUD"] == 12955000000
        and art["Equity_AUD"] == 350694000000
        and art["Members"] == 2450000,
        "Australian Retirement Trust assets-table source values",
    )

    caresuper = assets_df.loc[
        assets_df["Name"] == "CareSuper"
    ].iloc[0]

    check(
        caresuper["Rank"] == 9
        and caresuper["Gross_Assets_AUD"] == 61145021000
        and caresuper["Liabilities_AUD"] == 2302232000
        and caresuper["Equity_AUD"] == 58842789000
        and caresuper["Members"] == 605100,
        "CareSuper assets-table source values",
    )

    # 9. Cross-table gross-assets verification
    turnover_assets = (
        turnover_df[["Name", "Gross_Assets_AUD"]]
        .set_index("Name")
        .sort_index()
    )

    assets_assets = (
        assets_df[["Name", "Gross_Assets_AUD"]]
        .set_index("Name")
        .sort_index()
    )

    check(
        turnover_assets.equals(assets_assets),
        "Gross assets match across both source tables",
    )

    # 10. Accounting identity
    check(
        (
            assets_df["Gross_Assets_AUD"]
            == assets_df["Liabilities_AUD"] + assets_df["Equity_AUD"]
        ).all(),
        "Gross assets = liabilities + equity",
    )

    # 11. Ranking difference between REST and HESTA
    turnover_rank_7 = turnover_df.loc[
        turnover_df["Rank"] == 7, "Name"
    ].iloc[0]

    turnover_rank_8 = turnover_df.loc[
        turnover_df["Rank"] == 8, "Name"
    ].iloc[0]

    assets_rank_7 = assets_df.loc[
        assets_df["Rank"] == 7, "Name"
    ].iloc[0]

    assets_rank_8 = assets_df.loc[
        assets_df["Rank"] == 8, "Name"
    ].iloc[0]

    check(
        turnover_rank_7.startswith("Health Employee")
        and turnover_rank_8.startswith("Retail Employee")
        and assets_rank_7.startswith("Retail Employee")
        and assets_rank_8.startswith("Health Employee"),
        "REST/HESTA ranking difference preserved",
    )

    # 12. Excel workbook verification
    workbook = pd.ExcelFile(EXCEL_FILE)

    expected_sheets = [
        "Top10 Turnover",
        "Top10 Assets",
        "Notes",
    ]

    check(
        workbook.sheet_names == expected_sheets,
        "Excel workbook sheets",
    )

    excel_turnover = pd.read_excel(
        EXCEL_FILE,
        sheet_name="Top10 Turnover",
    )

    excel_assets = pd.read_excel(
        EXCEL_FILE,
        sheet_name="Top10 Assets",
    )

    notes_df = pd.read_excel(
        EXCEL_FILE,
        sheet_name="Notes",
    )

    check(
        len(excel_turnover) == 10,
        "Excel turnover row count",
    )

    check(
        len(excel_assets) == 10,
        "Excel assets row count",
    )

    check(
        len(notes_df) == 4,
        "Excel notes row count",
    )

    print()
    print(f"Turnover rows: {len(turnover_df)}")
    print(f"Assets rows: {len(assets_df)}")
    print(f"Excel sheets: {len(workbook.sheet_names)}")
    print()
    print("FINAL SUPERANNUATION DATA VERIFICATION: PASS")
    print("READY FOR GIT REVIEW")


if __name__ == "__main__":
    main()
