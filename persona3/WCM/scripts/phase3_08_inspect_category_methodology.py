from pathlib import Path
import pdfplumber

# ============================================================
# WCM PHASE 3 - STEP 08
# Inspect Category Methodology and Summary Definitions
#
# Purpose:
#   Inspect source text around WCM methodology, sector
#   definitions, organisation-type definitions, and the
#   published Top 300 summary.
#
# This step looks for source evidence that may explain the
# category-count discrepancies identified in Step 06.
#
# Diagnostic only.
# No data is modified or reclassified.
# ============================================================

PDF_PATH = Path(
    "persona3/WCM/raw/wcm_2025_final.pdf"
)

print("=" * 100)
print("WCM PHASE 3 - STEP 08 - CATEGORY METHODOLOGY INSPECTION")
print("=" * 100)

print(f"\nPDF exists: {PDF_PATH.exists()}")

if not PDF_PATH.exists():
    raise SystemExit("SOURCE CHECK: FAIL - PDF NOT FOUND")


# ------------------------------------------------------------
# Search terms
#
# These focus on:
# - Top 300 aggregation
# - sector definitions
# - fishing
# - organisation types
# - classification methodology
# ------------------------------------------------------------

SEARCH_TERMS = [
    "including fishing",
    "fishing",
    "agriculture and food industries",
    "other services",
    "housing",
    "producer cooperative",
    "producer cooperatives",
    "mutual",
    "consumer/user",
    "multistakeholder",
    "multi-stakeholder",
    "classification",
    "classified",
    "sector",
    "economic activity",
    "type",
]

# Focus on the analytical/methodology part before the
# detailed full Top 300 tables begin.
START_PAGE = 12
END_PAGE = 52

# Pages already known to be especially relevant.
FOCUS_PAGES = [
    13, 14, 15, 16, 17,
    22, 23, 24, 25,
    32, 33,
    48, 49, 50, 51,
]


with pdfplumber.open(PDF_PATH) as pdf:

    print(f"PDF pages: {len(pdf.pages)}")

    # --------------------------------------------------------
    # Part A - Print complete text from known focus pages
    # --------------------------------------------------------

    print("\n" + "=" * 100)
    print("PART A - COMPLETE TEXT FROM KEY METHODOLOGY / SUMMARY PAGES")
    print("=" * 100)

    for page_number in FOCUS_PAGES:

        if page_number < 1 or page_number > len(pdf.pages):
            continue

        page = pdf.pages[page_number - 1]
        text = page.extract_text() or ""

        print("\n" + "#" * 100)
        print(f"PDF PAGE {page_number}")
        print("#" * 100)

        print(text)

    # --------------------------------------------------------
    # Part B - Search methodology window for relevant terms
    # --------------------------------------------------------

    print("\n" + "=" * 100)
    print("PART B - TARGETED CATEGORY / CLASSIFICATION SEARCH")
    print("=" * 100)

    match_count = 0

    for page_number in range(
        START_PAGE,
        min(END_PAGE, len(pdf.pages)) + 1
    ):

        page = pdf.pages[page_number - 1]
        text = page.extract_text() or ""

        if not text.strip():
            continue

        lines = text.splitlines()

        matching_indexes = []

        for index, line in enumerate(lines):

            lower_line = line.lower()

            matched_terms = [
                term
                for term in SEARCH_TERMS
                if term.lower() in lower_line
            ]

            if matched_terms:
                matching_indexes.append(
                    (index, matched_terms)
                )

        if not matching_indexes:
            continue

        print("\n" + "-" * 100)
        print(f"PDF PAGE {page_number}")
        print("-" * 100)

        printed_indexes = set()

        for index, matched_terms in matching_indexes:

            start = max(0, index - 2)
            end = min(len(lines), index + 3)

            print(
                "\nMATCHED TERMS: "
                + ", ".join(matched_terms)
            )

            for context_index in range(start, end):

                # Avoid printing identical context lines
                # repeatedly on the same page.
                key = (
                    page_number,
                    context_index,
                )

                if key in printed_indexes:
                    continue

                printed_indexes.add(key)

                print(
                    f"{context_index + 1:>4}: "
                    f"{lines[context_index]}"
                )

            match_count += 1

    # --------------------------------------------------------
    # Part C - Exact searches for the discrepancy categories
    # across the methodology/summary section
    # --------------------------------------------------------

    EXACT_TARGETS = [
        "107",
        "95",
        "134",
        "79",
        "including fishing",
    ]

    print("\n" + "=" * 100)
    print("PART C - DISCREPANCY-SPECIFIC SOURCE CONTEXT")
    print("=" * 100)

    for target in EXACT_TARGETS:

        print("\n" + "-" * 100)
        print(f"TARGET: {target}")
        print("-" * 100)

        target_found = False

        for page_number in range(
            START_PAGE,
            min(25, len(pdf.pages)) + 1
        ):

            page = pdf.pages[page_number - 1]
            text = page.extract_text() or ""
            lines = text.splitlines()

            for index, line in enumerate(lines):

                if target.lower() not in line.lower():
                    continue

                target_found = True

                print(
                    f"\nPDF PAGE {page_number}, "
                    f"LINE {index + 1}"
                )

                start = max(0, index - 2)
                end = min(len(lines), index + 3)

                for context_index in range(start, end):

                    print(
                        f"{context_index + 1:>4}: "
                        f"{lines[context_index]}"
                    )

        if not target_found:
            print("No match found in pages 12-25.")

print("\n" + "=" * 100)
print("PHASE 3 - STEP 08 DIAGNOSTIC SUMMARY")
print("=" * 100)

print(
    f"Targeted category/classification matches found: "
    f"{match_count}"
)

print(
    "\nThis step collected source evidence only."
)

print(
    "No assumption was made about which organisation "
    "causes the discrepancy."
)

print(
    "No organisation was reclassified."
)

print(
    "No raw or extracted data was modified."
)

print(
    "\nNext step must be determined from the source evidence "
    "printed above."
)
