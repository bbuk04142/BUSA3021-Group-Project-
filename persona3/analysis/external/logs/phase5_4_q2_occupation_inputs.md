# Phase 5-4 — Q2 occupation evidence inputs

Date: 2026-09-30

## Purpose

Prepare one row per occupation for Q2 using the validated occupation-by-state evidence, sector links and official national IVI input. Keep the eight-state evidence in its separate occupation-by-state file.

## Inputs and output

- `outputs/prepared/phase4_2_q2_occupation_state_ivi.csv`: 312 occupation-by-state rows.
- `outputs/prepared/phase4_3_sector_occupation_link_review.csv`: 60 sector-by-occupation links.
- `outputs/prepared/phase4_1_ivi_occupation_state.csv`: official IVI values prepared for occupations and regions.
- Output: `outputs/prepared/phase5_4_q2_occupation_summary.csv`: 39 occupation rows and 34 columns. This is an intermediate Phase 5 input.

## Checks performed

- `phase5_4_01_profile_q2_evidence_grain.py` checked 39 occupations, 312 state rows, 60 sector links and Q3 candidate-code coverage.
- `phase5_4_02_profile_q2_national_inputs.py` checked one national IVI row per occupation and identified classification and IVI exceptions.
- `phase5_4_03_prepare_q2_occupation_summary.py` combined state-invariant Q2 fields, sector-link provenance and national IVI values at occupation grain.
- `phase5_4_04_validate_q2_occupation_summary.py` compared the prepared file with the three inputs.

## Validation results

- 39 rows and 39 unique occupation codes.
- 624 Q2 source fields, 351 national IVI fields and 39 sector-link sets compared.
- Official IVI code matched for 38 occupations; code 4518 has no IVI row and its IVI values remain blank.
- Validation issues: 0.
- Q2 and Q3 candidate codes are structurally consistent.

## Analytical boundaries

- `National_In_Shortage` is the classmate workbook's original Boolean field. It is retained for traceability, not adopted as a uniform final shortage-severity measure.
- Code 2254 combines mapped official ANZSCO 2022 ratings NS and S. Its combined Boolean shortage flag must be held from direct occupation-wide interpretation.
- Code 7211 has official national rating R, meaning regional shortage. Do not describe it as an unrestricted national S rating.
- Code 1311 has a title difference between Q2 and IVI. Code 4518 has no IVI row.
- Other partial crosswalks remain labelled for classification review.
- Sector links are derived from broad JSA industry top-ten occupation lists. They do not measure employment or vacancies inside CME organisations.
- National IVI describes a three-month moving average of whole-economy online advertisements. It is not CME vacancy demand or an official continuous shortage-severity score.
- NME has no occupation-specific CME organisation count. No NME organisation totals were copied into this occupation-level summary.
- WCM has no occupation shortage or shortage-driver observations for Q2.

## Deliverable status and next step

The occupation-level summary and the separate 312-row state file are validated intermediate inputs. Before the team delivery, add an explicit final-use interpretation status for the mixed 2254 and regional 7211 ratings, then assemble the Q1-Q3 delivery files, source index and handover log.
