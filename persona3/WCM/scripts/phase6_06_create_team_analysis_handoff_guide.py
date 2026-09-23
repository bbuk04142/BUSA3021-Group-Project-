from pathlib import Path
import pandas as pd

print("=" * 108)
print("WCM PHASE 6 - STEP 06")
print("CREATE TEAM ANALYSIS HANDOFF GUIDE")
print("=" * 108)

master_path = Path(
    "persona3/WCM/analysis_package/data/"
    "wcm_persona3_analysis_master.csv"
)

output_path = Path(
    "persona3/WCM/analysis_package/"
    "WCM_Team_Analysis_Handoff_Log.md"
)

master = pd.read_csv(master_path)

# ------------------------------------------------------------------
# Validate master before documenting it
# ------------------------------------------------------------------

print("\n[1] VALIDATE MASTER INPUT")

assert master.shape == (339, 27)
assert master["organisation_match_key"].is_unique

membership = (
    master["ranking_membership"]
    .value_counts()
    .to_dict()
)

assert membership == {
    "BOTH": 261,
    "TURNOVER_ONLY": 39,
    "GDP_ONLY": 39,
}

assert master["turnover_rank_2023"].notna().sum() == 300
assert master["gdp_rank_2023"].notna().sum() == 300

australia = master[
    master["country_standardised"].eq("Australia")
]

assert len(australia) == 3

print("Master shape:              PASS")
print("Unique organisation keys:  PASS")
print("Ranking membership:        PASS")
print("Turnover coverage:         PASS")
print("GDP coverage:              PASS")
print("Australian coverage:       PASS")

# ------------------------------------------------------------------
# Handoff guide
# ------------------------------------------------------------------

print("\n[2] BUILD HANDOFF GUIDE")

content = """# WCM Team Analysis Handoff Guide

## 1. Purpose

This package provides the analysis-ready World Cooperative Monitor (WCM) dataset prepared for Persona 3 — **CME Workforce Development Adviser Maya**.

The package is designed so that team members can use the validated WCM data for downstream analysis without rerunning the PDF extraction, reconciliation, cleaning and standardisation workflow.

The main analysis file is:

`data/wcm_persona3_analysis_master.csv`

The detailed technical audit trail remains in:

`../logs/PROCESS_LOG.md`

---

## 2. Analysis Master Dataset

### File

`data/wcm_persona3_analysis_master.csv`

### Grain

**One row per source-supported organisation appearing in either of the two WCM 2025 Top 300 ranking datasets used in this project.**

The master contains:

- **339 unique organisations**
- **261** organisations appearing in both rankings
- **39** organisations appearing only in the turnover ranking
- **39** organisations appearing only in the turnover/GDP-per-capita ranking

The 339 rows are the **union of two separate Top 300 rankings**.

They must **not** be interpreted as a WCM “Top 339” ranking.

---

## 3. Ranking Membership

Use `ranking_membership` to identify the source coverage of each organisation.

| Value | Meaning |
|---|---|
| `BOTH` | Organisation appears in both WCM ranking datasets |
| `TURNOVER_ONLY` | Organisation appears only in the turnover ranking |
| `GDP_ONLY` | Organisation appears only in the turnover/GDP-per-capita ranking |

Structural blanks caused by ranking membership are expected.

For example:

- a `TURNOVER_ONLY` organisation has no GDP-ranking fields;
- a `GDP_ONLY` organisation has no turnover-ranking or employee fields.

These structural blanks should **not automatically be treated as data-quality errors or imputed**.

---

## 4. Core Identity Fields

### `organisation_match_key`

Validated technical linkage key used to reconcile organisations across the two WCM ranking datasets.

Use this field for joins.

It is unique across all 339 master rows.

### `organisation_name`

Analyst-friendly representative organisation name.

Construction rule:

1. use the standardised turnover-ranking organisation name when available;
2. otherwise use the standardised GDP-ranking organisation name.

This field is intended for reporting, tables and visualisations.

### `country_standardised`

Standardised country label.

### `economic_activity_standardised`

Standardised WCM economic-activity category.

### `type_standardised`

Standardised WCM organisation type.

---

## 5. Turnover-Ranking Fields

The following fields relate specifically to the WCM turnover ranking:

- `turnover_rank_2023`
- `turnover_rank_2021`
- `turnover_2023_usd_bn`
- `turnover_economic_data_source`
- `turnover_source_quality_flag`
- `turnover_source_pdf_page`

Turnover-ranking data are available for **300 organisations**.

### Important interpretation

WCM turnover is not fully economically comparable across all sectors.

The report uses sector-appropriate measures, including banking income for financial institutions and premium income for insurance organisations.

Therefore, turnover should not automatically be interpreted as an identical accounting measure across all economic activities.

---

## 6. Employee Fields

Employee information originates from the turnover ranking.

Relevant fields include:

- `employees_2023`
- `employee_reference_date_raw`
- `employee_reference_date_standardised`
- `employee_reference_period_raw_type`
- `employee_reference_date_quality_flag`
- `employee_measure_type_standardised`
- `employee_data_source_standardised`
- `employee_data_availability_flag`

Within the 300 turnover-ranking organisations:

- **154** have complete employee records;
- **146** have missing employee records.

Employee measures also include both **Headcount** and **FTE**, which must not be treated as automatically equivalent.

A known source-level date anomaly is retained for Danish Crown Amba:

`31/9/2023`

It is deliberately preserved in the raw field and flagged rather than silently corrected.

---

## 7. Turnover/GDP-per-Capita Ranking Fields

The following fields relate specifically to the second WCM ranking:

- `gdp_rank_2023`
- `gdp_rank_2021`
- `turnover_gdp_per_capita_2023`
- `gdp_source_standardised`
- `gdp_economic_activity_quality_flag`
- `gdp_source_quality_flag`
- `gdp_source_pdf_page`

GDP-ranking data are available for **300 organisations**.

### Important interpretation

`turnover_gdp_per_capita_2023` is a WCM contextual ratio.

It must **not** be interpreted as:

- an organisation's percentage contribution to national GDP;
- the organisation's share of GDP;
- a direct measure of national economic contribution.

---

## 8. Australian Organisations in the WCM Master

The master contains three Australian organisations:

| Organisation | Economic activity | Type |
|---|---|---|
| Co-operative Bulk Handling (CBH Group) | Agriculture and food industries | Producer |
| Hospital Contribution Fund (HCF) | Insurance | Mutual |
| Capricorn Society | Wholesale and retail trade | Producer |

All three appear in both WCM ranking datasets.

These organisations are useful as WCM-supported Australian examples and economic-scale evidence.

However, they must **not** be treated as the full Australian co-operative and mutual enterprise population.

---

## 9. Relationship to Persona 3 Questions

### Q1

**Which Australian CME sectors and states face the greatest combined workforce pressure, considering occupation shortages, projected employment growth and the number and economic significance of CMEs operating in each sector?**

WCM contribution: **PARTIAL**

WCM can support broad CME sector context and selected economic-scale evidence.

WCM does not directly provide:

- Australian state/territory location;
- occupation shortages;
- projected employment growth;
- a complete count of Australian CMEs by sector.

---

### Q2

**Which occupations create the most widespread workforce risk across multiple CME sectors, and are these shortages primarily associated with training, suitability or employee-retention gaps?**

WCM contribution: **MISSING**

WCM does not directly provide:

- occupation identity;
- occupation shortage status;
- cross-sector occupation occurrence;
- training-gap evidence;
- suitability-gap evidence;
- employee-retention shortage drivers.

WCM sector information may provide context, but context alone is not sufficient to answer Q2.

---

### Q3

**Where should BCCM prioritise cross-CME workforce initiatives, based on shortage severity, geographic overlap, projected demand and the number of potentially affected organisations?**

WCM contribution: **PARTIAL**

WCM provides limited geographic and sector context.

It does not directly provide:

- shortage severity;
- Australian state-level geographic overlap;
- projected workforce demand;
- a complete count of potentially affected Australian CME organisations.

---

## 10. Relationship to NME and External Workforce Data

WCM should not be analysed as a standalone workforce dataset.

For Persona 3, its primary role is to provide:

- WCM sector taxonomy/context;
- large-CME economic-scale evidence;
- selected Australian organisation examples;
- supporting source and methodology context.

The next integration stage should compare this WCM master with the NME analysis master before final external-data requirements are confirmed.

The recommended evidence sequence is:

**NME + WCM coverage review → remaining data-gap identification → external workforce data collection → cross-source integration → Q1/Q2/Q3 analysis**

Likely external workforce evidence will need to come from sources such as Jobs and Skills Australia, ABS and relevant employment projections, but exact external requirements should be confirmed after the NME/WCM coverage review rather than assumed from WCM alone.

---

## 11. Important Analytical Limitations

Team members should observe the following controls:

1. The 339-row master is a union of two rankings, not a Top 339 ranking.
2. WCM Top 300 organisations are not the Australian CME population.
3. The three Australian organisations are examples within the WCM rankings, not a complete Australian list.
4. WCM economic-activity categories are not automatically equivalent to ABS/ANZSIC or JSA classifications.
5. Cross-source sector mapping must be explicitly documented.
6. Turnover measures are not fully comparable across sectors.
7. The turnover/GDP-per-capita ratio is contextual and is not GDP contribution.
8. Employee data are incomplete and mix Headcount and FTE.
9. Missing ranking-specific values may be structural because the organisation appears in only one ranking.
10. No unsupported imputation, fuzzy auto-merging or automatic outlier deletion was applied during preparation.

---

## 12. Provenance and Detailed Validation

The analysis master is a compact downstream-analysis layer.

It does not replace the cleaned source datasets.

Detailed source-specific values remain available in:

`../../cleaned_data/wcm_top300_turnover_cleaned.csv`

and

`../../cleaned_data/wcm_top300_turnover_gdp_per_capita_cleaned.csv`

The complete extraction, validation, reconciliation, cleaning and feasibility history is documented in:

`../../logs/PROCESS_LOG.md`

Team members normally should use the analysis master for analysis and consult the cleaned datasets or process log when source-level detail or validation evidence is required.

---

## 13. Recommended Team Use

For normal downstream work:

**Start with `data/wcm_persona3_analysis_master.csv`.**

Use:

- `organisation_match_key` for technical joins;
- `organisation_name` for human-readable reporting;
- standardised country/activity/type fields for grouping;
- `ranking_membership` before interpreting missing ranking-specific fields;
- ranking-specific measures only within their documented meaning.

Do not overwrite the master file during exploratory analysis.

Create separate analysis outputs so that the validated handoff dataset remains unchanged.
"""

# ------------------------------------------------------------------
# Write
# ------------------------------------------------------------------

output_path.parent.mkdir(
    parents=True,
    exist_ok=True
)

output_path.write_text(
    content,
    encoding="utf-8"
)

print(f"Created: {output_path}")

# ------------------------------------------------------------------
# Read-back checks
# ------------------------------------------------------------------

print("\n[3] HANDOFF GUIDE READ-BACK QA")

check = output_path.read_text(
    encoding="utf-8"
)

required_phrases = [
    "339 unique organisations",
    "261",
    "TURNOVER_ONLY",
    "GDP_ONLY",
    "Top 339",
    "154",
    "146",
    "31/9/2023",
    "Co-operative Bulk Handling (CBH Group)",
    "Hospital Contribution Fund (HCF)",
    "Capricorn Society",
    "Q1",
    "Q2",
    "Q3",
    "PARTIAL",
    "MISSING",
    "NME + WCM coverage review",
    "organisation_match_key",
    "ranking_membership",
    "PROCESS_LOG.md",
]

missing = [
    phrase
    for phrase in required_phrases
    if phrase not in check
]

print(f"Document characters: {len(check):,}")
print(f"Required traceability items missing: {len(missing)}")

for item in missing:
    print(f"MISSING: {item}")

assert not missing

phase5_q1 = (
    "WCM contribution: **PARTIAL**"
    in check
)

phase5_q2 = (
    "WCM contribution: **MISSING**"
    in check
)

assert phase5_q1
assert phase5_q2

# Protect authoritative Q3 wording.
q3 = (
    "Where should BCCM prioritise cross-CME workforce initiatives, "
    "based on shortage severity, geographic overlap, projected demand "
    "and the number of potentially affected organisations?"
)

assert q3 in check

print("Core master interpretation: PASS")
print("Australian coverage:        PASS")
print("Persona 3 Q1/Q2/Q3:         PASS")
print("Q3 authoritative wording:   PASS")
print("NME/WCM next-stage guidance: PASS")
print("Provenance guidance:         PASS")

print("\n" + "=" * 108)
print("PHASE 6 STEP 06 TEAM HANDOFF GUIDE CREATION COMPLETE")
print("=" * 108)

print("\nModified/created:")
print(f"- CREATED: {output_path}")
print("- Master CSV was NOT modified.")
print("- Cleaned datasets were NOT modified.")
print("- PROCESS_LOG.md was NOT modified.")
