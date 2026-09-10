from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 8A
# NME Curation Candidate Inventory
#
# Objective:
# Identify existing structured NME CSV datasets that may be
# useful for the final Persona 3 internal analysis package.
#
# This step DOES NOT:
# - modify existing source CSVs
# - delete or move files
# - make final INCLUDE/EXCLUDE decisions
# - join datasets
#
# It only inventories candidate structured datasets.
# ============================================================

ROOT = Path("persona3/NME")

OUTPUT_DIR = ROOT / "curation"
OUTPUT_FILE = OUTPUT_DIR / "08a_nme_curation_candidate_inventory.csv"

# These directories contain audit / technical / raw material
# and should not be treated as structured analytical source CSVs.
EXCLUDED_DIR_NAMES = {
    "RAW",
    "raw",
    "debug",
    "feasibility",
    "logs",
    "scripts",
    "curation",
    "handoff",
    "__pycache__",
}

# ------------------------------------------------------------
# 1. Discover candidate CSV files
# ------------------------------------------------------------

all_csvs = sorted(ROOT.rglob("*.csv"))

candidate_files = []

for file_path in all_csvs:
    relative = file_path.relative_to(ROOT)

    parent_parts = set(relative.parts[:-1])

    if parent_parts.intersection(EXCLUDED_DIR_NAMES):
        continue

    candidate_files.append(file_path)

# ------------------------------------------------------------
# 2. Inspect each candidate dataset
# ------------------------------------------------------------

records = []

for file_path in candidate_files:

    relative = file_path.relative_to(ROOT)

    try:
        df = pd.read_csv(
            file_path,
            keep_default_na=False
        )

        read_status = "OK"
        row_count = len(df)
        column_count = len(df.columns)
        columns = [str(c) for c in df.columns]

    except Exception as exc:

        read_status = f"ERROR: {exc}"
        row_count = ""
        column_count = ""
        columns = []

    lower_cols = [
        c.strip().lower()
        for c in columns
    ]

    def has_any(terms):
        return any(
            any(term in col for term in terms)
            for col in lower_cols
        )

    # --------------------------------------------------------
    # Persona 3 relevant dimensions / measures
    # --------------------------------------------------------

    has_state = has_any([
        "state",
        "territory"
    ])

    has_industry = has_any([
        "industry",
        "sector"
    ])

    has_organisation = has_any([
        "organisation",
        "organization",
        "organisation_name",
        "organization_name",
        "name"
    ])

    has_employment = has_any([
        "employment",
        "employee",
        "employees",
        "workforce"
    ])

    has_turnover = has_any([
        "turnover",
        "revenue"
    ])

    has_assets = has_any([
        "asset"
    ])

    has_membership = has_any([
        "member",
        "membership"
    ])

    has_rank = has_any([
        "rank"
    ])

    has_period = has_any([
        "period",
        "year",
        "fy"
    ])

    # --------------------------------------------------------
    # Preliminary question relevance only.
    #
    # These are NOT final curation decisions.
    # --------------------------------------------------------

    q1_candidate = any([
        has_state,
        has_industry,
        has_organisation,
        has_employment,
        has_turnover
    ])

    q2_supporting_candidate = any([
        has_industry,
        has_organisation,
        has_employment
    ])

    q3_candidate = any([
        has_state,
        has_industry,
        has_organisation,
        has_employment,
        has_turnover
    ])

    if (
        q1_candidate
        or q2_supporting_candidate
        or q3_candidate
    ):
        preliminary_relevance = "REVIEW"
    else:
        preliminary_relevance = "LOW PRIORITY"

    records.append({
        "Dataset_File":
            file_path.name,

        "Relative_Path":
            str(relative),

        "Read_Status":
            read_status,

        "Rows":
            row_count,

        "Columns":
            column_count,

        "Column_Names":
            " | ".join(columns),

        "Has_State":
            "YES" if has_state else "NO",

        "Has_Industry":
            "YES" if has_industry else "NO",

        "Has_Organisation":
            "YES" if has_organisation else "NO",

        "Has_Employment":
            "YES" if has_employment else "NO",

        "Has_Turnover_Revenue":
            "YES" if has_turnover else "NO",

        "Has_Assets":
            "YES" if has_assets else "NO",

        "Has_Membership":
            "YES" if has_membership else "NO",

        "Has_Rank":
            "YES" if has_rank else "NO",

        "Has_Period":
            "YES" if has_period else "NO",

        "Q1_Candidate":
            "YES" if q1_candidate else "NO",

        "Q2_Supporting_Candidate":
            "YES" if q2_supporting_candidate else "NO",

        "Q3_Candidate":
            "YES" if q3_candidate else "NO",

        "Preliminary_Curation_Relevance":
            preliminary_relevance,

        "Final_Curation_Decision":
            "NOT YET ASSESSED",

        "Curation_Reason":
            "Pending Step 8B review"
    })

result = pd.DataFrame(records)

# ------------------------------------------------------------
# 3. Validation
# ------------------------------------------------------------

candidate_count_pass = len(result) > 0

all_readable_pass = (
    len(result) > 0
    and result["Read_Status"].eq("OK").all()
)

unique_paths_pass = (
    result["Relative_Path"].nunique()
    == len(result)
)

no_premature_decisions_pass = (
    result["Final_Curation_Decision"]
    .eq("NOT YET ASSESSED")
    .all()
)

excluded_directory_pass = True

for relative_path in result["Relative_Path"]:
    parts = set(Path(relative_path).parts[:-1])

    if parts.intersection(EXCLUDED_DIR_NAMES):
        excluded_directory_pass = False
        break

overall_pass = all([
    candidate_count_pass,
    all_readable_pass,
    unique_paths_pass,
    no_premature_decisions_pass,
    excluded_directory_pass,
])

# ------------------------------------------------------------
# 4. Save inventory
# ------------------------------------------------------------

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

result.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ------------------------------------------------------------
# 5. Console summary
# ------------------------------------------------------------

print()
print("=" * 130)
print("STEP 8A — NME CURATION CANDIDATE INVENTORY")
print("=" * 130)

print()
print(
    f"Candidate structured CSV files found: "
    f"{len(result)}"
)

if len(result) > 0:

    display_columns = [
        "Dataset_File",
        "Rows",
        "Columns",
        "Has_State",
        "Has_Industry",
        "Has_Organisation",
        "Has_Employment",
        "Has_Turnover_Revenue",
        "Q1_Candidate",
        "Q2_Supporting_Candidate",
        "Q3_Candidate",
        "Preliminary_Curation_Relevance",
    ]

    print()
    print(
        result[display_columns]
        .to_string(index=False)
    )

print()
print("=" * 130)
print("VALIDATION")
print("=" * 130)

checks = [
    (
        "At least one candidate structured CSV found",
        candidate_count_pass
    ),
    (
        "All candidate CSVs readable",
        all_readable_pass
    ),
    (
        "Candidate file paths unique",
        unique_paths_pass
    ),
    (
        "No premature INCLUDE/EXCLUDE decisions",
        no_premature_decisions_pass
    ),
    (
        "RAW/debug/audit/technical directories excluded",
        excluded_directory_pass
    ),
]

for label, passed in checks:
    print(
        f"{label}: "
        f"{'PASS' if passed else 'FAIL'}"
    )

print()
print(
    "STEP 8A VALIDATION:",
    "PASS" if overall_pass else "FAIL"
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NEXT: Step 8B will evaluate each candidate against "
    "Persona 3 relevance, grain, scope, time coverage, "
    "joinability and Step 7 feasibility findings."
)

if not overall_pass:
    sys.exit(1)

