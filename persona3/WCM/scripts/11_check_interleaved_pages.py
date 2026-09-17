from pathlib import Path
import sys
import pdfplumber

# ============================================================
# WCM STEP 11
# Purpose:
#   Investigate interleaved pages between validated ranking
#   pages and check section-edge structure.
#
# Questions:
#   1. Why does GDP page 119 match the textual signature
#      but contain no rank anchors?
#   2. Does the same pattern occur in the Turnover section?
#   3. What is physically/textually present on the pages
#      between ranking pages?
#
# Diagnostic only:
#   - No CSV
#   - No extraction
#   - No cleaning
#   - No assumptions about page layout
# ============================================================

PDF_PATH = Path(
    r"C:\macquarie univercity\2026 session2\BUSA3021\group project\BUSA3021-Group-Project-\persona3\WCM\raw\wcm_2025_final.pdf"
)

# Controlled samples:
#
# Turnover section start:
#   74 = rank data
#   75 = interleaved page
#   76 = rank data
#
# GDP section start:
#   118 = rank data
#   119 = signature match / no rank anchors
#   120 = rank data
#
# GDP section end:
#   152 = rank data
#   153 = interleaved page
#   154 = rank data

TEST_PAGES = [
    74, 75, 76,
    118, 119, 120,
    152, 153, 154,
]

print("=" * 100)
print("WCM STEP 11 - INTERLEAVED PAGE / SECTION EDGE DIAGNOSTIC")
print("=" * 100)

# ------------------------------------------------------------
# 1. Source check
# ------------------------------------------------------------

print("\n[1] SOURCE CHECK")

if not PDF_PATH.exists():
    print("RESULT: FAIL")
    print(f"Missing file: {PDF_PATH}")
    sys.exit(1)

print("RESULT: PASS")

# ------------------------------------------------------------
# 2. Open PDF
# ------------------------------------------------------------

pdf = pdfplumber.open(PDF_PATH)

print("\n[2] PDF OPEN CHECK")
print("RESULT: PASS")
print(f"pdfplumber version: {pdfplumber.__version__}")
print(f"Total pages: {len(pdf.pages)}")


def non_empty_lines(text):
    return [
        line.strip()
        for line in (text or "").splitlines()
        if line.strip()
    ]


def rank_like_words(words):
    """
    Collect numeric words in the approximate first-rank-column
    area used by either ranking layout.

    This is diagnostic only.
    """

    results = []

    for word in words:

        text = word["text"].strip()

        if not text.isdigit():
            continue

        value = int(text)

        if not 1 <= value <= 300:
            continue

        x0 = float(word["x0"])
        top = float(word["top"])

        if top >= 115 and 45 <= x0 <= 95:

            results.append({
                "value": value,
                "x0": x0,
                "top": top,
            })

    return results


# ------------------------------------------------------------
# 3. Controlled page inspection
# ------------------------------------------------------------

print("\n[3] PAGE STRUCTURE INSPECTION")

for page_number in TEST_PAGES:

    page = pdf.pages[page_number - 1]

    text = page.extract_text() or ""

    words = page.extract_words(
        use_text_flow=False,
        keep_blank_chars=False
    )

    lines = non_empty_lines(text)
    numeric_candidates = rank_like_words(words)

    print("\n" + "=" * 100)
    print(f"PDF PAGE {page_number}")
    print("=" * 100)

    print(f"Page width       : {page.width}")
    print(f"Page height      : {page.height}")
    print(f"Extracted chars  : {len(text)}")
    print(f"Extracted words  : {len(words)}")

    print("\nA. FIRST 20 NON-EMPTY TEXT LINES")

    if lines:
        for i, line in enumerate(lines[:20], start=1):
            print(f"{i:02d}: {line}")
    else:
        print("NO EXTRACTABLE TEXT")

    print("\nB. LAST 8 NON-EMPTY TEXT LINES")

    if lines:
        start_index = max(1, len(lines) - 7)

        for i, line in enumerate(
            lines[-8:],
            start=start_index
        ):
            print(f"{i:02d}: {line}")
    else:
        print("NO EXTRACTABLE TEXT")

    print("\nC. RANK-LIKE NUMERIC WORDS IN LEFT-SIDE GEOMETRY")

    if numeric_candidates:

        for item in numeric_candidates:
            print(
                f"value={item['value']:<3} "
                f"x0={item['x0']:.2f} "
                f"top={item['top']:.2f}"
            )

    else:
        print("None")


# ------------------------------------------------------------
# 4. Summary comparison
# ------------------------------------------------------------

print("\n" + "=" * 100)
print("[4] COMPACT PAGE COMPARISON")
print("=" * 100)

for page_number in TEST_PAGES:

    page = pdf.pages[page_number - 1]

    text = page.extract_text() or ""

    words = page.extract_words(
        use_text_flow=False,
        keep_blank_chars=False
    )

    lines = non_empty_lines(text)
    candidates = rank_like_words(words)

    first_line = lines[0] if lines else "<NO TEXT>"
    second_line = lines[1] if len(lines) > 1 else "<NONE>"

    print(
        f"Page {page_number:<3} | "
        f"chars={len(text):<5} | "
        f"words={len(words):<4} | "
        f"rank-like={len(candidates):<3} | "
        f"line1={first_line}"
    )

    print(
        f"         line2={second_line}"
    )


pdf.close()

# ------------------------------------------------------------
# 5. End
# ------------------------------------------------------------

print("\n" + "=" * 100)
print("STEP 11 COMPLETE")
print("=" * 100)

print(
    "Interleaved and ranking pages were inspected only."
)

print(
    "No WCM CSV or structured dataset was created."
)
