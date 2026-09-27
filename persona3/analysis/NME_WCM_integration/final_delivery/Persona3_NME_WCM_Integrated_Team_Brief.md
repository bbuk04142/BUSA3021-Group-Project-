# Persona 3 — NME + WCM Integrated Team Brief

## What to use

This brief is the team's starting point for external workforce research. The accompanying `Persona3_NME_WCM_Integrated_Evidence_Master.csv` has **10 verified internal evidence rows** (`E01`–`E10`) and **12 external data requests** (`R01`–`R12`). Use its `Record_Type` column to distinguish observed numbers from work that has not yet been sourced.

**Current answer status:** NME and WCM provide CME scale and economic context. Together they do **not yet answer** which occupations are in shortage, where workforce pressure is greatest, why shortages occur, or which BCCM initiative should come first.

## Q1–Q3: answerable now and still open

### Q1 — Which Australian CME sectors and states face the greatest combined workforce pressure?

**What the two sources establish:** NME reports Australian CME organisation counts, turnover, assets and direct employment separately by five reported industries and eight states/territories. Its 28 observed state x industry pairs report Top 100 turnover only. WCM supplies three ranked Australian organisation examples and global ranking context.

**Decision still open:** Cannot identify the sector/state with greatest combined workforce pressure: shortage and projected demand are absent; NME lacks full-population state x industry organisation counts.

**Use rule:** CME scale is context, not shortage. Keep NME aggregates and WCM ranked examples separate; do not add AUD and USD values.

### Q2 — Which occupations create cross-sector workforce risk, and what drives their shortages?

**What the two sources establish:** NME supplies reported CME industry labels and scale; WCM supplies broad economic-activity labels. Neither identifies a shortage occupation or measures training, suitability or retention drivers.

**Decision still open:** Cannot name or rank cross-sector shortage occupations or determine whether training, suitability or retention is the main driver.

**Use rule:** Do not infer occupation use or shortage drivers from industry labels or employee totals; industry crosswalks are unvalidated.

### Q3 — Where should BCCM prioritise cross-CME workforce initiatives?

**What the two sources establish:** NME provides separate Australian state and industry scale context, plus Top 100 state counts and observed state x industry turnover. WCM adds three Australian ranked-organisation examples, with no Australian state information.

**Decision still open:** Cannot prioritise BCCM workforce initiatives or count organisations actually affected by a given occupation shortage.

**Use rule:** Top 100 state x industry turnover is neither an organisation count nor a complete matrix; missing pairs are not zero.

## Five confirmed descriptive insights

These describe **CME scale or WCM examples**. None is a ranking of occupation shortages or workforce priority.

- **I01 — Agribusiness and Fisheries has the largest reported organisation count among 5 NME industry overview categories: 207.** Evidence: `E01`. Scope: NME industry overview; FY2024-25 Open decision: Cannot call this the most shortage-affected CME industry. Needed: `R01;R03;R04;R05`.

- **I02 — Financial Services has the highest reported combined turnover among 5 NME industry overview categories: AUD 14,900,000,000.** Evidence: `E02`. Scope: NME industry overview; FY2024-25 Open decision: Turnover does not indicate shortage severity or training priority. Needed: `R01;R02;R03;R04`.

- **I03 — NSW has the largest reported CME organisation count among 8 NME state/territory rows: 741.** Evidence: `E03`. Scope: NME state overview; FY2024-25 Open decision: NSW cannot be ranked first for occupation shortage or affected organisations. Needed: `R01;R02;R03;R09;R10`.

- **I04 — NSW Health Insurance has the largest turnover among 28 observed NME Top 100 state x industry pairs: AUD 7,080,000,000.** Evidence: `E05`. Scope: NME Top 100 observed pairs only; FY2024-25 Open decision: This is neither the largest count of affected CMEs nor the highest workforce-pressure location. Needed: `R01;R02;R03;R09`.

- **I05 — WCM contains three Australian ranked organisation examples; among them only CBH Group has a reported employee observation: 1,200 Headcount dated 2023-09-30.** Evidence: `E07;E08;E09;E10`. Scope: WCM selected Australian ranked organisations; 2023 Open decision: Three examples cannot represent Australian CME population or establish occupation shortages. Needed: `R01;R04;R09`.

## External data handoff: what to source and check

Work through the requirements below. For every candidate dataset, record the publisher, release/reference dates, geographic coverage, occupation and industry classification versions, units, missing values and downloadable source. **A requested variable has not been confirmed available merely because it appears below.**

### R01 — Current occupation shortage evidence

- **Questions:** Q1;Q2;Q3. **Priority:** HIGH.
- **Find:** Occupation code and name; shortage status; reference year; evidence definition.
- **Preferred unit of analysis:** Occupation x geography where available. **Geography:** Australia and state/territory where published.
- **Acceptance check:** Identify classification version and shortage definition; preserve missing states.
- **If unavailable:** Use national evidence only and state that local shortage is unknown.

### R02 — Shortage severity or defensible intensity measure

- **Questions:** Q1;Q3. **Priority:** HIGH.
- **Find:** Occupation; geography; severity measure or ordered status; methodology; period.
- **Preferred unit of analysis:** Occupation x state/territory if available. **Geography:** Eight Australian states/territories.
- **Acceptance check:** Confirm published scale can be compared across states and occupations.
- **If unavailable:** Report shortage status without ranking severity.

### R03 — Projected occupation employment demand

- **Questions:** Q1;Q3. **Priority:** HIGH.
- **Find:** Occupation code; forecast employment or growth; base and horizon years; geography.
- **Preferred unit of analysis:** Occupation x state/territory and forecast horizon if available. **Geography:** Australia and states/territories.
- **Acceptance check:** Record base year, forecast horizon, units and forecast method.
- **If unavailable:** Use broader forecasts only with explicit loss of geographic or occupation detail.

### R04 — Occupation-to-industry exposure

- **Questions:** Q1;Q2;Q3. **Priority:** HIGH.
- **Find:** Occupation code; industry code; employment or share; geography; reference year.
- **Preferred unit of analysis:** Occupation x industry; add state where available. **Geography:** Australia; state when available.
- **Acceptance check:** Use documented classification versions and occupation/industry crosswalks.
- **If unavailable:** Treat plausible links as hypotheses; do not count affected CME sectors.

### R05 — Validated NME and WCM industry mapping

- **Questions:** Q1;Q2;Q3. **Priority:** HIGH.
- **Find:** Original industry label; target industry code; inclusion rule; exceptions; evidence.
- **Preferred unit of analysis:** Source category x target category mapping. **Geography:** Australian workforce classification coverage.
- **Acceptance check:** Review category definitions; flag one-to-many and unmappable labels.
- **If unavailable:** Report each source separately without cross-source industry joins.

### R06 — Training gap evidence

- **Questions:** Q2. **Priority:** HIGH.
- **Find:** Occupation; training or qualification gap measure; geography; period; source definition.
- **Preferred unit of analysis:** Occupation x geography, or stated coarser grain. **Geography:** Australia; state if available.
- **Acceptance check:** Confirm evidence concerns shortage causes, not training availability alone.
- **If unavailable:** Mark training contribution unverified.

### R07 — Applicant suitability gap evidence

- **Questions:** Q2. **Priority:** HIGH.
- **Find:** Occupation; suitability or skills mismatch indicator; geography; period; definition.
- **Preferred unit of analysis:** Occupation x geography, or stated coarser grain. **Geography:** Australia; state if available.
- **Acceptance check:** Distinguish source-defined suitability from an analyst assumption.
- **If unavailable:** Mark suitability contribution unverified.

### R08 — Employee retention gap evidence

- **Questions:** Q2. **Priority:** HIGH.
- **Find:** Occupation or industry; retention/attrition measure; geography; period; definition.
- **Preferred unit of analysis:** Occupation preferred; industry if occupation unavailable. **Geography:** Australia; state if available.
- **Acceptance check:** Check whether turnover means employee attrition or business revenue.
- **If unavailable:** Do not conclude retention is a shortage driver.

### R09 — Australian CME organisation counts by state and industry

- **Questions:** Q1;Q3. **Priority:** HIGH.
- **Find:** CME count; state; industry; reference period; population definition.
- **Preferred unit of analysis:** State x industry. **Geography:** Eight states/territories.
- **Acceptance check:** Verify full-population coverage and suppression rules before counting exposure.
- **If unavailable:** Use separate state and industry context; do not estimate affected organisation counts.

### R10 — Geographic overlap of shortage occupations

- **Questions:** Q3. **Priority:** HIGH.
- **Find:** Occupation; comparable shortage status/severity; state; period.
- **Preferred unit of analysis:** Occupation x state. **Geography:** States/territories where comparable data exist.
- **Acceptance check:** Use same occupation definition and period across states.
- **If unavailable:** Describe locations independently without an overlap ranking.

### R11 — CME-relevant economic and organisation coverage check

- **Questions:** Q1;Q3. **Priority:** MEDIUM.
- **Find:** Sector definition; CME count and economic measure; geography; year.
- **Preferred unit of analysis:** Industry and state; ideally state x industry. **Geography:** Australia.
- **Acceptance check:** Avoid double counting and record whether sources measure the same population.
- **If unavailable:** Keep NME evidence as context and WCM as named examples.

### R12 — Source compatibility and documentation

- **Questions:** Q1;Q2;Q3. **Priority:** HIGH.
- **Find:** Dataset URL/reference; publisher; version; release date; period; units; exclusions.
- **Preferred unit of analysis:** One record per candidate dataset. **Geography:** Document available geographic resolution.
- **Acceptance check:** Check provenance, legal accessibility, missing values and fit to target question.
- **If unavailable:** Stop unsupported joins and mark the question element unresolved.

## Integration rules before making a workforce recommendation

1. **Keep populations separate.** NME reports Australian CME aggregates; WCM contains global ranked organisations and just three Australian ranked examples. WCM is not an Australian CME census.
2. **Keep industry labels separate until validated.** NME has unmapped industry labels; WCM's broad activities are also unmapped. Matching words alone do not prove equivalent coverage.
3. **Keep dates and units visible.** NME observations are FY2024-25 AUD aggregates; WCM ranking measures are mainly 2023, with organisation turnover in USD billions. No currency conversion or cross-source total has been produced.
4. **Respect geography and grain.** NME's 28 observed state x industry pairs are Top 100 turnover only. Missing pairs are not zero; there is no full-population state x industry CME count here. WCM supplies no Australian state field.
5. **Separate headcount, FTE and shortage measures.** WCM employee availability is incomplete; NME direct employment describes scale. Neither measures shortage severity or employee-retention gaps.
6. **Do not publish a priority ranking yet.** First verify occupation shortages, projected demand, occupation-to-industry links, state coverage and relevant CME exposure. If a required link cannot be supported, report the limitation.

## Where each number came from

- In the accompanying CSV, filter `Record_Type = EVIDENCE` to see values, units, periods, source PDF pages and original `Source_Record_ID` values.
- Filter `Record_Type = EXTERNAL_REQUIREMENT` to assign and track the 12 external research tasks. All currently have `TO_SOURCE_AND_VALIDATE` status.
- Original final Masters: `persona3/analysis/NME_internal/final_delivery/` and `persona3/analysis/WCM_internal/final_delivery/`.
- Detailed integration checks remain in `persona3/analysis/NME_WCM_integration/logs/`.
