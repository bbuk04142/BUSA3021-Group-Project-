# WCM Data Preparation - Process Log

## Project Context

This log documents preparation of the World Cooperative Monitor (WCM) 2025 data for Persona 3 of the BUSA3021 group project.

Phase 1 focused on determining whether the WCM Top 300 ranking data could be extracted reliably and reproducibly.

No substantive Persona 3 workforce analysis was performed during this phase.

---

# Phase 1 - Source and Extraction Method Validation

## Step 01 - PDF Structure Check

Script: 01_check_pdf_structure.py

Result:
- PDF opened successfully.
- Total pages: 172.
- 167 pages contained extractable text.
- Ranking pages were machine-readable.
- Full-document OCR was not required.

Decision:
Machine-readable extraction could be investigated directly.

---

## Step 02 - PyMuPDF Default Table Detection

Script: 02_check_table_structure.py

Result:
- Automatic table detection returned 0 tables on tested ranking pages.

Decision:
Default PyMuPDF table extraction was unsuitable.

---

## Step 03 - pdfplumber Default Table Detection

Script: 03_check_pdfplumber_tables.py

Result:
- Table-like structures were detected.
- Primarily the ranking column was recovered reliably.
- Other semantic fields were not reconstructed correctly.

Decision:
Default pdfplumber table extraction was unsuitable.

---

## Step 04 - Text-Based Table Detection

Script: 04_check_text_based_tables.py

Result:
- More visual table structure was recovered.
- Organisation names and multi-line values remained unstable.
- Semantic column boundaries were unreliable.

Decision:
No dataset was created from this method.

---

## Step 05 - Column Geometry Inspection

Script: 05_check_column_geometry.py

Result:
- Stable word-level x/y coordinate patterns were identified.
- Major semantic columns could be distinguished geometrically.
- Multi-line records were confirmed.
- Turnover and GDP rankings used different geometries.

Decision:
Coordinate-based extraction was feasible.
Separate schemas would be required for the two ranking sections.

---

## Step 06 - Rank Anchor and Row-Band Validation

Script: 06_check_row_bands.py

Result:
- Rank 2023 values could be used as row anchors.
- Midpoint-based vertical row bands retained multi-line record content.

Decision:
Adopt the following extraction architecture:

Rank Anchor -> Row Band -> Word Collection -> Column Classification -> Field Reconstruction

---

## Step 07 - Semantic Column Reconstruction

Script: 07_test_column_reconstruction.py

Result:
- Selected complex records were successfully reconstructed.
- Tested examples included CBH Group, HCF, Royal Cosun and GESCO.
- Blank employee fields could remain blank.
- Multi-line organisation names could be reconstructed.

Decision:
Proceed to full ranking coverage validation.

---

## Step 08 - Ranking Coverage Discovery

Script: 08_check_ranking_coverage.py

Turnover result:
- 300 rank observations.
- 300 unique ranks.
- No missing ranks.
- No duplicate ranks.

Initial GDP result:
- 382 rank observations.
- 300 unique ranks.
- Duplicate rank values appeared.

Decision:
The GDP detection rule was too broad and required diagnosis.

---

## Step 09 - GDP False-Positive Diagnosis

Script: 09_diagnose_gdp_false_positives.py

Result:
Two causes were identified:

1. Summary or visual pages containing rank-like numeric values.
2. Genuine Top 10 GDP-per-capita ranking tables outside the required full Top 300 ranking.

Decision:
Identify the full GDP Top 300 section using its complete structural signature rather than a generic GDP phrase or assumed page range.

---

## Step 10 - Strict GDP Top 300 Validation

Script: 10_validate_gdp_top300_signature.py

Result:
- 300 rank observations.
- 300 unique ranks.
- No missing ranks.
- No duplicate ranks.
- Rank continuity: PASS.

New issue:
Adjacent pages sometimes contained ranking text but no rank anchors in the expected x-coordinate range.

Decision:
Investigate the adjacent-page structure before completing Phase 1.

---

## Step 11 - Interleaved Page Investigation

Script: 11_check_interleaved_pages.py

Result:
- Apparently rank-less adjacent pages were not empty.
- They contained essentially the same ranking content as the preceding ranking page.
- The pattern occurred in both Turnover and GDP sections.

Decision:
Investigate the underlying coordinate geometry.

---

## Step 12 - Paired-Page Coordinate Comparison

Script: 12_compare_paired_page_coordinates.py

Result:
- Paired pages contained the same records at the same vertical positions.
- The second representation was horizontally shifted by approximately one PDF page width.
- PDF page width was approximately 595.276.
- The same pattern occurred in ranks, organisations, headers, Turnover records and GDP records.

Decision:
The shifted representation must not be treated as additional records.

---

## Step 13 - Full Paired-Page Shift Validation

Script: 13_validate_full_paired_page_shift.py

Turnover:
- 22 page pairs tested.
- Minimum match ratio: 1.0000.
- Maximum match ratio: 1.0000.
- Average match ratio: 1.0000.

GDP:
- 19 page pairs tested.
- Minimum match ratio: 1.0000.
- Maximum match ratio: 1.0000.
- Average match ratio: 1.0000.

Decision:
The paired-page shift pattern was confirmed across the complete validated ranking sections.

Only one canonical representation of each ranking page should be extracted.

---

# Phase 1 Final Decision

Status: COMPLETE

Standard automatic table extraction was not sufficiently reliable for the WCM ranking tables.

The validated extraction architecture is:

WCM PDF
-> Identify the correct Top 300 section
-> Use one canonical page representation
-> Extract word coordinates
-> Detect Rank 2023 anchors
-> Construct vertical row bands
-> Collect words belonging to each record
-> Classify words using section-specific x-coordinate boundaries
-> Reconstruct multi-line fields
-> Create structured raw extraction

Separate schemas are required for:

1. Top 300 by Turnover
2. Top 300 by Turnover/GDP per Capita

The shifted paired-page representation must not be extracted as additional records.

---

## Phase 1 Limitations

Phase 1 does not prove that the final extracted dataset is correct.

Remaining work includes:

- full record extraction;
- full-field validation;
- missing-value assessment;
- duplicate assessment;
- data-type validation;
- cleaning and standardisation;
- preservation of original WCM classifications;
- Persona 3 data availability assessment;
- Persona 3 feasibility assessment.

---

# Next Phase - Phase 2: Full Data Extraction

Phase 2 will apply the validated coordinate-based extraction method to the complete WCM Top 300 ranking sections.

The first outputs will be treated as raw structured extraction, not as cleaned or analysis-ready data.
