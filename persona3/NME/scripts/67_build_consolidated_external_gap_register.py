from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 6B
# Consolidated External Data Gap Register
#
# Purpose:
#   Consolidate repeated requirement-level gaps across Q1/Q2/Q3
#   into one sourcing-oriented gap register.
#
# IMPORTANT:
#   This step does NOT search external sources and does NOT yet
#   define detailed sourcing specifications such as geography,
#   time coverage or join keys. Those are added in Step 6C.
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"

INPUT_FILE = FEAS_DIR / "06a_external_gap_candidates.csv"
OUTPUT_FILE = FEAS_DIR / "06b_consolidated_external_gap_register.csv"

if not INPUT_FILE.exists():
    print("ERROR — Step 6A candidate file not found:")
    print(INPUT_FILE)
    sys.exit(1)

df = pd.read_csv(INPUT_FILE)

required_columns = {
    "Question_ID",
    "Requirement_ID",
    "Requirement",
    "Question_Role",
    "NME_Status",
    "Gap_Type",
}

missing_cols = required_columns - set(df.columns)

if missing_cols:
    print("ERROR — missing Step 6A columns:")
    print(sorted(missing_cols))
    sys.exit(1)

# ------------------------------------------------------------
# Stable Gap ID mapping
#
# One consolidated gap per unique requirement.
# IDs are ordered by analytical dependency rather than by
# question appearance.
# ------------------------------------------------------------

GAP_MAP = {
    "R08": "G01",
    "R09": "G02",
    "R10": "G03",
    "R11": "G04",
    "R12": "G05",
    "R13": "G06",
    "R15": "G07",
    "R16": "G08",
    "R17": "G09",
    "R18": "G10",
    "R19": "G11",
    "R20": "G12",
    "R21": "G13",
}

EXPECTED_REQUIREMENTS = set(GAP_MAP.keys())

actual_requirements = set(
    df["Requirement_ID"].astype(str).str.strip()
)

if actual_requirements != EXPECTED_REQUIREMENTS:
    print("ERROR — unexpected requirement set.")
    print()
    print("Expected:")
    print(sorted(EXPECTED_REQUIREMENTS))
    print()
    print("Actual:")
    print(sorted(actual_requirements))
    sys.exit(1)

# ------------------------------------------------------------
# Helpers
# ------------------------------------------------------------

QUESTION_ORDER = {
    "Q1": 1,
    "Q2": 2,
    "Q3": 3,
}

ROLE_ORDER = {
    "CORE": 1,
    "DIRECT": 2,
    "DRIVER": 3,
    "SUPPORTING": 4,
    "DECISION": 5,
    "INTEGRATION": 6,
}

def ordered_unique(values, order_map=None):
    vals = []

    for value in values:
        text = str(value).strip()

        if text and text not in vals:
            vals.append(text)

    if order_map:
        vals = sorted(
            vals,
            key=lambda x: order_map.get(x, 999)
        )
    else:
        vals = sorted(vals)

    return vals

# ------------------------------------------------------------
# Consolidate one row per requirement
# ------------------------------------------------------------

rows = []

for rid, group in df.groupby("Requirement_ID"):

    rid = str(rid).strip()

    requirement_names = (
        group["Requirement"]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
        .tolist()
    )

    if len(requirement_names) != 1:
        print(
            f"ERROR — inconsistent requirement names for {rid}:"
        )
        print(requirement_names)
        sys.exit(1)

    statuses = (
        group["NME_Status"]
        .dropna()
        .astype(str)
        .str.strip()
        .str.upper()
        .unique()
        .tolist()
    )

    if len(statuses) != 1:
        print(
            f"ERROR — inconsistent NME statuses for {rid}:"
        )
        print(statuses)
        sys.exit(1)

    gap_types = (
        group["Gap_Type"]
        .dropna()
        .astype(str)
        .str.strip()
        .unique()
        .tolist()
    )

    if len(gap_types) != 1:
        print(
            f"ERROR — inconsistent gap types for {rid}:"
        )
        print(gap_types)
        sys.exit(1)

    related_questions = ordered_unique(
        group["Question_ID"],
        QUESTION_ORDER
    )

    question_roles = ordered_unique(
        group["Question_Role"],
        ROLE_ORDER
    )

    rows.append(
        {
            "Gap_ID": GAP_MAP[rid],
            "Requirement_ID": rid,
            "Requirement": requirement_names[0],
            "Related_Questions": "; ".join(related_questions),
            "Question_Roles": "; ".join(question_roles),
            "NME_Status": statuses[0],
            "Gap_Type": gap_types[0],
            "Question_Count": len(related_questions),
            "Consolidation_Note": (
                "Repeated requirement-level gaps across Persona 3 "
                "questions were consolidated into one external-data gap."
                if len(related_questions) > 1
                else
                "Requirement appears in one Persona 3 question only."
            ),
        }
    )

result = pd.DataFrame(rows)

# ------------------------------------------------------------
# Sort by Gap ID
# ------------------------------------------------------------

result["Gap_Num"] = (
    result["Gap_ID"]
    .str.extract(r"(\d+)")
    .astype(int)
)

result = (
    result
    .sort_values("Gap_Num")
    .drop(columns=["Gap_Num"])
    .reset_index(drop=True)
)

# ------------------------------------------------------------
# Expected question dependencies
# ------------------------------------------------------------

EXPECTED_QUESTION_MAP = {
    "R08": {"Q2"},
    "R09": {"Q2", "Q3"},
    "R10": {"Q3"},
    "R11": {"Q1", "Q2", "Q3"},
    "R12": {"Q1", "Q2", "Q3"},
    "R13": {"Q1", "Q3"},
    "R15": {"Q2"},
    "R16": {"Q2"},
    "R17": {"Q2"},
    "R18": {"Q2", "Q3"},
    "R19": {"Q1", "Q3"},
    "R20": {"Q3"},
    "R21": {"Q1", "Q2", "Q3"},
}

actual_question_map = {}

for _, row in result.iterrows():

    qs = {
        q.strip()
        for q in str(row["Related_Questions"]).split(";")
        if q.strip()
    }

    actual_question_map[
        row["Requirement_ID"]
    ] = qs

# ------------------------------------------------------------
# Validation
# ------------------------------------------------------------

row_count_pass = (
    len(result) == 13
)

unique_gap_pass = (
    result["Gap_ID"].nunique() == 13
)

unique_requirement_pass = (
    result["Requirement_ID"].nunique() == 13
)

gap_sequence_pass = (
    result["Gap_ID"].tolist()
    == [f"G{i:02d}" for i in range(1, 14)]
)

requirement_set_pass = (
    set(result["Requirement_ID"])
    == EXPECTED_REQUIREMENTS
)

question_map_pass = (
    actual_question_map
    == EXPECTED_QUESTION_MAP
)

status_pass = (
    set(result["NME_Status"])
    <= {"MISSING", "PARTIAL"}
)

partial_rows = result[
    result["NME_Status"] == "PARTIAL"
]

partial_pass = (
    len(partial_rows) == 1
    and partial_rows.iloc[0]["Requirement_ID"] == "R20"
)

missing_count_pass = (
    len(
        result[
            result["NME_Status"] == "MISSING"
        ]
    ) == 12
)

r11_all_questions_pass = (
    actual_question_map["R11"]
    == {"Q1", "Q2", "Q3"}
)

r12_all_questions_pass = (
    actual_question_map["R12"]
    == {"Q1", "Q2", "Q3"}
)

r21_all_questions_pass = (
    actual_question_map["R21"]
    == {"Q1", "Q2", "Q3"}
)

overall_pass = all(
    [
        row_count_pass,
        unique_gap_pass,
        unique_requirement_pass,
        gap_sequence_pass,
        requirement_set_pass,
        question_map_pass,
        status_pass,
        partial_pass,
        missing_count_pass,
        r11_all_questions_pass,
        r12_all_questions_pass,
        r21_all_questions_pass,
    ]
)

# ------------------------------------------------------------
# Save
# ------------------------------------------------------------

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True,
)

result.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig",
)

# ------------------------------------------------------------
# Console output
# ------------------------------------------------------------

print()
print("=" * 92)
print("STEP 6B — CONSOLIDATED EXTERNAL DATA GAP REGISTER")
print("=" * 92)

print()
print(
    result[
        [
            "Gap_ID",
            "Requirement_ID",
            "Requirement",
            "Related_Questions",
            "NME_Status",
        ]
    ].to_string(index=False)
)

print()
print("Counts:")
print("Candidate rows from Step 6A:", len(df))
print("Consolidated unique gaps:", len(result))
print(
    "MISSING:",
    len(result[result["NME_Status"] == "MISSING"])
)
print(
    "PARTIAL:",
    len(result[result["NME_Status"] == "PARTIAL"])
)

print()
print("Validation:")

print(
    "Exactly 13 consolidated gaps:",
    "PASS" if row_count_pass else "FAIL",
)

print(
    "Gap IDs unique:",
    "PASS" if unique_gap_pass else "FAIL",
)

print(
    "Requirement IDs unique:",
    "PASS" if unique_requirement_pass else "FAIL",
)

print(
    "Gap sequence G01-G13:",
    "PASS" if gap_sequence_pass else "FAIL",
)

print(
    "Expected requirement set preserved:",
    "PASS" if requirement_set_pass else "FAIL",
)

print(
    "Question dependency mapping preserved:",
    "PASS" if question_map_pass else "FAIL",
)

print(
    "Only MISSING/PARTIAL statuses retained:",
    "PASS" if status_pass else "FAIL",
)

print(
    "R20 remains the only PARTIAL gap:",
    "PASS" if partial_pass else "FAIL",
)

print(
    "Exactly 12 MISSING gaps:",
    "PASS" if missing_count_pass else "FAIL",
)

print(
    "R11 linked to Q1/Q2/Q3:",
    "PASS" if r11_all_questions_pass else "FAIL",
)

print(
    "R12 linked to Q1/Q2/Q3:",
    "PASS" if r12_all_questions_pass else "FAIL",
)

print(
    "R21 linked to Q1/Q2/Q3:",
    "PASS" if r21_all_questions_pass else "FAIL",
)

print()
print(
    "STEP 6B VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NEXT: Step 6C will convert these 13 gaps into "
    "external-data sourcing specifications by defining "
    "required granularity, geography, time coverage, "
    "likely join keys and minimum analytical fields."
)

if not overall_pass:
    sys.exit(1)
