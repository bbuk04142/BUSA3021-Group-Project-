from pathlib import Path
import sys
import pdfplumber

# ============================================================
# WCM STEP 13
# Purpose:
#   Validate the paired-page horizontal-shift pattern across
#   the full Turnover and GDP Top 300 ranking sections.
#
# Evidence from Step 12:
#   Selected adjacent page pairs contained the same ranking
#   content, with the second representation shifted left by
#   approximately one PDF page width.
#
# Goal:
#   Test whether this pattern is consistent across all expected
#   adjacent ranking-page pairs before closing Phase 1.
#
# Important:
#   - Validation only.
#   - No CSV.
#   - No structured dataset.
#   - No cleaning.
# ============================================================

PDF_PATH = Path(
    r"C:\macquarie univercity\2026 session2\BUSA3021\group project\BUSA3021-Group-Project-\persona3\WCM\raw\wcm_2025_final.pdf"
)

print("=" * 100)
print("WCM STEP 13 - FULL PAIRED-PAGE SHIFT VALIDATION")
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


# ------------------------------------------------------------
# Ranking pages established from previous validation.
#
# These are NOT being used to discover the section.
# Discovery/coverage was already performed in Steps 08-10.
#
# Here they are used only to test the paired-page phenomenon.
# ------------------------------------------------------------

TURNOVER_PRIMARY_PAGES = list(range(74, 117, 2))
GDP_PRIMARY_PAGES = list(range(118, 155, 2))

TOLERANCE = 0.05


def get_words(page):
    return page.extract_words(
        use_text_flow=False,
        keep_blank_chars=False
    )


def comparable_words(words):
    """
    Keep ordinary extracted words while excluding footer/header
    differences only through later matching logic.

    Each word is represented by text, x0 and top.
    """

    return [
        {
            "text": w["text"].strip(),
            "x0": float(w["x0"]),
            "top": float(w["top"]),
        }
        for w in words
        if w["text"].strip()
    ]


def find_shift_match(primary_word, duplicate_words, page_width):
    """
    Look for the same text at approximately:
        duplicate_x = primary_x - page_width
        duplicate_top = primary_top

    This tests the one-page-width horizontal shift observed
    in Step 12.
    """

    expected_x = primary_word["x0"] - page_width
    expected_top = primary_word["top"]

    for candidate in duplicate_words:

        if candidate["text"] != primary_word["text"]:
            continue

        if abs(candidate["x0"] - expected_x) > TOLERANCE:
            continue

        if abs(candidate["top"] - expected_top) > TOLERANCE:
            continue

        return True

    return False


def validate_pair(primary_page_number, duplicate_page_number):

    primary_page = pdf.pages[primary_page_number - 1]
    duplicate_page = pdf.pages[duplicate_page_number - 1]

    primary_words = comparable_words(
        get_words(primary_page)
    )

    duplicate_words = comparable_words(
        get_words(duplicate_page)
    )

    page_width = float(primary_page.width)

    matched = 0
    unmatched_examples = []

    # Focus on body/table words.
    # Header/footer wording can differ between facing pages.
    body_words = [
        w
        for w in primary_words
        if 115 <= w["top"] <= 545
    ]

    for word in body_words:

        if find_shift_match(
            word,
            duplicate_words,
            page_width
        ):
            matched += 1
        else:
            if len(unmatched_examples) < 5:
                unmatched_examples.append(
                    (
                        word["text"],
                        word["x0"],
                        word["top"],
                    )
                )

    total = len(body_words)

    ratio = (
        matched / total
        if total
        else 0
    )

    return {
        "primary": primary_page_number,
        "duplicate": duplicate_page_number,
        "width": page_width,
        "total": total,
        "matched": matched,
        "ratio": ratio,
        "unmatched_examples": unmatched_examples,
    }


def run_section(label, primary_pages):

    print("\n" + "=" * 100)
    print(label)
    print("=" * 100)

    results = []

    for primary in primary_pages:

        duplicate = primary + 1

        result = validate_pair(
            primary,
            duplicate
        )

        results.append(result)

        print(
            f"{primary:>3} -> {duplicate:<3} | "
            f"body words={result['total']:<4} | "
            f"shift matches={result['matched']:<4} | "
            f"ratio={result['ratio']:.4f}"
        )

        if result["unmatched_examples"]:
            print(
                "    unmatched examples:",
                result["unmatched_examples"]
            )

    return results


# ------------------------------------------------------------
# 3. Validate both ranking sections
# ------------------------------------------------------------

print("\n[3] FULL SECTION PAIR VALIDATION")

turnover_results = run_section(
    "TURNOVER TOP 300",
    TURNOVER_PRIMARY_PAGES
)

gdp_results = run_section(
    "GDP-PER-CAPITA TOP 300",
    GDP_PRIMARY_PAGES
)


# ------------------------------------------------------------
# 4. Summary
# ------------------------------------------------------------

print("\n" + "=" * 100)
print("[4] SUMMARY")
print("=" * 100)

all_results = turnover_results + gdp_results

for label, results in [
    ("Turnover", turnover_results),
    ("GDP", gdp_results),
]:

    ratios = [
        result["ratio"]
        for result in results
    ]

    print(f"\n{label}")

    print(
        f"Pairs tested       : {len(results)}"
    )

    print(
        f"Minimum match ratio: "
        f"{min(ratios):.4f}"
        if ratios
        else "Minimum match ratio: N/A"
    )

    print(
        f"Maximum match ratio: "
        f"{max(ratios):.4f}"
        if ratios
        else "Maximum match ratio: N/A"
    )

    print(
        f"Average match ratio: "
        f"{sum(ratios) / len(ratios):.4f}"
        if ratios
        else "Average match ratio: N/A"
    )


# ------------------------------------------------------------
# 5. Conservative validation result
# ------------------------------------------------------------

print("\n" + "=" * 100)
print("[5] VALIDATION RESULT")
print("=" * 100)

# We do not require 100% because some page-specific
# annotations or formatting may legitimately differ.
#
# 0.95 is used only as a diagnostic threshold here.
# Any pair below it must be reviewed rather than silently
# accepted.

review_pairs = [
    result
    for result in all_results
    if result["ratio"] < 0.95
]

if not review_pairs:

    print(
        "PAIRED-PAGE SHIFT CONSISTENCY: PASS"
    )

    print(
        "All tested pairs matched the one-page-width "
        "horizontal-shift pattern at >= 95% of body words."
    )

else:

    print(
        "PAIRED-PAGE SHIFT CONSISTENCY: REVIEW REQUIRED"
    )

    print("\nPairs below 95%:")

    for result in review_pairs:

        print(
            f"  {result['primary']} -> "
            f"{result['duplicate']} : "
            f"{result['ratio']:.4f}"
        )


pdf.close()

print("\n" + "=" * 100)
print("STEP 13 COMPLETE")
print("=" * 100)

print(
    "No extraction rule was changed and no WCM dataset was created."
)
