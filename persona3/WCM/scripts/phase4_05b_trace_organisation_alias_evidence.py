from pathlib import Path
import csv
import re

try:
    import pdfplumber
except ImportError:
    raise SystemExit(
        "ERROR: pdfplumber is not available in the active environment."
    )


# ============================================================
# WCM PHASE 4 - STEP 05B
# Trace Organisation Alias Evidence
#
# Reason:
#   Step 05 confirmed five safe formatting-only matches,
#   but the proposed Gesco and SACMI long-name aliases were
#   not present in either raw CSV.
#
# Purpose:
#   Trace Gesco, SACMI and Kokumin Kyosai across:
#
#   1. Turnover raw CSV
#   2. GDP raw CSV
#   3. Full WCM source PDF text
#
# This step does NOT create or apply aliases.
# It only gathers evidence.
#
# IMPORTANT:
#   - Raw CSV files are read only.
#   - PDF is read only.
#   - No fuzzy matching is used.
#   - No cleaned dataset is created.
# ============================================================


TURNOVER_CSV = Path(
    "persona3/WCM/extracted_data/"
    "wcm_top300_turnover_raw.csv"
)

GDP_CSV = Path(
    "persona3/WCM/extracted_data/"
    "wcm_top300_turnover_gdp_per_capita_raw.csv"
)

PDF_PATH = Path(
    "persona3/WCM/raw/wcm_2025_final.pdf"
)


SEARCH_GROUPS = {
    "GESCO": [
        "gesco",
    ],
    "SACMI": [
        "sacmi",
    ],
    "KOKUMIN_KYOSAI": [
        "kokumin",
        "zenrosai",
    ],
}


def load_csv(path):

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


def normalise_search_text(text):

    text = text.casefold()

    text = (
        text
        .replace("’", "'")
        .replace("‘", "'")
        .replace("–", "-")
        .replace("—", "-")
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


def row_contains_terms(row, terms):

    searchable = " | ".join(
        str(value)
        for value in row.values()
        if value is not None
    )

    searchable = normalise_search_text(
        searchable
    )

    return any(
        term.casefold() in searchable
        for term in terms
    )


def print_csv_hits(
    dataset_name,
    rows,
    terms
):

    hits = [
        row
        for row in rows
        if row_contains_terms(
            row,
            terms
        )
    ]

    print(
        f"\n{dataset_name} hits: "
        f"{len(hits)}"
    )

    for row in hits:

        print(
            f"  rank={row.get('rank_2023', '')} | "
            f"organisation={row.get('organisation', '')} | "
            f"country={row.get('country', '')} | "
            f"activity={row.get('economic_activity', '')} | "
            f"type={row.get('type', '')} | "
            f"PDF page={row.get('source_pdf_page', '')}"
        )

    return hits


turnover = load_csv(
    TURNOVER_CSV
)

gdp = load_csv(
    GDP_CSV
)


print("=" * 120)
print(
    "WCM PHASE 4 - STEP 05B - "
    "TRACE ORGANISATION ALIAS EVIDENCE"
)
print("=" * 120)


print("\nSOURCE CHECK")

print(
    f"Turnover CSV exists: "
    f"{TURNOVER_CSV.exists()}"
)

print(
    f"GDP CSV exists:      "
    f"{GDP_CSV.exists()}"
)

print(
    f"WCM PDF exists:      "
    f"{PDF_PATH.exists()}"
)

print(
    f"Turnover rows:        "
    f"{len(turnover)}"
)

print(
    f"GDP rows:             "
    f"{len(gdp)}"
)


# ============================================================
# PART A - RAW CSV TRACE
# ============================================================

print("\n" + "=" * 120)
print("PART A - RAW CSV TRACE")
print("=" * 120)


csv_results = {}


for group_name, terms in (
    SEARCH_GROUPS.items()
):

    print(
        "\n" + "-" * 120
    )

    print(
        f"SEARCH GROUP: {group_name}"
    )

    print(
        "Terms:",
        ", ".join(terms)
    )

    turnover_hits = print_csv_hits(
        "TURNOVER",
        turnover,
        terms
    )

    gdp_hits = print_csv_hits(
        "GDP",
        gdp,
        terms
    )

    csv_results[group_name] = {
        "turnover": turnover_hits,
        "gdp": gdp_hits,
    }


# ============================================================
# PART B - PDF TEXT TRACE
# ============================================================

print("\n" + "=" * 120)
print("PART B - FULL PDF TEXT TRACE")
print("=" * 120)


pdf_hits = {
    group_name: []
    for group_name in SEARCH_GROUPS
}


with pdfplumber.open(
    PDF_PATH
) as pdf:

    print(
        f"\nPDF pages opened: "
        f"{len(pdf.pages)}"
    )

    for page_number, page in enumerate(
        pdf.pages,
        start=1
    ):

        text = (
            page.extract_text()
            or ""
        )

        normalised_text = (
            normalise_search_text(text)
        )

        for group_name, terms in (
            SEARCH_GROUPS.items()
        ):

            matched_terms = [
                term
                for term in terms
                if term.casefold()
                in normalised_text
            ]

            if not matched_terms:
                continue

            lines = [
                line.strip()
                for line in text.splitlines()
                if line.strip()
            ]

            relevant_lines = []

            for line in lines:

                normalised_line = (
                    normalise_search_text(
                        line
                    )
                )

                if any(
                    term.casefold()
                    in normalised_line
                    for term in terms
                ):

                    relevant_lines.append(
                        line
                    )

            pdf_hits[
                group_name
            ].append(
                {
                    "page": page_number,
                    "terms": matched_terms,
                    "lines": relevant_lines,
                }
            )


for group_name in SEARCH_GROUPS:

    print(
        "\n" + "-" * 120
    )

    print(
        f"PDF SEARCH GROUP: "
        f"{group_name}"
    )

    hits = pdf_hits[
        group_name
    ]

    print(
        f"Pages containing search term(s): "
        f"{len(hits)}"
    )

    for hit in hits:

        print(
            f"\n  PDF page "
            f"{hit['page']} | "
            f"matched terms: "
            f"{', '.join(hit['terms'])}"
        )

        if hit["lines"]:

            for line in hit["lines"]:

                print(
                    f"    {line}"
                )

        else:

            print(
                "    Term detected in extracted "
                "page text, but no individual "
                "line was isolated."
            )


# ============================================================
# PART C - EXACT LONG-NAME PHRASE CHECK
# ============================================================

print("\n" + "=" * 120)
print("PART C - EXACT PROPOSED LONG-NAME PHRASE CHECK")
print("=" * 120)


proposed_phrases = [
    "Gesco Cooperativo S.C.L.",
    "SACMI IMOLA S.C.",
]


with pdfplumber.open(
    PDF_PATH
) as pdf:

    all_page_text = []

    for page_number, page in enumerate(
        pdf.pages,
        start=1
    ):

        text = (
            page.extract_text()
            or ""
        )

        all_page_text.append(
            (
                page_number,
                normalise_search_text(
                    text
                ),
                text,
            )
        )


for phrase in proposed_phrases:

    phrase_key = (
        normalise_search_text(
            phrase
        )
    )

    exact_pages = []

    for (
        page_number,
        normalised_text,
        raw_text,
    ) in all_page_text:

        if phrase_key in normalised_text:

            exact_pages.append(
                page_number
            )

    print(
        f"\n{phrase}"
    )

    print(
        f"  Exact normalised phrase "
        f"pages: {exact_pages}"
    )


# ============================================================
# PART D - CURRENT EVIDENCE STATUS
# ============================================================

print("\n" + "=" * 120)
print("PART D - CURRENT EVIDENCE STATUS")
print("=" * 120)


for group_name in SEARCH_GROUPS:

    turnover_count = len(
        csv_results[
            group_name
        ]["turnover"]
    )

    gdp_count = len(
        csv_results[
            group_name
        ]["gdp"]
    )

    pdf_page_count = len(
        pdf_hits[
            group_name
        ]
    )

    print(
        f"\n{group_name}"
    )

    print(
        f"  Turnover CSV hits: "
        f"{turnover_count}"
    )

    print(
        f"  GDP CSV hits:      "
        f"{gdp_count}"
    )

    print(
        f"  PDF pages:         "
        f"{pdf_page_count}"
    )


# ============================================================
# PART E - DECISION RULE
# ============================================================

print("\n" + "=" * 120)
print("PART E - DECISION RULE")
print("=" * 120)


print(
    "\nDo NOT create an alias merely because "
    "two names look similar."
)

print(
    "A short/long-name alias can be used only "
    "when the source evidence supports that "
    "the names refer to the same organisation."
)

print(
    "If a proposed long name is absent from "
    "the source evidence checked here, it will "
    "not be added to the Phase 4 cleaning rule."
)

print(
    "Formatting-only matches already validated "
    "in Step 05 remain separate from alias rules."
)


# ============================================================
# SUMMARY
# ============================================================

print("\n" + "=" * 120)
print("PHASE 4 - STEP 05B SUMMARY")
print("=" * 120)


for group_name in SEARCH_GROUPS:

    print(
        f"{group_name}: "
        f"turnover_hits="
        f"{len(csv_results[group_name]['turnover'])}, "
        f"gdp_hits="
        f"{len(csv_results[group_name]['gdp'])}, "
        f"pdf_pages="
        f"{len(pdf_hits[group_name])}"
    )


print(
    "\nNo alias was created or applied."
)

print(
    "No raw organisation name was modified."
)

print(
    "No cleaned dataset was created."
)

print(
    "STEP 05B RESULT: "
    "SOURCE TRACE COMPLETE"
)
