# Q1 — Findings draft and visual plan

Status: DRAFT_FOR_INTERPRETATION_REVIEW.
This is an analysis planning document, not a final sector/state ranking.

## Evidence inputs

- `phase6_06_q1_sector_state_comparison.csv`: 40 sector-state context rows.
- `phase6_03_occupation_state_ivi_yoy.csv`: 312 unique occupation-state rows.
- Official national OSL interpretation is retained separately from team state flags.
- IVI compares August 2025 and August 2026 three-month moving averages.
- NME economic context refers to FY2024-25.

## Selected broad-industry occupation evidence

These counts describe selected occupation lists linked to broad industries.
They do not count CME employees or measure CME shortage rates.
National rating composition repeats across states and must not be added across them.

| CME sector | Selected linked occupations | National S | National R | Mixed hold | Use status |
|---|---:|---:|---:|---:|---|
| Agribusiness and Fisheries | 10 | 1 | 1 | 0 | SELECTED_BROAD_INDUSTRY_LINK_CONTEXT_ONLY |
| Financial Services | 10 | 0 | 0 | 0 | SELECTED_BROAD_INDUSTRY_LINK_CONTEXT_ONLY |
| Health Insurance | 10 | 0 | 0 | 0 | SELECTED_BROAD_INDUSTRY_LINK_CONTEXT_ONLY |
| Motoring Services | 20 | 5 | 0 | 0 | HOLD_COMPOSITE_SECTOR_AGGREGATE |
| Wholesaling and Purchasing Services | 10 | 1 | 0 | 1 | SELECTED_BROAD_INDUSTRY_LINK_CONTEXT_ONLY |

## Occupation-state advertisement change

Selection includes every occupation with official S, regional R or mixed mapped ratings.
It is not a ranking or a selection based on large growth rates.
Increasing/decreasing counts refer only to states with a calculable IVI growth fraction.
The range describes state variation in advertisements, not shortage severity.

| Code | Occupation | National interpretation | Calculable states | Increasing | Decreasing | Unchanged | State YoY range |
|---|---|---|---:|---:|---:|---:|---|
| 2254 | Technical Sales Representatives | MIXED_MAPPED_RATINGS_HOLD | 8/8 | 3 | 5 | 0 | -50.00% to 33.33% |
| 3212 | Motor Mechanics | OFFICIAL_SHORTAGE_S | 8/8 | 2 | 6 | 0 | -12.59% to 13.27% |
| 3232 | Metal Fitters and Machinists | OFFICIAL_SHORTAGE_S | 8/8 | 3 | 5 | 0 | -47.73% to 13.15% |
| 3421 | Airconditioning and Refrigeration Mechanics | OFFICIAL_SHORTAGE_S | 8/8 | 3 | 5 | 0 | -23.68% to 54.55% |
| 3911 | Hairdressers | OFFICIAL_SHORTAGE_S | 8/8 | 4 | 3 | 1 | -9.54% to 100.00% |
| 4511 | Beauty Therapists | OFFICIAL_SHORTAGE_S | 8/8 | 3 | 5 | 0 | -42.05% to 29.63% |
| 7211 | Agricultural, Forestry and Horticultural Plant Operators | REGIONAL_SHORTAGE_R | 8/8 | 6 | 1 | 1 | -33.33% to 400.01% |
| 7331 | Truck Drivers | OFFICIAL_SHORTAGE_S | 8/8 | 6 | 2 | 0 | -12.50% to 35.16% |

## Findings supported so far

- Truck Drivers is the confirmed national-S occupation appearing in both the selected
  agribusiness and wholesale industry lists. This supports investigation of a shared
  workforce issue; it does not establish actual CME employer demand.
- Agricultural, Forestry and Horticultural Plant Operators has national rating R.
  It must be described as regional shortage, separately from national S.
- Technical Sales Representatives has mixed mapped ratings. Its combined shortage
  interpretation remains on hold.
- Motoring combines Financial and Insurance Services with Other Services.
  The five national-S occupations in the combined list do not establish a Motoring
  CME shortage rate. Sector aggregate use remains on hold.
- Financial Services and Health Insurance share the same selected broad-industry list.
  Ten NS occupations in that list do not establish absence of local CME recruitment issues.
- IVI state variation adds current advertisement context. It cannot by itself identify
  the state with the most severe CME workforce shortage.

## Unanswered part of Q1

An exact combined sector-state workforce-pressure ranking is not established.
Sector-state CME organisation counts and CME occupation demand are unavailable.
Top 100 turnover is economic context for reported organisations only.
Missing Top 100 entries are not observed zero values.

## Proposed Power BI Q1 page

1. Sector and state filters.
2. CME context panel:
   national sector scale, all-sector state scale and reported Top 100 turnover,
   clearly labelled with their different scopes and reporting coverage.
3. Selected linked-occupation table:
   occupation, national S/R/NS or review status, sector-link limitation,
   state advertisement baseline, latest level and year-on-year change.
4. State comparison chart for one selected occupation:
   advertisement levels and a separately displayed year-on-year growth fraction.
   Show levels alongside growth; preserve blank growth for zero baselines.
5. Visible interpretation note:
   whole-economy advertisements and broad-industry links, not measured CME demand.

Do not create a combined pressure score, Motoring shortage-rate card,
or a sum of advertisement values across repeated sector links.
Do not colour missing evidence as no shortage.
WCM examples may support separate context, not the workforce-pressure calculation.

## Next review

Review the recorded occupation-state patterns and decide which specific comparisons
best answer Q1 within these boundaries. Final narrative and visual choices remain pending.
