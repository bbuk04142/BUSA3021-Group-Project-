# NME Persona 3 Feasibility Audit
## Step 2 — Persona 3 Data Requirements

### 1. Purpose

The purpose of Step 2 was to formally define the data requirements needed to answer Persona 3's three strategic workforce questions before assessing whether the National Mutual Economy (NME) data can satisfy them.

This creates a source-neutral requirements framework against which the structured NME datasets can be tested.

---

### 2. Why This Step Was Needed

Step 1 established what structured NME data currently exists.

However, assessing feasibility only by looking at available NME fields could create a source-driven bias: the analysis might be shaped around what the NME happens to provide rather than what Persona 3 actually needs.

Step 2 therefore separates:

- the supply side — what data the NME provides; from
- the demand side — what data Persona 3 requires.

This makes it possible to identify genuine data gaps rather than treating available variables as automatically sufficient.

---

### 3. Persona 3 Analytical Context

Persona 3 is a CME Workforce Development Adviser.

The three strategic questions require evidence relating to:

- CME scale and geographic distribution;
- industry and sector coverage;
- occupations;
- workforce shortages and shortage severity;
- projected workforce demand;
- recruitment and workforce-pressure drivers;
- training and qualification gaps;
- suitability and retention issues; and
- the feasibility and targeting of workforce partnerships or interventions.

The requirements were therefore designed to cover both CME context and workforce-pressure information.

---

### 4. Method

The three Persona 3 strategic questions were decomposed into individual data requirements.

Each requirement was documented with fields including:

- Requirement ID;
- Requirement name;
- Requirement group;
- definition;
- required granularity;
- whether the requirement is direct or derived;
- relevance to Q1;
- relevance to Q2;
- relevance to Q3;
- criticality;
- preferred join dimensions; and
- why the requirement is needed.

The requirements were intentionally defined without assigning NME availability.

For example, the existence of an NME Industry field did not cause Industry to be defined as available, and the absence of an Occupation field was not used at this stage to classify Occupation as missing.

Those judgements are reserved for the later feasibility audit.

---

### 5. Script

The requirements framework was generated using:

`persona3/NME/scripts/21_build_persona3_data_requirements.py`

The script creates the requirements specification and does not modify the existing structured NME datasets.

---

### 6. Output

The resulting requirements framework was saved as:

`persona3/NME/feasibility/02_persona3_data_requirements.csv`

A total of 21 requirements were defined.

#### CME Context

- R01 — CME Industry / Sector
- R02 — State / Territory
- R03 — CME Organisation Count
- R04 — Turnover / Revenue
- R05 — Assets
- R06 — Membership
- R07 — CME Employment

#### Workforce Structure

- R08 — Occupation
- R09 — Occupation × Industry Employment
- R10 — Occupation × Geography

#### Workforce Pressure

- R11 — Shortage Status
- R12 — Shortage Severity
- R13 — Projected Workforce Demand
- R14 — Recruitment Difficulty

#### Workforce Drivers

- R15 — Training / Qualification Gap
- R16 — Suitability Gap
- R17 — Retention / Staff Turnover

#### Integration / Decision Requirements

- R18 — Cross-sector Occupation Coverage
- R19 — Geographic Workforce Pressure
- R20 — Partnership / Intervention Feasibility
- R21 — Industry Classification Crosswalk

---

### 7. Requirement Distribution

The 21 requirements were grouped as follows:

| Requirement Group | Count |
|---|---:|
| CME Context | 7 |
| Workforce Structure | 3 |
| Workforce Pressure | 4 |
| Workforce Drivers | 3 |
| Integration / Decision | 4 |
| **Total** | **21** |

Criticality classification:

| Criticality | Count |
|---|---:|
| Critical | 10 |
| High | 9 |
| Medium | 2 |
| **Total** | **21** |

Question relevance:

- Q1: 17 requirements
- Q2: 16 requirements
- Q3: 21 requirements

---

### 8. Validation

The Step 2 generation process checked:

- total requirement count;
- requirement IDs;
- duplicate IDs;
- requirement groups;
- criticality values;
- Q1/Q2/Q3 relevance fields; and
- output schema.

The validation completed successfully with 21 unique requirements from R01 through R21.

---

### 9. Key Finding

Persona 3 requires substantially more than general CME financial or organisational information.

The analytical requirements span two broad evidence domains:

1. CME context and scale; and
2. workforce structure, pressure and drivers.

This distinction is important because a source may be highly useful for establishing CME exposure while still being insufficient for measuring workforce shortages or future workforce demand.

The requirements framework provides the basis for making that distinction systematically.

---

### 10. Important Interpretation

Step 2 does not state whether NME satisfies any requirement.

At this stage:

- R01 is a requirement, not an availability conclusion;
- R08 is a requirement, not automatically a missing-data conclusion;
- R20 may require derived evidence rather than a single direct field; and
- R21 represents an integration requirement that may become necessary when classifications differ across sources.

Availability and usability are assessed separately in Step 3.

---

### 11. Next Step

Step 3 compares the 21 Persona 3 requirements against the actual structured NME data.

The assessment examines:

1. whether the required variable exists;
2. whether it exists at the required granularity and coverage; and
3. whether it is usable for the relevant Persona 3 analytical question.

Requirements are then assessed using feasibility categories such as:

- FULL;
- PARTIAL;
- DERIVABLE; or
- MISSING.

This produces an evidence-based assessment of what the NME can and cannot contribute to Persona 3.

---

### Step 2 Status

**COMPLETE**

Output:

`persona3/NME/feasibility/02_persona3_data_requirements.csv`

Script:

`persona3/NME/scripts/21_build_persona3_data_requirements.py`
