from pathlib import Path
from collections import Counter
import csv
import re

# ============================================================
# WCM PHASE 3 - STEP 11
# Reconcile Turnover and GDP Top 300 Classifications
#
# Purpose:
#   Compare organisation-level economic activity and type
#   between the two independently extracted WCM Top 300
#   rankings:
#
#   1. Top 300 by turnover
#   2. Top 300 by turnover/GDP per capita
#
# Matching is intentionally conservative.
# Only organisation names matching after basic
# case/whitespace normalization are automatically paired.
#
# No fuzzy matching.
# No reclassification.
# No raw data modification.
# ============================================================

TURNOVER_CSV = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)

GDP_CSV = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv"
)


def normalize_name(value):
    """
    Conservative matching normalization:
    - lowercase
    - collapse whitespace
    - strip leading/trailing whitespace

    Punctuation and wording are deliberately preserved.
    """
    value = value.lower()
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def load_csv(path):

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as csv_file:

        return list(
            csv.DictReader(csv_file)
        )


print("=" * 110)
print("WCM PHASE 3 - STEP 11 - TURNOVER vs GDP CLASSIFICATION RECONCILIATION")
print("=" * 110)

print(f"\nTurnover CSV exists: {TURNOVER_CSV.exists()}")
print(f"GDP CSV exists:      {GDP_CSV.exists()}")

if not TURNOVER_CSV.exists():
    raise SystemExit(
        "SOURCE CHECK: FAIL - TURNOVER CSV NOT FOUND"
    )

if not GDP_CSV.exists():
    raise SystemExit(
        "SOURCE CHECK: FAIL - GDP CSV NOT FOUND"
    )


turnover_records = load_csv(TURNOVER_CSV)
gdp_records = load_csv(GDP_CSV)

print(f"\nTurnover rows: {len(turnover_records)}")
print(f"GDP rows:      {len(gdp_records)}")

if len(turnover_records) != 300:
    raise SystemExit(
        "ROW COUNT CHECK: FAIL - TURNOVER DATASET "
        f"HAS {len(turnover_records)} ROWS"
    )

if len(gdp_records) != 300:
    raise SystemExit(
        "ROW COUNT CHECK: FAIL - GDP DATASET "
        f"HAS {len(gdp_records)} ROWS"
    )


# ------------------------------------------------------------
# PART A
# Build conservative organisation-name indexes.
# ------------------------------------------------------------

turnover_index = {}
gdp_index = {}

turnover_duplicate_keys = {}
gdp_duplicate_keys = {}


for record in turnover_records:

    key = normalize_name(
        record["organisation"]
    )

    if key in turnover_index:

        turnover_duplicate_keys.setdefault(
            key,
            [turnover_index[key]]
        ).append(record)

    else:
        turnover_index[key] = record


for record in gdp_records:

    key = normalize_name(
        record["organisation"]
    )

    if key in gdp_index:

        gdp_duplicate_keys.setdefault(
            key,
            [gdp_index[key]]
        ).append(record)

    else:
        gdp_index[key] = record


print("\n" + "=" * 110)
print("PART A - MATCHING KEY VALIDATION")
print("=" * 110)

print(
    "Turnover normalized-name duplicate keys: "
    f"{len(turnover_duplicate_keys)}"
)

print(
    "GDP normalized-name duplicate keys: "
    f"{len(gdp_duplicate_keys)}"
)


if turnover_duplicate_keys:

    print("\nTurnover duplicate normalized names:")

    for key, records in turnover_duplicate_keys.items():

        print(f"\nKEY: {key}")

        for record in records:

            print(
                f"  Rank {record['rank_2023']} | "
                f"{record['organisation']}"
            )


if gdp_duplicate_keys:

    print("\nGDP duplicate normalized names:")

    for key, records in gdp_duplicate_keys.items():

        print(f"\nKEY: {key}")

        for record in records:

            print(
                f"  Rank {record['rank_2023']} | "
                f"{record['organisation']}"
            )


# ------------------------------------------------------------
# PART B
# Determine exact normalized-name overlap.
# ------------------------------------------------------------

turnover_keys = set(turnover_index)
gdp_keys = set(gdp_index)

shared_keys = sorted(
    turnover_keys & gdp_keys
)

turnover_only_keys = sorted(
    turnover_keys - gdp_keys
)

gdp_only_keys = sorted(
    gdp_keys - turnover_keys
)


print("\n" + "=" * 110)
print("PART B - ORGANISATION OVERLAP")
print("=" * 110)

print(
    f"Matched organisations: "
    f"{len(shared_keys)}"
)

print(
    f"Turnover-only organisations: "
    f"{len(turnover_only_keys)}"
)

print(
    f"GDP-only organisations: "
    f"{len(gdp_only_keys)}"
)


# ------------------------------------------------------------
# PART C
# Compare classification for every matched organisation.
# ------------------------------------------------------------

activity_mismatches = []
type_mismatches = []
any_mismatches = []


for key in shared_keys:

    turnover_record = turnover_index[key]
    gdp_record = gdp_index[key]

    turnover_activity = (
        turnover_record["economic_activity"].strip()
    )

    gdp_activity = (
        gdp_record["economic_activity"].strip()
    )

    turnover_type = (
        turnover_record["type"].strip()
    )

    gdp_type = (
        gdp_record["type"].strip()
    )

    activity_same = (
        turnover_activity == gdp_activity
    )

    type_same = (
        turnover_type == gdp_type
    )

    if not activity_same:

        activity_mismatches.append(
            (
                turnover_record,
                gdp_record,
            )
        )

    if not type_same:

        type_mismatches.append(
            (
                turnover_record,
                gdp_record,
            )
        )

    if not activity_same or not type_same:

        any_mismatches.append(
            (
                turnover_record,
                gdp_record,
                activity_same,
                type_same,
            )
        )


print("\n" + "=" * 110)
print("PART C - CLASSIFICATION COMPARISON")
print("=" * 110)

print(
    f"Matched organisations checked: "
    f"{len(shared_keys)}"
)

print(
    f"Economic activity mismatches: "
    f"{len(activity_mismatches)}"
)

print(
    f"Type mismatches: "
    f"{len(type_mismatches)}"
)

print(
    f"Organisations with any classification mismatch: "
    f"{len(any_mismatches)}"
)


# ------------------------------------------------------------
# PART D
# Print every mismatch with both source records.
# ------------------------------------------------------------

print("\n" + "=" * 110)
print("PART D - CLASSIFICATION MISMATCH DETAILS")
print("=" * 110)


if not any_mismatches:

    print(
        "No classification mismatches found among "
        "conservatively matched organisations."
    )

else:

    for (
        turnover_record,
        gdp_record,
        activity_same,
        type_same,
    ) in any_mismatches:

        print("\n" + "-" * 110)

        print(
            f"ORGANISATION: "
            f"{turnover_record['organisation']}"
        )

        print(
            f"Activity same: {activity_same}"
        )

        print(
            f"Type same:     {type_same}"
        )

        print("\nTURNOVER TOP 300")

        print(
            f"  Rank:     "
            f"{turnover_record['rank_2023']}"
        )

        print(
            f"  Activity: "
            f"{turnover_record['economic_activity']}"
        )

        print(
            f"  Type:     "
            f"{turnover_record['type']}"
        )

        print(
            f"  PDF page: "
            f"{turnover_record['source_pdf_page']}"
        )

        print("\nGDP TOP 300")

        print(
            f"  Rank:     "
            f"{gdp_record['rank_2023']}"
        )

        print(
            f"  Activity: "
            f"{gdp_record['economic_activity']}"
        )

        print(
            f"  Type:     "
            f"{gdp_record['type']}"
        )

        print(
            f"  PDF page: "
            f"{gdp_record['source_pdf_page']}"
        )


# ------------------------------------------------------------
# PART E
# Summarise mismatch transitions.
#
# Example:
#   Insurance -> Agriculture and food industries
#   Mutual -> Producer
#
# This helps identify whether the Step 06 discrepancy pattern
# appears directly between the two WCM rankings.
# ------------------------------------------------------------

activity_transitions = Counter()
type_transitions = Counter()


for turnover_record, gdp_record in activity_mismatches:

    activity_transitions[
        (
            turnover_record["economic_activity"].strip(),
            gdp_record["economic_activity"].strip(),
        )
    ] += 1


for turnover_record, gdp_record in type_mismatches:

    type_transitions[
        (
            turnover_record["type"].strip(),
            gdp_record["type"].strip(),
        )
    ] += 1


print("\n" + "=" * 110)
print("PART E - MISMATCH TRANSITIONS")
print("=" * 110)


print("\nEconomic activity transitions:")

if not activity_transitions:

    print("None")

else:

    for (
        from_value,
        to_value,
    ), count in sorted(
        activity_transitions.items(),
        key=lambda item: (
            -item[1],
            item[0][0],
            item[0][1],
        )
    ):

        print(
            f"{count:>3} | "
            f"{from_value} -> {to_value}"
        )


print("\nType transitions:")

if not type_transitions:

    print("None")

else:

    for (
        from_value,
        to_value,
    ), count in sorted(
        type_transitions.items(),
        key=lambda item: (
            -item[1],
            item[0][0],
            item[0][1],
        )
    ):

        print(
            f"{count:>3} | "
            f"{from_value} -> {to_value}"
        )


# ------------------------------------------------------------
# PART F
# Print unmatched organisation names.
#
# These are NOT errors.
# The two Top 300 rankings can contain different organisations.
#
# We print them because name variation among overlapping
# organisations could also reduce the automatic match count.
# ------------------------------------------------------------

print("\n" + "=" * 110)
print("PART F - TURNOVER-ONLY ORGANISATIONS")
print("=" * 110)

for key in turnover_only_keys:

    record = turnover_index[key]

    print(
        f"Rank {record['rank_2023']:>3} | "
        f"{record['organisation']} | "
        f"{record['economic_activity']} | "
        f"{record['type']}"
    )


print("\n" + "=" * 110)
print("PART G - GDP-ONLY ORGANISATIONS")
print("=" * 110)

for key in gdp_only_keys:

    record = gdp_index[key]

    print(
        f"Rank {record['rank_2023']:>3} | "
        f"{record['organisation']} | "
        f"{record['economic_activity']} | "
        f"{record['type']}"
    )


# ------------------------------------------------------------
# Final diagnostic summary
# ------------------------------------------------------------

print("\n" + "=" * 110)
print("PHASE 3 - STEP 11 DIAGNOSTIC SUMMARY")
print("=" * 110)

print(
    f"Conservatively matched organisations: "
    f"{len(shared_keys)}"
)

print(
    f"Economic activity mismatches: "
    f"{len(activity_mismatches)}"
)

print(
    f"Type mismatches: "
    f"{len(type_mismatches)}"
)

print(
    f"Any classification mismatch: "
    f"{len(any_mismatches)}"
)

print(
    f"Turnover-only: "
    f"{len(turnover_only_keys)}"
)

print(
    f"GDP-only: "
    f"{len(gdp_only_keys)}"
)

print(
    "\nIMPORTANT:"
)

print(
    "Only conservative normalized-name matches were "
    "treated as the same organisation."
)

print(
    "Unmatched names were not automatically fuzzy-matched."
)

print(
    "A mismatch is diagnostic evidence only and must be "
    "checked against the original PDF before any conclusion."
)

print(
    "No organisation was reclassified."
)

print(
    "No raw or extracted data was modified."
)
