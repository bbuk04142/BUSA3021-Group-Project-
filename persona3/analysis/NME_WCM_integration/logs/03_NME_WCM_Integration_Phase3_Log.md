# Persona 3 NME + WCM Integration — Phase 3 Log

## Purpose
Translate unresolved Persona 3 workforce questions into concrete
external-data requirements and distinguish confirmed CME context
from workforce conclusions requiring new evidence.

## Inputs
- Phase 2 question coverage matrix: Q1–Q3.
- Phase 2 citable evidence links: six NME aggregate observations and
  four WCM Australian organisation observations.
- NME and WCM mapping/review backlogs: industry classification,
  geography, overlap and comparability remain unresolved.

## Outputs
- `outputs/phase3_external_data_requirements.csv`: 12 work items with
  required fields, preferred grain, geography, usability checks,
  fallback and Q1–Q3 relevance. All remain TO_SOURCE_AND_VALIDATE.
- `outputs/phase3_confirmed_insights_and_open_decisions.csv`: five
  descriptive CME-side findings, each tied to existing evidence
  links, an unsupported workforce decision and external work items.

## Checks
- All 12 requirement IDs and five insight IDs are unique.
- Each insight references existing Phase 2 evidence and valid external
  requirement IDs; every insight records a decision boundary.
- All question rows remain PARTIAL_CONTEXT_ONLY; this means
  contextual CME evidence, not a confirmed occupation-shortage answer.

## Interpretation
- NME reports industry and state CME scale and observed Top 100
  industry x state turnover; WCM adds selected Australian ranked
  organisation examples and global ranking context.
- No occupation shortage, projected demand, shortage driver, count
  of affected CMEs, geographic shortage overlap or BCCM workforce
  initiative priority was derived.
- NME and WCM labels, periods, populations, currencies and employee
  definitions remain separate until mapping and comparability checks.

## Next phase
Create two concise team-facing integration deliverables: one brief
with question-by-question current answers, evidence, limits and
external handoff; and one evidence Master linking those claims to
source records and required follow-up data. Validate before sharing.
