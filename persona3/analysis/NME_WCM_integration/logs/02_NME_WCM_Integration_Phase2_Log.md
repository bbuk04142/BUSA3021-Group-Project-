# Persona 3 NME + WCM Integration — Phase 2 Log

## Purpose
Bring the two completed internal analyses together at the Persona 3
question level while retaining their separate grains and scopes.

## Inputs
- NME final analysis Master: 102 observations.
- WCM final analysis Master: 83 observations.
- NME question evidence register: Q1 3 entries, Q2 2, Q3 4.
- WCM question evidence register: Q1 PARTIAL, Q2 MISSING,
  Q3 PARTIAL; none of the questions is answered by WCM alone.

## Outputs
- `outputs/phase2_question_coverage_matrix.csv`: one row per question,
  separating supported CME-side context from unresolved workforce
  decisions and external-data needs.
- `outputs/phase2_citable_evidence_links.csv`: ten selected observations
  with source Master IDs, values, units, periods and PDF pages:
  six NME aggregate values and four WCM organisation values.

## Validation
- Three question rows, ten unique evidence-link IDs.
- Question coverage reconciled with both existing evidence registers.
- All ten linked values, metrics, units, periods and source pages
  reconciled with their original final analysis Masters.

## Decision boundary
- Q1 has CME economic and organisation-scale context, but combined
  Australian workforce pressure remains unanswered.
- Q2 has industry labels only; no occupation risk or shortage-driver
  conclusion is supported. PARTIAL_CONTEXT_ONLY means context, not
  a partial answer to the occupation or driver question.
- Q3 has sector/state CME context, but no defensible BCCM workforce
  priority or number of affected organisations.
- The two datasets were not numerically pooled, mapped by unverified
  labels, or turned into a workforce-pressure score.

## Next phase
Specify the precise external workforce datasets, variables and
classification/period checks required for Q1–Q3; distinguish
confirmed descriptive insight from hypotheses requiring new data.
