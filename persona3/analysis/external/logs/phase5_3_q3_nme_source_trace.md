# Phase 5-3 — Q3 NME source trace

Date: 2026-09-29

## Purpose

Trace the NME organisation counts displayed beside Q3 occupation-by-state candidates to their source records, while preserving the distinction between national sector totals and all-sector state totals.

## Inputs and output

- Input: `outputs/prepared/phase4_5_q3_candidate_state_ivi.csv` — 88 occupation-by-state rows, 35 columns.
- NME source: `persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv` — 102 analysis records.
- Output: `outputs/prepared/phase5_3_q3_candidate_state_nme_trace.csv` — validated intermediate Phase 5 input, not the final team delivery.

## Work performed

- `phase5_3_01_profile_q3_nme_grain.py` identified the NME records corresponding to Q3 national candidate-sector totals and all-sector state totals.
- `phase5_3_02_validate_q3_nme_context.py` checked both types of organisation context across all 88 Q3 rows.
- `phase5_3_03_prepare_q3_nme_trace.py` retained the original Q3 columns and added the relevant NME Record_ID values and interpretation boundaries.
- `phase5_3_04_validate_q3_nme_trace.py` independently compared the prepared file with its Q3 input and NME master.

## Validation results

- 88 rows and 88 unique occupation-by-state keys retained.
- All 35 original columns retained; 3,080 original cells compared without changes.
- 256 national-sector Record_ID links and 88 all-sector state Record_ID links checked.
- Validation issues: 0.

Truck Drivers link to Agribusiness and Fisheries (207 national organisations; NME-0002) and Wholesaling and Purchasing Services (32; NME-0028). The sum, 239, repeats across its eight state rows.

The ten monitoring occupations link to Financial Services (118; NME-0009), Health Insurance (21; NME-0016), and Motoring Services (8; NME-0023). The sum, 147, repeats across their 80 state rows.

## Interpretation boundaries

- The repeated 239 and 147 values are sums of national organisation totals for the named CME sectors. They are not occupation-specific counts of affected organisations, and they are not counts for each state.
- Each state organisation figure includes all CME sectors in that state. It is not a candidate-sector-by-state organisation count.
- The NME master has no CME-organisation-by-occupation demand measure. Neither of these context columns establishes how many organisations employ or need a particular occupation.
- IVI figures are whole-economy online advertisements, not CME vacancies. Q3 candidate tiers remain an investigation shortlist, not measured intervention impact.
- This step adds source traceability. It does not recalculate the candidate tiers or make a final BCCM recommendation.

## Deliverable status

This CSV remains in `outputs/prepared/` as an intermediate Phase 5 input. The question-level team delivery files, evidence index and master handover log will be assembled after the remaining integration work.
