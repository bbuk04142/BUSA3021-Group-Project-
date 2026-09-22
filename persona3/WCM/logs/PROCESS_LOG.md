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

---

# Phase 2 - Full Data Extraction

## Phase 2 Purpose

Phase 1 established that the WCM Top 300 ranking tables could not be reliably extracted using standard automatic table detection alone.

Phase 2 applied the validated coordinate-based reconstruction method to the complete ranking sections and created structured raw CSV outputs.

The objectives of this phase were to:

- reconstruct all 300 records in the Top 300 by Turnover ranking;
- reconstruct all 300 records in the Top 300 by Turnover/GDP per Capita ranking;
- verify complete rank coverage before writing output files;
- preserve the values and classifications displayed in the WCM source without cleaning or standardisation;
- investigate material inconsistencies detected during extraction;
- create reproducible raw CSV files for later data-quality validation.

This phase was extraction only.

No WCM sector mapping, ABS/ANZSIC mapping, cleaning, standardisation, Persona 3 feasibility classification, or workforce analysis was performed.

---

## Step 01 - Test Full Turnover Record Reconstruction on One Canonical Page

Script: phase2_01_test_full_turnover_page.py

Purpose:

Apply the Phase 1 reconstruction method to a complete canonical Turnover ranking page before scaling the method across the section.

Test page:

- PDF page 94;
- expected ranks 142-155.

Method:

- extracted positioned words using pdfplumber;
- detected Rank 2023 anchors;
- constructed vertical record bands;
- assigned words to the validated Turnover x-coordinate columns;
- reconstructed multi-line fields;
- preserved blank fields.

Result:

- 14 records reconstructed;
- ranks 142-155 recovered;
- known Australian record CBH Group at rank 154 was reconstructed;
- field separation and multi-line reconstruction behaved as expected.

Decision:

The validated Turnover reconstruction method was suitable for broader cross-page testing.

No CSV was created at this step.

---

## Step 02 - Validate Turnover Schema Across Start, Middle and End Pages

Script: phase2_02_validate_turnover_schema_across_pages.py

Purpose:

Check whether the same Turnover coordinate schema remained usable across different parts of the complete ranking.

Pages tested:

- page 74: ranks 1-14;
- page 94: ranks 142-155;
- page 116: ranks 293-300.

Initial issue:

The copied diagnostic function originally allowed only the earlier sample pages.

This caused a configuration failure when pages 74 and 116 were introduced.

The problem was not evidence of a PDF extraction failure. The page-allowance condition in the diagnostic script was updated so that the start, middle and end validation pages could use the validated Turnover schema.

Result:

- page 74: 14 records;
- page 94: 14 records;
- page 116: 8 records;
- total validation sample: 36 records;
- expected rank ranges were recovered;
- fields remained separated across the tested section.

Decision:

The Turnover schema was sufficiently stable to proceed to full 300-record reconstruction.

---

## Step 03 - Validate Full Turnover Reconstruction

Script: phase2_03_validate_full_turnover_reconstruction.py

Purpose:

Reconstruct the complete Top 300 by Turnover ranking in memory and validate structural completeness before creating a CSV.

Canonical pages used:

74, 76, 78, 80, 82, 84, 86, 88, 90, 92, 94, 96, 98, 100, 102, 104, 106, 108, 110, 112, 114 and 116.

Only the canonical representation of each paired ranking page was used, following the Phase 1 paired-page validation.

Coverage result:

- reconstructed records: 300;
- unique Rank 2023 values: 300;
- missing ranks: 0;
- duplicate ranks: 0;
- rank-order violations: 0.

Missing-field assessment:

- rank_2023: 0 blank;
- rank_2021: 32 blank;
- organisation: 0 blank;
- region: 0 blank;
- country: 0 blank;
- turnover_2023_usd_bn: 0 blank;
- economic_data_source: 0 blank;
- economic_activity: 0 blank;
- type: 0 blank;
- employees_2023: 146 blank;
- employee_reference_date: 146 blank;
- employee_measure_type: 146 blank;
- employee_data_source: 146 blank.

Employee-field consistency:

- complete employee-information sets: 154;
- fully missing employee-information sets: 146;
- partially populated employee-information sets: 0.

This indicates that the four employee-related fields behaved as a consistent group in the reconstructed ranking.

Employee measure types among populated records:

- Headcount: 136;
- FTE: 18.

Turnover numeric validation:

- numeric Turnover records: 300;
- invalid Turnover records: 0.

Observed row-level category counts included:

Economic data source:

- Desk Research: 234;
- NCB: 38;
- ICMIF: 9;
- CoopFR: 8;
- JCCU: 3;
- Private Database: 3;
- Submitted: 3;
- BCCM: 1;
- CEPES: 1.

Economic activity:

- Agriculture and food industries: 105;
- Insurance: 96;
- Wholesale and retail trade: 54;
- Financial service: 29;
- Utilities: 7;
- Education, health and social work: 3;
- Industry: 3;
- Fishing: 1;
- Housing: 1;
- Other services: 1.

Organisation type:

- Producer: 133;
- Mutual: 80;
- Consumer/User: 71;
- Non Coop controlled by coop(s): 9;
- Worker: 4;
- Multistakeholder: 2;
- Producer + Consumer/User: 1.

Important issue detected:

The sum of the 300 displayed Turnover values reconstructed from the ranking was USD 2,787.05 billion.

The WCM report states an overall Top 300 turnover of USD 2,788.66 billion.

Difference:

USD 1.61 billion.

Because this discrepancy was larger than expected and could indicate either an extraction problem or a source-level reconciliation issue, CSV generation was paused and additional diagnostics were performed in Steps 04-09.

---

## Step 04 - Confirm the Published Top 300 Turnover Total

Script: phase2_04_check_published_turnover_total.py

Purpose:

Confirm that USD 2,788.66 billion had been read correctly from the report rather than relying on a manually remembered figure.

Result:

The published Top 300 turnover total of USD 2,788.66 billion was confirmed in the WCM report, including relevant contexts around pages 15 and 22.

Decision:

The discrepancy identified in Step 03 was genuine and required further investigation.

---

## Step 05 - Check WCM Rounding Notes

Script: phase2_05_check_turnover_rounding_notes.py

Purpose:

Determine whether documented rounding rules could explain the difference between the sum of displayed row values and the published aggregate.

Result:

The methodology states that economic values expressed in billions are rounded to the second decimal place.

Percentages are rounded to the nearest whole number.

No specific rule explaining how the published Top 300 aggregate was calculated from the displayed row values was identified.

Decision:

Rounding was a plausible contributor but could not yet be accepted as a complete explanation.

---

## Step 06 - Quantify the Maximum Simple Rounding Difference

Script: phase2_06_quantify_turnover_reconciliation_gap.py

Purpose:

Test whether ordinary independent rounding of 300 displayed values to two decimal places could by itself explain the USD 1.61 billion difference.

Calculation:

For ordinary nearest rounding to 0.01 billion, the maximum absolute rounding difference for one displayed value is less than 0.005 billion.

Across 300 rows, the theoretical cumulative maximum is approximately:

300 x 0.005 = 1.500 billion.

Observed difference:

USD 1.61 billion.

The observed difference exceeds this simple bound by approximately USD 0.11 billion.

Decision:

Simple independent two-decimal rounding alone is insufficient to fully explain the discrepancy.

This does not prove an extraction error.

Possible source-level explanations remained open, including aggregation from unrounded underlying values, revisions, currency conversion processes, or another reporting process not disclosed in the report.

---

## Step 07 - Validate All 300 Turnover Values Against Raw PDF Tokens

Script: phase2_07_check_turnover_raw_tokens.py

Purpose:

Test whether the coordinate reconstruction had altered, omitted, merged or incorrectly interpreted any of the 300 displayed Turnover values.

Method:

The reconstructed Turnover values were compared against the raw word tokens located in the validated Turnover value coordinate band for every canonical ranking page.

Result:

- records checked: 300;
- exact matches: 300;
- mismatches: 0;
- multi-token Turnover-value cases: 0.

Decision:

No evidence was found that the USD 1.61 billion discrepancy resulted from incorrectly reconstructed displayed Turnover values.

The row-level Turnover extraction was therefore retained.

---

## Step 08 - Check Aggregate and Currency-Conversion Methodology

Script: phase2_08_check_turnover_aggregate_methodology.py

Purpose:

Search the WCM methodology for information that could explain how the report produced the published aggregate.

Relevant methodology confirmed:

- economic data are converted from local currencies to USD;
- World Bank 2023 average exchange rates are used;
- financial-service organisations use sector-specific economic measures;
- banking income is used for banking organisations;
- premium income is used for insurance organisations;
- other organisations generally use turnover.

Result:

No explicit methodology statement was identified that explains how the published USD 2,788.66 billion Top 300 aggregate was reconciled with the 300 rounded values displayed in the ranking.

---

## Step 09 - Check Published Turnover Total Context

Script: phase2_09_check_turnover_total_context.py

Purpose:

Perform a final source-context check before deciding whether to continue investigating the Turnover discrepancy.

Result:

The USD 2,788.66 billion total was again confirmed in the report.

A methodology reference to a "sum of" values was found, but this referred to the definition of economic data for financial-service organisations rather than a formula for calculating the Top 300 aggregate.

No report statement explaining the USD 1.61 billion reconciliation difference was found.

Final decision on Turnover reconciliation:

The discrepancy is retained as an unresolved source-level reconciliation difference.

The final Phase 2 interpretation is:

The sum of the 300 turnover values displayed in the WCM ranking is USD 2,787.05 billion, while the report states an overall Top 300 turnover of USD 2,788.66 billion. All 300 displayed turnover values were validated against the raw PDF text. The report documents two-decimal rounding and USD conversion methodology but does not specify how the published aggregate was calculated. Therefore, the USD 1.61 billion difference cannot be fully reconciled from the published report.

No unsupported correction was applied to the extracted data.

The published total was not hard-coded into the row-level dataset.

---

## Step 10 - Create Raw Top 300 Turnover CSV

Script: phase2_10_extract_turnover_raw_csv.py

Output:

extracted_data/wcm_top300_turnover_raw.csv

Purpose:

Write the validated 300-record Turnover reconstruction to a reproducible raw CSV while preserving source values.

Safety gate before writing:

The CSV was written only if:

- full rank coverage passed;
- 300 valid records were reconstructed;
- all Turnover values passed numeric validation.

CSV-writing controls:

- Python standard-library csv.DictWriter was used;
- extrasaction="raise" was used to detect unexpected fields;
- UTF-8 with BOM was used for compatibility;
- no cleaning or standardisation was performed.

Fields written:

- rank_2023;
- rank_2021;
- organisation;
- region;
- country;
- turnover_2023_usd_bn;
- economic_data_source;
- economic_activity;
- type;
- employees_2023;
- employee_reference_date;
- employee_measure_type;
- employee_data_source;
- source_pdf_page.

Result:

- safety gate: PASS;
- rows written: 300.

Independent CSV validation using PowerShell Import-Csv confirmed:

- file exists;
- rows: 300;
- columns: 14;
- unique ranks: 300;
- missing ranks: 0.

Representative records included:

- rank 1: Groupe Credit Agricole, France, turnover 107.42, source PDF page 74;
- rank 154: CBH Group, Australia, turnover 4.00, source PDF page 94;
- rank 213: HCF, Australia, turnover 2.48, source PDF page 104;
- rank 300: Grange Mutual Casualty Pool, USA, turnover 1.49, source PDF page 116.

Turnover raw extraction status:

COMPLETE.

---

## Step 11 - Validate Full Turnover/GDP per Capita Reconstruction

Script: phase2_11_gdp_validate_full_reconstruction.py

Purpose:

Apply the validated GDP-specific coordinate schema to the complete Top 300 by Turnover/GDP per Capita ranking before writing a CSV.

Canonical pages:

118, 120, 122, 124, 126, 128, 130, 132, 134, 136, 138, 140, 142, 144, 146, 148, 150, 152 and 154.

Page-level record counts:

- page 118: 15 records, ranks 1-15;
- page 120: 16 records, ranks 16-31;
- page 122: 16 records, ranks 32-47;
- page 124: 16 records, ranks 48-63;
- page 126: 16 records, ranks 64-79;
- page 128: 16 records, ranks 80-95;
- page 130: 16 records, ranks 96-111;
- page 132: 16 records, ranks 112-127;
- page 134: 16 records, ranks 128-143;
- page 136: 16 records, ranks 144-159;
- page 138: 16 records, ranks 160-175;
- page 140: 16 records, ranks 176-191;
- page 142: 15 records, ranks 192-206;
- page 144: 16 records, ranks 207-222;
- page 146: 16 records, ranks 223-238;
- page 148: 16 records, ranks 239-254;
- page 150: 17 records, ranks 255-271;
- page 152: 16 records, ranks 272-287;
- page 154: 13 records, ranks 288-300.

Coverage result:

- canonical pages: 19;
- reconstructed records: 300;
- unique ranks: 300;
- missing ranks: 0;
- duplicate ranks: 0.

GDP-ratio validation:

- numeric ratio records: 300;
- invalid ratio records: 0.

Rank-order validation:

- adjacent comparisons: 299;
- order violations: 0.

Representative records:

Rank 1:
- Gujarat Cooperative Milk Marketing Federation Ltd (AMUL);
- India;
- Agriculture and food industries;
- Producer;
- Turnover/GDP per capita: 2,899,260;
- source: Desk Research;
- source PDF page 118.

Rank 193:
- Co-operative Bulk Handling (CBH Group);
- Australia;
- Agriculture and food industries;
- Producer;
- Turnover/GDP per capita: 62,441;
- source: Desk Research;
- source PDF page 142.

Rank 241:
- Hospital Contribution Fund (HCF);
- Australia;
- Insurance;
- Mutual;
- Turnover/GDP per capita: 38,744;
- source: Desk Research;
- source PDF page 148.

Rank 255:
- Capricorn Society;
- Australia;
- Wholesale and retail trade;
- Producer;
- Turnover/GDP per capita: 35,297;
- source: NCB;
- source PDF page 150.

Rank 300:
- Arterris;
- France;
- Agriculture and food industries;
- Producer;
- Turnover/GDP per capita: 27,582;
- source: Desk Research;
- source PDF page 154.

Result:

Full GDP reconstruction validation passed.

No CSV was created in Step 11.

---

## Step 12 - Create Raw Top 300 Turnover/GDP per Capita CSV

Script: phase2_12_gdp_extract_raw_csv.py

Output:

extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv

Purpose:

Write the validated GDP ranking reconstruction to a raw CSV without modifying the source classifications or displayed values.

Safety gate before writing required:

- complete rank coverage;
- valid GDP ratio values;
- zero rank-order violations;
- exactly 300 reconstructed records.

Result:

- safety gate: PASS;
- coverage: PASS;
- GDP ratio numeric validation: PASS;
- GDP rank-order validation: PASS;
- rows written: 300.

Fields written:

- rank_2023;
- rank_2021;
- organisation;
- region;
- country;
- economic_activity;
- type;
- turnover_gdp_per_capita_2023;
- source;
- source_pdf_page.

Independent CSV validation using PowerShell Import-Csv confirmed:

- file exists;
- rows: 300;
- columns: 10;
- unique ranks: 300;
- missing ranks: 0;
- duplicate ranks: 0.

Representative records were re-read successfully from the written CSV, including:

- AMUL at rank 1;
- CBH Group at rank 193;
- HCF at rank 241;
- Capricorn Society at rank 255;
- Arterris at rank 300.

GDP raw extraction status:

COMPLETE.

---

# Phase 2 Outputs

Two structured raw datasets were created:

1. extracted_data/wcm_top300_turnover_raw.csv
   - 300 rows;
   - 14 columns;
   - Top 300 by Turnover.

2. extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv
   - 300 rows;
   - 10 columns;
   - Top 300 by Turnover/GDP per Capita.

These files are raw structured extractions.

They are not cleaned, standardised, mapped, merged, or analysis-ready datasets.

Original WCM terminology and classifications have intentionally been preserved.

---

# Phase 2 Important Data-Quality Findings

## Turnover Aggregate Reconciliation

Displayed ranking values sum to:

USD 2,787.05 billion.

Published WCM Top 300 total:

USD 2,788.66 billion.

Difference:

USD 1.61 billion.

All 300 displayed Turnover values were independently validated against the raw PDF tokens.

The difference could not be fully reconciled from the methodology published in the report.

This issue must remain documented rather than silently corrected.

## Published Summary vs Reconstructed Row-Level Categories

Some row-level category totals reconstructed from the ranking differ from summary figures published elsewhere in the report.

Examples include:

- Agriculture and food industries: reconstructed 105 versus published summary 107;
- Insurance: reconstructed 96 versus published summary 95;
- Producer: reconstructed 133 versus published summary 134;
- Mutual: reconstructed 80 versus published summary 79.

Phase 2 does not assume that these differences are extraction errors.

Possible causes must be investigated during Phase 3 using source-level validation.

No row-level category values were changed in Phase 2.

## Employee Data Completeness

Employee information is incomplete in the Turnover ranking.

Of 300 records:

- 154 contain a complete employee-information set;
- 146 have all four employee-related fields missing;
- 0 contain a partially populated employee-information set.

The missing employee information must not be interpreted as zero employees.

---

# Phase 2 Decisions

1. Use only the canonical ranking pages validated in Phase 1.

2. Preserve the WCM raw classifications exactly as reconstructed.

3. Do not overwrite WCM economic activity or organisation type with later standardised classifications.

4. Do not force the 300 displayed Turnover values to reconcile with the published aggregate.

5. Preserve the USD 1.61 billion aggregate discrepancy as a documented source-level issue.

6. Treat missing employee fields as missing data, not zero.

7. Keep Turnover and Turnover/GDP per Capita as separate raw datasets.

8. Do not perform Persona 3 analysis during extraction.

9. Defer category-count reconciliation, data cleaning and standardisation to later phases.

---

# Phase 2 Final Decision

Status: COMPLETE

The validated Phase 1 extraction architecture was successfully applied to both complete WCM Top 300 ranking sections.

Both ranking datasets contain complete Rank 2023 coverage from 1 to 300 with no missing or duplicate ranks.

Raw CSV outputs were independently re-read and structurally validated after writing.

Phase 2 therefore satisfies its objective of producing reproducible structured raw WCM ranking data.

This does not mean that the data are analysis-ready.

Several source-level and data-quality issues remain intentionally unresolved for formal validation in the next phase.

---

## Phase 2 Limitations and Handoff

The following issues remain for Phase 3:

- validate row-level categorical values against the source where summary totals disagree;
- investigate reconstructed economic-activity counts versus published summary counts;
- investigate reconstructed organisation-type counts versus published summary counts;
- assess missing values systematically;
- validate field formats and data types;
- identify any additional source inconsistencies;
- distinguish genuine source missingness from extraction problems;
- determine which issues require cleaning and which must remain documented limitations.

Cleaning and standardisation are not part of Phase 2.

Persona 3 feasibility assessment is also not part of Phase 2.

---

# Next Phase - Phase 3: Data Quality Validation

Phase 3 will validate the two raw structured datasets before any cleaning or standardisation is performed.

The main objective is to determine whether observed inconsistencies originate from extraction, source presentation, source definitions, or genuine missing data.

Only after those checks are complete should the workflow proceed to Phase 4 cleaning and standardisation.

