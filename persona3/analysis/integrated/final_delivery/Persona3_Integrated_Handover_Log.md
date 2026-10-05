# Persona 3 — Integrated evidence handover log

Date: 2026-10-05
Package status: READY_FOR_ANALYSIS - preparation and package checks completed; GitHub commit and push pending.

## Purpose

Document how the selected internal and external evidence was reviewed, prepared and integrated into separate Persona 3 analysis inputs.

This is the package-level handover record. Detailed execution evidence remains in the phase logs, scripts and saved diagnostics. The short usage guide is `Persona3_README.md`.

This package prepares evidence for Q1-Q3. It does not contain the completed final analysis, a measured CME workforce-pressure score or an approved BCCM intervention recommendation.

## 1. Starting inputs

### Internal NME analysis

Input:
`persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv`

The master contains 102 analysis records. The retained context includes:

- National organisation, turnover, assets and direct-employment figures for five selected CME sectors.
- State totals covering all CME sectors.
- 28 reported Top 100 sector-state turnover records.

These have different measurement grains. National sector and all-sector state totals cannot supply joint sector-state organisation counts.

### Internal WCM analysis

Input:
`persona3/analysis/WCM_internal/final_delivery/WCM_Persona3_Analysis_Master.csv`

The master contains 83 observations: 70 global ranked-activity observations and 13 observations for three selected Australian organisations.

Only the 13 Australian organisation observations were included in the delivery context file. Global activity counts were not copied into the workforce tables.

### Team-provided workbooks

Retained originals:

- `persona3/analysis/external/raw_classmate_provided/NME_Persona3_Internal_Analysis.xlsx`
- `persona3/analysis/external/raw_classmate_provided/Persona3_External_Workforce_Evidence.xlsx`
- `persona3/analysis/external/raw_classmate_provided/Persona3_Workforce_Gap_Closing_Dataset.xlsx`

These supplied reorganised NME context, selected occupation evidence, shortage flags, drivers, projections, broad industry mappings, state context and candidate screening.

They are derived team inputs. Their presence does not independently establish official-source accuracy for every value.

## 2. Review and additional official evidence

### Intake and question-level assessment

Phase 1 examined file structure, units, ranges and overlap with the existing internal analysis.

Phase 2-1 examined what the team evidence could contribute to Q1-Q3 and where interpretation remained limited.

Phase 2-2 compared selected critical shortage, driver, classification and projection evidence with official source files. This was targeted validation, not an exhaustive independent re-audit of all observations.

### Additional JSA IVI evidence

The official August 2026 four-digit occupation-by-region IVI workbook was obtained.

Preparation selected August 2025, July 2026 and August 2026 observations for the 39 Q2 occupation codes.

Results:

- 38 occupation codes matched the official IVI workbook.
- 4518 had no official IVI row.
- 1311 had a title difference.
- 342 matched occupation-region rows covered AUST and eight states and territories.
- 1,026 selected numeric values were compared with the official workbook.
- The prepared table retained all 351 expected occupation-region rows, including nine explicit unavailable rows for 4518.
- National values and state sums matched within the specified tolerance for 114 selected comparisons.
- Seven August 2025 occupation-state baselines were zero; percentage-change calculations require explicit handling.

IVI is whole-economy online-advertisement activity in three-month moving-average terms. It is not CME vacancies or shortage severity.

### ABS WPP validation

Official 2021 WPP workbooks were retained for eight states and territories.

The W12 comparison checked four selected industry divisions and eight occupation major groups per jurisdiction: 256 group cells, with no mismatches.

This confirmed the selected structural counts in the team evidence. The counts cover the wider workforce by place of work, not CME employees. Published totals need not equal the sum of components.

The final delivery does not carry forward the team's weighted major-group shortage-density or growth proxies as measured CME pressure scores. WPP remains documented as structural validation context in the source index.

### Directory review

The BCCM directory and associated SGS map were examined as possible sources of organisation-location context.

No quantitative joint sector-state organisation dataset was ingested into this package from that review. Map clusters or branch locations were not converted into CME organisation counts.

### Recorded sources not automatically adopted

The team workbook also recorded ABS EQ06, EQ08 and EQ09 links. A recorded reference alone was not treated as proof that a measure was retained in the final delivery.

The final source index identifies established package lineage and supporting references. It does not claim that every investigated candidate source became a final numeric input.

## 3. Preparation and integration decisions

### Keep different grains in separate files

The package uses separate sector-state, sector-occupation-state, occupation, occupation-state and organisation-observation tables.

A single flattened master was not created because it would repeat national totals, state totals and shared occupation observations across incompatible grains.

### Preserve team evidence and add explicit interpretation

Original team-derived flags and tiers remain identifiable through `Team_` field names.

Official national rating annotations and final-use restrictions were added separately. They do not silently replace the retained team evidence or independently validate every categorical state rating.

### Important classification and mapping restrictions

- 2254 has mixed mapped official national ratings: 2254:NS and 2341:S. Its combined shortage interpretation remains on hold.
- 7211 has official national R, regional shortage, rather than S.
- Three selected occupations have no official row for any mapped code.
- 8419 has partial mapped official coverage.
- Motoring Services combines two broad industry division lists. Its combined shortage share remains on hold.
- Broad industry occupation links do not prove employment in CME organisations.
- Missing IVI, shortage coverage and Top 100 records remain distinct from observed zero.

### Source traceability

Verified NME Record_ID links were added to Q1 and Q3 context at the original NME measurement grain.

Source filenames, sheets, Excel rows, official references and prepared-input paths were retained where available.

NME national candidate-sector organisation context was labelled as context rather than actual exposure. Actual affected-organisation counts remain blank.

## 4. Delivery file lineage

All delivery files are in:
`persona3/analysis/integrated/final_delivery/`

Prepared input paths below are relative to:
`persona3/analysis/external/outputs/prepared/`

| Delivery file | Prepared input or source | Transformation |
|---|---|---|
| Persona3_Q1_Sector_State_Context.csv | phase5_2_q1_sector_state_nme_trace.csv | Select 32 context, lineage and interpretation fields; retain different NME grains explicitly |
| Persona3_Q1_Sector_Occupation_State_Detail.csv | phase4_4_q1_sector_occupation_state_detail.csv + phase5_5_q2_official_rating_review.csv | Retain reviewed sector-occupation-state links and IVI; add national official rating interpretation |
| Persona3_Q2_Occupation_Summary.csv | phase5_5_q2_official_rating_review.csv | Prepare occupation-level evidence with national IVI and official interpretation |
| Persona3_Q2_Occupation_State_Evidence.csv | phase4_2_q2_occupation_state_ivi.csv + phase5_5_q2_official_rating_review.csv | Retain state IVI and team state evidence; add national rating annotations and use restrictions |
| Persona3_Q3_Candidate_State_Evidence.csv | phase5_3_q3_candidate_state_nme_trace.csv + phase5_5_q2_official_rating_review.csv + NME master | Retain shortlist; add official national interpretation and checked Top 100 reporting context |
| Persona3_WCM_Organisation_Context.csv | WCM_Persona3_Analysis_Master.csv | Select 13 Australian organisation observations and add delivery-use restrictions |

File dimensions and keys:

| File | Rows | Columns | Unique row key |
|---|---:|---:|---|
| Q1 Sector State Context | 40 | 32 | CME_Sector + State |
| Q1 Sector Occupation State Detail | 480 | 42 | CME_Sector + ANZSCO_v13_Unit_Group + State |
| Q2 Occupation Summary | 39 | 42 | ANZSCO_v13_Unit_Group |
| Q2 Occupation State Evidence | 312 | 46 | ANZSCO_v13_Unit_Group + State |
| Q3 Candidate State Evidence | 88 | 57 | ANZSCO_v13_Unit_Group + State |
| WCM Organisation Context | 13 | 22 | Analysis_Record_ID |

No duplicate or blank keys were found in the six-file structural profile.

## 5. Recorded validation results

### NME tracing

Q1 source-trace preparation retained 40 original columns and checked 1,600 original cells. It checked 308 populated NME value/ID links, including repeated references.

Q3 source-trace validation checked 3,080 original cells, 256 national sector Record_ID references and 88 state organisation Record_ID references.

These are comparison counts, not counts of distinct source records.

### Delivery preparation

| Delivery file | Recorded input comparisons | Mismatches |
|---|---|---:|
| WCM context | 260 original source cells | 0 |
| Q1 context | 1,160 retained source cells | 0 |
| Q1 detail | 14,400 detail cells + 4,320 rating cells | 0 |
| Q2 summary | 1,521 source cells | 0 |
| Q2 state | 10,296 state cells + 2,496 rating cells | 0 |
| Q3 candidates | 3,168 source cells + 616 rating cells + 440 Top 100 context fields | 0 |

These checks establish agreement with the specified inputs. They do not all constitute independent comparisons with original official publications.

### Q3 Top 100 context

The Q3 check compared reporting counts on 88 rows and available turnover sums on 66 rows.

Reporting status:

- 64 rows: all candidate sectors have matching reported Top 100 context.
- 2 rows: partial candidate-sector reporting.
- 22 rows: no reported Top 100 context.

Even complete candidate-sector reporting covers Top 100 records only. It does not establish all-CME sector-state turnover.

### Official national rating interpretation

The 39 selected occupations were annotated using 44 mapped official-code links:

- 6 OFFICIAL_SHORTAGE_S.
- 27 OFFICIAL_NO_SHORTAGE_NS.
- 1 MIXED_MAPPED_RATINGS_HOLD.
- 1 REGIONAL_SHORTAGE_R.
- 3 NO_OFFICIAL_ROW.
- 1 PARTIAL_OFFICIAL_COVERAGE.

Repeated national annotations in state and sector detail tables are not additional occupations or independent state ratings.

### WCM official-file provenance

Original:
`persona3/WCM/raw/wcm_2025_final.pdf`

Verification copy:
`persona3/analysis/external/raw_official_reference_check/wcm_2025_official_reference.pdf`

Official publication:
https://monitor.coop/en/media/library/research-and-reviews-world-cooperative-monitor/world-cooperative-monitor-2025-edition

Official PDF:
https://monitor.coop/sites/default/files/2025-11/wcm_2025_final.pdf

Verification recorded at: 2026-10-05T04:35:27.731364+00:00

Both files had 172 pages and 4,842,431 bytes, with SHA256:
`1b7fcd4bb8e29fb255e80eab5f765b82c8f71576462159c1bd1d6b432fca2a87`

The byte match establishes exact-file provenance. It does not newly validate every extracted WCM observation.

### Source index and data dictionary

`Persona3_Source_Index.csv` contains 25 unique source records:

- 21 records with official URLs.
- 21 records with local file paths.
- No missing referenced local file during creation.
- Some records are internal inputs or validation references rather than separate official datasets.

`Persona3_Data_Dictionary.csv` contains 241 file-column definitions.

The structural dictionary validation checked:

- 241 column positions and key roles.
- 482 populated/blank counts.
- 2,169 required metadata entries.
- 450 source-ID references.
- No changed input files.
- No issues.

This verifies structural agreement and metadata presence. It does not independently establish the semantic accuracy of every definition.

## 6. What the package can support

Q1 can compare selected CME economic context with cautiously interpreted broad occupation-state evidence. It cannot establish an exact CME sector-state shortage rate or affected-organisation count.

Q2 can compare selected official national shortage interpretations, state online-ad activity, projected national growth and available national driver evidence. Sector links remain broad associations.

Q3 can identify candidates for further employer consultation and feasibility assessment. Truck Drivers remains a shared-initiative investigation candidate; an uncertain driver does not establish which intervention should be funded.

WCM supplies selected organisation examples and economic context. It does not diagnose occupation shortages or determine workforce priorities.

## 7. Remaining gaps

Unresolved requirements include:

- Joint CME sector-state organisation counts.
- Organisation-by-occupation employment and vacancy demand.
- Actual affected CME organisation counts.
- Continuous CME shortage severity.
- Local shortage causes and incomplete driver coverage.
- Intervention costs, feasibility and outcomes.
- Approved WCM-to-NME activity mapping and verified organisation overlap.

Further broad searching is not automatically required to use this package for bounded analysis. A claim requiring one of these missing measures needs targeted new evidence or must remain explicitly qualified.

## 8. Audit references

Detailed logs are under:
`persona3/analysis/external/logs/`

Relevant completed records include:

- phase2_2_official_source_spotcheck.md
- phase3_1_official_gapfill_and_wpp_validation.md
- phase4_1_ivi_preparation_and_validation.md
- phase4_2_q2_state_ivi_join_and_validation.md
- phase4_3_sector_occupation_link_review.md
- phase4_4_q1_sector_state_inputs.md
- phase4_5_q3_candidate_state_inputs.md
- phase5_1_analysis_input_and_gap_decision.md
- phase5_2_q1_nme_source_trace.md
- phase5_3_q3_nme_source_trace.md
- phase5_4_q2_occupation_inputs.md
- phase5_5_q2_official_rating_interpretation.md

Phase 5-6 scripts and diagnostics document delivery preparation, source-reference work, WCM provenance, dictionary construction and dictionary validation. The Phase 5-6 process log is `phase5_6_integrated_delivery_package.md`.

The source index provides the wider official reference list and local source paths; the data dictionary provides field-level source IDs and interpretation rules.

## 9. Completion status and next step

Analysis input preparation and recorded package checks completed on 2026-10-05.

The package contains six analysis CSVs, the source index, the data dictionary, this handover log and the README. The Phase 5-6 process log is retained separately under `persona3/analysis/external/logs/`.

Package-wide validation recorded:

| Check | Comparisons or rows checked |
|---|---:|
| Q2 state against occupation summary | 3,744 field comparisons |
| Q1 detail against Q2 state | 6,720 field comparisons |
| Q1 detail against Q2 rating evidence | 2,400 field comparisons |
| Q3 against Q2 state | 1,232 field comparisons |
| Q3 against Q2 rating evidence | 440 field comparisons |
| National/state IVI checks | 117 checks |
| Q1 NME value and source links | 308 links |
| Q3 NME context | 88 rows |
| WCM delivery against analysis master | 260 cells |

The 117 IVI checks include 114 numeric national-versus-state-sum comparisons and three missing-value checks for code 4518.

The check also confirmed expected file dimensions, unique keys, selected critical interpretation safeguards and delivery filename references in the README and handover log.

- Issues: 0.
- Input files changed during validation: 0.
- Package validation: PASSED.

This establishes internal package consistency and selected source-link agreement. It does not re-audit every official value, validate every sentence or establish CME-specific workforce demand.

Recorded output:
`persona3/analysis/external/outputs/diagnostics/phase5_6_24_delivery_package_validation.txt`

GitHub commit and push remain pending. Their outcome must be recorded after execution.

The next analysis stage is Phase 6: Q1-Q3 analysis, visualisations and evidence-qualified recommendations within the documented limits.

READY_FOR_ANALYSIS means the analysis inputs are prepared. It does not mean the final analysis or BCCM recommendations are complete.
