from pathlib import Path
import csv
import re
import pdfplumber

# ============================================================
# WCM PHASE 3 - STEP 10
# Cross-check Classification Discrepancy Candidates
#
# Purpose:
#   Trace the narrowed Step 09 candidate organisations across
#   the entire WCM PDF and compare all source contexts in
#   which they appear.
#
# Candidates:
#   - State Farm
#   - Zenkyoren
#   - American Agricultural
#
# Important:
#   A name match alone does NOT justify reclassification.
#   This step only collects source evidence.
#
# No raw data is modified.
# ============================================================

PDF_PATH = Path(
    "persona3/WCM/raw/wcm_2025_final.pdf"
)

CSV_PATH = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)

CANDIDATES = [
    {
        "label": "State Farm",
        "search_terms": [
            "State Farm",
        ],
    },
    {
        "label": "Zenkyoren",
        "search_terms": [
            "Zenkyoren",
            "National Mutual Insurance Federation of Agricultural Cooperatives",
        ],
    },
    {
        "label": "American Agricultural",
        "search_terms": [
            "American Agricultural",
        ],
    },
]


def normalize_text(value):
    """
    Conservative normalization used only for searching.
    """
    value = value.lower()
    value = re.sub(r"\s+", " ", value)
    return value.strip()


print("=" * 108)
print("WCM PHASE 3 - STEP 10 - CROSS-CHECK DISCREPANCY CANDIDATES")
print("=" * 108)

print(f"\nPDF exists: {PDF_PATH.exists()}")
print(f"CSV exists: {CSV_PATH.exists()}")

if not PDF_PATH.exists():
    raise SystemExit("SOURCE CHECK: FAIL - PDF NOT FOUND")

if not CSV_PATH.exists():
    raise SystemExit("SOURCE CHECK: FAIL - CSV NOT FOUND")


# ------------------------------------------------------------
# PART A
# Load candidate rows from extracted Top 300 CSV.
# ------------------------------------------------------------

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


print("\n" + "=" * 108)
print("PART A - TOP 300 RAW CSV CLASSIFICATION")
print("=" * 108)


candidate_rows = {}

for candidate in CANDIDATES:

    label = candidate["label"]

    matches = [
        record
        for record in records
        if any(
            normalize_text(term)
            in normalize_text(record["organisation"])
            for term in candidate["search_terms"]
        )
    ]

    candidate_rows[label] = matches

    print("\n" + "-" * 108)
    print(f"CANDIDATE: {label}")
    print("-" * 108)

    if not matches:
        print("No matching Top 300 CSV row found.")
        continue

    for record in matches:

        print(
            f"Rank 2023: {record['rank_2023']}\n"
            f"Organisation: {record['organisation']}\n"
            f"Country: {record['country']}\n"
            f"Economic activity: {record['economic_activity']}\n"
            f"Type: {record['type']}\n"
            f"Turnover: {record['turnover_2023_usd_bn']}\n"
            f"Economic data source: {record['economic_data_source']}\n"
            f"Source PDF page: {record['source_pdf_page']}"
        )


# ------------------------------------------------------------
# PART B
# Search the entire PDF for each candidate.
#
# We search page text, then print line-level context around
# every detected occurrence.
# ------------------------------------------------------------

print("\n" + "=" * 108)
print("PART B - FULL PDF OCCURRENCE SEARCH")
print("=" * 108)


all_occurrences = {
    candidate["label"]: []
    for candidate in CANDIDATES
}


with pdfplumber.open(PDF_PATH) as pdf:

    print(f"\nPDF pages: {len(pdf.pages)}")

    for page_number, page in enumerate(
        pdf.pages,
        start=1
    ):

        text = page.extract_text() or ""

        if not text.strip():
            continue

        normalized_page = normalize_text(text)
        lines = text.splitlines()

        for candidate in CANDIDATES:

            label = candidate["label"]

            matched_terms = [
                term
                for term in candidate["search_terms"]
                if normalize_text(term) in normalized_page
            ]

            if not matched_terms:
                continue

            occurrence = {
                "page": page_number,
                "matched_terms": matched_terms,
                "text": text,
            }

            all_occurrences[label].append(
                occurrence
            )

            print("\n" + "#" * 108)
            print(
                f"CANDIDATE: {label} | "
                f"PDF PAGE {page_number}"
            )
            print(
                "MATCHED SEARCH TERMS: "
                + " | ".join(matched_terms)
            )
            print("#" * 108)

            # Print line contexts around direct line matches.
            matching_line_indexes = []

            for index, line in enumerate(lines):

                normalized_line = normalize_text(line)

                if any(
                    normalize_text(term)
                    in normalized_line
                    for term in candidate["search_terms"]
                ):
                    matching_line_indexes.append(index)

            if matching_line_indexes:

                printed_indexes = set()

                for index in matching_line_indexes:

                    start = max(0, index - 4)
                    end = min(
                        len(lines),
                        index + 5
                    )

                    for context_index in range(
                        start,
                        end
                    ):

                        if context_index in printed_indexes:
                            continue

                        printed_indexes.add(
                            context_index
                        )

                        print(
                            f"{context_index + 1:>4}: "
                            f"{lines[context_index]}"
                        )

                    print("-" * 80)

            else:
                # This can occur if the organisation name is
                # split across lines but is still detectable
                # after page-level whitespace normalization.
                print(
                    "Candidate detected at page level, "
                    "but not on one complete extracted line."
                )

                print("\nFULL PAGE TEXT:")
                print(text)


# ------------------------------------------------------------
# PART C
# Summarise where each candidate appears.
# ------------------------------------------------------------

print("\n" + "=" * 108)
print("PART C - OCCURRENCE SUMMARY")
print("=" * 108)


for candidate in CANDIDATES:

    label = candidate["label"]
    occurrences = all_occurrences[label]

    pages = [
        occurrence["page"]
        for occurrence in occurrences
    ]

    print(
        f"{label:<30} | "
        f"Occurrences/pages found: {len(pages):>2} | "
        f"Pages: {pages}"
    )


# ------------------------------------------------------------
# PART D
# Inspect candidate pages for classification words.
#
# IMPORTANT:
# These words provide context only.
# Their presence does not automatically prove that they refer
# to the candidate organisation.
# ------------------------------------------------------------

CLASSIFICATION_TERMS = [
    "agriculture",
    "agricultural",
    "fishing",
    "insurance",
    "producer",
    "mutual",
    "consumer/user",
    "multistakeholder",
]


print("\n" + "=" * 108)
print("PART D - CLASSIFICATION TERMS ON CANDIDATE PAGES")
print("=" * 108)


for candidate in CANDIDATES:

    label = candidate["label"]

    print("\n" + "-" * 108)
    print(f"CANDIDATE: {label}")
    print("-" * 108)

    occurrences = all_occurrences[label]

    if not occurrences:
        print("No PDF occurrences found.")
        continue

    for occurrence in occurrences:

        page_number = occurrence["page"]
        text = occurrence["text"]
        normalized_page = normalize_text(text)

        found_terms = [
            term
            for term in CLASSIFICATION_TERMS
            if normalize_text(term)
            in normalized_page
        ]

        print(
            f"PDF page {page_number}: "
            + (
                ", ".join(found_terms)
                if found_terms
                else "No target classification terms"
            )
        )


# ------------------------------------------------------------
# Final diagnostic summary
# ------------------------------------------------------------

print("\n" + "=" * 108)
print("PHASE 3 - STEP 10 DIAGNOSTIC SUMMARY")
print("=" * 108)

for candidate in CANDIDATES:

    label = candidate["label"]
    occurrences = all_occurrences[label]

    print(
        f"{label}: "
        f"{len(occurrences)} PDF page occurrence(s)"
    )

print(
    "\nThis step traces candidate organisations across "
    "the WCM source only."
)

print(
    "A candidate name or classification word appearing on "
    "a page does not by itself prove reclassification."
)

print(
    "The printed source contexts must be inspected before "
    "drawing a conclusion."
)

print(
    "No organisation was reclassified."
)

print(
    "No raw or extracted data was modified."
)
