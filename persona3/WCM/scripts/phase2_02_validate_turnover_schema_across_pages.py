from pathlib import Path
import re
import sys

# ============================================================
# WCM PHASE 2 - STEP 02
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

# Cross-page validation records include:
# - normal records
# - multi-line organisation names
# - Australia records
# - different table layouts
TEST_CASES = {
    74: set(range(1, 15)),
    94: set(range(142, 156)),
    116: set(range(293, 301)),
}

print("=" * 88)
print("WCM PHASE 2 - STEP 02 - TURNOVER SCHEMA CROSS-PAGE VALIDATION")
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

    if page_number in {74, 94, 104, 116}:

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


for page_number, target_ranks in TEST_CASES.items():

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

        if band["rank"] not in target_ranks:
            continue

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

        print("\n" + "-" * 88)
        print(f"RECONSTRUCTED RANK {band['rank']}")
        print("-" * 88)

        for column_name, value in record.items():
            print(
                f"{column_name:<30} = {value!r}"
            )


pdf.close()

print("\n" + "=" * 88)
print("PHASE 2 - STEP 02 COMPLETE")
print("=" * 88)

print(
    "Cross-page Turnover records were reconstructed in memory for "
    "validation only. No CSV or WCM dataset was created."
)

