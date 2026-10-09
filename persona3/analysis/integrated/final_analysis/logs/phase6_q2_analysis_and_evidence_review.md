# Phase 6 — Q2 analysis and evidence review checkpoint

Date: 2026-10-09
Status: ANSWER_DRAFT_WITH_EVIDENCE_REVIEW.
Final interpretation and recommendations remain subject to Q3 synthesis.
Power BI implementation is pending.
Git commit and push for this checkpoint are pending.

## Purpose

Analyse selected occupations using linked-sector context, official shortage
interpretation, retained driver evidence, national advertisement change and
national employment projections.

This checkpoint covers steps 6-12 through 6-18.
It does not complete Phase 6 or approve a workforce intervention.

## Inputs and lineage

Primary delivery inputs:

- `../final_delivery/Persona3_Q2_Occupation_Summary.csv`:
  39 occupations, 42 columns.
- `../final_delivery/Persona3_Q2_Occupation_State_Evidence.csv`:
  312 occupation-state rows, 46 columns; used for national/state level reconciliation.

The delivery package was uploaded in commit `5fa8826`.
The preceding Q1 checkpoint was uploaded in commit `2ee1408`.

Original source references and definitions remain in:

- `../final_delivery/Persona3_Source_Index.csv`
- `../final_delivery/Persona3_Data_Dictionary.csv`

Input hashes are recorded in the preceding analysis-input checkpoint.
Each Q2 calculation and validation script checked that its input files were
unchanged during execution.

## Official source references

JSA IVI workbook:

https://www.jobsandskills.gov.au/sites/default/files/2026-09/internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx

JSA Occupation Shortage List:

https://www.jobsandskills.gov.au/data/occupation-shortage/occupation-shortage-list

JSA Occupation Shortage Driver Analysis:

https://www.jobsandskills.gov.au/data/occupation-shortage/occupation-shortage-driver-analysis

JSA Employment Projections:

https://www.jobsandskills.gov.au/data/employment-projections

JSA selected broad-industry occupation profiles:

- https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/agriculture-forestry-and-fishing
- https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/financial-and-insurance-services
- https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/other-services
- https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/wholesale-trade

ABS correspondence references and local source files are recorded in the delivery
Source Index. These are retained provenance references, not new web checks.

Earlier official-source validation was bounded by its documented scope.
This checkpoint does not re-audit every original driver or projection value.

## Steps and results

| Step | Work | Result |
|---|---|---|
| 6-12 | Profile Q2 risk and driver evidence | 39 occupations; 39 growth values; 38 national IVI matches; structural issues 0 |
| 6-13 | Annotate analyst review types and response directions | 39 rows, 48 columns; original 42 columns retained |
| 6-14 | Independently check decision-rule consistency | 1,638 original cells, 39 review types, 39 driver interpretations and 156 wording conditions checked; issues 0 |
| 6-15 | Calculate national IVI year-on-year change | 39 rows, 52 columns; 38 calculated and one unavailable |
| 6-16 | Independently validate calculations and national/state levels | 1,872 original cells, 76 calculation values and 76 national/state level comparisons checked; issues 0 |
| 6-17 | Write Q2 answer and visual-plan draft | One shared-shortage candidate, ten shared NS monitoring occupations and six driver-review occupations presented |
| 6-18 | Review selected claims against data | Nine descriptive conditions and one analyst proposal recorded; issues 0 |

Scripts and diagnostic results remain in `scripts/` and
`outputs/diagnostics/`.

## Official interpretation and scope

Of 39 selected occupations:

- Six: OFFICIAL_SHORTAGE_S.
- Twenty-seven: OFFICIAL_NO_SHORTAGE_NS.
- One: REGIONAL_SHORTAGE_R.
- One: MIXED_MAPPED_RATINGS_HOLD.
- Three: NO_OFFICIAL_ROW.
- One: PARTIAL_OFFICIAL_COVERAGE.

These interpretation statuses are separate from the classmate's original
Boolean shortage flags.

Linked-sector counts are:

- Twenty-eight occupations linked to one selected sector.
- One linked to two selected sectors.
- Ten linked to three selected sectors.

Broad-industry top-ten presence does not establish actual CME employment
or organisation exposure. Motoring's composite mapping remains a limitation.

## Analyst review categories

- SHARED_SHORTAGE_INVESTIGATION: 1.
- SHARED_OCCUPATION_DEMAND_MONITORING: 10.
- SHORTAGE_WITH_CME_LINK_CONFIRMATION: 5.
- REGIONAL_EMPLOYER_INVESTIGATION: 1.
- CLASSIFICATION_HOLD: 1.
- OFFICIAL_COVERAGE_REVIEW: 4.
- SELECTED_OCCUPATION_MONITORING: 17.

These categories describe the next analytical or employer-investigation action.
They are not official severity rankings.

The documented rule precedence is:

1. Preserve mixed-classification holds and incomplete official coverage.
2. Treat regional R separately.
3. Distinguish shared from single-sector-linked official S occupations.
4. Monitor shared and other selected NS occupations without claiming a shortage.

## Driver interpretation

Retained driver status is AVAILABLE for eight occupations and NOT APPLICABLE
for thirty-one.

The eight AVAILABLE labels include:

- Three Long training gap labels.
- Three Retention gap labels.
- Two Uncertain labels.

AVAILABLE therefore does not mean the cause is resolved.

Analyst interpretation separates:

- Training hypotheses requiring CME confirmation: 3.
- Retention hypotheses requiring CME confirmation: 3.
- Unresolved causes: 2.
- No applicable driver evidence: 31.

Training and retention response directions are hypotheses to assess.
They are not verified CME-specific causes or evidence that a programme will work.
Classification and coverage holds take precedence over intervention claims.

## National IVI calculation specification

Input values are the retained national AUST observations, not averages of
state growth rates.

- Baseline: August 2025 three-month advertisement moving average.
- Comparison: August 2026 three-month advertisement moving average.
- Absolute change: comparison minus baseline.
- Growth fraction: absolute change divided by baseline when baseline > 0.
- Missing official IVI code: calculated fields remain blank.
- Zero baseline: absolute change retained; growth fraction blank.
- Stored decimal calculations are not rounded.
- A fraction of 0.10 represents 10%.

Actual output: 38 calculated occupations and one unavailable occupation, 4518.
There were no national zero-baseline cases in this selected output.

## National/state reconciliation

For 38 matched occupations, baseline and latest national levels were compared
with the sum of eight jurisdiction levels: 76 comparisons.

- Maximum absolute gap: 0.00002.
- Applied level-sum tolerance: 0.0001.
- Unavailable state rows checked: 8.
- Required national/output blanks checked: 4.
- Validation issues: 0.

This is a level-consistency check. National change was not calculated by
averaging state growth rates.

## Findings and response directions

Truck Drivers is the sole selected shared national-S investigation candidate.
It links to agribusiness and wholesale through the selected broad-industry lists.

- National advertisement year-on-year change: approximately +9.18%.
- National employment projection, May 2025–May 2035: approximately +4.04%.
- Retained driver: Uncertain.

Proposed direction: prioritise a joint employer diagnostic before selecting
training, recruitment or retention interventions.

Ten shared NS occupations are long-term monitoring candidates.
Advertisement change was positive for three and negative for seven.
All ten retained employment projections are positive.

Examples:

- Management and Organisation Analysts: IVI -4.28%; projection +27.31%.
- Software and Applications Programmers: IVI -19.31%; projection +26.67%.
- Finance Managers: IVI -1.34%; projection +21.85%.

One-year advertisement change and ten-year employment growth measure different
things. Positive projections do not establish a current shortage; declining
advertisements do not establish that a shortage has been resolved.

Three training and three retention hypotheses support further investigation
where actual CME employment is confirmed.

Plant Operators retains regional R.
Technical Sales Representatives retains mixed-rating HOLD.
Missing official coverage is not treated as NS.

## Outputs

Under `outputs/analysis/`:

- `phase6_13_q2_occupation_review_actions.csv`
- `phase6_15_q2_national_evidence_comparison.csv`
- `phase6_17_q2_answer_and_visual_plan.md`
- `phase6_18_q2_claim_evidence_review.csv`

Original evidence columns were retained.
Analyst annotations are stored separately from official interpretation fields.
Recommendation status remains PROVISIONAL_FOR_Q3_SYNTHESIS.

## Validation boundary

Checks establish source preservation, arithmetic consistency, level
reconciliation and application of documented review rules.

The claim review checked nine selected descriptive conditions.
It does not automatically validate every narrative sentence, independently
approve the analyst rules, or establish intervention cost and effectiveness.

No new external search was undertaken in this Q2 checkpoint.

## Remaining work

1. Analyse Q3 candidate actions and delivery feasibility within available evidence.
2. Reconcile Q1 and Q2 findings with Q3 recommendations.
3. Finalise clear, bounded answers and priority actions.
4. Implement and verify the Power BI data model, measures and visuals.
5. Prepare the final analysis handover and team submission contribution.

Q2 is an evidence-reviewed answer draft, not a completed intervention plan.
