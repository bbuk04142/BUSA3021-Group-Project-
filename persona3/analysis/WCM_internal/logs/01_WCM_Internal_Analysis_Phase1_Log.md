# WCM Persona 3 Internal Analysis — Phase 1 Log

## Purpose
Inspect the existing validated WCM analysis Master and define a safe scope
for the Persona 3 internal analysis.

## Input
- `persona3/WCM/analysis_package/data/wcm_persona3_analysis_master.csv`
- 339 unique organisation rows across 31 country labels.
- 2023 turnover ranking: 300 unique ranks.
- 2023 turnover/GDP-per-capita ranking: 300 unique ranks.
- Ranking membership: BOTH 261; GDP_ONLY 39; TURNOVER_ONLY 39.

## Australian coverage
- Three ranked Australian organisations: Co-operative Bulk Handling
  (CBH Group), Hospital Contribution Fund (HCF), and Capricorn Society.
- All three have 2023 turnover and turnover/GDP-per-capita values.
- Only CBH Group has an employee figure: 1,200, labelled Headcount,
  with a 2023-09-30 reference date.
- Each Australian row retains source and PDF page fields for its ranking
  values. Missing HCF and Capricorn Society employee values stay missing.

## Analysis rules
- Treat each row as one organisation appearing in at least one WCM Top 300
  ranking; this is not a census of Australian CMEs.
- Keep the two ranking populations separate when describing totals,
  industry composition, or ranks. The 339 rows are their deduplicated union.
- Use 2023 as the year for the named turnover and ranking measures;
  do not infer the measure year from the 2025 report title.
- Do not sum Headcount and FTE as if they were the same measure.
  Employee coverage is incomplete and employee reference dates differ.
- Do not use turnover/GDP-per-capita as an organisation employment or
  workforce-pressure measure.
- Do not use the three Australian organisations to estimate the number
  of Australian CMEs by sector or state.
- WCM contains no occupation shortages, shortage drivers, projected
  Australian occupation demand, or state-level Australian workforce data.
  Persona 3 Q1–Q3 require other evidence for these elements.
- Compare WCM with NME later only after checking scope, definitions,
  units, periods, industry categories, and possible organisation overlap.

## Checks performed
- Inspected column completeness and example rows.
- Checked Australian rows and their available measures.
- Checked organisation-key uniqueness, ranking uniqueness, ranking
  membership, and source fields for the Australian rows.
- Earlier source-PDF validation is outside this Phase 1 structural check.

## Next phase
Examine WCM's usable Australian organisation examples and global sector
context separately. Reconcile each selected value with the existing
validated Master before creating analysis outputs.
