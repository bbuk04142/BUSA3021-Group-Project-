# WCM Persona 3 Internal Analysis — Phase 2 Log

## Purpose
Describe WCM's three Australian ranked organisation examples and the
coverage of global WCM economic-activity categories for Persona 3.

## Input and checks
- Analysis input: `persona3/WCM/analysis_package/data/wcm_persona3_analysis_master.csv`.
- The three Australian Master rows were reconciled with both cleaned ranking
  CSVs: 75 field comparisons passed in Phase 2 Step 02.
- Both Phase 2 outputs were compared with the existing Master again before
  this log was created. Australian values and industry counts matched.

## Outputs
- `outputs/phase2_wcm_australian_examples.csv`: three ranked Australian
  organisation examples with separate ranking measures and PDF page fields.
- `outputs/phase2_wcm_global_activity_coverage.csv`: ten WCM economic
  activities with separate union, turnover-ranking and GDP-ranking counts,
  employee-data availability, and Australian-example counts.

## Key coverage findings
- The Master is the deduplicated union of 339 organisations from two
  separate global Top 300 rankings. Each ranking contains 300 entries.
- Three Australian organisations appear in both rankings: CBH Group,
  HCF and Capricorn Society.
- Employee data are available for CBH Group only among those three.
- Across the global turnover ranking, 154 of 300 entries have employee
  values. Headcount and FTE are identified separately.

## Interpretation boundaries
- Ranked organisation counts are not total sector organisation counts.
- The three Australian entries are examples, not a census of Australian CMEs.
- Do not add the two ranking counts: organisations can appear in both.
- WCM turnover can represent different economic measures across sectors.
- Turnover/GDP-per-capita is contextual, not GDP contribution.
- Employee values were not added because coverage, measure type and
  reference dates differ.
- WCM does not establish Australian state location, occupation shortages,
  shortage causes, projections or workforce priority.

## Next phase
Assess precisely which WCM measures can support Persona 3 Q1–Q3 and
identify integration limits before preparing the final team delivery.
