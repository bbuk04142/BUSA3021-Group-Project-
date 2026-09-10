from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 5D
# Consolidated Persona 3 NME Question Feasibility
#
# Purpose:
#   Consolidate the already reviewed and validated final
#   feasibility results for Persona 3 Q1, Q2 and Q3.
#
# IMPORTANT:
#   This script does NOT create new feasibility judgements.
#   It preserves the final reviewed judgements from:
#       Q1 = PARTIAL
#       Q2 = NOT FEASIBLE
#       Q3 = PARTIAL
#
# NOTE:
#   Q1 was generated with slightly different column names from
#   Q2/Q3. This script explicitly supports both schemas.
# ============================================================

ROOT = Path("persona3/NME")
FEAS_DIR = ROOT / "feasibility"

Q1_FILE = FEAS_DIR / "05c_q1_final_feasibility.csv"
Q2_FILE = FEAS_DIR / "05f_q2_final_feasibility.csv"
Q3_FILE = FEAS_DIR / "05i_q3_final_feasibility.csv"

OUTPUT_FILE = (
    FEAS_DIR
    / "05_nme_persona3_question_feasibility.csv"
)

# ------------------------------------------------------------
# Exact final source-of-truth questions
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

EXPECTED_STATUS = {
    "Q1": "PARTIAL",
    "Q2": "NOT FEASIBLE",
    "Q3": "PARTIAL",
}

source_files = {
    "Q1": Q1_FILE,
    "Q2": Q2_FILE,
    "Q3": Q3_FILE,
}

# ------------------------------------------------------------
# Check source files
# ------------------------------------------------------------

for qid, path in source_files.items():
    if not path.exists():
        print(f"ERROR — {qid} final feasibility file not found:")
        print(path)
        sys.exit(1)

# ------------------------------------------------------------
# Load one-row final records
# ------------------------------------------------------------

loaded = {}

for qid, path in source_files.items():

    df = pd.read_csv(path)

    if len(df) != 1:
        print(
            f"ERROR — {qid} final feasibility file should "
            f"contain exactly 1 row, found {len(df)}."
        )
        sys.exit(1)

    loaded[qid] = df.iloc[0]

# ------------------------------------------------------------
# Flexible extraction across Q1/Q2/Q3 schemas
# ------------------------------------------------------------

def first_existing(row, candidates, default=""):
    for col in candidates:
        if col in row.index:
            value = row[col]

            if pd.notna(value):
                text = str(value).strip()
                if text != "":
                    return text

    return default


def extract_status(row):
    return first_existing(
        row,
        [
            # Q2/Q3
            "NME_Final_Feasibility",

            # Q1
            "Final_NME_Feasibility",

            # Other possible legacy names
            "Final_Feasibility",
            "Final_Status",
            "NME_Feasibility",
        ],
    )


def extract_judgement(row):
    return first_existing(
        row,
        [
            # Q2/Q3
            "Final_Judgement",

            # Q1
            "Final_Rationale",

            # Other possible names
            "BA_Judgement",
            "Judgement",
        ],
    )


def extract_role(row):
    return first_existing(
        row,
        [
            # Q2/Q3
            "NME_Analytical_Role",

            # Q1
            "NME_Role_in_Final_Analysis",

            # Other possible names
            "NME_Role",
            "Analytical_Role",
        ],
    )


def extract_external(row):
    return first_existing(
        row,
        [
            "External_Data_Required",
            "External_Data_Requirement",
        ],
    )


# ------------------------------------------------------------
# Build consolidated final table
# ------------------------------------------------------------

rows = []

for qid in ["Q1", "Q2", "Q3"]:

    source = loaded[qid]

    status = extract_status(source)
    judgement = extract_judgement(source)
    nme_role = extract_role(source)
    external = extract_external(source)

    rows.append(
        {
            "Question_ID": qid,
            "Question": QUESTIONS[qid],
            "NME_Final_Feasibility": status,
            "BA_Judgement": judgement,
            "NME_Analytical_Role": nme_role,
            "External_Data_Required": external,
            "Source_Final_File": (
                source_files[qid]
                .relative_to(ROOT)
                .as_posix()
            ),
        }
    )

result = pd.DataFrame(rows)

# ------------------------------------------------------------
# Step 5 synthesis
# ------------------------------------------------------------

synthesis = {
    "Q1": (
        "NME provides CME sector/state exposure, organisation scale, "
        "economic significance and employment context, but external "
        "workforce shortage and projection data are required."
    ),
    "Q2": (
        "NME does not provide the occupation-level analytical spine "
        "required for cross-sector workforce-risk and shortage-driver "
        "analysis; its role is supporting context only."
    ),
    "Q3": (
        "NME provides CME geography and organisation-scale evidence "
        "for prioritisation, but external workforce-pressure data are "
        "required to determine actual priority locations."
    ),
}

result["Step5_Synthesis"] = (
    result["Question_ID"].map(synthesis)
)

# ------------------------------------------------------------
# Validation
# ------------------------------------------------------------

row_count_pass = (
    len(result) == 3
)

question_order_pass = (
    result["Question_ID"].tolist()
    == ["Q1", "Q2", "Q3"]
)

status_mapping = dict(
    zip(
        result["Question_ID"],
        result["NME_Final_Feasibility"],
    )
)

status_pass = (
    status_mapping == EXPECTED_STATUS
)

question_text_pass = (
    result["Question"].tolist()
    == [
        QUESTIONS["Q1"],
        QUESTIONS["Q2"],
        QUESTIONS["Q3"],
    ]
)

judgement_pass = (
    result["BA_Judgement"]
    .fillna("")
    .str.strip()
    .ne("")
    .all()
)

role_pass = (
    result["NME_Analytical_Role"]
    .fillna("")
    .str.strip()
    .ne("")
    .all()
)

external_pass = (
    result["External_Data_Required"]
    .fillna("")
    .str.strip()
    .ne("")
    .all()
)

source_file_pass = all(
    (ROOT / p).exists()
    for p in result["Source_Final_File"]
)

source_status_pass = all(
    extract_status(loaded[qid])
    == EXPECTED_STATUS[qid]
    for qid in ["Q1", "Q2", "Q3"]
)

no_full_pass = (
    "FULL"
    not in set(result["NME_Final_Feasibility"])
)

q2_not_feasible_pass = (
    result.loc[
        result["Question_ID"] == "Q2",
        "NME_Final_Feasibility"
    ].iloc[0]
    == "NOT FEASIBLE"
)

q1_q3_partial_pass = (
    result.loc[
        result["Question_ID"].isin(["Q1", "Q3"]),
        "NME_Final_Feasibility"
    ].tolist()
    == ["PARTIAL", "PARTIAL"]
)

overall_pass = all(
    [
        row_count_pass,
        question_order_pass,
        status_pass,
        question_text_pass,
        judgement_pass,
        role_pass,
        external_pass,
        source_file_pass,
        source_status_pass,
        no_full_pass,
        q2_not_feasible_pass,
        q1_q3_partial_pass,
    ]
)

# ------------------------------------------------------------
# Save consolidated Step 5 table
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
# Console report
# ------------------------------------------------------------

print()
print("=" * 78)
print("STEP 5D — CONSOLIDATED PERSONA 3 NME QUESTION FEASIBILITY")
print("=" * 78)

print()
print("Final question-level results:")
print("-" * 78)

print(
    result[
        [
            "Question_ID",
            "NME_Final_Feasibility",
            "Step5_Synthesis",
        ]
    ].to_string(index=False)
)

print()
print("Final status mapping:")
print("Q1:", status_mapping.get("Q1"))
print("Q2:", status_mapping.get("Q2"))
print("Q3:", status_mapping.get("Q3"))

print()
print("Validation:")

print(
    "Exactly 3 questions:",
    "PASS" if row_count_pass else "FAIL",
)

print(
    "Q1/Q2/Q3 order:",
    "PASS" if question_order_pass else "FAIL",
)

print(
    "Exact source-of-truth questions:",
    "PASS" if question_text_pass else "FAIL",
)

print(
    "Final status mapping preserved:",
    "PASS" if status_pass else "FAIL",
)

print(
    "Source final statuses independently verified:",
    "PASS" if source_status_pass else "FAIL",
)

print(
    "BA judgements preserved:",
    "PASS" if judgement_pass else "FAIL",
)

print(
    "NME analytical roles preserved:",
    "PASS" if role_pass else "FAIL",
)

print(
    "External-data requirements preserved:",
    "PASS" if external_pass else "FAIL",
)

print(
    "Source final files exist:",
    "PASS" if source_file_pass else "FAIL",
)

print(
    "No question incorrectly classified FULL:",
    "PASS" if no_full_pass else "FAIL",
)

print(
    "Q2 remains NOT FEASIBLE:",
    "PASS" if q2_not_feasible_pass else "FAIL",
)

print(
    "Q1 and Q3 remain PARTIAL:",
    "PASS" if q1_q3_partial_pass else "FAIL",
)

print()
print(
    "STEP 5D VALIDATION:",
    "PASS" if overall_pass else "FAIL",
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print("STEP 5 INTERPRETATION:")
print(
    "NME is not a standalone workforce-pressure dataset. "
    "Its strongest Persona 3 role is as the internal CME "
    "exposure, scale, economic-significance and geographic "
    "context layer that will later be integrated with external "
    "workforce data."
)

print()
print(
    "NOTE — NOT FEASIBLE for Q2 means NME alone cannot answer "
    "Q2. It does not mean Persona 3 Q2 is inherently infeasible."
)

if not overall_pass:
    sys.exit(1)
