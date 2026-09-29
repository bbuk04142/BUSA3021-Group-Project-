# Phase 4-5 — Q3 candidate and state analysis inputs

Date: 2026-09-29

## Purpose

Check the classmate's Q3 candidate selection and organisation-count context, then attach the previously validated JSA Internet Vacancy Index (IVI) occupation-by-state data to the Q3 state rows. This phase prepares analysis inputs. It does not establish a final BCCM investment ranking or count affected CME organisations.

## Input files

- `raw_classmate_provided/Persona3_External_Workforce_Evidence.xlsx`, sheets `Q2_Occupations` and `Q3_Initiatives`.
- `raw_classmate_provided/Persona3_Workforce_Gap_Closing_Dataset.xlsx`, sheet `Q3 Candidate State`.
- `../NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv`, previously validated internal analysis master.
- `outputs/prepared/phase4_1_ivi_occupation_state.csv`, extracted and validated against the official JSA August 2026 IVI workbook in Phase 4-1.
- `outputs/prepared/phase4_2_q2_occupation_state_ivi.csv`, validated Q2 occupation-by-state join.

The classmate workbooks were read without modification.

## Official source references

- BCCM National Mutual Economy report and associated internal NME analysis: https://bccm.coop/about/what-we-do/research/national-mutual-economy-report/
- Jobs and Skills Australia, Internet Vacancy Index official August 2026 occupation-by-state workbook: https://www.jobsandskills.gov.au/sites/default/files/2026-09/internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx
- Jobs and Skills Australia, occupation shortage list: https://www.jobsandskills.gov.au/data/occupation-shortage/occupation-shortage-list
- Jobs and Skills Australia, employment projections: https://www.jobsandskills.gov.au/data/employment-projections

These links identify the source families used by the existing inputs. This phase independently rechecked the Q3-to-NME organisation totals and the Q3-to-prepared-IVI join; Phase 4-1 and Phase 2-2 contain the separate official-source checks.

## Candidate grain and selection

- `Q3_Initiatives` has 11 unique occupation candidates.
- `Q3 Candidate State` has 88 unique occupation-by-state rows: 11 candidates across NSW, VIC, QLD, SA, WA, TAS, NT and ACT.
- All 11 Q3 occupations occur in the 39-row Q2 occupation table.
- The Q3 set equals the Q2 occupations linked to at least two CME sectors: Truck Drivers plus ten occupations linked to Financial Services, Health Insurance and Motoring Services.
- Truck Drivers (ANZSCO v1.3 code 7331) is the only Q3 candidate marked nationally in shortage and is labelled `A - investigate shared initiative`; its eight state rows have the same tier.
- The other ten candidates are labelled `C - monitor`, producing 80 state rows. They are not nationally in shortage in the classmate Q2 table.
- Seven other Q2 occupations marked nationally in shortage were excluded from this cross-sector candidate list because each was linked to one CME sector. This does not establish that these occupations are unimportant for sector-specific action.
- Seven compared Q2-to-Q3 fields per included candidate showed no mismatches.
- The three-sector links for the ten C candidates reuse broad Financial and Insurance Services occupation data. Their presence in three CME sectors is a proxy, not evidence of occupation demand at individual CME establishments.

## Organisation-count trace

- Truck Drivers: 239 = 207 Agribusiness and Fisheries CME organisations (`NME-0002`) + 32 Wholesaling and Purchasing Services organisations (`NME-0028`).
- Each of the other ten Q3 occupations: 147 = 118 Financial Services (`NME-0009`) + 21 Health Insurance (`NME-0016`) + 8 Motoring Services (`NME-0023`).
- These are FY2024-25 national sector organisation totals. The same 239 or 147 is repeated in each of the eight state rows for its occupation.
- Do not add these repeated figures across states or candidates. They are sector context, not measured numbers of organisations employing the occupation or affected by its shortage.
- State_All_CME_Organisations covers all CME sectors in a state, not the candidate sectors specifically. Reported Top 100 sector-state turnover covers only reported Top 100 organisations; a missing value does not mean zero.

## IVI join and prepared output

- Q3 occupation-state keys are unique: 88 of 88.
- All 88 Q3 keys match one prepared IVI state row and one prepared Q2 state row.
- Six comparable Q3/Q2 state-level fields had zero mismatches.
- Output: `outputs/prepared/phase4_5_q3_candidate_state_ivi.csv`.
- The output retains 24 original Q3 fields and appends ten source IVI fields plus an interpretation boundary: 88 rows and 35 columns.
- All 88 Q3 rows have an available August 2026 IVI value. The prepared file also keeps August 2025 and July 2026 IVI values and original source-file, sheet, Excel-row and URL fields.
- The CSV retains the Q3 `A` and `C` labels as classmate-provided provisional classifications. No new regional priority score or affected-organisation estimate was calculated.
- IVI values are three-month moving averages of online job advertisements by occupation and state across all employers. They are neither CME-specific vacancies nor a continuous measure of shortage severity. Avoid interpreting differences in advertisement counts alone as state-level shortage rankings.

## Validation and correction

- Independently compared all 2,112 original Q3 cells (24 fields x 88 rows) with the prepared CSV: zero mismatches.
- Compared 880 prepared IVI/source cells (ten fields x 88 rows) with the validated Phase 4-1 IVI input: zero mismatches.
- All 88 prepared keys are unique; all 88 IVI match statuses are `MATCHED`.
- The first validation run failed on all 88 rows because the validation script searched for the literal phrase `not a continuous shortage-severity score`, whereas the correctly generated boundary says `or a continuous shortage-severity score`. The validation condition was corrected, then rerun successfully with `ISSUES: 0`. No source data or prepared CSV values were changed for this correction.

## Decision for the next phase

Use the prepared Q3 table as a traceable input for comparing candidate occupations and states alongside Q1 and Q2 evidence. Treat Truck Drivers as a candidate for BCCM employer diagnostics and vacancy evidence collection, not an approved investment or proven count of affected organisations. Any final geographic prioritisation must state the coverage and limits of IVI, 2021 all-workforce WPP structure, national-sector NME totals, and reported Top 100 turnover.
