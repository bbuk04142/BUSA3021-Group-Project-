from pathlib import Path
import pandas as pd
from datetime import datetime
import sys

# ============================================================
# STEP 7E
# Final NME Feasibility Audit Log
#
# Purpose:
#   Document the final Step 7 synthesis, evidence base,
#   validation results, final source role, limitations and
#   handoff into Step 8.
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"
LOG_DIR = ROOT / "logs"

STEP7A_FILE = FEAS_DIR / "07a_nme_final_feasibility_evidence.csv"
STEP7B_FILE = FEAS_DIR / "07b_nme_persona3_final_question_synthesis.csv"
STEP7C_FILE = FEAS_DIR / "07c_nme_overall_fitness_for_purpose.csv"
STEP7D_FILE = FEAS_DIR / "07_nme_final_feasibility_summary.csv"

OUTPUT_LOG = LOG_DIR / "07_NME_Final_Feasibility_Summary_Log.md"

required_files = [
    STEP7A_FILE,
    STEP7B_FILE,
    STEP7C_FILE,
    STEP7D_FILE,
]

missing = [str(p) for p in required_files if not p.exists()]

if missing:
    print("ERROR — required Step 7 files missing:")
    for p in missing:
        print(" -", p)
    sys.exit(1)

# ------------------------------------------------------------
# Read final Step 7 outputs
# ------------------------------------------------------------

step7a = pd.read_csv(STEP7A_FILE, keep_default_na=False)
step7b = pd.read_csv(STEP7B_FILE, keep_default_na=False)
step7c = pd.read_csv(STEP7C_FILE, keep_default_na=False)
step7d = pd.read_csv(STEP7D_FILE, keep_default_na=False)

# ------------------------------------------------------------
# Extract final conclusions
# ------------------------------------------------------------

q_status = dict(
    zip(
        step7b["Question_ID"],
        step7b["Final_NME_Feasibility"]
    )
)

expected_q_status = {
    "Q1": "PARTIAL",
    "Q2": "NOT FEASIBLE",
    "Q3": "PARTIAL",
}

q_status_pass = (q_status == expected_q_status)

final_decision_rows = step7c[
    step7c["Assessment_Area"]
    == "Final Fitness-for-Purpose Decision"
]

final_decision = (
    final_decision_rows["Final_Assessment"].iloc[0]
    if len(final_decision_rows) == 1
    else ""
)

final_decision_pass = (
    final_decision
    == "RETAIN AND CURATE FOR INTEGRATION"
)

summary_areas_expected = [
    "Overall NME Role",
    "Q1",
    "Q2",
    "Q3",
    "Joinability",
    "External Data Dependency",
    "Integration Dependency",
    "Final Fitness for Purpose",
]

summary_structure_pass = (
    step7d["Summary_Area"].tolist()
    == summary_areas_expected
)

evidence_count_pass = (
    len(step7a) == 23
)

overall_pass = all(
    [
        q_status_pass,
        final_decision_pass,
        summary_structure_pass,
        evidence_count_pass,
    ]
)

# ------------------------------------------------------------
# Build markdown log
# ------------------------------------------------------------

log_text = f"""# Step 7 — NME Final Feasibility Summary Log

## Purpose

Step 7 consolidated the validated findings from the earlier NME feasibility work into a final Business Analyst assessment of how the National Mutual Economy (NME) data can and cannot support Persona 3.

This step did not collect new external data, introduce new feasibility classifications, or expand the source scope. It synthesised already validated evidence from Steps 3–6 and converted it into a final source-level fitness-for-purpose decision.

---

## Persona 3 Strategic Questions

### Q1
Which Australian CME sectors and states face the greatest combined workforce pressure, considering occupation shortages, projected employment growth and the number and economic significance of CMEs operating in each sector?

Final NME feasibility: **PARTIAL**

NME supports the CME exposure side of the question, including:
- industry / sector context
- state / territory context
- CME organisation count
- turnover / revenue and broader economic scale
- CME employment context

NME does not provide the core workforce-pressure evidence needed to independently answer Q1, including:
- occupation shortage status
- shortage severity
- projected workforce demand
- geographic workforce pressure
- a standard industry classification crosswalk

Final interpretation:
NME can show where CME organisations and economic activity are concentrated, but CME concentration must not be interpreted as evidence of workforce pressure.

---

### Q2
Which occupations create the most widespread workforce risk across multiple CME sectors, and are these shortages primarily associated with training, suitability or employee-retention gaps?

Final NME feasibility: **NOT FEASIBLE using NME alone**

NME does not provide the occupation-level analytical spine required for Q2, including:
- general occupation structure
- occupation-by-industry employment
- occupation shortage status
- shortage severity
- cross-sector occupation coverage
- training / qualification gaps
- suitability gaps
- employee-retention gaps

Leadership-role information in NME must not be treated as a general occupation dataset.

Final interpretation:
Q2 requires external occupation-level workforce evidence as the primary analytical source. NME may only provide supporting CME sector, employment and economic context after workforce risks have been identified externally.

---

### Q3
Where should BCCM prioritise cross-CME workforce initiatives, based on shortage severity, geographic overlap, projected demand and the number of potentially affected organisations?

Final NME feasibility: **PARTIAL**

NME contributes:
- CME geographic context
- organisation count
- organisational scale
- economic context
- selected employment context

NME does not independently provide:
- shortage severity
- occupation-level geographic overlap
- projected workforce demand
- cross-sector occupation coverage
- complete intervention-feasibility evidence

Important interpretation control:
NME organisation counts represent CME scale. They do not directly represent the number of organisations affected by a specific workforce shortage.

Potentially affected organisations can only be estimated after external workforce risk is mapped to compatible CME industry and geographic categories.

---

## Overall Analytical Role of NME

NME should be treated primarily as a:

**CME exposure, scale, geography and economic-context source**

It should not be treated as a standalone:

**workforce-pressure source**

NME is therefore valuable for identifying where CME organisations, employment and economic activity are concentrated, while the actual workforce-risk layer must be supplied by external workforce evidence.

---

## Key Strengths

Validated strengths of NME include:

- industry / sector information
- state / territory information
- CME organisation counts
- turnover / revenue
- assets
- membership
- employment context
- organisation and economic scale

These variables are useful for measuring CME exposure, relative scale and potential intervention reach.

---

## Key Limitations

NME does not provide several core workforce variables required by Persona 3:

- occupation dimension
- occupation-by-industry employment
- occupation-by-geography
- shortage status
- shortage severity
- projected workforce demand
- training / qualification gaps
- suitability gaps
- retention / staff turnover gaps
- cross-sector occupation coverage
- geographic workforce pressure
- standard industry classification crosswalk

Intervention / partnership feasibility is only partially supported.

---

## Joinability Position

The Step 4 audit found that NME joins are usable with controls rather than unrestricted.

Important join risks include:

- one-to-many relationships
- repeated higher-level measures after joins
- scope differences between broader CME datasets and Top100-only datasets
- inconsistent industry naming
- incomplete explicit period fields
- organisation overlap that is not always complete

Therefore, later curation and analysis must preserve:

- dataset grain
- scope
- time context
- join keys
- duplication controls

Higher-level state or industry measures must not be naively summed after one-to-many joins.

---

## External Data Dependency

Step 6 identified:

- **13 unique external-data gaps**
- **7 CRITICAL**
- **5 HIGH**
- **1 MEDIUM**

The CRITICAL gaps form the main workforce and integration spine:

- occupation
- occupation-by-industry employment
- occupation-by-geography
- shortage status
- shortage severity
- projected workforce demand
- industry classification crosswalk

The external-data workstream should therefore be driven by the Step 6 gap register rather than by open-ended data searching.

---

## Integration Dependency

A controlled industry classification crosswalk is required before NME industry data are joined to external workforce datasets.

NME sector labels vary across datasets, so direct label matching should not be assumed to be analytically safe.

---

## Final Fitness-for-Purpose Decision

**RETAIN AND CURATE FOR INTEGRATION**

NME is insufficient as a standalone workforce-analysis source but is important as the internal CME context layer for Persona 3.

The validated role of NME is to provide CME-side:

- exposure
- geography
- scale
- organisation context
- economic significance
- employment context

The workforce-pressure layer must be added later through external data.

---

## Step 7 Outputs

Step 7 produced the following validated outputs:

1. `07a_nme_final_feasibility_evidence.csv`
   - consolidated 23 validated evidence items

2. `07b_nme_persona3_final_question_synthesis.csv`
   - final Q1 / Q2 / Q3 NME feasibility synthesis

3. `07c_nme_overall_fitness_for_purpose.csv`
   - final source-level role and fitness-for-purpose assessment

4. `07_nme_final_feasibility_summary.csv`
   - concise final NME feasibility summary

5. `07_NME_Final_Feasibility_Summary_Log.md`
   - final Step 7 audit and decision log

---

## Validation Summary

- Step 7A evidence count = 23: {'PASS' if evidence_count_pass else 'FAIL'}
- Q1 final status = PARTIAL: {'PASS' if q_status.get('Q1') == 'PARTIAL' else 'FAIL'}
- Q2 final status = NOT FEASIBLE: {'PASS' if q_status.get('Q2') == 'NOT FEASIBLE' else 'FAIL'}
- Q3 final status = PARTIAL: {'PASS' if q_status.get('Q3') == 'PARTIAL' else 'FAIL'}
- Final source decision = RETAIN AND CURATE FOR INTEGRATION: {'PASS' if final_decision_pass else 'FAIL'}
- Final summary structure validated: {'PASS' if summary_structure_pass else 'FAIL'}

Overall Step 7 validation: **{'PASS' if overall_pass else 'FAIL'}**

---

## Next Step

Proceed to **Step 8 — Final Internal Dataset Curation**.

Step 8 will not delete the wider NME extraction, feasibility, scripts or validation history.

Instead, it will select and prepare only the NME datasets that are actually useful for Persona 3 analysis and later integration.

The wider NME files remain as the audit and reproducibility layer, while Step 8 will begin creating the smaller analysis-ready layer required for team use.

"""

LOG_DIR.mkdir(
    parents=True,
    exist_ok=True
)

OUTPUT_LOG.write_text(
    log_text,
    encoding="utf-8"
)

# ------------------------------------------------------------
# Console output
# ------------------------------------------------------------

print()
print("=" * 100)
print("STEP 7E — FINAL NME FEASIBILITY AUDIT LOG")
print("=" * 100)

print()
print("Validation:")

print(
    "Step 7A evidence count = 23:",
    "PASS" if evidence_count_pass else "FAIL"
)

print(
    "Q1/Q2/Q3 final statuses preserved:",
    "PASS" if q_status_pass else "FAIL"
)

print(
    "Final RETAIN AND CURATE decision preserved:",
    "PASS" if final_decision_pass else "FAIL"
)

print(
    "Final Step 7 summary structure preserved:",
    "PASS" if summary_structure_pass else "FAIL"
)

print()
print(
    "STEP 7E VALIDATION:",
    "PASS" if overall_pass else "FAIL"
)

print()
print("Output:")
print(OUTPUT_LOG)

print()
print(
    "STEP 7 STATUS:",
    "COMPLETE" if overall_pass else "INCOMPLETE"
)

print()
print(
    "NEXT: Review Git changes and selectively commit only "
    "the Step 7 scripts, feasibility outputs and final audit log."
)

if not overall_pass:
    sys.exit(1)

