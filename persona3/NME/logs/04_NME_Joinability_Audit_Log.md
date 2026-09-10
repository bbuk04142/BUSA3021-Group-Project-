# Step 4 — NME Joinability Audit Log

## 1. Purpose

The purpose of Step 4 was to determine whether the structured National Mutual Economy (NME) datasets can be safely connected for Persona 3 analysis.

Earlier feasibility work established what data exists in the NME dataset and at what granularity. However, the existence of common-looking fields such as State, Industry, Organisation, Year or Rank does not automatically mean that datasets can be safely joined.

This step therefore examined actual joinability, including:

- whether candidate join keys exist;
- whether apparently equivalent dimensions use different column names;
- whether key values actually overlap;
- whether keys are unique;
- whether joins are 1:1, 1:M, M:1 or M:M;
- whether joins create row multiplication or overcounting risk;
- whether labels are consistent;
- whether reporting periods are explicitly compatible;
- whether the datasets represent compatible analytical scopes; and
- what conditions must be applied before a join can be used analytically.

No source dataset was modified and no final analytical merged dataset was created during this step.

---

## 2. Audit Approach

Step 4 was completed progressively rather than assuming joinability from schema alone.

The process was:

1. **Step 4A — Join Key Inventory**
   - identify candidate State, Industry, Organisation, Period and Rank fields across all 22 NME CSV datasets.

2. **Step 4B — Join Dimension Schema Reconciliation**
   - inspect all columns and identify dimensions represented under different field names, particularly `Organisation` versus `Name`.

3. **Step 4C — Pair-level Join Audits**
   - test actual key overlap, uniqueness, cardinality, unmatched records and row multiplication for six relevant NME dataset pairs.

4. **Step 4D — Time and Scope Compatibility**
   - inspect explicit Year/Period evidence and compare analytical population/scope across the six join pairs.

5. **Step 4E — Final Joinability Matrix**
   - consolidate the verified findings into one final matrix containing join conditions and analytical limitations.

The audit deliberately distinguished between:

> **A shared field name** and **a safe analytical join**.

A candidate key was not considered sufficient until its values, cardinality, scope and analytical consequences had also been reviewed.

---

# 3. Step 4A — Join Key Inventory

## Objective

The first task was to identify candidate join dimensions across all 22 NME CSV datasets.

The dimensions initially inspected were:

- State
- Industry
- Organisation
- Period
- Rank

## Initial Detection Issue

The first version of the inventory used broad substring matching.

This incorrectly classified several measures as possible join keys, including:

- `Sector_Employment` as an Industry field;
- `Organisation_Change` as an Organisation key;
- `Total_Organisations` as an Organisation key;
- `Organisation_Count` as an Organisation key; and
- `State_Rank` as a State-related key.

Although the script executed successfully, manual inspection showed that the detection logic was too broad.

The script was therefore corrected to use explicitly recognised key fields rather than broad substring matching.

This was an important data-quality control: a technically successful script does not necessarily mean that the analytical interpretation is correct.

## Corrected Result

The corrected audit scanned all 22 NME CSV datasets and identified 42 candidate join-key fields:

| Dimension | Candidate Fields |
|---|---:|
| State | 12 |
| Industry | 8 |
| Organisation | 2 |
| Period | 11 |
| Rank | 9 |
| **Total** | **42** |

Known non-key measures were successfully excluded.

### Key Finding

State appeared to be the strongest shared structural dimension.

Industry was also widely represented, but earlier feasibility work had already identified inconsistent Industry naming.

Organisation appeared in only two datasets under the exact field name `Organisation`, which led directly to Step 4B because this could understate organisation-level joinability.

### Validation

- 22 expected datasets scanned: PASS
- output created: PASS
- schema valid: PASS
- false-positive exclusion: PASS
- Step 4A validation: PASS

### Evidence

- `04a_nme_join_key_inventory.csv`

---

# 4. Step 4B — Join Dimension Schema Reconciliation

## Objective

Step 4B tested whether the same conceptual dimension was represented using different column names.

This was necessary because exact-name matching in Step 4A could miss legitimate keys.

For example, Top100 and superannuation datasets use `Name` for organisation identity rather than `Organisation`.

## Result

All 22 datasets and 143 columns were inspected.

A total of 47 dimension-related candidate fields were identified.

### State

- 12 HIGH-confidence fields across 11 datasets.
- One REVIEW field (`State_Rank`) was correctly recognised as not being a State join key.

### Industry

- 8 HIGH-confidence Industry fields across 8 datasets.
- Known label variation remained visible.

Examples included:

- `Agribusiness` versus `Agribusiness and Fisheries`;
- `Purchasing`;
- `Purchasing Services`;
- `Wholesaling`;
- `Wholesaling and Purchasing Services`;
- `Health Services`;
- `Medical & Health Services`;
- `Medical Services`;
- `Sport & Recreation` versus `Sport and Recreation`.

### Organisation

Seven HIGH-confidence organisation fields were identified across seven datasets.

Organisation identity was represented by:

- `Organisation`; and
- `Name`.

This corrected the Step 4A exact-field undercount.

Review candidates such as `Organisation_Count`, `Organisation_Change` and `Total_Organisations` were retained as measures rather than organisation keys.

### Period

Eleven HIGH-confidence time-related fields were identified.

The NME datasets use fields such as:

- `Year`
- `Period`

However, field existence alone does not establish that values such as `2025` and `FY2024-25` are analytically equivalent.

### Key Finding

Step 4B established that schema reconciliation is necessary before joining NME datasets.

In particular:

> `Organisation` and `Name` can represent the same conceptual join dimension, while fields containing words such as Organisation, State or Industry may instead be measures or ranks.

### Validation

- expected 22 datasets: PASS
- column inventory created: PASS
- reconciliation output created: PASS
- schemas valid: PASS
- Step 4B validation: PASS

### Evidence

- `04b_nme_column_inventory.csv`
- `04b_nme_join_dimension_reconciliation.csv`

---

# 5. Step 4C — Actual Pair-level Join Audits

After candidate dimensions were identified, six relevant dataset pairs were tested using their actual key values.

The purpose was to move from structural possibility to evidence-based joinability.

---

## 5.1 J01 — Top100 Turnover ↔ Top100 Assets

### Join Dimension

Organisation (`Name ↔ Name`)

### Result

Both datasets contained 100 rows and 100 unique organisation names.

However:

- exact overlap: 68 organisations;
- normalised overlap: 68 organisations;
- turnover-only: 32;
- assets-only: 32;
- duplicate normalised keys: 0;
- matched cardinality: 1:1;
- row multiplication risk among matched records: LOW.

Conservative name normalisation did not increase the overlap.

Therefore, the unmatched organisations cannot be explained simply by differences in case, spacing, punctuation or `&` formatting.

### Interpretation

The two Top100 datasets should not be assumed to represent the same 100 organisations.

The assets ranking also excludes superannuation funds.

An inner join is technically possible for the 68 overlapping organisations, but the resulting 68-row population must not be described as the complete NME Top100.

### Join Judgement

**CONDITIONAL**

### Required Handling

Join only confirmed overlapping organisations and preserve the population limitation.

### Evidence

- `04c_top100_turnover_assets_join_audit.csv`
- `04c_top100_turnover_assets_unmatched.csv`

---

## 5.2 J02 — Superannuation Top10 Turnover ↔ Assets

### Join Dimension

Organisation (`Name ↔ Name`)

### Result

- turnover organisations: 10;
- assets organisations: 10;
- overlap: 10/10;
- unmatched: 0;
- duplicate keys: 0;
- cardinality: 1:1;
- row multiplication risk: LOW.

Eight organisations had the same turnover and asset rank.

Two did not:

- HESTA — Turnover Rank 7, Assets Rank 8;
- REST — Turnover Rank 8, Assets Rank 7.

### Interpretation

Organisation name is a safe structural join key for these two tables.

However, `Rank` is not a universal join key.

Turnover Rank and Assets Rank describe different measures and must remain separate attributes.

Joining on Rank would incorrectly pair HESTA and REST at ranks 7 and 8.

### Structural Join Judgement

**SAFE**

The later time/scope audit reduced the overall analytical judgement to CONDITIONAL because explicit time fields are absent from both CSVs.

### Evidence

- `04d_superannuation_turnover_assets_join_audit.csv`
- `04d_superannuation_turnover_assets_matches.csv`
- `04d_superannuation_turnover_assets_unmatched.csv`

---

## 5.3 J03 — State Overview ↔ State Top100 Summary

### Join Dimension

State

### Result

- State Overview: 8 rows / 8 unique State/Territory keys;
- State Top100 Summary: 8 rows / 8 unique keys;
- matched: 8/8;
- unmatched: 0;
- cardinality: 1:1;
- row multiplication risk: LOW.

### Interpretation

The State key itself aligns cleanly.

However, the measures do not represent the same population.

State Overview provides broader CME state-level context, while State Top100 Summary represents the Top100 organisation population.

The tables can therefore be connected, but their measures must remain explicitly labelled by scope.

### Join Judgement

**CONDITIONAL**

### Required Handling

Do not treat Top100 state measures as equivalent to total or broader CME state measures.

### Evidence

- `04e_state_overview_top100_summary_join_audit.csv`
- `04e_state_overview_top100_summary_matches.csv`
- `04e_state_overview_top100_summary_unmatched.csv`

---

## 5.4 J04 — State Overview ↔ State×Industry Turnover

### Join Dimension

State

### Result

State Overview contained all 8 Australian States/Territories.

State×Industry Turnover contained:

- 28 rows;
- 6 unique States;
- 5 unique Industries.

Six States matched:

- NSW
- QLD
- SA
- TAS
- VIC
- WA

Two State Overview records were unmatched:

- ACT
- NT

The relationship was 1:M.

For example, one State Overview row can connect to several Industry rows.

### Row Multiplication Risk

**PRESENT**

State-level values would repeat across the multiple Industry rows created by the join.

### Interpretation

The join can be useful for contextual analysis, but a State-level value must not be summed after being repeated across Industry rows.

There is also a scope difference:

- State Overview = broader CME context;
- State×Industry Turnover = Top100 turnover by State and Industry.

### Join Judgement

**CONDITIONAL**

### Required Handling

Do not sum repeated State-level measures after the join, and retain ACT/NT as explicit coverage gaps.

### Evidence

- `04f_state_overview_industry_turnover_join_audit.csv`
- `04f_state_industry_cardinality.csv`
- `04f_state_overview_industry_turnover_unmatched.csv`

---

## 5.5 J05 — Industry Overview ↔ Industry×State Turnover

### Join Dimension

Industry

### Result

Industry Overview contained five Industry snapshot categories.

Industry×State Turnover contained:

- 28 rows;
- 5 Industries;
- 6 States.

For this specific pair:

- exact Industry overlap: 5/5;
- normalised overlap: 5/5;
- unmatched Industries: 0.

The matched labels were:

- Agribusiness and Fisheries
- Financial Services
- Health Insurance
- Motoring Services
- Wholesaling and Purchasing Services

The relationship was 1:M.

Industry-level row distribution was:

- Agribusiness and Fisheries → 5 State rows;
- Financial Services → 6;
- Health Insurance → 6;
- Motoring Services → 6;
- Wholesaling and Purchasing Services → 5.

Total expected joined rows = 28, matching the actual State×Industry dataset.

### Row Multiplication Risk

**PRESENT**

One Industry Overview value can repeat across multiple State rows.

### Interpretation

Industry labels align perfectly for this specific pair.

However, this must not be generalised to the entire NME dataset because Step 4B and other audits identified Industry naming variation elsewhere.

### Join Judgement

**CONDITIONAL**

### Required Handling

Do not aggregate repeated Industry-level measures after the 1:M join, and do not assume the same Industry labels are interchangeable across all NME datasets.

### Evidence

- `04g_industry_overview_state_turnover_join_audit.csv`
- `04g_industry_state_cardinality.csv`
- `04g_industry_overview_state_turnover_unmatched.csv`

---

## 5.6 J06 — Industry Leading Organisations ↔ State Leading Organisations

### Join Dimension

Organisation

### Result

Industry Leading Organisations:

- 47 rows;
- 47 unique organisations.

State Leading Organisations:

- 66 rows;
- 65 unique organisations.

Organisation overlap:

- exact overlap: 31;
- normalised overlap: 31;
- Industry-only: 16;
- State-only: 34.

Again, conservative name normalisation did not create additional matches.

### Duplicate Organisation

One duplicate organisation key occurred in the State table:

`People First Bank`

Industry Leading source:

- QLD
- Financial Services

State Leading source:

- QLD
- Financial Services
- SA
- Financial Services

Therefore:

- 30 matched organisation keys were 1:1;
- 1 matched organisation key was 1:M;
- expected joined rows: 32;
- actual joined rows: 32.

### Row Multiplication Risk

**PRESENT**

### Attribute Consistency

State:

- comparable rows: 32;
- matching: 31;
- match rate: 96.88%.

The single State mismatch resulted from the People First Bank multi-State representation.

Industry:

- comparable rows: 32;
- matching: 24;
- match rate: 75.00%.

Observed Industry label differences included:

- `Agribusiness and Fisheries` ↔ `Agribusiness`;
- `Agribusiness and Fisheries` ↔ `Fishing`;
- `Wholesaling and Purchasing Services` ↔ `Purchasing`;
- `Wholesaling and Purchasing Services` ↔ `Purchasing Services`.

### Interpretation

Organisation is a useful join dimension, but it cannot automatically be treated as a universal 1:1 key.

This audit also provided direct evidence that Industry classifications vary internally within the NME data.

### Join Judgement

**CONDITIONAL**

### Required Handling

Review duplicate organisation keys and State/Industry attributes before merging.

A separate Industry classification crosswalk is required for broader NME integration and later external workforce-data integration.

### Evidence

- `04h_leading_organisations_join_audit.csv`
- `04h_leading_organisations_matches.csv`
- `04h_leading_organisations_unmatched.csv`
- `04h_leading_organisations_duplicate_keys.csv`

---

# 6. Step 4D — Time and Scope Compatibility

## Objective

Step 4D added temporal and analytical-scope checks to the structural join results.

A structurally valid join is not necessarily analytically valid if the datasets represent different periods or populations.

## Time-field Findings

Among the datasets used in the six audited pairs:

Explicit `Period=FY2024-25` was confirmed in:

- `nme_industry_state_turnover_2024_25.csv`;
- `nme_industry_overview_2024_25.csv`;
- `nme_industry_leading_organisations_2024_25.csv`.

Several other pair datasets did not contain an explicit recognised `Year` or `Period` field.

Their filenames indicate a 2024-25 reporting context, but the audit deliberately did not treat the filename alone as field-level temporal evidence.

### Time Compatibility Results

- J01 — NOT EXPLICIT / REVIEW
- J02 — NOT EXPLICIT / REVIEW
- J03 — NOT EXPLICIT / REVIEW
- J04 — NOT EXPLICIT / REVIEW
- J05 — ALIGNED
- J06 — NOT EXPLICIT / REVIEW

J05 was the only pair where both datasets explicitly contained `Period=FY2024-25`.

### Important Interpretation

`NOT EXPLICIT / REVIEW` does **not** mean that the datasets were proven to come from different periods.

It means that explicit field-level evidence was insufficient to confirm temporal equivalence within the CSVs themselves.

## Scope Compatibility Results

- ALIGNED: 1 pair
- CONDITIONAL: 5 pairs

J02 had aligned organisational scope because the same ten superannuation organisations appeared in both datasets.

The remaining pairs contained differences such as:

- different Top100 populations;
- broader CME versus Top100 scope;
- Industry-level versus Industry×State scope; or
- partially overlapping leading-organisation populations.

## Combined Step 4D Result

All six pairs were classified as:

**CONDITIONAL**

This is intentionally conservative.

For J02, the structural join itself was SAFE, but the combined analytical judgement became CONDITIONAL because explicit time-field compatibility could not be confirmed from the CSV fields.

### Evidence

- `04i_nme_time_field_inventory.csv`
- `04i_nme_time_scope_compatibility_audit.csv`

---

# 7. Step 4E — Final NME Joinability Matrix

## Objective

The final stage consolidated the verified findings from Steps 4A–4D into one analytical decision matrix.

The final output records:

- join pair;
- left and right datasets;
- join dimension;
- actual join fields;
- key coverage;
- cardinality;
- time compatibility;
- scope compatibility;
- duplication risk;
- label/key issues;
- population/scope issues;
- final joinability;
- required analytical handling; and
- supporting evidence files.

## Final Results

| Join ID | Join Pair | Key | Cardinality | Final Joinability |
|---|---|---|---|---|
| J01 | Top100 Turnover ↔ Top100 Assets | Organisation | 1:1 matched | CONDITIONAL |
| J02 | Superannuation Turnover ↔ Assets | Organisation | 1:1 | CONDITIONAL |
| J03 | State Overview ↔ State Top100 Summary | State | 1:1 | CONDITIONAL |
| J04 | State Overview ↔ State×Industry Turnover | State | 1:M | CONDITIONAL |
| J05 | Industry Overview ↔ Industry×State Turnover | Industry | 1:M | CONDITIONAL |
| J06 | Industry Leading ↔ State Leading Organisations | Organisation | mixed 1:1 / 1:M | CONDITIONAL |

Final count:

- SAFE: 0
- CONDITIONAL: 6
- UNSAFE: 0

### Meaning of CONDITIONAL

`CONDITIONAL` does not mean that the datasets cannot be joined.

It means that a join is usable only when its documented conditions are respected.

These conditions include:

- restricting analysis to confirmed overlapping populations;
- preserving scope labels;
- avoiding aggregation of repeated higher-level measures after 1:M joins;
- not treating Rank as a universal key;
- reviewing duplicate organisation keys;
- retaining unmatched geographic coverage;
- checking temporal meaning where explicit fields are absent; and
- using an Industry classification crosswalk where necessary.

### Validation

- expected six final join pairs: PASS
- J01–J06 order: PASS
- final matrix schema: PASS
- consistency with previous Step 4 findings: PASS
- final matrix output: PASS
- validation evidence: PASS
- Step 4E execution validation: PASS

### Evidence

- `04_nme_joinability_matrix.csv`
- `04j_nme_joinability_matrix_validation.csv`

---

# 8. Main Findings from Step 4

The Step 4 audit produced several important findings for later Persona 3 analysis.

## 8.1 Shared Columns Are Not Sufficient Evidence of Joinability

A column named State, Industry, Organisation or Rank cannot automatically be used as a join key.

Actual values, uniqueness, cardinality, scope and meaning must also be checked.

## 8.2 State Is Structurally Strong but Scope Still Matters

State showed strong structural compatibility in several NME datasets.

For example, State Overview and State Top100 Summary matched 8/8 State/Territory keys.

However, broader CME measures and Top100 measures represent different populations and must not be treated as equivalent.

## 8.3 Industry Requires Explicit Classification Management

Some Industry datasets align exactly, particularly the five snapshot Industries in J05.

However, the NME dataset also uses different Industry labels for related categories.

Therefore, broader integration requires an explicit Industry classification crosswalk rather than informal label substitution.

## 8.4 Organisation Names Are Useful but Population Overlap Varies

Organisation-level joins can be strong where populations align, such as the Superannuation Top10.

Other datasets have only partial organisation overlap.

For example:

- Top100 Turnover ↔ Assets: 68 matched organisations;
- Industry Leading ↔ State Leading: 31 matched organisations.

Therefore, shared `Name` or `Organisation` fields do not imply identical populations.

## 8.5 Rank Is Not a Universal Join Key

The Superannuation audit demonstrated that Rank depends on the measure being ranked.

HESTa and REST changed positions between turnover and assets.

Therefore, Rank should normally be retained as an attribute rather than used as a cross-dataset identity key.

## 8.6 One-to-Many Joins Create Overcounting Risk

State→State×Industry and Industry→Industry×State joins repeat higher-level measures.

Those repeated values must not be summed as though each repeated row represented a new independent observation.

## 8.7 Time Evidence Is Not Explicit in Every Dataset

Several datasets appear to belong to the 2024-25 reporting context based on their file naming and extraction context, but explicit `Year` or `Period` fields are not consistently present.

Temporal compatibility should therefore be documented rather than silently assumed.

---

# 9. Implications for Persona 3

Persona 3 requires combining CME context with external workforce evidence.

Step 4 shows that NME can provide useful contextual dimensions such as:

- State/Territory;
- Industry/Sector;
- CME organisation scale;
- turnover/revenue;
- assets;
- membership;
- employment; and
- organisation-level context.

However, later integration must preserve the granularity and scope of each measure.

For Persona 3 this means:

### Q1 — Combined Workforce Pressure by Sector/State

NME State and Industry context can contribute to CME exposure and scale.

However, any later workforce-pressure data must be mapped carefully to NME State and Industry dimensions, and Industry classification differences will require explicit reconciliation.

### Q2 — Cross-sector Occupation Risk and Drivers

The NME dataset does not provide the occupation-level workforce spine required for this question.

External occupation data will therefore be necessary, and its Industry classification cannot simply be joined to NME Industry labels without a crosswalk.

### Q3 — Workforce Partnership Priorities

NME can help identify where CME scale or coverage may make an intervention more consequential.

However, CME scale must remain separate from evidence about workforce shortages, future demand, training gaps, retention or intervention feasibility.

Step 4 therefore establishes the integration rules that must be followed when external workforce datasets are introduced.

---

# 10. Data Quality and Audit Controls Applied

Several controls were used during Step 4:

- all 22 NME CSV datasets were considered during join-dimension inspection;
- false-positive candidate keys were identified and corrected;
- exact and conservative normalised key overlap were compared;
- unmatched records were retained as evidence rather than discarded;
- duplicate keys were explicitly inspected;
- join cardinality was calculated before analytical merging;
- expected merge-row counts were compared with actual merge behaviour;
- scope differences were explicitly documented;
- time compatibility was not inferred solely from filenames;
- Rank was treated as measure-specific rather than a universal identifier;
- no semantic Industry crosswalk was invented;
- source datasets were not modified; and
- no final analytical merged dataset was created.

These controls were intended to prevent silent duplication, overcounting, incorrect population assumptions and unsupported cross-dataset mappings.

---

# 11. Step 4 Outputs

## Final Output

- `persona3/NME/feasibility/04_nme_joinability_matrix.csv`

## Supporting Evidence

- `04a_nme_join_key_inventory.csv`
- `04b_nme_column_inventory.csv`
- `04b_nme_join_dimension_reconciliation.csv`
- `04c_top100_turnover_assets_join_audit.csv`
- `04c_top100_turnover_assets_unmatched.csv`
- `04d_superannuation_turnover_assets_join_audit.csv`
- `04d_superannuation_turnover_assets_matches.csv`
- `04d_superannuation_turnover_assets_unmatched.csv`
- `04e_state_overview_top100_summary_join_audit.csv`
- `04e_state_overview_top100_summary_matches.csv`
- `04e_state_overview_top100_summary_unmatched.csv`
- `04f_state_overview_industry_turnover_join_audit.csv`
- `04f_state_industry_cardinality.csv`
- `04f_state_overview_industry_turnover_unmatched.csv`
- `04g_industry_overview_state_turnover_join_audit.csv`
- `04g_industry_state_cardinality.csv`
- `04g_industry_overview_state_turnover_unmatched.csv`
- `04h_leading_organisations_join_audit.csv`
- `04h_leading_organisations_matches.csv`
- `04h_leading_organisations_unmatched.csv`
- `04h_leading_organisations_duplicate_keys.csv`
- `04i_nme_time_field_inventory.csv`
- `04i_nme_time_scope_compatibility_audit.csv`
- `04j_nme_joinability_matrix_validation.csv`

## Scripts

- `45_inspect_nme_join_keys.py`
- `46_reconcile_nme_join_dimensions.py`
- `47_audit_top100_turnover_assets_join.py`
- `48_audit_superannuation_join.py`
- `49_audit_state_overview_top100_summary_join.py`
- `50_audit_state_overview_industry_turnover_join.py`
- `51_audit_industry_overview_state_turnover_join.py`
- `52_audit_leading_organisations_join.py`
- `53_audit_nme_time_scope_compatibility.py`
- `54_build_nme_joinability_matrix.py`

---

# 12. Step 4 Conclusion

Step 4 confirms that the structured NME datasets contain several useful internal join paths, but none of the six audited analytical joins should be used without documented conditions.

The key issue is not whether the datasets can technically be merged. The key issue is whether the merged result preserves the correct:

- population;
- granularity;
- scope;
- time meaning;
- classification; and
- aggregation logic.

The final NME Joinability Matrix therefore acts as a control layer for later Persona 3 analysis.

It prevents technically valid joins from being mistaken for analytically valid joins.

---

# 13. Next Step

The next feasibility stage is:

## Step 5 — Persona 3 Question Feasibility Test

Step 5 will evaluate the three Persona 3 strategic questions directly against the verified NME evidence from:

- Step 1 — Dataset Inventory;
- Step 2 — Persona 3 Data Requirements;
- Step 3 — Granularity and Coverage Audit; and
- Step 4 — Joinability Audit.

The objective will be to determine, for each question:

- what NME can answer directly;
- what NME can support only as contextual evidence;
- what cannot be answered from NME;
- which missing variables block the analysis; and
- whether the question is FULL, PARTIAL or NOT FEASIBLE using NME alone.

This will then provide the basis for Step 6 — the External Data Gap Register and next-source requirements.
