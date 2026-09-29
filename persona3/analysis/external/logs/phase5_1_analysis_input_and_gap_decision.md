# Phase 5-1 — Analysis input and remaining-gap decision

Date: 2026-09-29

## Purpose

Confirm the structure and interpretation boundaries of the validated Q1, Q2 and Q3 preparation outputs before conducting the final Persona 3 analysis. Decide whether another general external-data search is required.

## Inputs reviewed

| Question or role | Prepared input | Grain | Rows |
|---|---|---|---:|
| Q1 sector-state context | `outputs/prepared/phase4_4_q1_sector_state_context.csv` | CME sector x state | 40 |
| Q1 occupation detail | `outputs/prepared/phase4_4_q1_sector_occupation_state_detail.csv` | CME sector x occupation x state | 480 |
| Q2 occupation-state evidence | `outputs/prepared/phase4_2_q2_occupation_state_ivi.csv` | occupation x state | 312 |
| Sector-occupation link review | `outputs/prepared/phase4_3_sector_occupation_link_review.csv` | CME sector x occupation | 60 |
| Q3 candidate-state evidence | `outputs/prepared/phase4_5_q3_candidate_state_ivi.csv` | candidate occupation x state | 88 |

All five files were present. Each had unique keys at its stated grain: 40/40, 480/480, 312/312, 60/60 and 88/88 respectively. The preparation phases contain the source-to-output value checks. This phase profiled the prepared files and their status fields; it did not rerun every earlier official-source validation.

## Evidence and boundary findings

### Q1: sector and state workforce pressure

- The 40 context rows represent five CME sectors across eight states and territories.
- Sector-by-state CME organisation counts are missing in all 40 rows. National sector totals and all-sector state totals remain separate and are repeated across rows. Do not combine them to infer a joint count or sum the repeated totals.
- Top 100 sector-state turnover is reported in 28 rows and unreported in 12. Unreported does not mean zero, and observed values represent reported Top 100 organisations only.
- The classmate shortage share is marked a broad-division proxy in 32 rows. The eight Motoring Services rows are on HOLD because the 5/20 figure mixes broad Financial and Insurance Services and Other Services occupation lists.
- The 480 detailed sector-occupation-state rows provide a link to official JSA industry top-ten codes and Q2 state evidence. They do not establish occupation employment or vacancies in CME establishments.
- IVI is matched in 472 detail rows; eight rows for code 4518 have no IVI code. The same occupation-state IVI value can be repeated across CME sectors; do not sum it across those sector links.
- Use the Q1 tables for a qualified comparison of separate evidence dimensions. Do not report a measured CME-specific sector-state pressure score or a complete rank of affected organisations.

### Q2: cross-sector occupation risk and shortage drivers

- The Q2 input has 39 occupations across eight regions, or 312 occupation-state rows.
- `National_In_Shortage=True` occurs in 64 rows, corresponding to eight distinct occupations repeated over eight regions; it is not 64 distinct shortage occupations.
- Q2 has 304 matched IVI state rows and eight rows with no IVI code (4518). IVI measures whole-economy online advertisement activity, not CME vacancies or official shortage severity.
- Thirty-two rows involve one-to-many, partial classification crosswalks. Preserve the relevant code-level caveats when making claims.
- The 60 sector-occupation links match JSA broad-industry top-ten codes, but all are marked `CME_Employment_Link_Status=NOT_MEASURED`. Thirty links come from Financial and Insurance Services reused across Financial Services, Health Insurance and part of Motoring Services.
- The official shortage driver label for Truck Drivers is `Uncertain`. Do not assign it to training, suitability or retention without additional occupation-specific evidence.
- Distinguish an occupation's official shortage status from the weaker inference that it is demanded by particular CME organisations.

### Q3: candidate initiatives and geographic evidence

- Q3 has 11 occupations across eight regions, or 88 occupation-state rows. All 88 have matched prepared IVI values.
- Eight `A - investigate shared initiative` rows refer to Truck Drivers in eight regions, not eight separate A-tier occupations. Eighty `C - monitor` rows represent ten other occupations in eight regions.
- A is the classmate's provisional investigation tier. It is not a measured investment priority, programme approval or validated impact ranking.
- The Truck Drivers context of 239 organisations equals national NME totals for Agribusiness and Fisheries (207) and Wholesaling and Purchasing Services (32). The 147 shown for other candidates equals national Financial Services (118), Health Insurance (21) and Motoring Services (8) totals.
- The same national context count repeats across all eight state rows for an occupation. Neither 239 nor 147 measures organisations employing that occupation or affected by shortage.
- State CME totals cover all sectors. Reported candidate-sector Top 100 turnover is partial economic context. WPP major-group employment is a 2021 all-workforce structural proxy. None supplies an occupation-by-CME establishment count.

## External-data decision

Proceed with the current validated JSA, ABS and NME inputs. A broad search for additional public data is not required before analysis.

The main unresolved requirements are joint sector-by-state CME organisation counts, establishment-level occupation demand, measured affected organisations, and intervention cost/effectiveness. The reviewed public inputs do not supply these measures. Treat their absence as a feasibility limit rather than manufacturing a count or score.

If analysis reveals a narrowly defined claim that depends on an obtainable official source, perform a targeted source check for that claim and record the source, date, grain, definition, treatment and limitations. Do not reopen a general search merely to add more indicators.

## Next analysis sequence

1. Q1: compare shortage status, employment projections, IVI and CME scale as separately labelled evidence; review mapping strength and avoid a false combined CME pressure ranking.
2. Q2: review distinct shortage occupations and cross-sector links, including driver coverage and classification exceptions.
3. Q3: assess the conditional shared diagnostic opportunity for Truck Drivers, geographic overlap and limitations. State what BCCM would need to collect before estimating affected organisations or approving an initiative.
4. Trace each final statement to a prepared row and, for critical claims, to its official source or previously validated NME record. Use WCM as supplementary case or international context only where relevant to the claim.

No final Persona 3 recommendation or geographic priority ranking was produced in this phase.

## Addendum: WCM internal evidence review

The initial Phase 5-1 inventory covered the prepared external and NME-linked workforce inputs but omitted a direct inspection of the WCM internal analysis master and brief. The separate WCM review was completed after the initial Phase 5-1 commit and is recorded here as a follow-up. It does not alter the decision against a broad new external-data search.

### WCM files and coverage

- Reviewed `persona3/analysis/WCM_internal/final_delivery/WCM_Persona3_Analysis_Master.csv` and `WCM_Persona3_Team_Brief.md`.
- The Persona 3 WCM analysis master contains 83 observations: 13 observations for three selected Australian ranked organisations and 70 counts by WCM economic activity within global rankings.
- The selected Australian organisations are Co-operative Bulk Handling (CBH Group), Hospital Contribution Fund (HCF), and Capricorn Society. The master records 2023 turnover of USD 4.00 billion, USD 2.48 billion, and USD 2.26 billion respectively, with organisation-level WCM record IDs and PDF page references.
- Only CBH Group has an employee observation in this selected set: 1,200 headcount at 2023-09-30 (`WCM-IA-009`). An absent employee value for HCF or Capricorn Society is not zero employment.
- The 70 economic-activity counts describe organisations included in WCM global rankings. They are not Australian CME sector totals.

### Use in Persona 3

- Q1: WCM can illustrate the scale of selected Australian organisations in agriculture, insurance and wholesale/retail activities. It cannot measure sector-by-state Australian CME workforce pressure.
- Q2: WCM has no occupation-level shortage or shortage-driver observations. Do not use it to identify cross-sector shortage occupations or their causes.
- Q3: The three named organisations provide possible examples for discussion, not a measured number of affected organisations, a region-level priority score or a validated BCCM partnership target.
- Use the NME analysis master for Australian CME sector/state aggregates, and the validated JSA/ABS inputs for workforce evidence. Keep WCM examples clearly separate.

### Comparability and open checks

- WCM named economic values refer to 2023, are denominated in USD billions, and may follow activity-specific definitions. NME context refers to FY2024-25 and AUD. Do not add or directly compare amounts without a justified harmonisation.
- WCM economic-activity labels are not a validated NME or ANZSIC crosswalk. WCM's selected organisations and global ranking population cannot represent all Australian CMEs.
- The existing WCM brief notes three Australian organisation overlaps with NME that have not been checked, ten unmapped WCM activities and six comparability issues. If a final statement relies on a named organisation being present in both sources or on matching an activity label, verify that specific link first. Otherwise, present WCM solely as separately labelled context.
- WCM rankings and turnover do not measure workforce shortage severity, vacancies, or programme effectiveness.

Review diagnostics: `outputs/diagnostics/phase5_1_03_wcm_analysis_inventory.txt` and `outputs/diagnostics/phase5_1_04_wcm_persona3_use.txt`.
