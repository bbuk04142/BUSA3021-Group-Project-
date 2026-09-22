from pathlib import Path
from difflib import SequenceMatcher
import csv
import re
import unicodedata
import pdfplumber

# ============================================================
# WCM PHASE 3 - STEP 14
# Validate Extended Organisation Matches
#
# Purpose:
#   1. Validate the Step 13 Kokumin Kyosai / Zenrosai
#      candidate against the original PDF.
#
#   2. Search the remaining unmatched organisations for
#      possible short-name vs long-official-name matches that
#      simple string similarity may miss.
#
# Candidate generation uses:
#   - country agreement
#   - economic activity agreement
#   - type agreement
#   - normalized name containment / token evidence
#
# IMPORTANT:
#   Candidate generation is not proof of identity.
#   No CSV is modified.
#   No organisation is merged or reclassified.
# ============================================================

PDF_PATH = Path(
    "persona3/WCM/raw/wcm_2025_final.pdf"
)

TURNOVER_CSV = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)

GDP_CSV = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv"
)


def load_csv(path):
    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as csv_file:
        return list(csv.DictReader(csv_file))


def conservative_name(value):
    value = value.lower()
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def diagnostic_name(value):
    value = unicodedata.normalize(
        "NFKC",
        value
    )

    value = value.lower()
    value = value.replace("*", "")

    value = re.sub(
        r"\s*-\s*",
        "-",
        value
    )

    value = re.sub(
        r"\s*/\s*",
        "/",
        value
    )

    value = re.sub(
        r"[^\w\s]",
        "",
        value,
        flags=re.UNICODE,
    )

    value = re.sub(
        r"\s+",
        " ",
        value
    )

    return value.strip()


def name_tokens(value):
    """
    Produce useful name tokens for diagnostic comparison.

    Very short tokens are excluded because words such as
    'co', 'sa', or 'ltd' are weak identity evidence.
    """
    normalized = diagnostic_name(value)

    tokens = {
        token
        for token in normalized.split()
        if len(token) >= 4
    }

    return tokens


def find_records(records, text):
    target = diagnostic_name(text)

    results = []

    for record in records:
        name = diagnostic_name(
            record["organisation"]
        )

        if target in name or name in target:
            results.append(record)

    return results


def print_pdf_context(
    pdf,
    page_number,
    search_terms,
):
    page = pdf.pages[page_number - 1]

    text = page.extract_text() or ""
    lines = text.splitlines()

    print(
        f"\nPDF PAGE {page_number}"
    )

    found_any = False

    for index, line in enumerate(lines):

        normalized_line = diagnostic_name(line)

        if any(
            diagnostic_name(term)
            in normalized_line
            for term in search_terms
        ):
            found_any = True

            start = max(
                0,
                index - 2
            )

            end = min(
                len(lines),
                index + 3
            )

            for line_index in range(
                start,
                end
            ):
                print(
                    f"{line_index + 1:>4}: "
                    f"{lines[line_index]}"
                )

            print("-" * 80)

    if not found_any:
        print(
            "Target not detected in extracted page text."
        )


print("=" * 114)
print("WCM PHASE 3 - STEP 14 - VALIDATE EXTENDED ORGANISATION MATCHES")
print("=" * 114)

print(f"\nPDF exists:      {PDF_PATH.exists()}")
print(f"Turnover exists: {TURNOVER_CSV.exists()}")
print(f"GDP exists:      {GDP_CSV.exists()}")

if not PDF_PATH.exists():
    raise SystemExit(
        "SOURCE CHECK: FAIL - PDF NOT FOUND"
    )

if not TURNOVER_CSV.exists():
    raise SystemExit(
        "SOURCE CHECK: FAIL - TURNOVER CSV NOT FOUND"
    )

if not GDP_CSV.exists():
    raise SystemExit(
        "SOURCE CHECK: FAIL - GDP CSV NOT FOUND"
    )


turnover_records = load_csv(
    TURNOVER_CSV
)

gdp_records = load_csv(
    GDP_CSV
)

print(f"\nTurnover rows: {len(turnover_records)}")
print(f"GDP rows:      {len(gdp_records)}")

if len(turnover_records) != 300:
    raise SystemExit(
        "ROW COUNT CHECK: FAIL - TURNOVER != 300"
    )

if len(gdp_records) != 300:
    raise SystemExit(
        "ROW COUNT CHECK: FAIL - GDP != 300"
    )


# ------------------------------------------------------------
# PART A
# Validate Kokumin Kyosai / Zenrosai candidate.
# ------------------------------------------------------------

print("\n" + "=" * 114)
print("PART A - KOKUMIN KYOSAI / ZENROSAI CANDIDATE")
print("=" * 114)

turnover_kokumin = [
    record
    for record in turnover_records
    if "kokumin kyosai"
    in record["organisation"].lower()
]

gdp_kokumin = [
    record
    for record in gdp_records
    if "kokumin kyosai"
    in record["organisation"].lower()
]

print("\nTURNOVER RECORDS:")

for record in turnover_kokumin:
    print(
        f"Rank {record['rank_2023']} | "
        f"{record['organisation']} | "
        f"{record['country']} | "
        f"{record['economic_activity']} | "
        f"{record['type']} | "
        f"PDF page {record['source_pdf_page']}"
    )

print("\nGDP RECORDS:")

for record in gdp_kokumin:
    print(
        f"Rank {record['rank_2023']} | "
        f"{record['organisation']} | "
        f"{record['country']} | "
        f"{record['economic_activity']} | "
        f"{record['type']} | "
        f"PDF page {record['source_pdf_page']}"
    )


with pdfplumber.open(PDF_PATH) as pdf:

    print(
        "\nSOURCE CONTEXT - TURNOVER"
    )

    for record in turnover_kokumin:
        print_pdf_context(
            pdf,
            int(record["source_pdf_page"]),
            [
                "Kokumin Kyosai",
                "Zenrosai",
            ],
        )

    print(
        "\nSOURCE CONTEXT - GDP"
    )

    for record in gdp_kokumin:
        print_pdf_context(
            pdf,
            int(record["source_pdf_page"]),
            [
                "Kokumin Kyosai",
                "Zenrosai",
            ],
        )


# ------------------------------------------------------------
# PART B
# Reproduce Step 13 matched population so we can isolate
# only the still-unmatched records.
# ------------------------------------------------------------

turnover_conservative = {
    conservative_name(record["organisation"]): record
    for record in turnover_records
}

gdp_conservative = {
    conservative_name(record["organisation"]): record
    for record in gdp_records
}

shared_conservative = (
    set(turnover_conservative)
    & set(gdp_conservative)
)

matched_turnover_names = set(
    shared_conservative
)

matched_gdp_names = set(
    shared_conservative
)


turnover_unmatched = [
    record
    for record in turnover_records
    if conservative_name(
        record["organisation"]
    ) not in matched_turnover_names
]

gdp_unmatched = [
    record
    for record in gdp_records
    if conservative_name(
        record["organisation"]
    ) not in matched_gdp_names
]


# Remove Step 13 diagnostic-normalized exact matches.

turnover_diag = {}

for record in turnover_unmatched:
    turnover_diag.setdefault(
        diagnostic_name(
            record["organisation"]
        ),
        []
    ).append(record)


gdp_diag = {}

for record in gdp_unmatched:
    gdp_diag.setdefault(
        diagnostic_name(
            record["organisation"]
        ),
        []
    ).append(record)


diag_shared = (
    set(turnover_diag)
    & set(gdp_diag)
)


step13_turnover_matched_ids = set()
step13_gdp_matched_ids = set()


for key in diag_shared:

    if (
        len(turnover_diag[key]) == 1
        and len(gdp_diag[key]) == 1
    ):
        step13_turnover_matched_ids.add(
            id(turnover_diag[key][0])
        )

        step13_gdp_matched_ids.add(
            id(gdp_diag[key][0])
        )


remaining_turnover = [
    record
    for record in turnover_unmatched
    if id(record)
    not in step13_turnover_matched_ids
]

remaining_gdp = [
    record
    for record in gdp_unmatched
    if id(record)
    not in step13_gdp_matched_ids
]


# Remove Kokumin pair from the remaining pool because Part A
# investigates it separately.

remaining_turnover_for_search = [
    record
    for record in remaining_turnover
    if "kokumin kyosai"
    not in record["organisation"].lower()
]

remaining_gdp_for_search = [
    record
    for record in remaining_gdp
    if "kokumin kyosai"
    not in record["organisation"].lower()
]


print("\n" + "=" * 114)
print("PART B - REMAINING SEARCH POPULATION")
print("=" * 114)

print(
    f"Remaining turnover records after Step 13 "
    f"exact-name recovery: {len(remaining_turnover)}"
)

print(
    f"Remaining GDP records after Step 13 "
    f"exact-name recovery: {len(remaining_gdp)}"
)

print(
    "After excluding Kokumin candidate:"
)

print(
    f"  Turnover search population: "
    f"{len(remaining_turnover_for_search)}"
)

print(
    f"  GDP search population: "
    f"{len(remaining_gdp_for_search)}"
)


# ------------------------------------------------------------
# PART C
# Search for short-name / long-name candidates.
#
# We require classification context to agree:
#   country
#   economic activity
#   type
#
# Then name evidence must satisfy at least one:
#   - normalized containment
#   - substantial token overlap
#
# This remains candidate generation only.
# ------------------------------------------------------------

extended_candidates = []


for turnover_record in remaining_turnover_for_search:

    turnover_name = diagnostic_name(
        turnover_record["organisation"]
    )

    turnover_tokens = name_tokens(
        turnover_record["organisation"]
    )

    for gdp_record in remaining_gdp_for_search:

        # Require contextual agreement first.
        if (
            turnover_record["country"].strip()
            != gdp_record["country"].strip()
        ):
            continue

        if (
            turnover_record["economic_activity"].strip()
            != gdp_record["economic_activity"].strip()
        ):
            continue

        if (
            turnover_record["type"].strip()
            != gdp_record["type"].strip()
        ):
            continue

        gdp_name = diagnostic_name(
            gdp_record["organisation"]
        )

        gdp_tokens = name_tokens(
            gdp_record["organisation"]
        )

        containment = (
            turnover_name in gdp_name
            or gdp_name in turnover_name
        )

        shared_tokens = (
            turnover_tokens
            & gdp_tokens
        )

        smaller_token_count = min(
            len(turnover_tokens),
            len(gdp_tokens),
        )

        if smaller_token_count:
            token_overlap_ratio = (
                len(shared_tokens)
                / smaller_token_count
            )
        else:
            token_overlap_ratio = 0.0

        similarity = SequenceMatcher(
            None,
            turnover_name,
            gdp_name,
        ).ratio()

        strong_token_overlap = (
            len(shared_tokens) >= 1
            and token_overlap_ratio >= 0.50
        )

        if containment or strong_token_overlap:

            extended_candidates.append(
                {
                    "turnover": turnover_record,
                    "gdp": gdp_record,
                    "containment": containment,
                    "shared_tokens": sorted(
                        shared_tokens
                    ),
                    "token_overlap_ratio":
                        token_overlap_ratio,
                    "similarity": similarity,
                }
            )


extended_candidates.sort(
    key=lambda item: (
        not item["containment"],
        -item["token_overlap_ratio"],
        -item["similarity"],
    )
)


print("\n" + "=" * 114)
print("PART C - EXTENDED SAME-ORGANISATION CANDIDATES")
print("=" * 114)

print(
    f"Candidate pairs found: "
    f"{len(extended_candidates)}"
)


for candidate in extended_candidates:

    turnover_record = candidate["turnover"]
    gdp_record = candidate["gdp"]

    print("\n" + "-" * 114)

    print(
        f"TURNOVER rank "
        f"{turnover_record['rank_2023']}: "
        f"{turnover_record['organisation']}"
    )

    print(
        f"GDP rank "
        f"{gdp_record['rank_2023']}: "
        f"{gdp_record['organisation']}"
    )

    print(
        f"Country: "
        f"{turnover_record['country']}"
    )

    print(
        "Classification: "
        f"{turnover_record['economic_activity']} | "
        f"{turnover_record['type']}"
    )

    print(
        f"Name containment: "
        f"{candidate['containment']}"
    )

    print(
        "Shared useful tokens: "
        + (
            ", ".join(
                candidate["shared_tokens"]
            )
            if candidate["shared_tokens"]
            else "None"
        )
    )

    print(
        f"Token overlap ratio: "
        f"{candidate['token_overlap_ratio']:.4f}"
    )

    print(
        f"Sequence similarity: "
        f"{candidate['similarity']:.4f}"
    )

    print(
        f"Turnover PDF page: "
        f"{turnover_record['source_pdf_page']}"
    )

    print(
        f"GDP PDF page: "
        f"{gdp_record['source_pdf_page']}"
    )


# ------------------------------------------------------------
# PART D
# Specifically report whether expected diagnostic examples
# SACMI and GESCO were found.
# ------------------------------------------------------------

print("\n" + "=" * 114)
print("PART D - TARGETED CHECK: SACMI AND GESCO")
print("=" * 114)

for target in [
    "SACMI",
    "Gesco",
]:

    target_lower = target.lower()

    matches = [
        candidate
        for candidate in extended_candidates
        if (
            target_lower
            in candidate[
                "turnover"
            ]["organisation"].lower()
            or
            target_lower
            in candidate[
                "gdp"
            ]["organisation"].lower()
        )
    ]

    print(
        f"\n{target}: "
        f"{len(matches)} candidate pair(s)"
    )

    for candidate in matches:

        print(
            "  TURNOVER: "
            f"{candidate['turnover']['organisation']}"
        )

        print(
            "  GDP:      "
            f"{candidate['gdp']['organisation']}"
        )


# ------------------------------------------------------------
# PART E
# PDF source contexts for extended candidates.
#
# This prints evidence from both reported source pages.
# No automatic identity decision is made.
# ------------------------------------------------------------

print("\n" + "=" * 114)
print("PART E - PDF CONTEXT FOR EXTENDED CANDIDATES")
print("=" * 114)


with pdfplumber.open(PDF_PATH) as pdf:

    for candidate in extended_candidates:

        turnover_record = candidate["turnover"]
        gdp_record = candidate["gdp"]

        print("\n" + "#" * 114)

        print(
            "TURNOVER NAME: "
            f"{turnover_record['organisation']}"
        )

        print(
            "GDP NAME:      "
            f"{gdp_record['organisation']}"
        )

        print("#" * 114)

        turnover_search_term = (
            turnover_record["organisation"]
            .split()[0]
        )

        gdp_search_term = (
            gdp_record["organisation"]
            .split()[0]
        )

        print("\nTURNOVER SOURCE:")

        print_pdf_context(
            pdf,
            int(
                turnover_record[
                    "source_pdf_page"
                ]
            ),
            [
                turnover_search_term,
            ],
        )

        print("\nGDP SOURCE:")

        print_pdf_context(
            pdf,
            int(
                gdp_record[
                    "source_pdf_page"
                ]
            ),
            [
                gdp_search_term,
            ],
        )


# ------------------------------------------------------------
# Final summary
# ------------------------------------------------------------

print("\n" + "=" * 114)
print("PHASE 3 - STEP 14 DIAGNOSTIC SUMMARY")
print("=" * 114)

print(
    f"Kokumin turnover records found: "
    f"{len(turnover_kokumin)}"
)

print(
    f"Kokumin GDP records found: "
    f"{len(gdp_kokumin)}"
)

print(
    f"Extended candidate pairs found: "
    f"{len(extended_candidates)}"
)

print(
    "\nThe Kokumin pair and all extended name candidates "
    "were inspected using source-page context."
)

print(
    "Country/activity/type agreement and name similarity "
    "are supporting evidence, not automatic proof."
)

print(
    "No organisation was automatically merged."
)

print(
    "No organisation was reclassified."
)

print(
    "No raw or extracted data was modified."
)
