from pathlib import Path

print("=" * 88)
print("PHASE 4 - STEP 09")
print("APPEND PHASE 4 CLEANING & STANDARDISATION PROCESS LOG")
print("=" * 88)

log_path = Path("persona3/WCM/logs/PROCESS_LOG.md")

if not log_path.exists():
    raise FileNotFoundError(f"PROCESS_LOG not found: {log_path}")

existing = log_path.read_text(encoding="utf-8")

phase_marker = "# PHASE 4 — Cleaning & Standardisation"

if phase_marker in existing:
    print("\nPHASE 4 marker already exists.")
    print("No duplicate log was appended.")
    raise SystemExit(1)

phase4_log = r'''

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
'''

updated = existing.rstrip() + "\n" + phase4_log.strip() + "\n"

log_path.write_text(updated, encoding="utf-8")

verify = log_path.read_text(encoding="utf-8")

required_phrases = [
    "# PHASE 4 — Cleaning & Standardisation",
    "phase4_04_validate_employee_reference_dates.py",
    "phase4_04b_validate_employee_reference_dates_extended.py",
    "phase4_05e_trace_sok_asterisk_definition.py",
    "phase4_05f_finalize_organisation_matching.py",
    "phase4_08_final_cleaned_dataset_qa.py",
    "phase4_08b_diagnose_final_qa_failures.py",
    "phase4_08c_corrected_final_cleaned_dataset_qa.py",
    "Danish Crown Amba",
    "31/9/2023",
    "controlled overlap: 261",
    "turnover-only organisations: 39",
    "GDP-only organisations: 39",
    "No unsupported missing-value imputation was performed.",
    "Phase 5 — Persona 3 Feasibility Assessment.",
]

missing = [
    phrase for phrase in required_phrases
    if phrase not in verify
]

print("\n[1] LOG WRITE RESULT")
print(f"Existing characters: {len(existing):,}")
print(f"Updated characters:  {len(verify):,}")
print(f"Added characters:    {len(verify) - len(existing):,}")

print("\n[2] PHASE MARKER CHECK")
print(
    "Phase 4 marker count:",
    verify.count(phase_marker)
)

print("\n[3] REQUIRED CONTENT CHECK")
print(f"Required phrases: {len(required_phrases)}")
print(f"Missing phrases:  {len(missing)}")

if missing:
    for phrase in missing:
        print(f"  MISSING: {phrase}")

print("\n" + "=" * 88)

if verify.count(phase_marker) == 1 and not missing:
    print("PHASE 4 PROCESS LOG WRITE: PASS")
else:
    print("PHASE 4 PROCESS LOG WRITE: REVIEW REQUIRED")

print("=" * 88)
