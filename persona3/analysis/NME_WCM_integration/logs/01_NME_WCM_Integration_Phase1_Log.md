# Persona 3 NME + WCM Integration — Phase 1 Log

## Purpose
Inspect the two completed internal-analysis Masters before combining
their evidence for Persona 3 Q1–Q3.

## Inputs
- `persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv`
  contains 102 FY2024-25 numeric observations: 34 industry, 40 state,
  and 28 observed state x industry rows.
- `persona3/analysis/WCM_internal/final_delivery/WCM_Persona3_Analysis_Master.csv`
  contains 83 observations: 13 metrics for three Australian ranked
  organisations and 70 global WCM activity-coverage counts. WCM
  ranking measures mainly refer to 2023.

## Verified boundaries
- NME industry x state rows measure Top 100 turnover only; there is
  no complete state x industry CME organisation-count table here.
- Missing NME state x industry pairs are not zero observations.
- WCM has no Australian state/territory field for the three examples.
- NME provides Australian aggregates; WCM provides selected Australian
  organisations and global ranked-organisation context.
- WCM and NME periods, units, organisation coverage and industry
  definitions differ. No cross-source arithmetic or unverified
  industry/organisation match was performed.
- Neither final Master includes occupation shortages, shortage
  drivers or projected Australian workforce demand.

## Phase 1 scripts
- `phase1_01_inspect_final_master_dimensions.py`
- `phase1_02_inspect_australian_evidence.py`
- `phase1_03_inspect_state_industry_grain.py`
- `phase1_04_write_phase_log.py`

## Next phase
Build a question-level evidence comparison that separates confirmed
NME facts, confirmed WCM examples, unresolved integration decisions,
and specific external workforce data requirements.
