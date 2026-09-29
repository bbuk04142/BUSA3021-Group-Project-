# Phase 5-5 — Official Q2 shortage-rating interpretation

Date: 2026-09-30

## Purpose

Add explicit interpretation statuses to the validated Q2 occupation summary using the official 2025 JSA Unit Group Shortage List (ANZSCO 2022). Retain the classmate workbook's original Boolean field for traceability without treating all True values as equivalent official national S ratings.

## Inputs and output

- Input: `outputs/prepared/phase5_4_q2_occupation_summary.csv` — 39 occupations and 34 original columns.
- Official workbook: `raw_official_spotcheck/2025_Unit_Group_Shortage_List_4_digit_ANZSCO.xlsx`.
- Official source: https://www.jobsandskills.gov.au/data/occupation-shortage/occupation-shortage-list
- Output: `outputs/prepared/phase5_5_q2_official_rating_review.csv` — intermediate Phase 5 occupation-level input with official mapped-code ratings, official Excel row references and interpretation status.

## Work performed

- `phase5_5_01_profile_official_q2_ratings.py` inspected the official national ratings for the ANZSCO 2022 codes mapped from all 39 v1.3 occupations.
- `phase5_5_02_annotate_q2_official_ratings.py` preserved the Q2 summary and added five columns for the official rating evidence and interpretation.
- `phase5_5_03_validate_q2_official_rating_review.py` independently checked the new fields against the official workbook and the existing summary.

## Validation results

- 39 rows and 39 unique occupation codes.
- All 34 original columns retained: 1,326 original cells compared without changes.
- 44 mapped ANZSCO 2022 code links checked against the official workbook.
- Interpretation statuses: 6 OFFICIAL_SHORTAGE_S; 27 OFFICIAL_NO_SHORTAGE_NS; 1 MIXED_MAPPED_RATINGS_HOLD; 1 REGIONAL_SHORTAGE_R; 3 NO_OFFICIAL_ROW; 1 PARTIAL_OFFICIAL_COVERAGE.
- Validation issues: 0.

## Material interpretation decisions

- 2254 Technical Sales Representatives: the mapped 2022 codes have NS and S ratings. Hold a single shortage conclusion for the whole v1.3 group.
- 7211 Agricultural, Forestry and Horticultural Plant Operators: the official national rating is R for regional shortage. Do not describe it as an unrestricted S rating.
- 8419 Other Farm, Forestry and Garden Workers: one mapped code has an NS row; another mapped code has no official OSL row. Coverage is partial.
- Three occupations have no official row for any mapped code. They remain unresolved by this check.
- A confirmed official S rating applies to the mapped occupation in the wider labour market. A broad industry top-ten link does not prove a measured shortage within CME organisations.
- Official NS does not rule out a local recruitment problem for a particular CME.
- IVI online-advertisement counts remain separate from the categorical official shortage ratings.

## Deliverable status

The annotated Q2 CSV remains in `outputs/prepared/` as an intermediate analysis input. The final question-level delivery will retain the original rating evidence and these explicit use statuses alongside the separate occupation-by-state evidence.
