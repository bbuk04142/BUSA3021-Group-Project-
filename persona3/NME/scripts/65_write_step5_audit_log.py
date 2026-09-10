from pathlib import Path
from datetime import datetime
import pandas as pd
import sys

# ============================================================
# STEP 5E
# NME Persona 3 Question Feasibility Audit Log
#
# Purpose:
#   Record the complete Step 5 process, evidence, validation,
#   final judgements, limitations and outputs for Persona 3
#   Q1/Q2/Q3 feasibility.
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"
LOG_DIR = ROOT / "logs"

FINAL_FILE = FEAS_DIR / "05_nme_persona3_question_feasibility.csv"
OUTPUT_LOG = LOG_DIR / "05_NME_Persona3_Question_Feasibility_Log.md"

if not FINAL_FILE.exists():
    print(f"ERROR — final Step 5 file not found: {FINAL_FILE}")
    sys.exit(1)

final_df = pd.read_csv(FINAL_FILE)

expected_statuses = {
    "Q1": "PARTIAL",
    "Q2": "NOT FEASIBLE",
    "Q3": "PARTIAL",
}

actual_statuses = dict(
    zip(
        final_df["Question_ID"],
        final_df["NME_Final_Feasibility"],
    )
)

if actual_statuses != expected_statuses:
    print("ERROR — unexpected final Step 5 status mapping:")
    print(actual_statuses)
    sys.exit(1)

LOG_DIR.mkdir(parents=True, exist_ok=True)

log_text = """# NME Persona 3 Question Feasibility Audit Log

## Step

Step 5 — Persona 3 Q1/Q2/Q3 Feasibility Test

## Objective

Assess how far the National Mutual Economy (NME) Report 2026 can support each of Persona 3's three final strategic workforce questions, using only previously validated NME evidence from Steps 1–4.

This step does not determine whether the Persona 3 questions are feasible overall. It determines whether NME alone can provide the evidence required to answer them and identifies the role NME can play in the later integrated analysis.

---

## Source-of-Truth Questions

### Q1

Which Australian CME sectors and states face the greatest combined workforce pressure, considering occupation shortages, projected employment growth and the number and economic significance of CMEs operating in each sector?

### Q2

Which occupations create the most widespread workforce risk across multiple CME sectors, and are these shortages primarily associated with training, suitability or employee-retention gaps?

### Q3

Where should BCCM prioritise cross-CME workforce initiatives, based on shortage severity, geographic overlap, projected demand and the number of potentially affected organisations?

---

## Method

Step 5 used the validated outputs from:

- Step 2 — Persona 3 Data Requirements
- Step 3 — NME Granularity and Coverage Audit
- Step 4 — NME Joinability Audit

The process for each question was:

1. Map the final question wording to relevant R01–R21 data requirements.
2. Extract the verified Step 3 status for each requirement.
3. Identify NME datasets that provide direct, supporting or contextual evidence.
4. Reuse Step 4 joinability findings where relevant.
5. Separate direct analytical support from contextual value.
6. Apply a reviewed Business Analyst judgement to assign the final question-level feasibility status.

Final question-level feasibility was not generated using a simple numerical threshold. The judgement considered whether NME contained the core analytical spine required to answer the actual business question.

---

# Q1 Feasibility

## Final Status

**PARTIAL**

## Key Finding

NME provides a meaningful CME exposure and scale layer for Q1, including:

- CME Industry / Sector
- State / Territory
- CME organisation count
- Turnover / revenue
- CME employment

However, NME does not provide the core workforce-pressure indicators required to determine combined workforce pressure, including:

- shortage status
- shortage severity
- projected workforce demand
- geographic workforce pressure
- an explicit industry classification crosswalk

## NME Role

NME should be used as the internal CME exposure and scale layer for later integration with external workforce-pressure data.

## Joinability Evidence

Relevant Step 4 joins:

- J03 — State Overview ↔ State Top100 Summary
- J04 — State Overview ↔ State × Industry Turnover
- J05 — Industry Overview ↔ Industry × State Turnover

These joins remain CONDITIONAL because of scope differences, one-to-many relationships and repeated higher-level measures.

---

# Q2 Feasibility

## Final Status

**NOT FEASIBLE — NME alone**

## Key Finding

NME does not provide the occupation-level analytical spine required by Q2.

The following requirements are missing:

- occupation
- occupation × industry employment
- shortage status
- shortage severity
- training / qualification gap
- suitability gap
- retention / staff turnover
- cross-sector occupation coverage
- industry classification crosswalk

No NME dataset was classified as PRIMARY evidence for Q2.

NME still provides supporting CME sector, organisation-scale, economic-significance and broad employment context.

## NME Role

NME may be used after external occupation and shortage analysis to interpret the significance of identified workforce risks across CME sectors.

It is not the primary analytical source for Q2.

## Important Interpretation

NOT FEASIBLE means NME alone cannot answer Q2.

It does not mean Persona 3 Q2 itself is infeasible once appropriate external workforce data are added.

## Joinability Evidence

Relevant Step 4 joins:

- J05 — Industry Overview ↔ Industry × State Turnover
- J06 — Industry Leading Organisations ↔ State Leading Organisations

Both remain CONDITIONAL.

J06 also confirms that organisation and industry integration requires explicit controls because matched organisation records do not always have consistent industry labels.

---

# Q3 Feasibility

## Final Status

**PARTIAL**

## Key Finding

NME provides the CME-side geography and organisation-scale layer required for prioritisation, including:

- State / Territory
- CME organisation counts
- state-level and state × industry CME economic context
- organisation-level geographic context

However, the key workforce-pressure factors required by Q3 are missing, including:

- occupation × geography
- shortage status
- shortage severity
- projected workforce demand
- cross-sector occupation coverage
- geographic workforce pressure
- industry classification crosswalk

Partnership / intervention feasibility is only PARTIAL.

## NME Role

NME can identify where CME organisations and economic activity are concentrated.

External workforce data are required to determine whether those locations actually face severe, overlapping or growing workforce pressure.

## Potentially Affected Organisations Limitation

NME organisation counts do not directly identify the number of organisations affected by a workforce shortage.

The number of potentially affected organisations can only be estimated after external workforce risk is mapped to compatible CME industry and geographic categories.

## Joinability Evidence

Relevant Step 4 joins:

- J03 — State Overview ↔ State Top100 Summary
- J04 — State Overview ↔ State × Industry Turnover
- J05 — Industry Overview ↔ Industry × State Turnover
- J06 — Industry Leading Organisations ↔ State Leading Organisations

All remain CONDITIONAL.

---

# Consolidated Final Result

| Question | Final NME Feasibility | NME Role |
|---|---|---|
| Q1 | PARTIAL | CME exposure, scale, economic significance and geographic context |
| Q2 | NOT FEASIBLE | Supporting sector / organisation / employment context only |
| Q3 | PARTIAL | CME geography, organisation scale and prioritisation context |

---

# Overall Step 5 Conclusion

NME is not a standalone workforce-pressure dataset.

Its strongest value for Persona 3 is as an internal CME context layer that describes:

- where CME activity is located
- how many organisations operate across relevant areas
- economic significance
- broad employment exposure
- selected state and industry structure

NME does not provide the occupation-level workforce shortage, workforce projection, shortage-driver or workforce-pressure evidence required to independently answer Persona 3's strategic workforce questions.

Therefore, later analysis must integrate NME with external workforce sources.

---

# Controls and Limitations Preserved

The following controls must remain in later analysis:

1. Top100 datasets must not be interpreted as representing the entire Australian CME population.
2. Historical employment change must not be treated as projected workforce demand.
3. Financial turnover must not be confused with employee turnover / retention.
4. Leadership roles must not be treated as a general occupation dataset.
5. NME organisation counts are not equivalent to potentially affected organisations.
6. One-to-many joins must not be used to sum repeated higher-level measures.
7. Industry naming differences require an explicit crosswalk before external integration.
8. Conditional Step 4 joins remain conditional in subsequent analysis.

---

# Step 5 Outputs

## Q1

- `feasibility/05a_q1_requirement_evidence.csv`
- `feasibility/05b_q1_dataset_evidence.csv`
- `feasibility/05b_q1_joinability_evidence.csv`
- `feasibility/05c_q1_final_feasibility.csv`

## Q2

- `feasibility/05d_q2_requirement_evidence.csv`
- `feasibility/05e_q2_context_dataset_evidence.csv`
- `feasibility/05e_q2_integration_join_evidence.csv`
- `feasibility/05f_q2_final_feasibility.csv`

## Q3

- `feasibility/05g_q3_requirement_evidence.csv`
- `feasibility/05h_q3_dataset_evidence.csv`
- `feasibility/05h_q3_joinability_evidence.csv`
- `feasibility/05i_q3_final_feasibility.csv`

## Consolidated

- `feasibility/05_nme_persona3_question_feasibility.csv`

---

# Step 5 Scripts

- `scripts/55_extract_q1_requirement_evidence.py`
- `scripts/56_audit_q1_dataset_joinability_evidence.py`
- `scripts/57_build_q1_final_feasibility.py`
- `scripts/58_extract_q2_requirement_evidence.py`
- `scripts/58a_check_q2_requirement_name_mismatch.py`
- `scripts/59_audit_q2_context_integration_evidence.py`
- `scripts/60_build_q2_final_feasibility.py`
- `scripts/61_extract_q3_requirement_evidence.py`
- `scripts/62_audit_q3_dataset_joinability_evidence.py`
- `scripts/63_build_q3_final_feasibility.py`
- `scripts/64_build_step5_consolidated_feasibility.py`
- `scripts/64a_inspect_final_feasibility_schemas.py`

---

# Validation Outcome

Q1 final feasibility: PASS

Q2 final feasibility: PASS

Q3 final feasibility: PASS

Consolidated Q1/Q2/Q3 feasibility: PASS

**STEP 5 STATUS: COMPLETE**

---

# Next Step

Step 6 — External Data Gap Register

The next step will convert the missing and partial NME requirements into explicit external-data specifications.

The objective is not to immediately search for every possible external dataset.

Instead, Step 6 will define exactly:

- what data is missing
- why it is required
- which Persona 3 question depends on it
- required granularity
- likely join keys
- priority / criticality
- potential external source category
- integration risks

This gap register will guide the later external workforce-data harvesting process.
"""

OUTPUT_LOG.write_text(
    log_text,
    encoding="utf-8",
)

print()
print("=" * 78)
print("STEP 5E — STEP 5 AUDIT LOG")
print("=" * 78)

print()
print("Final statuses:")
for qid in ["Q1", "Q2", "Q3"]:
    print(f"{qid}: {actual_statuses[qid]}")

print()
print("STEP 5 STATUS: COMPLETE")
print()
print("Output:")
print(OUTPUT_LOG)
print()
print("NEXT: Inspect Git status before staging.")
