from pathlib import Path
from collections import Counter
import csv
import re
import unicodedata
import pdfplumber

# ============================================================
# WCM PHASE 3 - STEP 17
# Trace Remaining Turnover Summary Discrepancy
#
# Purpose:
#   Investigate whether the remaining published-summary vs
#   detailed-row discrepancy in the Turnover Top 300 can be
#   linked to identifiable source evidence.
#
# Known discrepancy:
#   Detailed Agriculture/Fishing = 106 vs published 107
#   Detailed Insurance           =  96 vs published 95
#   Detailed Producer            = 133 vs published 134
#   Detailed Mutual              =  80 vs published 79
#
# IMPORTANT:
#   These numbers suggest a possible one-organisation
#   classification difference, but that is only a hypothesis.
#
# This script:
#   1. Reconfirms detailed turnover counts.
#   2. Inspects Agriculture and Insurance sector sections.
#   3. Searches turnover organisations across those sections.
#   4. Flags cross-sector appearances for review.
#
# No organisation is automatically reclassified.
# No raw data is modified.
# ============================================================

PDF_PATH = Path(
    "persona3/WCM/raw/wcm_2025_final.pdf"
)

TURNOVER_CSV = Path(
    "persona3/WCM/extracted_data/"
    "wcm_top300_turnover_raw.csv"
)

# Sector sections identified from previous source inspection.
#
# Agriculture begins around page 25.
# Industry begins around page 29.
#
# Insurance begins around page 37.
# Financial services begins around page 41.
#
# We inspect the complete intervening section ranges rather
# than only the Top-10 table pages.
AGRICULTURE_PAGES = list(
    range(25, 29)
)

INSURANCE_PAGES = list(
    range(37, 41)
)


def load_csv(path):

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as csv_file:

        return list(
            csv.DictReader(csv_file)
        )


def normalize(value):

    value = unicodedata.normalize(
        "NFKC",
        value
    )

    value = value.lower()

    value = value.replace(
        "*",
        ""
    )

    value = re.sub(
        r"[^\w\s]",
        " ",
        value,
        flags=re.UNICODE,
    )

    value = re.sub(
        r"\s+",
        " ",
        value
    )

    return value.strip()


def useful_tokens(name):

    stop_words = {
        "group",
        "cooperative",
        "co",
        "coop",
        "corporation",
        "corp",
        "limited",
        "ltd",
        "inc",
        "society",
        "association",
        "federation",
        "mutual",
        "insurance",
        "the",
        "and",
        "of",
        "de",
        "la",
        "le",
    }

    tokens = []

    for token in normalize(name).split():

        if (
            len(token) >= 5
            and token not in stop_words
        ):
            tokens.append(
                token
            )

    return set(tokens)


def extract_section_text(
    pdf,
    pages
):

    parts = []

    for page_number in pages:

        page = pdf.pages[
            page_number - 1
        ]

        text = (
            page.extract_text()
            or ""
        )

        parts.append(
            (
                page_number,
                text
            )
        )

    return parts


def find_name_evidence(
    organisation,
    section_pages
):

    org_normalized = normalize(
        organisation
    )

    tokens = useful_tokens(
        organisation
    )

    matches = []

    for page_number, text in section_pages:

        text_normalized = normalize(
            text
        )

        full_name_match = (
            len(org_normalized) >= 8
            and org_normalized
            in text_normalized
        )

        token_matches = sorted(
            token
            for token in tokens
            if token in text_normalized
        )

        # Strong token evidence requires at least:
        # - two useful tokens, OR
        # - one long distinctive token (>= 8 chars).
        strong_token_match = (
            len(token_matches) >= 2
            or any(
                len(token) >= 8
                for token in token_matches
            )
        )

        if (
            full_name_match
            or strong_token_match
        ):

            matches.append(
                {
                    "page": page_number,
                    "full_name_match":
                        full_name_match,
                    "tokens":
                        token_matches,
                }
            )

    return matches


print("=" * 120)
print(
    "WCM PHASE 3 - STEP 17 - "
    "TRACE TURNOVER SUMMARY DISCREPANCY"
)
print("=" * 120)

print(
    f"\nPDF exists: "
    f"{PDF_PATH.exists()}"
)

print(
    f"Turnover CSV exists: "
    f"{TURNOVER_CSV.exists()}"
)

if not PDF_PATH.exists():

    raise SystemExit(
        "SOURCE CHECK: FAIL - PDF NOT FOUND"
    )

if not TURNOVER_CSV.exists():

    raise SystemExit(
        "SOURCE CHECK: FAIL - TURNOVER CSV NOT FOUND"
    )


records = load_csv(
    TURNOVER_CSV
)

print(
    f"\nTurnover rows loaded: "
    f"{len(records)}"
)

if len(records) != 300:

    raise SystemExit(
        "ROW COUNT CHECK: FAIL - TURNOVER != 300"
    )


# ------------------------------------------------------------
# PART A
# Reconfirm detailed row-level discrepancy.
# ------------------------------------------------------------

activity_counts = Counter(
    record[
        "economic_activity"
    ].strip()
    for record in records
)

type_counts = Counter(
    record["type"].strip()
    for record in records
)


agriculture_detailed = (
    activity_counts[
        "Agriculture and food industries"
    ]
    +
    activity_counts[
        "Fishing"
    ]
)

insurance_detailed = (
    activity_counts[
        "Insurance"
    ]
)


print("\n" + "=" * 120)
print(
    "PART A - RECONFIRM TURNOVER ROW COUNTS"
)
print("=" * 120)

print(
    f"Agriculture + Fishing: "
    f"{agriculture_detailed}"
)

print(
    f"Insurance:             "
    f"{insurance_detailed}"
)

print(
    f"Producer:              "
    f"{type_counts['Producer']}"
)

print(
    f"Mutual:                "
    f"{type_counts['Mutual']}"
)


# ------------------------------------------------------------
# PART B
# Extract complete Agriculture and Insurance section text.
# ------------------------------------------------------------

print("\n" + "=" * 120)
print(
    "PART B - SECTOR SECTION COVERAGE"
)
print("=" * 120)


with pdfplumber.open(
    PDF_PATH
) as pdf:

    agriculture_section = (
        extract_section_text(
            pdf,
            AGRICULTURE_PAGES
        )
    )

    insurance_section = (
        extract_section_text(
            pdf,
            INSURANCE_PAGES
        )
    )


print(
    "Agriculture pages inspected: "
    + ", ".join(
        str(page)
        for page in AGRICULTURE_PAGES
    )
)

print(
    "Insurance pages inspected:   "
    + ", ".join(
        str(page)
        for page in INSURANCE_PAGES
    )
)


# ------------------------------------------------------------
# PART C
# Search all detailed-turnover organisations in both sector
# sections.
# ------------------------------------------------------------

search_results = []


for record in records:

    agriculture_matches = (
        find_name_evidence(
            record["organisation"],
            agriculture_section
        )
    )

    insurance_matches = (
        find_name_evidence(
            record["organisation"],
            insurance_section
        )
    )

    search_results.append(
        {
            "record": record,
            "agriculture_matches":
                agriculture_matches,
            "insurance_matches":
                insurance_matches,
        }
    )


print("\n" + "=" * 120)
print(
    "PART C - MATCH COUNTS BY TURNOVER ROW CLASSIFICATION"
)
print("=" * 120)


summary = Counter()


for result in search_results:

    record = result["record"]

    activity = (
        record[
            "economic_activity"
        ].strip()
    )

    in_agriculture_section = bool(
        result[
            "agriculture_matches"
        ]
    )

    in_insurance_section = bool(
        result[
            "insurance_matches"
        ]
    )

    if in_agriculture_section:

        summary[
            (
                activity,
                "Agriculture section"
            )
        ] += 1

    if in_insurance_section:

        summary[
            (
                activity,
                "Insurance section"
            )
        ] += 1


for (
    activity,
    section
), count in sorted(
    summary.items(),
    key=lambda item: (
        item[0][1],
        item[0][0],
    )
):

    print(
        f"{count:>3} | "
        f"{activity:<35} | "
        f"{section}"
    )


# ------------------------------------------------------------
# PART D
# Most relevant anomaly search:
#
# Rows classified Insurance in detailed Top300 but appearing
# in Agriculture section.
#
# These are only REVIEW CANDIDATES.
# ------------------------------------------------------------

insurance_in_agriculture = []


for result in search_results:

    record = result["record"]

    if (
        record[
            "economic_activity"
        ].strip()
        == "Insurance"
        and result[
            "agriculture_matches"
        ]
    ):

        insurance_in_agriculture.append(
            result
        )


print("\n" + "=" * 120)
print(
    "PART D - INSURANCE ROWS WITH "
    "AGRICULTURE-SECTION NAME EVIDENCE"
)
print("=" * 120)

print(
    "Candidates found: "
    f"{len(insurance_in_agriculture)}"
)


for result in insurance_in_agriculture:

    record = result["record"]

    print("\n" + "-" * 120)

    print(
        f"Rank: "
        f"{record['rank_2023']}"
    )

    print(
        f"Organisation: "
        f"{record['organisation']}"
    )

    print(
        f"Country: "
        f"{record['country']}"
    )

    print(
        f"Detailed activity: "
        f"{record['economic_activity']}"
    )

    print(
        f"Detailed type: "
        f"{record['type']}"
    )

    print(
        f"Turnover PDF page: "
        f"{record['source_pdf_page']}"
    )

    print(
        "Agriculture section evidence:"
    )

    for match in result[
        "agriculture_matches"
    ]:

        print(
            f"  PDF page "
            f"{match['page']} | "
            f"full-name="
            f"{match['full_name_match']} | "
            f"tokens="
            f"{match['tokens']}"
        )


# ------------------------------------------------------------
# PART E
# Reverse diagnostic:
#
# Agriculture/Fishing rows appearing in Insurance section.
# ------------------------------------------------------------

agriculture_in_insurance = []


for result in search_results:

    record = result["record"]

    if (
        record[
            "economic_activity"
        ].strip()
        in {
            "Agriculture and food industries",
            "Fishing",
        }
        and result[
            "insurance_matches"
        ]
    ):

        agriculture_in_insurance.append(
            result
        )


print("\n" + "=" * 120)
print(
    "PART E - AGRICULTURE/FISHING ROWS WITH "
    "INSURANCE-SECTION NAME EVIDENCE"
)
print("=" * 120)

print(
    "Candidates found: "
    f"{len(agriculture_in_insurance)}"
)


for result in agriculture_in_insurance:

    record = result["record"]

    print("\n" + "-" * 120)

    print(
        f"Rank: "
        f"{record['rank_2023']}"
    )

    print(
        f"Organisation: "
        f"{record['organisation']}"
    )

    print(
        f"Country: "
        f"{record['country']}"
    )

    print(
        f"Detailed activity: "
        f"{record['economic_activity']}"
    )

    print(
        f"Detailed type: "
        f"{record['type']}"
    )

    print(
        "Insurance section evidence:"
    )

    for match in result[
        "insurance_matches"
    ]:

        print(
            f"  PDF page "
            f"{match['page']} | "
            f"full-name="
            f"{match['full_name_match']} | "
            f"tokens="
            f"{match['tokens']}"
        )


# ------------------------------------------------------------
# PART F
# Specifically isolate candidates matching BOTH dimensions
# suggested by the numerical discrepancy:
#
# detailed = Insurance + Mutual
# agriculture-section evidence = yes
#
# This does NOT mean they should be reclassified.
# ------------------------------------------------------------

pattern_candidates = []


for result in insurance_in_agriculture:

    record = result["record"]

    if (
        record["type"].strip()
        == "Mutual"
    ):

        pattern_candidates.append(
            result
        )


print("\n" + "=" * 120)
print(
    "PART F - INSURANCE + MUTUAL ROWS WITH "
    "AGRICULTURE-SECTION EVIDENCE"
)
print("=" * 120)

print(
    "Pattern candidates found: "
    f"{len(pattern_candidates)}"
)


for result in pattern_candidates:

    record = result["record"]

    print("\n" + "-" * 120)

    print(
        f"Rank {record['rank_2023']} | "
        f"{record['organisation']} | "
        f"{record['country']} | "
        f"{record['economic_activity']} | "
        f"{record['type']}"
    )

    print(
        "Agriculture evidence pages: "
        + ", ".join(
            str(
                match["page"]
            )
            for match in result[
                "agriculture_matches"
            ]
        )
    )


# ------------------------------------------------------------
# PART G
# Print the actual lines containing candidate evidence.
#
# This is necessary because token matching can create false
# positives. We inspect source text before making any claim.
# ------------------------------------------------------------

print("\n" + "=" * 120)
print(
    "PART G - SOURCE LINES FOR PATTERN CANDIDATES"
)
print("=" * 120)


if not pattern_candidates:

    print(
        "No pattern candidates were generated."
    )

else:

    with pdfplumber.open(
        PDF_PATH
    ) as pdf:

        for result in pattern_candidates:

            record = result["record"]

            tokens = useful_tokens(
                record["organisation"]
            )

            print("\n" + "#" * 120)

            print(
                f"{record['organisation']} "
                f"(rank {record['rank_2023']})"
            )

            print("#" * 120)

            pages_to_check = sorted(
                {
                    match["page"]
                    for match in result[
                        "agriculture_matches"
                    ]
                }
            )

            for page_number in pages_to_check:

                page = pdf.pages[
                    page_number - 1
                ]

                text = (
                    page.extract_text()
                    or ""
                )

                lines = text.splitlines()

                print(
                    f"\nPDF PAGE "
                    f"{page_number}"
                )

                found = False

                for line_number, line in enumerate(
                    lines,
                    start=1
                ):

                    normalized_line = (
                        normalize(line)
                    )

                    matched_tokens = [
                        token
                        for token in tokens
                        if token
                        in normalized_line
                    ]

                    if matched_tokens:

                        found = True

                        print(
                            f"{line_number:>4}: "
                            f"{line}"
                        )

                        print(
                            "      matched tokens: "
                            + ", ".join(
                                sorted(
                                    matched_tokens
                                )
                            )
                        )

                if not found:

                    print(
                        "No candidate token line "
                        "found."
                    )


# ------------------------------------------------------------
# Final diagnostic summary
# ------------------------------------------------------------

print("\n" + "=" * 120)
print(
    "PHASE 3 - STEP 17 DIAGNOSTIC SUMMARY"
)
print("=" * 120)

print(
    f"Insurance rows with Agriculture-section "
    f"evidence: "
    f"{len(insurance_in_agriculture)}"
)

print(
    f"Agriculture/Fishing rows with "
    f"Insurance-section evidence: "
    f"{len(agriculture_in_insurance)}"
)

print(
    f"Insurance + Mutual pattern candidates: "
    f"{len(pattern_candidates)}"
)

print(
    "\nCandidate presence in a sector section "
    "does NOT by itself prove alternate classification."
)

print(
    "Source lines must be reviewed before any "
    "classification conclusion."
)

print(
    "No organisation was reclassified."
)

print(
    "No raw or extracted data was modified."
)
