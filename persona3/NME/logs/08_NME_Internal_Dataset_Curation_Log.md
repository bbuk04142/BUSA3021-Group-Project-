# NME Persona 3 — Step 8 Internal Dataset Curation Log

## 1. Purpose

Step 8 converted the validated National Mutual Economy (NME) structured data into a focused internal dataset package for Persona 3 — CME Workforce Development Adviser.

The objective was not to create new workforce evidence. The objective was to curate the NME information that is genuinely useful for Persona 3 into a traceable, grain-safe and analysis-ready form.

The final team-facing dataset is:

`persona3/NME/curation/NME_Persona3_Internal_Analysis_Master.csv`

This Master should be treated as an internal CME exposure, scale, geography and economic-context dataset. It must not be interpreted as a direct source of occupation shortages, shortage severity, workforce projections, training gaps, suitability gaps or retention gaps.

---

## 2. Step 8A — Candidate Dataset Inventory

The structured NME dataset inventory identified **22 candidate CSV datasets**.

The inventory was intentionally created before curation decisions were applied so that the selection process remained auditable.

Result:

- Candidate datasets: 22
- Validation: PASS

Output:

`persona3/NME/curation/08a_nme_curation_candidate_inventory.csv`

---

## 3. Step 8B — Persona 3 Dataset Selection

Each of the 22 candidate datasets received one controlled curation decision:

- INCLUDE: 7
- SUPPORTING: 9
- EXCLUDE: 6

The seven core INCLUDE datasets were:

1. `nme_employment_2025.csv`
2. `nme_industry_overview_2024_25.csv`
3. `nme_industry_state_turnover_2024_25.csv`
4. `nme_top100_industry_count_2024_25.csv`
5. `nme_top100_industry_revenue_2024_25.csv`
6. `nme_state_overview_2024_25.csv`
7. `nme_state_top100_summary_2024_25.csv`

SUPPORTING datasets remain available for traceability and possible later use. They were not deleted.

EXCLUDE datasets were not considered necessary for the core Persona 3 internal Master, including gender-specific datasets and data-quality-note tables.

Output:

`persona3/NME/curation/08b_nme_dataset_selection_register.csv`

---

## 4. Step 8C — Core Dataset Profiling

The seven INCLUDE datasets were profiled before transformation.

Profiled source columns: **56**

The profiling confirmed the actual schema, source grain, scope, dimensions, metrics and metadata before Master construction.

Output:

`persona3/NME/curation/08c_nme_core_dataset_schema_profile.csv`

---

## 5. Step 8D — Controlled Field Mapping

All 56 profiled source columns were assigned controlled transformation roles:

- DIMENSION
- METRIC
- METADATA
- EXCLUDE

The final controlled metric set contains **9 canonical metrics**:

- `Combined_Assets_AUD`
- `Combined_Turnover_AUD`
- `Direct_Employment`
- `Top100_Assets_Under_Management_AUD`
- `Top100_Combined_Revenue_AUD`
- `Top100_Gross_Revenue_AUD`
- `Top100_Organisation_Count`
- `Top100_State_Industry_Turnover_AUD`
- `Total_CME_Organisations`

Historical change fields were deliberately excluded from the Master rather than being misinterpreted as projected workforce demand.

Output:

`persona3/NME/curation/08d_nme_master_field_mapping.csv`

---

## 6. Step 8E — Internal Analysis Master

The seven selected datasets were standardised into one long-format Master.

No cross-grain flat joins were performed.

Instead, each valid source metric value became an individual observation while retaining:

- record level / grain
- state
- state name
- industry
- metric
- value
- unit
- period
- scope
- coverage
- relevant Persona questions
- source dataset
- source row
- source page
- secondary source page where available
- interpretation note

Final Master observations: **138**

### Record levels

- `State`: 55
- `Industry`: 54
- `State x Industry`: 28
- `National`: 1

### Canonical metrics

- `Top100_State_Industry_Turnover_AUD`: 28
- `Top100_Organisation_Count`: 27
- `Direct_Employment`: 14
- `Total_CME_Organisations`: 13
- `Combined_Turnover_AUD`: 13
- `Combined_Assets_AUD`: 13
- `Top100_Combined_Revenue_AUD`: 12
- `Top100_Assets_Under_Management_AUD`: 11
- `Top100_Gross_Revenue_AUD`: 7

### Source datasets

- `nme_industry_overview_2024_25.csv`: 33
- `nme_state_overview_2024_25.csv`: 32
- `nme_industry_state_turnover_2024_25.csv`: 28
- `nme_state_top100_summary_2024_25.csv`: 23
- `nme_top100_industry_count_2024_25.csv`: 14
- `nme_top100_industry_revenue_2024_25.csv`: 7
- `nme_employment_2025.csv`: 1

### Periods

- `FY2024-25`: 137
- `2025`: 1

### Scopes

- `Top 100`: 85
- `NME state overview`: 32
- `NME industry overview`: 20
- `NME national`: 1

Output:

`persona3/NME/curation/NME_Persona3_Internal_Analysis_Master.csv`

---

## 7. Step 8F — Independent Source-to-Master Reconciliation

The Master was independently reconstructed from the seven source datasets using the controlled Step 8D mapping and then reconciled against the actual Master.

Results:

- Expected observations: 138
- MATCH: 138
- MISMATCH: 0
- Missing from Master: 0
- Unexpected in Master: 0

The reconciliation confirms that all 138 Master observations reproduce the selected source values and controlled metadata without value drift, missing records or unexpected records.

Output:

`persona3/NME/curation/08f_nme_master_reconciliation_results.csv`

---

## 8. Interpretation and Fitness-for-Purpose Limits

The NME Master does **not** make the Persona 3 questions fully answerable by itself.

The NME workstream remains primarily useful for:

- CME organisation scale
- state distribution
- industry distribution
- direct CME employment context
- turnover / revenue context
- asset / economic-significance context
- Top 100 geographic and industry context

It does not directly provide:

- occupation-level workforce data
- occupation-by-industry employment
- occupation-by-geography employment
- occupation shortage status
- shortage severity
- projected workforce demand
- training / qualification gaps
- suitability gaps
- employee-retention gaps
- derived cross-sector occupation risk
- derived geographic workforce pressure

These remain external workforce-data requirements identified during the feasibility stage.

---

## 9. Grain and Scope Controls

The Master deliberately preserves four analytical grains:

- National
- State
- Industry
- State x Industry

These grains must not be treated as interchangeable.

In particular:

- State x Industry turnover observations are Top 100 context.
- Top 100 measures must not be interpreted as full-CME population measures.
- National direct employment must not be repeated across State or Industry records.
- State values must not be repeated and summed across industry-detail rows.
- Industry values must not be repeated and summed across state-detail rows.
- Economic concentration must not be interpreted as workforce shortage severity.

This design avoids creating artificial State x Industry relationships by joining unrelated aggregate tables.

---

## 10. Persona 3 Question Use

### Q1

NME can contribute:

- CME organisation count
- economic significance
- state context
- industry context
- CME employment context

However, occupation shortages and projected employment growth require external workforce data.

Therefore NME contribution to Q1 remains **PARTIAL**.

### Q2

NME does not provide the occupation-level shortage and shortage-driver evidence required to determine cross-sector workforce risk or classify shortages as training, suitability or retention related.

Therefore NME alone remains **NOT FEASIBLE** for Q2.

### Q3

NME can contribute CME scale, geographic context and economic significance.

However, shortage severity, geographic workforce-risk overlap, projected demand and the number of organisations actually affected by identified workforce shortages require external data and later integration logic.

Therefore NME contribution to Q3 remains **PARTIAL**.

---

## 11. Final Step 8 Validation

- PASS — 8A contains exactly 22 candidate datasets
- PASS — 8B has exactly 7 INCLUDE datasets
- PASS — 8B has exactly 9 SUPPORTING datasets
- PASS — 8B has exactly 6 EXCLUDE datasets
- PASS — 8B INCLUDE dataset identities are correct
- PASS — 8C profiles all seven INCLUDE datasets
- PASS — 8C contains expected 56 profiled source columns
- PASS — 8D maps all 56 profiled source columns
- PASS — 8D has no duplicate dataset/source-column mappings
- PASS — 8D defines the expected nine canonical metrics
- PASS — 8E Master contains exactly 138 observations
- PASS — 8E Master contains all seven source datasets
- PASS — 8E Master contains four record levels
- PASS — 8E Master grain set is controlled
- PASS — 8E Master contains exactly nine canonical metrics
- PASS — 8E Master metric set is controlled
- PASS — 8E Master Record_ID values are unique
- PASS — 8E Master preserves source dataset and source row
- PASS — 8E Master has no 2025.0 period label
- PASS — 8E Master preserves clean 2025 period
- PASS — 8E all Top100 metrics retain Top 100 scope
- PASS — 8E State x Industry observations retain Top 100 scope
- PASS — 8E introduces no unsupported workforce-pressure proxy metrics
- PASS — 8F contains exactly 138 MATCH results
- PASS — 8F contains no MISMATCH results
- PASS — 8F contains no missing Master observations
- PASS — 8F contains no unexpected Master observations

Overall Step 8 validation:

**PASS**

---

## 12. Final Step 8 Decision

Step 8 is complete. The validated NME internal Master is suitable for use as the primary Persona 3 NME analysis dataset, subject to the documented grain, scope and fitness-for-purpose limitations.

The underlying structured datasets, selection register, field mapping and reconciliation evidence remain the audit trail.

The Master is the preferred team-facing dataset for Persona 3 NME analysis.

---

## 13. Next Step

Proceed to **Step 9 — Team Analysis Handoff Package**.

Step 9 should provide a concise team guide explaining:

- which file to open first
- what each Master field means
- which metrics are safe for Q1 / Q2 / Q3
- which interpretations are prohibited
- which workforce gaps still require external data
- how to cross-check an observation against the source dataset

