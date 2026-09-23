from pathlib import Path
import re
import pdfplumber


# ============================================================
# WCM PHASE 4 - STEP 05D
# Validate SOK Source Evidence
#
# Purpose:
#   Investigate the final unresolved organisation-name pair:
#
#   Turnover:
#       SOK (S- Group)
#       rank 43
#       source PDF page 78
#
#   GDP:
#       SOK (S- Group)*
#       rank 55
#       source PDF page 124
#
#   Determine what the asterisk (*) represents and whether
#   the source supports treating these as the same organisation.
#
# IMPORTANT:
#   - PDF is read only.
#   - No alias is created automatically.
#   - No raw value is modified.
#   - No cleaned dataset is created.
# ============================================================


PDF_PATH = Path(
    "persona3/WCM/raw/wcm_2025_final.pdf"
)


TARGET_PAGES = [
    78,
    124,
]


def normalise(text):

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


print("=" * 120)
print(
    "WCM PHASE 4 - STEP 05D - "
    "VALIDATE SOK SOURCE EVIDENCE"
)
print("=" * 120)

print(
    f"\nPDF exists: {PDF_PATH.exists()}"
)


# ============================================================
# PART A - TARGET PAGE TEXT
# ============================================================

print("\n" + "=" * 120)
print("PART A - TARGET PAGE TEXT")
print("=" * 120)


with pdfplumber.open(
    PDF_PATH
) as pdf:

    print(
        f"\nPDF pages opened: "
        f"{len(pdf.pages)}"
    )

    for page_number in TARGET_PAGES:

        page = pdf.pages[
            page_number - 1
        ]

        text = (
            page.extract_text()
            or ""
        )

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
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

        sok_indexes = [
            index
            for index, line in enumerate(lines)
            if "sok" in normalise(line)
        ]

        print(
            f"\nLines containing 'SOK': "
            f"{len(sok_indexes)}"
        )

        for index in sok_indexes:

            start = max(
                0,
                index - 5
            )

            end = min(
                len(lines),
                index + 6
            )

            print(
                "\nContext around SOK:"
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
                    f"{lines[context_index]}"
                )


# ============================================================
# PART B - SEARCH ALL PDF PAGES FOR SOK
# ============================================================

print("\n" + "=" * 120)
print("PART B - FULL PDF SEARCH FOR SOK")
print("=" * 120)


sok_pages = []


with pdfplumber.open(
    PDF_PATH
) as pdf:

    for page_number, page in enumerate(
        pdf.pages,
        start=1
    ):

        text = (
            page.extract_text()
            or ""
        )

        if "sok" not in normalise(text):
            continue

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        relevant_lines = [
            line
            for line in lines
            if "sok" in normalise(line)
        ]

        sok_pages.append(
            (
                page_number,
                relevant_lines,
            )
        )


print(
    f"\nPages containing 'SOK': "
    f"{len(sok_pages)}"
)


for page_number, lines in sok_pages:

    print(
        f"\nPDF page {page_number}"
    )

    for line in lines:

        print(
            f"  {line}"
        )


# ============================================================
# PART C - SEARCH FOR EXACT SOK EXPRESSIONS
# ============================================================

print("\n" + "=" * 120)
print("PART C - EXACT EXPRESSION SEARCH")
print("=" * 120)


expressions = [
    "SOK (S- Group)",
    "SOK (S- Group)*",
]


with pdfplumber.open(
    PDF_PATH
) as pdf:

    page_texts = []

    for page_number, page in enumerate(
        pdf.pages,
        start=1
    ):

        text = (
            page.extract_text()
            or ""
        )

        page_texts.append(
            (
                page_number,
                normalise(text),
            )
        )


for expression in expressions:

    expression_key = normalise(
        expression
    )

    matching_pages = [
        page_number
        for (
            page_number,
            page_text
        ) in page_texts
        if expression_key
        in page_text
    ]

    print(
        f"\nExpression: {expression}"
    )

    print(
        f"Matching pages: "
        f"{matching_pages}"
    )


# ============================================================
# PART D - ASTERISK LINES ON GDP TARGET PAGE
# ============================================================

print("\n" + "=" * 120)
print("PART D - ASTERISK TRACE ON GDP PAGE 124")
print("=" * 120)


with pdfplumber.open(
    PDF_PATH
) as pdf:

    page = pdf.pages[
        124 - 1
    ]

    text = (
        page.extract_text()
        or ""
    )

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    asterisk_lines = [
        (
            index,
            line,
        )
        for index, line in enumerate(lines)
        if "*" in line
    ]


print(
    f"\nLines containing '*': "
    f"{len(asterisk_lines)}"
)


for index, line in asterisk_lines:

    print(
        "\n" + "-" * 80
    )

    print(
        f"ASTERISK LINE: {line}"
    )

    start = max(
        0,
        index - 3
    )

    end = min(
        len(lines),
        index + 4
    )

    print(
        "Context:"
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
            f"{lines[context_index]}"
        )


# ============================================================
# PART E - SEARCH NEARBY GDP PAGES FOR ASTERISK NOTES
# ============================================================

print("\n" + "=" * 120)
print("PART E - NEARBY GDP PAGE ASTERISK / NOTE SEARCH")
print("=" * 120)


NEARBY_PAGES = range(
    118,
    127
)


note_terms = [
    "note",
    "asterisk",
    "group",
    "consolidat",
    "include",
    "s-group",
]


with pdfplumber.open(
    PDF_PATH
) as pdf:

    for page_number in NEARBY_PAGES:

        page = pdf.pages[
            page_number - 1
        ]

        text = (
            page.extract_text()
            or ""
        )

        lines = [
            line.strip()
            for line in text.splitlines()
            if line.strip()
        ]

        candidate_lines = []

        for line in lines:

            line_key = normalise(
                line
            )

            if (
                "*" in line
                or any(
                    term in line_key
                    for term in note_terms
                )
            ):

                candidate_lines.append(
                    line
                )

        if candidate_lines:

            print(
                f"\nPDF page "
                f"{page_number}"
            )

            for line in candidate_lines:

                print(
                    f"  {line}"
                )


# ============================================================
# PART F - SOURCE ATTRIBUTE COMPARISON
# ============================================================

print("\n" + "=" * 120)
print("PART F - KNOWN SOURCE ATTRIBUTE COMPARISON")
print("=" * 120)


print(
    "\nTURNOVER RECORD:"
)

print(
    "  organisation = SOK (S- Group)"
)

print(
    "  rank         = 43"
)

print(
    "  country      = Finland"
)

print(
    "  activity     = Wholesale and retail trade"
)

print(
    "  type         = Consumer/User"
)

print(
    "  PDF page     = 78"
)


print(
    "\nGDP RECORD:"
)

print(
    "  organisation = SOK (S- Group)*"
)

print(
    "  rank         = 55"
)

print(
    "  country      = Finland"
)

print(
    "  activity     = Wholesale and retail trade"
)

print(
    "  type         = Consumer/User"
)

print(
    "  PDF page     = 124"
)


print(
    "\nShared source attributes:"
)

print(
    "  Country  = MATCH"
)

print(
    "  Activity = MATCH"
)

print(
    "  Type     = MATCH"
)


# ============================================================
# PART G - DECISION STATUS
# ============================================================

print("\n" + "=" * 120)
print("PART G - DECISION STATUS")
print("=" * 120)


print(
    "\nThis script does NOT automatically "
    "declare the two records identical."
)

print(
    "The extracted PDF evidence above must "
    "be reviewed before adding SOK to the "
    "controlled alias rules."
)

print(
    "If the asterisk is shown to be a "
    "source annotation / footnote marker "
    "rather than part of a different "
    "organisation identity, the pair can "
    "be source-supported as the final "
    "organisation match."
)


# ============================================================
# SUMMARY
# ============================================================

print("\n" + "=" * 120)
print("PHASE 4 - STEP 05D SUMMARY")
print("=" * 120)


print(
    f"SOK_PDF_PAGES_FOUND: "
    f"{len(sok_pages)}"
)

print(
    f"PAGE_124_ASTERISK_LINES: "
    f"{len(asterisk_lines)}"
)

print(
    "ATTRIBUTE_MATCHES: "
    "country=YES, activity=YES, type=YES"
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
    "STEP 05D RESULT: "
    "SOURCE EVIDENCE EXTRACTED FOR REVIEW"
)
