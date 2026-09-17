from pathlib import Path
import re
import sys

# ============================================================
# WCM STEP 08
# Purpose:
#   Scan the entire WCM PDF to identify candidate ranking
#   sections and inspect Rank 2023 coverage page by page.
#
# Important:
#   - No CSV is created.
#   - No dataset is created.
#   - No records are cleaned or transformed.
#   - This is section/rank coverage discovery only.
# ============================================================

PDF_PATH = Path(
    r"C:\macquarie univercity\2026 session2\BUSA3021\group project\BUSA3021-Group-Project-\persona3\WCM\raw\wcm_2025_final.pdf"
)

print("=" * 90)
print("WCM STEP 08 - FULL PDF RANKING SECTION / RANK COVERAGE DISCOVERY")
print("=" * 90)

if not PDF_PATH.exists():
    print("\nSOURCE CHECK: FAIL")
    print(PDF_PATH)
    sys.exit(1)

try:
    import pdfplumber
except ImportError:
    print("\nPDFPLUMBER CHECK: FAIL")
    sys.exit(1)

print("\n[1] SOURCE CHECK")
print("RESULT: PASS")

print("\n[2] PDFPLUMBER CHECK")
print("RESULT: PASS")
print(f"Version: {pdfplumber.__version__}")

pdf = pdfplumber.open(PDF_PATH)

print("\n[3] PDF OPEN CHECK")
print("RESULT: PASS")
print(f"Total pages: {len(pdf.pages)}")


def is_rank_number(text):
    return bool(re.fullmatch(r"\d{1,3}", text.strip()))


def find_candidate_ranks(words, x_min, x_max):

    ranks = []

    for word in words:

        text = word["text"].strip()
        x0 = float(word["x0"])
        top = float(word["top"])

        # Ranking data rows observed below header area.
        if top < 115:
            continue

        if (
            is_rank_number(text)
            and x_min <= x0 <= x_max
        ):
            value = int(text)

            if 1 <= value <= 300:
                ranks.append(value)

    return ranks


turnover_pages = []
gdp_pages = []

print("\n[4] FULL PDF SCAN")
print("Scanning all pages...")

for page_number, page in enumerate(pdf.pages, start=1):

    text = page.extract_text() or ""

    if not text.strip():
        continue

    normalized = " ".join(text.upper().split())

    # --------------------------------------------------------
    # Identify table family from actual page heading.
    # We use heading text to avoid treating arbitrary numbers
    # elsewhere in the report as ranking anchors.
    # --------------------------------------------------------

    is_gdp_table = (
        "TURNOVER/GDP" in normalized
        and "PER CAPITA" in normalized
    )

    is_turnover_table = (
        "LARGEST COOPERATIVE" in normalized
        and "TURNOVER" in normalized
        and not is_gdp_table
    )

    if not is_turnover_table and not is_gdp_table:
        continue

    words = page.extract_words(
        use_text_flow=False,
        keep_blank_chars=False
    )

    if is_gdp_table:

        ranks = find_candidate_ranks(
            words,
            x_min=60,
            x_max=90
        )

        if ranks:
            gdp_pages.append({
                "page": page_number,
                "ranks": ranks
            })

    elif is_turnover_table:

        ranks = find_candidate_ranks(
            words,
            x_min=50,
            x_max=80
        )

        if ranks:
            turnover_pages.append({
                "page": page_number,
                "ranks": ranks
            })


# ------------------------------------------------------------
# Report Turnover ranking coverage
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("[5] TOP 300 BY TURNOVER - PAGE/RANK COVERAGE")
print("=" * 90)

turnover_all_ranks = []

for item in turnover_pages:

    ranks = item["ranks"]

    turnover_all_ranks.extend(ranks)

    print(
        f"PDF page {item['page']:<3} | "
        f"count={len(ranks):<3} | "
        f"min={min(ranks):<3} | "
        f"max={max(ranks):<3} | "
        f"ranks={ranks}"
    )

turnover_unique = sorted(set(turnover_all_ranks))

turnover_missing = [
    rank
    for rank in range(1, 301)
    if rank not in turnover_unique
]

turnover_duplicates = sorted({
    rank
    for rank in turnover_all_ranks
    if turnover_all_ranks.count(rank) > 1
})

print("\nTURNOVER SUMMARY")

print(f"Candidate pages       : {len(turnover_pages)}")
print(f"Rank observations     : {len(turnover_all_ranks)}")
print(f"Unique ranks          : {len(turnover_unique)}")
print(f"Missing ranks 1-300   : {turnover_missing}")
print(f"Duplicate ranks       : {turnover_duplicates}")


# ------------------------------------------------------------
# Report GDP-per-capita ranking coverage
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("[6] TOP 300 BY TURNOVER/GDP PER CAPITA - PAGE/RANK COVERAGE")
print("=" * 90)

gdp_all_ranks = []

for item in gdp_pages:

    ranks = item["ranks"]

    gdp_all_ranks.extend(ranks)

    print(
        f"PDF page {item['page']:<3} | "
        f"count={len(ranks):<3} | "
        f"min={min(ranks):<3} | "
        f"max={max(ranks):<3} | "
        f"ranks={ranks}"
    )

gdp_unique = sorted(set(gdp_all_ranks))

gdp_missing = [
    rank
    for rank in range(1, 301)
    if rank not in gdp_unique
]

gdp_duplicates = sorted({
    rank
    for rank in gdp_all_ranks
    if gdp_all_ranks.count(rank) > 1
})

print("\nGDP PER CAPITA SUMMARY")

print(f"Candidate pages       : {len(gdp_pages)}")
print(f"Rank observations     : {len(gdp_all_ranks)}")
print(f"Unique ranks          : {len(gdp_unique)}")
print(f"Missing ranks 1-300   : {gdp_missing}")
print(f"Duplicate ranks       : {gdp_duplicates}")


# ------------------------------------------------------------
# Final diagnostic summary
# ------------------------------------------------------------

print("\n" + "=" * 90)
print("STEP 08 COMPLETE")
print("=" * 90)

print(
    "The full PDF was scanned for candidate ranking pages "
    "and Rank 2023 coverage only."
)

print(
    "No WCM CSV or structured dataset has been created."
)

pdf.close()
