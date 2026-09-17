from pathlib import Path
import sys
import pdfplumber

# ============================================================
# WCM STEP 12
# Purpose:
#   Compare word coordinates between paired pages that contain
#   apparently duplicated ranking content.
#
# Questions:
#   1. Are the same rank values present on both pages?
#   2. If yes, where are they positioned?
#   3. Is the odd-page layout horizontally shifted/mirrored?
#   4. Can one layout be selected as the canonical extraction
#      representation without losing unique ranking records?
#
# Diagnostic only.
# No CSV or structured WCM dataset is created.
# ============================================================

PDF_PATH = Path(
    r"C:\macquarie univercity\2026 session2\BUSA3021\group project\BUSA3021-Group-Project-\persona3\WCM\raw\wcm_2025_final.pdf"
)

# Known same-content-looking pairs from Step 11.
PAIR_TESTS = [
    {
        "page_a": 74,
        "page_b": 75,
        "ranks": [1, 7, 14],
        "label": "Turnover section start",
    },
    {
        "page_a": 118,
        "page_b": 119,
        "ranks": [1, 8, 15],
        "label": "GDP section start",
    },
    {
        "page_a": 152,
        "page_b": 153,
        "ranks": [272, 280, 287],
        "label": "GDP section near end",
    },
]

print("=" * 100)
print("WCM STEP 12 - PAIRED PAGE COORDINATE COMPARISON")
print("=" * 100)

print("\n[1] SOURCE CHECK")

if not PDF_PATH.exists():
    print("RESULT: FAIL")
    print(f"Missing file: {PDF_PATH}")
    sys.exit(1)

print("RESULT: PASS")

pdf = pdfplumber.open(PDF_PATH)

print("\n[2] PDF OPEN CHECK")
print("RESULT: PASS")
print(f"pdfplumber version: {pdfplumber.__version__}")
print(f"Total pages: {len(pdf.pages)}")


def get_words(page):
    return page.extract_words(
        use_text_flow=False,
        keep_blank_chars=False
    )


def find_numeric_word_occurrences(words, value):
    """
    Find all exact numeric word occurrences for a target value.

    We intentionally do NOT assume an x-coordinate here.
    This lets the PDF itself show where the same rank appears
    on each paired page.
    """

    target = str(value)
    results = []

    for word in words:

        if word["text"].strip() != target:
            continue

        results.append({
            "text": word["text"].strip(),
            "x0": float(word["x0"]),
            "x1": float(word["x1"]),
            "top": float(word["top"]),
            "bottom": float(word["bottom"]),
        })

    return results


def nearby_words(words, target_top, tolerance=2.0):
    """
    Return words on approximately the same visual line.
    Used only to understand the surrounding record.
    """

    selected = [
        word
        for word in words
        if abs(float(word["top"]) - target_top) <= tolerance
    ]

    selected.sort(
        key=lambda word: float(word["x0"])
    )

    return " | ".join(
        f"{word['text']}@{float(word['x0']):.1f}"
        for word in selected
    )


print("\n[3] PAIRED PAGE TESTS")

for test in PAIR_TESTS:

    page_a_number = test["page_a"]
    page_b_number = test["page_b"]

    page_a = pdf.pages[page_a_number - 1]
    page_b = pdf.pages[page_b_number - 1]

    words_a = get_words(page_a)
    words_b = get_words(page_b)

    print("\n" + "=" * 100)
    print(test["label"])
    print(
        f"PDF PAGE {page_a_number} "
        f"vs PDF PAGE {page_b_number}"
    )
    print("=" * 100)

    print(
        f"Page {page_a_number}: "
        f"width={page_a.width}, "
        f"height={page_a.height}, "
        f"words={len(words_a)}"
    )

    print(
        f"Page {page_b_number}: "
        f"width={page_b.width}, "
        f"height={page_b.height}, "
        f"words={len(words_b)}"
    )

    for rank in test["ranks"]:

        print("\n" + "-" * 80)
        print(f"TARGET NUMERIC VALUE: {rank}")
        print("-" * 80)

        occurrences_a = find_numeric_word_occurrences(
            words_a,
            rank
        )

        occurrences_b = find_numeric_word_occurrences(
            words_b,
            rank
        )

        print(f"\nPAGE {page_a_number}")

        if not occurrences_a:
            print("No exact numeric occurrence")
        else:
            for i, item in enumerate(
                occurrences_a,
                start=1
            ):
                print(
                    f"Occurrence {i}: "
                    f"x0={item['x0']:.2f}, "
                    f"x1={item['x1']:.2f}, "
                    f"top={item['top']:.2f}, "
                    f"bottom={item['bottom']:.2f}"
                )

                print(
                    "Same-line context:"
                )

                print(
                    nearby_words(
                        words_a,
                        item["top"]
                    )
                )

        print(f"\nPAGE {page_b_number}")

        if not occurrences_b:
            print("No exact numeric occurrence")
        else:
            for i, item in enumerate(
                occurrences_b,
                start=1
            ):
                print(
                    f"Occurrence {i}: "
                    f"x0={item['x0']:.2f}, "
                    f"x1={item['x1']:.2f}, "
                    f"top={item['top']:.2f}, "
                    f"bottom={item['bottom']:.2f}"
                )

                print(
                    "Same-line context:"
                )

                print(
                    nearby_words(
                        words_b,
                        item["top"]
                    )
                )


# ------------------------------------------------------------
# 4. Header coordinate comparison
# ------------------------------------------------------------

print("\n" + "=" * 100)
print("[4] HEADER COORDINATE COMPARISON")
print("=" * 100)

HEADER_TERMS = [
    "Rank",
    "Organisation",
    "Region",
    "Country",
    "Economic",
    "Type",
    "Source",
]

for test in PAIR_TESTS:

    print("\n" + "-" * 100)
    print(
        f"{test['label']}: "
        f"page {test['page_a']} vs {test['page_b']}"
    )
    print("-" * 100)

    for page_number in [
        test["page_a"],
        test["page_b"],
    ]:

        page = pdf.pages[page_number - 1]
        words = get_words(page)

        print(f"\nPAGE {page_number}")

        for term in HEADER_TERMS:

            matches = [
                word
                for word in words
                if word["text"].strip().lower()
                == term.lower()
                and float(word["top"]) < 130
            ]

            if not matches:
                continue

            for word in matches:
                print(
                    f"{term:<14} "
                    f"x0={float(word['x0']):.2f} "
                    f"top={float(word['top']):.2f}"
                )


pdf.close()

print("\n" + "=" * 100)
print("STEP 12 COMPLETE")
print("=" * 100)

print(
    "Paired-page word coordinates were compared only."
)

print(
    "No extraction rule was changed and no dataset was created."
)
