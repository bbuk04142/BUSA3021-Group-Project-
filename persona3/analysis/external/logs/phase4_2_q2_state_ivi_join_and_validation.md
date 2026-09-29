# Phase 4-2 — Join and validate Q2 occupation-state workforce evidence

Date: 2026-09-29

## Purpose

Add the prepared Jobs and Skills Australia Internet Vacancy Index (IVI) figures to the classmate's Q2 occupation-by-state evidence. Preserve the original Q2 fields, IVI source details and interpretation boundaries. This is an analysis input, not a completed Q2 answer or CME vacancy estimate.

## Inputs and provenance

- Classmate workbook: `raw_classmate_provided/Persona3_Workforce_Gap_Closing_Dataset.xlsx`, sheet `Q2 Occupation State`.
- Validated IVI input: `outputs/prepared/phase4_1_ivi_occupation_state.csv`.
- The prepared IVI input traces back to the official JSA workbook `raw_official_gapfill/internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx`, sheet `4 digit 3 month average`.
- Official IVI source: https://www.jobsandskills.gov.au/sites/default/files/2026-09/internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx
- Phase 4-1 separately checked 1,026 selected numeric IVI cells against that official workbook.

## Work performed

1. Checked the 39 Q2 occupation codes against all nine prepared IVI regions. All 351 occupation-region keys joined; the nine `4518` rows have no official IVI code.
2. Checked the Q2 occupation-state grain: 39 occupations across eight states and territories, yielding 312 rows. All 312 Q2 keys have corresponding prepared IVI keys. The Australia-wide IVI rows were excluded from the state-level join.
3. Inspected both input schemas before building the output.
4. Joined on `ANZSCO_v13_Unit_Group` and `State` = IVI `Region`, with a one-to-one join constraint.
5. Wrote `outputs/prepared/phase4_2_q2_occupation_state_ivi.csv`, retaining the 23 classmate Q2 fields and 13 IVI fields other than the duplicate region key. Added `Join_Interpretation_Note` for material exceptions.
6. Compared the completed CSV against each input, by occupation-state key and column.

## Validation results

- Q2 input: 312 rows, 39 occupation codes and eight states or territories.
- Completed output: 312 rows and 312 unique occupation-state keys.
- Key join failures: zero.
- Original Q2 columns compared: 23; value mismatches: zero.
- Prepared IVI columns compared: 13; value mismatches: zero.
- Numeric IVI cells compared in the joined output: 912; mismatches: zero.
- Official IVI code matched: 304 state rows.
- Official IVI code absent: eight state rows for code `4518`; the IVI numeric cells remain missing.
- Review notes are present for all eight state rows of each code `2254`, `7211`, `1311` and `4518`.

## Interpretation rules

- IVI reports online advertisements by occupation and state as three-month moving averages. Its four-digit occupation series are not seasonally adjusted or trended. IVI does not count CME-specific vacancies and is not an official shortage-severity measure.
- The classmate's `State_In_Shortage` field and the added IVI values remain separate measures. No shortage rating, vacancy rate, CME employment figure or priority score was calculated from their combination.
- Code `2254`: the classmate's mapped shortage indicator combines official ANZSCO 2022 codes with different ratings (`2254` NS and `2341` S). Do not attribute the shortage rating of `2341` to all Technical Sales Representatives.
- Code `7211`: the official national shortage rating is `R`, meaning regional shortage. Do not silently change this to the general `S` category.
- Code `1311`: IVI and the classmate source use different occupation titles for the matched code. Preserve both titles.
- Code `4518`: the official IVI workbook has no matching code; its eight state-level IVI values remain blank.
- Classmate occupation-industry mappings and CME-specific exposure are not established by this join. Existing mapping and coverage qualifications still apply.

## Phase decision

The Q2 occupation-state plus IVI file is ready as a validated input for the next question-level preparation step. Any later analysis must preserve the distinctions among shortage status, online advertisement activity, general-industry workforce structure and CME-specific evidence.
