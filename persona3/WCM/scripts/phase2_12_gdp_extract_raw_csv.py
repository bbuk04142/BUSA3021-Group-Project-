from pathlib import Path
import csv
import re
import sys

# ============================================================
# WCM PHASE 2 - STEP 12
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

OUTPUT_PATH = Path(
    'persona3/WCM/extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv'
)

# Canonical Top 300 by Turnover/GDP per capita pages
# validated during Phase 1.
GDP_PAGES = list(range(118, 155, 2))


print("=" * 88)
print("WCM PHASE 2 - STEP 12 - GDP RAW CSV EXTRACTION")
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

    if page_number in {94, 104}:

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

    elif page_number in GDP_PAGES:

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

    if page_number in GDP_PAGES:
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



# ------------------------------------------------------------
# Full GDP Top 300 reconstruction
# ------------------------------------------------------------

all_records = []
page_summaries = []

for page_number in GDP_PAGES:

    page = pdf.pages[page_number - 1]

    words = page.extract_words(
        use_text_flow=False,
        keep_blank_chars=False
    )

    anchors = detect_rank_anchors(words, page_number)
    bands = create_bands(anchors)
    schema = get_schema(page_number)

    page_ranks = []

    for band in bands:

        band_words = [
            word for word in words
            if band['upper'] <= float(word['top']) < band['lower']
        ]

        record = {}

        for column_name, (x_min, x_max) in schema.items():

            column_words = [
                word for word in band_words
                if x_min <= float(word['x0']) < x_max
            ]

            record[column_name] = join_column_words(column_words)

        record['source_pdf_page'] = page_number
        all_records.append(record)
        page_ranks.append(band['rank'])

    page_summaries.append({
        'page': page_number,
        'count': len(page_ranks),
        'first_rank': min(page_ranks) if page_ranks else None,
        'last_rank': max(page_ranks) if page_ranks else None,
    })


# ------------------------------------------------------------
# Page-level reconstruction summary
# ------------------------------------------------------------

print('\n===== GDP PAGE RECONSTRUCTION =====')

for summary in page_summaries:
    print(
        f"Page {summary['page']}: "
        f"records={summary['count']}, "
        f"ranks={summary['first_rank']}-{summary['last_rank']}"
    )


# ------------------------------------------------------------
# Rank coverage validation
# ------------------------------------------------------------

ranks = []

for record in all_records:
    try:
        ranks.append(int(record['rank_2023']))
    except (TypeError, ValueError):
        pass

unique_ranks = set(ranks)
expected_ranks = set(range(1, 301))

missing_ranks = sorted(expected_ranks - unique_ranks)

duplicate_ranks = sorted({
    rank for rank in ranks
    if ranks.count(rank) > 1
})

coverage_pass = (
    len(all_records) == 300
    and len(unique_ranks) == 300
    and not missing_ranks
    and not duplicate_ranks
)

print('\n===== GDP RANK COVERAGE =====')
print(f'Canonical pages: {len(GDP_PAGES)}')
print(f'Reconstructed records: {len(all_records)}')
print(f'Unique ranks: {len(unique_ranks)}')
print(f'Missing ranks: {missing_ranks}')
print(f'Duplicate ranks: {duplicate_ranks}')
print(f'COVERAGE CHECK: {"PASS" if coverage_pass else "FAIL"}')


# ------------------------------------------------------------
# GDP ratio numeric validation
# Raw strings are preserved. Commas are removed only for
# validation of whether each displayed value is numeric.
# ------------------------------------------------------------

valid_ratio_records = []
invalid_ratio_records = []

for record in all_records:

    raw_value = record['turnover_gdp_per_capita_2023']

    try:
        numeric_value = float(raw_value.replace(',', ''))
        valid_ratio_records.append((record, numeric_value))
    except (AttributeError, ValueError):
        invalid_ratio_records.append(record)

print('\n===== GDP RATIO VALIDATION =====')
print(f'Numeric GDP ratio records: {len(valid_ratio_records)}')
print(f'Invalid GDP ratio records: {len(invalid_ratio_records)}')

if invalid_ratio_records:
    print('Invalid examples:')
    for record in invalid_ratio_records[:10]:
        print(
            record['rank_2023'],
            repr(record['turnover_gdp_per_capita_2023'])
        )


# ------------------------------------------------------------
# Ranking-order validation
# The ranking should descend as rank number increases.
# ------------------------------------------------------------

ordered_records = sorted(
    valid_ratio_records,
    key=lambda item: int(item[0]['rank_2023'])
)

order_violations = []

for index in range(len(ordered_records) - 1):

    current_record, current_value = ordered_records[index]
    next_record, next_value = ordered_records[index + 1]

    if current_value < next_value:
        order_violations.append({
            'current_rank': current_record['rank_2023'],
            'current_value': current_value,
            'next_rank': next_record['rank_2023'],
            'next_value': next_value,
        })

print('\n===== GDP RANK ORDER =====')
print(f'Adjacent comparisons: {max(len(ordered_records) - 1, 0)}')
print(f'Order violations: {len(order_violations)}')

if order_violations:
    print('Violation examples:')
    for item in order_violations[:10]:
        print(item)


# ------------------------------------------------------------
# Representative records
# Includes known Australian records where present.
# ------------------------------------------------------------

representative_ranks = {1, 193, 241, 255, 300}

print('\n===== REPRESENTATIVE RECORDS =====')

for record in all_records:

    try:
        rank = int(record['rank_2023'])
    except (TypeError, ValueError):
        continue

    if rank in representative_ranks:
        print('\n' + '-' * 88)
        print(f'RANK {rank}')
        print('-' * 88)

        for column_name, value in record.items():
            print(f'{column_name:<32} = {value!r}')


# ------------------------------------------------------------
# ------------------------------------------------------------

ratio_pass = (
    len(valid_ratio_records) == 300
    and len(invalid_ratio_records) == 0
)

order_pass = len(order_violations) == 0



# ------------------------------------------------------------
# Step 12 safety gate
# Do not write the raw CSV unless the full validated GDP
# reconstruction passes all Step 11 checks.
# ------------------------------------------------------------

write_safety_pass = (
    coverage_pass
    and ratio_pass
    and order_pass
    and len(all_records) == 300
)

print('\n===== RAW CSV WRITE SAFETY GATE =====')
print(f'SAFETY GATE: {"PASS" if write_safety_pass else "FAIL"}')

if not write_safety_pass:
    pdf.close()
    print('CSV WRITE: ABORTED')
    sys.exit(1)


# ------------------------------------------------------------
# Raw CSV output
# Values reconstructed from the PDF are written without
# cleaning, standardisation, remapping, or numeric conversion.
# ------------------------------------------------------------

fieldnames = [
    'rank_2023',
    'rank_2021',
    'organisation',
    'region',
    'country',
    'economic_activity',
    'type',
    'turnover_gdp_per_capita_2023',
    'source',
    'source_pdf_page',
]

OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT_PATH.open(
    'w',
    encoding='utf-8-sig',
    newline=''
) as csv_file:

    writer = csv.DictWriter(
        csv_file,
        fieldnames=fieldnames,
        extrasaction='raise'
    )

    writer.writeheader()
    writer.writerows(all_records)

pdf.close()

print('\n' + '=' * 88)
print('WCM PHASE 2 - STEP 12 - GDP RAW CSV EXTRACTION')
print('=' * 88)
print(f'Coverage: {"PASS" if coverage_pass else "FAIL"}')
print(f'GDP ratio numeric validation: {"PASS" if ratio_pass else "FAIL"}')
print(f'GDP rank-order validation: {"PASS" if order_pass else "FAIL"}')
print('RAW CSV WRITE: COMPLETE')
print(f'Rows written: {len(all_records)}')
print(f'Output: {OUTPUT_PATH}')


