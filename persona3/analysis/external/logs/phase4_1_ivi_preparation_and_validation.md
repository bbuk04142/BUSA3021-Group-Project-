# Phase 4-1 — Prepare and validate JSA IVI analysis input

Date: 2026-09-29

## Purpose

Prepare a traceable occupation-by-region IVI input for Persona 3 Q1–Q3. This phase extracts selected values and verifies them against the official workbook. It does not produce a CME vacancy measure, a shortage-severity score, or a final recommendation.

## Sources and output

Official source:

- Publisher: Jobs and Skills Australia (JSA).
- File: `internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx`.
- Direct URL: https://www.jobsandskills.gov.au/sites/default/files/2026-09/internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx
- Sheet: `4 digit 3 month average`.
- Local original: `raw_official_gapfill/internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx`.

Occupation selection and existing mapping fields came from the received `raw_classmate_provided/Persona3_External_Workforce_Evidence.xlsx`, sheet `Q2_Occupations`.

Prepared output: `outputs/prepared/phase4_1_ivi_occupation_state.csv`.

Each CSV row represents one classmate occupation code and one region. It contains the official IVI values for August 2025, July 2026 and August 2026; the classmate occupation title and crosswalk flags; the official IVI title; match status; and source workbook, sheet, Excel row and URL. Values are retained as reported three-month moving averages. No growth rate, shortage-severity score or CME allocation was calculated.

## Coverage and exceptions

- 39 occupations from the classmate Q2 table × 9 regions (Australia plus eight states and territories) = **351 output rows**.
- **342 rows** matched an IVI code and region and have values at all three selected dates.
- **9 rows** for occupation code `4518` have no matching IVI code. Their values remain blank; blank is not zero.
- Code `1311` matches by code across nine regions, but the IVI title `Advertising and Sales Managers` differs from the classmate title `Advertising, Public Relations and Sales Managers`. The difference remains flagged.
- The classmate's crosswalk type and confidence are carried into the CSV. In particular, code `2254` has a split-classification caveat established during Phase 2-2; an IVI code match does not resolve that shortage-rating interpretation issue.
- No matched code-region row was duplicated. No selected numeric IVI value was missing or negative.

## Independent output validation

`phase4_1_03_validate_prepared_ivi.py` reopened the prepared CSV and the official IVI workbook and compared the code, region, official title, source Excel row and three numeric values.

Its first run stopped before validation because it included multiple official rows whose occupation code is the placeholder `.` in a duplicate-code check. The script was corrected to restrict that check to the 39 selected occupation codes. The prepared CSV and official workbook were not changed as part of this correction.

Completed validation result:

- 351 CSV rows and 351 unique occupation-region keys.
- 342 rows matched official IVI rows.
- **1,026 numeric values compared directly with official workbook cells; zero issues.**
- Nine code `4518` rows were confirmed as unmatched with blank values and no claimed source row.

This result verifies the prepared values and the checked row links. It does not independently validate the classmate's choice of all 39 occupations or every occupation-to-CME-sector mapping.

## Aggregation and comparison rules

- For each of the 38 matched occupations, the official Australia value matched the sum of the eight state and territory values at each of the three selected dates within 0.0001: **114 comparisons, zero differences beyond tolerance**.
- Use `AUST` for a national figure, or use the eight regional rows for geographic comparisons. Do not add the national row to the regional rows.
- Seven occupation-region rows have an August 2025 baseline of zero: `1212` NT and ACT; `1213` ACT; `1214` ACT; `1333` TAS and NT; and `8415` NT. Do not calculate an August 2025-to-August 2026 percentage change with these zero baselines.
- No percentage changes were added to the prepared CSV in this phase.

## Interpretation boundaries

The official workbook describes four-digit IVI data as online advertisements shown as three-month moving averages. It warns about occupation-coding error, differences in occupations' propensity to advertise online, possible suppression, month-to-month fluctuations, and the absence of trend or seasonal adjustment.

Accordingly:

- IVI is contextual evidence of online advertising activity by occupation and region, not CME-specific vacancies.
- An advertisement count is not a count of employers or affected CME organisations.
- A higher IVI value alone does not establish a more severe occupation shortage.
- Compare periods and locations with the official definitions and classification caveats visible.

## Next step

Use the validated CSV as a controlled input when building Q1–Q3 analysis tables. Validate each join against the classmate occupation records and preserve the `4518`, `1311` and `2254` exceptions. Keep workforce-wide IVI and ABS measures separate from NME's CME organisation measures unless the relationship is explicitly supported.
