# Phase 5-2 — Q1 NME source trace

Date: 2026-09-29

## Purpose

Attach verified NME Record_ID values to the prepared Q1 sector-by-state context so the team can trace CME organisation, economic and employment figures back to the existing NME analysis master.

## Inputs

- `outputs/prepared/phase4_4_q1_sector_state_context.csv`: 40 sector-by-state rows and 40 columns.
- `persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv`: 102 validated NME analysis records.
- The Q1 occupation-by-state detail remains in `outputs/prepared/phase4_4_q1_sector_occupation_state_detail.csv`. It was not flattened into the 40-row context table.

## Checks performed

- `phase5_2_01_profile_q1_evidence_grain.py` inspected the Q1 and NME record grains.
- `phase5_2_02_profile_nme_join_keys.py` checked industry names, state codes, NME metrics and direct sector-by-state keys.
- `phase5_2_03_validate_q1_nme_values.py` compared Q1 values with matching NME master records.
- `phase5_2_04_prepare_q1_nme_trace.py` added eight NME Record_ID columns and a Top 100 reporting status to the 40-row Q1 context.
- `phase5_2_05_validate_q1_nme_trace.py` independently checked the prepared file against its Q1 input and the NME master.

## Result

Output: `outputs/prepared/phase5_2_q1_sector_state_nme_trace.csv`

- 40 rows; 40 unique CME-sector-by-state keys.
- All 40 original Q1 columns retained without change: 1,600 original cells compared.
- Eight NME Record_ID columns added.
- 308 populated Record_ID and value links checked against the NME master: 160 industry-level, 120 state-level and 28 reported Top 100 sector-by-state turnover links.
- Top 100 sector-by-state turnover: 28 reported records; 12 unreported combinations remain blank.
- Validation issues: 0.

The 160 industry and 120 state comparisons include repeated source records across Q1 rows. They are comparison counts, not counts of distinct NME records. For example, the NSW all-sector organisation record is repeated across the five NSW sector rows.

## Interpretation boundaries

- NME national sector totals and NME all-sector state totals have different grains. Neither supplies a sector-by-state CME organisation count.
- Reported sector-by-state turnover covers the NME Top 100 organisations only; an unreported combination is not zero.
- The Motoring Services shortage share remains on hold because its broad-industry occupation links do not establish a measured CME shortage rate.
- JSA IVI values describe whole-economy online advertisements, not CME vacancies. This Q1 NME source-trace step does not create a combined shortage score or sector-by-state organisation estimate.
- WCM is separate organisation-level and global ranking context and was not joined to the 40-row NME sector-by-state table.

## Next step

Review which NME context can be linked to Q2 and Q3 at its actual grain, then prepare the question-level evidence outputs and their source index. Do not count national sector totals as state-level affected organisations.

## Deliverable status

This CSV is a validated intermediate Phase 5 input in `outputs/prepared/`. It is not the final Persona 3 analysis master or team delivery package. Question-level final files, the evidence index and the master handover log will be assembled after the remaining Phase 5 integration work.
