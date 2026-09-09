# Step 3 — NME Granularity and Coverage Audit Log

## 1. Purpose

This step evaluated whether the structured National Mutual Economy (NME) 2026 data can satisfy the specific data requirements of Persona 3 — the CME Workforce Development Adviser.

The purpose was not simply to check whether a related variable appears somewhere in the NME data. Each requirement was assessed at three levels:

1. whether the required variable or analytical concept exists;
2. whether it exists at the granularity required for Persona 3 analysis; and
3. whether the available NME evidence is sufficient to support the intended analytical use.

This provides an evidence-based boundary between what NME can support directly and what must later be obtained from external workforce data.

---

## 2. Inputs

Step 3 used the outputs created in the previous feasibility steps.

### Step 1 input

`persona3/NME/feasibility/01_nme_dataset_inventory.csv`

This inventory identified the 22 structured CSV datasets available from the completed NME extraction work.

Dataset areas:

- Employment: 6 CSV datasets
- Industry: 6 CSV datasets
- State: 5 CSV datasets
- Superannuation: 2 CSV datasets
- Top 100: 3 CSV datasets

Total: 22 structured CSV datasets.

### Step 2 input

`persona3/NME/feasibility/02_persona3_data_requirements.csv`

This defined 21 source-neutral data requirements for Persona 3 before judging whether NME could satisfy them.

The requirements were grouped into:

- CME Context
- Workforce Structure
- Workforce Pressure
- Workforce Drivers
- Integration / Decision

---

## 3. Audit Method

The audit was deliberately evidence-based rather than assumption-based.

### Step 3A — Detailed Schema Inspection

All 22 structured NME CSV datasets were inspected to establish their actual schemas and available fields.

Output:

`persona3/NME/feasibility/03a_nme_detailed_schema_inspection.csv`

The inspection covered:

- 22 CSV datasets
- 143 columns

The existing structured NME datasets were treated as read-only inputs and were not modified.

This schema inspection provided the starting evidence for the requirement-by-requirement audit.

### Step 3B — Requirement-Level Inspection

Each requirement from R01 to R21 was then inspected individually.

Separate evidence files were generated so that each final feasibility judgement can be traced back to the structured NME data.

The audit did not automatically assign the final status. Script outputs were inspected and the final classification was assigned only after reviewing the evidence for each requirement.

---

## 4. Classification Rules

Four possible statuses were defined.

### FULL

The required variable or analytical concept is directly available at a granularity that materially supports the Persona 3 requirement.

FULL does not mean that every possible granularity or scope is available. Any important limitations are recorded separately.

### PARTIAL

NME provides material support for part of the requirement, but does not provide all information required to satisfy the complete decision need.

### DERIVABLE

The requirement is not directly provided as a source field, but can be defensibly calculated from verified NME variables without introducing unsupported external assumptions.

### MISSING

The requirement itself cannot be directly obtained or defensibly derived from NME alone.

Related contextual variables may still exist. Their existence does not change the requirement to PARTIAL unless they provide material support for the requirement itself.

---

## 5. Final R01–R21 Results

| ID | Requirement | Final Status |
|---|---|---|
| R01 | CME Industry / Sector | FULL |
| R02 | State / Territory | FULL |
| R03 | CME Organisation Count | FULL |
| R04 | Turnover / Revenue | FULL |
| R05 | Assets | FULL |
| R06 | Membership | FULL |
| R07 | CME Employment | FULL |
| R08 | Occupation | MISSING |
| R09 | Occupation x Industry Employment | MISSING |
| R10 | Occupation x Geography | MISSING |
| R11 | Shortage Status | MISSING |
| R12 | Shortage Severity | MISSING |
| R13 | Projected Workforce Demand | MISSING |
| R14 | Recruitment Difficulty | MISSING |
| R15 | Training / Qualification Gap | MISSING |
| R16 | Suitability Gap | MISSING |
| R17 | Retention / Staff Turnover | MISSING |
| R18 | Cross-sector Occupation Coverage | MISSING |
| R19 | Geographic Workforce Pressure | MISSING |
| R20 | Partnership / Intervention Feasibility | PARTIAL |
| R21 | Industry Classification Crosswalk | MISSING |

### Final status counts

- FULL: 7
- PARTIAL: 1
- DERIVABLE: 0
- MISSING: 13
- Total requirements: 21

---

## 6. Results by Requirement Group

### CME Context

All seven CME Context requirements were classified FULL:

- R01 Industry / Sector
- R02 State / Territory
- R03 CME Organisation Count
- R04 Turnover / Revenue
- R05 Assets
- R06 Membership
- R07 CME Employment

This confirms that NME is strong as the CME-side context and scale source for Persona 3.

It provides substantial information about where CMEs operate and their economic, membership and employment scale.

---

### Workforce Structure

All three Workforce Structure requirements were classified MISSING:

- R08 Occupation
- R09 Occupation x Industry Employment
- R10 Occupation x Geography

No general workforce occupation field or ANZSCO identifier was found across the 22 structured NME datasets.

Industry and geographic information are available, but they cannot be transformed into occupation-level workforce structure without an external occupation data source.

---

### Workforce Pressure

All four Workforce Pressure requirements were classified MISSING:

- R11 Shortage Status
- R12 Shortage Severity
- R13 Projected Workforce Demand
- R14 Recruitment Difficulty

NME does not contain explicit measures of labour shortage, shortage severity, recruitment difficulty, vacancies or projected workforce demand.

Historical employment levels or employment changes were not treated as equivalent to source-provided workforce-pressure measures.

---

### Workforce Drivers

All three Workforce Driver requirements were classified MISSING:

- R15 Training / Qualification Gap
- R16 Suitability Gap
- R17 Retention / Staff Turnover

No direct measures of training or qualification gaps, worker suitability, recruitment matching, employee retention, attrition, resignation or staff turnover were identified.

Financial turnover/revenue was explicitly distinguished from employee turnover.

---

### Integration / Decision

The four Integration / Decision requirements produced:

- R18 Cross-sector Occupation Coverage — MISSING
- R19 Geographic Workforce Pressure — MISSING
- R20 Partnership / Intervention Feasibility — PARTIAL
- R21 Industry Classification Crosswalk — MISSING

R20 is the only PARTIAL requirement because NME provides substantial State-, Industry- and Organisation-level CME scale and coverage information that can support prioritisation of where an intervention may have greater reach or potential impact.

However, NME does not directly provide:

- partner availability;
- training-provider availability;
- partnership readiness;
- delivery or implementation capacity;
- intervention cost or funding availability;
- existing workforce intervention information; or
- an explicit feasibility measure.

Therefore, NME can support the prioritisation context but cannot independently establish practical intervention feasibility.

---

## 7. Important Granularity and Data-Quality Findings

### 7.1 Geographic coverage

State/Territory information appears across 11 structured datasets.

Across the NME structured data, all eight Australian States and Territories are represented:

- ACT
- NSW
- NT
- QLD
- SA
- TAS
- VIC
- WA

However, individual scope-specific datasets do not necessarily contain all eight jurisdictions.

---

### 7.2 Industry coverage

Industry/Sector information appears across eight structured datasets and at several useful granularities, including:

- Industry
- State x Industry
- Organisation x Industry
- Organisation x State x Industry

However, industry labels are not fully harmonised across the structured NME datasets.

Examples include:

- Agribusiness vs Agribusiness and Fisheries
- Purchasing vs Purchasing Services
- Wholesaling vs Wholesaling and Purchasing Services
- Sport & Recreation vs Sport and Recreation
- Health Services vs Medical Services vs Medical & Health Services

These differences must not be silently treated as equivalent categories.

---

### 7.3 Industry classification crosswalk

The R21 inspection identified:

- 8 datasets containing Industry/Sector;
- 22 distinct original Industry/Sector labels;
- no standard industry-code field;
- no explicit standard industry classification;
- no explicit classification crosswalk.

Therefore, a defensible mapping between NME industry categories and an external workforce industry classification cannot be derived from NME alone.

This will require a separately documented crosswalk process supported by an external standard classification.

---

### 7.4 Employment granularity

Direct CME employment is available at:

- national level;
- State/Territory level; and
- five selected industry snapshot levels.

However:

- State x Industry employment is not directly available;
- organisation-level employment is not directly available;
- occupation-level employment is not available.

The reported national direct-employment figure is 94,961, while the sum of the eight State/Territory direct-employment values is 94,921, a difference of 40.

The source values were preserved rather than silently reconciled.

The five-year employment series must also be interpreted cautiously because the NME source notes that changing participation and data provision affect the reported sector employment trend.

---

### 7.5 Scope compatibility

Not all NME measures represent the same population.

Important scopes include:

- total CME sector;
- Top 100 CMEs;
- selected industry snapshots;
- leading organisations;
- superannuation Top 10.

For example, a State-level total-CME measure and a State x Industry Top-100 measure may share a State key but do not represent the same population.

This distinction will be examined explicitly in the Step 4 Joinability Audit.

---

### 7.6 Membership semantics

Membership fields do not always represent the same concept.

The structured NME data contains measures including:

- combined membership;
- SME/business members;
- organisation-level members; and
- superannuation members.

These measures must remain semantically distinct during later integration and analysis.

---

## 8. What NME Can Support for Persona 3

Based on the Step 3 audit, NME can provide the core CME exposure and scale layer.

It can support analysis of:

- CME presence by State/Territory;
- CME presence by Industry/Sector;
- organisation counts;
- turnover/revenue;
- assets;
- membership;
- direct employment;
- selected State x Industry economic context;
- leading organisations; and
- potential intervention reach based on CME scale and coverage.

This makes NME valuable for understanding where the CME sector is economically and organisationally significant.

---

## 9. What NME Cannot Support Alone

NME cannot independently provide the workforce-pressure layer required by Persona 3.

The major missing areas are:

- occupation;
- Occupation x Industry employment;
- Occupation x Geography;
- shortage status;
- shortage severity;
- projected workforce demand;
- recruitment difficulty;
- training or qualification gaps;
- suitability gaps;
- retention or staff turnover;
- cross-sector occupation coverage;
- geographic workforce pressure;
- direct partnership/intervention feasibility; and
- an industry-classification crosswalk to an external workforce standard.

These gaps must not be filled through unsupported assumptions or inferred from unrelated NME variables.

---

## 10. Implications for Persona 3 Strategic Questions

### Q1 — Combined workforce pressure by sector/state

NME provides useful CME-side inputs such as:

- Industry/Sector;
- State/Territory;
- organisation counts;
- turnover;
- assets;
- membership; and
- employment.

However, NME does not provide the shortage and projected workforce-demand measures needed to determine combined workforce pressure.

Therefore, NME can provide the CME exposure/scale component of Q1, but external workforce-pressure data is required.

---

### Q2 — Cross-sector occupation risks and shortage drivers

NME does not contain the occupation spine required for this question.

It also lacks:

- occupation-level shortage information;
- training/qualification gaps;
- suitability gaps;
- recruitment difficulty; and
- retention/staff-turnover measures.

Therefore, the core Q2 analysis cannot be completed from NME alone.

NME remains useful for CME sector context once an external occupation-to-industry workforce structure is available.

---

### Q3 — Priority workforce partnerships

NME can support prioritisation context through:

- State coverage;
- Industry coverage;
- organisation scale;
- employment;
- membership;
- turnover; and
- assets.

This can help identify areas where a workforce intervention could potentially reach a larger or strategically important CME base.

However, NME does not establish whether a specific partnership is practically feasible.

External information is still required for workforce pressure, future demand, workforce drivers, partner availability and intervention feasibility.

---

## 11. Evidence Files

### Step 3A

- `03a_nme_detailed_schema_inspection.csv`

### R01

- `03b_r01_industry_sector_evidence.csv`

### R02

- `03c_r02_state_territory_evidence.csv`
- `03c_r02_state_territory_coverage.csv`

### R03

- `03d_r03_organisation_count_direct_evidence.csv`
- `03d_r03_organisation_count_derived_evidence.csv`

### R04

- `03e_r04_turnover_revenue_evidence.csv`
- `03e_r04_turnover_revenue_coverage.csv`

### R05

- `03f_r05_assets_evidence.csv`
- `03f_r05_assets_coverage.csv`

### R06

- `03g_r06_membership_evidence.csv`
- `03g_r06_membership_coverage.csv`

### R07

- `03h_r07_cme_employment_evidence.csv`
- `03h_r07_cme_employment_coverage.csv`

### R08

- `03i_r08_occupation_search_audit.csv`
- `03i_r08_occupation_evidence.csv`

### R09

- `03j_r09_occupation_industry_employment_audit.csv`
- `03j_r09_occupation_industry_employment_evidence.csv`

### R10

- `03k_r10_occupation_geography_audit.csv`
- `03k_r10_occupation_geography_evidence.csv`

### R11

- `03l_r11_shortage_status_audit.csv`
- `03l_r11_shortage_status_evidence.csv`

### R12

- `03m_r12_shortage_severity_audit.csv`
- `03m_r12_shortage_severity_evidence.csv`

### R13

- `03n_r13_projected_workforce_demand_audit.csv`
- `03n_r13_projected_workforce_demand_evidence.csv`

### R14

- `03o_r14_recruitment_difficulty_audit.csv`
- `03o_r14_recruitment_difficulty_evidence.csv`

### R15

- `03p_r15_training_qualification_gap_audit.csv`
- `03p_r15_training_qualification_gap_evidence.csv`

### R16

- `03q_r16_suitability_gap_audit.csv`
- `03q_r16_suitability_gap_evidence.csv`

### R17

- `03r_r17_retention_staff_turnover_audit.csv`
- `03r_r17_retention_staff_turnover_evidence.csv`

### R18

- `03s_r18_cross_sector_occupation_coverage_audit.csv`
- `03s_r18_cross_sector_occupation_coverage_evidence.csv`

### R19

- `03t_r19_geographic_workforce_pressure_audit.csv`
- `03t_r19_geographic_workforce_pressure_evidence.csv`

### R20

- `03u_r20_partnership_intervention_feasibility_audit.csv`
- `03u_r20_partnership_intervention_feasibility_evidence.csv`

### R21

- `03v_r21_industry_classification_crosswalk_audit.csv`
- `03v_r21_industry_classification_crosswalk_evidence.csv`
- `03v_r21_industry_label_inventory.csv`

### Final Step 3 output

- `03_nme_granularity_audit.csv`

---

## 12. Step 3 Final Outcome

Step 3 produced an evidence-based assessment of all 21 Persona 3 data requirements against the structured NME 2026 data.

Final result:

- FULL: 7
- PARTIAL: 1
- DERIVABLE: 0
- MISSING: 13

The strongest result is the clear separation between the two analytical layers required for Persona 3:

**NME is strong for CME context, exposure and scale.**

**NME is not sufficient for occupation-level workforce structure, workforce pressure, future demand or workforce-driver analysis.**

This means the NME data should be retained as the CME-side foundation of the Persona 3 analysis rather than being treated as a complete workforce dataset.

---

## 13. Next Step

The next phase is:

**Step 4 — NME Joinability Audit**

Step 4 will assess whether the structured NME datasets can be safely integrated with each other before external workforce data is introduced.

The audit will examine:

- key availability;
- State key consistency;
- Industry key consistency;
- Organisation-name consistency;
- Period/year compatibility;
- classification consistency;
- dataset scope compatibility;
- actual organisation overlap where relevant; and
- safe versus unsafe join paths.

Only after the internal NME joinability structure has been established should the external workforce-data integration requirements be finalised.
