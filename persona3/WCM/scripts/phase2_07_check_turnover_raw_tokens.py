from pathlib import Path
import re
import sys

# ============================================================
# WCM PHASE 2 - STEP 07
# Purpose:
#   Test reconstruction of selected WCM records by combining:
#     1. Rank-based vertical row bands
#     2. Validated x-coordinate column boundaries
#
# This is still a diagnostic test.
# No CSV or dataset is created.
# ============================================================

PDF_PATH = Path(
    r"C:\macquarie univercity\2026 session2\BUSA3021\group project\BUSA3021-Group-Project-\persona3\WCM\raw\wcm_2025_final.pdf"
)

# Full Turnover reconstruction validation:
# - normal records
# - multi-line organisation names
# - Australia records
# - different table layouts
# Canonical Top 300 by Turnover pages validated in Phase 1.
# These are the primary representation pages only.
TURNOVER_PAGES = list(range(74, 117, 2))

print("=" * 88)
print("WCM PHASE 2 - STEP 07 - TURNOVER RAW TOKEN VALIDATION")
print("=" * 88)

if not PDF_PATH.exists():
    print("SOURCE CHECK: FAIL")
    print(PDF_PATH)
    sys.exit(1)

try:
    import pdfplumber
except ImportError:
    print("PDFPLUMBER CHECK: FAIL")
    sys.exit(1)

print("\n[1] SOURCE CHECK")
print("RESULT: PASS")

print("\n[2] PDFPLUMBER CHECK")
print("RESULT: PASS")
print(f"Version: {pdfplumber.__version__}")

pdf = pdfplumber.open(PDF_PATH)

print("\n[3] PDF OPEN CHECK")
print("RESULT: PASS")
print(f"Pages: {len(pdf.pages)}")


def is_integer_word(text):
    return bool(re.fullmatch(r"\d{1,3}", text.strip()))


def join_column_words(words):
    """
    Reconstruct text inside one column.

    Words are first grouped by visual line (top coordinate),
    then ordered left-to-right within each line.
    Multiple lines are joined in top-to-bottom order.
    """

    if not words:
        return ""

    lines = []

    for word in sorted(
        words,
        key=lambda w: (float(w["top"]), float(w["x0"]))
    ):
        top = float(word["top"])

        matched_line = None

        for line in lines:
            if abs(line["top"] - top) <= 2.0:
                matched_line = line
                break

        if matched_line is None:
            matched_line = {
                "top": top,
                "words": []
            }
            lines.append(matched_line)

        matched_line["words"].append(word)

    lines = sorted(lines, key=lambda line: line["top"])

    line_texts = []

    for line in lines:
        ordered_words = sorted(
            line["words"],
            key=lambda w: float(w["x0"])
        )

        line_text = " ".join(
            w["text"].strip()
            for w in ordered_words
            if w["text"].strip()
        )

        if line_text:
            line_texts.append(line_text)

    return " ".join(line_texts)


def get_schema(page_number):

    # --------------------------------------------------------
    # Schema A: Top 300 by Turnover
    #
    # Boundaries are based on Step 05 coordinate evidence.
    # They are intentionally placed in the large gaps between
    # the observed columns.
    # --------------------------------------------------------

    if page_number in TURNOVER_PAGES:

        return {
            "rank_2023": (40, 85),
            "rank_2021": (85, 125),
            "organisation": (125, 235),
            "region": (235, 315),
            "country": (315, 390),
            "turnover_2023_usd_bn": (390, 465),
            "economic_data_source": (465, 600),

            # Large blank visual gap exists before activity.
            "economic_activity": (630, 735),
            "type": (735, 810),
            "employees_2023": (810, 895),
            "employee_reference_date": (895, 960),
            "employee_measure_type": (960, 1045),
            "employee_data_source": (1045, 1145),
        }

    # --------------------------------------------------------
    # Schema B: Top 300 by Turnover/GDP per capita
    # --------------------------------------------------------

    elif page_number == 142:

        return {
            "rank_2023": (50, 105),
            "rank_2021": (105, 165),
            "organisation": (165, 350),
            "region": (350, 440),
            "country": (440, 540),

            # There is a large blank gap before activity.
            "economic_activity": (640, 790),
            "type": (790, 910),
            "turnover_gdp_per_capita_2023": (910, 1035),
            "source": (1035, 1130),
        }

    else:
        raise ValueError(
            f"No validated schema defined for page {page_number}"
        )


def detect_rank_anchors(words, page_number):

    if page_number == 142:
        rank_x_min = 60
        rank_x_max = 90
    else:
        rank_x_min = 50
        rank_x_max = 80

    anchors = []

    for word in words:

        text = word["text"].strip()
        x0 = float(word["x0"])
        top = float(word["top"])

        if top < 120:
            continue

        if (
            is_integer_word(text)
            and rank_x_min <= x0 <= rank_x_max
        ):
            value = int(text)

            if 1 <= value <= 300:
                anchors.append({
                    "rank": value,
                    "top": top
                })

    return sorted(
        anchors,
        key=lambda item: item["top"]
    )


def create_bands(anchors):

    bands = []

    if len(anchors) < 2:
        return bands

    for i, current in enumerate(anchors):

        current_top = current["top"]

        if i == 0:
            next_top = anchors[i + 1]["top"]
            gap = next_top - current_top
            upper = max(115, current_top - gap / 2)
        else:
            previous_top = anchors[i - 1]["top"]
            upper = (previous_top + current_top) / 2

        if i == len(anchors) - 1:
            previous_top = anchors[i - 1]["top"]
            gap = current_top - previous_top
            lower = current_top + gap / 2
        else:
            next_top = anchors[i + 1]["top"]
            lower = (current_top + next_top) / 2

        bands.append({
            "rank": current["rank"],
            "upper": upper,
            "lower": lower
        })

    return bands


all_records = []

raw_token_records_checked = 0
raw_token_exact_matches = 0
raw_token_mismatches = []
multi_token_turnover_cells = []

for page_number in TURNOVER_PAGES:

    print("\n" + "=" * 88)
    print(f"PDF PAGE {page_number}")
    print("=" * 88)

    page = pdf.pages[page_number - 1]

    words = page.extract_words(
        use_text_flow=False,
        keep_blank_chars=False
    )

    anchors = detect_rank_anchors(
        words,
        page_number
    )

    bands = create_bands(anchors)

    schema = get_schema(page_number)

    print(f"Rank anchors found: {len(anchors)}")

    for band in bands:


        band_words = [
            word for word in words
            if band["upper"]
            <= float(word["top"])
            < band["lower"]
        ]

        record = {}

        for column_name, (x_min, x_max) in schema.items():

            column_words = [
                word for word in band_words
                if x_min
                <= float(word["x0"])
                < x_max
            ]

            record[column_name] = join_column_words(
                column_words
            )

        record["source_pdf_page"] = page_number
        all_records.append(record)

        current_rank = int(record["rank_2023"])

        turnover_x_min, turnover_x_max = schema["turnover_2023_usd_bn"]

        raw_turnover_words = [
            word
            for word in band_words
            if turnover_x_min <= float(word["x0"]) < turnover_x_max
        ]

        raw_turnover_tokens = [
            word["text"].strip()
            for word in sorted(
                raw_turnover_words,
                key=lambda w: (float(w["top"]), float(w["x0"]))
            )
            if word["text"].strip()
        ]

        raw_joined_value = " ".join(raw_turnover_tokens)
        reconstructed_value = record["turnover_2023_usd_bn"]

        raw_token_records_checked += 1

        if raw_joined_value == reconstructed_value:
            raw_token_exact_matches += 1
        else:
            raw_token_mismatches.append({
                "rank": current_rank,
                "pdf_page": page_number,
                "raw_tokens": raw_turnover_tokens,
                "raw_joined_value": raw_joined_value,
                "reconstructed_value": reconstructed_value
            })

        if len(raw_turnover_tokens) != 1:
            multi_token_turnover_cells.append({
                "rank": current_rank,
                "pdf_page": page_number,
                "raw_tokens": raw_turnover_tokens
            })



print("\n" + "=" * 88)
print("RAW TURNOVER TOKEN VALIDATION")
print("=" * 88)

print(f"Records checked: {raw_token_records_checked}")
print(f"Exact matches: {raw_token_exact_matches}")
print(f"Mismatches: {len(raw_token_mismatches)}")
print(f"Multi-token turnover cells: {len(multi_token_turnover_cells)}")

if raw_token_mismatches:
    print("\nMISMATCH DETAILS")
    for item in raw_token_mismatches:
        print(item)

if multi_token_turnover_cells:
    print("\nMULTI-TOKEN TURNOVER CELL DETAILS")
    for item in multi_token_turnover_cells:
        print(item)

if (
    raw_token_records_checked == 300
    and raw_token_exact_matches == 300
    and len(raw_token_mismatches) == 0
):
    print("RAW TOKEN VALIDATION: PASS")
else:
    print("RAW TOKEN VALIDATION: REVIEW REQUIRED")

print("\n" + "=" * 88)
print("FULL TURNOVER RECONSTRUCTION VALIDATION")
print("=" * 88)

reconstructed_ranks = [int(record["rank_2023"]) for record in all_records]
unique_ranks = set(reconstructed_ranks)
expected_ranks = set(range(1, 301))

missing_ranks = sorted(expected_ranks - unique_ranks)
duplicate_ranks = sorted({
    rank for rank in reconstructed_ranks
    if reconstructed_ranks.count(rank) > 1
})

print(f"Canonical pages checked: {len(TURNOVER_PAGES)}")
print(f"Reconstructed records: {len(all_records)}")
print(f"Unique ranks: {len(unique_ranks)}")
print(f"Missing ranks: {missing_ranks}")
print(f"Duplicate ranks: {duplicate_ranks}")

coverage_pass = (
    len(all_records) == 300
    and len(unique_ranks) == 300
    and not missing_ranks
    and not duplicate_ranks
)

print(f"COVERAGE VALIDATION: {'PASS' if coverage_pass else 'FAIL'}")


print("\n" + "=" * 88)
print("COLUMN BLANK COUNT")
print("=" * 88)

fields_to_check = [
    "rank_2023",
    "rank_2021",
    "organisation",
    "region",
    "country",
    "turnover_2023_usd_bn",
    "economic_data_source",
    "economic_activity",
    "type",
    "employees_2023",
    "employee_reference_date",
    "employee_measure_type",
    "employee_data_source",
]

for field in fields_to_check:
    blank_count = sum(
        1
        for record in all_records
        if not str(record.get(field, "")).strip()
    )
    print(f"{field:<30} = {blank_count}")


print("\n" + "=" * 88)
print("EMPLOYEE FIELD CONSISTENCY CHECK")
print("=" * 88)

employee_fields = [
    "employees_2023",
    "employee_reference_date",
    "employee_measure_type",
    "employee_data_source",
]

complete_employee_records = []
missing_employee_records = []
partial_employee_records = []

for record in all_records:
    presence = [
        bool(str(record.get(field, "")).strip())
        for field in employee_fields
    ]

    if all(presence):
        complete_employee_records.append(record)
    elif not any(presence):
        missing_employee_records.append(record)
    else:
        partial_employee_records.append(record)

print(f"Complete employee field sets: {len(complete_employee_records)}")
print(f"Fully missing employee field sets: {len(missing_employee_records)}")
print(f"Partial employee field sets: {len(partial_employee_records)}")

if partial_employee_records:
    print("Partial employee records requiring investigation:")
    for record in partial_employee_records:
        print(
            f"Rank {record['rank_2023']} | "
            f"{record['organisation']} | "
            f"PDF page {record['source_pdf_page']}"
        )


print("\n" + "=" * 88)
print("CATEGORICAL VALUE DIAGNOSTIC")
print("=" * 88)

categorical_fields = [
    "region",
    "economic_data_source",
    "economic_activity",
    "type",
    "employee_measure_type",
]

for field in categorical_fields:
    value_counts = {}

    for record in all_records:
        value = str(record.get(field, "")).strip()

        if value:
            value_counts[value] = value_counts.get(value, 0) + 1

    print(f"\n{field}")
    print("-" * 40)
    print(f"Unique non-blank values: {len(value_counts)}")

    for value, count in sorted(
        value_counts.items(),
        key=lambda item: (-item[1], item[0])
    ):
        print(f"{count:>3} | {value}")


print("\n" + "=" * 88)
print("TURNOVER NUMERIC VALIDATION")
print("=" * 88)

valid_turnover_records = []
invalid_turnover_records = []

for record in all_records:
    raw_value = str(record.get("turnover_2023_usd_bn", "")).strip()

    try:
        numeric_value = float(raw_value.replace(",", ""))
        valid_turnover_records.append((record, numeric_value))
    except ValueError:
        invalid_turnover_records.append(record)

print(f"Numeric turnover values: {len(valid_turnover_records)}")
print(f"Invalid turnover values: {len(invalid_turnover_records)}")

if invalid_turnover_records:
    print("Invalid turnover records requiring investigation:")
    for record in invalid_turnover_records:
        print(
            f"Rank {record['rank_2023']} | "
            f"{record['organisation']} | "
            f"Raw value: {record['turnover_2023_usd_bn']!r} | "
            f"PDF page {record['source_pdf_page']}"
        )


print("\n" + "=" * 88)
print("TURNOVER RANK ORDER VALIDATION")
print("=" * 88)

ranked_turnover = sorted(
    [
        (
            int(record["rank_2023"]),
            float(str(record["turnover_2023_usd_bn"]).replace(",", "")),
            record
        )
        for record in all_records
    ],
    key=lambda item: item[0]
)

order_violations = []

for previous, current in zip(ranked_turnover, ranked_turnover[1:]):
    previous_rank, previous_turnover, previous_record = previous
    current_rank, current_turnover, current_record = current

    if current_turnover > previous_turnover:
        order_violations.append((
            previous_record,
            previous_turnover,
            current_record,
            current_turnover,
        ))

print(f"Adjacent rank comparisons: {len(ranked_turnover) - 1}")
print(f"Turnover order violations: {len(order_violations)}")

if order_violations:
    print("Order violations requiring investigation:")
    for previous_record, previous_value, current_record, current_value in order_violations:
        print(
            f"Rank {previous_record['rank_2023']} = {previous_value} | "
            f"Rank {current_record['rank_2023']} = {current_value}"
        )


print("\n" + "=" * 88)
print("TURNOVER AGGREGATE DIAGNOSTIC")
print("=" * 88)

turnover_total = sum(
    float(str(record["turnover_2023_usd_bn"]).replace(",", ""))
    for record in all_records
)

print(f"Reconstructed turnover records: {len(all_records)}")
print(f"Reconstructed turnover total (USD bn): {turnover_total:.2f}")

pdf.close()

print("\n" + "=" * 88)
print("PHASE 2 - STEP 07 COMPLETE")
print("=" * 88)

print(
    "All canonical Turnover records were reconstructed in memory for "
    "validation only. No CSV or WCM dataset was created."
)






