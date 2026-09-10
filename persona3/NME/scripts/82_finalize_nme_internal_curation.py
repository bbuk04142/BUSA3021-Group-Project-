from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 8G
# NME Persona 3 Final Internal Dataset Curation Validation
# and Audit Log
#
# Purpose:
# - Validate the complete Step 8 curation package
# - Confirm the final Master structure and reconciliation
# - Document selection, transformation, validation,
#   interpretation limits and team-use guidance
# - Prepare exact files for selective Git staging
# ============================================================

ROOT = Path("persona3/NME")
CURATION = ROOT / "curation"
SCRIPTS = ROOT / "scripts"
LOGS = ROOT / "logs"
FEASIBILITY = ROOT / "feasibility"

# ------------------------------------------------------------
# Required Step 8 files
# ------------------------------------------------------------

STEP8_FILES = {
    "8A candidate inventory":
        CURATION / "08a_nme_curation_candidate_inventory.csv",

    "8B selection register":
        CURATION / "08b_nme_dataset_selection_register.csv",

    "8C schema profile":
        CURATION / "08c_nme_core_dataset_schema_profile.csv",

    "8D field mapping":
        CURATION / "08d_nme_master_field_mapping.csv",

    "8E internal analysis Master":
        CURATION / "NME_Persona3_Internal_Analysis_Master.csv",

    "8F reconciliation evidence":
        CURATION / "08f_nme_master_reconciliation_results.csv",
}

# ------------------------------------------------------------
# Required scripts
# ------------------------------------------------------------

STEP8_SCRIPTS = [
    SCRIPTS / "76_inventory_nme_curation_candidates.py",
    SCRIPTS / "77_select_nme_persona3_datasets.py",
    SCRIPTS / "78_profile_nme_core_datasets.py",
    SCRIPTS / "79_define_nme_master_field_mapping.py",
    SCRIPTS / "80_build_nme_persona3_internal_master.py",
    SCRIPTS / "81_reconcile_nme_internal_master.py",
]

# ------------------------------------------------------------
# Final output log
# ------------------------------------------------------------

LOG_FILE = LOGS / "08_NME_Internal_Dataset_Curation_Log.md"

# ============================================================
# 1. Required file checks
# ============================================================

missing_files = [
    str(path)
    for path in STEP8_FILES.values()
    if not path.exists()
]

missing_scripts = [
    str(path)
    for path in STEP8_SCRIPTS
    if not path.exists()
]

if missing_files:
    print("ERROR: Missing Step 8 evidence files:")
    for f in missing_files:
        print(f"  - {f}")
    sys.exit(1)

if missing_scripts:
    print("ERROR: Missing Step 8 scripts:")
    for f in missing_scripts:
        print(f"  - {f}")
    sys.exit(1)

# ============================================================
# 2. Load Step 8 outputs
# ============================================================

inventory = pd.read_csv(
    STEP8_FILES["8A candidate inventory"],
    keep_default_na=False
)

selection = pd.read_csv(
    STEP8_FILES["8B selection register"],
    keep_default_na=False
)

profile = pd.read_csv(
    STEP8_FILES["8C schema profile"],
    keep_default_na=False
)

mapping = pd.read_csv(
    STEP8_FILES["8D field mapping"],
    keep_default_na=False
)

master = pd.read_csv(
    STEP8_FILES["8E internal analysis Master"],
    keep_default_na=False
)

reconciliation = pd.read_csv(
    STEP8_FILES["8F reconciliation evidence"],
    keep_default_na=False
)

# ============================================================
# 3. Controlled expectations
# ============================================================

EXPECTED_CANDIDATES = 22
EXPECTED_INCLUDE = 7
EXPECTED_SUPPORTING = 9
EXPECTED_EXCLUDE = 6

EXPECTED_MASTER_ROWS = 138
EXPECTED_SOURCE_DATASETS = 7
EXPECTED_RECORD_LEVELS = 4
EXPECTED_METRICS = 9

EXPECTED_GRAINS = {
    "National",
    "State",
    "Industry",
    "State x Industry",
}

EXPECTED_METRIC_SET = {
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

EXPECTED_INCLUDE_DATASETS = {
    "nme_employment_2025.csv",
    "nme_industry_overview_2024_25.csv",
    "nme_industry_state_turnover_2024_25.csv",
    "nme_top100_industry_count_2024_25.csv",
    "nme_top100_industry_revenue_2024_25.csv",
    "nme_state_overview_2024_25.csv",
    "nme_state_top100_summary_2024_25.csv",
}

# ============================================================
# 4. Step-by-step package validation
# ============================================================

checks = []

# ------------------------------------------------------------
# 8A
# ------------------------------------------------------------

checks.append((
    "8A contains exactly 22 candidate datasets",
    len(inventory) == EXPECTED_CANDIDATES
))

# ------------------------------------------------------------
# 8B
# ------------------------------------------------------------

decision_counts = (
    selection["Final_Curation_Decision"]
    .value_counts()
    .to_dict()
)

checks.append((
    "8B has exactly 7 INCLUDE datasets",
    decision_counts.get("INCLUDE", 0) == EXPECTED_INCLUDE
))

checks.append((
    "8B has exactly 9 SUPPORTING datasets",
    decision_counts.get("SUPPORTING", 0) == EXPECTED_SUPPORTING
))

checks.append((
    "8B has exactly 6 EXCLUDE datasets",
    decision_counts.get("EXCLUDE", 0) == EXPECTED_EXCLUDE
))

include_set = set(
    selection.loc[
        selection["Final_Curation_Decision"] == "INCLUDE",
        "Dataset_File"
    ]
)

checks.append((
    "8B INCLUDE dataset identities are correct",
    include_set == EXPECTED_INCLUDE_DATASETS
))

# ------------------------------------------------------------
# 8C
# ------------------------------------------------------------

checks.append((
    "8C profiles all seven INCLUDE datasets",
    profile["Dataset_File"].nunique() == EXPECTED_INCLUDE
))

checks.append((
    "8C contains expected 56 profiled source columns",
    len(profile) == 56
))

# ------------------------------------------------------------
# 8D
# ------------------------------------------------------------

checks.append((
    "8D maps all 56 profiled source columns",
    len(mapping) == 56
))

checks.append((
    "8D has no duplicate dataset/source-column mappings",
    mapping.duplicated(
        ["Dataset_File", "Source_Column"]
    ).sum() == 0
))

mapped_metrics = set(
    mapping.loc[
        mapping["Field_Class"] == "METRIC",
        "Canonical_Metric"
    ]
)

checks.append((
    "8D defines the expected nine canonical metrics",
    mapped_metrics == EXPECTED_METRIC_SET
))

# ------------------------------------------------------------
# 8E Master
# ------------------------------------------------------------

checks.append((
    "8E Master contains exactly 138 observations",
    len(master) == EXPECTED_MASTER_ROWS
))

checks.append((
    "8E Master contains all seven source datasets",
    master["Source_Dataset"].nunique()
    == EXPECTED_SOURCE_DATASETS
))

checks.append((
    "8E Master contains four record levels",
    master["Record_Level"].nunique()
    == EXPECTED_RECORD_LEVELS
))

checks.append((
    "8E Master grain set is controlled",
    set(master["Record_Level"])
    == EXPECTED_GRAINS
))

checks.append((
    "8E Master contains exactly nine canonical metrics",
    master["Metric"].nunique()
    == EXPECTED_METRICS
))

checks.append((
    "8E Master metric set is controlled",
    set(master["Metric"])
    == EXPECTED_METRIC_SET
))

checks.append((
    "8E Master Record_ID values are unique",
    master["Record_ID"].nunique()
    == len(master)
))

checks.append((
    "8E Master preserves source dataset and source row",
    (
        master["Source_Dataset"]
        .astype(str)
        .str.strip()
        .ne("")
        .all()
        and
        pd.to_numeric(
            master["Source_Row"],
            errors="coerce"
        )
        .notna()
        .all()
    )
))

checks.append((
    "8E Master has no 2025.0 period label",
    "2025.0"
    not in set(
        master["Period"]
        .astype(str)
        .str.strip()
    )
))

checks.append((
    "8E Master preserves clean 2025 period",
    "2025"
    in set(
        master["Period"]
        .astype(str)
        .str.strip()
    )
))

top100_rows = master[
    master["Metric"]
    .astype(str)
    .str.startswith("Top100_")
]

checks.append((
    "8E all Top100 metrics retain Top 100 scope",
    top100_rows["Scope"]
    .eq("Top 100")
    .all()
))

state_industry_rows = master[
    master["Record_Level"] == "State x Industry"
]

checks.append((
    "8E State x Industry observations retain Top 100 scope",
    state_industry_rows["Scope"]
    .eq("Top 100")
    .all()
))

forbidden_metric_tokens = [
    "shortage",
    "severity",
    "projection",
    "projected",
    "growth",
    "change",
    "retention",
    "training",
    "suitability",
]

metric_text = " ".join(
    master["Metric"]
    .astype(str)
    .str.lower()
    .tolist()
)

checks.append((
    "8E introduces no unsupported workforce-pressure proxy metrics",
    not any(
        token in metric_text
        for token in forbidden_metric_tokens
    )
))

# ------------------------------------------------------------
# 8F reconciliation
# ------------------------------------------------------------

status_counts = (
    reconciliation["Status"]
    .value_counts()
    .to_dict()
)

checks.append((
    "8F contains exactly 138 MATCH results",
    status_counts.get("MATCH", 0)
    == EXPECTED_MASTER_ROWS
))

checks.append((
    "8F contains no MISMATCH results",
    status_counts.get("MISMATCH", 0) == 0
))

checks.append((
    "8F contains no missing Master observations",
    status_counts.get("MISSING_FROM_MASTER", 0) == 0
))

checks.append((
    "8F contains no unexpected Master observations",
    status_counts.get("UNEXPECTED_IN_MASTER", 0) == 0
))

# ============================================================
# 5. Master summary statistics for documentation
# ============================================================

record_level_counts = (
    master["Record_Level"]
    .value_counts()
)

metric_counts = (
    master["Metric"]
    .value_counts()
)

source_counts = (
    master["Source_Dataset"]
    .value_counts()
)

period_counts = (
    master["Period"]
    .value_counts()
)

scope_counts = (
    master["Scope"]
    .value_counts()
)

# ============================================================
# 6. Overall validation
# ============================================================

overall_pass = all(
    passed
    for _, passed in checks
)

# ============================================================
# 7. Build final Step 8 audit log
# ============================================================

LOGS.mkdir(
    parents=True,
    exist_ok=True
)

def md_counts(series):
    lines = []
    for label, count in series.items():
        lines.append(
            f"- `{label}`: {count}"
        )
    return "\n".join(lines)


validation_lines = []

for label, passed in checks:
    validation_lines.append(
        f"- {'PASS' if passed else 'FAIL'} — {label}"
    )

log_text = f"""# NME Persona 3 — Step 8 Internal Dataset Curation Log

## 1. Purpose

Step 8 converted the validated National Mutual Economy (NME) structured data into a focused internal dataset package for Persona 3 — CME Workforce Development Adviser.

The objective was not to create new workforce evidence. The objective was to curate the NME information that is genuinely useful for Persona 3 into a traceable, grain-safe and analysis-ready form.

The final team-facing dataset is:

`persona3/NME/curation/NME_Persona3_Internal_Analysis_Master.csv`

This Master should be treated as an internal CME exposure, scale, geography and economic-context dataset. It must not be interpreted as a direct source of occupation shortages, shortage severity, workforce projections, training gaps, suitability gaps or retention gaps.

---

## 2. Step 8A — Candidate Dataset Inventory

The structured NME dataset inventory identified **{len(inventory)} candidate CSV datasets**.

The inventory was intentionally created before curation decisions were applied so that the selection process remained auditable.

Result:

- Candidate datasets: {len(inventory)}
- Validation: PASS

Output:

`persona3/NME/curation/08a_nme_curation_candidate_inventory.csv`

---

## 3. Step 8B — Persona 3 Dataset Selection

Each of the {len(inventory)} candidate datasets received one controlled curation decision:

- INCLUDE: {decision_counts.get("INCLUDE", 0)}
- SUPPORTING: {decision_counts.get("SUPPORTING", 0)}
- EXCLUDE: {decision_counts.get("EXCLUDE", 0)}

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

Profiled source columns: **{len(profile)}**

The profiling confirmed the actual schema, source grain, scope, dimensions, metrics and metadata before Master construction.

Output:

`persona3/NME/curation/08c_nme_core_dataset_schema_profile.csv`

---

## 5. Step 8D — Controlled Field Mapping

All {len(mapping)} profiled source columns were assigned controlled transformation roles:

- DIMENSION
- METRIC
- METADATA
- EXCLUDE

The final controlled metric set contains **{len(EXPECTED_METRIC_SET)} canonical metrics**:

{chr(10).join(f"- `{m}`" for m in sorted(EXPECTED_METRIC_SET))}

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

Final Master observations: **{len(master)}**

### Record levels

{md_counts(record_level_counts)}

### Canonical metrics

{md_counts(metric_counts)}

### Source datasets

{md_counts(source_counts)}

### Periods

{md_counts(period_counts)}

### Scopes

{md_counts(scope_counts)}

Output:

`persona3/NME/curation/NME_Persona3_Internal_Analysis_Master.csv`

---

## 7. Step 8F — Independent Source-to-Master Reconciliation

The Master was independently reconstructed from the seven source datasets using the controlled Step 8D mapping and then reconciled against the actual Master.

Results:

- Expected observations: {len(reconciliation)}
- MATCH: {status_counts.get("MATCH", 0)}
- MISMATCH: {status_counts.get("MISMATCH", 0)}
- Missing from Master: {status_counts.get("MISSING_FROM_MASTER", 0)}
- Unexpected in Master: {status_counts.get("UNEXPECTED_IN_MASTER", 0)}

The reconciliation confirms that all {status_counts.get("MATCH", 0)} Master observations reproduce the selected source values and controlled metadata without value drift, missing records or unexpected records.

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

{chr(10).join(validation_lines)}

Overall Step 8 validation:

**{"PASS" if overall_pass else "FAIL"}**

---

## 12. Final Step 8 Decision

{"Step 8 is complete. The validated NME internal Master is suitable for use as the primary Persona 3 NME analysis dataset, subject to the documented grain, scope and fitness-for-purpose limitations." if overall_pass else "Step 8 is not complete. Failed validation checks must be investigated before the Master is handed to the team."}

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

"""

LOG_FILE.write_text(
    log_text,
    encoding="utf-8"
)

# ============================================================
# 8. Console output
# ============================================================

print()
print("=" * 150)
print("STEP 8G — FINAL NME INTERNAL CURATION VALIDATION")
print("=" * 150)

print()
print("PACKAGE SUMMARY")
print("-" * 80)

print(f"Candidate datasets:       {len(inventory)}")
print(f"INCLUDE datasets:         {decision_counts.get('INCLUDE', 0)}")
print(f"SUPPORTING datasets:      {decision_counts.get('SUPPORTING', 0)}")
print(f"EXCLUDE datasets:         {decision_counts.get('EXCLUDE', 0)}")
print(f"Master observations:      {len(master)}")
print(f"Master source datasets:   {master['Source_Dataset'].nunique()}")
print(f"Master record levels:     {master['Record_Level'].nunique()}")
print(f"Master canonical metrics: {master['Metric'].nunique()}")
print(f"Reconciliation MATCH:     {status_counts.get('MATCH', 0)}")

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
    "STEP 8G FINAL VALIDATION:",
    "PASS" if overall_pass else "FAIL"
)

print("=" * 150)

print()
print("Audit log:")
print(LOG_FILE)

print()
print("PRIMARY TEAM-FACING DATASET:")
print(
    CURATION /
    "NME_Persona3_Internal_Analysis_Master.csv"
)

print()

if overall_pass:
    print("STEP 8 STATUS: COMPLETE")
    print()
    print(
        "NEXT: Inspect Git status and selectively stage only "
        "the Step 8 scripts, curation evidence and audit log."
    )
else:
    print("STEP 8 STATUS: NOT COMPLETE")
    print()
    print(
        "Do not stage or commit Step 8 until failed checks "
        "have been investigated."
    )
    sys.exit(1)

