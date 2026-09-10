from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 6A
# External Data Gap Candidate Extraction
#
# Purpose:
#   Convert NME MISSING/PARTIAL requirements into candidate
#   external-data gaps for Persona 3 Q1/Q2/Q3.
#
# IMPORTANT:
#   This step does NOT search external sources.
#   It derives candidate gaps only from already validated
#   NME feasibility evidence.
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"

STEP3_FILE = FEAS_DIR / "03_nme_granularity_audit.csv"

Q1_FILE = FEAS_DIR / "05a_q1_requirement_evidence.csv"
Q2_FILE = FEAS_DIR / "05d_q2_requirement_evidence.csv"
Q3_FILE = FEAS_DIR / "05g_q3_requirement_evidence.csv"

OUTPUT_FILE = FEAS_DIR / "06a_external_gap_candidates.csv"

# ------------------------------------------------------------
# Check required source files
# ------------------------------------------------------------

required_files = {
    "Step 3 Granularity Audit": STEP3_FILE,
    "Q1 Requirement Evidence": Q1_FILE,
    "Q2 Requirement Evidence": Q2_FILE,
    "Q3 Requirement Evidence": Q3_FILE,
}

for name, path in required_files.items():
    if not path.exists():
        print(f"ERROR — missing source file: {name}")
        print(path)
        sys.exit(1)

# ------------------------------------------------------------
# Load Step 3 master requirement status
# ------------------------------------------------------------

step3 = pd.read_csv(STEP3_FILE)

required_step3_columns = {
    "Requirement_ID",
    "Requirement",
    "Final_Status",
}

missing_cols = required_step3_columns - set(step3.columns)

if missing_cols:
    print("ERROR — Step 3 file missing columns:")
    print(sorted(missing_cols))
    print()
    print("Actual columns:")
    print(step3.columns.tolist())
    sys.exit(1)

step3["Requirement_ID"] = (
    step3["Requirement_ID"]
    .astype(str)
    .str.strip()
)

step3["Final_Status"] = (
    step3["Final_Status"]
    .astype(str)
    .str.strip()
    .str.upper()
)

step3_lookup = step3.set_index("Requirement_ID")

# ------------------------------------------------------------
# Final Persona 3 requirement mapping
#
# These mappings preserve the reviewed Step 5 judgements.
# ------------------------------------------------------------

QUESTION_REQUIREMENTS = {

    "Q1": {
        "R01": "DIRECT",
        "R02": "DIRECT",
        "R03": "DIRECT",
        "R04": "DIRECT",
        "R07": "DIRECT",
        "R11": "CORE",
        "R12": "CORE",
        "R13": "CORE",
        "R19": "CORE",
        "R21": "INTEGRATION",
    },

    "Q2": {
        "R08": "CORE",
        "R09": "CORE",
        "R11": "CORE",
        "R12": "SUPPORTING",
        "R15": "DRIVER",
        "R16": "DRIVER",
        "R17": "DRIVER",
        "R18": "CORE",
        "R21": "INTEGRATION",
    },

    "Q3": {
        "R02": "CORE",
        "R03": "CORE",
        "R09": "SUPPORTING",
        "R10": "CORE",
        "R11": "SUPPORTING",
        "R12": "CORE",
        "R13": "CORE",
        "R18": "CORE",
        "R19": "CORE",
        "R20": "DECISION",
        "R21": "INTEGRATION",
    },
}

# ------------------------------------------------------------
# Exact final questions
# ------------------------------------------------------------

QUESTIONS = {

    "Q1": (
        "Which Australian CME sectors and states face the greatest "
        "combined workforce pressure, considering occupation shortages, "
        "projected employment growth and the number and economic "
        "significance of CMEs operating in each sector?"
    ),

    "Q2": (
        "Which occupations create the most widespread workforce risk "
        "across multiple CME sectors, and are these shortages primarily "
        "associated with training, suitability or employee-retention gaps?"
    ),

    "Q3": (
        "Where should BCCM prioritise cross-CME workforce initiatives, "
        "based on shortage severity, geographic overlap, projected demand "
        "and the number of potentially affected organisations?"
    ),
}

# ------------------------------------------------------------
# Candidate extraction
#
# Only Step 3 MISSING or PARTIAL requirements are retained.
# FULL requirements are already sufficiently supported by NME
# and are therefore not external-data gaps.
# ------------------------------------------------------------

rows = []

for qid in ["Q1", "Q2", "Q3"]:

    for rid, role in QUESTION_REQUIREMENTS[qid].items():

        if rid not in step3_lookup.index:
            print(
                f"ERROR — {rid} mapped to {qid} "
                f"but not found in Step 3 master audit."
            )
            sys.exit(1)

        row = step3_lookup.loc[rid]

        status = str(row["Final_Status"]).strip().upper()

        if status not in {"MISSING", "PARTIAL"}:
            continue

        rows.append(
            {
                "Question_ID": qid,
                "Question": QUESTIONS[qid],
                "Requirement_ID": rid,
                "Requirement": row["Requirement"],
                "Question_Role": role,
                "NME_Status": status,
                "Gap_Type": (
                    "EXTERNAL DATA REQUIRED"
                    if status == "MISSING"
                    else "EXTERNAL DATA / SUPPLEMENTARY EVIDENCE REQUIRED"
                ),
            }
        )

candidate = pd.DataFrame(rows)

# ------------------------------------------------------------
# Validation
# ------------------------------------------------------------

expected_ids = {
    "Q1": {
        "R11",
        "R12",
        "R13",
        "R19",
        "R21",
    },

    "Q2": {
        "R08",
        "R09",
        "R11",
        "R12",
        "R15",
        "R16",
        "R17",
        "R18",
        "R21",
    },

    "Q3": {
        "R09",
        "R10",
        "R11",
        "R12",
        "R13",
        "R18",
        "R19",
        "R20",
        "R21",
    },
}

actual_ids = {
    qid: set(
        candidate.loc[
            candidate["Question_ID"] == qid,
            "Requirement_ID"
        ]
    )
    for qid in ["Q1", "Q2", "Q3"]
}

requirement_set_pass = (
    actual_ids == expected_ids
)

valid_status_pass = (
    set(candidate["NME_Status"])
    <= {"MISSING", "PARTIAL"}
)

no_full_pass = (
    "FULL"
    not in set(candidate["NME_Status"])
)

question_text_pass = all(
    candidate.loc[
        candidate["Question_ID"] == qid,
        "Question"
    ].eq(QUESTIONS[qid]).all()
    for qid in ["Q1", "Q2", "Q3"]
)

# R20 should be the only PARTIAL requirement in candidate gaps.
partial_rows = candidate[
    candidate["NME_Status"] == "PARTIAL"
]

partial_pass = (
    len(partial_rows) == 1
    and partial_rows.iloc[0]["Requirement_ID"] == "R20"
    and partial_rows.iloc[0]["Question_ID"] == "Q3"
)

# Q2 explicit shortage drivers must be included.
q2_driver_ids = set(
    candidate.loc[
        (candidate["Question_ID"] == "Q2")
        & (candidate["Question_Role"] == "DRIVER"),
        "Requirement_ID"
    ]
)

q2_driver_pass = (
    q2_driver_ids
    == {"R15", "R16", "R17"}
)

# R14 must NOT appear because Q2 final wording focuses on
# training, suitability and employee-retention gaps.
r14_excluded_pass = (
    "R14"
    not in set(candidate["Requirement_ID"])
)

# Count expectations:
# Q1 = 5
# Q2 = 9
# Q3 = 9
count_pass = (
    len(candidate[candidate["Question_ID"] == "Q1"]) == 5
    and len(candidate[candidate["Question_ID"] == "Q2"]) == 9
    and len(candidate[candidate["Question_ID"] == "Q3"]) == 9
)

overall_pass = all(
    [
        requirement_set_pass,
        valid_status_pass,
        no_full_pass,
        question_text_pass,
        partial_pass,
        q2_driver_pass,
        r14_excluded_pass,
        count_pass,
    ]
)

# ------------------------------------------------------------
# Sort and save
# ------------------------------------------------------------

candidate["Requirement_Num"] = (
    candidate["Requirement_ID"]
    .str.extract(r"(\d+)")
    .astype(int)
)

candidate = (
    candidate
    .sort_values(
        ["Question_ID", "Requirement_Num"]
    )
    .drop(columns=["Requirement_Num"])
    .reset_index(drop=True)
)

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True,
)

candidate.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig",
)

# ------------------------------------------------------------
# Console report
# ------------------------------------------------------------

print()
print("=" * 82)
print("STEP 6A — EXTERNAL DATA GAP CANDIDATE EXTRACTION")
print("=" * 82)

print()
print("Candidate gaps by question:")
print("-" * 82)

summary = (
    candidate.groupby(
        ["Question_ID", "NME_Status"]
    )
    .size()
    .reset_index(name="Count")
)

print(summary.to_string(index=False))

print()
print("Requirement candidates:")
print("-" * 82)

print(
    candidate[
        [
            "Question_ID",
            "Requirement_ID",
            "Requirement",
            "Question_Role",
            "NME_Status",
        ]
    ].to_string(index=False)
)

print()
print("Counts:")
print(
    "Q1:",
    len(
        candidate[
            candidate["Question_ID"] == "Q1"
        ]
    )
)

print(
    "Q2:",
    len(
        candidate[
            candidate["Question_ID"] == "Q2"
        ]
    )
)

print(
    "Q3:",
    len(
        candidate[
            candidate["Question_ID"] == "Q3"
        ]
    )
)

print()
print(
    "Unique missing/partial requirements:",
    candidate["Requirement_ID"].nunique(),
)

print()
print("Validation:")

print(
    "Expected requirement sets:",
    "PASS" if requirement_set_pass else "FAIL",
)

print(
    "Only MISSING/PARTIAL retained:",
    "PASS" if valid_status_pass else "FAIL",
)

print(
    "No FULL requirement treated as external gap:",
    "PASS" if no_full_pass else "FAIL",
)

print(
    "Exact Q1/Q2/Q3 wording preserved:",
    "PASS" if question_text_pass else "FAIL",
)

print(
    "R20 is the only PARTIAL candidate:",
    "PASS" if partial_pass else "FAIL",
)

print(
    "Q2 explicit drivers R15/R16/R17 retained:",
    "PASS" if q2_driver_pass else "FAIL",
)

print(
    "R14 correctly excluded from final Q2 mapping:",
    "PASS" if r14_excluded_pass else "FAIL",
)

print(
    "Expected Q1/Q2/Q3 candidate counts:",
    "PASS" if count_pass else "FAIL",
)

print()
print(
    "STEP 6A VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NEXT: Consolidate repeated requirement-level gaps "
    "across Q1/Q2/Q3 into a sourcing-oriented gap register."
)

if not overall_pass:
    sys.exit(1)
