from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 8B
# NME Persona 3 Dataset Selection Register
#
# Purpose:
# Classify the 22 validated structured NME CSV datasets for
# final internal curation.
#
# Decisions:
#   INCLUDE
#       Core dataset intended to contribute observations to the
#       final Persona 3 NME Internal Analysis Master.
#
#   SUPPORTING
#       Useful contextual or conditional dataset retained for
#       supporting analysis / traceability, but not automatically
#       treated as a core Master input.
#
#   EXCLUDE
#       Not required for the final Persona 3 analytical layer.
#
# IMPORTANT:
# - No source CSV is modified.
# - No joins are performed.
# - No Master CSV is created yet.
# - Step 3-7 findings control the decisions.
# ============================================================

ROOT = Path("persona3/NME")

INPUT_FILE = (
    ROOT
    / "curation"
    / "08a_nme_curation_candidate_inventory.csv"
)

OUTPUT_FILE = (
    ROOT
    / "curation"
    / "08b_nme_dataset_selection_register.csv"
)

# ============================================================
# 1. Load Step 8A inventory
# ============================================================

if not INPUT_FILE.exists():
    print(f"ERROR: Missing Step 8A inventory: {INPUT_FILE}")
    sys.exit(1)

inventory = pd.read_csv(
    INPUT_FILE,
    keep_default_na=False
)

# ============================================================
# 2. Controlled selection decisions
#
# These decisions are based on:
# - Persona 3 Q1/Q2/Q3
# - Step 3 granularity/coverage findings
# - Step 4 joinability findings
# - Step 5 question feasibility
# - Step 6 external gap register
# - Step 7 final NME analytical role
# ============================================================

selection = {

    # --------------------------------------------------------
    # EMPLOYMENT
    # --------------------------------------------------------

    "nme_employment_2025.csv": {
        "Decision": "INCLUDE",
        "Role": "National CME employment context",
        "Questions": "Q1; Q3",
        "Grain": "National",
        "Scope": "NME / national CME employment",
        "Master_Eligibility": "YES",
        "Reason":
            "Direct CME employment is a validated NME strength "
            "and provides national workforce-scale context.",
        "Limitation":
            "National employment does not measure occupation "
            "shortage, shortage severity or projected demand."
    },

    "nme_employment_five_year.csv": {
        "Decision": "SUPPORTING",
        "Role": "Historical CME employment trend context",
        "Questions": "Q1; Q3",
        "Grain": "National x Year",
        "Scope": "NME employment trend",
        "Master_Eligibility": "CONDITIONAL",
        "Reason":
            "Provides useful historical employment context but "
            "is not projected workforce demand.",
        "Limitation":
            "Changes over time are affected by participation and "
            "data provision and must not be interpreted as a pure "
            "employment-growth series or future projection."
    },

    "nme_employment_gender_2025.csv": {
        "Decision": "EXCLUDE",
        "Role": "Workforce gender composition",
        "Questions": "None direct",
        "Grain": "National x Gender",
        "Scope": "NME employment gender composition",
        "Master_Eligibility": "NO",
        "Reason":
            "Gender composition is not required to answer the "
            "current Persona 3 Q1-Q3 strategic questions.",
        "Limitation":
            "Useful for other workforce questions, but outside "
            "the current analytical scope."
    },

    "nme_employment_impact_2025.csv": {
        "Decision": "SUPPORTING",
        "Role": "Broader employment-impact context",
        "Questions": "Q1; Q3",
        "Grain": "National",
        "Scope": "Direct and broader employment impact",
        "Master_Eligibility": "CONDITIONAL",
        "Reason":
            "Provides broader context around CME employment "
            "impact and economic reach.",
        "Limitation":
            "Direct employment, supported employment and total "
            "impact are different concepts and must not be "
            "combined as equivalent workforce measures."
    },

    "nme_leadership_gender_2025.csv": {
        "Decision": "EXCLUDE",
        "Role": "Leadership gender context",
        "Questions": "None direct",
        "Grain": "National x Leadership category",
        "Scope": "Leadership gender",
        "Master_Eligibility": "NO",
        "Reason":
            "Leadership gender does not directly support the "
            "three current Persona 3 questions.",
        "Limitation":
            "Leadership categories must not be interpreted as "
            "general occupations."
    },

    "nme_leadership_gender_five_year.csv": {
        "Decision": "EXCLUDE",
        "Role": "Historical leadership gender context",
        "Questions": "None direct",
        "Grain": "National x Year",
        "Scope": "Leadership gender trend",
        "Master_Eligibility": "NO",
        "Reason":
            "Not directly required for Q1-Q3.",
        "Limitation":
            "Leadership data are not an occupation structure "
            "dataset."
    },

    # --------------------------------------------------------
    # INDUSTRY
    # --------------------------------------------------------

    "nme_industry_data_quality_notes_2024_25.csv": {
        "Decision": "EXCLUDE",
        "Role": "Data-quality audit evidence",
        "Questions": "Audit only",
        "Grain": "Data-quality observation",
        "Scope": "Industry extraction validation",
        "Master_Eligibility": "NO",
        "Reason":
            "This is audit evidence rather than an analytical "
            "Persona 3 source dataset.",
        "Limitation":
            "Retain in the audit layer, not the analytical Master."
    },

    "nme_industry_leading_organisations_2024_25.csv": {
        "Decision": "SUPPORTING",
        "Role": "Organisation-level CME industry context",
        "Questions": "Q1; Q2 supporting; Q3",
        "Grain": "Organisation x Industry",
        "Scope": "Leading CME organisations reported by industry",
        "Master_Eligibility": "CONDITIONAL",
        "Reason":
            "Useful for understanding organisation presence, "
            "economic scale and potential intervention reach.",
        "Limitation":
            "Not a complete census of all affected organisations; "
            "organisation matching requires controlled handling."
    },

    "nme_industry_overview_2024_25.csv": {
        "Decision": "INCLUDE",
        "Role": "Core CME industry exposure and scale",
        "Questions": "Q1; Q2 supporting; Q3",
        "Grain": "Industry",
        "Scope": "NME industry overview",
        "Master_Eligibility": "YES",
        "Reason":
            "Provides validated industry-level CME context "
            "including scale and employment-related measures.",
        "Limitation":
            "Industry context alone does not establish workforce "
            "shortage or projected demand."
    },

    "nme_industry_state_turnover_2024_25.csv": {
        "Decision": "INCLUDE",
        "Role": "State x industry economic-significance context",
        "Questions": "Q1; Q3",
        "Grain": "State x Industry",
        "Scope": "Top 100 only",
        "Master_Eligibility": "YES WITH SCOPE CONTROL",
        "Reason":
            "Provides the most useful internal State x Industry "
            "economic layer for Q1/Q3.",
        "Limitation":
            "Top 100 scope only. It must never be represented as "
            "full-CME State x Industry turnover."
    },

    "nme_top100_industry_count_2024_25.csv": {
        "Decision": "INCLUDE",
        "Role": "Industry-level Top 100 organisation scale",
        "Questions": "Q1; Q3",
        "Grain": "Industry",
        "Scope": "Top 100",
        "Master_Eligibility": "YES WITH SCOPE CONTROL",
        "Reason":
            "Directly supports CME organisation-scale context by "
            "industry within the Top 100 population.",
        "Limitation":
            "Top 100 organisation count is not total CME "
            "organisation count."
    },

    "nme_top100_industry_revenue_2024_25.csv": {
        "Decision": "INCLUDE",
        "Role": "Industry-level economic significance",
        "Questions": "Q1; Q3",
        "Grain": "Industry",
        "Scope": "Top 100",
        "Master_Eligibility": "YES WITH SCOPE CONTROL",
        "Reason":
            "Provides industry-level Top 100 revenue/economic "
            "significance relevant to Q1 and Q3 context.",
        "Limitation":
            "Top 100 revenue must not be interpreted as total "
            "industry CME revenue."
    },

    # --------------------------------------------------------
    # STATE
    # --------------------------------------------------------

    "nme_state_data_quality_notes_2024_25.csv": {
        "Decision": "EXCLUDE",
        "Role": "Data-quality audit evidence",
        "Questions": "Audit only",
        "Grain": "Data-quality observation",
        "Scope": "State extraction validation",
        "Master_Eligibility": "NO",
        "Reason":
            "Audit evidence is retained separately from the "
            "analysis-ready Master.",
        "Limitation":
            "Not an analytical observation dataset."
    },

    "nme_state_leading_organisations_2024_25.csv": {
        "Decision": "SUPPORTING",
        "Role": "Organisation-level geographic CME context",
        "Questions": "Q1; Q2 supporting; Q3",
        "Grain": "Organisation x State",
        "Scope": "Leading CME organisations reported by state",
        "Master_Eligibility": "CONDITIONAL",
        "Reason":
            "Useful for geographic organisation context and "
            "potential intervention reach.",
        "Limitation":
            "Not a complete affected-organisation count. "
            "People First Bank appears across more than one state "
            "in the previously audited organisation overlap."
    },

    "nme_state_overview_2024_25.csv": {
        "Decision": "INCLUDE",
        "Role": "Core CME state exposure and scale",
        "Questions": "Q1; Q3",
        "Grain": "State",
        "Scope": "NME state overview",
        "Master_Eligibility": "YES",
        "Reason":
            "Provides validated state-level CME scale, economic "
            "and employment context across all eight jurisdictions.",
        "Limitation":
            "State CME concentration is not itself evidence of "
            "workforce pressure."
    },

    "nme_state_top100_industry_turnover_2024_25.csv": {
        "Decision": "SUPPORTING",
        "Role": "Alternative State x Industry Top 100 turnover view",
        "Questions": "Q1; Q3",
        "Grain": "State x Industry",
        "Scope": "Top 100",
        "Master_Eligibility": "CONDITIONAL",
        "Reason":
            "Potentially useful State x Industry economic context "
            "but overlaps conceptually with the existing industry-"
            "state turnover dataset.",
        "Limitation":
            "Do not place overlapping turnover observations into "
            "the Master twice without reconciliation."
    },

    "nme_state_top100_summary_2024_25.csv": {
        "Decision": "INCLUDE",
        "Role": "State-level Top 100 organisation/economic scale",
        "Questions": "Q1; Q3",
        "Grain": "State",
        "Scope": "Top 100",
        "Master_Eligibility": "YES WITH SCOPE CONTROL",
        "Reason":
            "Provides state-level Top 100 organisation and "
            "economic-significance context.",
        "Limitation":
            "Top 100 measures must remain separate from broader "
            "state-level NME measures."
    },

    # --------------------------------------------------------
    # SUPERANNUATION
    # --------------------------------------------------------

    "nme_superannuation_top10_assets_2024_25.csv": {
        "Decision": "SUPPORTING",
        "Role": "Superannuation organisation economic context",
        "Questions": "Q1; Q3 supporting",
        "Grain": "Organisation",
        "Scope": "Top 10 superannuation funds",
        "Master_Eligibility": "CONDITIONAL",
        "Reason":
            "Can provide organisation-level economic context but "
            "is a specialised ranking rather than a core "
            "cross-sector Persona 3 dataset.",
        "Limitation":
            "Specialised Top 10 scope; rankings are measure-specific."
    },

    "nme_superannuation_top10_turnover_2024_25.csv": {
        "Decision": "SUPPORTING",
        "Role": "Superannuation organisation economic context",
        "Questions": "Q1; Q3 supporting",
        "Grain": "Organisation",
        "Scope": "Top 10 superannuation funds",
        "Master_Eligibility": "CONDITIONAL",
        "Reason":
            "Can provide organisation-level turnover context but "
            "is not required for the primary cross-sector layer.",
        "Limitation":
            "Specialised Top 10 scope; turnover rank must not be "
            "treated as equivalent to asset rank."
    },

    # --------------------------------------------------------
    # TOP 100 ORGANISATIONS
    # --------------------------------------------------------

    "nme_top100_assets_2024_25.csv": {
        "Decision": "SUPPORTING",
        "Role": "Organisation-level asset/economic context",
        "Questions": "Q1; Q3 supporting",
        "Grain": "Organisation",
        "Scope": "Top 100 excluding superannuation funds",
        "Master_Eligibility": "CONDITIONAL",
        "Reason":
            "Useful organisation-level economic context, but not "
            "necessary for the core State/Industry analytical layer.",
        "Limitation":
            "Excludes superannuation funds and has incomplete "
            "organisation overlap with the turnover ranking."
    },

    "nme_top100_assets_data_quality_notes_2024_25.csv": {
        "Decision": "EXCLUDE",
        "Role": "Data-quality audit evidence",
        "Questions": "Audit only",
        "Grain": "Data-quality observation",
        "Scope": "Top 100 assets extraction validation",
        "Master_Eligibility": "NO",
        "Reason":
            "This file documents extraction/data-quality issues "
            "and belongs in the audit layer.",
        "Limitation":
            "Not an analytical Persona 3 observation dataset."
    },

    "nme_top100_turnover_2024_25.csv": {
        "Decision": "SUPPORTING",
        "Role": "Organisation-level turnover/economic context",
        "Questions": "Q1; Q3 supporting",
        "Grain": "Organisation",
        "Scope": "Top 100",
        "Master_Eligibility": "CONDITIONAL",
        "Reason":
            "Useful for organisation-level economic significance "
            "and traceability, but not required for the primary "
            "State/Industry analytical layer.",
        "Limitation":
            "Organisation-level ranking should not be aggregated "
            "carelessly with existing State/Industry summaries."
    },
}

# ============================================================
# 3. Validate that every Step 8A dataset has exactly one
#    controlled decision
# ============================================================

inventory_files = set(inventory["Dataset_File"])
selection_files = set(selection.keys())

missing_decisions = sorted(
    inventory_files - selection_files
)

unexpected_decisions = sorted(
    selection_files - inventory_files
)

coverage_pass = (
    len(missing_decisions) == 0
    and len(unexpected_decisions) == 0
)

# ============================================================
# 4. Build selection register
# ============================================================

records = []

for _, row in inventory.iterrows():

    dataset = row["Dataset_File"]

    if dataset not in selection:
        continue

    decision = selection[dataset]

    records.append({
        "Dataset_File":
            dataset,

        "Relative_Path":
            row["Relative_Path"],

        "Rows":
            row["Rows"],

        "Columns":
            row["Columns"],

        "Final_Curation_Decision":
            decision["Decision"],

        "Persona3_Role":
            decision["Role"],

        "Relevant_Questions":
            decision["Questions"],

        "Analytical_Grain":
            decision["Grain"],

        "Dataset_Scope":
            decision["Scope"],

        "Master_Eligibility":
            decision["Master_Eligibility"],

        "Selection_Rationale":
            decision["Reason"],

        "Important_Limitation":
            decision["Limitation"]
    })

result = pd.DataFrame(records)

# ============================================================
# 5. Validation
# ============================================================

expected_count_pass = len(result) == 22

allowed_decisions = {
    "INCLUDE",
    "SUPPORTING",
    "EXCLUDE"
}

decision_values_pass = set(
    result["Final_Curation_Decision"]
).issubset(allowed_decisions)

all_populated_pass = (
    result.astype(str)
    .apply(
        lambda col:
        col.str.strip().ne("").all()
    )
    .all()
)

# Core datasets expected from Step 7 findings.
expected_include = {
    "nme_employment_2025.csv",
    "nme_industry_overview_2024_25.csv",
    "nme_industry_state_turnover_2024_25.csv",
    "nme_top100_industry_count_2024_25.csv",
    "nme_top100_industry_revenue_2024_25.csv",
    "nme_state_overview_2024_25.csv",
    "nme_state_top100_summary_2024_25.csv",
}

actual_include = set(
    result.loc[
        result["Final_Curation_Decision"]
        == "INCLUDE",
        "Dataset_File"
    ]
)

core_include_pass = (
    actual_include == expected_include
)

# Audit/data-quality notes must not become analytical Master inputs.
dq_rows = result[
    result["Dataset_File"]
    .str.contains(
        "data_quality_notes",
        case=False,
        regex=False
    )
]

dq_exclusion_pass = (
    len(dq_rows) == 3
    and
    dq_rows["Final_Curation_Decision"]
    .eq("EXCLUDE")
    .all()
)

# Gender datasets are outside the current Persona 3 questions.
gender_rows = result[
    result["Dataset_File"]
    .str.contains(
        "gender",
        case=False,
        regex=False
    )
]

gender_exclusion_pass = (
    len(gender_rows) == 3
    and
    gender_rows["Final_Curation_Decision"]
    .eq("EXCLUDE")
    .all()
)

# No dataset can claim to provide shortage/projection analysis.
no_false_workforce_claim_pass = (
    ~result["Persona3_Role"]
    .str.lower()
    .str.contains(
        "shortage severity source|projected workforce demand source",
        regex=True
    )
).all()

# Top 100 core datasets must visibly retain scope control.
top100_include_rows = result[
    (result["Final_Curation_Decision"] == "INCLUDE")
    &
    (
        result["Dataset_File"]
        .str.contains(
            "top100",
            case=False,
            regex=False
        )
        |
        result["Dataset_Scope"]
        .str.contains(
            "Top 100",
            case=False,
            regex=False
        )
    )
]

top100_scope_pass = (
    len(top100_include_rows) > 0
    and
    top100_include_rows["Dataset_Scope"]
    .str.contains(
        "Top 100",
        case=False,
        regex=False
    )
    .all()
)

overall_pass = all([
    coverage_pass,
    expected_count_pass,
    decision_values_pass,
    all_populated_pass,
    core_include_pass,
    dq_exclusion_pass,
    gender_exclusion_pass,
    no_false_workforce_claim_pass,
    top100_scope_pass,
])

# ============================================================
# 6. Save
# ============================================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

result.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ============================================================
# 7. Console output
# ============================================================

print()
print("=" * 150)
print("STEP 8B — NME PERSONA 3 DATASET SELECTION")
print("=" * 150)

print()

display_columns = [
    "Dataset_File",
    "Final_Curation_Decision",
    "Relevant_Questions",
    "Analytical_Grain",
    "Dataset_Scope",
    "Master_Eligibility"
]

print(
    result[display_columns]
    .to_string(index=False)
)

print()
print("=" * 150)
print("DECISION COUNTS")
print("=" * 150)

counts = (
    result["Final_Curation_Decision"]
    .value_counts()
)

for decision in [
    "INCLUDE",
    "SUPPORTING",
    "EXCLUDE"
]:
    print(
        f"{decision}: "
        f"{int(counts.get(decision, 0))}"
    )

print()
print("=" * 150)
print("VALIDATION")
print("=" * 150)

checks = [
    (
        "All Step 8A datasets have exactly one controlled decision",
        coverage_pass
    ),
    (
        "Exactly 22 datasets assessed",
        expected_count_pass
    ),
    (
        "Only INCLUDE / SUPPORTING / EXCLUDE decisions used",
        decision_values_pass
    ),
    (
        "All selection fields populated",
        all_populated_pass
    ),
    (
        "Expected seven core INCLUDE datasets preserved",
        core_include_pass
    ),
    (
        "All data-quality note files excluded from analytical Master",
        dq_exclusion_pass
    ),
    (
        "Gender datasets excluded from current Persona 3 scope",
        gender_exclusion_pass
    ),
    (
        "No false shortage/projection source claim introduced",
        no_false_workforce_claim_pass
    ),
    (
        "Top 100 INCLUDE datasets retain explicit scope control",
        top100_scope_pass
    ),
]

for label, passed in checks:
    print(
        f"{label}: "
        f"{'PASS' if passed else 'FAIL'}"
    )

if missing_decisions:
    print()
    print("Missing decisions:")
    for item in missing_decisions:
        print(f"  - {item}")

if unexpected_decisions:
    print()
    print("Unexpected decisions:")
    for item in unexpected_decisions:
        print(f"  - {item}")

print()
print(
    "STEP 8B VALIDATION:",
    "PASS" if overall_pass else "FAIL"
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NEXT: Step 8C will inspect the seven core INCLUDE "
    "datasets at column/value level and design a safe common "
    "schema for the curated internal analytical layer."
)

if not overall_pass:
    sys.exit(1)

