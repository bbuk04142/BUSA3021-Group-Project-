# NME Internal Analysis - Phase 1 Log

## Purpose

Identify which validated NME Master observations can support Persona 3
before calculating analytical comparisons. This phase does not repeat
the completed extraction, validation or feasibility assessment.

## Scripts run

1. `01_inspect_master_for_analysis.py` - inspected Master columns and
   Metric x Record_Level x Scope x Period combinations.
2. `02_inspect_organisation_counts.py` - inspected organisation-count
   observations and their source references.
3. `03_inspect_count_source_tables.py` - inspected three underlying
   structured source tables.

## Inputs and reproducibility

- `Master`: `persona3/NME/analysis_package/NME_Persona3_Internal_Analysis_Master.csv`; SHA-256 `e0f0de1e93281e75a51681f6ed6a9c6e1448ec758924819b05b623409ef3016e`
- `Industry overview`: `persona3/NME/analysis_package/core_sources/nme_industry_overview_2024_25.csv`; SHA-256 `707d86e820b7b67549de035702918cd8d316780582813819616516d403ec32fb`
- `State overview`: `persona3/NME/analysis_package/core_sources/nme_state_overview_2024_25.csv`; SHA-256 `75a6a36456b6f9acdf2287d56ce65156e04cd771fe379988d1a6d5a243111551`
- `Top 100 industry count`: `persona3/NME/analysis_package/core_sources/nme_top100_industry_count_2024_25.csv`; SHA-256 `ec86db250a103df5921610ab16a1659a782bd65b776531112eba8f5fdc373e8f`

## Verified results

- Master: 138 observations, 17 columns, and 17 distinct
  Metric x Record_Level x Scope x Period combinations.
- Industry overview: 5 industry rows; organisation-count
  sum across these five rows: 386.
- State overview: 8 state/territory rows; organisation-count
  sum across these eight rows: 1,810.
- Separate Top 100 industry count table: 14 rows;
  organisation-count sum: 100.
- The Master contains no total-CME organisation-count observations at
  State x Industry grain. Its 28 State x Industry observations are
  Top 100 turnover values.

## Analysis decisions

1. Keep National, State, Industry and State x Industry grains separate.
2. Treat the five-industry overview as the five reported industry
   categories in that source. Do not label its sum of 386
   as the total Australian CME population.
3. Use the eight-row state overview for state-level CME organisation
   counts. Do not treat its sum of 1,810 as a denominator for
   the five-industry breakdown without further evidence of matching
   coverage.
4. Use `nme_top100_industry_count_2024_25.csv` as the single detailed
   source for Top 100 industry counts. Do not add its 14 rows to the five
   Top 100 counts repeated in the industry overview.
5. Do not infer State x Industry CME organisation counts from separate
   state and industry totals or from Top 100 turnover.
6. Do not automatically equate combined industry labels such as
   `Agribusiness and Fisheries` with detailed labels such as
   `Agribusiness` and `Fishing`.
7. Organisation count, turnover, assets and employment describe CME
   scale or context. They do not establish occupation shortages or the
   number of organisations actually affected by a shortage.

## Persona 3 relevance

- Q1: industry and state CME context can be analysed separately;
  combined workforce pressure needs external shortage and projection data.
- Q2: NME industry labels provide context for later mapping, but
  occupation risk and shortage drivers need external workforce data.
- Q3: state and industry CME scale can inform later prioritisation;
  actual affected-organisation counts cannot be claimed from NME alone.

## Next phase

Analyse CME scale and economic context within each valid grain and
scope, recording the source and interpretation of each output.
