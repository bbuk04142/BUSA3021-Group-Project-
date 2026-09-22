from pathlib import Path
import csv

# ============================================================
# WCM PHASE 3 - STEP 01
# Raw Dataset Structure Validation
#
# Purpose:
#   Independently validate the basic structure of the two raw
#   CSV datasets created during Phase 2 before any cleaning or
#   standardisation is attempted.
#
# This script is diagnostic only.
# It does NOT modify either raw CSV.
# ============================================================

TURNOVER_PATH = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)

GDP_PATH = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv"
)

DATASETS = {
    "TURNOVER": TURNOVER_PATH,
    "GDP_PER_CAPITA": GDP_PATH,
}


def is_blank(value):
    return value is None or str(value).strip() == ""


def inspect_dataset(name, path):

    print("\n" + "=" * 88)
    print(f"DATASET: {name}")
    print("=" * 88)

    print(f"Path: {path}")
    print(f"Exists: {path.exists()}")

    if not path.exists():
        print("RESULT: FAIL - FILE NOT FOUND")
        return False

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as csv_file:

        reader = csv.DictReader(csv_file)

        fieldnames = reader.fieldnames
        records = list(reader)

    print(f"\nRows: {len(records)}")
    print(f"Columns: {len(fieldnames) if fieldnames else 0}")

    print("\nCOLUMN NAMES")

    if fieldnames:
        for number, field in enumerate(fieldnames, start=1):
            print(f"{number:>2}. {field}")

    # --------------------------------------------------------
    # Rank validation
    # --------------------------------------------------------

    ranks = []
    invalid_rank_values = []

    for row_number, record in enumerate(records, start=2):

        raw_rank = record.get("rank_2023")

        try:
            rank = int(str(raw_rank).strip())
            ranks.append(rank)

        except (TypeError, ValueError):
            invalid_rank_values.append(
                (row_number, raw_rank)
            )

    unique_ranks = set(ranks)

    missing_ranks = sorted(
        set(range(1, 301)) - unique_ranks
    )

    duplicate_ranks = sorted(
        rank
        for rank in unique_ranks
        if ranks.count(rank) > 1
    )

    print("\nRANK CHECK")
    print(f"Valid numeric ranks: {len(ranks)}")
    print(f"Unique ranks: {len(unique_ranks)}")
    print(f"Invalid rank values: {invalid_rank_values}")
    print(f"Missing ranks: {missing_ranks}")
    print(f"Duplicate ranks: {duplicate_ranks}")

    # --------------------------------------------------------
    # Completely blank rows
    # --------------------------------------------------------

    completely_blank_rows = []

    for row_number, record in enumerate(records, start=2):

        if all(
            is_blank(value)
            for value in record.values()
        ):
            completely_blank_rows.append(row_number)

    print("\nCOMPLETELY BLANK ROW CHECK")
    print(f"Completely blank rows: {completely_blank_rows}")

    # --------------------------------------------------------
    # Blank count by column
    # --------------------------------------------------------

    print("\nBLANK COUNT BY COLUMN")

    blank_counts = {}

    for field in fieldnames:

        count = sum(
            1
            for record in records
            if is_blank(record.get(field))
        )

        blank_counts[field] = count
        print(f"{field:<35} {count}")

    # --------------------------------------------------------
    # Step result
    # --------------------------------------------------------

    structure_pass = (
        len(records) == 300
        and len(ranks) == 300
        and len(unique_ranks) == 300
        and len(invalid_rank_values) == 0
        and len(missing_ranks) == 0
        and len(duplicate_ranks) == 0
        and len(completely_blank_rows) == 0
    )

    print("\nSTRUCTURE RESULT")
    print(
        f"{name}: "
        f"{'PASS' if structure_pass else 'REVIEW REQUIRED'}"
    )

    return structure_pass


print("=" * 88)
print("WCM PHASE 3 - STEP 01 - RAW DATASET STRUCTURE VALIDATION")
print("=" * 88)

results = {}

for dataset_name, dataset_path in DATASETS.items():

    results[dataset_name] = inspect_dataset(
        dataset_name,
        dataset_path
    )

print("\n" + "=" * 88)
print("PHASE 3 - STEP 01 FINAL RESULT")
print("=" * 88)

for dataset_name, result in results.items():
    print(
        f"{dataset_name:<20} "
        f"{'PASS' if result else 'REVIEW REQUIRED'}"
    )

overall_pass = all(results.values())

print(
    f"\nSTEP 01 RESULT: "
    f"{'PASS' if overall_pass else 'REVIEW REQUIRED'}"
)

print("No source data was modified.")
