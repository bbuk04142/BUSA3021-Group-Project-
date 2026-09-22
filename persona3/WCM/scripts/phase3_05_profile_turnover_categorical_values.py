from pathlib import Path
from collections import Counter, defaultdict
import csv

# ============================================================
# WCM PHASE 3 - STEP 05
# Turnover Categorical Value Profiling
#
# Purpose:
#   Profile all raw categorical values in the WCM Top 300
#   turnover dataset and identify potential formatting variants.
#
# Diagnostic only.
# No raw data is modified or standardised.
# ============================================================

CSV_PATH = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)

CATEGORICAL_FIELDS = [
    "region",
    "country",
    "economic_data_source",
    "economic_activity",
    "type",
    "employee_measure_type",
    "employee_data_source",
]


def is_blank(value):
    return value is None or str(value).strip() == ""


def normalise_for_comparison(value):
    """
    Comparison key only.

    This does NOT change source data.
    It allows us to detect values that differ only by
    case or surrounding/repeated whitespace.
    """
    return " ".join(
        str(value).strip().lower().split()
    )


print("=" * 92)
print("WCM PHASE 3 - STEP 05 - TURNOVER CATEGORICAL VALUE PROFILING")
print("=" * 92)

print(f"\nPath: {CSV_PATH}")
print(f"Exists: {CSV_PATH.exists()}")

if not CSV_PATH.exists():
    raise SystemExit("SOURCE CHECK: FAIL - CSV NOT FOUND")

with CSV_PATH.open(
    "r",
    encoding="utf-8-sig",
    newline=""
) as csv_file:

    reader = csv.DictReader(csv_file)
    records = list(reader)

print(f"Rows loaded: {len(records)}")

if len(records) != 300:
    raise SystemExit(
        f"ROW COUNT CHECK: FAIL - EXPECTED 300, FOUND {len(records)}"
    )

# ------------------------------------------------------------
# Profile each categorical field
# ------------------------------------------------------------

all_variant_groups = {}

for field in CATEGORICAL_FIELDS:

    print("\n" + "=" * 92)
    print(f"FIELD: {field}")
    print("=" * 92)

    raw_values = [
        record.get(field, "")
        for record in records
    ]

    blank_count = sum(
        1
        for value in raw_values
        if is_blank(value)
    )

    populated_values = [
        str(value).strip()
        for value in raw_values
        if not is_blank(value)
    ]

    counts = Counter(populated_values)

    print(f"Populated rows: {len(populated_values)}")
    print(f"Blank rows: {blank_count}")
    print(f"Unique raw values: {len(counts)}")

    print("\nRAW VALUE COUNTS")

    for value, count in sorted(
        counts.items(),
        key=lambda item: (-item[1], item[0].lower())
    ):
        print(f"{count:>4} | {value}")

    # --------------------------------------------------------
    # Detect case/whitespace variants
    # --------------------------------------------------------

    comparison_groups = defaultdict(list)

    for raw_value in counts:
        comparison_key = normalise_for_comparison(raw_value)
        comparison_groups[comparison_key].append(raw_value)

    variant_groups = {
        key: values
        for key, values in comparison_groups.items()
        if len(values) > 1
    }

    all_variant_groups[field] = variant_groups

    print("\nCASE / WHITESPACE VARIANT CHECK")

    if not variant_groups:
        print("None")
    else:
        for key, variants in sorted(variant_groups.items()):
            print(f"Comparison key: {key}")

            for variant in sorted(variants):
                print(
                    f"    {counts[variant]:>4} | {repr(variant)}"
                )

# ------------------------------------------------------------
# Summary
# ------------------------------------------------------------

print("\n" + "=" * 92)
print("POTENTIAL FORMATTING VARIANT SUMMARY")
print("=" * 92)

fields_with_variants = []

for field in CATEGORICAL_FIELDS:

    variant_groups = all_variant_groups[field]

    if variant_groups:
        fields_with_variants.append(field)

        print(
            f"{field}: "
            f"{len(variant_groups)} potential variant group(s)"
        )
    else:
        print(f"{field}: none")

print("\n" + "=" * 92)
print("PHASE 3 - STEP 05 FINAL RESULT")
print("=" * 92)

print(f"Rows profiled: {len(records)}")
print(
    "Fields with case/whitespace variants: "
    f"{len(fields_with_variants)}"
)

if fields_with_variants:
    print(
        "Variant fields: "
        + ", ".join(fields_with_variants)
    )
else:
    print("Variant fields: None")

print(
    "\nThis step profiles raw categories only. "
    "No category was merged, corrected, or standardised."
)

print("No source data was modified.")
