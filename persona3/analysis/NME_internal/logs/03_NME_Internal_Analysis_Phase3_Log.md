# NME Internal Analysis - Phase 3 Log

## Purpose

Create restricted-scope Top 100 CME context for Persona 3. These
results describe large organisations, not the full Australian CME
population or workforce shortage.

## Scripts run in order

1. `phase3_01_inspect_top100_structure.py` - identified 85 Top 100
   Master observations across nine source x metric x grain groups.
2. `phase3_02_inspect_top100_sources.py` - inspected the underlying
   industry count, industry revenue, state summary and State x Industry
   turnover source files.
3. `phase3_03_create_top100_industry_counts.py` - matched 14 detailed
   industry counts to source and exported them.
4. `phase3_04_create_top100_state_industry_turnover.py` - matched all
   28 observed State x Industry turnover values to source and exported
   them without filling missing pairs with zero.
5. `phase3_05_create_top100_state_counts.py` - matched eight state
   counts to source and exported them.

## Verified outputs

- `outputs/phase3_top100_industry_counts.csv`: 14 industries;
  count sum 100; SHA-256 `361266040cc1a4d58b6403bb55c7a529aff35189f29c9b1cdafe35214f1e888b`.
- `outputs/phase3_top100_state_counts.csv`: 8 states/territories;
  count sum 100; SHA-256 `86240bf3baa07df3571b76e9b4b926ea50ed8b9bf3a0111a887c1c9643572817`.
- `outputs/phase3_top100_state_industry_turnover.csv`: 28 unique observed
  State x Industry pairs; SHA-256 `0091e52d1fb2f75a512740b3ea7f4924e022147e5f8b35784e9536b1aac7134c`.

Each exported row retains period, scope and source references.

## Findings

- Financial Services has 39 of the Top 100 organisations and Health
  Insurance has 17 in the detailed industry count source.
- NSW has 41 of the Top 100 organisations and VIC has 20 in the state
  summary source.
- The highest observed State x Industry Top 100 turnover is
  NSW x Health Insurance:
  AUD 7,080,000,000.
- The State x Industry turnover source covers 28 observed combinations
  across six states and five broad industries. Missing combinations
  were not assigned zero.

## Decisions and interpretation boundaries

1. Use the 14-row detailed industry count source as the single
   Top 100 industry-count breakdown. Do not add the five overlapping
   counts from the NME industry overview.
2. Keep Top 100 counts separate from broader CME counts in Phase 2.
3. State x Industry turnover is an economic-context measure; it is
   not an organisation count or a workforce-pressure measure.
4. The detailed industry count source and the five-industry turnover
   source use different category structures. No unvalidated industry
   crosswalk was applied.
5. Industry gross revenue, combined revenue and State x Industry
   turnover were not merged or treated as identical measures.
6. The ACT Top 100 assets-under-management value is blank in its
   source; it must not be imputed as zero.
7. These Top 100 tables cannot identify organisations actually
   affected by an occupation shortage.

## Persona 3 use

Q1 and Q3 can use these results as supplementary context on large
CME presence and economic scale. Q2 occupation risk and shortage
drivers still require external workforce evidence.

## Next phase

Translate the validated NME findings into question-specific CME-side
evidence and specify the fields, classification mapping and external
workforce data required for integration.
