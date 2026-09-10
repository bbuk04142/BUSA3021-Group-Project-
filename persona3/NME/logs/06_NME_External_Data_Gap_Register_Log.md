# NME External Data Gap Register Audit Log

## Step

Step 6 — External Data Gap Register

## Objective

Translate the limitations identified in the NME Report 2026
feasibility assessment into an explicit and traceable set of
external-data requirements for Persona 3.

This step remains part of the NME internal workstream.

It does not search for, select, approve or harvest external
datasets.

Instead, it defines what evidence is missing from NME, why it
is required, what analytical grain is needed, how it may later
connect to NME, and how important each gap is to the three
Persona 3 questions.

---

## Source Evidence

Step 6 is based on validated outputs from:

- Step 2 — Persona 3 Data Requirements
- Step 3 — NME Granularity and Coverage Audit
- Step 4 — NME Joinability Audit
- Step 5 — Persona 3 Q1/Q2/Q3 Feasibility Test

No new external data were used in Step 6.

---

# Step 6A — Candidate Gap Extraction

Step 6A extracted only requirements that were MISSING or
PARTIAL in NME and that were required by the final Persona 3
questions.

Results:

- Q1 candidate gaps: 5
- Q2 candidate gaps: 9
- Q3 candidate gaps: 9
- Question-level candidate rows: 23
- Unique requirements: 13

R20 Partnership / Intervention Feasibility was the only
PARTIAL requirement.

All other retained gaps were MISSING.

R14 Recruitment Difficulty was intentionally excluded because
the final Q2 wording specifically focuses on training,
suitability and employee-retention gaps.

---

# Step 6B — Consolidated Gap Register

The 23 question-level candidate rows were consolidated into
13 unique requirement-level gaps.

## Final Gap IDs

- G01 — Occupation
- G02 — Occupation × Industry Employment
- G03 — Occupation × Geography
- G04 — Shortage Status
- G05 — Shortage Severity
- G06 — Projected Workforce Demand
- G07 — Training / Qualification Gap
- G08 — Suitability Gap
- G09 — Retention / Staff Turnover
- G10 — Cross-sector Occupation Coverage
- G11 — Geographic Workforce Pressure
- G12 — Partnership / Intervention Feasibility
- G13 — Industry Classification Crosswalk

Repeated requirements were preserved as one gap with multiple
related Persona 3 questions.

Examples:

- G04 supports Q1, Q2 and Q3
- G05 supports Q1, Q2 and Q3
- G13 supports Q1, Q2 and Q3

---

# Step 6C — Sourcing Specification

Each gap was translated into a minimum sourcing
specification.

The specification includes:

- required analytical grain
- required geography
- required time coverage
- minimum required fields
- likely join keys
- integration dependencies
- sourcing objective

These specifications describe what later external evidence
must look like.

They do not identify or approve a preferred external dataset.

Important controls include:

- Occupation × Industry data require occupation and industry
  identifiers plus an employment/exposure measure.
- Occupation × Geography requires at least state/territory
  compatibility.
- Workforce projections must be forward-looking.
- Employee turnover must remain distinct from NME financial
  turnover.
- Industry mapping requires a controlled crosswalk between
  external classifications and NME CME sector labels.

---

# Step 6D — Priority, Dependency and Integration Risk

## CRITICAL

- G01 Occupation
- G02 Occupation × Industry Employment
- G03 Occupation × Geography
- G04 Shortage Status
- G05 Shortage Severity
- G06 Projected Workforce Demand
- G13 Industry Classification Crosswalk

## HIGH

- G07 Training / Qualification Gap
- G08 Suitability Gap
- G09 Retention / Staff Turnover
- G10 Cross-sector Occupation Coverage
- G11 Geographic Workforce Pressure

## MEDIUM

- G12 Partnership / Intervention Feasibility

---

# Source Mode

## Direct External Evidence

Ten gaps require direct external evidence later.

## Derived Analytics

- G10 Cross-sector Occupation Coverage
- G11 Geographic Workforce Pressure

These should be derived after their prerequisite workforce
data are obtained rather than assuming that one external
dataset must contain the complete analytical measure.

## Supplementary Evidence

- G12 Partnership / Intervention Feasibility

This is downstream decision-support evidence.

---

# Dependency Order

## Foundation

- G01 Occupation
- G13 Industry Classification Crosswalk

## Core Workforce Evidence

- G02 Occupation × Industry Employment
- G03 Occupation × Geography
- G04 Shortage Status
- G05 Shortage Severity
- G06 Projected Workforce Demand

## Shortage Driver Evidence

- G07 Training / Qualification Gap
- G08 Suitability Gap
- G09 Retention / Staff Turnover

## Derived Analytics

- G10 Cross-sector Occupation Coverage
- G11 Geographic Workforce Pressure

## Decision Support

- G12 Partnership / Intervention Feasibility

---

# Key Integration Risks

1. External industry classifications may not align directly
   with NME CME industry labels.
2. Industry mapping therefore requires an explicit crosswalk.
3. Occupation identifiers must remain consistent across
   employment, shortage, driver and projection datasets.
4. Geographic labels must be standardised before state-level
   integration.
5. Different datasets may refer to different time periods.
6. Derived pressure measures must not combine incompatible
   definitions or periods.
7. NME Top100 scope must not be interpreted as full-CME
   coverage.
8. NME organisation counts must not automatically be treated
   as the number of organisations affected by a workforce
   shortage.

---

# Final Interpretation

NME provides the internal CME context layer but does not
provide the occupation-level workforce evidence needed to
fully answer Persona 3's strategic questions.

The final Step 6 register therefore specifies:

- what is missing from NME
- which question requires it
- required analytical grain
- required geography
- required fields
- likely integration keys
- source/derivation mode
- dependency order
- priority
- integration risk

No specific external source or dataset has been selected in
this step.

---

# Step 6 Outputs

## Feasibility Outputs

- `feasibility/06a_external_gap_candidates.csv`
- `feasibility/06b_consolidated_external_gap_register.csv`
- `feasibility/06c_external_data_sourcing_specifications.csv`
- `feasibility/06d_external_gap_priority_risk.csv`
- `feasibility/06_nme_external_data_gap_register.csv`

## Scripts

- `scripts/66_extract_external_gap_candidates.py`
- `scripts/67_build_consolidated_external_gap_register.py`
- `scripts/68_define_external_data_sourcing_specs.py`
- `scripts/69_prioritise_external_data_gaps.py`
- `scripts/70_finalize_external_gap_register.py`

---

# Validation Outcome

- 13 unique external-data gaps preserved: PASS
- 12 MISSING + 1 PARTIAL preserved: PASS
- Q1 dependency count = 5: PASS
- Q2 dependency count = 9: PASS
- Q3 dependency count = 9: PASS
- Priority structure preserved: PASS
- G10/G11 remain derived: PASS
- G12 remains supplementary: PASS
- G01/G13 remain foundation dependencies: PASS
- Foundation prerequisite values preserved as literal None: PASS

**STEP 6 VALIDATION: PASS**

**STEP 6 STATUS: COMPLETE**

---

# Next Step

Step 7 — NME Final Feasibility Summary

Step 7 will synthesise:

- what NME provides
- what NME cannot provide
- NME support for Q1/Q2/Q3
- major granularity limitations
- major joinability limitations
- external-data gaps identified in Step 6
- the correct role of NME in later integrated analysis

Step 7 is a synthesis step, not a new data-discovery exercise.
