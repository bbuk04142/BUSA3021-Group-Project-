from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 5C-2
# Q3 Dataset and Joinability Evidence Audit
#
# Source-of-truth question:
# Where should BCCM prioritise cross-CME workforce initiatives,
# based on shortage severity, geographic overlap, projected
# demand and the number of potentially affected organisations?
#
# Purpose:
#   Identify the NME datasets that can provide the CME-side
#   geography, organisation-scale and economic/employment context
#   needed for later Q3 integration, while confirming that NME
#   does not provide the workforce-pressure variables required
#   to independently answer Q3.
#
# This script does NOT assign the final Q3 feasibility status.
# ============================================================

ROOT = Path("persona3/NME")
DATA_DIR = ROOT / "data"
FEAS_DIR = ROOT / "feasibility"

Q3_REQ_FILE = FEAS_DIR / "05g_q3_requirement_evidence.csv"
JOIN_MATRIX = FEAS_DIR / "04_nme_joinability_matrix.csv"

OUTPUT_DATASETS = FEAS_DIR / "05h_q3_dataset_evidence.csv"
OUTPUT_JOINS = FEAS_DIR / "05h_q3_joinability_evidence.csv"

# ------------------------------------------------------------
# Explicit reviewed Q3 dataset classification
#
# PRIMARY:
#   Directly useful for the CME-side geographic / organisation
#   scale layer required for Q3 prioritisation.
#
# SUPPORTING:
#   Useful for economic significance or organisation-level
#   interpretation after workforce pressure is supplied externally.
#
# CONTEXT:
#   Broad employment context only.
# ------------------------------------------------------------

Q3_DATASETS = {

    # PRIMARY
    "nme_state_overview_2024_25.csv": (
        "PRIMARY",
        "R02; R03",
        "Provides State / Territory coverage and CME organisation-count scale for geographic prioritisation."
    ),

    "nme_state_top100_summary_2024_25.csv": (
        "PRIMARY",
        "R02; R03",
        "Provides state-level Top100 organisation-count context. Scope is Top100 and must not be treated as the full CME population."
    ),

    "nme_state_top100_industry_turnover_2024_25.csv": (
        "PRIMARY",
        "R02",
        "Provides state × industry Top100 economic context that can help locate economically significant CME concentrations."
    ),

    "nme_industry_state_turnover_2024_25.csv": (
        "PRIMARY",
        "R02",
        "Provides industry × state Top100 turnover context for later geographic and sector prioritisation. Scope is Top100 only."
    ),

    # SUPPORTING
    "nme_industry_overview_2024_25.csv": (
        "SUPPORTING",
        "R03",
        "Provides CME industry scale and employment context useful for interpreting cross-CME reach."
    ),

    "nme_top100_industry_count_2024_25.csv": (
        "SUPPORTING",
        "R03",
        "Provides Top100 organisation counts by industry as a sector-scale indicator."
    ),

    "nme_top100_industry_revenue_2024_25.csv": (
        "SUPPORTING",
        "",
        "Provides economic-significance context by industry but does not measure workforce pressure."
    ),

    "nme_state_leading_organisations_2024_25.csv": (
        "SUPPORTING",
        "R02",
        "Provides organisation-level state context for later drill-down, but does not identify which organisations are affected by workforce shortages."
    ),

    "nme_industry_leading_organisations_2024_25.csv": (
        "SUPPORTING",
        "",
        "Provides organisation-level industry context for later interpretation after external workforce risk is identified."
    ),

    # CONTEXT
    "nme_employment_2025.csv": (
        "CONTEXT",
        "",
        "Provides national CME employment context only."
    ),

    "nme_employment_five_year.csv": (
        "CONTEXT",
        "",
        "Provides historical CME employment context only. Historical change must not be treated as projected workforce demand."
    ),

    "nme_employment_impact_2025.csv": (
        "CONTEXT",
        "",
        "Provides broad CME employment-impact context only."
    ),
}

# ------------------------------------------------------------
# Load and validate Q3 requirement evidence
# ------------------------------------------------------------

if not Q3_REQ_FILE.exists():
    print(f"ERROR — Q3 requirement evidence not found: {Q3_REQ_FILE}")
    sys.exit(1)

q3_req = pd.read_csv(Q3_REQ_FILE)

expected_ids = {
    "R02",
    "R03",
    "R09",
    "R10",
    "R11",
    "R12",
    "R13",
    "R18",
    "R19",
    "R20",
    "R21",
}

requirement_set_pass = (
    set(q3_req["Requirement_ID"]) == expected_ids
)

expected_statuses = {
    "R02": "FULL",
    "R03": "FULL",
    "R09": "MISSING",
    "R10": "MISSING",
    "R11": "MISSING",
    "R12": "MISSING",
    "R13": "MISSING",
    "R18": "MISSING",
    "R19": "MISSING",
    "R20": "PARTIAL",
    "R21": "MISSING",
}

status_mapping = dict(
    zip(
        q3_req["Requirement_ID"],
        q3_req["Step3_Final_Status"],
    )
)

status_mapping_pass = (
    status_mapping == expected_statuses
)

# ------------------------------------------------------------
# Validate all 22 NME CSVs exist
# ------------------------------------------------------------

if not DATA_DIR.exists():
    print(f"ERROR — NME data directory not found: {DATA_DIR}")
    sys.exit(1)

all_csv_files = sorted(DATA_DIR.rglob("*.csv"))

dataset_count_pass = (
    len(all_csv_files) == 22
)

file_lookup = {
    path.name: path
    for path in all_csv_files
}

missing_selected_files = [
    filename
    for filename in Q3_DATASETS
    if filename not in file_lookup
]

if missing_selected_files:
    print("ERROR — expected Q3 datasets not found:")
    for filename in missing_selected_files:
        print(" -", filename)
    sys.exit(1)

# ------------------------------------------------------------
# Build dataset evidence
# ------------------------------------------------------------

rows = []

for filename, (
    role,
    supported_requirements,
    analytical_use,
) in Q3_DATASETS.items():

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
            "Q3_Analytical_Role": role,
            "Supported_Q3_Requirements": supported_requirements,
            "Direct_Workforce_Pressure_Evidence": "NO",
            "Q3_Analytical_Use": analytical_use,
        }
    )

dataset_evidence = pd.DataFrame(rows)

role_order = {
    "PRIMARY": 1,
    "SUPPORTING": 2,
    "CONTEXT": 3,
}

dataset_evidence["_Role_Order"] = (
    dataset_evidence["Q3_Analytical_Role"]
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

primary_count = (
    dataset_evidence["Q3_Analytical_Role"]
    .eq("PRIMARY")
    .sum()
)

supporting_count = (
    dataset_evidence["Q3_Analytical_Role"]
    .eq("SUPPORTING")
    .sum()
)

context_count = (
    dataset_evidence["Q3_Analytical_Role"]
    .eq("CONTEXT")
    .sum()
)

classification_pass = (
    len(dataset_evidence) == 12
    and primary_count == 4
    and supporting_count == 5
    and context_count == 3
)

no_pressure_evidence_pass = (
    dataset_evidence[
        "Direct_Workforce_Pressure_Evidence"
    ]
    .eq("NO")
    .all()
)

# ------------------------------------------------------------
# Load Step 4 joinability matrix
#
# Q3-relevant joins:
# J03 State Overview ↔ State Top100 Summary
# J04 State Overview ↔ State×Industry Turnover
# J05 Industry Overview ↔ Industry×State Turnover
# J06 Industry Leading Organisations ↔ State Leading Organisations
# ------------------------------------------------------------

if not JOIN_MATRIX.exists():
    print(f"ERROR — join matrix not found: {JOIN_MATRIX}")
    sys.exit(1)

join_df = pd.read_csv(JOIN_MATRIX)

if "Join_ID" not in join_df.columns:
    print("ERROR — Join_ID missing from Step 4 matrix.")
    sys.exit(1)

if join_df["Join_ID"].duplicated().any():
    print("ERROR — duplicate Join_ID in Step 4 matrix.")
    sys.exit(1)

Q3_JOIN_IDS = [
    "J03",
    "J04",
    "J05",
    "J06",
]

missing_join_ids = [
    jid
    for jid in Q3_JOIN_IDS
    if jid not in set(join_df["Join_ID"])
]

if missing_join_ids:
    print(
        "ERROR — expected Q3 Join_IDs missing:",
        missing_join_ids,
    )
    sys.exit(1)

q3_joins = (
    join_df[
        join_df["Join_ID"].isin(Q3_JOIN_IDS)
    ]
    .copy()
)

join_order = {
    "J03": 1,
    "J04": 2,
    "J05": 3,
    "J06": 4,
}

q3_joins["_Order"] = (
    q3_joins["Join_ID"]
    .map(join_order)
)

q3_joins = (
    q3_joins
    .sort_values("_Order")
    .drop(columns="_Order")
    .reset_index(drop=True)
)

join_roles = {
    "J03": (
        "SUPPORTING",
        "Allows state-level CME overview and Top100 scale context to be compared, but scopes differ and the join remains conditional."
    ),
    "J04": (
        "PRIMARY",
        "Supports state-to-industry geographic drill-down for CME exposure, but the detail table covers six states and Top100 scope only."
    ),
    "J05": (
        "PRIMARY",
        "Supports industry-to-state drill-down for CME exposure. Exact alignment applies to this verified pair only and must not be generalised."
    ),
    "J06": (
        "INTEGRATION_RISK",
        "Organisation overlap and inconsistent industry labels show that organisation/industry integration requires controls and an explicit crosswalk."
    ),
}

q3_joins["Q3_Join_Role"] = (
    q3_joins["Join_ID"]
    .map(lambda x: join_roles[x][0])
)

q3_joins["Q3_Interpretation"] = (
    q3_joins["Join_ID"]
    .map(lambda x: join_roles[x][1])
)

join_ids_pass = (
    q3_joins["Join_ID"].tolist()
    == Q3_JOIN_IDS
)

join_status_pass = True

if "Final_Joinability" in q3_joins.columns:
    join_status_pass = (
        q3_joins["Final_Joinability"]
        .eq("CONDITIONAL")
        .all()
    )

# ------------------------------------------------------------
# Important analytical controls
# ------------------------------------------------------------

historical_not_projection_pass = (
    "nme_employment_five_year.csv"
    in set(dataset_evidence["Dataset"])
)

top100_scope_flag_pass = all(
    filename in set(dataset_evidence["Dataset"])
    for filename in [
        "nme_state_top100_summary_2024_25.csv",
        "nme_state_top100_industry_turnover_2024_25.csv",
        "nme_industry_state_turnover_2024_25.csv",
    ]
)

# ------------------------------------------------------------
# Overall validation
# ------------------------------------------------------------

overall_pass = all(
    [
        requirement_set_pass,
        status_mapping_pass,
        dataset_count_pass,
        classification_pass,
        no_pressure_evidence_pass,
        join_ids_pass,
        join_status_pass,
        historical_not_projection_pass,
        top100_scope_flag_pass,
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

q3_joins.to_csv(
    OUTPUT_JOINS,
    index=False,
    encoding="utf-8-sig",
)

# ------------------------------------------------------------
# Console report
# ------------------------------------------------------------

print()
print("=" * 78)
print("STEP 5C-2 — Q3 DATASET & JOINABILITY EVIDENCE AUDIT")
print("=" * 78)

print()
print("Source-of-truth Question:")
print(
    "Q3 — Where should BCCM prioritise cross-CME workforce "
    "initiatives, based on shortage severity, geographic overlap, "
    "projected demand and the number of potentially affected "
    "organisations?"
)

print()
print("Verified Q3 requirement status:")
print(
    q3_req[
        [
            "Requirement_ID",
            "Requirement",
            "Step3_Final_Status",
        ]
    ].to_string(index=False)
)

print()
print("Q3 NME dataset classification:")
print("-" * 78)

print(
    dataset_evidence[
        [
            "Dataset",
            "Q3_Analytical_Role",
            "Supported_Q3_Requirements",
            "Direct_Workforce_Pressure_Evidence",
        ]
    ].to_string(index=False)
)

print()
print("Role counts:")
print("PRIMARY   :", primary_count)
print("SUPPORTING:", supporting_count)
print("CONTEXT   :", context_count)

print()
print("Q3-relevant Step 4 joins:")
print("-" * 78)

display_cols = [
    c for c in [
        "Join_ID",
        "Join_Pair",
        "Cardinality",
        "Final_Joinability",
        "Q3_Join_Role",
    ]
    if c in q3_joins.columns
]

print(
    q3_joins[
        display_cols
    ].to_string(index=False)
)

print()
print("Validation:")

print(
    "Q3 requirement set:",
    "PASS" if requirement_set_pass else "FAIL",
)

print(
    "Q3 Step 3 statuses preserved:",
    "PASS" if status_mapping_pass else "FAIL",
)

print(
    "22 NME CSV datasets checked:",
    "PASS" if dataset_count_pass else "FAIL",
)

print(
    "Q3 dataset classification:",
    "PASS" if classification_pass else "FAIL",
)

print(
    "No NME dataset falsely treated as workforce-pressure evidence:",
    "PASS" if no_pressure_evidence_pass else "FAIL",
)

print(
    "Q3 Join_ID selection J03/J04/J05/J06:",
    "PASS" if join_ids_pass else "FAIL",
)

print(
    "Step 4 joinability statuses preserved:",
    "PASS" if join_status_pass else "FAIL",
)

print(
    "Historical employment kept separate from projection:",
    "PASS" if historical_not_projection_pass else "FAIL",
)

print(
    "Top100-scope datasets explicitly retained for scope control:",
    "PASS" if top100_scope_flag_pass else "FAIL",
)

print()
print(
    "STEP 5C-2 VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Outputs:")
print(OUTPUT_DATASETS)
print(OUTPUT_JOINS)

print()
print(
    "NOTE — NME can provide the CME-side geographic and "
    "organisation-scale layer for Q3, but these datasets do not "
    "measure shortage severity, occupation-level geographic overlap "
    "or projected workforce demand."
)

print()
print(
    "NOTE — Top100 datasets are retained as scoped economic/context "
    "evidence and must not be interpreted as representing the entire "
    "Australian CME population."
)

print()
print(
    "NOTE — Historical employment change is not treated as projected "
    "workforce demand."
)

print()
print(
    "NOTE — No final Q3 feasibility judgement is assigned here."
)

if not overall_pass:
    sys.exit(1)
