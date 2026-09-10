from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 5A-2 — REFINED
# Q1 Dataset and Joinability Evidence Audit
#
# Purpose:
#   Classify verified NME datasets by their analytical role
#   for Persona 3 Q1 and select only directly relevant
#   Step 4 joinability evidence.
#
# No source dataset is modified.
# No final Q1 feasibility judgement is made here.
# ============================================================

ROOT = Path("persona3/NME")
DATA_DIR = ROOT / "data"
FEAS_DIR = ROOT / "feasibility"

JOIN_MATRIX = FEAS_DIR / "04_nme_joinability_matrix.csv"

OUTPUT_DATASETS = FEAS_DIR / "05b_q1_dataset_evidence.csv"
OUTPUT_JOINS = FEAS_DIR / "05b_q1_joinability_evidence.csv"

# ------------------------------------------------------------
# Explicit Q1 analytical classification
# ------------------------------------------------------------

Q1_DATASET_CLASSIFICATION = {

    # PRIMARY:
    # Direct analytical spine for CME scale/exposure
    # by Industry, State, or State × Industry.
    "nme_industry_overview_2024_25.csv": (
        "PRIMARY",
        "R01; R03; R04; R07",
        "Industry-level CME scale and employment exposure."
    ),

    "nme_top100_industry_count_2024_25.csv": (
        "PRIMARY",
        "R01; R03",
        "Top100 organisation count by industry."
    ),

    "nme_top100_industry_revenue_2024_25.csv": (
        "PRIMARY",
        "R01; R04",
        "Top100 economic scale by industry."
    ),

    "nme_state_overview_2024_25.csv": (
        "PRIMARY",
        "R02; R04; R07",
        "State-level CME economic and employment exposure."
    ),

    "nme_state_top100_summary_2024_25.csv": (
        "PRIMARY",
        "R02; R03; R04",
        "State-level Top100 CME scale."
    ),

    "nme_industry_state_turnover_2024_25.csv": (
        "PRIMARY",
        "R01; R02; R04",
        "State × Industry Top100 turnover exposure."
    ),

    "nme_state_top100_industry_turnover_2024_25.csv": (
        "PRIMARY",
        "R01; R02; R04",
        "State × Industry Top100 turnover exposure from state tables."
    ),

    # SUPPORTING:
    # Useful for drill-down or interpretation, but not the
    # primary analytical spine for Q1.
    "nme_industry_leading_organisations_2024_25.csv": (
        "SUPPORTING",
        "R01; R02; R04",
        "Organisation-level industry evidence for drill-down."
    ),

    "nme_state_leading_organisations_2024_25.csv": (
        "SUPPORTING",
        "R01; R02; R04",
        "Organisation-level state evidence for drill-down."
    ),

    # CONTEXT:
    # National workforce context, not State × Industry pressure.
    "nme_employment_2025.csv": (
        "CONTEXT",
        "R07",
        "National CME employment context."
    ),

    "nme_employment_five_year.csv": (
        "CONTEXT",
        "R07",
        "National five-year CME employment trend context."
    ),

    "nme_employment_impact_2025.csv": (
        "CONTEXT",
        "R07",
        "National employment impact context."
    ),
}

# ------------------------------------------------------------
# Validate source files
# ------------------------------------------------------------

if not DATA_DIR.exists():
    print(f"ERROR — data directory not found: {DATA_DIR}")
    sys.exit(1)

all_csv_files = sorted(DATA_DIR.rglob("*.csv"))

if len(all_csv_files) != 22:
    print(
        f"ERROR — expected 22 structured NME CSV datasets, "
        f"found {len(all_csv_files)}."
    )
    sys.exit(1)

file_lookup = {p.name: p for p in all_csv_files}

missing_classified_files = [
    name
    for name in Q1_DATASET_CLASSIFICATION
    if name not in file_lookup
]

if missing_classified_files:
    print("ERROR — classified Q1 datasets not found:")
    for name in missing_classified_files:
        print(" -", name)
    sys.exit(1)

# ------------------------------------------------------------
# Build explicit Q1 dataset evidence
# ------------------------------------------------------------

rows = []

for filename, (
    role,
    requirement_ids,
    analytical_use
) in Q1_DATASET_CLASSIFICATION.items():

    path = file_lookup[filename]

    try:
        df = pd.read_csv(path)
    except Exception as exc:
        print(f"ERROR reading {path}: {exc}")
        sys.exit(1)

    rows.append(
        {
            "Dataset": filename,
            "Relative_Path": path.relative_to(ROOT).as_posix(),
            "Rows": len(df),
            "Columns": len(df.columns),
            "Q1_Analytical_Role": role,
            "Q1_Requirement_IDs": requirement_ids,
            "Q1_Analytical_Use": analytical_use,
        }
    )

dataset_evidence = pd.DataFrame(rows)

role_order = {
    "PRIMARY": 1,
    "SUPPORTING": 2,
    "CONTEXT": 3,
}

dataset_evidence["_Role_Order"] = (
    dataset_evidence["Q1_Analytical_Role"]
    .map(role_order)
)

dataset_evidence = (
    dataset_evidence
    .sort_values(
        ["_Role_Order", "Dataset"]
    )
    .drop(columns="_Role_Order")
    .reset_index(drop=True)
)

# ------------------------------------------------------------
# Validate requirement coverage
# ------------------------------------------------------------

expected_available = {
    "R01",
    "R02",
    "R03",
    "R04",
    "R07",
}

detected_requirements = set()

for value in dataset_evidence["Q1_Requirement_IDs"]:
    for rid in value.split(";"):
        detected_requirements.add(rid.strip())

requirement_coverage_pass = (
    expected_available == detected_requirements
)

# ------------------------------------------------------------
# Load Step 4 joinability matrix
# ------------------------------------------------------------

if not JOIN_MATRIX.exists():
    print(
        f"ERROR — joinability matrix not found: "
        f"{JOIN_MATRIX}"
    )
    sys.exit(1)

join_df = pd.read_csv(JOIN_MATRIX)

if "Join_ID" not in join_df.columns:
    print("ERROR — Join_ID column missing from Step 4 matrix.")
    sys.exit(1)

if join_df["Join_ID"].duplicated().any():
    print("ERROR — duplicate Join_ID in Step 4 matrix.")
    sys.exit(1)

# ------------------------------------------------------------
# Q1-relevant verified joins
#
# J03 = State Overview ↔ State Top100 Summary
# J04 = State Overview ↔ State×Industry Turnover
# J05 = Industry Overview ↔ Industry×State Turnover
# ------------------------------------------------------------

Q1_JOIN_IDS = ["J03", "J04", "J05"]

missing_join_ids = [
    jid
    for jid in Q1_JOIN_IDS
    if jid not in set(join_df["Join_ID"])
]

if missing_join_ids:
    print(
        "ERROR — expected Q1 Join_IDs missing:",
        missing_join_ids,
    )
    sys.exit(1)

q1_joins = (
    join_df[
        join_df["Join_ID"].isin(Q1_JOIN_IDS)
    ]
    .copy()
)

q1_joins["_Join_Order"] = (
    q1_joins["Join_ID"]
    .map({
        "J03": 1,
        "J04": 2,
        "J05": 3,
    })
)

q1_joins = (
    q1_joins
    .sort_values("_Join_Order")
    .drop(columns="_Join_Order")
    .reset_index(drop=True)
)

# Add Q1-specific interpretation without altering
# the original Step 4 evidence.
q1_join_roles = {
    "J03": (
        "SUPPORTING",
        "Connects broader State CME context with State-level "
        "Top100 scale, subject to scope differences."
    ),
    "J04": (
        "PRIMARY",
        "Connects State-level CME context to State × Industry "
        "Top100 turnover. Coverage is 6/8 states and the join "
        "is 1:M, so repeated State measures must not be summed."
    ),
    "J05": (
        "PRIMARY",
        "Connects Industry-level CME context to Industry × State "
        "Top100 turnover. The join is 1:M, so repeated Industry "
        "measures must not be aggregated after joining."
    ),
}

q1_joins["Q1_Join_Role"] = q1_joins["Join_ID"].map(
    lambda x: q1_join_roles[x][0]
)

q1_joins["Q1_Interpretation"] = q1_joins["Join_ID"].map(
    lambda x: q1_join_roles[x][1]
)

# ------------------------------------------------------------
# Validation
# ------------------------------------------------------------

dataset_count_pass = len(all_csv_files) == 22

primary_count = (
    dataset_evidence["Q1_Analytical_Role"]
    == "PRIMARY"
).sum()

supporting_count = (
    dataset_evidence["Q1_Analytical_Role"]
    == "SUPPORTING"
).sum()

context_count = (
    dataset_evidence["Q1_Analytical_Role"]
    == "CONTEXT"
).sum()

classification_count_pass = (
    len(dataset_evidence) == 12
    and primary_count == 7
    and supporting_count == 2
    and context_count == 3
)

join_count_pass = (
    q1_joins["Join_ID"].tolist()
    == ["J03", "J04", "J05"]
)

# Preserve Step 4 final statuses.
join_status_pass = True

if "Final_Joinability" in q1_joins.columns:
    join_status_pass = (
        q1_joins["Final_Joinability"]
        .notna()
        .all()
    )

overall_pass = all(
    [
        dataset_count_pass,
        classification_count_pass,
        requirement_coverage_pass,
        join_count_pass,
        join_status_pass,
    ]
)

# ------------------------------------------------------------
# Save
# ------------------------------------------------------------

FEAS_DIR.mkdir(parents=True, exist_ok=True)

dataset_evidence.to_csv(
    OUTPUT_DATASETS,
    index=False,
    encoding="utf-8-sig",
)

q1_joins.to_csv(
    OUTPUT_JOINS,
    index=False,
    encoding="utf-8-sig",
)

# ------------------------------------------------------------
# Console report
# ------------------------------------------------------------

print()
print("=" * 78)
print("STEP 5A-2 — REFINED Q1 DATASET & JOINABILITY EVIDENCE")
print("=" * 78)

print()
print("Total structured NME CSV datasets checked:", len(all_csv_files))
print("Q1-relevant datasets retained:", len(dataset_evidence))

print()
print("Q1 dataset classification:")
print("-" * 78)

print(
    dataset_evidence[
        [
            "Dataset",
            "Q1_Analytical_Role",
            "Q1_Requirement_IDs",
        ]
    ].to_string(index=False)
)

print()
print("Role counts:")
print("PRIMARY   :", primary_count)
print("SUPPORTING:", supporting_count)
print("CONTEXT   :", context_count)

print()
print("Available NME-side Q1 requirements:")
print(", ".join(sorted(detected_requirements)))

print()
print("Q1-relevant Step 4 joins:")
print("-" * 78)

join_display_columns = [
    c for c in [
        "Join_ID",
        "Join_Pair",
        "Cardinality",
        "Scope_Compatibility",
        "Final_Joinability",
        "Q1_Join_Role",
    ]
    if c in q1_joins.columns
]

print(
    q1_joins[
        join_display_columns
    ].to_string(index=False)
)

print()
print("Validation:")
print(
    "22 NME CSV datasets checked:",
    "PASS" if dataset_count_pass else "FAIL",
)

print(
    "Q1 dataset classification:",
    "PASS" if classification_count_pass else "FAIL",
)

print(
    "R01/R02/R03/R04/R07 coverage:",
    "PASS" if requirement_coverage_pass else "FAIL",
)

print(
    "Q1 Join_ID selection J03/J04/J05:",
    "PASS" if join_count_pass else "FAIL",
)

print(
    "Step 4 joinability status preserved:",
    "PASS" if join_status_pass else "FAIL",
)

print()
print(
    "STEP 5A-2 REFINED VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Outputs:")
print(OUTPUT_DATASETS)
print(OUTPUT_JOINS)

print()
print(
    "NOTE — Q1 analytical relevance is now separated into "
    "PRIMARY, SUPPORTING and CONTEXT evidence. "
    "Final Q1 feasibility is not assigned by this script."
)

if not overall_pass:
    sys.exit(1)
