from pathlib import Path

print("=" * 108)
print("WCM PHASE 5 - STEP 09")
print("APPEND PHASE 5 TO MASTER PROCESS LOG")
print("=" * 108)

log_path = Path("persona3/WCM/logs/PROCESS_LOG.md")

if not log_path.exists():
    raise FileNotFoundError(
        f"Master process log not found: {log_path}"
    )

existing = log_path.read_text(encoding="utf-8")

phase_marker = "# Phase 5 — Persona 3 Feasibility Assessment"

print("\n[1] MASTER LOG CHECK")
print(f"Log: {log_path}")
print(f"Existing characters: {len(existing):,}")
print(
    "Phase 5 marker already present:",
    phase_marker in existing
)

if phase_marker in existing:
    raise RuntimeError(
        "Phase 5 section already exists. "
        "Stopped to prevent duplicate append."
    )

phase5_log = r'''

# Phase 5 — Persona 3 Feasibility Assessment

## Purpose

Phase 5 assessed how far the cleaned World Cooperative Monitor (WCM) data can directly support the three authoritative Persona 3 decision questions for the CME Workforce Development Adviser, Maya.

The purpose of this phase was not to answer the Persona 3 questions and not to perform the final cross-dataset workforce analysis. Instead, the phase systematically mapped each question to its required evidence, checked whether the cleaned WCM datasets contained that evidence, classified WCM availability and limitations, and identified requirements that must be supplied by NME and/or external Australian workforce datasets.

The authoritative Persona 3 questions used in this phase were:

**Q1:** Which Australian CME sectors and states face the greatest combined workforce pressure, considering occupation shortages, projected employment growth and the number and economic significance of CMEs operating in each sector?

**Q2:** Which occupations create the most widespread workforce risk across multiple CME sectors, and are these shortages primarily associated with training, suitability or employee-retention gaps?

**Q3:** Where should BCCM prioritise cross-CME workforce initiatives, based on shortage severity, geographic overlap, projected demand and the number of potentially affected organisations?

Economic significance was treated as a Q1 requirement. It was not treated as a Q3 requirement.

---

## Inputs

The principal WCM inputs were the validated cleaned datasets produced in Phase 4:

- `cleaned_data/wcm_top300_turnover_cleaned.csv`
- `cleaned_data/wcm_top300_turnover_gdp_per_capita_cleaned.csv`

Phase 5 also relied on the source-validation, extraction, data-quality and standardisation decisions established in Phases 1–4.

No external workforce dataset was inserted into the WCM feasibility outputs during this phase.

---

## Scripts Used

1. `scripts/phase5_01_inventory_persona3_data_requirements.py`
2. `scripts/phase5_02_assess_q1_feasibility.py`
3. `scripts/phase5_03_assess_q2_feasibility.py`
4. `scripts/phase5_04_assess_q3_feasibility.py`
5. `scripts/phase5_05_apply_overall_feasibility_rules.py`
6. `scripts/phase5_06_create_requirement_feasibility_matrix.py`
7. `scripts/phase5_07_create_question_feasibility_summary.py`
8. `scripts/phase5_08_final_feasibility_output_qa.py`
9. `scripts/phase5_09_write_phase5_process_log.py`

---

## Step 01 — Inventory Persona 3 Data Requirements

The first step inspected the cleaned WCM schemas and actual value coverage before assigning feasibility classifications.

The cleaned turnover dataset contained 300 rows and 26 columns. The cleaned turnover/GDP-per-capita dataset contained 300 rows and 18 columns.

WCM directly contained:

- organisation identity;
- country and world-region geography;
- broad WCM economic activity/sector information;
- organisation type;
- turnover;
- turnover/GDP-per-capita ranking measure;
- employee counts and associated metadata for a subset of organisations.

Three Australian organisations were present in each ranking:

- CBH Group;
- HCF;
- Capricorn Society.

Their WCM economic activities covered:

- Agriculture and food industries;
- Insurance;
- Wholesale and retail trade.

Direct schema checks found no WCM fields for:

- Australian state or territory;
- occupation identity or occupation code;
- occupation shortage;
- shortage severity;
- projected employment growth;
- projected workforce demand;
- training gaps;
- suitability gaps;
- employee-retention gaps.

This established that WCM contains useful CME-side organisational and economic context but does not directly contain the core Australian workforce variables required by Persona 3.

---

## Step 02 — Q1 Feasibility Assessment

Q1 was assessed against six core requirements.

### Requirement-level findings

**Australian CME sector — PARTIAL**

WCM contains broad economic-activity classifications for the three Australian Top 300 organisations. However, these organisations do not represent the complete Australian CME population, and WCM economic-activity categories are not equivalent to an Australian workforce/ANZSIC classification.

**Australian state/territory — MISSING**

WCM contains country and world-region fields but no Australian state or territory field.

**Occupation shortages — MISSING**

No occupation or occupation-shortage field is available.

**Projected employment growth — MISSING**

No employment-growth projection, workforce-demand projection or equivalent forecast field is available.

**Number of CMEs operating in each sector — NOT COMPARABLE**

WCM provides organisation identities, but the global Top 300 ranking cannot be used as the population count of Australian CMEs operating in each sector.

**Economic significance of CMEs — PARTIAL**

WCM provides turnover and turnover/GDP-per-capita ranking measures for three Australian ranked organisations. This gives limited economic-scale evidence but does not represent the complete Australian CME population.

The turnover/GDP-per-capita measure was treated as a contextual ranking measure and not as national GDP contribution.

### Q1 overall WCM feasibility

**PARTIAL**

WCM directly supports some core CME-side evidence, particularly broad economic activity and limited economic-significance evidence, but it cannot construct the combined workforce-pressure analysis required by Q1 without external data.

---

## Step 03 — Q2 Feasibility Assessment

Q2 requires occupation-level workforce-risk evidence and evidence about the drivers of shortages.

Direct checks found:

- no occupation identity;
- no occupation code;
- no occupation-shortage measure;
- no cross-sector occupation-risk linkage;
- no training-gap measure;
- no suitability-gap measure;
- no employee-retention-gap measure.

WCM does contain broad economic-activity information. However, this information provides sector context rather than direct occupation-risk evidence.

Employee-related WCM fields were also inspected. Employee counts and employee metadata do not measure employee retention, attrition, employee turnover rate or shortage cause. Therefore employee counts were not used as a proxy for employee-retention gaps.

### Methodology refinement during Step 03–05

The Step 03 assessment initially described the overall Q2 contribution provisionally as `PARTIAL` because WCM contained sector context.

This provisional interpretation was reviewed in Step 05 when a consistent question-level feasibility rule was defined for Q1, Q2 and Q3.

The revised rule distinguished **CORE analytical requirements** from **CONTEXT-only information**.

Under this rule, context-only evidence cannot raise an overall question classification from `MISSING` to `PARTIAL`.

For Q2, all six core requirements were `MISSING`. The only `PARTIAL` requirement was CME sector/economic activity, which was classified as `CONTEXT`.

Therefore the final Q2 classification was revised to:

**MISSING**

This was a methodology refinement rather than a change to the underlying WCM data.

---

## Step 04 — Q3 Feasibility Assessment

Q3 was assessed using its authoritative wording:

> Where should BCCM prioritise cross-CME workforce initiatives, based on shortage severity, geographic overlap, projected demand and the number of potentially affected organisations?

Economic significance was explicitly excluded from the Q3 requirement set.

### Requirement-level findings

**Shortage severity — MISSING**

WCM contains no workforce-shortage severity measure.

**Geographic overlap — PARTIAL**

WCM contains country and world-region geography. However, it contains no Australian state/territory or equivalent Australian subnational geography required to establish meaningful geographic overlap for the Persona 3 decision.

**Projected workforce demand — MISSING**

No workforce-demand projection, employment forecast or projected-growth field is available.

**Number of potentially affected organisations — NOT COMPARABLE**

WCM contains organisation identity, including three Australian Top 300 organisations. However, the global Top 300 ranking cannot represent the Australian CME population or the number of organisations potentially affected by a workforce issue.

**Cross-CME sector context — PARTIAL / CONTEXT**

WCM contains organisation and broad economic-activity information, but it does not link organisations or sectors to workforce pressure.

### Q3 overall WCM feasibility

**PARTIAL**

The partial classification is driven by limited direct support for the geographic requirement through country-level geography. WCM still cannot perform the required prioritisation analysis alone.

---

## Step 05 — Consistent Overall Feasibility Rules

A common rule was applied to all three questions to prevent inconsistent question-level classifications.

The classifications were defined as follows.

### AVAILABLE

WCM directly supports the core requirements needed to perform the question's intended analysis.

### PARTIAL

WCM cannot perform the full analysis, but directly supports at least one core analytical requirement needed to construct the question's result.

### MISSING

WCM does not directly support the core analytical requirements needed to construct the question's result. Context-only fields do not raise the overall classification to `PARTIAL`.

### NOT COMPARABLE

A related measure exists, but its population, scope, unit or meaning prevents it from being used as the required measure.

### DEFINITION MISMATCH

A similar field exists, but its definition does not match the concept required by the question.

The same overall rule produced:

| Question | Core requirements | Core requirements with direct WCM support | Overall WCM feasibility |
| --- | ---: | ---: | --- |
| Q1 | 6 | 2 | PARTIAL |
| Q2 | 6 | 0 | MISSING |
| Q3 | 4 | 1 | PARTIAL |

These classifications describe WCM's contribution only. They are not final feasibility classifications for the complete Persona 3 project.

---

## Step 06 — Requirement-Level Feasibility Matrix

A structured requirement-level handoff file was created:

`feasibility_results/wcm_persona3_requirement_feasibility.csv`

The output contained:

- 18 rows;
- 7 columns;
- Q1: 6 requirements;
- Q2: 7 requirements, including one context requirement;
- Q3: 5 requirements, including one context requirement.

The fields record:

- question ID;
- requirement;
- CORE or CONTEXT role;
- WCM classification;
- WCM evidence;
- limitation;
- external data needed.

Pre-write and reload validation passed.

The final requirement-level classification counts were:

### Q1

- MISSING: 3
- NOT COMPARABLE: 1
- PARTIAL: 2

### Q2

- MISSING: 6
- PARTIAL: 1

The single Q2 `PARTIAL` requirement is the context-only CME sector/economic-activity field.

### Q3

- MISSING: 2
- NOT COMPARABLE: 1
- PARTIAL: 2

The Q3 output was checked to ensure that economic significance had not been incorrectly introduced as a requirement.

---

## Step 07 — Question-Level Feasibility Summary

A second structured handoff file was created:

`feasibility_results/wcm_persona3_question_feasibility_summary.csv`

This file contains one row per Persona 3 question and summarises:

- overall WCM feasibility;
- WCM's role;
- direct WCM support;
- critical WCM gaps;
- external-data priorities;
- whether WCM can answer the question alone.

The final question-level result was:

| Question | Overall WCM feasibility | Can WCM answer alone? |
| --- | --- | --- |
| Q1 | PARTIAL | NO |
| Q2 | MISSING | NO |
| Q3 | PARTIAL | NO |

The Step 07 classifications were derived from the Step 06 requirement matrix using the same Step 05 overall classification rule rather than being independently assigned.

Reload validation confirmed that the saved output preserved the expected structure and content.

---

## Step 08 — Final Feasibility Output QA

The two Phase 5 outputs were jointly validated.

The following checks passed:

- both feasibility output files existed;
- requirement matrix shape was 18 × 7;
- question summary shape was 3 × 7;
- Q1, Q2 and Q3 were all represented;
- requirement roles were restricted to CORE and CONTEXT;
- classification values were within the approved classification domain;
- no missing cells were present;
- overall classifications could be independently recalculated from the requirement matrix;
- recalculated classifications exactly matched the question summary;
- Q1 = PARTIAL;
- Q2 = MISSING;
- Q3 = PARTIAL;
- WCM-alone answerability was `NO` for all three questions;
- Q2's only `PARTIAL` requirement was confirmed to be context-only;
- economic significance was not incorrectly treated as a Q3 requirement;
- the authoritative Q3 requirement set was preserved;
- employee counts were not treated as employee-retention evidence;
- requirement-level external-data needs were populated;
- question-level external-data priorities were populated.

Final Phase 5 feasibility-output QA result:

**PASS**

---

## Key Results

The final WCM-only question-level feasibility classifications are:

- **Q1 — PARTIAL**
- **Q2 — MISSING**
- **Q3 — PARTIAL**

WCM alone cannot answer any of the three Persona 3 questions.

Its main value for Persona 3 is limited CME-side/contextual evidence, including:

- organisation identity;
- broad economic activity;
- country/world-region geography;
- turnover and economic-scale context;
- selected Australian Top 300 organisation examples.

Its principal workforce-data gaps include:

- Australian state/territory geography;
- occupation identity/codes;
- occupation shortages;
- shortage severity;
- occupation-to-sector linkage;
- projected employment growth/workforce demand;
- training-gap evidence;
- suitability-gap evidence;
- employee-retention-gap evidence;
- representative counts of Australian CMEs by sector/location;
- linkage between workforce pressures and potentially affected Australian CME organisations.

---

## Problems Found and Methodological Issues

### 1. Q2 provisional overall classification required refinement

Step 03 initially treated broad sector information as sufficient for a provisional `PARTIAL` Q2 contribution.

Step 05 showed that this would mix contextual information with core analytical support.

A CORE-versus-CONTEXT distinction was therefore introduced and applied consistently across all questions.

Under the final rule, Q2 became `MISSING` because none of its six core requirements are directly supported by WCM.

### 2. Q3 requirement definition required explicit protection

The authoritative Persona 3 wording places economic significance in Q1, not Q3.

Phase 5 therefore explicitly protected Q3 from accidental inclusion of economic significance. This was checked again during output creation and final QA.

### 3. Organisation counts exist but are not population counts

WCM contains organisation identities, but the Top 300 is a global ranking rather than a complete Australian CME register.

Therefore WCM organisation counts were classified as `NOT COMPARABLE` where the Persona 3 question requires the number of Australian CMEs or potentially affected organisations.

### 4. Employee counts are not retention evidence

WCM employee counts describe organisation employment scale for a subset of organisations. They do not provide retention, attrition, employee turnover or shortage-driver evidence.

No retention inference was made from employee counts.

### 5. Country geography is insufficient for Australian subnational analysis

WCM country information provides limited geographic evidence, but it cannot establish Australian state/territory overlap.

This limitation is especially important for Q1 and Q3.

---

## Decisions Made

1. Use the authoritative Persona 3 Q1, Q2 and Q3 wording as the basis for feasibility assessment.

2. Keep economic significance as a Q1 requirement and exclude it from Q3.

3. Distinguish CORE analytical requirements from CONTEXT-only information.

4. Do not allow context-only information to raise a question from `MISSING` to `PARTIAL`.

5. Treat global Top 300 organisation counts as `NOT COMPARABLE` with Australian CME population counts.

6. Treat WCM broad economic activity as useful sector context but not as a substitute for occupation-level workforce data.

7. Do not interpret employee counts as retention evidence.

8. Do not infer Australian state/territory from country-level WCM geography.

9. Do not insert or assume external NME/JSA/ABS/workforce values during the WCM-only feasibility phase.

10. Preserve requirement-level and question-level feasibility as separate outputs so that detailed evidence and management-level summary can both be handed to the team.

---

## Outputs

Phase 5 produced:

- `feasibility_results/wcm_persona3_requirement_feasibility.csv`
- `feasibility_results/wcm_persona3_question_feasibility_summary.csv`

The requirement-level output contains the detailed evidence, limitation and external-data need for each Persona 3 requirement.

The question-level output provides the final WCM contribution summary for Q1, Q2 and Q3.

---

## Remaining Limitations and External Data Handoff

Phase 5 confirms that WCM is not a standalone dataset for Persona 3 workforce analysis.

The following evidence must be obtained from NME and/or appropriate Australian workforce datasets before the final Persona 3 analysis can be constructed:

- Australian CME population and sector distribution;
- Australian CME state/territory distribution;
- representative organisation counts by sector and/or location;
- Australian occupation names/codes;
- occupation-to-industry or occupation-to-sector linkage;
- current occupation shortage status and/or severity;
- projected employment growth or workforce demand;
- cross-sector occurrence of occupation shortages;
- training-related shortage drivers;
- suitability-related shortage drivers;
- employee-retention-related shortage drivers;
- linkage between workforce pressure, geography and affected CME sectors/organisations.

The exact coverage of these requirements by NME, JSA, ABS or other external sources must be validated separately. Phase 5 does not assume that any named external source contains a required field until that source is inspected.

---

## Phase 5 Conclusion

The WCM data package is suitable as a limited supporting source for Persona 3 but not as the primary workforce dataset.

The validated WCM contribution is:

- Q1: **PARTIAL**
- Q2: **MISSING**
- Q3: **PARTIAL**

WCM alone answers none of the three questions.

The WCM source has now been:

1. structurally inspected;
2. extraction-validated;
3. fully extracted for the selected ranking datasets;
4. data-quality validated;
5. cleaned and standardised without overwriting raw values;
6. assessed against the authoritative Persona 3 data requirements;
7. converted into structured feasibility handoff outputs;
8. subjected to final cross-output QA.

Phase 5 analytical and feasibility-output work is complete. The remaining Phase 5 closure actions are process-log verification and Git review/commit/push.

'''

updated = existing.rstrip() + "\n" + phase5_log.lstrip()

log_path.write_text(
    updated,
    encoding="utf-8",
)

print("\n[2] PHASE 5 LOG APPENDED")
print(f"Updated characters: {len(updated):,}")
print(f"Added characters:   {len(updated) - len(existing):,}")

# ------------------------------------------------------------
# Reload and validate
# ------------------------------------------------------------

reloaded = log_path.read_text(encoding="utf-8")

print("\n[3] RELOAD VALIDATION")

assert phase_marker in reloaded

assert reloaded.count(phase_marker) == 1

required_phrases = [
    "Q1 — PARTIAL",
    "Q2 — MISSING",
    "Q3 — PARTIAL",
    "CORE-versus-CONTEXT",
    "NOT COMPARABLE",
    "employee counts were not treated as employee-retention evidence",
    "economic significance was not incorrectly treated as a Q3 requirement",
    "wcm_persona3_requirement_feasibility.csv",
    "wcm_persona3_question_feasibility_summary.csv",
    "PHASE 5 FEASIBILITY OUTPUT QA",
    "WCM alone cannot answer any of the three Persona 3 questions",
    "The exact coverage of these requirements by NME, JSA, ABS or other external sources must be validated separately",
]

missing = [
    phrase
    for phrase in required_phrases
    if phrase not in reloaded
]

print(f"Phase 5 marker count: {reloaded.count(phase_marker)}")
print(f"Required phrases:     {len(required_phrases)}")
print(f"Missing phrases:      {len(missing)}")

if missing:
    print("\nMissing:")
    for phrase in missing:
        print(f"- {phrase}")
    raise AssertionError(
        "Phase 5 process-log validation failed."
    )

print("Phase 5 marker: PASS")
print("Required content: PASS")
print("Duplicate Phase 5 section: NONE — PASS")

print("\n[4] DATA PROTECTION")
print("- No raw WCM dataset modified.")
print("- No cleaned WCM dataset modified.")
print("- No feasibility CSV modified.")
print("- Only the master PROCESS_LOG.md was appended.")

print("\n" + "=" * 108)
print("STEP 09 PHASE 5 PROCESS LOG WRITE COMPLETE")
print("=" * 108)

print("\nNext closure action:")
print("- Verify the Phase 5 log section.")
print("- Then review WCM-only Git changes before staging.")
