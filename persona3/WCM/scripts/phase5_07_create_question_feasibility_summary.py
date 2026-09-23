from pathlib import Path
import pandas as pd

print("=" * 104)
print("WCM PHASE 5 - STEP 07")
print("CREATE QUESTION-LEVEL PERSONA 3 FEASIBILITY SUMMARY")
print("=" * 104)

input_path = Path(
    "persona3/WCM/feasibility_results/"
    "wcm_persona3_requirement_feasibility.csv"
)

output_path = Path(
    "persona3/WCM/feasibility_results/"
    "wcm_persona3_question_feasibility_summary.csv"
)

# ---------------------------------------------------------------------
# 1. Load validated Step 06 matrix
# ---------------------------------------------------------------------

matrix = pd.read_csv(
    input_path,
    dtype=str,
    encoding="utf-8-sig",
)

print("\n[1] INPUT MATRIX")

print(f"Rows:    {len(matrix)}")
print(f"Columns: {len(matrix.columns)}")

assert len(matrix) == 18
assert set(matrix["question_id"]) == {"Q1", "Q2", "Q3"}

print("Step 06 matrix structure: PASS")

# ---------------------------------------------------------------------
# 2. Apply the Step 05 overall classification rule
# ---------------------------------------------------------------------

def derive_overall_classification(group):

    core = group[
        group["requirement_role"].eq("CORE")
    ]

    classifications = set(
        core["wcm_classification"]
    )

    if len(core) > 0 and classifications == {"AVAILABLE"}:
        return "AVAILABLE"

    if any(
        value in {"AVAILABLE", "PARTIAL"}
        for value in classifications
    ):
        return "PARTIAL"

    return "MISSING"


derived = {}

for question_id, group in matrix.groupby("question_id"):

    overall = derive_overall_classification(group)
    derived[question_id] = overall

print("\n[2] DERIVED OVERALL CLASSIFICATIONS")

for question_id in ["Q1", "Q2", "Q3"]:
    print(f"{question_id}: {derived[question_id]}")

expected = {
    "Q1": "PARTIAL",
    "Q2": "MISSING",
    "Q3": "PARTIAL",
}

assert derived == expected

print("Expected Step 05 classifications reproduced: PASS")

# ---------------------------------------------------------------------
# 3. Create question-level summary
# ---------------------------------------------------------------------

summary_rows = [
    {
        "question_id": "Q1",
        "overall_wcm_feasibility": derived["Q1"],
        "wcm_role": (
            "Limited CME-side sector and economic-significance context"
        ),
        "direct_wcm_support": (
            "Broad economic activity for ranked organisations; "
            "organisation identity; turnover; turnover/GDP-per-capita "
            "ratio; country-level Australian identification"
        ),
        "critical_wcm_gaps": (
            "Australian state/territory; occupation shortages; "
            "projected employment growth; representative Australian "
            "CME counts by sector"
        ),
        "external_data_priority": (
            "Australian CME sector/state distribution; occupation "
            "shortage data; occupation-to-sector linkage; employment "
            "projections; comprehensive Australian CME economic data"
        ),
        "can_wcm_answer_question_alone": "NO",
    },
    {
        "question_id": "Q2",
        "overall_wcm_feasibility": derived["Q2"],
        "wcm_role": (
            "Contextual CME economic-activity information only"
        ),
        "direct_wcm_support": (
            "Broad economic activity/sector context for ranked "
            "organisations"
        ),
        "critical_wcm_gaps": (
            "Occupation identity; occupation shortage/risk; cross-sector "
            "occupation linkage; training gap; suitability gap; "
            "employee-retention gap"
        ),
        "external_data_priority": (
            "Occupation codes/names; occupation-to-sector linkage; "
            "shortage status/severity; training, suitability and "
            "retention shortage-driver evidence"
        ),
        "can_wcm_answer_question_alone": "NO",
    },
    {
        "question_id": "Q3",
        "overall_wcm_feasibility": derived["Q3"],
        "wcm_role": (
            "Limited organisation, geography and sector context"
        ),
        "direct_wcm_support": (
            "Organisation identity; country and world region; broad "
            "economic activity"
        ),
        "critical_wcm_gaps": (
            "Shortage severity; Australian state/territory geography; "
            "projected workforce demand; representative count of "
            "potentially affected Australian organisations"
        ),
        "external_data_priority": (
            "Shortage severity; Australian subnational geography; "
            "workforce projections; Australian CME organisation "
            "coverage; workforce-pressure-to-CME linkage"
        ),
        "can_wcm_answer_question_alone": "NO",
    },
]

summary = pd.DataFrame(summary_rows)

# ---------------------------------------------------------------------
# 4. Pre-write QA
# ---------------------------------------------------------------------

print("\n[3] PRE-WRITE QA")

assert summary.shape == (3, 7)
assert summary["question_id"].tolist() == ["Q1", "Q2", "Q3"]

assert (
    summary["overall_wcm_feasibility"].tolist()
    == ["PARTIAL", "MISSING", "PARTIAL"]
)

assert set(
    summary["can_wcm_answer_question_alone"]
) == {"NO"}

assert summary.isna().sum().sum() == 0

print("3 questions present: PASS")
print("Overall classifications: PASS")
print("WCM-alone answerability = NO for all questions: PASS")
print("Missing cells: PASS")

# ---------------------------------------------------------------------
# 5. Protect corrected Q3 definition
# ---------------------------------------------------------------------

print("\n[4] Q3 DEFINITION PROTECTION")

q3 = summary[
    summary["question_id"].eq("Q3")
].iloc[0]

q3_combined_text = " ".join(
    str(q3[column])
    for column in summary.columns
)

assert "economic-significance" not in q3_combined_text.lower()
assert "economic significance" not in q3_combined_text.lower()

print("Economic significance incorrectly inserted into Q3: NO — PASS")

# ---------------------------------------------------------------------
# 6. Write output
# ---------------------------------------------------------------------

summary.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig",
)

print("\n[5] FILE WRITTEN")
print(output_path)

# ---------------------------------------------------------------------
# 7. Reload QA
# ---------------------------------------------------------------------

reloaded = pd.read_csv(
    output_path,
    dtype=str,
    encoding="utf-8-sig",
)

print("\n[6] RELOAD QA")

assert reloaded.shape == summary.shape
assert reloaded.equals(summary.astype(str))

print(f"Reloaded shape: {reloaded.shape}")
print("Shape preserved: PASS")
print("Content preserved: PASS")

# ---------------------------------------------------------------------
# 8. Display final handoff summary
# ---------------------------------------------------------------------

print("\n[7] FINAL QUESTION-LEVEL HANDOFF")

display_columns = [
    "question_id",
    "overall_wcm_feasibility",
    "wcm_role",
    "can_wcm_answer_question_alone",
]

print(
    reloaded[display_columns]
    .to_string(index=False)
)

print("\n" + "=" * 104)
print("STEP 07 QUESTION-LEVEL FEASIBILITY SUMMARY COMPLETE")
print("=" * 104)

print("\nOutputs now available:")
print(
    "- feasibility_results/"
    "wcm_persona3_requirement_feasibility.csv"
)
print(
    "- feasibility_results/"
    "wcm_persona3_question_feasibility_summary.csv"
)

print("\nData protection:")
print("- Raw WCM datasets were not modified.")
print("- Cleaned WCM datasets were not modified.")
print("- Step 07 was derived from the validated Step 06 matrix.")
print("- No external data was inserted.")
