from pathlib import Path
import re
import sys
from collections import Counter

import pdfplumber

# ============================================================
# WCM STEP 10
# Purpose:
#   Validate a stricter structural signature for the full
#   Top 300 Turnover/GDP-per-capita ranking.
#
# Evidence from Step 09:
#   Genuine full-ranking pages repeatedly contain:
#     - TOP 300
#     - LARGEST COOPERATIVE AND MUTUAL ORGANISATIONS
#     - TURNOVER/GDP
#     - Rank 2023 / Rank 2021
#     - Organisation
#     - Region
#     - Country
#     - Economic Activity
#     - Type
#     - Source
#
# This step tests that signature across the ENTIRE PDF.
#
# Important:
#   - No page range is hard-coded.
#   - No CSV is created.
#   - No WCM dataset is created.
#   - Diagnostic validation only.
# ============================================================

PDF_PATH = Path(
    r"C:\macquarie univercity\2026 session2\BUSA3021\group project\BUSA3021-Group-Project-\persona3\WCM\raw\wcm_2025_final.pdf"
)

print("=" * 100)
print("WCM STEP 10 - STRICT TOP 300 GDP SIGNATURE VALIDATION")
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


def normalize(text):
    return " ".join((text or "").upper().split())


def is_rank_number(text):
    return bool(re.fullmatch(r"\d{1,3}", text.strip()))


def has_full_gdp_top300_signature(text):
    """
    Structural signature derived from Step 09 observations.

    This does NOT use page number.
    """

    t = normalize(text)

    required_phrases = [
        "TOP 300",
        "LARGEST COOPERATIVE AND MUTUAL ORGANISATIONS",
        "TURNOVER/GDP",
        "RANK 2023",
        "RANK 2021",
        "ORGANISATION",
        "REGION",
        "COUNTRY",
        "ECONOMIC ACTIVITY",
        "TYPE",
        "SOURCE",
    ]

    return all(
        phrase in t
        for phrase in required_phrases
    )


def find_rank_anchors(words):

    anchors = []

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
                anchors.append(value)

    return anchors


# ------------------------------------------------------------
# 3. Full-document scan
# ------------------------------------------------------------

print("\n[3] FULL PDF STRICT SIGNATURE SCAN")

matched_pages = []
all_ranks = []

for page_number, page in enumerate(pdf.pages, start=1):

    text = page.extract_text() or ""

    if not has_full_gdp_top300_signature(text):
        continue

    words = page.extract_words(
        use_text_flow=False,
        keep_blank_chars=False
    )

    ranks = find_rank_anchors(words)

    matched_pages.append({
        "page": page_number,
        "ranks": ranks,
    })

    all_ranks.extend(ranks)

    if ranks:
        print(
            f"PDF page {page_number:<3} | "
            f"count={len(ranks):<3} | "
            f"min={min(ranks):<3} | "
            f"max={max(ranks):<3} | "
            f"ranks={ranks}"
        )
    else:
        print(
            f"PDF page {page_number:<3} | "
            "SIGNATURE MATCHED BUT NO RANK ANCHORS"
        )


# ------------------------------------------------------------
# 4. Coverage validation
# ------------------------------------------------------------

print("\n" + "=" * 100)
print("[4] STRICT SIGNATURE COVERAGE SUMMARY")
print("=" * 100)

unique_ranks = sorted(set(all_ranks))

missing_ranks = [
    rank
    for rank in range(1, 301)
    if rank not in unique_ranks
]

rank_counts = Counter(all_ranks)

duplicate_ranks = sorted([
    rank
    for rank, count in rank_counts.items()
    if count > 1
])

matched_page_numbers = [
    item["page"]
    for item in matched_pages
]

print(f"Matched pages         : {len(matched_pages)}")
print(f"Matched page numbers  : {matched_page_numbers}")
print(f"Rank observations     : {len(all_ranks)}")
print(f"Unique ranks          : {len(unique_ranks)}")
print(f"Missing ranks 1-300   : {missing_ranks}")
print(f"Duplicate ranks       : {duplicate_ranks}")


# ------------------------------------------------------------
# 5. Sequential continuity check
# ------------------------------------------------------------

print("\n" + "=" * 100)
print("[5] PAGE-TO-PAGE RANK CONTINUITY")
print("=" * 100)

previous_max = None
continuity_issues = []

for item in matched_pages:

    ranks = item["ranks"]

    if not ranks:
        continue

    current_min = min(ranks)
    current_max = max(ranks)

    if previous_max is None:

        print(
            f"PDF page {item['page']}: "
            f"starts at rank {current_min}"
        )

    else:

        expected = previous_max + 1

        if current_min == expected:
            print(
                f"PDF page {item['page']}: "
                f"PASS ({previous_max} -> {current_min})"
            )
        else:
            print(
                f"PDF page {item['page']}: "
                f"FAIL "
                f"(previous max={previous_max}, "
                f"current min={current_min}, "
                f"expected={expected})"
            )

            continuity_issues.append({
                "page": item["page"],
                "previous_max": previous_max,
                "current_min": current_min,
                "expected": expected,
            })

    previous_max = current_max


# ------------------------------------------------------------
# 6. Final diagnostic result
# ------------------------------------------------------------

print("\n" + "=" * 100)
print("[6] VALIDATION RESULT")
print("=" * 100)

coverage_pass = (
    len(all_ranks) == 300
    and len(unique_ranks) == 300
    and not missing_ranks
    and not duplicate_ranks
)

continuity_pass = (
    len(continuity_issues) == 0
)

if coverage_pass and continuity_pass:
    print("STRICT GDP TOP 300 COVERAGE: PASS")
else:
    print("STRICT GDP TOP 300 COVERAGE: REVIEW REQUIRED")

print(f"Coverage check   : {'PASS' if coverage_pass else 'FAIL'}")
print(f"Continuity check : {'PASS' if continuity_pass else 'FAIL'}")

print("\nImportant:")
print(
    "A PASS here validates section identification and rank coverage only."
)
print(
    "It does NOT yet validate every reconstructed field in all 300 records."
)

pdf.close()

print("\n" + "=" * 100)
print("STEP 10 COMPLETE")
print("=" * 100)

print(
    "No WCM CSV or structured dataset was created."
)
