# NME Internal Analysis - Phase 2 Log

## Purpose

Produce separate industry-level and state-level CME scale and economic
context for Persona 3 Q1 and Q3. This phase does not measure occupation
shortages or workforce pressure.

## Scripts run in order

1. `phase2_01_inspect_industry_context.py` - confirmed that five
   industries each have four comparable Master metrics under the same
   source, scope and FY2024-25 period.
2. `phase2_02_create_industry_context.py` - reconciled 20 Master values
   to `nme_industry_overview_2024_25.csv` and exported five rows.
3. `phase2_03_create_state_context.py` - reconciled 32 Master values
   to `nme_state_overview_2024_25.csv` and exported eight rows.
4. `phase2_04_compare_cme_context.py` - ranked each metric separately
   within its own analytical grain.

## Validated outputs

- `outputs/phase2_industry_cme_context.csv`: 5 industry rows;
  20 Master-to-source values matched.
  SHA-256: `2fb4efefe03d059104e871ad37009d4d92914790290be1c514235694b0f1eef3`
- `outputs/phase2_state_cme_context.csv`: 8 state/territory rows;
  32 Master-to-source values matched.
  SHA-256: `30c8370dc743c94c17ef785c2e45434bd49a58504c7d3ac20c1e37fc6bc87ccf`

Both outputs retain scope, period, source dataset, source row, source
page and Master record IDs. Values are in their original units:
organisations, AUD and persons.

## Findings within the reported scope

- The highest organisation count among the five reported industries
  is Agribusiness and Fisheries (207).
- The highest industry turnover is Financial Services
  (AUD 14,900,000,000).
- The highest industry assets are in Financial Services
  (AUD 204,710,000,000).
- The highest industry direct employment is in
  Financial Services (25,400 persons).
- NSW has the highest state-level organisation count
  (741), turnover (AUD 18,230,000,000),
  assets (AUD 95,490,000,000) and direct employment
  (28,700 persons).
- SA and WA each have 105
  organisations in the state overview, while their turnover differs.
  Ties in organisation count must be labelled as ties.

## Analytical boundaries and decisions

1. The five industry categories are the coverage of the industry
   overview source. Do not describe them as a complete breakdown of
   all Australian CMEs.
2. Keep industry and state outputs separate. They are different
   aggregations and must not be joined into State x Industry rows.
3. Do not combine or rank unlike metrics through an unsupported
   composite score.
4. Direct employment is workforce scale context, not evidence of
   shortage, recruitment difficulty or projected demand.
5. These results inform which CME industries and states warrant
   examination when external workforce evidence becomes available.
   They do not establish workforce-priority rankings.

## Next phase

Inspect Top 100 industry and State x Industry evidence separately,
preserving its restricted scope and the source-specific industry
classifications.
