# Persona 3 — Analysis input package

Date: 2026-10-05
Package status: READY_FOR_ANALYSIS - preparation and package checks completed; GitHub commit and push pending.

## Read this first

This package provides separate evidence tables for Persona 3, the CME Workforce Development Adviser.

It combines selected NME context, reviewed team workforce evidence, additional official JSA IVI data, and explicit classification and interpretation restrictions. WCM is retained separately as selected Australian organisation context.

These are analysis inputs, not the completed final analysis or an approved BCCM investment recommendation. Important CME-specific evidence gaps remain.

## Which file should I open?

| Question or purpose | File | Rows | One row represents |
|---|---|---:|---|
| Q1: CME sector and state context | Persona3_Q1_Sector_State_Context.csv | 40 | One selected CME sector and state |
| Q1: Linked occupation and state evidence | Persona3_Q1_Sector_Occupation_State_Detail.csv | 480 | One sector, occupation and state |
| Q2: Compare occupations nationally | Persona3_Q2_Occupation_Summary.csv | 39 | One occupation |
| Q2: Compare state evidence for occupations | Persona3_Q2_Occupation_State_Evidence.csv | 312 | One occupation and state |
| Q3: Review shared-initiative candidates | Persona3_Q3_Candidate_State_Evidence.csv | 88 | One candidate occupation and state |
| WCM: Selected organisation examples | Persona3_WCM_Organisation_Context.csv | 13 | One observation; multiple metrics per organisation |

Supporting files:

- `Persona3_Source_Index.csv`: 25 source records, including official references, internal masters, team input lineage and structural validation references.
- `Persona3_Data_Dictionary.csv`: 241 file-column definitions, including units, measurement scope, keys, blank meanings and use restrictions.

The source index contains both direct inputs and supporting references. Read `Package_Role` and `Validation_Scope` before describing how a source was used.

## Suggested reading order

1. Read this guide and the interpretation rules below.
2. Open the Q2 occupation summary to understand the selected occupations and official national rating interpretation.
3. Use the Q2 state table for occupation-state IVI comparisons.
4. Use the two Q1 tables together to examine CME economic context and broad occupation links.
5. Review the Q3 table as an investigation shortlist.
6. Consult the data dictionary and source index before calculations or claims.

The package covers five selected CME sectors, 39 selected occupations and eight states and territories. It is not a complete census of all CME sectors or occupations. Q3 includes 11 candidate occupations.

## Rules that must remain visible in the analysis

### NME context

National sector totals and all-sector state totals have different grains.

- National sector values repeat across state rows.
- All-sector state values repeat across sector or candidate rows.
- Deduplicate using the appropriate sector or state and source Record_ID before reporting these totals.
- Neither total supplies a joint sector-state CME organisation count.

Top 100 sector-state turnover covers reported Top 100 records only. Unreported combinations remain unknown, not zero.

Q3 national candidate-sector organisation context, including 239 and 147, does not identify affected organisations or organisations employing the candidate occupation. `Actual_Affected_CME_Organisation_Count` is intentionally blank.

### Occupation and sector links

Occupation links come from broad industry evidence. They do not prove employment or vacancy demand within CME organisations.

Motoring Services combines Financial and Insurance Services with Other Services. Its mapping is low confidence, and its combined shortage share remains on hold. Do not present unrelated Other Services occupations as confirmed motoring CME workforce needs.

Financial Services and Health Insurance share broad industry evidence. Shared source evidence is not independent evidence for each CME sector.

### Official shortage interpretation

`Team_` fields preserve original team-derived evidence. They are not substitutes for the official rating interpretation columns.

The 39-occupation summary distinguishes:

- 6 occupations with confirmed mapped official national S ratings.
- 27 with complete mapped official NS coverage.
- 1 with mixed mapped ratings on hold: 2254.
- 1 with regional shortage R: 7211.
- 3 with no official row for their mapped codes.
- 1 with partial official coverage: 8419.

For 2254, the mapped ratings are 2254:NS and 2341:S. Do not assign the mapped 2341 shortage to all Technical Sales Representatives.

For 7211, preserve regional R rather than calling it national S.

National official interpretation categories repeat on state rows. They do not independently establish categorical state ratings or state shortage severity. Counts of repeated rows are not counts of distinct occupations.

NS does not rule out a recruitment problem for an individual employer. Missing official coverage is not NS.

### IVI values

IVI represents whole-economy online advertisements for an occupation and region, presented as a three-month moving average.

- It is not a CME vacancy count, vacancy rate or official shortage-severity score.
- The four-digit series is not seasonally adjusted or trended.
- Online advertising coverage and coding reliability vary by occupation.
- Overlapping moving averages are not independent monthly counts.
- In the Q1 detail table, the same occupation-state IVI value repeats across linked sectors. Do not sum across sectors.
- Keep national and state observations separate; do not add the national total to its state components.
- Code 4518 has no matched official IVI row. Its values remain blank.
- Code 1311 has a title difference requiring classification-scope caution.

The retained comparisons are August 2025, July 2026 and August 2026. A blank is not zero. If calculating percentage change, do not divide by a zero baseline; retain absolute change or an explicit unavailable percentage.

### Drivers, projections and candidate tiers

Driver and projected-growth evidence is national occupation context, not a measured state or CME diagnosis.

`Uncertain` does not establish a training, suitability or retention cause. `AVAILABLE` can include an uncertain driver.

Growth values are fractions: 0.10 means 10%. Do not sum growth fractions across occupations.

Q3 retains the team's investigation tiers:

- Truck Drivers: A — investigate shared initiative.
- Ten other candidate occupations: C — monitor.

Eight A rows represent Truck Drivers across eight jurisdictions, not eight separate occupation candidates. The shortlist does not establish programme costs, feasibility or intervention impact.

### WCM

The WCM file contains 13 observations for three selected Australian ranked organisations.

Keep WCM separate from the workforce tables:

- Organisation examples are not an Australian CME sector population.
- WCM economic activity labels are not an approved NME or ANZSIC crosswalk.
- Named economic observations are for 2023; NME context is FY2024-25.
- WCM turnover is in USD billions; NME turnover is in AUD.
- Turnover measures vary by sector; no cross-sector WCM total is established.
- Employee Headcount and FTE are different measures.
- The turnover/GDP-per-capita ranking ratio is not GDP contribution.
- Organisation overlap with NME must not be assumed.

## How to join the files

| Relationship | Join keys | Cardinality and caution |
|---|---|---|
| Q1 context to Q1 detail | CME_Sector + State | One context row to multiple detail rows; context measures repeat after joining |
| Q2 summary to Q2 state | ANZSCO_v13_Unit_Group | One summary row to eight state rows; national fields repeat |
| Q2 state to Q1 detail | ANZSCO_v13_Unit_Group + State | One state observation may appear under multiple sectors |
| Q2 summary to Q3 candidates | ANZSCO_v13_Unit_Group | Q3 is a subset; one summary row to eight candidate-state rows |
| Q2 state to Q3 candidates | ANZSCO_v13_Unit_Group + State | Matching candidate keys only; retain Q3-specific context separately |

Do not join WCM organisation records to occupation-state tables using broad activity labels.

Preserve identifiers as text when importing into Excel, Power BI or a database. A display title is not the classification join key.

## What has been checked?

Preparation steps compared retained values with their specified inputs and checked relevant join keys. Selected official shortage, driver, classification and projection evidence was cross-checked in earlier phases.

The selected IVI preparation compared 1,026 numeric values with the official workbook. ABS WPP validation compared 256 selected major-group cells across eight jurisdictions.

WCM original-file provenance was confirmed by an exact SHA256 match with the official PDF. This establishes file identity, not a new audit of every extracted observation.

The data dictionary structural check passed for all 241 file-column definitions, including positions, key roles, metadata presence, source IDs and recorded populated/blank counts.

These checks have different scopes. Do not describe them as exhaustive independent official-source verification of every retained measure.

## Remaining evidence gaps

This package does not establish:

- Joint CME sector-state organisation counts.
- Organisation-by-occupation employment or vacancy demand.
- Actual numbers of affected CME organisations.
- A measured continuous CME shortage-severity score.
- Local causes for every shortage.
- Intervention cost, feasibility or achieved outcomes.

Analysis can identify evidence-supported patterns and investigation priorities within these limits. Exact CME exposure or programme-impact claims require additional employer or administrative evidence.

## Where is the audit trail?

- Prepared intermediate tables: `persona3/analysis/external/outputs/prepared/`
- Scripts: `persona3/analysis/external/scripts/`
- Saved diagnostic results: `persona3/analysis/external/outputs/diagnostics/`
- Phase logs: `persona3/analysis/external/logs/`
- NME master: `persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv`
- WCM master: `persona3/analysis/WCM_internal/final_delivery/WCM_Persona3_Analysis_Master.csv`

Repository paths are relative to the project root. Source files and detailed audit material remain in the repository; this folder contains the question-level analysis inputs and team-facing documentation.

## Package completion

Preparation and recorded package checks completed on 2026-10-05.

- Six analysis CSVs, the source index and the 241-definition data dictionary are prepared.
- The README, integrated handover log and Phase 5-6 process log are written.
- Dictionary structural validation passed with zero issues.
- Package cross-file consistency and selected source-link validation passed with zero issues.
- Completion documentation has been updated.
- GitHub commit and push remain pending.

Read `Persona3_Integrated_Handover_Log.md` for package lineage and validation scope.

READY_FOR_ANALYSIS describes the bounded analysis input package. It does not mean every original official observation was independently re-audited or that final analysis is complete.

Phase 6 will use this package for Q1-Q3 analysis, visualisations and evidence-qualified recommendations.
