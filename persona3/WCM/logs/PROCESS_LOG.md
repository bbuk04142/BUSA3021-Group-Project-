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
