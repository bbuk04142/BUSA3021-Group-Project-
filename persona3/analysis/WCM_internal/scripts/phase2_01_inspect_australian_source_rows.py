from pathlib import Path
import csv

# Script location: persona3/analysis/WCM_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
cleaned_dir = persona_dir / "WCM" / "cleaned_data"

files = (
    "wcm_top300_turnover_cleaned.csv",
    "wcm_top300_turnover_gdp_per_capita_cleaned.csv",
)

for filename in files:
    path = cleaned_dir / filename
    if not path.is_file():
        raise FileNotFoundError(f"Cleaned source not found: {path}")

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        columns = reader.fieldnames
        rows = list(reader)

    if not columns:
        raise ValueError(f"No header row: {path}")

    print("\n" + "=" * 72)
    print(f"FILE: {filename}")
    print(f"ROWS: {len(rows)}")
    print("COLUMNS:")
    for column in columns:
        print(f"  {column}")

    country_columns = [
        column for column in columns
        if "country" in column.casefold()
    ]
    name_columns = [
        column for column in columns
        if "organisation" in column.casefold()
        or "organization" in column.casefold()
    ]

    australian_rows = [
        row for row in rows
        if any(
            (row[column] or "").strip().casefold() == "australia"
            for column in country_columns
        )
    ]

    print(f"\nCOUNTRY COLUMNS: {country_columns}")
    print(f"ORGANISATION COLUMNS: {name_columns}")
    print(f"AUSTRALIAN ROWS BY COUNTRY FIELD: {len(australian_rows)}")

    for index, row in enumerate(australian_rows, start=1):
        print(f"\nAUSTRALIAN SOURCE ROW {index}")
        for column in columns:
            value = (row[column] or "").strip()
            print(f"  {column}: {value if value else '[blank]'}")

print("\nNo source or Master files were modified.")
