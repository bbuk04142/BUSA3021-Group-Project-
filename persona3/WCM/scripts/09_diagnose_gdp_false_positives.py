from pathlib import Path
import re
import sys
import pdfplumber

# ============================================================
# WCM STEP 09
# Purpose:
#   Compare false-positive GDP candidate pages from Step 08
#   with genuine-looking Top 300 GDP ranking pages.
#
# Goal:
#   Find structural evidence that can distinguish the real
#   ranking section without simply hard-coding page >= 118.
#
# Important:
#   - Diagnostic only.
#   - No CSV is created.
#   - No extraction range is assumed.
#   - No detection rule is changed yet.
# ============================================================

PDF_PATH = Path(
    r"C:\macquarie univercity\2026 session2\BUSA3021\group project\BUSA3021-Group-Project-\persona3\WCM\raw\wcm_2025_final.pdf"
)

# Representative pages from Step 08.
# False-positive candidates:
#   16, 21, 27, 31, 35, 39, 43, 47, 51
#
# Genuine-looking ranking candidates:
#   118, 120, ..., 154
#
# We inspect a controlled sample first rather than dumping
# every page at once.
TEST_PAGES = [
    16,   # unusual false positive
    21,   # repeated 1-10 false-positive pattern
    27,   # another repeated false positive
    51,   # last false-positive candidate from Step 08
    118,  # apparent start of Top 300 GDP ranking
    120,  # apparent continuation
    142,  # previously validated GDP ranking page
    154,  # apparent final ranking page
]

print("=" * 100)
print("WCM STEP 09 - GDP FALSE-POSITIVE STRUCTURE DIAGNOSTIC")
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
print(f"Source: {PDF_PATH}")

# ------------------------------------------------------------
# 2. PDF open check
# ------------------------------------------------------------

print("\n[2] PDF OPEN CHECK")

pdf = pdfplumber.open(PDF_PATH)

print("RESULT: PASS")
print(f"pdfplumber version: {pdfplumber.__version__}")
print(f"Total pages: {len(pdf.pages)}")

# ------------------------------------------------------------
# Helper functions
# ------------------------------------------------------------

def normalize_text(text):
    return " ".join((text or "").split())


def is_rank_number(text):
    return bool(re.fullmatch(r"\d{1,3}", text.strip()))


def find_gdp_rank_candidates(words):
    """
    Reproduce the same approximate GDP rank-anchor geometry
    used in Step 08 so we can inspect why these pages matched.
    """
    candidates = []

    for word in words:
        text = word["text"].strip()
        x0 = float(word["x0"])
        top = float(word["top"])

        if top < 115:
            continue

        if (
            is_rank_number(text)
            and 60 <= x0 <= 90
        ):
            value = int(text)

            if 1 <= value <= 300:
                candidates.append({
                    "rank": value,
                    "x0": x0,
                    "top": top,
                })

    return candidates


def print_top_lines(text, max_lines=18):
    """
    Print the first non-empty lines so that page titles,
    section labels and table headers can be compared.
    """
    lines = [
        line.strip()
        for line in (text or "").splitlines()
        if line.strip()
    ]

    for i, line in enumerate(lines[:max_lines], start=1):
        print(f"{i:02d}: {line}")


def find_header_words(words):
    """
    Print words that may help distinguish a true ranking-table
    header from narrative/chart/summary pages.

    We deliberately inspect rather than decide the final rule.
    """
    keywords = {
        "rank",
        "2023",
        "2021",
        "organisation",
        "organization",
        "region",
        "country",
        "economic",
        "activity",
        "type",
        "turnover/gdp",
        "turnover",
        "gdp",
        "capita",
        "source",
    }

    matches = []

    for word in words:
        text = word["text"].strip()
        clean = text.lower().strip(",:;()[]")

        if clean in keywords:
            matches.append({
                "text": text,
                "x0": float(word["x0"]),
                "x1": float(word["x1"]),
                "top": float(word["top"]),
            })

    return matches


# ------------------------------------------------------------
# 3. Controlled page comparison
# ------------------------------------------------------------

print("\n[3] CONTROLLED PAGE COMPARISON")

for page_number in TEST_PAGES:

    page = pdf.pages[page_number - 1]

    text = page.extract_text() or ""

    words = page.extract_words(
        use_text_flow=False,
        keep_blank_chars=False
    )

    normalized_upper = normalize_text(text).upper()

    old_step08_gdp_signature = (
        "TURNOVER/GDP" in normalized_upper
        and "PER CAPITA" in normalized_upper
    )

    rank_candidates = find_gdp_rank_candidates(words)
    header_words = find_header_words(words)

    print("\n" + "=" * 100)
    print(f"PDF PAGE {page_number}")
    print("=" * 100)

    print("\nA. STEP 08 GDP TEXT SIGNATURE")
    print(
        "TURNOVER/GDP + PER CAPITA found: "
        f"{old_step08_gdp_signature}"
    )

    print("\nB. FIRST NON-EMPTY TEXT LINES")
    print_top_lines(text)

    print("\nC. GDP-GEOMETRY RANK CANDIDATES")

    if rank_candidates:
        for item in rank_candidates:
            print(
                f"rank={item['rank']:<3} "
                f"x0={item['x0']:.2f} "
                f"top={item['top']:.2f}"
            )
    else:
        print("None")

    print("\nD. POSSIBLE HEADER / STRUCTURE WORDS")

    if header_words:
        for item in header_words:
            print(
                f"{item['text']:<20} "
                f"x0={item['x0']:.2f} "
                f"x1={item['x1']:.2f} "
                f"top={item['top']:.2f}"
            )
    else:
        print("None")

# ------------------------------------------------------------
# 4. End
# ------------------------------------------------------------

pdf.close()

print("\n" + "=" * 100)
print("STEP 09 COMPLETE")
print("=" * 100)

print(
    "False-positive and genuine-looking GDP candidate pages "
    "were compared structurally."
)

print(
    "No detection rule was changed and no WCM dataset was created."
)
