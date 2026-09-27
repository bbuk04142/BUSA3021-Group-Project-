from pathlib import Path
import csv

# Phase 4, Step 04: create a question-focused team handoff.
# Script location: persona3/analysis/NME_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
output_dir = analysis_dir / "outputs"
handoff_path = analysis_dir / "NME_Persona3_Internal_Analysis_Handoff.md"

if handoff_path.exists():
    raise FileExistsError(f"Handoff already exists: {handoff_path}")

def read_csv(filename):
    with (output_dir / filename).open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        return list(csv.DictReader(file))

evidence = read_csv("phase4_question_evidence_register.csv")
backlog = read_csv("phase4_external_mapping_backlog.csv")

if len(evidence) != 9 or len(backlog) != 27:
    raise ValueError("Unexpected register or backlog row count")

question_counts = {
    question: sum(row["Question"] == question for row in evidence)
    for question in ("Q1", "Q2", "Q3")
}
if question_counts != {"Q1": 3, "Q2": 2, "Q3": 4}:
    raise ValueError("Question evidence coverage changed")

text = """# Persona 3 - NME Internal Analysis Handoff

## Start with these files

- `outputs/phase2_industry_cme_context.csv`:
  five reported NME industry categories, with CME organisation count,
  turnover, assets and direct employment.
- `outputs/phase2_state_cme_context.csv`:
  eight states/territories with the same four kinds of context.
- `outputs/phase3_top100_industry_counts.csv`:
  14 detailed industries; counts sum to the Top 100.
- `outputs/phase3_top100_state_counts.csv`:
  eight state/territory counts; counts sum to the Top 100.
- `outputs/phase3_top100_state_industry_turnover.csv`:
  turnover for 28 observed Top 100 State x Industry combinations.
- `outputs/phase4_question_evidence_register.csv`:
  which NME output supports each question and what is still missing.
- `outputs/phase4_external_mapping_backlog.csv`:
  NME labels that require an evidenced external classification match.

All results here refer to FY2024-25 and retain their stated scopes.
See the phase logs for scripts, checks, decisions and source references.

## Q1 - Which sectors and states face combined workforce pressure?

NME provides separate industry-level and state-level CME scale and
economic context. The five-industry overview is not a complete
industry breakdown of all Australian CMEs. The NME Master does not
contain full-population State x Industry organisation counts.

The 28 State x Industry values are **Top 100 turnover only**. Use them
only as supplementary economic context for observed combinations.

To answer combined workforce pressure, obtain occupation shortages,
their geography, and projected employment demand from external
workforce sources. Validate industry classifications and periods
before any integration.

## Q2 - Which occupations create cross-sector risk and why?

NME supplies CME industry labels and limited scale context. It does
not show which occupations individual CMEs employ, which occupations
are in shortage, or whether shortages reflect training, suitability
or retention gaps.

Obtain occupation x industry evidence and shortage-driver evidence
externally. The NME industry mapping backlog is a review task, not
a completed crosswalk.

## Q3 - Where should BCCM prioritise initiatives?

NME provides CME counts and economic context separately by industry
and state. Top 100 results describe large CMEs within their restricted
scope. These can inform where to examine a workforce issue after
external shortage and projected-demand evidence is available.

**Organisation count is not the count of organisations affected by a
specific shortage.** Do not state an affected-organisation count without
evidence linking the occupation to the relevant CME organisations.

## Integration checks before any joined analysis

1. Specify the decision question, metric, grain, scope and period.
2. Verify the definition and coverage of the external workforce data.
3. Map NME industry labels to external industry codes with a documented
   rule and evidence. Same-looking labels alone are insufficient.
4. Verify state/territory definitions and reference periods.
5. Check whether occupation x industry and occupation x geography
   evidence supports the proposed combination. Separate marginal
   tables do not establish a joint industry x state x occupation cell.
6. Check join cardinality and preserve unmatched records. Do not fill
   unobserved Top 100 State x Industry pairs with zero.
7. Label potential exposure as a modelled or contextual estimate when
   the required linkage is supported; do not call it observed impact.

## Interpretation boundary

NME supports **CME presence, scale and economic significance**.
Workforce shortage, severity, projections and shortage drivers require
external evidence. Do not create a workforce-pressure score from NME
economic indicators alone.
"""

handoff_path.write_text(text, encoding="utf-8")
print(f"TEAM HANDOFF CREATED: {handoff_path}")
print(f"REGISTER ENTRIES: Q1={question_counts['Q1']}, "
      f"Q2={question_counts['Q2']}, Q3={question_counts['Q3']}")
print("MAPPING REVIEW ENTRIES: 27")
