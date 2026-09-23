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


# ============================================================
# PHASE 3
# ============================================================

## Phase 3 — Data Quality Validation

### Status

COMPLETE — validation completed before cleaning or standardisation.

### Purpose

Phase 3 evaluated the quality, internal consistency, source fidelity, and structural reliability of the two raw datasets created in Phase 2:

- `extracted_data/wcm_top300_turnover_raw.csv`
- `extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv`

The purpose of this phase was not to clean, standardise, or overwrite source values.

The objective was to identify and classify data-quality issues before Phase 4 so that later cleaning decisions can distinguish:

1. extraction errors,
2. source-level inconsistencies,
3. formatting variations,
4. missing data,
5. legitimate source differences, and
6. unresolved issues where the published report does not provide enough evidence for a defensible correction.

Raw WCM values were preserved throughout Phase 3.

---

### Scripts used

1. `phase3_01_validate_raw_dataset_structure.py`
2. `phase3_02_validate_employee_missingness_pattern.py`
3. `phase3_03_validate_employee_values.py`
4. `phase3_04_validate_employee_anomalies_against_pdf.py`
5. `phase3_05_profile_turnover_categorical_values.py`
6. `phase3_06_compare_published_and_row_category_counts.py`
7. `phase3_07_trace_insurance_mutual_classification.py`
8. `phase3_08_inspect_category_methodology.py`
9. `phase3_09_isolate_category_discrepancy_candidates.py`
10. `phase3_10_crosscheck_discrepancy_candidates.py`
11. `phase3_11_reconcile_turnover_gdp_classifications.py`
12. `phase3_12_validate_classification_mismatches_against_pdf.py`
13. `phase3_13_identify_unmatched_name_variants.py`
14. `phase3_14_validate_extended_organisation_matches.py`
15. `phase3_15_compare_gdp_row_counts_with_published_counts.py`
16. `phase3_16_validate_gdp_published_type_counts.py`
17. `phase3_17_trace_turnover_summary_discrepancy.py`
18. `phase3_18_validate_numeric_domains_and_cross_field_consistency.py`
19. `phase3_19_write_phase3_process_log.py`

---

## Step 01 — Validate raw dataset structure

### Purpose

Independently confirm that both Phase 2 raw CSV files retained the expected structure before any cleaning or standardisation.

### Results

Turnover dataset:

- Rows: 300
- Columns: 14
- Valid 2023 ranks: 300
- Unique 2023 ranks: 300
- Missing ranks: 0
- Duplicate ranks: 0
- Completely blank rows: 0

Blank-field counts:

- `rank_2021`: 32
- `employees_2023`: 146
- `employee_reference_date`: 146
- `employee_measure_type`: 146
- `employee_data_source`: 146

All other core turnover fields were populated for all 300 rows.

GDP-per-capita dataset:

- Rows: 300
- Columns: 10
- Valid 2023 ranks: 300
- Unique 2023 ranks: 300
- Missing ranks: 0
- Duplicate ranks: 0
- Completely blank rows: 0
- `rank_2021` blank: 63

### Decision

Structure validation passed.

Blank values were treated as observations requiring later quality assessment, not automatically as extraction errors.

---

## Step 02 — Validate employee missingness pattern

### Purpose

Determine whether the four employee-related fields were missing consistently or whether partially populated employee records existed.

Fields checked:

- `employees_2023`
- `employee_reference_date`
- `employee_measure_type`
- `employee_data_source`

### Results

- Complete employee field sets: 154
- Fully missing employee field sets: 146
- Partially populated employee field sets: 0

Each of the four employee fields was blank for exactly the same 146 organisations.

### Decision

Employee missingness is structurally consistent.

The 146 missing employee records were retained as source-data missingness and were not imputed.

---

## Step 03 — Validate populated employee values

### Purpose

Check numeric employee values, reference-date formats, employee measure types, and employee data-source categories.

### Results

Employee numbers:

- Populated: 154
- Valid numeric: 154
- Invalid numeric: 0
- Zero or negative: 0

Employee measure types:

- Headcount: 136
- FTE: 18

Employee reference dates:

- Standard `DD/MM/YY` pattern: 150
- Other patterns: 4

Non-standard values:

- Danish Crown Amba: `31/9/2023`
- Les Maîtres Laitiers: `2022-2023`
- Spółdzielnia Mleczarska Mlekovita: `2023/2024`
- Scael: `2022/2023`

Employee data-source values included:

- `Desk Research`
- `Existing list`
- `Submitted`
- `existing list`

### Decision

Employee numeric format passed.

The four reference-date anomalies and the source-capitalisation variant required direct PDF validation before any cleaning decision.

---

## Step 04 — Validate employee anomalies against source PDF

### Purpose

Determine whether the Step 03 anomalies were extraction errors or values present in the original WCM report.

### Results

The raw PDF confirmed all tested values exactly.

Royal London:

- `existing list` appears in the PDF in lowercase.

Danish Crown Amba:

- `31/9/2023` appears in the PDF.
- September 31 is not a valid calendar date.

Les Maîtres Laitiers:

- `2022-2023` appears in the PDF.

Spółdzielnia Mleczarska Mlekovita:

- `2023/2024` appears in the PDF.

Scael:

- `2022/2023` appears in the PDF.

### Decision

These are source-level values, not extraction errors.

No inferred correction was made to `31/9/2023`.

Reporting-period strings were preserved.

The lowercase `existing list` value was preserved in the raw dataset.

Phase 4 may create standardised fields or quality flags while retaining the original values.

---

## Step 05 — Profile turnover categorical values

### Purpose

Profile categorical fields and identify exact-value, case, and whitespace inconsistencies.

### Results

Region:

- Europe: 161
- Americas: 103
- Asia and Pacific: 36

Country:

- 28 raw values
- No simple case/whitespace duplicates detected.
- Both `USA` and `United States of America` occur as separate raw values.

Economic data source:

- Desk Research: 234
- NCB: 38
- ICMIF: 9
- CoopFR: 8
- JCCU: 3
- Private Database: 3
- Submitted: 3
- BCCM: 1
- CEPES: 1

Economic activity:

- Agriculture and food industries: 105
- Insurance: 96
- Wholesale and retail trade: 54
- Financial service: 29
- Utilities: 7
- Education, health and social work: 3
- Industry: 3
- Fishing: 1
- Housing: 1
- Other services: 1

Organisation type:

- Producer: 133
- Mutual: 80
- Consumer/User: 71
- Non Coop: 9
- Worker: 4
- Multistakeholder: 2
- Producer+Consumer/ User: 1

Employee data source:

- Desk Research: 138
- Existing list: 11
- Submitted: 4
- existing list: 1

### Decision

Only one direct case/whitespace variant was identified:

`Existing list` versus `existing list`.

`USA` versus `United States of America` was noted as a semantic standardisation issue for Phase 4, not changed in Phase 3.

---

## Step 06 — Compare turnover row counts with published category counts

### Purpose

Compare detailed Top 300 turnover classifications with the WCM published summary.

### Results

The report states:

- Agriculture sector: 107 organisations
- Insurance sector: 95 organisations
- Wholesale and retail trade: 54 organisations

Published organisation-type counts include:

- Producer: 134
- Mutual: 79
- Consumer/User: 71
- Non Coop: 9
- Worker: 4
- Multistakeholder: 2
- Producer+Consumer/User: 1

Detailed turnover rows initially produced:

- Agriculture and food industries: 105
- Fishing: 1
- Insurance: 96
- Producer: 133
- Mutual: 80

The report explicitly identifies fishing as part of the agriculture sector.

After including Fishing:

- Agriculture/Fishing detailed: 106
- Published Agriculture: 107
- Difference: -1

Insurance:

- Detailed: 96
- Published: 95
- Difference: +1

Producer:

- Detailed: 133
- Published: 134
- Difference: -1

Mutual:

- Detailed: 80
- Published: 79
- Difference: +1

### Decision

A one-organisation-equivalent discrepancy exists between the detailed turnover ranking and published summary.

No organisation was reclassified because the numerical pattern alone is not sufficient evidence.

---

## Step 07 — Trace Insurance/Mutual classifications

### Purpose

Investigate whether Insurance + Mutual organisations could explain the turnover discrepancy.

### Results

There were 80 detailed rows classified as:

`Insurance + Mutual`.

The Insurance section search matched eight organisations.

However, investigation showed that the relevant Insurance table was only the sector Top 10, not a complete list of all Insurance organisations in the Top 300.

The 72 unmatched organisations therefore did not provide evidence of alternate classification.

### Limitation identified

A `NOT FOUND` result against a sector Top 10 table cannot be interpreted as absence from the sector.

### Decision

Step 07 was retained as a diagnostic attempt with insufficient coverage.

No reclassification was made.

---

## Step 08 — Inspect WCM category methodology

### Purpose

Verify WCM's own category definitions before interpreting the summary discrepancy.

### Source findings

The report states that:

- organisations are classified according to primary economic activity;
- some economic activities are combined into broader sectors;
- Fishing is included in Agriculture;
- Housing is included in Other services;
- Industry and Utilities are combined;
- cross-sector turnover comparisons require caution because different indicators are used for banks, insurers, and other cooperatives.

Published summary evidence reconfirmed:

- Agriculture turnover count: 107
- Insurance turnover count: 95
- Producer turnover count: 134
- Mutual turnover count: 79

### Recalculated detailed counts using WCM definitions

- Agriculture + Fishing: 106
- Insurance: 96
- Industry + Utilities: 10
- Housing + Other services: 2

### Decision

The remaining Agriculture/Insurance discrepancy is not explained by incorrect sector grouping in the extraction.

The turnover discrepancy remained unresolved.

---

## Step 09 — Isolate classification discrepancy candidates

### Purpose

Use the complete 300-row turnover dataset to narrow potential classification explanations.

### Results

A full economic-activity × organisation-type cross-tab was created.

Important combinations included:

Agriculture/Fishing:

- Total: 106
- Producer: 97

Insurance:

- Total: 96
- Mutual: 80
- Consumer/User: 14
- Multistakeholder: 1
- Producer: 1

Name-based diagnostic candidates included:

- State Farm
- Zenkyoren
- American Agricultural

### Decision

Organisation names were used only for candidate generation.

Words such as `Agricultural` in an organisation name were not treated as proof of sector classification.

---

## Step 10 — Cross-check selected discrepancy candidates

### Purpose

Validate State Farm, Zenkyoren, and American Agricultural across the original WCM PDF.

### Results

State Farm:

- consistently classified as Insurance + Mutual.

Zenkyoren:

- consistently classified as Insurance + Producer.
- This remained true despite `Agricultural Cooperatives` appearing in its full organisation name.

American Agricultural:

- detailed Top 300 evidence classified it as Insurance + Mutual.
- No source evidence supported an alternative Agriculture classification.

### Decision

None of the three candidates could defensibly explain the turnover summary discrepancy.

No reclassification was made.

---

## Step 11 — Reconcile turnover and GDP ranking classifications

### Purpose

Compare organisations appearing in both WCM Top 300 rankings.

### Results

Using conservative organisation-name normalisation:

- Matched organisations: 253
- Turnover-only: 47
- GDP-only: 47
- Duplicate normalised keys: 0

Among the 253 matched organisations:

- Economic activity mismatches: 2
- Type mismatches: 1
- Any classification mismatch: 3

Differences:

Agrana:

- Turnover type: `Producer+Consumer/ User`
- GDP type: `Producer+Consumer/User`

Ethias:

- Turnover activity: `Insurance`
- GDP activity: `ICMIF`

Royal London:

- Turnover activity: `Insurance`
- GDP activity: `ICMIF`

### Decision

The three differences required direct source validation.

---

## Step 12 — Validate classification mismatches against PDF

### Purpose

Determine whether Step 11 differences were extraction errors.

### Results

Agrana:

- The PDF itself uses different spacing between the two rankings.
- This is a source-formatting variation.

Ethias:

- The GDP ranking places `ICMIF` in the economic-activity column.
- This is source-faithful extraction.

Royal London:

- The GDP ranking places `ICMIF` in the economic-activity column.
- `ICMIF` also appears separately in the source column.
- This is source-faithful extraction.

### Decision

No GDP extraction-column error was found.

Ethias and Royal London were retained with raw `ICMIF` activity values.

These values were flagged conceptually for Phase 4 standardisation rather than overwritten.

---

## Step 13 — Identify unmatched organisation-name variants

### Purpose

Determine how many of the 47 vs 47 unmatched organisations resulted from formatting differences rather than true ranking membership differences.

### Method

Diagnostic-only name normalisation included:

- Unicode NFKC
- lowercase
- removal of `*`
- punctuation normalisation
- whitespace normalisation

### Results

Five additional exact matches were identified:

1. JCIF
2. JCCU
3. NTUC Fairprice
4. SOK
5. Wakefern

All five had matching economic activity and organisation type.

One high-similarity candidate was also identified:

- `Kokumin Kyosai Co-op - Zenrosai`
- `Kokumin Kyosai Co-op (Zenrosai)`

Other likely short/long-name relationships included GESCO and SACMI.

### Decision

No automatic fuzzy merge was performed.

Candidate relationships required source validation.

---

## Step 14 — Validate extended organisation matches

### Purpose

Validate Kokumin Kyosai, GESCO, and SACMI using source evidence.

### Results

Kokumin Kyosai:

- Source evidence supported the two punctuation/name-style variants as the same organisation.
- Classification was consistent.

GESCO:

- Turnover ranking uses short name `Gesco`.
- GDP ranking uses a long official Italian name containing `GESCO`.
- Country, economic activity, organisation type, and source evidence were consistent.

SACMI:

- Turnover ranking uses `SACMI`.
- GDP ranking uses a long official name containing `SACMI`.
- Country, economic activity, organisation type, and source evidence were consistent.

### Reconciliation status

Effective source-supported comparable overlap increased from:

- 253 conservative matches

to:

- 261 matches after validated formatting/name variants.

No new activity/type mismatch was introduced by these additional matches.

### Decision

Name variants were documented but raw organisation names were not overwritten.

---

## Step 15 — Compare GDP row counts with published category evidence

### Purpose

Determine whether the summary-versus-detailed classification issue also occurs in the GDP-per-capita ranking.

### Detailed GDP activity counts

- Agriculture and food industries: 106
- Insurance: 84
- Wholesale and retail trade: 60
- Financial service: 30
- Education, health and social work: 8
- Industry: 4
- Other services: 3
- Utilities: 3
- ICMIF: 2

Using WCM grouping:

- Agriculture: 106
- Insurance: 84
- Wholesale/retail: 60
- Financial service: 30
- Education/health/social work: 8
- Industry/utilities: 7
- Other services: 3
- ICMIF: 2

Unexpected activity rows:

- Royal London: ICMIF
- Ethias: ICMIF

Published PDF evidence states:

- GDP Agriculture: 106
- GDP Insurance: 86
- GDP Wholesale and retail trade: 60

### Interpretation

The two source-level `ICMIF` activity rows explain the Insurance difference:

- detailed Insurance: 84
- source-level ICMIF rows: 2
- combined: 86
- published Insurance: 86

### Decision

The GDP sector discrepancy is explainable through two source-level detailed-table anomalies.

The raw `ICMIF` values were preserved.

---

## Step 16 — Validate published GDP organisation-type counts

### Purpose

Recover the complete GDP Top 300 type chart directly from PDF page 17 and compare it with the detailed GDP rows.

### Published GDP type counts

- Producer: 136
- Consumer/User: 72
- Mutual: 70
- Non Coop controlled by coop(s): 12
- Worker: 7
- Multistakeholder: 2
- Producer+Consumer/User: 1

Total: 300

### Detailed GDP row counts

The detailed GDP dataset produced exactly the same seven counts.

### Decision

GDP organisation-type classification fully reconciles with the published summary.

No type-count discrepancy remains for the GDP ranking.

---

## Step 17 — Trace remaining turnover summary discrepancy

### Purpose

Perform a final structured investigation of the unresolved turnover Agriculture/Insurance and Producer/Mutual discrepancy.

Agriculture section pages 25–28 and Insurance section pages 37–40 were searched.

### Results

Initial token matching generated several cross-sector candidates.

Insurance rows with Agriculture-section token evidence: 4.

Agriculture/Fishing rows with Insurance-section token evidence: 4.

Two Insurance + Mutual rows appeared as numerical-pattern candidates:

- American Agricultural
- Utica National Insurance

### Source-line review

American Agricultural was matched because generic Agriculture-section text repeatedly contains the word `agricultural`.

No evidence showed the organisation itself in the Agriculture section.

Utica National Insurance was matched because the common token `national` appears in unrelated Agriculture organisations.

No evidence showed Utica National Insurance itself in the Agriculture section.

### Methodological limitation

Token-based organisation searching can generate false positives when organisation names contain common terms such as:

- agricultural
- national
- operative

Therefore token presence alone cannot support reclassification.

### Decision

No specific organisation was supported as the cause of the turnover summary discrepancy.

The discrepancy remains unresolved at source level.

---

## Step 18 — Validate numeric domains and cross-field consistency

### Purpose

Perform a broad final quality check of numeric fields, rank ordering, source-page domains, and extreme values.

### Turnover numeric results

- Valid turnover values: 300
- Invalid: 0
- Zero/negative: 0
- Minimum: USD 1.49 billion
- Maximum: USD 107.42 billion
- Median: USD 4.175 billion

Turnover `rank_2021`:

- Populated: 268
- Invalid populated values: 0
- Range: 1–298

Employee values:

- Populated: 154
- Invalid numeric: 0
- Zero/negative: 0
- Minimum: 53
- Maximum: 550,611
- Median: 8,552

Turnover source pages:

- Valid: 300
- Invalid: 0
- Range: 74–116
- Rows outside expected range: 0

### GDP numeric results

- Valid GDP-per-capita ratio values: 300
- Invalid: 0
- Zero/negative: 0
- Minimum: 27,582
- Maximum: 2,899,260
- Median: 92,628.50

GDP `rank_2021`:

- Populated: 237
- Invalid populated values: 0
- Range: 1–299

GDP source pages:

- Valid: 300
- Invalid: 0
- Range: 118–154
- Rows outside expected range: 0

### Rank-order consistency

- Turnover descending-order violations: 0
- GDP-ratio descending-order violations: 0

### Decision

No broad numeric corruption, rank-order corruption, or source-page assignment problem was detected.

Extreme values were treated as review signals only and were not automatically classified as errors.

---

# Phase 3 Key Findings

## 1. Raw dataset structure is reliable

Both extracted Top 300 datasets contain exactly 300 ranked records with no duplicate or missing 2023 ranks.

No completely blank records were found.

---

## 2. Employee data is incomplete but structurally consistent

Only 154 of 300 turnover organisations have employee information.

The remaining 146 organisations are missing all four employee-related fields together.

There are no partially populated employee sets.

This missingness must be considered when evaluating workforce-related usefulness.

---

## 3. Employee metadata contains source-level quality issues

Examples include:

- invalid calendar date `31/9/2023`;
- reporting-period strings such as `2022-2023` and `2023/2024`;
- `Existing list` versus `existing list`.

These values are present in the original WCM PDF.

They are not extraction errors.

---

## 4. Organisation and category formatting varies across the report

Examples include:

- `Producer+Consumer/ User` versus `Producer+Consumer/User`;
- punctuation and spacing differences in organisation names;
- short names versus long official organisation names;
- `USA` versus `United States of America`.

Raw source values must remain distinguishable from standardised values.

---

## 5. GDP detailed-table activity contains two source-level anomalies

Royal London and Ethias contain `ICMIF` in the GDP ranking's economic-activity field.

The PDF confirms these values occur in the detailed table.

Published GDP sector totals nevertheless report 86 Insurance organisations.

The detailed rows contain:

- Insurance: 84
- ICMIF: 2

Together these reconcile to the published Insurance count of 86.

This is retained as a source-level detailed-table classification anomaly.

---

## 6. GDP organisation-type counts fully reconcile

All seven detailed GDP organisation-type counts exactly match the published WCM chart.

No GDP type-count correction is required.

---

## 7. Turnover summary-versus-detailed classification discrepancy remains unresolved

Using WCM's own sector definitions, detailed turnover rows produce:

- Agriculture/Fishing: 106
- Insurance: 96
- Producer: 133
- Mutual: 80

Published WCM summaries report:

- Agriculture: 107
- Insurance: 95
- Producer: 134
- Mutual: 79

The pattern is numerically equivalent to one organisation moving from:

`Insurance + Mutual`

to:

`Agriculture + Producer`.

However, repeated source-level investigations did not identify sufficient evidence to attribute the difference to a specific organisation.

Therefore:

- no raw organisation was reclassified;
- no inferred correction was introduced;
- the issue is retained as an unresolved source-internal summary-versus-detailed classification inconsistency.

---

## 8. Numeric and ranking integrity is strong

Across both Top 300 datasets:

- all primary ranking metrics are valid positive numeric values;
- no descending-rank order violations were detected;
- all source pages fall within the validated ranking-page ranges;
- no broad evidence of extraction corruption was detected.

---

# Problems Found

The principal Phase 3 quality issues are:

1. 146/300 turnover organisations lack employee data.
2. One source-level impossible employee reference date: `31/9/2023`.
3. Several employee reference dates use reporting-period rather than point-date formats.
4. Employee data-source capitalisation varies.
5. Country naming is not fully standardised.
6. Organisation names vary between rankings.
7. Organisation type formatting varies in at least one case.
8. GDP detailed activity contains two `ICMIF` anomalies.
9. Turnover published summary counts do not fully reconcile with detailed row classifications.
10. Employee measures mix Headcount and FTE and must not be treated as directly identical without qualification.

---

# Decisions Made

1. Preserve all raw extracted values.
2. Do not silently correct source errors.
3. Do not impute missing employee data.
4. Do not automatically merge organisation names using fuzzy matching.
5. Do not reclassify organisations based only on names.
6. Do not force the turnover detailed rows to match published summary counts.
7. Treat Royal London and Ethias GDP `ICMIF` values as source-level anomalies, not extraction errors.
8. Retain separate raw and standardised fields in Phase 4.
9. Use explicit quality flags where source anomalies require analytical treatment.
10. Preserve the distinction between Headcount and FTE.
11. Document unresolved source-level issues rather than manufacturing corrections.

---

# Phase 3 Outputs

Phase 3 primarily produced validation evidence rather than new cleaned datasets.

Primary validated inputs remain:

- `extracted_data/wcm_top300_turnover_raw.csv`
- `extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv`

Phase 3 scripts are preserved in:

- `scripts/phase3_01_...`
- through
- `scripts/phase3_19_...`

The Phase 3 audit trail is recorded in this `PROCESS_LOG.md`.

---

# Remaining Limitations

1. WCM Top 300 is not an exhaustive population of global cooperatives and mutuals.
2. WCM is not an Australian workforce dataset.
3. WCM does not provide Australian state/territory workforce location.
4. WCM does not provide occupation-level employment.
5. WCM does not provide occupation shortage status or shortage severity.
6. WCM does not provide industry × occupation employment distributions.
7. WCM does not provide workforce-demand projections required for Persona 3.
8. Employee data is available for only 154 of 300 turnover organisations.
9. Employee measures combine Headcount and FTE.
10. Employee reference periods are not completely standardised.
11. The turnover summary-versus-detailed classification discrepancy cannot be defensibly resolved from the published source.
12. GDP activity contains source-level `ICMIF` anomalies for Royal London and Ethias.
13. Organisation naming differences require controlled standardisation before cross-ranking joins.
14. WCM sector taxonomy is not directly equivalent to ABS/JSA/ANZSIC classifications.
15. Turnover is not perfectly comparable across sectors because WCM uses different financial indicators for banks, insurers, and other organisations.
16. Turnover/GDP per capita is a contextual ratio and must not be interpreted as an organisation's contribution to national GDP.

---

# Phase 4 Handoff

Phase 3 provides sufficient evidence to proceed to:

## Phase 4 — Cleaning & Standardisation

Phase 4 should:

- preserve every original raw field;
- create separate standardised fields rather than overwrite raw values;
- standardise country names where justified;
- standardise organisation-type formatting;
- standardise employee data-source capitalisation;
- classify employee reference-date formats and flag invalid dates;
- preserve Headcount/FTE distinction;
- create organisation-name matching keys for controlled cross-ranking joins;
- create explicit source-quality flags;
- handle Royal London and Ethias GDP activity anomalies transparently;
- retain the unresolved turnover summary discrepancy as a documented source limitation;
- prepare WCM fields for later mapping to Persona 3 / Australian CME analysis.

No Persona 3 strategic-question analysis should begin from WCM until Phase 4 cleaning and standardisation is completed and validated.

---

### Phase 3 final status

**COMPLETE — Data Quality Validation finished.**

The Phase 2 raw datasets were retained unchanged.

Phase 3 found no evidence of broad extraction corruption.

Identified source-level anomalies, missingness, formatting variation, cross-ranking name differences, and unresolved classification limitations have been documented for controlled treatment in Phase 4.
---

# PHASE 4 — Cleaning & Standardisation

## Purpose

Phase 4 converted the validated WCM raw extraction outputs into cleaned and
standardised datasets while preserving source traceability.

The purpose was not to remove records simply because they were incomplete,
unusual, or not immediately relevant to Persona 3. Instead, the phase:

- preserved the original extracted WCM fields;
- added separate standardised fields;
- standardised only rules that had been explicitly validated;
- retained source-level anomalies and attached quality flags where appropriate;
- avoided unsupported imputation;
- avoided automatic fuzzy organisation matching;
- created reproducible cleaned datasets for later feasibility assessment and
  integration work.

The two Phase 2 raw extraction files remained the source inputs:

- `persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv`
- `persona3/WCM/extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv`

The final cleaned outputs are:

- `persona3/WCM/cleaned_data/wcm_top300_turnover_cleaned.csv`
- `persona3/WCM/cleaned_data/wcm_top300_turnover_gdp_per_capita_cleaned.csv`


## Scripts Used

Phase 4 used the following scripts:

1. `phase4_01_define_cleaning_schema.py`
2. `phase4_02_validate_country_standardisation_rules.py`
3. `phase4_03_validate_categorical_standardisation_rules.py`
4. `phase4_04_validate_employee_reference_dates.py`
5. `phase4_04b_validate_employee_reference_dates_extended.py`
6. `phase4_05_validate_organisation_matching_rules.py`
7. `phase4_05b_trace_organisation_alias_evidence.py`
8. `phase4_05c_reconcile_organisation_matching.py`
9. `phase4_05d_validate_sok_source_evidence.py`
10. `phase4_05e_trace_sok_asterisk_definition.py`
11. `phase4_05f_finalize_organisation_matching.py`
12. `phase4_06_dry_run_cleaning_standardisation.py`
13. `phase4_07_create_cleaned_datasets.py`
14. `phase4_08_final_cleaned_dataset_qa.py`
15. `phase4_08b_diagnose_final_qa_failures.py`
16. `phase4_08c_corrected_final_cleaned_dataset_qa.py`
17. `phase4_09_write_phase4_process_log.py`


## Step 01 — Cleaning Schema Definition

The cleaning schema was defined before modifying any data.

The turnover dataset retained all 14 raw fields and added 12 cleaned or quality
fields, producing an expected final structure of 26 columns.

Added turnover fields:

- `organisation_name_standardised`
- `organisation_match_key`
- `country_standardised`
- `economic_activity_standardised`
- `type_standardised`
- `employee_reference_date_standardised`
- `employee_reference_period_raw_type`
- `employee_reference_date_quality_flag`
- `employee_measure_type_standardised`
- `employee_data_source_standardised`
- `employee_data_availability_flag`
- `source_quality_flag`

The GDP-per-capita dataset retained all 10 raw fields and added 8 fields,
producing an expected final structure of 18 columns.

Added GDP fields:

- `organisation_name_standardised`
- `organisation_match_key`
- `country_standardised`
- `economic_activity_standardised`
- `economic_activity_quality_flag`
- `type_standardised`
- `source_standardised`
- `source_quality_flag`

A core design decision was that standardised values would be stored separately
rather than overwriting source values.


## Step 02 — Country Standardisation

Country values were profiled across both raw datasets before defining any rule.

The only confirmed representation issue requiring standardisation was the
United States:

- `USA` -> `United States`
- `United States of America` -> `United States`

The turnover dataset contained 78 `USA` records and one
`United States of America` record, resulting in 79 standardised
`United States` records.

The GDP dataset contained 47 `USA` records, resulting in 47 standardised
`United States` records.

Other country labels were retained unless a specific representation issue had
been validated. For example, `UK` was not automatically expanded.


## Step 03 — Categorical Standardisation

Categorical values were inspected before applying replacements.

### Organisation type

One spacing variation was confirmed:

`Producer+Consumer/ User` -> `Producer+Consumer/User`

In the turnover dataset, Agrana contained the spacing variant and therefore
required one standardisation change.

The GDP dataset already contained Agrana as
`Producer+Consumer/User`, so no GDP type value required modification.

### Employee data source

The employee source contained a capitalization variant:

`existing list` -> `Existing list`

The raw lowercase variant occurred once. After standardisation, 12 turnover
records used the standardised `Existing list` representation.

### Economic activity

No broad remapping of WCM economic activity categories was performed.

Values such as:

- Fishing
- Housing
- Industry
- Utilities

were retained as detailed WCM source values rather than automatically collapsed
into broader categories.

Two GDP ranking records contained `ICMIF` in the raw economic activity field:

- Royal London
- Ethias

Phase 3 had established that the published GDP ranking summary reconciles its
Insurance count when these two records are interpreted as Insurance.

Therefore Phase 4 retained raw `ICMIF`, created
`economic_activity_standardised = Insurance`, and assigned the explicit flag:

`SOURCE_ICMIF_STANDARDISED_TO_INSURANCE`

This preserved both source fidelity and a usable standardised interpretation.


## Step 04 — Employee Reference Date Validation

The initial Step 04 parser was intentionally tested before transformation.

### Initial problem

The first parser only recognised `DD/MM/YYYY`.

However, the majority of WCM employee reference dates used `DD/MM/YY`.

The initial result therefore incorrectly produced:

- 0 valid point dates;
- 3 reporting periods;
- 1 invalid date;
- 146 missing dates;
- 150 unclassified values.

This was a parser limitation, not a source-data failure.

### Step 04B correction

The parser was extended to support both:

- `DD/MM/YY`
- `DD/MM/YYYY`

and reporting-period formats such as:

- `YYYY-YYYY`
- `YYYY/YYYY`

The corrected validation produced:

- 150 valid point dates;
- 3 reporting periods;
- 1 invalid source date;
- 146 missing dates;
- 0 unclassified values.

Valid point dates were converted to ISO `YYYY-MM-DD`.

Reporting periods were retained as source periods rather than being converted
into invented point dates.

The single invalid source date was:

- Organisation: `Danish Crown Amba`
- Rank: 71
- Raw date: `31/9/2023`
- Source PDF page: 82

Because 31 September is not a valid calendar date and no defensible corrected
date was available from the validated source evidence, the raw value was
retained and flagged rather than corrected or imputed.


## Step 05 — Organisation Matching Validation

Organisation matching was required because the turnover and GDP rankings did
not always use identical organisation-name representations.

The objective was not to maximise the number of matches. The objective was to
create only source-supported comparable organisation keys while avoiding
false merges.

### Initial matching

Raw exact organisation-name overlap was 252 organisations.

Basic formatting normalisation increased overlap to 257.

The formatting rules addressed only low-risk representation differences such
as:

- case;
- repeated whitespace;
- spacing around hyphens;
- spacing around slashes.

Five formatting-only matches were recovered by this basic normalisation.

No key collisions were created.

### Initial alias limitation

The first controlled-alias attempt used incomplete or guessed long-form names
for Gesco and SACMI.

Those guessed strings were not accepted as final mappings.

Instead of forcing the match, the source was investigated.


## Step 05B — Source Validation of Organisation Aliases

The WCM source evidence was traced for candidate organisation-name variants.

Three source-supported pairs were confirmed.

### Gesco

Turnover ranking:

`Gesco`

GDP ranking:

`GESCO SOCIETA' COOPERATIVA AGRICOLA IN BREVE GESCO S.C.A.`

The records shared the same country, economic activity, and organisation type.

### SACMI

Turnover ranking:

`SACMI`

GDP ranking:

`SACMI COOPERATIVA MECCANICI IMOLA SOCIETA' COOPERATIVA IN BREVE SACMI IMOLA S.C.`

The records shared the same country, economic activity, and organisation type.

### Kokumin

Turnover ranking:

`Kokumin Kyosai Co-op - Zenrosai`

GDP ranking:

`Kokumin Kyosai Co-op (Zenrosai)`

The records shared the same country, economic activity, and organisation type.

Only the source-supported exact pairs were retained for controlled aliasing.


## Step 05C — Organisation Matching Reconciliation

After applying the three source-supported aliases:

- basic overlap remained 257 before controlled aliases;
- controlled overlap increased to 260;
- additional controlled matches = 3;
- organisation-key collisions = 0.

One strong unresolved candidate remained:

Turnover:

`SOK (S- Group)`

GDP:

`SOK (S- Group)*`

Both records had:

- country: Finland;
- economic activity: Wholesale and retail trade;
- type: Consumer/User.

However, the trailing asterisk in the GDP ranking was not automatically
removed because its source meaning had not yet been established.


## Step 05D — SOK Source Evidence

SOK was investigated directly in the WCM PDF.

The report contained linked representations including:

- `SOK-yhtymä (S- Group)` on the sector pages;
- `SOK (S- Group)` in the turnover ranking;
- `SOK (S- Group)*` in the GDP-per-capita ranking.

The source evidence connected the records through the same organisation
context and values, including:

- turnover: 15.36 billion USD;
- employees: 41,413;
- GDP-per-capita ratio: 290,261.

The organisation was consistently associated with Finland,
Wholesale and retail trade, and Consumer/User.

The source evidence strongly supported the records referring to the same
organisation, but the meaning of the asterisk was investigated separately
before creating the final alias.


## Step 05E — SOK Asterisk / Footnote Investigation

A full-PDF search was performed for asterisk-containing lines, relevant
footnotes, ranking boundaries, and SOK variants.

The investigation found 13 extracted lines containing an asterisk.

The GDP ranking included the explicit footnote:

`* Variations in the rankings may be due access to financial or consolidated data.`

This demonstrated that the asterisk was used as a ranking annotation rather
than evidence that `SOK (S- Group)*` represented a different organisation.

The investigation also confirmed SOK-related source occurrences on pages
34, 35, 78, 79, 124, and 125.

A global rule to remove all asterisks was deliberately rejected.

Instead, only the exact source-supported pair:

- `SOK (S- Group)`
- `SOK (S- Group)*`

was approved as a controlled alias.

This retained source traceability and avoided changing unrelated asterisk
usage elsewhere in the report.


## Step 05F — Final Controlled Organisation Matching

The final controlled matching logic included four exact source-supported alias
groups:

1. Gesco
2. SACMI
3. Kokumin
4. SOK

All alias members occurred exactly once in their intended datasets.

Final organisation matching results:

- raw exact overlap: 252;
- basic formatting overlap: 257;
- controlled overlap: 261;
- matches added by controlled aliases: 4;
- turnover key collisions: 0;
- GDP key collisions: 0;
- turnover-only organisations: 39;
- GDP-only organisations: 39.

For all four controlled alias pairs:

- country matched;
- economic activity matched;
- organisation type matched.

The remaining 39 unmatched organisations in each dataset were not
automatically fuzzy-matched.

Step 05F result:

`FINAL ORGANISATION MATCHING: PASS`


## Step 06 — Full Cleaning Dry Run

All approved Phase 4 transformations were applied in memory before any cleaned
CSV was written.

The dry run confirmed:

- turnover rows: 300;
- GDP rows: 300;
- standardised United States counts: 79 turnover and 47 GDP;
- two GDP ICMIF records correctly standardised and flagged;
- employee COMPLETE: 154;
- employee MISSING: 146;
- employee PARTIAL: 0;
- valid point dates: 150;
- reporting periods: 3;
- invalid source dates: 1;
- missing reference dates: 146;
- controlled organisation overlap: 261;
- organisation-key collisions: 0.

No raw CSV was modified.

No cleaned CSV was written during the dry run.

No missing value was imputed.

No fuzzy organisation match was accepted.

Step 06 result:

`STEP 06 DRY-RUN RESULT: PASS`


## Step 07 — Cleaned Dataset Creation

After the dry run passed, the approved transformations were applied and two
cleaned datasets were written.

### Turnover cleaned dataset

Output:

`persona3/WCM/cleaned_data/wcm_top300_turnover_cleaned.csv`

Final structure:

- 300 rows;
- 26 columns.

### GDP-per-capita cleaned dataset

Output:

`persona3/WCM/cleaned_data/wcm_top300_turnover_gdp_per_capita_cleaned.csv`

Final structure:

- 300 rows;
- 18 columns.

Both files were reloaded from disk after writing.

Validation confirmed that all original raw columns and raw values were
preserved.

The saved-file validation also reconfirmed:

- employee COMPLETE = 154;
- employee MISSING = 146;
- employee PARTIAL = 0;
- valid point dates = 150;
- reporting periods = 3;
- invalid source dates = 1;
- controlled organisation overlap = 261;
- turnover collisions = 0;
- GDP collisions = 0;
- GDP ICMIF flags = 2.

Step 07 result:

`STEP 07 CLEANED DATASET CREATION: PASS`


## Step 08 — Initial Final Cleaned Dataset QA

A read-only final QA was performed on the saved cleaned datasets.

Most checks passed, including:

- dataset shape;
- required columns;
- rank integrity;
- required standardised-field completeness;
- employee completeness consistency;
- employee date consistency;
- ICMIF standardisation;
- organisation matching;
- collision checks;
- controlled flag domains.

Two checks failed:

- `gdp_type_changes_1`
- `danish_crown_anomaly_preserved`

The cleaned datasets were not modified in response to these failures.

Instead, Step 08B investigated whether the failures represented actual data
problems or incorrect QA expectations.


## Step 08B — Diagnosis of Final QA Failures

### GDP type-change failure

The raw data showed:

Turnover Agrana:

`Producer+Consumer/ User`

GDP Agrana:

`Producer+Consumer/User`

Therefore:

- turnover required one type-standardisation change;
- GDP required zero type-standardisation changes.

The Step 08 QA expectation of one GDP change was incorrect.

The cleaned GDP data was already correct.

### Danish Crown anomaly failure

Step 08 searched for the exact organisation name:

`Danish Crown`

The actual extracted organisation name was:

`Danish Crown Amba`

The anomaly had not disappeared from the dataset.

Direct investigation confirmed:

- rank: 71;
- organisation: Danish Crown Amba;
- raw date: `31/9/2023`;
- standardised date: missing;
- reference type: `INVALID_SOURCE_DATE`;
- quality flag: `INVALID_SOURCE_DATE_RETAINED_RAW`;
- source PDF page: 82.

Therefore the cleaned dataset had correctly preserved the source anomaly.

The failure was caused by an incorrect exact-name expectation in the QA
script, not by a cleaning error.


## Step 08C — Corrected Final Cleaned Dataset QA

The QA logic was corrected without changing either cleaned dataset.

Corrections:

- expected GDP type changes changed from 1 to 0;
- Danish Crown exact-name check changed to `Danish Crown Amba`.

The complete final QA was rerun.

Final results included:

- turnover shape: 300 x 26 — PASS;
- GDP shape: 300 x 18 — PASS;
- turnover rank 1–300 complete and unique — PASS;
- GDP rank 1–300 complete and unique — PASS;
- required standardised fields complete — PASS;
- turnover country changes = 79 — PASS;
- GDP country changes = 47 — PASS;
- turnover type changes = 1 — PASS;
- GDP type changes = 0 — PASS;
- turnover activity changes = 0 — PASS;
- GDP activity changes = 2 — PASS;
- employee COMPLETE = 154 — PASS;
- employee MISSING = 146 — PASS;
- employee PARTIAL = 0 — PASS;
- point dates = 150 — PASS;
- reporting periods = 3 — PASS;
- invalid source dates = 1 — PASS;
- missing reference dates = 146 — PASS;
- Danish Crown Amba anomaly preserved — PASS;
- Royal London and Ethias ICMIF handling — PASS;
- turnover organisation-key collisions = 0 — PASS;
- GDP organisation-key collisions = 0 — PASS;
- matched organisation keys = 261 — PASS;
- turnover-only keys = 39 — PASS;
- GDP-only keys = 39 — PASS;
- controlled flag domains contained no unexpected values — PASS.

Step 08C result:

`STEP 08C CORRECTED FINAL CLEANED DATASET QA: PASS`


## Problems Found and How They Were Resolved

### 1. Initial employee-date parser was incomplete

Problem:

The first parser recognised four-digit-year point dates but not the dominant
two-digit-year format.

Resolution:

The parser was extended and rerun. The corrected parser classified all 300
records without unclassified values.

### 2. Initial organisation aliases were incomplete or guessed

Problem:

Early Gesco and SACMI long-form alias strings were not supported by the actual
extracted names.

Resolution:

The WCM source was traced directly and only exact source-supported aliases were
accepted.

### 3. SOK contained a trailing asterisk in one ranking

Problem:

Automatically stripping `*` could have created an unsupported generic cleaning
rule.

Resolution:

The report's asterisk usage and footnote were investigated. The exact SOK pair
was accepted as a controlled alias, while no global asterisk-removal rule was
introduced.

### 4. Initial final-QA expectations contained two errors

Problem:

The first final QA incorrectly expected one GDP type change and searched for
`Danish Crown` rather than the actual source name `Danish Crown Amba`.

Resolution:

The failures were investigated against raw and cleaned data before making any
changes. Both were confirmed to be QA-rule errors rather than dataset errors.
The QA was corrected and rerun successfully.


## Key Cleaning Decisions

1. Raw extracted fields were preserved.

2. Standardised values were added in separate columns.

3. Missing employee data was not imputed because no defensible source-supported
   basis existed.

4. Extreme numeric values were not automatically removed because Phase 3 found
   no evidence that they were extraction errors.

5. Invalid source values were retained and flagged rather than silently
   corrected.

6. Reporting periods were not converted into invented point dates.

7. Headcount and FTE remained distinct source concepts.

8. WCM detailed economic-activity values were not broadly collapsed merely to
   reproduce published summary categories.

9. Royal London and Ethias retained raw `ICMIF`, while a separate standardised
   Insurance value and explicit quality flag were added.

10. Organisation matching used low-risk formatting normalisation plus four
    source-supported controlled aliases.

11. Fuzzy similarity was used only as investigation support and never as an
    automatic merge rule.

12. The unresolved Phase 3 turnover summary-versus-detailed classification
    discrepancy remained a documented source-level limitation and was not
    artificially forced into reconciliation.


## Final Outputs

### Cleaned turnover ranking

`persona3/WCM/cleaned_data/wcm_top300_turnover_cleaned.csv`

- 300 rows
- 26 columns

### Cleaned turnover/GDP-per-capita ranking

`persona3/WCM/cleaned_data/wcm_top300_turnover_gdp_per_capita_cleaned.csv`

- 300 rows
- 18 columns


## Remaining Limitations

The cleaned WCM datasets improve consistency and traceability but do not remove
the underlying limitations of the source.

Important remaining limitations include:

- WCM Top 300 is not an exhaustive census of the global cooperative and mutual
  economy.
- WCM economic-activity taxonomy is not directly equivalent to ABS, ANZSIC,
  JSA, or ANZSCO classifications.
- Turnover is not fully comparable across all sectors because the report uses
  sector-specific financial concepts.
- Employee data is available for only 154 of the 300 turnover-ranking records.
- Employee measures include both Headcount and FTE and must not be treated as
  identical without consideration.
- One employee reference date remains an invalid source value
  (`31/9/2023`) and is intentionally retained and flagged.
- Three employee reference values are reporting periods rather than point
  dates.
- The turnover ranking contains an unresolved source-level discrepancy between
  detailed classification counts and published summary counts.
- Only 261 organisations are source-supported matches between the turnover and
  GDP ranking datasets; 39 records on each side remain unmatched.
- The WCM dataset does not directly provide Australian state/territory,
  occupation codes, occupation shortages, shortage severity, workforce-demand
  projections, or shortage drivers required to answer Persona 3 questions.

These limitations must be considered during Phase 5 feasibility assessment and
later integration with Australian CME and workforce datasets.


## Phase 4 Outcome

Phase 4 successfully produced validated cleaned WCM datasets while maintaining
source traceability.

The final cleaned datasets passed the corrected full QA.

No raw extracted value was overwritten.

No unsupported missing-value imputation was performed.

No unsupported fuzzy organisation match was accepted.

The WCM data is now structurally prepared for the next stage:

**Phase 5 — Persona 3 Feasibility Assessment.**
# Phase 5 — Persona 3 Feasibility Assessment

## Purpose

Phase 5 assessed how far the cleaned World Cooperative Monitor (WCM) data can directly support the three authoritative Persona 3 decision questions for the CME Workforce Development Adviser, Maya.

The purpose of this phase was not to answer the Persona 3 questions and not to perform the final cross-dataset workforce analysis. Instead, the phase systematically mapped each question to its required evidence, checked whether the cleaned WCM datasets contained that evidence, classified WCM availability and limitations, and identified requirements that must be supplied by NME and/or external Australian workforce datasets.

The authoritative Persona 3 questions used in this phase were:

**Q1:** Which Australian CME sectors and states face the greatest combined workforce pressure, considering occupation shortages, projected employment growth and the number and economic significance of CMEs operating in each sector?

**Q2:** Which occupations create the most widespread workforce risk across multiple CME sectors, and are these shortages primarily associated with training, suitability or employee-retention gaps?

**Q3:** Where should BCCM prioritise cross-CME workforce initiatives, based on shortage severity, geographic overlap, projected demand and the number of potentially affected organisations?

Economic significance was treated as a Q1 requirement. It was not treated as a Q3 requirement.

---

## Inputs

The principal WCM inputs were the validated cleaned datasets produced in Phase 4:

- `cleaned_data/wcm_top300_turnover_cleaned.csv`
- `cleaned_data/wcm_top300_turnover_gdp_per_capita_cleaned.csv`

Phase 5 also relied on the source-validation, extraction, data-quality and standardisation decisions established in Phases 1–4.

No external workforce dataset was inserted into the WCM feasibility outputs during this phase.

---

## Scripts Used

1. `scripts/phase5_01_inventory_persona3_data_requirements.py`
2. `scripts/phase5_02_assess_q1_feasibility.py`
3. `scripts/phase5_03_assess_q2_feasibility.py`
4. `scripts/phase5_04_assess_q3_feasibility.py`
5. `scripts/phase5_05_apply_overall_feasibility_rules.py`
6. `scripts/phase5_06_create_requirement_feasibility_matrix.py`
7. `scripts/phase5_07_create_question_feasibility_summary.py`
8. `scripts/phase5_08_final_feasibility_output_qa.py`
9. `scripts/phase5_09_write_phase5_process_log.py`

---

## Step 01 — Inventory Persona 3 Data Requirements

The first step inspected the cleaned WCM schemas and actual value coverage before assigning feasibility classifications.

The cleaned turnover dataset contained 300 rows and 26 columns. The cleaned turnover/GDP-per-capita dataset contained 300 rows and 18 columns.

WCM directly contained:

- organisation identity;
- country and world-region geography;
- broad WCM economic activity/sector information;
- organisation type;
- turnover;
- turnover/GDP-per-capita ranking measure;
- employee counts and associated metadata for a subset of organisations.

Three Australian organisations were present in each ranking:

- CBH Group;
- HCF;
- Capricorn Society.

Their WCM economic activities covered:

- Agriculture and food industries;
- Insurance;
- Wholesale and retail trade.

Direct schema checks found no WCM fields for:

- Australian state or territory;
- occupation identity or occupation code;
- occupation shortage;
- shortage severity;
- projected employment growth;
- projected workforce demand;
- training gaps;
- suitability gaps;
- employee-retention gaps.

This established that WCM contains useful CME-side organisational and economic context but does not directly contain the core Australian workforce variables required by Persona 3.

---

## Step 02 — Q1 Feasibility Assessment

Q1 was assessed against six core requirements.

### Requirement-level findings

**Australian CME sector — PARTIAL**

WCM contains broad economic-activity classifications for the three Australian Top 300 organisations. However, these organisations do not represent the complete Australian CME population, and WCM economic-activity categories are not equivalent to an Australian workforce/ANZSIC classification.

**Australian state/territory — MISSING**

WCM contains country and world-region fields but no Australian state or territory field.

**Occupation shortages — MISSING**

No occupation or occupation-shortage field is available.

**Projected employment growth — MISSING**

No employment-growth projection, workforce-demand projection or equivalent forecast field is available.

**Number of CMEs operating in each sector — NOT COMPARABLE**

WCM provides organisation identities, but the global Top 300 ranking cannot be used as the population count of Australian CMEs operating in each sector.

**Economic significance of CMEs — PARTIAL**

WCM provides turnover and turnover/GDP-per-capita ranking measures for three Australian ranked organisations. This gives limited economic-scale evidence but does not represent the complete Australian CME population.

The turnover/GDP-per-capita measure was treated as a contextual ranking measure and not as national GDP contribution.

### Q1 overall WCM feasibility

**PARTIAL**

WCM directly supports some core CME-side evidence, particularly broad economic activity and limited economic-significance evidence, but it cannot construct the combined workforce-pressure analysis required by Q1 without external data.

---

## Step 03 — Q2 Feasibility Assessment

Q2 requires occupation-level workforce-risk evidence and evidence about the drivers of shortages.

Direct checks found:

- no occupation identity;
- no occupation code;
- no occupation-shortage measure;
- no cross-sector occupation-risk linkage;
- no training-gap measure;
- no suitability-gap measure;
- no employee-retention-gap measure.

WCM does contain broad economic-activity information. However, this information provides sector context rather than direct occupation-risk evidence.

Employee-related WCM fields were also inspected. Employee counts and employee metadata do not measure employee retention, attrition, employee turnover rate or shortage cause. Therefore employee counts were not used as a proxy for employee-retention gaps.

### Methodology refinement during Step 03–05

The Step 03 assessment initially described the overall Q2 contribution provisionally as `PARTIAL` because WCM contained sector context.

This provisional interpretation was reviewed in Step 05 when a consistent question-level feasibility rule was defined for Q1, Q2 and Q3.

The revised rule distinguished **CORE analytical requirements** from **CONTEXT-only information**.

Under this rule, context-only evidence cannot raise an overall question classification from `MISSING` to `PARTIAL`.

For Q2, all six core requirements were `MISSING`. The only `PARTIAL` requirement was CME sector/economic activity, which was classified as `CONTEXT`.

Therefore the final Q2 classification was revised to:

**MISSING**

This was a methodology refinement rather than a change to the underlying WCM data.

---

## Step 04 — Q3 Feasibility Assessment

Q3 was assessed using its authoritative wording:

> Where should BCCM prioritise cross-CME workforce initiatives, based on shortage severity, geographic overlap, projected demand and the number of potentially affected organisations?

Economic significance was explicitly excluded from the Q3 requirement set.

### Requirement-level findings

**Shortage severity — MISSING**

WCM contains no workforce-shortage severity measure.

**Geographic overlap — PARTIAL**

WCM contains country and world-region geography. However, it contains no Australian state/territory or equivalent Australian subnational geography required to establish meaningful geographic overlap for the Persona 3 decision.

**Projected workforce demand — MISSING**

No workforce-demand projection, employment forecast or projected-growth field is available.

**Number of potentially affected organisations — NOT COMPARABLE**

WCM contains organisation identity, including three Australian Top 300 organisations. However, the global Top 300 ranking cannot represent the Australian CME population or the number of organisations potentially affected by a workforce issue.

**Cross-CME sector context — PARTIAL / CONTEXT**

WCM contains organisation and broad economic-activity information, but it does not link organisations or sectors to workforce pressure.

### Q3 overall WCM feasibility

**PARTIAL**

The partial classification is driven by limited direct support for the geographic requirement through country-level geography. WCM still cannot perform the required prioritisation analysis alone.

---

## Step 05 — Consistent Overall Feasibility Rules

A common rule was applied to all three questions to prevent inconsistent question-level classifications.

The classifications were defined as follows.

### AVAILABLE

WCM directly supports the core requirements needed to perform the question's intended analysis.

### PARTIAL

WCM cannot perform the full analysis, but directly supports at least one core analytical requirement needed to construct the question's result.

### MISSING

WCM does not directly support the core analytical requirements needed to construct the question's result. Context-only fields do not raise the overall classification to `PARTIAL`.

### NOT COMPARABLE

A related measure exists, but its population, scope, unit or meaning prevents it from being used as the required measure.

### DEFINITION MISMATCH

A similar field exists, but its definition does not match the concept required by the question.

The same overall rule produced:

| Question | Core requirements | Core requirements with direct WCM support | Overall WCM feasibility |
| --- | ---: | ---: | --- |
| Q1 | 6 | 2 | PARTIAL |
| Q2 | 6 | 0 | MISSING |
| Q3 | 4 | 1 | PARTIAL |

These classifications describe WCM's contribution only. They are not final feasibility classifications for the complete Persona 3 project.

---

## Step 06 — Requirement-Level Feasibility Matrix

A structured requirement-level handoff file was created:

`feasibility_results/wcm_persona3_requirement_feasibility.csv`

The output contained:

- 18 rows;
- 7 columns;
- Q1: 6 requirements;
- Q2: 7 requirements, including one context requirement;
- Q3: 5 requirements, including one context requirement.

The fields record:

- question ID;
- requirement;
- CORE or CONTEXT role;
- WCM classification;
- WCM evidence;
- limitation;
- external data needed.

Pre-write and reload validation passed.

The final requirement-level classification counts were:

### Q1

- MISSING: 3
- NOT COMPARABLE: 1
- PARTIAL: 2

### Q2

- MISSING: 6
- PARTIAL: 1

The single Q2 `PARTIAL` requirement is the context-only CME sector/economic-activity field.

### Q3

- MISSING: 2
- NOT COMPARABLE: 1
- PARTIAL: 2

The Q3 output was checked to ensure that economic significance had not been incorrectly introduced as a requirement.

---

## Step 07 — Question-Level Feasibility Summary

A second structured handoff file was created:

`feasibility_results/wcm_persona3_question_feasibility_summary.csv`

This file contains one row per Persona 3 question and summarises:

- overall WCM feasibility;
- WCM's role;
- direct WCM support;
- critical WCM gaps;
- external-data priorities;
- whether WCM can answer the question alone.

The final question-level result was:

| Question | Overall WCM feasibility | Can WCM answer alone? |
| --- | --- | --- |
| Q1 | PARTIAL | NO |
| Q2 | MISSING | NO |
| Q3 | PARTIAL | NO |

The Step 07 classifications were derived from the Step 06 requirement matrix using the same Step 05 overall classification rule rather than being independently assigned.

Reload validation confirmed that the saved output preserved the expected structure and content.

---

## Step 08 — Final Feasibility Output QA

The two Phase 5 outputs were jointly validated.

The following checks passed:

- both feasibility output files existed;
- requirement matrix shape was 18 × 7;
- question summary shape was 3 × 7;
- Q1, Q2 and Q3 were all represented;
- requirement roles were restricted to CORE and CONTEXT;
- classification values were within the approved classification domain;
- no missing cells were present;
- overall classifications could be independently recalculated from the requirement matrix;
- recalculated classifications exactly matched the question summary;
- Q1 = PARTIAL;
- Q2 = MISSING;
- Q3 = PARTIAL;
- WCM-alone answerability was `NO` for all three questions;
- Q2's only `PARTIAL` requirement was confirmed to be context-only;
- economic significance was not incorrectly treated as a Q3 requirement;
- the authoritative Q3 requirement set was preserved;
- employee counts were not treated as employee-retention evidence;
- requirement-level external-data needs were populated;
- question-level external-data priorities were populated.

Final Phase 5 feasibility-output QA result:

**PASS**

---

## Key Results

The final WCM-only question-level feasibility classifications are:

- **Q1 — PARTIAL**
- **Q2 — MISSING**
- **Q3 — PARTIAL**

WCM alone cannot answer any of the three Persona 3 questions.

Its main value for Persona 3 is limited CME-side/contextual evidence, including:

- organisation identity;
- broad economic activity;
- country/world-region geography;
- turnover and economic-scale context;
- selected Australian Top 300 organisation examples.

Its principal workforce-data gaps include:

- Australian state/territory geography;
- occupation identity/codes;
- occupation shortages;
- shortage severity;
- occupation-to-sector linkage;
- projected employment growth/workforce demand;
- training-gap evidence;
- suitability-gap evidence;
- employee-retention-gap evidence;
- representative counts of Australian CMEs by sector/location;
- linkage between workforce pressures and potentially affected Australian CME organisations.

---

## Problems Found and Methodological Issues

### 1. Q2 provisional overall classification required refinement

Step 03 initially treated broad sector information as sufficient for a provisional `PARTIAL` Q2 contribution.

Step 05 showed that this would mix contextual information with core analytical support.

A CORE-versus-CONTEXT distinction was therefore introduced and applied consistently across all questions.

Under the final rule, Q2 became `MISSING` because none of its six core requirements are directly supported by WCM.

### 2. Q3 requirement definition required explicit protection

The authoritative Persona 3 wording places economic significance in Q1, not Q3.

Phase 5 therefore explicitly protected Q3 from accidental inclusion of economic significance. This was checked again during output creation and final QA.

### 3. Organisation counts exist but are not population counts

WCM contains organisation identities, but the Top 300 is a global ranking rather than a complete Australian CME register.

Therefore WCM organisation counts were classified as `NOT COMPARABLE` where the Persona 3 question requires the number of Australian CMEs or potentially affected organisations.

### 4. Employee counts are not retention evidence

WCM employee counts describe organisation employment scale for a subset of organisations. They do not provide retention, attrition, employee turnover or shortage-driver evidence.

No retention inference was made from employee counts.

### 5. Country geography is insufficient for Australian subnational analysis

WCM country information provides limited geographic evidence, but it cannot establish Australian state/territory overlap.

This limitation is especially important for Q1 and Q3.

---

## Decisions Made

1. Use the authoritative Persona 3 Q1, Q2 and Q3 wording as the basis for feasibility assessment.

2. Keep economic significance as a Q1 requirement and exclude it from Q3.

3. Distinguish CORE analytical requirements from CONTEXT-only information.

4. Do not allow context-only information to raise a question from `MISSING` to `PARTIAL`.

5. Treat global Top 300 organisation counts as `NOT COMPARABLE` with Australian CME population counts.

6. Treat WCM broad economic activity as useful sector context but not as a substitute for occupation-level workforce data.

7. Do not interpret employee counts as retention evidence.

8. Do not infer Australian state/territory from country-level WCM geography.

9. Do not insert or assume external NME/JSA/ABS/workforce values during the WCM-only feasibility phase.

10. Preserve requirement-level and question-level feasibility as separate outputs so that detailed evidence and management-level summary can both be handed to the team.

---

## Outputs

Phase 5 produced:

- `feasibility_results/wcm_persona3_requirement_feasibility.csv`
- `feasibility_results/wcm_persona3_question_feasibility_summary.csv`

The requirement-level output contains the detailed evidence, limitation and external-data need for each Persona 3 requirement.

The question-level output provides the final WCM contribution summary for Q1, Q2 and Q3.

---

## Remaining Limitations and External Data Handoff

Phase 5 confirms that WCM is not a standalone dataset for Persona 3 workforce analysis.

The following evidence must be obtained from NME and/or appropriate Australian workforce datasets before the final Persona 3 analysis can be constructed:

- Australian CME population and sector distribution;
- Australian CME state/territory distribution;
- representative organisation counts by sector and/or location;
- Australian occupation names/codes;
- occupation-to-industry or occupation-to-sector linkage;
- current occupation shortage status and/or severity;
- projected employment growth or workforce demand;
- cross-sector occurrence of occupation shortages;
- training-related shortage drivers;
- suitability-related shortage drivers;
- employee-retention-related shortage drivers;
- linkage between workforce pressure, geography and affected CME sectors/organisations.

The exact coverage of these requirements by NME, JSA, ABS or other external sources must be validated separately. Phase 5 does not assume that any named external source contains a required field until that source is inspected.

---

## Phase 5 Conclusion

The WCM data package is suitable as a limited supporting source for Persona 3 but not as the primary workforce dataset.

The validated WCM contribution is:

- Q1: **PARTIAL**
- Q2: **MISSING**
- Q3: **PARTIAL**

WCM alone answers none of the three questions.

The WCM source has now been:

1. structurally inspected;
2. extraction-validated;
3. fully extracted for the selected ranking datasets;
4. data-quality validated;
5. cleaned and standardised without overwriting raw values;
6. assessed against the authoritative Persona 3 data requirements;
7. converted into structured feasibility handoff outputs;
8. subjected to final cross-output QA.

Phase 5 analytical and feasibility-output work is complete. The remaining Phase 5 closure actions are process-log verification and Git review/commit/push.


---

# PHASE 6 — TEAM ANALYSIS HANDOFF PACKAGE

## Purpose

Phase 6 converted the validated WCM cleaned datasets and Persona 3 feasibility findings into a compact, teammate-ready analysis package.

The objective was to allow downstream analysts to use the WCM evidence without rerunning the PDF extraction, reconciliation, cleaning and standardisation workflow completed in Phases 1–5.

This phase did not create new workforce evidence and did not attempt to make WCM answer requirements that were classified as missing or only partially supported in Phase 5.

The final package contains:

- `analysis_package/data/wcm_persona3_analysis_master.csv`
- `analysis_package/WCM_Team_Analysis_Handoff_Log.md`

The detailed cleaned datasets remain the source-specific provenance layer.

---

## Step 01 — Validate Master Join Design

Script:

`phase6_01_validate_master_join_design.py`

The two cleaned WCM datasets were evaluated before any analysis master was created.

Validated inputs:

- turnover cleaned dataset: 300 organisations
- turnover/GDP-per-capita cleaned dataset: 300 organisations
- blank organisation match keys: 0
- duplicate organisation match keys: 0

Validated overlap:

- matched in both rankings: 261
- turnover-only: 39
- GDP-only: 39
- union: 339

Candidate join sizes were:

- inner join: 261
- left join: 300
- outer join: 339

For matched organisations, the standardised descriptive fields were checked before adopting the union design:

- country mismatches: 0
- economic-activity mismatches: 0
- organisation-type mismatches: 0

Decision:

Use a validated one-to-one OUTER JOIN on `organisation_match_key`.

The resulting analysis grain is:

**one row per source-supported organisation appearing in either WCM ranking dataset.**

Important interpretation:

The resulting 339 organisations are the union of two separate Top 300 rankings. They do not constitute a WCM Top 339 ranking.

---

## Step 02 — Validate Master Column Design

Script:

`phase6_02_validate_master_column_design.py`

The turnover cleaned dataset contained 26 columns and the GDP cleaned dataset contained 18 columns.

Fourteen fields were shared across the two source datasets.

The proposed compact analysis master separated fields into:

1. unified identity fields;
2. turnover-ranking-specific fields;
3. GDP-ranking-specific fields.

The proposed design contained 27 columns.

For matched organisations, candidate unified fields were validated:

- `country_standardised`: 0 mismatches
- `economic_activity_standardised`: 0 mismatches
- `type_standardised`: 0 mismatches

The compact master was deliberately designed not to duplicate every raw and standardised source-specific field.

The full cleaned datasets remain available for detailed provenance and source-level investigation.

Nine matched organisations had different source display-name representations across the two rankings. These included formatting differences and previously validated source-supported aliases.

No display-name rule was finalised until those differences were examined separately.

---

## Step 03 — Validate Organisation Display-Name Rule

Script:

`phase6_03_validate_organisation_display_name_rule.py`

The proposed display-name rule was:

1. use the turnover `organisation_name_standardised` when available;
2. otherwise, for GDP-only organisations, use the GDP `organisation_name_standardised`.

Availability:

- turnover standardised names: 300
- GDP standardised names: 300
- organisations with neither source name: 0

Among the 261 matched organisations, nine had different display-name representations between the two ranking datasets.

For all nine:

- country mismatch: 0
- economic-activity mismatch: 0
- organisation-type mismatch: 0

The technical organisation linkage continued to use the previously validated `organisation_match_key`; the display-name rule did not create or alter organisation matches.

Candidate display names:

- turnover-derived: 300
- GDP-only-derived: 39
- blank names: 0

Simple display-name collision rows: 0.

Decision:

The turnover-first display-name rule was accepted as an analyst-friendly representative label.

The detailed source-specific names remain preserved in the cleaned datasets.

No synthetic organisation names, fuzzy matching or unsupported aliases were introduced in this phase.

---

## Step 04 — Create Persona 3 Analysis Master

Script:

`phase6_04_create_analysis_master.py`

Created:

`analysis_package/data/wcm_persona3_analysis_master.csv`

The master was constructed using the validated one-to-one outer join.

Final shape:

- 339 rows
- 27 columns

Ranking membership:

- `BOTH`: 261
- `TURNOVER_ONLY`: 39
- `GDP_ONLY`: 39

The master contains six unified identity fields:

- `organisation_match_key`
- `organisation_name`
- `country_standardised`
- `economic_activity_standardised`
- `type_standardised`
- `ranking_membership`

It also retains ranking-specific turnover, employee, GDP-ratio, source-quality and PDF-page fields.

Pre-write and read-back checks confirmed:

- unique organisation keys
- no blank representative organisation names
- correct ranking-membership counts
- 300 turnover-ranking records
- 300 GDP-ranking records
- three Australian organisations

Important structural rule:

Missing ranking-specific values for organisations appearing in only one ranking are structural missingness and must not automatically be treated as data-quality errors or imputed.

---

## Step 05 — Independent Analysis Master QA

Script:

`phase6_05_validate_analysis_master.py`

The saved master CSV was independently reopened and validated rather than relying only on the creation script.

Results:

- shape: 339 × 27
- expected column schema: PASS
- duplicate organisation match keys: 0
- blank unified identity fields: 0
- display-name collision rows: 0

Ranking membership:

- BOTH: 261
- TURNOVER_ONLY: 39
- GDP_ONLY: 39

Ranking coverage:

- turnover 2023 ranks: exactly 1–300
- GDP 2023 ranks: exactly 1–300
- duplicate 2023 ranks: 0

Measure alignment:

- turnover values present: 300
- GDP-ratio values present: 300
- ranking/measure structural alignment: PASS

Employee data:

- COMPLETE: 154
- MISSING: 146

The employee value/availability relationship remained consistent.

Employee reference-date quality remained:

- `VALID_STANDARDISED_DATE`: 150
- `REPORTING_PERIOD_RETAINED_RAW`: 3
- `INVALID_SOURCE_DATE_RETAINED_RAW`: 1
- `MISSING`: 146

The known Danish Crown Amba source-level date anomaly remained preserved:

`31/9/2023`

The raw invalid date was retained and the standardised date remained missing rather than being silently corrected.

Australian organisations remained:

- Co-operative Bulk Handling (CBH Group)
- Hospital Contribution Fund (HCF)
- Capricorn Society

All three remained members of both ranking datasets.

Final result:

`MASTER DATASET QA: PASS`

---

## Step 06 — Create Team Analysis Handoff Guide

Script:

`phase6_06_create_team_analysis_handoff_guide.py`

Created:

`analysis_package/WCM_Team_Analysis_Handoff_Log.md`

The team-facing guide documents:

- package purpose;
- master dataset grain;
- ranking-membership interpretation;
- core identity fields;
- turnover-ranking fields;
- employee fields and limitations;
- turnover/GDP-per-capita fields and interpretation;
- the three Australian WCM organisations;
- Persona 3 Q1/Q2/Q3 feasibility;
- relationship to NME and future external workforce evidence;
- analytical limitations;
- provenance paths;
- recommended team use.

The authoritative Persona 3 question wording was retained.

Final WCM-only feasibility remained:

- Q1: PARTIAL
- Q2: MISSING
- Q3: PARTIAL

The guide explicitly prevents incorrect interpretation of:

- the 339-row union as a Top 339 ranking;
- the three Australian organisations as the full Australian CME population;
- turnover/GDP-per-capita as national GDP contribution;
- Headcount and FTE as automatically equivalent;
- WCM categories as automatically equivalent to ABS/ANZSIC/JSA classifications.

Read-back validation confirmed all required traceability and interpretation items.

---

## Step 07 — Final Analysis Package Cross-Validation

Primary script:

`phase6_07_validate_analysis_package.py`

The package was tested as a combined handoff product rather than validating the CSV and documentation independently.

The test checked:

- required package files;
- master readability;
- handoff readability;
- master membership counts;
- handoff/master count consistency;
- Australian organisation consistency;
- structural missingness;
- authoritative Persona 3 Q1/Q2/Q3 wording;
- Q1/Q2/Q3 WCM feasibility classifications;
- interpretation safeguards;
- provenance paths;
- NME/WCM next-stage guidance.

### Initial Step 07 Validation Failure

The first Step 07 run stopped during interpretation-safeguard validation.

The validator searched for:

`not be interpreted as a WCM “Top 339” ranking`

The handoff document actually contained:

`They must **not** be interpreted as a WCM “Top 339” ranking.`

The safeguard itself was present and correct, but Markdown bold markers around `not` prevented the exact substring test from matching.

This was treated as a validator-design issue rather than changing the validated handoff document without evidence.

---

## Step 07A — Diagnose Handoff Safeguard Text

Script:

`phase6_07a_diagnose_handoff_safeguard_text.py`

The diagnostic script was read-only.

It confirmed:

- the handoff contained the Top 339 safeguard;
- the actual line was `They must **not** be interpreted as a WCM “Top 339” ranking.`;
- the curly quotation marks were valid Unicode U+201C and U+201D;
- `Top 339` and `Top 339 ranking` were present;
- the failure was caused by Markdown `**` markers around `not`, not by missing content or quotation-mark corruption.

Decision:

Do not modify the handoff guide.

Modify the validator so semantic safeguard validation is not dependent on Markdown bold formatting.

---

## Step 07 — Corrected Validator and Final Rerun

The interpretation-safeguard block in:

`phase6_07_validate_analysis_package.py`

was updated to create a validation-only plain-text representation using:

`handoff.replace("**", "")`

The handoff document itself was not modified.

The corrected Step 07 validation then passed all sections.

Final package inventory:

- `analysis_package/data/wcm_persona3_analysis_master.csv`
- `analysis_package/WCM_Team_Analysis_Handoff_Log.md`

Final result:

`WCM ANALYSIS PACKAGE QA: PASS`

---

## Phase 6 Decisions

The following decisions were finalised:

1. Use a one-to-one outer union of the two validated WCM ranking datasets.
2. Preserve `organisation_match_key` as the technical linkage key.
3. Use a turnover-first, GDP-fallback representative organisation display name.
4. Keep source-specific cleaned datasets as the detailed provenance layer.
5. Use `ranking_membership` to distinguish BOTH, TURNOVER_ONLY and GDP_ONLY records.
6. Preserve structural missingness rather than imputing unavailable ranking-specific values.
7. Keep turnover and turnover/GDP-per-capita as distinct analytical measures.
8. Preserve incomplete and mixed employee measurement evidence without unsupported harmonisation.
9. Provide a compact analysis master rather than duplicating every cleaned-source field.
10. Provide a separate team-facing handoff guide rather than requiring teammates to read the full technical process log.
11. Preserve the Phase 5 WCM-only feasibility conclusions: Q1 PARTIAL, Q2 MISSING, Q3 PARTIAL.
12. Treat WCM as supporting evidence for Persona 3 rather than a standalone workforce dataset.

---

## Phase 6 Outputs

Created:

`analysis_package/data/wcm_persona3_analysis_master.csv`

`analysis_package/WCM_Team_Analysis_Handoff_Log.md`

Scripts used:

- `phase6_01_validate_master_join_design.py`
- `phase6_02_validate_master_column_design.py`
- `phase6_03_validate_organisation_display_name_rule.py`
- `phase6_04_create_analysis_master.py`
- `phase6_05_validate_analysis_master.py`
- `phase6_06_create_team_analysis_handoff_guide.py`
- `phase6_07_validate_analysis_package.py`
- `phase6_07a_diagnose_handoff_safeguard_text.py`

---

## Remaining Limitations

The Phase 6 handoff package does not remove the underlying WCM limitations.

WCM still does not directly provide:

- Australian state or territory location;
- occupation identity or occupation codes;
- occupation shortage status or severity;
- industry × occupation employment structure;
- projected workforce demand;
- training-gap shortage drivers;
- suitability-gap shortage drivers;
- employee-retention shortage drivers;
- a complete Australian CME population by sector/state.

Additional limitations remain:

- WCM Top 300 is not exhaustive.
- The three Australian WCM organisations are not the Australian CME population.
- WCM economic-activity categories require explicit mapping before integration with ABS/ANZSIC/JSA classifications.
- Turnover is not fully comparable across all sectors.
- Turnover/GDP-per-capita is contextual and is not national GDP contribution.
- Employee data are available for only 154 of the 300 turnover-ranking organisations.
- Employee measures mix Headcount and FTE.
- Source-level anomalies and unresolved published-summary differences remain documented rather than silently corrected.

---

## Next Analytical Stage

The WCM handoff package is ready for downstream integration.

The recommended next sequence is:

**NME master + WCM master coverage review → Persona 3 combined data-gap matrix → exact external workforce dataset requirements → external data collection → cross-source integration → Q1/Q2/Q3 analysis**

This does not require forcing NME and WCM into one giant physical CSV before their coverage and conceptual compatibility are reviewed.

WCM Phase 6 should be considered operationally complete only after this log entry is validated and the Phase 6 changes are reviewed, committed and pushed to Git.
