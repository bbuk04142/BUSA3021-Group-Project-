from pathlib import Path
from datetime import date

# ============================================================
# WCM PHASE 3 - STEP 19
# Write Phase 3 Data Quality Validation Process Log
#
# Purpose:
#   Append a detailed, reproducible Phase 3 record to the
#   existing WCM PROCESS_LOG.md.
#
# IMPORTANT:
#   - Existing Phase 1 and Phase 2 log content is preserved.
#   - No raw/extracted dataset is modified.
#   - The Phase 3 section is written only once.
# ============================================================

LOG_PATH = Path(
    "persona3/WCM/logs/PROCESS_LOG.md"
)

PHASE3_MARKER = (
    "## Phase 3 — Data Quality Validation"
)

phase3_log = r"""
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
"""


print("=" * 100)
print(
    "WCM PHASE 3 - STEP 19 - "
    "WRITE PHASE 3 PROCESS LOG"
)
print("=" * 100)

print(
    f"\nLog exists: {LOG_PATH.exists()}"
)

if not LOG_PATH.exists():
    raise SystemExit(
        "LOG CHECK: FAIL - PROCESS_LOG.md NOT FOUND"
    )


existing = LOG_PATH.read_text(
    encoding="utf-8"
)


print(
    f"Existing log characters: "
    f"{len(existing):,}"
)


if PHASE3_MARKER in existing:

    print(
        "\nPHASE 3 MARKER ALREADY EXISTS."
    )

    print(
        "No duplicate Phase 3 section was written."
    )

    print(
        "\nSTEP 19 RESULT: REVIEW REQUIRED"
    )

    raise SystemExit(0)


with LOG_PATH.open(
    "a",
    encoding="utf-8"
) as log_file:

    if not existing.endswith("\n"):
        log_file.write("\n")

    log_file.write(
        "\n" + phase3_log.strip() + "\n"
    )


updated = LOG_PATH.read_text(
    encoding="utf-8"
)


print(
    f"Updated log characters: "
    f"{len(updated):,}"
)

print(
    f"Characters added: "
    f"{len(updated) - len(existing):,}"
)

print(
    "\nPhase 3 marker count: "
    f"{updated.count(PHASE3_MARKER)}"
)


required_phrases = [
    "Step 01 — Validate raw dataset structure",
    "Step 02 — Validate employee missingness pattern",
    "Step 03 — Validate populated employee values",
    "Step 04 — Validate employee anomalies against source PDF",
    "Step 05 — Profile turnover categorical values",
    "Step 06 — Compare turnover row counts with published category counts",
    "Step 07 — Trace Insurance/Mutual classifications",
    "Step 08 — Inspect WCM category methodology",
    "Step 09 — Isolate classification discrepancy candidates",
    "Step 10 — Cross-check selected discrepancy candidates",
    "Step 11 — Reconcile turnover and GDP ranking classifications",
    "Step 12 — Validate classification mismatches against PDF",
    "Step 13 — Identify unmatched organisation-name variants",
    "Step 14 — Validate extended organisation matches",
    "Step 15 — Compare GDP row counts with published category evidence",
    "Step 16 — Validate published GDP organisation-type counts",
    "Step 17 — Trace remaining turnover summary discrepancy",
    "Step 18 — Validate numeric domains and cross-field consistency",
    "Phase 3 Key Findings",
    "Problems Found",
    "Decisions Made",
    "Remaining Limitations",
    "Phase 4 Handoff",
    "COMPLETE — Data Quality Validation finished.",
]


missing_phrases = [
    phrase
    for phrase in required_phrases
    if phrase not in updated
]


print("\n" + "=" * 100)
print("LOG VALIDATION")
print("=" * 100)

print(
    f"Required phrases checked: "
    f"{len(required_phrases)}"
)

print(
    f"Missing required phrases: "
    f"{len(missing_phrases)}"
)


if missing_phrases:

    print("\nMissing:")

    for phrase in missing_phrases:
        print(
            f"  - {phrase}"
        )

    print(
        "\nSTEP 19 RESULT: FAIL"
    )

    raise SystemExit(1)


if updated.count(PHASE3_MARKER) != 1:

    print(
        "\nSTEP 19 RESULT: FAIL"
    )

    print(
        "Phase 3 marker count is not exactly 1."
    )

    raise SystemExit(1)


print(
    "\nSTEP 19 RESULT: PASS"
)

print(
    "Detailed Phase 3 process log "
    "was appended and validated."
)

print(
    "No raw or extracted dataset "
    "was modified."
)
