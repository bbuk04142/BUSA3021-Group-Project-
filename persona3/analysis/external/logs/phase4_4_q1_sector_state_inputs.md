# Phase 4-4 — Prepare Q1 sector-state and occupation-state inputs

Date: 2026-09-29

## Purpose

Prepare traceable inputs for Persona 3 Q1 without mixing the grains of CME organisation context, broad-industry workforce measures and occupation-state online advertisements. This phase produces analysis inputs, not a sector-state workforce pressure ranking.

## Inputs

- Classmate `Persona3_External_Workforce_Evidence.xlsx`, sheet `Q1_State`.
- Classmate `Persona3_Workforce_Gap_Closing_Dataset.xlsx`, sheet `Q1 Context`.
- Validated Phase 4-2 input `outputs/prepared/phase4_2_q2_occupation_state_ivi.csv`.
- Reviewed Phase 4-3 links `outputs/prepared/phase4_3_sector_occupation_link_review.csv`.
- Source and interpretation details for JSA IVI are recorded in the Phase 3-1 and Phase 4-1 logs. The Phase 4-3 log records the four official JSA industry-profile URLs used for the occupation links.

## Q1 sector-state context: 40 rows

The two classmate Q1 sheets each contain the same 40 unique combinations of five CME sectors and eight states or territories. There are no keys exclusive to either sheet.

The shared Top 100 sector-state turnover field has 28 values in both sheets and 12 missing values in both sheets. The 28 paired numbers match; missing does not mean zero.

Created `outputs/prepared/phase4_4_q1_sector_state_context.csv` with 40 unique sector-state rows. Original columns are retained with `Team_Q1_State_` and `Team_Q1_Context_` prefixes to make their provenance clear. All 13 non-key Q1_State columns and all 19 non-key Q1 Context columns were compared with the classmate workbooks across all 40 rows; value mismatches: zero.

Interpretation fields explicitly state:

- Sector-by-state CME organisation counts are missing in all 40 rows.
- All-sector state CME organisation totals repeat across sector rows and must not be summed as sector counts.
- National sector totals repeat across eight states and must not be summed across those rows.
- The 28 observed Top 100 turnover entries cover Top 100 organisations only; the other 12 are unreported, not zero.
- The classmate Motoring shortage share is held across all eight states.
- Other classmate shortage shares remain broad-industry proxies, not measured CME shortage rates.
- IVI values have not been summed or inserted into this 40-row context table.

## Q1 occupation-state detail: 480 rows

The Phase 4-3 review contains 60 sector-to-occupation links. Expanding these links across eight states or territories yields 480 unique sector-occupation-state keys. The Phase 4-2 Q2 input supplies occupation-state shortage context and IVI values on the matching code-state keys.

Created `outputs/prepared/phase4_4_q1_sector_occupation_state_detail.csv`:

- Motoring Services: 160 rows; each of the other four CME sectors: 80 rows.
- Official IVI occupation code matched in 472 rows.
- The eight missing IVI rows correspond to code `4518` across eight states.
- All 160 Motoring rows retain the sector-share HOLD status.
- 256 rows contain occupations linked to more than one CME sector. These show repeated occupation-state IVI values; they must not be summed across sectors.
- No sector-state CME organisation count was inferred.

Validation compared all 480 detailed rows with the source grid and the Phase 4-2 Q2 input. All 11 sector-link non-key columns and 16 selected Q2/IVI columns match their sources; value mismatches: zero.

## Evidence boundaries and next use

JSA IVI is a three-month moving average of online advertisements by occupation and state, across the wider economy. It does not identify CME vacancies or quantify shortage severity. JSA division-level occupation links do not prove that a specific CME organisation employs each occupation. The 40-row context file and 480-row detail file should be connected by sector and state for inspection, but repeated totals and IVI values must not be summed across the detailed rows.

Q1's requested joint comparison remains limited by missing sector-by-state CME organisation counts and the absence of CME organisation-by-occupation demand. Any final ranking or recommendation must state these limits and avoid treating the team proxies as measured CME workforce pressure.
