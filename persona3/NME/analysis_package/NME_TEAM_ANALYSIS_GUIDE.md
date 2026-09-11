# NME Persona 3 - Team Analysis Guide

## 1. Start Here

For Persona 3 NME analysis, start with:

`NME_Persona3_Internal_Analysis_Master.csv`

Location:

`persona3/NME/analysis_package/NME_Persona3_Internal_Analysis_Master.csv`

This is the primary team-facing NME dataset.

The `core_sources/` folder contains the seven validated source CSV files used to construct the Master. Use those files when a value needs to be cross-checked against the underlying structured NME data.

The wider `feasibility/`, `curation/`, `logs/` and `scripts/` folders are the audit and reproducibility trail. Team members do not need to work through those folders before using the Master.

---

## 2. What the NME Data Is For

For Persona 3, the National Mutual Economy (NME) data should primarily be used as a source of:

- CME organisation scale
- industry distribution
- state / territory distribution
- direct employment context
- turnover and revenue context
- asset and economic-significance context
- Top 100 CME geographic and industry context

NME should therefore be treated primarily as a **CME exposure, scale, geography and economic-context source**.

It is **not** a direct workforce-shortage dataset.

---

## 3. Persona 3 Questions and NME Feasibility

### Q1

**Question**

Which Australian CME sectors and states face the greatest combined workforce pressure, considering occupation shortages, projected employment growth and the number and economic significance of CMEs operating in each sector?

**NME status: PARTIAL**

NME can contribute:

- CME organisation count
- CME economic significance
- state context
- industry context
- direct CME employment context

NME cannot directly provide:

- occupation shortages
- shortage severity
- projected workforce demand

Therefore Q1 requires later integration with external workforce data.

---

### Q2

**Question**

Which occupations create the most widespread workforce risk across multiple CME sectors, and are these shortages primarily associated with training, suitability or employee-retention gaps?

**NME status: NOT FEASIBLE with NME alone**

NME does not provide the occupation-level evidence required for:

- occupation shortage status
- occupation shortage severity
- occupation-by-industry workforce exposure
- cross-sector occupation risk
- training / qualification gaps
- suitability gaps
- employee-retention gaps

Q2 is therefore primarily dependent on external workforce data.

---

### Q3

**Question**

Where should BCCM prioritise cross-CME workforce initiatives, based on shortage severity, geographic overlap, projected demand and the number of potentially affected organisations?

**NME status: PARTIAL**

NME can contribute:

- CME organisation scale
- state distribution
- industry distribution
- economic significance

NME cannot directly determine:

- shortage severity
- workforce-risk overlap
- projected workforce demand
- the number of organisations actually affected by a workforce shortage

Therefore Q3 also requires later integration with external workforce data.

---

## 4. Master Dataset Structure

The Master contains:

- **138 observations**
- **7 source datasets**
- **4 analytical record levels**
- **9 canonical metrics**

### Record levels

- National: 1
- State: 55
- Industry: 54
- State x Industry: 28

These record levels represent different analytical grains and must not be treated as interchangeable.

---

## 5. Master Columns

### `Record_ID`

Unique identifier for each Master observation.

### `Record_Level`

The analytical grain of the observation:

- National
- State
- Industry
- State x Industry

Always check this field before aggregating or comparing values.

### `State`

State / territory code where applicable.

### `State_Name`

Full state / territory name where applicable.

### `Industry`

NME industry label where applicable.

Industry labels vary between some NME source tables. No fully validated industry crosswalk has yet been applied.

### `Metric`

The standardised measure represented by the row.

### `Value`

Observed value from the underlying NME source.

### `Unit`

The measurement unit.

Examples may include:

- AUD
- organisations
- employees

### `Period`

Reference period represented by the observation.

Do not assume that different periods are directly comparable without checking the source context.

### `Scope`

Population or reporting scope.

This field is particularly important for distinguishing **Top 100** metrics from broader CME measures.

### `Coverage`

Additional information describing source coverage.

### `Relevant_Questions`

Indicates which Persona 3 question(s) the observation may help support.

This does not mean the observation alone answers the question.

### `Source_Dataset`

The original structured NME CSV from which the observation was curated.

### `Source_Row`

The row in the structured source dataset used to create the Master observation.

### `Source_Page`

NME Report page reference where available.

`Source_Page` is provided for traceability to the original NME Report 2026. The original PDF is not duplicated inside the `analysis_package/` folder.

### `Secondary_Source_Page`

Additional page reference where relevant.

### `Interpretation_Note`

Controlled note describing important interpretation or scope restrictions.

---

## 6. Canonical Metrics

### `Combined_Assets_AUD`

Combined CME asset value.

Use as economic-scale context.

Do not interpret asset size as workforce shortage severity.

Master observations: 13

### `Combined_Turnover_AUD`

Combined CME turnover.

Use as economic-significance context.

Master observations: 13

### `Direct_Employment`

Direct CME employment.

Use as employment-scale context.

**Do not interpret Direct Employment as evidence of workforce shortage or projected demand.**

Master observations: 14

### `Top100_Assets_Under_Management_AUD`

Assets under management reported for Top 100 context.

**Top 100 does not represent the complete CME population.**

Master observations: 11

### `Top100_Combined_Revenue_AUD`

Combined revenue for Top 100 context.

Use only within the stated Top 100 scope.

Master observations: 12

### `Top100_Gross_Revenue_AUD`

Gross revenue reported for Top 100 industry context.

Use as economic-significance context only.

Master observations: 7

### `Top100_Organisation_Count`

Number of Top 100 organisations represented in the relevant grouping.

**This is not the number of organisations affected by a workforce shortage.**

Master observations: 27

### `Top100_State_Industry_Turnover_AUD`

Turnover for State x Industry Top 100 observations.

Use as geographic and industry economic context.

**Do not interpret high turnover or concentration as workforce pressure.**

Master observations: 28

### `Total_CME_Organisations`

Total CME organisation count for the relevant source grouping.

Use as CME scale / exposure context.

**This does not directly measure the number of organisations affected by an occupation shortage.**

Master observations: 13

---

## 7. Core Source Files

The Master was curated from these seven validated datasets:

1. `nme_employment_2025.csv`
2. `nme_industry_overview_2024_25.csv`
3. `nme_industry_state_turnover_2024_25.csv`
4. `nme_top100_industry_count_2024_25.csv`
5. `nme_top100_industry_revenue_2024_25.csv`
6. `nme_state_overview_2024_25.csv`
7. `nme_state_top100_summary_2024_25.csv`

Packaged location:

`persona3/NME/analysis_package/core_sources/`

The packaged copies were validated against the original structured NME files using SHA-256 hashes.

---

## 8. How to Filter the Master

A safe analysis sequence is:

1. Select the required `Metric`.
2. Check the `Record_Level`.
3. Check `Scope`.
4. Check `Period`.
5. Filter State or Industry only where relevant.
6. Read `Interpretation_Note`.
7. Use `Source_Dataset`, `Source_Row` and `Source_Page` for cross-checking when needed.

Example:

If analysing CME scale by state:

- choose the relevant organisation-count or economic metric
- filter `Record_Level = State`
- confirm the scope
- do not mix the result with State x Industry Top 100 observations as though they represent the same population

---

## 9. Important Interpretation Rules

### Rule 1 - Do not mix analytical grains

National, State, Industry and State x Industry observations describe different levels of aggregation.

Do not sum repeated aggregate values across another grain.

### Rule 2 - Top 100 is not the full CME population

Metrics beginning with `Top100_` must remain within their stated scope.

### Rule 3 - Economic scale is not workforce pressure

High turnover, assets, revenue or organisation count may indicate greater CME exposure or economic significance.

They do not demonstrate:

- workforce shortage
- shortage severity
- projected workforce demand
- recruitment difficulty
- retention difficulty

### Rule 4 - Direct Employment is contextual

Direct employment helps describe CME workforce scale.

It does not indicate whether those positions are difficult to fill.

### Rule 5 - Organisation count is not affected-organisation count

`Total_CME_Organisations` may help indicate potential CME exposure.

It cannot independently establish how many organisations are affected by a specific occupation shortage.

### Rule 6 - Industry labels require care

Industry labels are not fully standardised across all NME source tables.

Do not automatically merge differently named industries without a validated crosswalk.

---

## 10. Workforce Data Still Required Externally

The NME feasibility review identified the following major external workforce-data requirements:

- occupation
- occupation x industry employment
- occupation x geography
- occupation shortage status
- shortage severity
- projected workforce demand
- training / qualification gaps
- suitability gaps
- retention / staff-turnover evidence
- cross-sector occupation coverage
- geographic workforce pressure
- partnership / intervention feasibility
- industry-classification crosswalk

These should later be sourced from appropriate external workforce sources such as Australian Government workforce and labour-market datasets.

External data should be independently validated before integration with NME.

---

## 11. How NME Fits the Final Persona 3 Analysis

The intended analytical architecture is:

**NME internal data**

provides:

CME scale + geography + industry + economic significance

**External workforce data**

provides:

occupation shortages + severity + projected demand + workforce drivers

**Later integration**

combines the two evidence streams to answer Q1, Q2 and Q3.

Do not force workforce conclusions directly from NME values.

---

## 12. How to Cross-Check a Master Observation

For any Master row:

1. Read `Source_Dataset`.
2. Open that file from `core_sources/`.
3. Read `Source_Row`.
4. Compare the source value with the Master `Value`.
5. Check `Source_Page` if report-level verification is needed.
6. If report-level verification is required, use the original NME Report 2026 PDF from the main NME source repository rather than expecting the PDF inside `analysis_package/`.
7. Check `Scope`, `Period` and `Interpretation_Note` before using the value analytically.

Step 8 independently reconciled all Master observations against the controlled source mapping:

- Expected observations: 138
- Master observations: 138
- MATCH: 138
- Missing from Master: 0
- Unexpected in Master: 0
- Field mismatches: 0

---

## 13. Team Use Summary

For normal Persona 3 NME work:

**Start with**

`NME_Persona3_Internal_Analysis_Master.csv`

**Use**

`core_sources/`

only when a source value needs to be checked.

**Remember**

NME is primarily a CME scale, geography, industry and economic-context source.

It does not replace the external workforce datasets required for shortage, occupation, projection and workforce-driver analysis.

