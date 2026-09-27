# WCM Persona 3 — Team Brief

## Read this first

This brief and `WCM_Persona3_Analysis_Master.csv` are the two team-facing WCM internal-analysis files. The Master has 83 numeric observations: 13 at Australian organisation level and 70 counts at global WCM economic-activity level. Each row states its grain, measure, ranking coverage and source. The original WCM analysis Master contains 339 unique organisations across the union of two separate Top 300 rankings.

**Decision boundary:** WCM offers selected large-organisation examples and global ranking context. It cannot identify Australian workforce shortages or set BCCM workforce priorities by itself.

## What WCM directly shows for Australia

| WCM-ranked organisation | WCM activity | 2023 turnover (USD bn) | Turnover rank | Employee observation |
|---|---|---:|---:|---|
| Co-operative Bulk Handling (CBH Group) | Agriculture and food industries | 4 (WCM-IA-006) | 154 (WCM-IA-005) | 1,200 Headcount (2023-09-30; WCM-IA-009) |
| Hospital Contribution Fund (HCF) | Insurance | 2.48 (WCM-IA-011) | 213 (WCM-IA-010) | Not reported in this WCM ranking |
| Capricorn Society | Wholesale and retail trade | 2.26 (WCM-IA-002) | 226 (WCM-IA-001) | Not reported in this WCM ranking |

These are **three ranked Australian examples**, not all Australian CMEs. Their turnover figures are retained separately: WCM uses sector-specific economic measures, so do not add them as a cross-sector total. HCF and Capricorn Society have no employee observation in the source ranking.

## Global WCM context

The global turnover Top 300 includes 105 Agriculture and food industries entries (WCM-IA-015), 96 Insurance entries (WCM-IA-057), and 54 Wholesale and retail trade entries (WCM-IA-078). These are **counts within a global ranking**, not estimates of Australian sector populations or shortage levels.

## Persona 3 questions: what can we answer now?

| Question | WCM assessment | Evidence WCM contributes | What remains unanswered |
|---|---|---|---|
| **Q1** — Which Australian CME sectors and states face the greatest combined workforce pressure? | PARTIAL; WCM alone: NO | Three Australian ranked organisation examples, 2023 economic-scale values, and broad global WCM activity categories. | Australian state/territory; occupation shortages; projected employment growth; representative Australian CME counts by sector |
| **Q2** — Which occupations create the most widespread cross-sector workforce risk, and what drives the shortages? | MISSING; WCM alone: NO | Broad economic-activity labels only; no occupation-level answer. | Occupation identity; occupation shortage/risk; cross-sector occupation linkage; training gap; suitability gap; employee-retention gap |
| **Q3** — Where should BCCM prioritise cross-CME workforce initiatives? | PARTIAL; WCM alone: NO | Three organisation identities and broad activity/country context; no workforce-priority answer. | Shortage severity; Australian state/territory geography; projected workforce demand; representative count of potentially affected Australian organisations |

**Current conclusion:** WCM alone cannot rank Australian sector/state workforce pressure, identify at-risk occupations or their shortage drivers, or recommend BCCM workforce priority locations. Do not use turnover, employee headcount or global ranking positions as a shortage score.

## What the team should obtain next

1. Use the completed NME final delivery for Australian CME industry and state aggregates; check its scope before using any count.
2. Obtain Australian occupation shortage status and, if available, severity by occupation and geography from suitable workforce sources.
3. Obtain occupation-to-industry links and documented classification mappings before associating shortages with CME sectors.
4. Obtain employment projections with compatible occupation, industry, period and geography.
5. Seek credible evidence on training, applicant suitability and employee-retention shortage drivers for Q2.
6. Compare NME and WCM coverage, periods, units, definitions and potential organisation overlap before combined interpretation. Use the Phase 3 integration review backlog as the check list.

## NME + WCM integration rules

- NME observations are Australian industry/state aggregates; WCM observations here are selected organisations and global ranking counts.
- WCM named ranking figures are for 2023; NME final measures are FY2024-25. Keep dates visible.
- WCM economic activities are not an approved NME or ABS/ANZSIC crosswalk. Exact spelling does not establish equivalence.
- WCM turnover is in USD billions and varies by sector definition; NME turnover is in AUD. No amounts have been combined.
- WCM employee data are incomplete and mix Headcount and FTE. The turnover/GDP-per-capita ranking ratio is not GDP contribution.
- Phase 3 lists 10 unmapped WCM activities, three unchecked Australian organisation overlaps, and six comparability issues. All remain open for the later NME+WCM integration stage.

## Trace the evidence

- Each table figure shows its `Analysis_Record_ID`. Find that ID in `WCM_Persona3_Analysis_Master.csv` for the measure, scope and source.
- The source Master is `persona3/WCM/analysis_package/data/wcm_persona3_analysis_master.csv`.
- Existing feasibility: `persona3/WCM/feasibility_results/`.
- Detailed checks and unresolved mappings: `persona3/analysis/WCM_internal/logs/` and `outputs/`.
