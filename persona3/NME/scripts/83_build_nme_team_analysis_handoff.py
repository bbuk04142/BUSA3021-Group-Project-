from pathlib import Path
import pandas as pd
import hashlib
import sys

# ============================================================
# STEP 9B / 9C
# NME Persona 3 Team Analysis Handoff Package
#
# Purpose:
# - Validate the final team-facing NME analysis package
# - Confirm the Master and seven Core source datasets
# - Confirm Step 7 feasibility conclusions are available
# - Generate a concise team guide explaining:
#   * what to open first
#   * how to use the Master
#   * what NME can and cannot answer
#   * Q1 / Q2 / Q3 feasibility
#   * grain and scope limitations
#   * external workforce-data gaps
#   * source cross-check procedure
# ============================================================

ROOT = Path("persona3/NME")
PACKAGE = ROOT / "analysis_package"
CORE_PACKAGE = PACKAGE / "core_sources"
CURATION = ROOT / "curation"

MASTER_NAME = "NME_Persona3_Internal_Analysis_Master.csv"
MASTER = PACKAGE / MASTER_NAME
GUIDE = PACKAGE / "NME_TEAM_ANALYSIS_GUIDE.md"

EXPECTED_MASTER_ROWS = 138

EXPECTED_GRAINS = {
    "National",
    "State",
    "Industry",
    "State x Industry",
}

EXPECTED_METRICS = {
    "Combined_Assets_AUD",
    "Combined_Turnover_AUD",
    "Direct_Employment",
    "Top100_Assets_Under_Management_AUD",
    "Top100_Combined_Revenue_AUD",
    "Top100_Gross_Revenue_AUD",
    "Top100_Organisation_Count",
    "Top100_State_Industry_Turnover_AUD",
    "Total_CME_Organisations",
}

CORE_FILES = [
    "nme_employment_2025.csv",
    "nme_industry_overview_2024_25.csv",
    "nme_industry_state_turnover_2024_25.csv",
    "nme_top100_industry_count_2024_25.csv",
    "nme_top100_industry_revenue_2024_25.csv",
    "nme_state_overview_2024_25.csv",
    "nme_state_top100_summary_2024_25.csv",
]

EXPECTED_MASTER_COLUMNS = {
    "Record_ID",
    "Record_Level",
    "State",
    "State_Name",
    "Industry",
    "Metric",
    "Value",
    "Unit",
    "Period",
    "Scope",
    "Coverage",
    "Relevant_Questions",
    "Source_Dataset",
    "Source_Row",
    "Source_Page",
    "Secondary_Source_Page",
    "Interpretation_Note",
}

# ============================================================
# Helper functions
# ============================================================

def sha256(path):
    h = hashlib.sha256()

    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)

    return h.hexdigest()


def locate_one(filename, exclude_package=False):
    matches = []

    for path in ROOT.rglob(filename):
        if not path.is_file():
            continue

        if exclude_package and PACKAGE in path.parents:
            continue

        matches.append(path)

    return matches


def fail(message):
    print(f"ERROR: {message}")
    sys.exit(1)


# ============================================================
# 1. Required package checks
# ============================================================

if not PACKAGE.exists():
    fail(f"Analysis package does not exist: {PACKAGE}")

if not CORE_PACKAGE.exists():
    fail(f"Core source package does not exist: {CORE_PACKAGE}")

if not MASTER.exists():
    fail(f"Packaged Master does not exist: {MASTER}")

missing_core = [
    filename
    for filename in CORE_FILES
    if not (CORE_PACKAGE / filename).exists()
]

if missing_core:
    print("ERROR: Missing Core source files:")
    for filename in missing_core:
        print(f"  - {filename}")
    sys.exit(1)

# ============================================================
# 2. Load and validate Master
# ============================================================

master = pd.read_csv(
    MASTER,
    keep_default_na=False
)

checks = []

checks.append((
    "Packaged Master contains exactly 138 observations",
    len(master) == EXPECTED_MASTER_ROWS
))

checks.append((
    "Packaged Master contains all expected columns",
    EXPECTED_MASTER_COLUMNS.issubset(set(master.columns))
))

checks.append((
    "Packaged Master contains exactly four controlled grains",
    set(master["Record_Level"]) == EXPECTED_GRAINS
))

checks.append((
    "Packaged Master contains exactly nine canonical metrics",
    set(master["Metric"]) == EXPECTED_METRICS
))

checks.append((
    "Packaged Master contains seven source datasets",
    master["Source_Dataset"].nunique() == 7
))

checks.append((
    "Packaged Master Record_ID values are unique",
    master["Record_ID"].nunique() == len(master)
))

checks.append((
    "Source dataset is populated for every Master observation",
    master["Source_Dataset"]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
))

checks.append((
    "Source row is populated for every Master observation",
    pd.to_numeric(
        master["Source_Row"],
        errors="coerce"
    )
    .notna()
    .all()
))

# ============================================================
# 3. Verify packaged Master against Step 8 Master
# ============================================================

step8_master = CURATION / MASTER_NAME

if not step8_master.exists():
    fail(f"Step 8 Master does not exist: {step8_master}")

checks.append((
    "Packaged Master is byte-for-byte identical to Step 8 Master",
    sha256(MASTER) == sha256(step8_master)
))

# ============================================================
# 4. Verify seven packaged Core sources against originals
# ============================================================

core_hash_results = []

for filename in CORE_FILES:

    original_matches = locate_one(
        filename,
        exclude_package=True
    )

    if len(original_matches) != 1:
        fail(
            f"Expected exactly one original source for {filename}, "
            f"found {len(original_matches)}"
        )

    original = original_matches[0]
    packaged = CORE_PACKAGE / filename

    match = sha256(original) == sha256(packaged)

    core_hash_results.append(
        (filename, original, match)
    )

checks.append((
    "All seven packaged Core source files match their originals",
    all(match for _, _, match in core_hash_results)
))

# ============================================================
# 5. Locate Step 7 feasibility evidence
# ============================================================

step7_question_matches = locate_one(
    "07b_nme_persona3_final_question_synthesis.csv"
)

step7_summary_matches = locate_one(
    "07_nme_final_feasibility_summary.csv"
)

checks.append((
    "Step 7 question synthesis is available",
    len(step7_question_matches) == 1
))

checks.append((
    "Step 7 final feasibility summary is available",
    len(step7_summary_matches) == 1
))

step7_text = ""

if len(step7_question_matches) == 1:
    qdf = pd.read_csv(
        step7_question_matches[0],
        keep_default_na=False
    )

    step7_text += " ".join(
        qdf.astype(str)
        .fillna("")
        .values
        .flatten()
        .tolist()
    )

if len(step7_summary_matches) == 1:
    sdf = pd.read_csv(
        step7_summary_matches[0],
        keep_default_na=False
    )

    step7_text += " " + " ".join(
        sdf.astype(str)
        .fillna("")
        .values
        .flatten()
        .tolist()
    )

step7_upper = step7_text.upper()

checks.append((
    "Step 7 evidence contains PARTIAL feasibility result",
    "PARTIAL" in step7_upper
))

checks.append((
    "Step 7 evidence contains NOT FEASIBLE result",
    "NOT FEASIBLE" in step7_upper
))

# ============================================================
# 6. Controlled Master summaries
# ============================================================

record_counts = (
    master["Record_Level"]
    .value_counts()
    .to_dict()
)

metric_counts = (
    master["Metric"]
    .value_counts()
    .to_dict()
)

# ============================================================
# 7. Build Team Analysis Guide
# ============================================================

guide_text = f"""# NME Persona 3 - Team Analysis Guide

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

- **{len(master)} observations**
- **{master["Source_Dataset"].nunique()} source datasets**
- **{master["Record_Level"].nunique()} analytical record levels**
- **{master["Metric"].nunique()} canonical metrics**

### Record levels

- National: {record_counts.get("National", 0)}
- State: {record_counts.get("State", 0)}
- Industry: {record_counts.get("Industry", 0)}
- State x Industry: {record_counts.get("State x Industry", 0)}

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

Master observations: {metric_counts.get("Combined_Assets_AUD", 0)}

### `Combined_Turnover_AUD`

Combined CME turnover.

Use as economic-significance context.

Master observations: {metric_counts.get("Combined_Turnover_AUD", 0)}

### `Direct_Employment`

Direct CME employment.

Use as employment-scale context.

**Do not interpret Direct Employment as evidence of workforce shortage or projected demand.**

Master observations: {metric_counts.get("Direct_Employment", 0)}

### `Top100_Assets_Under_Management_AUD`

Assets under management reported for Top 100 context.

**Top 100 does not represent the complete CME population.**

Master observations: {metric_counts.get("Top100_Assets_Under_Management_AUD", 0)}

### `Top100_Combined_Revenue_AUD`

Combined revenue for Top 100 context.

Use only within the stated Top 100 scope.

Master observations: {metric_counts.get("Top100_Combined_Revenue_AUD", 0)}

### `Top100_Gross_Revenue_AUD`

Gross revenue reported for Top 100 industry context.

Use as economic-significance context only.

Master observations: {metric_counts.get("Top100_Gross_Revenue_AUD", 0)}

### `Top100_Organisation_Count`

Number of Top 100 organisations represented in the relevant grouping.

**This is not the number of organisations affected by a workforce shortage.**

Master observations: {metric_counts.get("Top100_Organisation_Count", 0)}

### `Top100_State_Industry_Turnover_AUD`

Turnover for State x Industry Top 100 observations.

Use as geographic and industry economic context.

**Do not interpret high turnover or concentration as workforce pressure.**

Master observations: {metric_counts.get("Top100_State_Industry_Turnover_AUD", 0)}

### `Total_CME_Organisations`

Total CME organisation count for the relevant source grouping.

Use as CME scale / exposure context.

**This does not directly measure the number of organisations affected by an occupation shortage.**

Master observations: {metric_counts.get("Total_CME_Organisations", 0)}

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

"""

GUIDE.write_text(
    guide_text,
    encoding="utf-8"
)

# ============================================================
# 8. Validate generated Guide
# ============================================================

guide_check_text = GUIDE.read_text(
    encoding="utf-8"
)

required_guide_terms = [
    "Q1",
    "Q2",
    "Q3",
    "PARTIAL",
    "NOT FEASIBLE",
    "Top 100",
    "Direct_Employment",
    "Total_CME_Organisations",
    "Source_Dataset",
    "Source_Row",
    "Source_Page",
    "occupation shortage",
    "projected workforce demand",
    "original PDF is not duplicated",
]

checks.append((
    "Team Analysis Guide was created",
    GUIDE.exists()
))

checks.append((
    "Team Analysis Guide contains all required controlled topics",
    all(
        term in guide_check_text
        for term in required_guide_terms
    )
))

checks.append((
    "Team Analysis Guide contains no em dash characters",
    "—" not in guide_check_text
))

overall_pass = all(
    passed
    for _, passed in checks
)

# ============================================================
# 9. Console output
# ============================================================

print()
print("=" * 150)
print("STEP 9C - NME TEAM ANALYSIS HANDOFF FINAL CONTENT CHECK")
print("=" * 150)

print()
print("PACKAGE")
print("-" * 80)

print(f"Master observations:       {len(master)}")
print(f"Core source files:         {len(CORE_FILES)}")
print(f"Source datasets in Master: {master['Source_Dataset'].nunique()}")
print(f"Record levels:             {master['Record_Level'].nunique()}")
print(f"Canonical metrics:         {master['Metric'].nunique()}")

print()
print("CORE SOURCE HASH CHECKS")
print("-" * 100)

for filename, original, match in core_hash_results:
    print(
        f"{filename}: "
        f"{'PASS' if match else 'FAIL'}"
    )

print()
print("FINAL VALIDATION")
print("-" * 100)

for label, passed in checks:
    print(
        f"{label}: "
        f"{'PASS' if passed else 'FAIL'}"
    )

print()
print("=" * 150)

print(
    "STEP 9C VALIDATION:",
    "PASS" if overall_pass else "FAIL"
)

print("=" * 150)

print()
print("TEAM GUIDE:")
print(GUIDE)

print()
print("PRIMARY TEAM-FACING DATASET:")
print(MASTER)

print()

if overall_pass:
    print("STEP 9C STATUS: COMPLETE")
    print()
    print(
        "NEXT: Inspect the corrected Guide and then perform "
        "final package validation before selective Git staging."
    )
else:
    print("STEP 9C STATUS: NOT COMPLETE")
    print()
    print(
        "Do not continue until failed validation checks "
        "have been investigated."
    )
    sys.exit(1)
