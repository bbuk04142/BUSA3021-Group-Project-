# Phase 6 — Q1 analysis and evidence review checkpoint

Date: 2026-10-09
Status: ANSWER_DRAFT_WITH_EVIDENCE_REVIEW.
Final interpretation, Q2/Q3 analysis and Power BI implementation remain pending.
Git commit and push for this checkpoint are pending.

## Purpose

Calculate descriptive occupation-state advertisement changes, connect them to
the selected Q1 sector links, prepare a bounded sector-state comparison and
document an evidence-based Q1 answer draft.

This checkpoint covers steps 6-01 through 6-11. It does not complete Phase 6.

## Input baseline and source lineage

The analysis began from delivery commit:
`5fa8826b959209e0856038cb6ea20c7330dee10d`.

The six delivery CSVs were checked against the committed versions, allowing
Git line-ending normalisation. Expected dimensions, unique keys and blank keys
were checked; issues were zero.

Delivery folder: `persona3/analysis/integrated/final_delivery/`.

Inputs used in this Q1 checkpoint:

- `Persona3_Q1_Sector_State_Context.csv`: 40 rows, 32 columns.
- `Persona3_Q1_Sector_Occupation_State_Detail.csv`: 480 rows, 42 columns.
- `Persona3_Q2_Occupation_State_Evidence.csv`: 312 rows, 46 columns.

The other three delivery CSVs were confirmed at step 6-01 but were not used
to calculate the Q1 outputs in this checkpoint.

Input hashes are recorded in:
`outputs/diagnostics/phase6_01_analysis_inputs.txt`.

Source lineage and column definitions remain in:

- `../final_delivery/Persona3_Source_Index.csv`
- `../final_delivery/Persona3_Data_Dictionary.csv`

These references describe the established validation scope. This checkpoint
does not independently re-audit every official-source observation.

## Official references

JSA Internet Vacancy Index workbook used in the delivery:

https://www.jobsandskills.gov.au/sites/default/files/2026-09/internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx

JSA 2025 Occupation Shortage List:

https://www.jobsandskills.gov.au/data/occupation-shortage/occupation-shortage-list

JSA broad-industry occupation profiles:

- https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/agriculture-forestry-and-fishing
- https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/financial-and-insurance-services
- https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/other-services
- https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/wholesale-trade

BCCM National Mutual Economy report reference:

https://bccm.coop/about/what-we-do/research/national-mutual-economy-report/

Classification correspondence and detailed local-source paths are retained in
the delivery Source Index. These are existing provenance references;
no new web verification was performed during this checkpoint.

## Steps performed

| Step | Work | Recorded result |
|---|---|---|
| 6-01 | Confirm six delivery inputs | Expected dimensions and keys; committed-file comparison passed; issues 0 |
| 6-02 | Profile Q1 comparison rules | Five sectors, 40 context rows and 480 detail rows; issues 0 |
| 6-03 | Calculate IVI year-on-year changes | 312 rows; 297 calculated, 8 unavailable, 7 zero baselines |
| 6-04 | Independently validate calculations | 14,352 original cells, 601 numeric calculations and 23 required blanks checked; issues 0 |
| 6-05 | Attach IVI changes to Q1 detail | 480 rows, 46 columns; unmatched keys 0; original fields retained |
| 6-06 | Prepare sector-state comparison | 40 rows, 45 columns; 32 broad-link context rows and 8 Motoring hold rows |
| 6-07 | Independently validate comparison | 1,280 context cells, 400 count fields, 40 statuses and 80 boundary checks; issues 0 |
| 6-08 | Prepare findings and visual-plan draft | Five sectors, eight S/R/mixed occupations and 64 occupation-state rows reviewed |
| 6-09 | Review changes alongside advertisement levels | 64 rows, 960 source fields checked after index-lookup correction; issues 0 |
| 6-10 | Prepare Q1 answer draft | Eight Truck Driver state rows and two small-baseline examples presented |
| 6-11 | Review claim evidence | Eight descriptive data conditions, one proposal and one evidence limitation recorded; issues 0 |

Scripts and diagnostics are retained under `scripts/` and
`outputs/diagnostics/`, respectively.

## Calculation specification

Full specification:
`phase6_03_ivi_calculation_specification.md` in this logs folder.

- Baseline: August 2025 IVI three-month moving average.
- Comparison: August 2026 IVI three-month moving average.
- Absolute change: comparison minus baseline.
- Growth fraction: absolute change divided by baseline, only when baseline > 0.
- A stored fraction of 0.10 represents 10%.
- NO_IVI_CODE: both calculated changes remain blank.
- Zero baseline: absolute change is retained; growth fraction remains blank.
- Stored calculation results are not rounded.
- IVI growth fractions must not be summed or simply averaged into an aggregate rate.

The seven zero-baseline rows include three zero-to-zero comparisons and four
zero-to-positive comparisons. None received a calculated growth fraction.

## Join and aggregation rules

The 312 occupation-state rows are unique observations for the selected scope.
The 480 Q1 detail rows repeat some observations across linked sectors.

- Q1 changes were joined by occupation code and state using a many-to-one join.
- No sector-wide IVI total was calculated.
- Repeated occupation-state values must not be summed across sectors.
- National OSL interpretation counts repeat across states; they are not
  independently observed state shortage counts.
- National sector NME totals and all-sector state NME totals retain their
  different grains and must not be added across repeated rows.
- Unreported Top 100 turnover remains unknown, not zero.

## Findings supported within the selected scope

Truck Drivers is the only confirmed national-S occupation shared across the
selected sector lists. It links to Agribusiness and Fisheries and Wholesaling
and Purchasing Services through broad-industry occupation lists.

Its advertisement moving average increased in six jurisdictions and decreased
in two. This is descriptive labour-market context, not a state severity ranking.

Plant Operators retains regional-shortage interpretation R.
Technical Sales Representatives retains mixed mapped ratings and HOLD status.

Motoring combines Financial and Insurance Services with Other Services.
Its five S occupations do not establish a measured Motoring CME shortage rate.

Financial Services and Health Insurance share ten selected NS occupations.
This does not rule out local CME recruitment difficulties.

## Small-baseline interpretation

Northern Territory examples:

- Plant Operators: 0.33333 to 1.66667; absolute change +1.33334;
  year-on-year change approximately +400.01%.
- Hairdressers: 3.33333 to 6.66667; absolute change +3.33334;
  year-on-year change approximately +100.00%.

Large relative changes do not necessarily represent large advertisement volumes.
No formal small-baseline threshold was assigned.
Power BI should show underlying levels and absolute change alongside percentages.

## Corrections and folder changes

The analysis folder was renamed from `phase6` to `final_analysis`
to make its purpose clearer to the team.

At the rename checkpoint:

- Four Python scripts were retained.
- Two scripts containing the old folder path were updated.
- One existing analysis CSV was verified unchanged using its hash.
- Historical diagnostic paths were retained as records of earlier executions.

The expected column count for step 6-06 was initially communicated as 46.
The actual and correct structure is 32 retained columns plus 13 added columns:
45 columns. The data did not require correction.

Step 6-09 initially failed during source-field verification because
`set_index(keys)` removed the key columns from ordinary column lookup.
The code was corrected to `set_index(keys, drop=False)` and rerun.
The corrected run verified all 960 source fields and passed with issues 0.
The successful diagnostic replaced the failed run's diagnostic output;
this log preserves the reason for the correction.

## Analysis outputs

All are under `outputs/analysis/`:

- `phase6_03_occupation_state_ivi_yoy.csv`
- `phase6_05_q1_detail_with_ivi_yoy.csv`
- `phase6_06_q1_sector_state_comparison.csv`
- `phase6_08_q1_findings_and_visual_plan.md`
- `phase6_09_ivi_change_level_review.csv`
- `phase6_10_q1_answer_draft.md`
- `phase6_11_q1_claim_evidence_review.csv`

The answer draft and visual plan remain drafts.
The claim review checks selected data conditions; it does not automatically
validate the semantic accuracy of every sentence or approve recommendations.

## Remaining limits and next work

An exact combined sector-state CME workforce-pressure ranking is not established.

Missing or unestablished evidence includes:

- Actual sector-state CME organisation counts.
- CME employer-by-occupation demand and affected organisation counts.
- CME-specific vacancy and shortage rates.
- Continuous state shortage severity.
- Intervention costs, feasibility and expected outcomes.

Next work:

1. Analyse Q2 occupation risk, drivers and projected demand using the retained
   official interpretations and classification limitations.
2. Review Q3 candidate initiatives and distinguish investigation proposals
   from interventions supported by employer-level evidence.
3. Reconcile Q1-Q3 interpretations and finalise question-level answers.
4. Implement and validate the Power BI data model, measures and visuals.

Q1 interpretation remains subject to final review.
Q2/Q3 analysis and Power BI implementation are not completed.
