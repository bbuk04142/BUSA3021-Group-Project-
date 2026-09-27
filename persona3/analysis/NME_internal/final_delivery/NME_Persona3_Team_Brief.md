# Persona 3 — NME findings and external data brief

**Read time: about 3 minutes.** Data file:
`NME_Persona3_Analysis_Master.csv` (102 observations).
All observations in this delivery have period `FY2024-25`.
Filter by `Metric`, `Record_Level`, `Scope` and `Period` before use.

## What NME contributes

NME shows Australian CME presence, industry and state distribution,
economic scale and direct employment context. **It does not measure
occupation shortages, projected workforce demand or shortage drivers.**

## Q1 — Which CME sectors and states face combined workforce pressure?

**What NME shows:** Among the five industries reported in the NME
industry overview, Agribusiness and Fisheries has the highest CME
organisation count (207; Master
`NME-0002`). Financial Services
has the highest combined turnover (AUD 14,900,000,000;
`NME-0010`), assets
(AUD 204,710,000,000; `NME-0011`)
and direct employment (25,400 persons;
`NME-0012`).

At state level, NSW has the highest CME count
(741; `NME-0084`) and turnover
(AUD 18,230,000,000; `NME-0085`).
The highest **observed Top 100** State x Industry turnover pair is
NSW x Health Insurance (AUD 7,080,000,000;
`NME-0046`).

**What NME cannot answer:** None of those numbers measures workforce
pressure. The Master has no full-population **State x Industry CME
organisation count**. The five-industry overview is not a complete
industry breakdown of every Australian CME, and the 28 observed
State x Industry pairs are **Top 100 turnover**, not CME counts.

**External data needed:** Occupation shortage status or severity by
state; projected employment demand with its period; occupation x
industry evidence; and a documented mapping from NME industries to
the external industry classification. Check whether the external
data actually support the required industry x state combination.

## Q2 — Which occupations create cross-sector risk, and why?

**NME answer:** No occupation-level answer is possible from NME.
Its industry labels and CME scale provide context for a later,
validated industry mapping. The detailed 14-industry Top 100 count
table describes large CMEs only.

**External data needed:** Standard occupation codes; occupation x
industry employment or representation; shortage status and geographic
coverage; and evidence that distinguishes training/qualification,
applicant suitability and employee-retention factors. A shortage
label alone does not establish its cause. Verify that the same
occupation code and definitions are used across sources.

## Q3 — Where should BCCM prioritise cross-CME initiatives?

**What NME shows:** The industry and state measures above identify
where CME presence or economic scale is reported. Top 100 industry,
state and observed State x Industry results add **large-CME context**.

**What NME cannot answer:** NME cannot rank workforce initiative
priorities, measure shortage severity or count CMEs actually affected
by a particular occupation shortage. For example, a state CME count
must not be reported as an affected-organisation count.

**External data needed:** Shortage severity, geographic spread,
projected demand and occupation x industry evidence. Any estimate of
potentially exposed CMEs must describe its linkage assumptions and
coverage; it is not an observed affected-organisation count.

## External-data search order for the team

1. **Classification bridge:** Identify the external industry and
   occupation codes and document how they relate to NME's industry
   labels. Leave uncertain or many-to-many mappings visible.
2. **Current shortage:** Find occupation shortage status and any
   supported severity or recruitment-difficulty measure, with
   state/territory and reference year where available.
3. **Future demand:** Find actual employment projections, their
   baseline and horizon, by occupation and/or industry, with
   geographic detail where available. Historical growth is not a
   projection.
4. **Cross-sector exposure:** Find occupation x industry employment
   or another evidenced link. Separate occupation-by-state and
   occupation-by-industry totals do not prove an occupation x industry
   x state cell.
5. **Drivers:** Find sourced training, suitability and retention
   evidence for Q2. Mark a driver unknown when evidence is absent.
6. **Integration check:** Before joining, verify definitions,
   reporting periods, geography, join cardinality and unmatched
   records. Jobs and Skills Australia and ABS are candidate
   source organisations; assess each specific dataset independently.

## Master usage rules

- One row is **one metric at one grain and scope**. A row marked
  `Top 100` represents that restricted set, not all CMEs.
- Use `Record_Level=Industry` for industry context or
  `Record_Level=State` for state context. Do not join those aggregate
  rows to manufacture State x Industry CME counts.
- `Record_Level=State x Industry` contains only the 28 observed
  Top 100 turnover pairs. An absent pair is **not a confirmed zero**.
- Use `Record_ID`, `Source_Dataset`, `Source_Row` and `Source_Page`
  to trace any number. `Relevant_Questions` signals possible
  relevance, not that NME alone answers the question.
- Do not add the Top 100 industry and state count totals together:
  each is a separate breakdown of the same Top 100.

Phase 1–5 scripts, outputs and logs remain in the parent
`NME_internal/` folder if an audit is needed. This delivery is the
NME-side input for the later WCM comparison and workforce-data work.
