from pathlib import Path
import csv
import re
import pdfplumber

# ============================================================
# WCM PHASE 3 - STEP 07
# Trace Insurance + Mutual Classification Discrepancy
#
# Purpose:
#   Investigate whether an organisation classified as
#   Insurance + Mutual in the Top 300 turnover raw dataset
#   has a different type classification in the WCM
#   Insurance sector ranking.
#
# Diagnostic only.
# No raw data is modified or reclassified.
# ============================================================

PDF_PATH = Path(
    "persona3/WCM/raw/wcm_2025_final.pdf"
)

CSV_PATH = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)


def normalise_name(value):
    """
    Comparison helper only.
    Does not alter source data.
    """
    value = value.lower()
    value = value.replace("’", "'")
    value = re.sub(r"[^a-z0-9]+", " ", value)
    return " ".join(value.split())


print("=" * 100)
print("WCM PHASE 3 - STEP 07 - TRACE INSURANCE + MUTUAL CLASSIFICATION")
print("=" * 100)

print(f"\nPDF exists: {PDF_PATH.exists()}")
print(f"CSV exists: {CSV_PATH.exists()}")

if not PDF_PATH.exists():
    raise SystemExit("SOURCE CHECK: FAIL - PDF NOT FOUND")

if not CSV_PATH.exists():
    raise SystemExit("SOURCE CHECK: FAIL - CSV NOT FOUND")

# ------------------------------------------------------------
# Load Top 300 turnover raw data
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

# ------------------------------------------------------------
# Identify Insurance + Mutual candidates
# ------------------------------------------------------------

candidates = [
    record
    for record in records
    if record["economic_activity"].strip() == "Insurance"
    and record["type"].strip() == "Mutual"
]

print("\n===== TOP 300 INSURANCE + MUTUAL CANDIDATES =====")
print(f"Candidate count: {len(candidates)}")

for record in candidates:

    print(
        f"Rank {record['rank_2023']:>3} | "
        f"{record['organisation']} | "
        f"{record['country']} | "
        f"Turnover {record['turnover_2023_usd_bn']} | "
        f"PDF page {record['source_pdf_page']}"
    )

# ------------------------------------------------------------
# Extract Insurance sector ranking pages
#
# Step 06 showed:
#   page 37 = Insurance section introduction
#   page 38 = Insurance turnover ranking
#
# We inspect a small controlled window around this section
# instead of searching the entire PDF blindly.
# ------------------------------------------------------------

INSURANCE_PAGES = [37, 38]

insurance_page_text = {}

with pdfplumber.open(PDF_PATH) as pdf:

    for page_number in INSURANCE_PAGES:

        page = pdf.pages[page_number - 1]
        text = page.extract_text() or ""

        insurance_page_text[page_number] = text

print("\n===== INSURANCE SECTION SOURCE CHECK =====")

for page_number, text in insurance_page_text.items():

    print(
        f"PDF page {page_number}: "
        f"{len(text)} extracted characters"
    )

# ------------------------------------------------------------
# Search each candidate in the Insurance section
# ------------------------------------------------------------

print("\n" + "=" * 100)
print("CANDIDATE MATCHES IN INSURANCE SECTION")
print("=" * 100)

candidate_results = []

for candidate in candidates:

    organisation = candidate["organisation"].strip()
    normalised_org = normalise_name(organisation)

    matches = []

    for page_number, text in insurance_page_text.items():

        lines = text.splitlines()

        for line_number, line in enumerate(lines, start=1):

            normalised_line = normalise_name(line)

            # Exact normalised organisation-name containment.
            # This is intentionally conservative.
            if (
                normalised_org
                and normalised_org in normalised_line
            ):
                matches.append(
                    (
                        page_number,
                        line_number,
                        line,
                    )
                )

    candidate_results.append(
        {
            "rank": candidate["rank_2023"],
            "organisation": organisation,
            "matches": matches,
        }
    )

    print("\n" + "-" * 100)

    print(
        f"Top 300 rank {candidate['rank_2023']} | "
        f"{organisation}"
    )

    if not matches:
        print("Insurance sector table match: NOT FOUND")
        continue

    print(
        f"Insurance sector table match count: "
        f"{len(matches)}"
    )

    for page_number, line_number, line in matches:

        print(
            f"PDF page {page_number}, "
            f"line {line_number}: {line}"
        )

# ------------------------------------------------------------
# Broader diagnostic:
# Print the complete extracted Insurance turnover table text.
#
# This lets us inspect organisations whose names may wrap
# across multiple PDF lines and therefore fail conservative
# automatic name matching.
# ------------------------------------------------------------

print("\n" + "=" * 100)
print("RAW INSURANCE TURNOVER TABLE TEXT - PDF PAGE 38")
print("=" * 100)

print(insurance_page_text.get(38, ""))

# ------------------------------------------------------------
# Summary
# ------------------------------------------------------------

found_count = sum(
    1
    for result in candidate_results
    if result["matches"]
)

not_found = [
    result
    for result in candidate_results
    if not result["matches"]
]

print("\n" + "=" * 100)
print("PHASE 3 - STEP 07 DIAGNOSTIC SUMMARY")
print("=" * 100)

print(
    f"Insurance + Mutual candidates in Top 300: "
    f"{len(candidates)}"
)

print(
    f"Candidates automatically matched in "
    f"Insurance section: {found_count}"
)

print(
    f"Candidates not automatically matched: "
    f"{len(not_found)}"
)

if not_found:

    print("\nNot automatically matched:")

    for result in not_found:

        print(
            f"Rank {result['rank']} | "
            f"{result['organisation']}"
        )

print(
    "\nIMPORTANT:"
)

print(
    "NOT FOUND does not mean the organisation is absent. "
    "PDF line wrapping may prevent exact automatic matching."
)

print(
    "This step does not yet decide which organisation causes "
    "the published-summary discrepancy."
)

print(
    "No organisation was reclassified."
)

print(
    "No source data was modified."
)
