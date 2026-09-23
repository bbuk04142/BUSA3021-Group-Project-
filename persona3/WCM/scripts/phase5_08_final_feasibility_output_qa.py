from pathlib import Path
import pandas as pd

print("=" * 108)
print("WCM PHASE 5 - STEP 08")
print("FINAL PERSONA 3 FEASIBILITY OUTPUT QA")
print("=" * 108)

base_dir = Path("persona3/WCM/feasibility_results")

matrix_path = (
    base_dir / "wcm_persona3_requirement_feasibility.csv"
)

summary_path = (
    base_dir / "wcm_persona3_question_feasibility_summary.csv"
)

# ---------------------------------------------------------------------
# 1. File existence
# ---------------------------------------------------------------------

print("\n[1] OUTPUT FILE EXISTENCE")

print(f"Requirement matrix exists: {matrix_path.exists()}")
print(f"Question summary exists:   {summary_path.exists()}")

assert matrix_path.exists()
assert summary_path.exists()

print("Output files present: PASS")

# ---------------------------------------------------------------------
# 2. Load outputs
# ---------------------------------------------------------------------

matrix = pd.read_csv(
    matrix_path,
    dtype=str,
    encoding="utf-8-sig",
)

summary = pd.read_csv(
    summary_path,
    dtype=str,
    encoding="utf-8-sig",
)

print("\n[2] STRUCTURE QA")

print(f"Requirement matrix shape: {matrix.shape}")
print(f"Question summary shape:   {summary.shape}")

assert matrix.shape == (18, 7)
assert summary.shape == (3, 7)

assert set(matrix["question_id"]) == {"Q1", "Q2", "Q3"}
assert set(summary["question_id"]) == {"Q1", "Q2", "Q3"}

print("Expected shapes: PASS")
print("Q1/Q2/Q3 coverage: PASS")

# ---------------------------------------------------------------------
# 3. Requirement role and classification domains
# ---------------------------------------------------------------------

print("\n[3] DOMAIN QA")

allowed_roles = {
    "CORE",
    "CONTEXT",
}

allowed_classifications = {
    "AVAILABLE",
    "PARTIAL",
    "MISSING",
    "NOT COMPARABLE",
    "DEFINITION MISMATCH",
}

assert set(
    matrix["requirement_role"]
).issubset(allowed_roles)

assert set(
    matrix["wcm_classification"]
).issubset(allowed_classifications)

print("Requirement roles: PASS")
print("Classification domain: PASS")

# ---------------------------------------------------------------------
# 4. Missing-value QA
# ---------------------------------------------------------------------

print("\n[4] MISSING-VALUE QA")

matrix_missing = int(matrix.isna().sum().sum())
summary_missing = int(summary.isna().sum().sum())

print(f"Requirement matrix missing cells: {matrix_missing}")
print(f"Question summary missing cells:   {summary_missing}")

assert matrix_missing == 0
assert summary_missing == 0

print("Missing-value QA: PASS")

# ---------------------------------------------------------------------
# 5. Recalculate overall classifications from requirement matrix
# ---------------------------------------------------------------------

print("\n[5] RECALCULATE OVERALL FEASIBILITY")

def derive_overall(group):

    core = group[
        group["requirement_role"].eq("CORE")
    ]

    classifications = list(
        core["wcm_classification"]
    )

    if (
        len(classifications) > 0
        and all(
            value == "AVAILABLE"
            for value in classifications
        )
    ):
        return "AVAILABLE"

    if any(
        value in {"AVAILABLE", "PARTIAL"}
        for value in classifications
    ):
        return "PARTIAL"

    return "MISSING"


recalculated = {}

for question_id in ["Q1", "Q2", "Q3"]:

    group = matrix[
        matrix["question_id"].eq(question_id)
    ]

    recalculated[question_id] = derive_overall(group)

    print(
        f"{question_id}: "
        f"{recalculated[question_id]}"
    )

expected = {
    "Q1": "PARTIAL",
    "Q2": "MISSING",
    "Q3": "PARTIAL",
}

assert recalculated == expected

print("Expected overall classifications reproduced: PASS")

# ---------------------------------------------------------------------
# 6. Compare recalculated results with summary file
# ---------------------------------------------------------------------

print("\n[6] MATRIX-TO-SUMMARY CONSISTENCY")

summary_lookup = dict(
    zip(
        summary["question_id"],
        summary["overall_wcm_feasibility"],
    )
)

for question_id in ["Q1", "Q2", "Q3"]:

    matrix_result = recalculated[question_id]
    summary_result = summary_lookup[question_id]

    print(
        f"{question_id}: "
        f"matrix={matrix_result}, "
        f"summary={summary_result}"
    )

    assert matrix_result == summary_result

print("Matrix-to-summary classifications: PASS")

# ---------------------------------------------------------------------
# 7. WCM-alone answerability
# ---------------------------------------------------------------------

print("\n[7] WCM-ALONE ANSWERABILITY")

answerability = dict(
    zip(
        summary["question_id"],
        summary["can_wcm_answer_question_alone"],
    )
)

for question_id in ["Q1", "Q2", "Q3"]:

    print(
        f"{question_id}: "
        f"{answerability[question_id]}"
    )

    assert answerability[question_id] == "NO"

print("All questions correctly marked WCM-alone = NO: PASS")

# ---------------------------------------------------------------------
# 8. Q2 context-only PARTIAL protection
# ---------------------------------------------------------------------

print("\n[8] Q2 CONTEXT-ONLY PARTIAL CHECK")

q2 = matrix[
    matrix["question_id"].eq("Q2")
]

q2_partial = q2[
    q2["wcm_classification"].eq("PARTIAL")
]

print(f"Q2 PARTIAL requirements: {len(q2_partial)}")

assert len(q2_partial) == 1

q2_partial_row = q2_partial.iloc[0]

print(
    "Requirement: "
    f"{q2_partial_row['requirement']}"
)

print(
    "Role: "
    f"{q2_partial_row['requirement_role']}"
)

assert (
    q2_partial_row["requirement"]
    == "CME sector / economic activity"
)

assert (
    q2_partial_row["requirement_role"]
    == "CONTEXT"
)

assert recalculated["Q2"] == "MISSING"

print(
    "Q2 PARTIAL evidence is CONTEXT only "
    "and does not raise overall feasibility: PASS"
)

# ---------------------------------------------------------------------
# 9. Corrected Q3 definition protection
# ---------------------------------------------------------------------

print("\n[9] Q3 DEFINITION PROTECTION")

q3_matrix = matrix[
    matrix["question_id"].eq("Q3")
]

q3_summary = summary[
    summary["question_id"].eq("Q3")
]

q3_text = " ".join(
    q3_matrix.astype(str).values.flatten().tolist()
    + q3_summary.astype(str).values.flatten().tolist()
).lower()

assert "economic significance" not in q3_text
assert "economic-significance" not in q3_text

print(
    "Economic significance incorrectly treated "
    "as a Q3 requirement: NO — PASS"
)

required_q3 = {
    "Shortage severity",
    "Geographic overlap",
    "Projected workforce demand",
    "Number of potentially affected organisations",
    "Cross-CME sector context",
}

assert set(q3_matrix["requirement"]) == required_q3

print("Authoritative Q3 requirement set: PASS")

# ---------------------------------------------------------------------
# 10. Employee-retention interpretation protection
# ---------------------------------------------------------------------

print("\n[10] EMPLOYEE-RETENTION PROTECTION")

retention = matrix[
    matrix["requirement"].eq("Employee-retention gap")
]

assert len(retention) == 1

retention_row = retention.iloc[0]

assert retention_row["wcm_classification"] == "MISSING"

evidence_text = (
    str(retention_row["wcm_evidence"])
    + " "
    + str(retention_row["limitation"])
).lower()

assert "employee-count" in evidence_text
assert "cannot be interpreted" in evidence_text

print(
    "Employee count not treated as retention evidence: PASS"
)

# ---------------------------------------------------------------------
# 11. External-data handoff completeness
# ---------------------------------------------------------------------

print("\n[11] EXTERNAL-DATA HANDOFF QA")

assert (
    matrix["external_data_needed"]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
)

assert (
    summary["external_data_priority"]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
)

print("Requirement-level external data needs complete: PASS")
print("Question-level external priorities complete: PASS")

# ---------------------------------------------------------------------
# 12. Final classification counts
# ---------------------------------------------------------------------

print("\n[12] FINAL REQUIREMENT CLASSIFICATION COUNTS")

counts = (
    matrix
    .groupby(
        ["question_id", "wcm_classification"]
    )
    .size()
    .reset_index(name="count")
)

print(counts.to_string(index=False))

# ---------------------------------------------------------------------
# Final result
# ---------------------------------------------------------------------

print("\n" + "=" * 108)
print("PHASE 5 FEASIBILITY OUTPUT QA: PASS")
print("=" * 108)

print("\nVerified final WCM-only question classifications:")
print("- Q1 = PARTIAL")
print("- Q2 = MISSING")
print("- Q3 = PARTIAL")

print("\nVerified scope:")
print("- WCM alone cannot answer Q1, Q2 or Q3.")
print("- WCM remains useful as limited CME-side/contextual evidence.")
print("- Missing requirements must be supplied by NME and/or external workforce datasets.")
print("- No raw or cleaned WCM dataset was modified by this QA.")
