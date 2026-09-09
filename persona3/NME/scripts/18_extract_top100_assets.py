from pathlib import Path
import re
import pandas as pd
import pdfplumber

PDF_PATH = Path("persona3/NME/RAW/NME-Report-2026.pdf")
OUTPUT_DIR = Path("persona3/NME/data/top100")

ASSETS_CSV = OUTPUT_DIR / "nme_top100_assets_2024_25.csv"
QUALITY_CSV = OUTPUT_DIR / "nme_top100_assets_data_quality_notes_2024_25.csv"
EXCEL_FILE = OUTPUT_DIR / "nme_top100_assets_2024_25.xlsx"

TARGET_PAGES = [45, 46, 47]

STATE_CODES = {
    "NSW",
    "VIC",
    "QLD",
    "SA",
    "WA",
    "TAS",
    "NT",
    "ACT",
}

ROW_PATTERN = re.compile(
    r"^(\d{1,3})\s+"
    r"(.+?)\s+"
    r"(NSW|VIC|QLD|SA|WA|TAS|NT|ACT)\s+"
    r"(\$[\d,]+)"
    r"(?:\s+(\$[\d,]+))?"
    r"(?:\s+(\$[\d,]+))?"
    r"$"
)


def money_to_int(value):
    if value is None:
        return pd.NA

    return int(
        value.replace("$", "").replace(",", "")
    )


def clean_line(line):
    return " ".join(line.strip().split())


def should_ignore_line(line):
    if not line:
        return True

    if line.isdigit():
        return True

    if line.startswith(
        "Australian Top 100 CMEs by gross assets"
    ):
        return True

    if line.startswith(
        "(excluding superannuation funds)"
    ):
        return True

    if line.startswith(
        "Rank Name State Gross assets"
    ):
        return True

    return False


def parse_page(page, page_number):
    text = page.extract_text(
        x_tolerance=2,
        y_tolerance=2,
    )

    if not text:
        raise ValueError(
            f"No text extracted from page {page_number}"
        )

    lines = [
        clean_line(line)
        for line in text.splitlines()
    ]

    rows = []
    current_row = None

    for line in lines:
        if line.startswith("Notes to Tables:"):
            break

        if should_ignore_line(line):
            continue

        match = ROW_PATTERN.match(line)

        if match:
            if current_row is not None:
                rows.append(current_row)

            rank = int(match.group(1))
            name = match.group(2)
            state = match.group(3)

            gross_assets = money_to_int(
                match.group(4)
            )

            liabilities = money_to_int(
                match.group(5)
            )

            equity = money_to_int(
                match.group(6)
            )

            current_row = {
                "Rank": rank,
                "Name": name,
                "State": state,
                "Gross_Assets_AUD": gross_assets,
                "Liabilities_AUD": liabilities,
                "Equity_AUD": equity,
                "Source_Page": page_number,
            }

        else:
            # Continuation lines are used for names
            # that wrap onto a second PDF line.
            if current_row is not None:
                current_row["Name"] = (
                    current_row["Name"]
                    + " "
                    + line
                )

    if current_row is not None:
        rows.append(current_row)

    return rows


def build_quality_notes(df):
    notes = []

    for _, row in df.iterrows():
        rank = int(row["Rank"])
        name = row["Name"]
        page = int(row["Source_Page"])

        gross_assets = row["Gross_Assets_AUD"]
        liabilities = row["Liabilities_AUD"]
        equity = row["Equity_AUD"]

        if pd.isna(liabilities) or pd.isna(equity):
            missing_fields = []

            if pd.isna(liabilities):
                missing_fields.append("Liabilities")

            if pd.isna(equity):
                missing_fields.append("Equity")

            notes.append(
                {
                    "Rank": rank,
                    "Name": name,
                    "Issue_Type": "Missing source value",
                    "Source_Observation": (
                        "The PDF provides Gross Assets but does not "
                        "display values for: "
                        + ", ".join(missing_fields)
                        + "."
                    ),
                    "Treatment": (
                        "Missing values retained as blank/NA. "
                        "No value was inferred or imputed."
                    ),
                    "Source_Page": page,
                }
            )

            continue

        calculated_assets = (
            int(liabilities)
            + int(equity)
        )

        difference = (
            int(gross_assets)
            - calculated_assets
        )

        if difference != 0:
            notes.append(
                {
                    "Rank": rank,
                    "Name": name,
                    "Issue_Type": (
                        "Accounting identity discrepancy"
                    ),
                    "Source_Observation": (
                        f"Gross Assets = {int(gross_assets):,}; "
                        f"Liabilities + Equity = "
                        f"{calculated_assets:,}; "
                        f"difference = {difference:,} AUD."
                    ),
                    "Treatment": (
                        "All values preserved exactly as displayed "
                        "in the NME Report 2026. No correction was "
                        "made."
                    ),
                    "Source_Page": page,
                }
            )

    return pd.DataFrame(
        notes,
        columns=[
            "Rank",
            "Name",
            "Issue_Type",
            "Source_Observation",
            "Treatment",
            "Source_Page",
        ],
    )


def main():
    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"PDF not found: {PDF_PATH}"
        )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    all_rows = []

    with pdfplumber.open(PDF_PATH) as pdf:
        print("=" * 90)
        print("NME TOP 100 BY ASSETS - EXTRACTION")
        print("=" * 90)
        print()

        for page_number in TARGET_PAGES:
            page = pdf.pages[
                page_number - 1
            ]

            page_rows = parse_page(
                page,
                page_number,
            )

            print(
                f"Page {page_number}: "
                f"{len(page_rows)} rows extracted"
            )

            if page_rows:
                print(
                    f"  Rank range: "
                    f"{page_rows[0]['Rank']}–"
                    f"{page_rows[-1]['Rank']}"
                )

            all_rows.extend(
                page_rows
            )

    df = pd.DataFrame(
        all_rows,
        columns=[
            "Rank",
            "Name",
            "State",
            "Gross_Assets_AUD",
            "Liabilities_AUD",
            "Equity_AUD",
            "Source_Page",
        ],
    )

    # Use nullable integer types so source blanks
    # can remain genuinely missing.
    for column in [
        "Rank",
        "Gross_Assets_AUD",
        "Liabilities_AUD",
        "Equity_AUD",
        "Source_Page",
    ]:
        df[column] = df[column].astype(
            "Int64"
        )

    # ------------------------------------------------------------
    # Structural validation
    # ------------------------------------------------------------
    expected_ranks = list(
        range(1, 101)
    )

    actual_ranks = (
        df["Rank"]
        .astype(int)
        .tolist()
    )

    if len(df) != 100:
        raise AssertionError(
            f"Expected 100 rows, found {len(df)}"
        )

    if actual_ranks != expected_ranks:
        raise AssertionError(
            "Rank sequence is not exactly 1-100."
        )

    if df["Rank"].duplicated().any():
        raise AssertionError(
            "Duplicate ranks detected."
        )

    expected_page_counts = {
        45: 36,
        46: 35,
        47: 29,
    }

    actual_page_counts = (
        df["Source_Page"]
        .value_counts()
        .sort_index()
        .to_dict()
    )

    if actual_page_counts != expected_page_counts:
        raise AssertionError(
            "Unexpected page row counts: "
            f"{actual_page_counts}"
        )

    if not df["State"].isin(
        STATE_CODES
    ).all():
        raise AssertionError(
            "Unexpected State value detected."
        )

    if not df[
        "Gross_Assets_AUD"
    ].is_monotonic_decreasing:
        raise AssertionError(
            "Gross Assets are not in descending rank order."
        )

    # ------------------------------------------------------------
    # Data-quality checks
    # ------------------------------------------------------------
    quality_df = build_quality_notes(
        df
    )

    # ------------------------------------------------------------
    # Source notes from page 47
    # ------------------------------------------------------------
    source_notes_df = pd.DataFrame(
        [
            {
                "Note_ID": 1,
                "Note": (
                    "This list contains businesses ranked by total "
                    "assets, not turnover, and includes several firms "
                    "that did not appear in the Top 100 lists by "
                    "turnover (Appendix A), while some firms listed "
                    "there do not appear in this list."
                ),
                "Source_Page": 47,
            },
            {
                "Note_ID": 2,
                "Note": (
                    "Financial information was sourced in most cases "
                    "from company annual reports and, where unavailable, "
                    "from IBISWorld industry reports. The report notes "
                    "that despite care taken to ensure accuracy, some "
                    "information may be incorrect."
                ),
                "Source_Page": 47,
            },
            {
                "Note_ID": 3,
                "Note": (
                    "Superannuation funds are excluded from this "
                    "Top 100 by gross assets table."
                ),
                "Source_Page": 45,
            },
        ]
    )

    # ------------------------------------------------------------
    # Export CSV files
    # ------------------------------------------------------------
    df.to_csv(
        ASSETS_CSV,
        index=False,
    )

    quality_df.to_csv(
        QUALITY_CSV,
        index=False,
    )

    # ------------------------------------------------------------
    # Export Excel workbook
    # ------------------------------------------------------------
    with pd.ExcelWriter(
        EXCEL_FILE,
        engine="openpyxl",
    ) as writer:
        df.to_excel(
            writer,
            sheet_name="Top100 Assets",
            index=False,
        )

        quality_df.to_excel(
            writer,
            sheet_name="Data Quality Notes",
            index=False,
        )

        source_notes_df.to_excel(
            writer,
            sheet_name="Source Notes",
            index=False,
        )

    # ------------------------------------------------------------
    # Console validation summary
    # ------------------------------------------------------------
    print()
    print("Top 100 row count: PASS")
    print("Ranks 1-100: PASS")
    print("No duplicate ranks: PASS")
    print("Page row counts: PASS")
    print("State codes: PASS")
    print("Gross assets descending order: PASS")
    print()

    print(
        f"Total data-quality observations: "
        f"{len(quality_df)}"
    )

    if quality_df.empty:
        print(
            "No accounting or missing-value "
            "issues detected."
        )
    else:
        print()

        for _, note in quality_df.iterrows():
            print(
                f"Rank {int(note['Rank'])} - "
                f"{note['Name']}"
            )
            print(
                f"  Issue: "
                f"{note['Issue_Type']}"
            )
            print(
                f"  {note['Source_Observation']}"
            )
            print()

    print(
        f"Created: {ASSETS_CSV}"
    )
    print(
        f"Created: {QUALITY_CSV}"
    )
    print(
        f"Created: {EXCEL_FILE}"
    )

    print()
    print(f"Total rows: {len(df)}")
    print(
        f"Data-quality note rows: "
        f"{len(quality_df)}"
    )
    print()
    print(
        "TOP 100 BY ASSETS EXTRACTION COMPLETE"
    )


if __name__ == "__main__":
    main()
