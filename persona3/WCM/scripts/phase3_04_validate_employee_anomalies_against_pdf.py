from pathlib import Path
import csv
import pdfplumber

# ============================================================
# WCM PHASE 3 - STEP 04
# Employee Anomaly Source-Fidelity Validation
#
# Purpose:
#   Investigate employee-related anomalies identified in
#   Phase 3 Step 03 and compare them against the raw WCM PDF.
#
# Targets:
#   1. Four non-standard employee reference-date values
#   2. Lowercase "existing list" employee source variant
#
# Diagnostic only.
# No CSV or PDF data is modified.
# ============================================================

PDF_PATH = Path(
    "persona3/WCM/raw/wcm_2025_final.pdf"
)

CSV_PATH = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)

DATE_TARGET_RANKS = {71, 207, 232, 251}

print("=" * 92)
print("WCM PHASE 3 - STEP 04 - EMPLOYEE ANOMALY SOURCE-FIDELITY VALIDATION")
print("=" * 92)

print(f"\nPDF exists: {PDF_PATH.exists()}")
print(f"CSV exists: {CSV_PATH.exists()}")

if not PDF_PATH.exists():
    raise SystemExit("SOURCE CHECK: FAIL - PDF NOT FOUND")

if not CSV_PATH.exists():
    raise SystemExit("SOURCE CHECK: FAIL - CSV NOT FOUND")

# ------------------------------------------------------------
# Load CSV and identify target records
# ------------------------------------------------------------

with CSV_PATH.open(
    "r",
    encoding="utf-8-sig",
    newline=""
) as csv_file:

    reader = csv.DictReader(csv_file)
    records = list(reader)

date_targets = [
    record
    for record in records
    if int(record["rank_2023"]) in DATE_TARGET_RANKS
]

lowercase_source_targets = [
    record
    for record in records
    if record["employee_data_source"].strip() == "existing list"
]

print("\n===== CSV TARGET IDENTIFICATION =====")

print(f"Date anomaly records found: {len(date_targets)}")

for record in date_targets:
    print(
        f"Rank {record['rank_2023']} | "
        f"{record['organisation']} | "
        f"Date={record['employee_reference_date']} | "
        f"Employee source={record['employee_data_source']} | "
        f"PDF page={record['source_pdf_page']}"
    )

print(
    f"\nLowercase 'existing list' records found: "
    f"{len(lowercase_source_targets)}"
)

for record in lowercase_source_targets:
    print(
        f"Rank {record['rank_2023']} | "
        f"{record['organisation']} | "
        f"Date={record['employee_reference_date']} | "
        f"Employee source={record['employee_data_source']} | "
        f"PDF page={record['source_pdf_page']}"
    )

# ------------------------------------------------------------
# Combine targets without duplicates
# ------------------------------------------------------------

target_by_rank = {}

for record in date_targets + lowercase_source_targets:
    target_by_rank[int(record["rank_2023"])] = record

print(f"\nUnique target ranks: {sorted(target_by_rank)}")

# ------------------------------------------------------------
# Extract raw words from the relevant PDF row
#
# The turnover ranking uses canonical even-numbered PDF pages.
# Rank anchors occur around x=50..80.
# Row boundaries are defined by midpoints between rank anchors,
# following the validated Phase 1/2 reconstruction approach.
# ------------------------------------------------------------

def is_integer_word(text):
    try:
        int(text)
        return True
    except (TypeError, ValueError):
        return False


def detect_rank_anchors(words):
    anchors = []

    for word in words:

        if word["top"] < 120:
            continue

        if not (50 <= word["x0"] <= 80):
            continue

        if not is_integer_word(word["text"]):
            continue

        rank = int(word["text"])

        if 1 <= rank <= 300:
            anchors.append(
                {
                    "rank": rank,
                    "top": float(word["top"]),
                    "bottom": float(word["bottom"]),
                }
            )

    anchors.sort(key=lambda item: item["top"])
    return anchors


def create_bands(anchors):

    bands = []

    for index, anchor in enumerate(anchors):

        if index == 0:
            upper = max(
                115.0,
                anchor["top"] - 8.0
            )
        else:
            upper = (
                anchors[index - 1]["top"]
                + anchor["top"]
            ) / 2.0

        if index == len(anchors) - 1:

            if len(anchors) > 1:
                previous_gap = (
                    anchor["top"]
                    - anchors[index - 1]["top"]
                )
            else:
                previous_gap = 20.0

            lower = anchor["top"] + previous_gap / 2.0

        else:
            lower = (
                anchor["top"]
                + anchors[index + 1]["top"]
            ) / 2.0

        bands.append(
            {
                "rank": anchor["rank"],
                "upper": upper,
                "lower": lower,
            }
        )

    return bands


print("\n===== RAW PDF ROW CHECK =====")

with pdfplumber.open(PDF_PATH) as pdf:

    for rank in sorted(target_by_rank):

        record = target_by_rank[rank]

        pdf_page_number = int(record["source_pdf_page"])

        page = pdf.pages[pdf_page_number - 1]

        words = page.extract_words(
            use_text_flow=False,
            keep_blank_chars=False
        )

        anchors = detect_rank_anchors(words)
        bands = create_bands(anchors)

        target_band = next(
            (
                band
                for band in bands
                if band["rank"] == rank
            ),
            None
        )

        print("\n" + "-" * 92)
        print(
            f"Rank {rank} | "
            f"{record['organisation']} | "
            f"PDF page {pdf_page_number}"
        )

        print(
            f"CSV employee date: "
            f"{record['employee_reference_date']}"
        )

        print(
            f"CSV employee source: "
            f"{record['employee_data_source']}"
        )

        if target_band is None:
            print("PDF ROW RESULT: RANK BAND NOT FOUND")
            continue

        row_words = [
            word
            for word in words
            if (
                float(word["top"]) >= target_band["upper"]
                and float(word["top"]) < target_band["lower"]
            )
        ]

        row_words.sort(
            key=lambda word: (
                round(float(word["top"]), 2),
                float(word["x0"])
            )
        )

        print("\nRaw PDF row words:")

        for word in row_words:
            print(
                f"x={float(word['x0']):8.2f} | "
                f"y={float(word['top']):7.2f} | "
                f"{word['text']}"
            )

        # Employee-related columns from the validated turnover schema.
        employee_words = [
            word
            for word in row_words
            if 810 <= float(word["x0"]) < 1145
        ]

        employee_words.sort(
            key=lambda word: (
                round(float(word["top"]), 2),
                float(word["x0"])
            )
        )

        print("\nEmployee-area PDF words:")

        if employee_words:
            for word in employee_words:
                print(
                    f"x={float(word['x0']):8.2f} | "
                    f"y={float(word['top']):7.2f} | "
                    f"{word['text']}"
                )
        else:
            print("None")

print("\n" + "=" * 92)
print("PHASE 3 - STEP 04 DIAGNOSTIC COMPLETE")
print("=" * 92)

print(
    "Compare the CSV anomaly values with the raw PDF words above."
)

print(
    "No source data was modified."
)
