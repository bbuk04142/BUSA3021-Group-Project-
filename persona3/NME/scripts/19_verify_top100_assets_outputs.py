from pathlib import Path
import pandas as pd

DATA_DIR = Path("persona3/NME/data/top100")

ASSETS_CSV = DATA_DIR / "nme_top100_assets_2024_25.csv"
QUALITY_CSV = DATA_DIR / "nme_top100_assets_data_quality_notes_2024_25.csv"
EXCEL_FILE = DATA_DIR / "nme_top100_assets_2024_25.xlsx"

EXPECTED_FILES = [
    ASSETS_CSV,
    QUALITY_CSV,
    EXCEL_FILE,
]


def check(condition, message):
    if condition:
        print(f"{message}: PASS")
    else:
        raise AssertionError(
            f"{message}: FAIL"
        )


def get_row(df, rank):
    result = df.loc[
        df["Rank"] == rank
    ]

    check(
        len(result) == 1,
        f"Rank {rank} exists exactly once",
    )

    return result.iloc[0]


def main():
    print("=" * 90)
    print("NME TOP 100 BY ASSETS - FINAL OUTPUT VERIFICATION")
    print("=" * 90)
    print()

    # ------------------------------------------------------------
    # 1. File existence
    # ------------------------------------------------------------
    check(
        all(
            path.exists()
            for path in EXPECTED_FILES
        ),
        "All 3 expected output files exist",
    )

    # ------------------------------------------------------------
    # 2. Read exported files from disk
    # ------------------------------------------------------------
    assets_df = pd.read_csv(
        ASSETS_CSV
    )

    quality_df = pd.read_csv(
        QUALITY_CSV
    )

    # ------------------------------------------------------------
    # 3. Schema checks
    # ------------------------------------------------------------
    expected_assets_columns = [
        "Rank",
        "Name",
        "State",
        "Gross_Assets_AUD",
        "Liabilities_AUD",
        "Equity_AUD",
        "Source_Page",
    ]

    expected_quality_columns = [
        "Rank",
        "Name",
        "Issue_Type",
        "Source_Observation",
        "Treatment",
        "Source_Page",
    ]

    check(
        assets_df.columns.tolist()
        == expected_assets_columns,
        "Assets CSV schema",
    )

    check(
        quality_df.columns.tolist()
        == expected_quality_columns,
        "Data-quality CSV schema",
    )

    # ------------------------------------------------------------
    # 4. Core structure
    # ------------------------------------------------------------
    check(
        len(assets_df) == 100,
        "Top 100 row count",
    )

    check(
        assets_df["Rank"].tolist()
        == list(range(1, 101)),
        "Ranks exactly 1-100",
    )

    check(
        not assets_df["Rank"].duplicated().any(),
        "No duplicate ranks",
    )

    expected_page_counts = {
        45: 36,
        46: 35,
        47: 29,
    }

    actual_page_counts = (
        assets_df["Source_Page"]
        .value_counts()
        .sort_index()
        .to_dict()
    )

    check(
        actual_page_counts
        == expected_page_counts,
        "Source-page row counts",
    )

    check(
        assets_df[
            "Gross_Assets_AUD"
        ].is_monotonic_decreasing,
        "Gross assets descending order",
    )

    # ------------------------------------------------------------
    # 5. Selected source-value checks - page 45
    # ------------------------------------------------------------
    rank1 = get_row(
        assets_df,
        1,
    )

    check(
        rank1["Name"]
        == "People First Bank"
        and rank1["State"] == "QLD"
        and rank1["Gross_Assets_AUD"]
        == 25330500000
        and rank1["Liabilities_AUD"]
        == 23842900000
        and rank1["Equity_AUD"]
        == 1487600000
        and rank1["Source_Page"] == 45,
        "Rank 1 People First Bank source values",
    )

    rank18 = get_row(
        assets_df,
        18,
    )

    check(
        rank18["Name"] == "HCF"
        and rank18["State"] == "NSW"
        and rank18["Gross_Assets_AUD"]
        == 3383854000
        and rank18["Liabilities_AUD"]
        == 891686000
        and rank18["Equity_AUD"]
        == 2492168000,
        "Rank 18 HCF source values",
    )

    rank36 = get_row(
        assets_df,
        36,
    )

    check(
        rank36["Name"]
        == "Common Equity Housing Limited (CEHL)"
        and rank36["State"] == "VIC"
        and rank36["Gross_Assets_AUD"]
        == 1175419029
        and rank36["Liabilities_AUD"]
        == 96582360
        and rank36["Equity_AUD"]
        == 1078890669,
        "Rank 36 wrapped-name source values",
    )

    # ------------------------------------------------------------
    # 6. Selected source-value checks - page 46
    # ------------------------------------------------------------
    rank37 = get_row(
        assets_df,
        37,
    )

    check(
        rank37["Name"]
        == "Futurity Investment Group"
        and rank37["State"] == "VIC"
        and rank37["Gross_Assets_AUD"]
        == 1130017000
        and rank37["Liabilities_AUD"]
        == 1032008000
        and rank37["Equity_AUD"]
        == 98009000
        and rank37["Source_Page"] == 46,
        "Rank 37 Futurity Investment Group source values",
    )

    rank50 = get_row(
        assets_df,
        50,
    )

    check(
        rank50["Name"]
        == "Medical Indemnity Protection Society (MIPS)"
        and rank50["State"] == "VIC"
        and rank50["Gross_Assets_AUD"]
        == 625521000
        and rank50["Liabilities_AUD"]
        == 305436000
        and rank50["Equity_AUD"]
        == 320084000,
        "Rank 50 wrapped-name source values",
    )

    rank53 = get_row(
        assets_df,
        53,
    )

    check(
        rank53["Name"]
        == "Goulburn Murray Credit Union (GMCU)"
        and rank53["State"] == "VIC"
        and rank53["Gross_Assets_AUD"]
        == 590987839,
        "Rank 53 wrapped-name source values",
    )

    rank57 = get_row(
        assets_df,
        57,
    )

    check(
        rank57["Name"]
        == "CBHS Health Fund"
        and rank57["Gross_Assets_AUD"]
        == 564598000
        and rank57["Liabilities_AUD"]
        == 564598000
        and rank57["Equity_AUD"]
        == 405977000,
        "Rank 57 source discrepancy preserved",
    )

    # ------------------------------------------------------------
    # 7. Selected source-value checks - page 47
    # ------------------------------------------------------------
    rank72 = get_row(
        assets_df,
        72,
    )

    check(
        rank72["Name"]
        == "Laboratories Credit Union (LCU)"
        and rank72["State"] == "NSW"
        and rank72["Gross_Assets_AUD"]
        == 312953769
        and rank72["Source_Page"] == 47,
        "Rank 72 Laboratories Credit Union source values",
    )

    rank79 = get_row(
        assets_df,
        79,
    )

    check(
        rank79["Name"]
        == "Dnister Ukrainian Credit Co-operative"
        and rank79["State"] == "VIC",
        "Rank 79 wrapped name preserved",
    )

    rank82 = get_row(
        assets_df,
        82,
    )

    check(
        rank82["Name"]
        == (
            "International Buddhist Association "
            "of Australia Co-operative"
        ),
        "Rank 82 wrapped name preserved",
    )

    rank83 = get_row(
        assets_df,
        83,
    )

    check(
        rank83["Name"]
        == "Coleambally Irrigation Co-operative",
        "Rank 83 wrapped name preserved",
    )

    rank86 = get_row(
        assets_df,
        86,
    )

    check(
        rank86["Name"] == "Unimutual"
        and rank86["Gross_Assets_AUD"]
        == 224023684
        and pd.isna(
            rank86["Liabilities_AUD"]
        )
        and pd.isna(
            rank86["Equity_AUD"]
        ),
        "Rank 86 missing source values preserved",
    )

    rank87 = get_row(
        assets_df,
        87,
    )

    check(
        rank87["Name"]
        == (
            "National Aboriginal Community "
            "Controlled Health Organisation"
        )
        and rank87["State"] == "ACT",
        "Rank 87 wrapped name preserved",
    )

    rank97 = get_row(
        assets_df,
        97,
    )

    check(
        rank97["Name"]
        == (
            "Arnhem Land Progress Aboriginal "
            "Corporation"
        )
        and rank97["State"] == "NT",
        "Rank 97 wrapped name preserved",
    )

    rank98 = get_row(
        assets_df,
        98,
    )

    check(
        rank98["Name"]
        == (
            "Australian Air Pilots Mutual Benefit "
            "Fund"
        ),
        "Rank 98 wrapped name preserved",
    )

    rank99 = get_row(
        assets_df,
        99,
    )

    check(
        rank99["Name"]
        == "Geraldton Fishermen's Co-operative"
        and rank99["State"] == "WA",
        "Rank 99 wrapped name preserved",
    )

    rank100 = get_row(
        assets_df,
        100,
    )

    check(
        rank100["Name"]
        == "Cairns Bank"
        and rank100["State"] == "QLD"
        and rank100["Gross_Assets_AUD"]
        == 148041706
        and rank100["Liabilities_AUD"]
        == 136103048
        and rank100["Equity_AUD"]
        == 11938658,
        "Rank 100 Cairns Bank source values",
    )

    # ------------------------------------------------------------
    # 8. Data-quality observation verification
    # ------------------------------------------------------------
    expected_quality_ranks = {
        4,
        17,
        36,
        50,
        57,
        78,
        86,
        89,
    }

    actual_quality_ranks = set(
        quality_df["Rank"].astype(int)
    )

    check(
        len(quality_df) == 8,
        "Data-quality observation count = 8",
    )

    check(
        actual_quality_ranks
        == expected_quality_ranks,
        "Expected data-quality ranks",
    )

    missing_note = quality_df.loc[
        quality_df["Rank"] == 86
    ].iloc[0]

    check(
        missing_note["Issue_Type"]
        == "Missing source value"
        and "Liabilities"
        in missing_note["Source_Observation"]
        and "Equity"
        in missing_note["Source_Observation"],
        "Rank 86 missing-value note",
    )

    discrepancy_notes = quality_df.loc[
        quality_df["Rank"] != 86
    ]

    check(
        (
            discrepancy_notes[
                "Issue_Type"
            ]
            == "Accounting identity discrepancy"
        ).all(),
        "Accounting discrepancy note types",
    )

    check(
        quality_df[
            "Treatment"
        ].str.contains(
            "No correction",
            case=False,
            na=False,
        ).sum()
        == 7,
        "Seven discrepancy values retained without correction",
    )

    check(
        "No value was inferred or imputed"
        in missing_note["Treatment"],
        "Missing values retained without imputation",
    )

    # ------------------------------------------------------------
    # 9. Recalculate accounting discrepancies
    # ------------------------------------------------------------
    complete_rows = assets_df.dropna(
        subset=[
            "Liabilities_AUD",
            "Equity_AUD",
        ]
    ).copy()

    complete_rows[
        "Calculated_Assets"
    ] = (
        complete_rows[
            "Liabilities_AUD"
        ]
        + complete_rows[
            "Equity_AUD"
        ]
    )

    complete_rows[
        "Difference"
    ] = (
        complete_rows[
            "Gross_Assets_AUD"
        ]
        - complete_rows[
            "Calculated_Assets"
        ]
    )

    recalculated_discrepancy_ranks = set(
        complete_rows.loc[
            complete_rows[
                "Difference"
            ] != 0,
            "Rank",
        ].astype(int)
    )

    check(
        recalculated_discrepancy_ranks
        == {
            4,
            17,
            36,
            50,
            57,
            78,
            89,
        },
        "Recalculated accounting discrepancy ranks",
    )

    # ------------------------------------------------------------
    # 10. Excel workbook verification
    # ------------------------------------------------------------
    workbook = pd.ExcelFile(
        EXCEL_FILE
    )

    expected_sheets = [
        "Top100 Assets",
        "Data Quality Notes",
        "Source Notes",
    ]

    check(
        workbook.sheet_names
        == expected_sheets,
        "Excel workbook sheets",
    )

    excel_assets = pd.read_excel(
        EXCEL_FILE,
        sheet_name="Top100 Assets",
    )

    excel_quality = pd.read_excel(
        EXCEL_FILE,
        sheet_name="Data Quality Notes",
    )

    source_notes = pd.read_excel(
        EXCEL_FILE,
        sheet_name="Source Notes",
    )

    check(
        len(excel_assets) == 100,
        "Excel Top100 Assets row count",
    )

    check(
        len(excel_quality) == 8,
        "Excel Data Quality Notes row count",
    )

    check(
        len(source_notes) == 3,
        "Excel Source Notes row count",
    )

    check(
        excel_assets[
            expected_assets_columns
        ].equals(
            assets_df[
                expected_assets_columns
            ]
        ),
        "Excel and CSV Top100 data match",
    )

    # ------------------------------------------------------------
    # Final summary
    # ------------------------------------------------------------
    print()
    print(
        f"Top100 rows: "
        f"{len(assets_df)}"
    )
    print(
        f"Data-quality observations: "
        f"{len(quality_df)}"
    )
    print(
        f"Excel sheets: "
        f"{len(workbook.sheet_names)}"
    )
    print()
    print(
        "FINAL TOP 100 ASSETS DATA VERIFICATION: PASS"
    )
    print(
        "READY FOR GIT REVIEW"
    )


if __name__ == "__main__":
    main()
