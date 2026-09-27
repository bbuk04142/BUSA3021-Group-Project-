# NME Internal Analysis - Phase 4 Log

## Purpose

Turn validated NME results into question-specific CME-side evidence
and an explicit backlog for external workforce integration. No
workforce-pressure score or unverified crosswalk was created.

## Scripts run in order

1. `phase4_01_inspect_integration_dimensions.py` - compared the
   industry and state dimensions across five NME outputs.
2. `phase4_02_create_question_evidence_register.py` - documented
   NME contribution, grain, scope, boundary and external requirement
   for each Persona 3 question.
3. `phase4_03_create_mapping_backlog.py` - listed NME industry labels
   and state codes requiring external classification checks.
4. `phase4_04_create_team_handoff.py` - wrote the question-focused
   team guide and safeguards.

## Verified deliverables

- `outputs/phase4_question_evidence_register.csv`: 9 entries
  (Q1: 3; Q2: 2;
  Q3: 4).
  SHA-256: `7064901ad83e088365f374eb54a15cdf7ec6edd60fe482e6f652c5be9b54c1a5`
- `outputs/phase4_external_mapping_backlog.csv`: 27 review entries;
  19 industry labels marked UNMAPPED and eight state codes marked
  PENDING_EXTERNAL_CHECK.
  SHA-256: `3a37a9635cbb35cfc3ca296be95db882073b14e1ffa8c5d12a466740e24d41b6`
- `NME_Persona3_Internal_Analysis_Handoff.md`: question-level usage guidance.
  SHA-256: `f3b39075943e30f709c6c2003b6a9a9250bf72e42260c3a8cfc9999b3aa46e48`

## Decisions

- Keep the five-industry NME overview distinct from the 14-industry
  Top 100 count breakdown.
- Industry names shared between NME tables are diagnostic overlap,
  not an approved mapping to ABS or JSA classifications.
- Broader state totals and industry totals do not create a
  full-population State x Industry CME organisation table.
- The observed 28 State x Industry Top 100 values measure turnover,
  not CME counts or workforce pressure.
- Q2 depends primarily on external occupation, industry and
  shortage-driver evidence.
- For Q3, 'potentially affected' must not be reported as an
  observed affected-organisation count without a supported linkage.

## External integration gate

Before integration, verify industry definitions and mapping evidence,
state definitions, period alignment, occupation x industry and
occupation x geography coverage, join cardinality and unmatched
records. Preserve source scope and unresolved mappings.

## Next phase

Conduct final package-level checks across scripts, outputs, logs and
handoff guidance; then prepare the final team delivery summary.
