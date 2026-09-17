from pathlib import Path
import re
import sys

# ============================================================
# WCM STEP 06
# Purpose:
#   Validate whether Rank 2023 positions can be used as row
#   anchors to reconstruct multi-line WCM records.
#
# Strategy:
#   1. Detect likely Rank 2023 words by their x-position.
#   2. Use midpoints between neighbouring ranks to define
#      vertical row bands.
#   3. Collect every word inside each band's vertical range.
#   4. Display words ordered by x/y position.
#
# No dataset or CSV is created.
# ============================================================

PDF_PATH = Path(
    r"C:\macquarie univercity\2026 session2\BUSA3021\group project\BUSA3021-Group-Project-\persona3\WCM\raw\wcm_2025_final.pdf"
)

TEST_PAGES = [94, 104, 142]

print("=" * 84)
print("WCM STEP 06 - ROW BAND VALIDATION")
print("=" * 84)

if not PDF_PATH.exists():
    print("SOURCE CHECK: FAIL")
    print(PDF_PATH)
    sys.exit(1)

try:
    import pdfplumber
except ImportError:
    print("PDFPLUMBER CHECK: FAIL")
    sys.exit(1)

print("\n[1] SOURCE CHECK")
print("RESULT: PASS")

print("\n[2] PDFPLUMBER CHECK")
print("RESULT: PASS")
print(f"Version: {pdfplumber.__version__}")

pdf = pdfplumber.open(PDF_PATH)

print("\n[3] PDF OPEN CHECK")
print("RESULT: PASS")
print(f"Pages: {len(pdf.pages)}")


def is_integer_word(text):
    return bool(re.fullmatch(r"\d{1,3}", text.strip()))


for page_number in TEST_PAGES:

    print("\n" + "=" * 84)
    print(f"PDF PAGE {page_number}")
    print("=" * 84)

    page = pdf.pages[page_number - 1]

    words = page.extract_words(
        use_text_flow=False,
        keep_blank_chars=False
    )

    # --------------------------------------------------------
    # Rank geometry differs between the two table layouts.
    #
    # Turnover pages:
    # Rank 2023 approx x0 55-70
    #
    # GDP-per-capita pages:
    # Rank 2023 approx x0 65-82
    #
    # These broad ranges are based ONLY on Step 05 evidence.
    # --------------------------------------------------------

    if page_number == 142:
        rank_x_min = 60
        rank_x_max = 90
    else:
        rank_x_min = 50
        rank_x_max = 80

    candidate_ranks = []

    for w in words:

        text = w["text"].strip()
        x0 = float(w["x0"])
        top = float(w["top"])

        # Exclude header area.
        if top < 120:
            continue

        if (
            is_integer_word(text)
            and rank_x_min <= x0 <= rank_x_max
        ):
            rank_value = int(text)

            if 1 <= rank_value <= 300:
                candidate_ranks.append({
                    "rank": rank_value,
                    "top": top,
                    "word": w
                })

    candidate_ranks = sorted(
        candidate_ranks,
        key=lambda x: x["top"]
    )

    print(f"Candidate Rank 2023 anchors found: {len(candidate_ranks)}")

    print("\nRank anchors:")

    for r in candidate_ranks:
        print(
            f"Rank {r['rank']:<3} "
            f"top={r['top']:.2f}"
        )

    if len(candidate_ranks) < 2:
        print("Not enough anchors to build row bands.")
        continue

    # --------------------------------------------------------
    # Construct vertical row bands using midpoint between ranks.
    # --------------------------------------------------------

    bands = []

    for i, current in enumerate(candidate_ranks):

        current_top = current["top"]

        if i == 0:
            next_top = candidate_ranks[i + 1]["top"]
            gap = next_top - current_top

            upper = max(115, current_top - gap / 2)

        else:
            previous_top = candidate_ranks[i - 1]["top"]
            upper = (previous_top + current_top) / 2

        if i == len(candidate_ranks) - 1:
            previous_top = candidate_ranks[i - 1]["top"]
            gap = current_top - previous_top

            lower = current_top + gap / 2

        else:
            next_top = candidate_ranks[i + 1]["top"]
            lower = (current_top + next_top) / 2

        bands.append({
            "rank": current["rank"],
            "anchor_top": current_top,
            "upper": upper,
            "lower": lower
        })

    # --------------------------------------------------------
    # Show selected bands.
    #
    # Australia-related known ranks from previous diagnostics
    # plus several neighbouring rows for comparison.
    # --------------------------------------------------------

    if page_number == 94:
        target_ranks = {152, 153, 154, 155, 156}

    elif page_number == 104:
        target_ranks = {211, 212, 213, 214, 215}

    elif page_number == 142:
        target_ranks = {192, 193, 194, 195}

    else:
        target_ranks = set()

    print("\n[4] SELECTED ROW BAND CONTENT")

    for band in bands:

        if band["rank"] not in target_ranks:
            continue

        print("\n" + "-" * 84)

        print(
            f"RANK {band['rank']} | "
            f"anchor={band['anchor_top']:.2f} | "
            f"band={band['upper']:.2f} -> {band['lower']:.2f}"
        )

        print("-" * 84)

        band_words = [
            w for w in words
            if band["upper"]
            <= float(w["top"])
            < band["lower"]
        ]

        # First show the words in visual reading order.
        visual_order = sorted(
            band_words,
            key=lambda w: (
                round(float(w["top"]), 2),
                float(w["x0"])
            )
        )

        print("\nVISUAL ORDER:")

        for w in visual_order:

            print(
                f"text={w['text']!r:<30} "
                f"x0={float(w['x0']):7.2f} "
                f"top={float(w['top']):7.2f}"
            )

        # Also show words sorted primarily by x-position.
        # This helps determine column membership.
        x_order = sorted(
            band_words,
            key=lambda w: (
                float(w["x0"]),
                float(w["top"])
            )
        )

        print("\nX-POSITION ORDER:")

        for w in x_order:

            print(
                f"text={w['text']!r:<30} "
                f"x0={float(w['x0']):7.2f} "
                f"top={float(w['top']):7.2f}"
            )


pdf.close()

print("\n" + "=" * 84)
print("STEP 06 COMPLETE")
print("=" * 84)

print(
    "Rank-anchor row bands were tested only. "
    "No WCM dataset has been created, cleaned, or transformed."
)
