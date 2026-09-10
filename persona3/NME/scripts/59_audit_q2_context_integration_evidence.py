from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 5B-2
# Q2 Supporting Context and Integration Evidence
#
# Source-of-truth question:
# Which occupations create the most widespread workforce risk
# across multiple CME sectors, and are these shortages primarily
# associated with training, suitability or employee-retention gaps?
#
# Purpose:
#   Confirm that NME provides no direct analytical dataset for
#   the Q2 occupation-shortage-driver spine, while identifying
#   limited sector/employment context that may support later
#   interpretation after external workforce data is acquired.
#
# This script does NOT assign the final Q2 feasibility status.
# ============================================================

ROOT = Path("persona3/NME")
DATA_DIR = ROOT / "data"
FEAS_DIR = ROOT / "feasibility"

STEP5B1_FILE = FEAS_DIR / "05d_q2_requirement_evidence.csv"
JOIN_MATRIX = FEAS_DIR / "04_nme_joinability_matrix.csv"

OUTPUT_DATASETS = FEAS_DIR / "05e_q2_context_dataset_evidence.csv"
OUTPUT_JOINS = FEAS_DIR / "05e_q2_integration_join_evidence.csv"

# ------------------------------------------------------------
# Explicit Q2 context classification
#
# IMPORTANT:
# None of these datasets directly satisfy Q2's core analytical
# requirements. They provide only sector / scale / employment
# context for later interpretation.
# ------------------------------------------------------------

Q2_CONTEXT_DATASETS = {

    # SUPPORTING — useful sector-level context after external
    # occupation-risk data is available.
    "nme_industry_overview_2024_25.csv": (
        "SUPPORTING",
        "Sector-level CME scale and direct-employment context. "
        "Does not contain occupation, shortage or shortage-driver data."
    ),

    "nme_top100_industry_count_2024_25.csv": (
        "SUPPORTING",
        "Shows Top100 organisation distribution by industry. "
        "Can contextualise how widely a future occupation risk may "
        "matter across CME sectors, but does not identify occupations."
    ),

    "nme_top100_industry_revenue_2024_25.csv": (
        "SUPPORTING",
        "Shows economic significance by industry. Useful for later "
        "impact interpretation, but does not identify workforce risk."
    ),

    "nme_industry_leading_organisations_2024_25.csv": (
        "SUPPORTING",
        "Provides organisation-level examples within industries for "
        "possible drill-down after external occupation risk is identified. "
        "Does not provide occupation or shortage-driver evidence."
    ),

    # CONTEXT — broad employment background only.
    "nme_employment_2025.csv": (
        "CONTEXT",
        "Provides national CME employment context only."
    ),

    "nme_employment_five_year.csv": (
        "CONTEXT",
        "Provides national CME employment trend context only. "
        "It must not be interpreted as occupation-level demand."
    ),

    "nme_employment_impact_2025.csv": (
        "CONTEXT",
        "Provides national employment-impact context only."
    ),
}

# ------------------------------------------------------------
# Load Step 5B-1 evidence
# ------------------------------------------------------------

if not STEP5B1_FILE.exists():
    print(
        f"ERROR — Step 5B-1 evidence not found: "
        f"{STEP5B1_FILE}"
    )
    sys.exit(1)

q2_req = pd.read_csv(STEP5B1_FILE)

required_req_cols = {
    "Requirement_ID",
    "Step3_Final_Status",
}

missing_cols = required_req_cols - set(q2_req.columns)

if missing_cols:
    print(
        "ERROR — Step 5B-1 missing required columns:",
        sorted(missing_cols),
    )
    sys.exit(1)

expected_q2_ids = {
    "R08",
    "R09",
    "R11",
    "R12",
    "R15",
    "R16",
    "R17",
    "R18",
    "R21",
}

requirement_set_pass = (
    set(q2_req["Requirement_ID"]) == expected_q2_ids
)

all_missing_pass = (
    q2_req["Step3_Final_Status"]
    .eq("MISSING")
    .all()
)

# ------------------------------------------------------------
# Validate structured NME data inventory
# ------------------------------------------------------------

if not DATA_DIR.exists():
    print(f"ERROR — data directory not found: {DATA_DIR}")
    sys.exit(1)

all_csv_files = sorted(DATA_DIR.rglob("*.csv"))

dataset_count_pass = (
    len(all_csv_files) == 22
)

file_lookup = {
    path.name: path
    for path in all_csv_files
}

missing_context_files = [
    filename
    for filename in Q2_CONTEXT_DATASETS
    if filename not in file_lookup
]

if missing_context_files:
    print("ERROR — expected Q2 context datasets not found:")
    for filename in missing_context_files:
        print(" -", filename)
    sys.exit(1)

# ------------------------------------------------------------
# Build Q2 context dataset evidence
# ------------------------------------------------------------

dataset_rows = []

for filename, (
    role,
    analytical_use
) in Q2_CONTEXT_DATASETS.items():

    path = file_lookup[filename]

    try:
        df = pd.read_csv(path)
    except Exception as exc:
        print(f"ERROR reading {path}: {exc}")
        sys.exit(1)

    dataset_rows.append(
        {
            "Dataset": filename,
            "Relative_Path": path.relative_to(ROOT).as_posix(),
            "Rows": len(df),
            "Columns": len(df.columns),
            "Q2_Analytical_Role": role,
            "Direct_Q2_Core_Support": "NO",
            "Q2_Analytical_Use": analytical_use,
        }
    )

dataset_evidence = pd.DataFrame(dataset_rows)

role_order = {
    "SUPPORTING": 1,
    "CONTEXT": 2,
}

dataset_evidence["_Role_Order"] = (
    dataset_evidence["Q2_Analytical_Role"]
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

supporting_count = (
    dataset_evidence["Q2_Analytical_Role"]
    .eq("SUPPORTING")
    .sum()
)

context_count = (
    dataset_evidence["Q2_Analytical_Role"]
    .eq("CONTEXT")
    .sum()
)

primary_count = (
    dataset_evidence["Q2_Analytical_Role"]
    .eq("PRIMARY")
    .sum()
)

direct_support_pass = (
    dataset_evidence["Direct_Q2_Core_Support"]
    .eq("NO")
    .all()
)

classification_pass = (
    len(dataset_evidence) == 7
    and primary_count == 0
    and supporting_count == 4
    and context_count == 3
)

# ------------------------------------------------------------
# Load Step 4 joinability evidence
# ------------------------------------------------------------

if not JOIN_MATRIX.exists():
    print(
        f"ERROR — Step 4 joinability matrix not found: "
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
# Q2-relevant integration evidence
#
# J05:
# Exact Industry alignment exists for one specific NME pair,
# but this must not be generalised to all NME Industry datasets.
#
# J06:
# Internal Industry-label variation appears across leading
# organisation datasets and supports the need for R21 crosswalk.
# ------------------------------------------------------------

Q2_JOIN_IDS = ["J05", "J06"]

missing_join_ids = [
    jid
    for jid in Q2_JOIN_IDS
    if jid not in set(join_df["Join_ID"])
]

if missing_join_ids:
    print(
        "ERROR — expected Q2 Join_IDs missing:",
        missing_join_ids,
    )
    sys.exit(1)

q2_joins = (
    join_df[
        join_df["Join_ID"].isin(Q2_JOIN_IDS)
    ]
    .copy()
)

q2_joins["_Join_Order"] = (
    q2_joins["Join_ID"]
    .map({
        "J05": 1,
        "J06": 2,
    })
)

q2_joins = (
    q2_joins
    .sort_values("_Join_Order")
    .drop(columns="_Join_Order")
    .reset_index(drop=True)
)

q2_join_roles = {
    "J05": (
        "CONTEXT",
        "One verified NME Industry pair has exact 5/5 label alignment, "
        "but Step 4 explicitly warns that this alignment must not be "
        "generalised to all NME Industry datasets."
    ),
    "J06": (
        "INTEGRATION_RISK",
        "Industry labels vary across internal NME organisation datasets. "
        "This reinforces the need for an explicit industry-classification "
        "crosswalk before external occupation-by-industry data is integrated."
    ),
}

q2_joins["Q2_Join_Role"] = (
    q2_joins["Join_ID"]
    .map(lambda x: q2_join_roles[x][0])
)

q2_joins["Q2_Interpretation"] = (
    q2_joins["Join_ID"]
    .map(lambda x: q2_join_roles[x][1])
)

join_ids_pass = (
    q2_joins["Join_ID"].tolist()
    == ["J05", "J06"]
)

join_status_pass = True

if "Final_Joinability" in q2_joins.columns:
    join_status_pass = (
        q2_joins["Final_Joinability"]
        .eq("CONDITIONAL")
        .all()
    )

# ------------------------------------------------------------
# Overall validation
# ------------------------------------------------------------

overall_pass = all(
    [
        requirement_set_pass,
        all_missing_pass,
        dataset_count_pass,
        classification_pass,
        direct_support_pass,
        join_ids_pass,
        join_status_pass,
    ]
)

# ------------------------------------------------------------
# Save outputs
# ------------------------------------------------------------

FEAS_DIR.mkdir(
    parents=True,
    exist_ok=True,
)

dataset_evidence.to_csv(
    OUTPUT_DATASETS,
    index=False,
    encoding="utf-8-sig",
)

q2_joins.to_csv(
    OUTPUT_JOINS,
    index=False,
    encoding="utf-8-sig",
)

# ------------------------------------------------------------
# Console report
# ------------------------------------------------------------

print()
print("=" * 78)
print("STEP 5B-2 — Q2 SUPPORTING CONTEXT & INTEGRATION EVIDENCE")
print("=" * 78)

print()
print("Source-of-truth Question:")
print(
    "Q2 — Which occupations create the most widespread workforce "
    "risk across multiple CME sectors, and are these shortages "
    "primarily associated with training, suitability or "
    "employee-retention gaps?"
)

print()
print("Q2 core requirement check:")
print(
    f"All {len(q2_req)} mapped Q2 requirements are MISSING:",
    "PASS" if all_missing_pass else "FAIL",
)

print()
print("Q2 NME dataset classification:")
print("-" * 78)

print(
    dataset_evidence[
        [
            "Dataset",
            "Q2_Analytical_Role",
            "Direct_Q2_Core_Support",
        ]
    ].to_string(index=False)
)

print()
print("Role counts:")
print("PRIMARY   :", primary_count)
print("SUPPORTING:", supporting_count)
print("CONTEXT   :", context_count)

print()
print("Direct Q2 core-support datasets:")
print(
    "0 — PASS"
    if primary_count == 0 and direct_support_pass
    else "CHECK REQUIRED"
)

print()
print("Q2-relevant Step 4 integration evidence:")
print("-" * 78)

join_display_cols = [
    c for c in [
        "Join_ID",
        "Join_Pair",
        "Cardinality",
        "Final_Joinability",
        "Q2_Join_Role",
    ]
    if c in q2_joins.columns
]

print(
    q2_joins[
        join_display_cols
    ].to_string(index=False)
)

print()
print("Validation:")
print(
    "Q2 requirement set:",
    "PASS" if requirement_set_pass else "FAIL",
)

print(
    "All Q2 requirements MISSING:",
    "PASS" if all_missing_pass else "FAIL",
)

print(
    "22 NME CSV datasets checked:",
    "PASS" if dataset_count_pass else "FAIL",
)

print(
    "Q2 dataset classification:",
    "PASS" if classification_pass else "FAIL",
)

print(
    "No dataset falsely classified as direct Q2 support:",
    "PASS" if direct_support_pass else "FAIL",
)

print(
    "Q2 Join_ID selection J05/J06:",
    "PASS" if join_ids_pass else "FAIL",
)

print(
    "Step 4 joinability statuses preserved:",
    "PASS" if join_status_pass else "FAIL",
)

print()
print(
    "STEP 5B-2 VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Outputs:")
print(OUTPUT_DATASETS)
print(OUTPUT_JOINS)

print()
print(
    "NOTE — NME sector and employment datasets are retained only "
    "as SUPPORTING or CONTEXT evidence. They do not satisfy the "
    "occupation, shortage or shortage-driver requirements in Q2."
)

print()
print(
    "NOTE — No final Q2 feasibility judgement is assigned here."
)

if not overall_pass:
    sys.exit(1)
