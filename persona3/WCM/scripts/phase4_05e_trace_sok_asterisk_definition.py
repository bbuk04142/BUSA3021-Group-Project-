from pathlib import Path
import re
import pdfplumber


# ============================================================
# WCM PHASE 4 - STEP 05E
# Trace SOK Asterisk / Footnote Definition
#
# Purpose:
#   Step 05D confirmed that:
#
#       Turnover: SOK (S- Group)
#       GDP:      SOK (S- Group)*
#
#   Country, economic activity, and type match.
#
#   However, the meaning of the trailing "*" was not found.
#
# This step searches the PDF for evidence explaining:
#   1. the "*" attached to the GDP ranking title;
#   2. the "*" attached to SOK (S- Group)*;
#   3. relevant footnotes / notes around the GDP ranking;
#   4. other organisation names with trailing "*".
#
# IMPORTANT:
#   - Read only.
#   - No alias is created.
#   - No raw value is changed.
#   - No cleaned dataset is created.
# ============================================================


PDF_PATH = Path(
    "persona3/WCM/raw/wcm_2025_final.pdf"
)


def normalise(text):

    text = text.casefold()

    text = (
        text
        .replace("’", "'")
        .replace("‘", "'")
        .replace("–", "-")
        .replace("—", "-")
        .replace("\u00a0", " ")
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


print("=" * 120)
print(
    "WCM PHASE 4 - STEP 05E - "
    "TRACE SOK ASTERISK DEFINITION"
)
print("=" * 120)

print(
    f"\nPDF exists: {PDF_PATH.exists()}"
)


# ============================================================
# LOAD PDF TEXT ONCE
# ============================================================

page_records = []


with pdfplumber.open(PDF_PATH) as pdf:

    print(
        f"PDF pages opened: {len(pdf.pages)}"
    )

    for page_number, page in enumerate(
        pdf.pages,
        start=1
    ):

        text = (
            page.extract_text()
            or ""
        )

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        page_records.append(
            {
                "page": page_number,
                "text": text,
                "normalised_text": normalise(text),
                "lines": lines,
            }
        )


# ============================================================
# PART A - GDP RANKING BOUNDARY PAGES
# ============================================================

print("\n" + "=" * 120)
print("PART A - GDP RANKING BOUNDARY PAGES")
print("=" * 120)


# Phase 1 established canonical GDP ranking pages
# from 118 to 154. Inspect the beginning and ending
# neighbourhood for explanatory notes.

BOUNDARY_PAGES = (
    list(range(116, 121))
    + list(range(152, 158))
)


for record in page_records:

    if record["page"] not in BOUNDARY_PAGES:
        continue

    candidate_lines = []

    for line in record["lines"]:

        line_key = normalise(line)

        if (
            "*" in line
            or "note" in line_key
            or "turnover/gdp" in line_key
            or "gdp per capita" in line_key
            or "asterisk" in line_key
            or "ranking" in line_key
        ):

            candidate_lines.append(line)

    if candidate_lines:

        print(
            f"\nPDF page {record['page']}"
        )

        for line in candidate_lines:

            print(
                f"  {line}"
            )


# ============================================================
# PART B - FULL PDF FOOTNOTE / ASTERISK DEFINITION SEARCH
# ============================================================

print("\n" + "=" * 120)
print("PART B - FULL PDF FOOTNOTE / ASTERISK DEFINITION SEARCH")
print("=" * 120)


definition_terms = [
    "note:",
    "notes:",
    "footnote",
    "asterisk",
    "indicates",
    "denotes",
    "means",
    "marked with",
    "marked by",
    "gdp per capita",
    "turnover/gdp",
]


definition_hits = []


for record in page_records:

    for index, line in enumerate(
        record["lines"]
    ):

        line_key = normalise(line)

        if not (
            "*" in line
            or any(
                term in line_key
                for term in definition_terms
            )
        ):
            continue

        # Avoid printing every irrelevant line containing
        # ordinary multiplication-like symbols unless there
        # is some contextual relevance.
        context_start = max(
            0,
            index - 2
        )

        context_end = min(
            len(record["lines"]),
            index + 3
        )

        context = record["lines"][
            context_start:context_end
        ]

        definition_hits.append(
            (
                record["page"],
                index,
                line,
                context,
            )
        )


print(
    f"\nCandidate definition/context hits: "
    f"{len(definition_hits)}"
)


for page_number, index, line, context in definition_hits:

    print(
        "\n" + "-" * 100
    )

    print(
        f"PDF page {page_number}"
    )

    print(
        f"TARGET: {line}"
    )

    print(
        "Context:"
    )

    for context_line in context:

        print(
            f"  {context_line}"
        )


# ============================================================
# PART C - ALL SOK OCCURRENCES WITH CONTEXT
# ============================================================

print("\n" + "=" * 120)
print("PART C - ALL SOK OCCURRENCES WITH CONTEXT")
print("=" * 120)


for record in page_records:

    for index, line in enumerate(
        record["lines"]
    ):

        if "sok" not in normalise(line):
            continue

        print(
            "\n" + "-" * 100
        )

        print(
            f"PDF page {record['page']}"
        )

        start = max(
            0,
            index - 4
        )

        end = min(
            len(record["lines"]),
            index + 5
        )

        for context_index in range(
            start,
            end
        ):

            marker = (
                ">>>"
                if context_index == index
                else "   "
            )

            print(
                f"{marker} "
                f"{record['lines'][context_index]}"
            )


# ============================================================
# PART D - ORGANISATION-LIKE LINES WITH TRAILING ASTERISK
# ============================================================

print("\n" + "=" * 120)
print("PART D - TRAILING ASTERISK PATTERN SEARCH")
print("=" * 120)


asterisk_occurrences = []


for record in page_records:

    for line in record["lines"]:

        if "*" not in line:
            continue

        asterisk_occurrences.append(
            (
                record["page"],
                line,
            )
        )


print(
    f"\nTotal extracted lines containing '*': "
    f"{len(asterisk_occurrences)}"
)


for page_number, line in asterisk_occurrences:

    print(
        f"\nPage {page_number}: "
        f"{line}"
    )


# ============================================================
# PART E - SEARCH TEXT IMMEDIATELY AFTER GDP TABLE
# ============================================================

print("\n" + "=" * 120)
print("PART E - TEXT AFTER GDP TOP 300 TABLE")
print("=" * 120)


# Canonical GDP extraction ends on page 154.
# Inspect subsequent pages without keyword filtering because
# a footnote may not contain the words we expect.

for page_number in range(
    154,
    159
):

    record = page_records[
        page_number - 1
    ]

    print(
        "\n" + "-" * 120
    )

    print(
        f"PDF PAGE {page_number}"
    )

    print(
        "-" * 120
    )

    # Keep output manageable.
    # Print first 60 extracted lines from each page.
    for line in record["lines"][:60]:

        print(
            line
        )


# ============================================================
# PART F - SEARCH FOR S-GROUP / SOK-YHTYMA VARIANTS
# ============================================================

print("\n" + "=" * 120)
print("PART F - SOK / S-GROUP NAME VARIANT SUMMARY")
print("=" * 120)


variant_terms = [
    "sok",
    "s-group",
    "sok-yhtym",
]


variant_hits = []


for record in page_records:

    for line in record["lines"]:

        line_key = normalise(line)

        if any(
            term in line_key
            for term in variant_terms
        ):

            variant_hits.append(
                (
                    record["page"],
                    line,
                )
            )


print(
    f"\nVariant lines found: "
    f"{len(variant_hits)}"
)


for page_number, line in variant_hits:

    print(
        f"\nPage {page_number}: "
        f"{line}"
    )


# ============================================================
# PART G - EVIDENCE STATUS
# ============================================================

print("\n" + "=" * 120)
print("PART G - EVIDENCE STATUS")
print("=" * 120)


sok_plain_pages = []
sok_star_pages = []


for record in page_records:

    text_key = normalise(
        record["text"]
    )

    if "sok (s- group)" in text_key:

        sok_plain_pages.append(
            record["page"]
        )

    if "sok (s- group)*" in text_key:

        sok_star_pages.append(
            record["page"]
        )


print(
    f"\nPages containing plain "
    f"'SOK (S- Group)': "
    f"{sok_plain_pages}"
)

print(
    f"Pages containing starred "
    f"'SOK (S- Group)*': "
    f"{sok_star_pages}"
)


print(
    "\nIMPORTANT:"
)

print(
    "This step collects source evidence only."
)

print(
    "Do not interpret the asterisk automatically."
)

print(
    "If no explicit definition is found, "
    "the absence of a definition must be "
    "recorded rather than guessed."
)


# ============================================================
# SUMMARY
# ============================================================

print("\n" + "=" * 120)
print("PHASE 4 - STEP 05E SUMMARY")
print("=" * 120)


print(
    f"TOTAL_ASTERISK_LINES: "
    f"{len(asterisk_occurrences)}"
)

print(
    f"SOK_VARIANT_LINES: "
    f"{len(variant_hits)}"
)

print(
    f"SOK_STAR_PAGES: "
    f"{sok_star_pages}"
)

print(
    "\nNo alias was created."
)

print(
    "No raw value was modified."
)

print(
    "No cleaned dataset was created."
)

print(
    "STEP 05E RESULT: "
    "ASTERISK / FOOTNOTE EVIDENCE COLLECTED FOR REVIEW"
)
