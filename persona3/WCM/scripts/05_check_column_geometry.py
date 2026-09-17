from pathlib import Path
import sys

# ============================================================
# WCM STEP 05
# Purpose:
#   Inspect word-level x/y coordinates on selected WCM pages
#   to determine whether stable column boundaries exist.
#
# Important:
#   - No dataset is created.
#   - No CSV is created.
#   - No values are cleaned or transformed.
#   - This step is geometry inspection only.
# ============================================================

PDF_PATH = Path(
    r"C:\macquarie univercity\2026 session2\BUSA3021\group project\BUSA3021-Group-Project-\persona3\WCM\raw\wcm_2025_final.pdf"
)

# Pages selected from previously validated table sections.
TEST_PAGES = [74, 94, 104, 142]

print("=" * 82)
print("WCM STEP 05 - COLUMN GEOMETRY VALIDATION")
print("=" * 82)


# ------------------------------------------------------------
# 1. Source check
# ------------------------------------------------------------

print("\n[1] SOURCE CHECK")

if not PDF_PATH.exists():
    print("RESULT: FAIL")
    print(f"PDF not found: {PDF_PATH}")
    sys.exit(1)

print("RESULT: PASS")
print(f"PDF: {PDF_PATH}")


# ------------------------------------------------------------
# 2. pdfplumber check
# ------------------------------------------------------------

print("\n[2] PDFPLUMBER CHECK")

try:
    import pdfplumber
except ImportError:
    print("RESULT: FAIL")
    print("pdfplumber is not installed.")
    sys.exit(1)

print("RESULT: PASS")
print(f"pdfplumber version: {pdfplumber.__version__}")


# ------------------------------------------------------------
# 3. Open PDF
# ------------------------------------------------------------

try:
    pdf = pdfplumber.open(PDF_PATH)
except Exception as e:
    print("RESULT: FAIL")
    print(f"{type(e).__name__}: {e}")
    sys.exit(1)

print("\n[3] PDF OPEN CHECK")
print("RESULT: PASS")
print(f"Total pages: {len(pdf.pages)}")


# ------------------------------------------------------------
# 4. Inspect word coordinates
# ------------------------------------------------------------

print("\n[4] WORD COORDINATE INSPECTION")

for pdf_page_number in TEST_PAGES:

    print("\n" + "=" * 82)
    print(f"PDF PAGE {pdf_page_number}")
    print("=" * 82)

    if pdf_page_number < 1 or pdf_page_number > len(pdf.pages):
        print("PAGE CHECK: FAIL")
        continue

    page = pdf.pages[pdf_page_number - 1]

    try:
        words = page.extract_words(
            use_text_flow=False,
            keep_blank_chars=False
        )
    except Exception as e:
        print("WORD EXTRACTION ERROR")
        print(f"{type(e).__name__}: {e}")
        continue

    print(f"Words extracted: {len(words)}")

    if not words:
        print("No words extracted.")
        continue

    # --------------------------------------------------------
    # A. Overall x-coordinate range
    # --------------------------------------------------------

    x0_values = [float(w["x0"]) for w in words]
    x1_values = [float(w["x1"]) for w in words]

    print(
        f"Overall X range: "
        f"{min(x0_values):.2f} -> {max(x1_values):.2f}"
    )

    # --------------------------------------------------------
    # B. Show likely header-region words
    #
    # We intentionally do NOT hard-code column boundaries.
    # We first inspect actual positions.
    # --------------------------------------------------------

    print("\n--- HEADER / UPPER TABLE REGION WORDS ---")

    header_words = [
        w for w in words
        if float(w["top"]) < 220
    ]

    header_words = sorted(
        header_words,
        key=lambda w: (round(float(w["top"]), 1), float(w["x0"]))
    )

    for w in header_words[:120]:
        print(
            f"text={w['text']!r:<28} "
            f"x0={float(w['x0']):7.2f} "
            f"x1={float(w['x1']):7.2f} "
            f"top={float(w['top']):7.2f} "
            f"bottom={float(w['bottom']):7.2f}"
        )

    # --------------------------------------------------------
    # C. Find words containing Australia
    # --------------------------------------------------------

    australia_words = [
        w for w in words
        if "australia" in w["text"].lower()
    ]

    print("\n--- AUSTRALIA WORD POSITION ---")

    if australia_words:
        for w in australia_words:
            print(
                f"text={w['text']!r} "
                f"x0={float(w['x0']):.2f} "
                f"x1={float(w['x1']):.2f} "
                f"top={float(w['top']):.2f} "
                f"bottom={float(w['bottom']):.2f}"
            )
    else:
        print("Australia not found on this page.")

    # --------------------------------------------------------
    # D. Show all words on the same visual line as Australia
    # --------------------------------------------------------

    if australia_words:

        for aus_word in australia_words:

            aus_top = float(aus_word["top"])

            same_line_words = [
                w for w in words
                if abs(float(w["top"]) - aus_top) <= 3.0
            ]

            same_line_words = sorted(
                same_line_words,
                key=lambda w: float(w["x0"])
            )

            print(
                "\n--- WORDS ON SAME VISUAL LINE AS AUSTRALIA ---"
            )
            print(f"Reference top coordinate: {aus_top:.2f}")

            for w in same_line_words:
                print(
                    f"text={w['text']!r:<28} "
                    f"x0={float(w['x0']):7.2f} "
                    f"x1={float(w['x1']):7.2f} "
                    f"top={float(w['top']):7.2f}"
                )


# ------------------------------------------------------------
# 5. Close PDF
# ------------------------------------------------------------

pdf.close()


# ------------------------------------------------------------
# 6. Summary
# ------------------------------------------------------------

print("\n" + "=" * 82)
print("STEP 05 COMPLETE")
print("=" * 82)

print(
    "Word-level coordinates were inspected only. "
    "No WCM dataset has been created, cleaned, or transformed."
)
