from pathlib import Path

print("=" * 108)
print("WCM PHASE 5 - STEP 10")
print("FINAL PHASE 5 PROCESS LOG VALIDATION")
print("=" * 108)

log_path = Path("persona3/WCM/logs/PROCESS_LOG.md")

if not log_path.exists():
    raise FileNotFoundError(
        f"Master process log not found: {log_path}"
    )

text = log_path.read_text(encoding="utf-8")

phase_marker = "# Phase 5 — Persona 3 Feasibility Assessment"

print("\n[1] MASTER LOG STRUCTURE")

print(f"Log path: {log_path}")
print(f"Total characters: {len(text):,}")
print(f"Phase 5 marker count: {text.count(phase_marker)}")

assert text.count(phase_marker) == 1

print("Single Phase 5 section: PASS")

# ---------------------------------------------------------------------
# Isolate Phase 5 only
# ---------------------------------------------------------------------

phase5 = text.split(phase_marker, 1)[1]

print(f"Phase 5 section characters: {len(phase5):,}")

# ---------------------------------------------------------------------
# 2. Required major sections
# ---------------------------------------------------------------------

print("\n[2] MAJOR SECTION VALIDATION")

required_sections = [
    "## Purpose",
    "## Inputs",
    "## Scripts Used",
    "## Step 01 — Inventory Persona 3 Data Requirements",
    "## Step 02 — Q1 Feasibility Assessment",
    "## Step 03 — Q2 Feasibility Assessment",
    "## Step 04 — Q3 Feasibility Assessment",
    "## Step 05 — Consistent Overall Feasibility Rules",
    "## Step 06 — Requirement-Level Feasibility Matrix",
    "## Step 07 — Question-Level Feasibility Summary",
    "## Step 08 — Final Feasibility Output QA",
    "## Key Results",
    "## Problems Found and Methodological Issues",
    "## Decisions Made",
    "## Outputs",
    "## Remaining Limitations and External Data Handoff",
    "## Phase 5 Conclusion",
]

missing_sections = [
    section
    for section in required_sections
    if section not in phase5
]

print(f"Required sections: {len(required_sections)}")
print(f"Missing sections:  {len(missing_sections)}")

if missing_sections:
    for section in missing_sections:
        print(f"MISSING: {section}")

assert not missing_sections

print("Major Phase 5 sections: PASS")

# ---------------------------------------------------------------------
# 3. Scripts 01-09 recorded
# ---------------------------------------------------------------------

print("\n[3] SCRIPT TRACEABILITY")

missing_scripts = []

for step in range(1, 10):
    token = f"phase5_{step:02d}_"
    found = token in phase5

    print(
        f"Step {step:02d} script recorded: "
        f"{'PASS' if found else 'FAIL'}"
    )

    if not found:
        missing_scripts.append(token)

assert not missing_scripts

print("Phase 5 script traceability: PASS")

# ---------------------------------------------------------------------
# 4. Authoritative Persona 3 questions
# ---------------------------------------------------------------------

print("\n[4] AUTHORITATIVE QUESTION VALIDATION")

q1 = (
    "Which Australian CME sectors and states face the greatest "
    "combined workforce pressure, considering occupation shortages, "
    "projected employment growth and the number and economic "
    "significance of CMEs operating in each sector?"
)

q2 = (
    "Which occupations create the most widespread workforce risk "
    "across multiple CME sectors, and are these shortages primarily "
    "associated with training, suitability or employee-retention gaps?"
)

q3 = (
    "Where should BCCM prioritise cross-CME workforce initiatives, "
    "based on shortage severity, geographic overlap, projected demand "
    "and the number of potentially affected organisations?"
)

assert q1 in phase5
assert q2 in phase5
assert q3 in phase5

print("Q1 authoritative wording: PASS")
print("Q2 authoritative wording: PASS")
print("Q3 authoritative wording: PASS")

# ---------------------------------------------------------------------
# 5. Final question-level classifications
# ---------------------------------------------------------------------

print("\n[5] FINAL CLASSIFICATION VALIDATION")

classification_checks = {
    "Q1 PARTIAL": (
        "| Q1 | 6 | 2 | PARTIAL |" in phase5
        and "- **Q1 — PARTIAL**" in phase5
    ),
    "Q2 MISSING": (
        "| Q2 | 6 | 0 | MISSING |" in phase5
        and "- **Q2 — MISSING**" in phase5
    ),
    "Q3 PARTIAL": (
        "| Q3 | 4 | 1 | PARTIAL |" in phase5
        and "- **Q3 — PARTIAL**" in phase5
    ),
}

for label, passed in classification_checks.items():
    print(f"{label}: {'PASS' if passed else 'FAIL'}")
    assert passed

print("Final WCM-only classifications: PASS")

# ---------------------------------------------------------------------
# 6. Q2 methodology refinement
# ---------------------------------------------------------------------

print("\n[6] Q2 METHODOLOGY REFINEMENT")

q2_checks = [
    "initially described the overall Q2 contribution provisionally as `PARTIAL`",
    "CORE analytical requirements",
    "CONTEXT-only information",
    "all six core requirements were `MISSING`",
    "final Q2 classification was revised to:",
    "**MISSING**",
    "methodology refinement rather than a change to the underlying WCM data",
]

for phrase in q2_checks:
    found = phrase in phase5
    print(
        f"{phrase[:65]}: "
        f"{'PASS' if found else 'FAIL'}"
    )
    assert found

print("Q2 provisional PARTIAL -> final MISSING trail: PASS")

# ---------------------------------------------------------------------
# 7. Q3 definition protection
# ---------------------------------------------------------------------

print("\n[7] Q3 DEFINITION PROTECTION")

q3_checks = [
    "Economic significance was treated as a Q1 requirement.",
    "It was not treated as a Q3 requirement.",
    "Economic significance was explicitly excluded from the Q3 requirement set.",
]

for phrase in q3_checks:
    found = phrase in phase5
    print(
        f"{phrase}: "
        f"{'PASS' if found else 'FAIL'}"
    )
    assert found

print("Correct Q3 requirement framing: PASS")

# ---------------------------------------------------------------------
# 8. Important interpretation protections
# ---------------------------------------------------------------------

print("\n[8] INTERPRETATION PROTECTION")

protection_checks = {
    "Top 300 counts not Australian population counts":
        "global Top 300 ranking cannot be used as the population count" in phase5,

    "Employee counts not retention evidence":
        "They do not provide retention, attrition, employee turnover or shortage-driver evidence." in phase5,

    "Country geography insufficient":
        "it cannot establish Australian state/territory overlap" in phase5,

    "No unsupported external assumptions":
        "must be validated separately" in phase5,
}

for label, passed in protection_checks.items():
    print(f"{label}: {'PASS' if passed else 'FAIL'}")
    assert passed

print("Interpretation protections: PASS")

# ---------------------------------------------------------------------
# 9. Output traceability
# ---------------------------------------------------------------------

print("\n[9] OUTPUT TRACEABILITY")

outputs = [
    "feasibility_results/wcm_persona3_requirement_feasibility.csv",
    "feasibility_results/wcm_persona3_question_feasibility_summary.csv",
]

for output in outputs:
    found = output in phase5
    print(f"{output}: {'PASS' if found else 'FAIL'}")
    assert found

print("Phase 5 outputs documented: PASS")

# ---------------------------------------------------------------------
# 10. Step 08 final QA evidence
# ---------------------------------------------------------------------

print("\n[10] STEP 08 QA DOCUMENTATION")

qa_checks = [
    "## Step 08 — Final Feasibility Output QA",
    "Final Phase 5 feasibility-output QA result:",
    "**PASS**",
    "WCM-alone answerability was `NO` for all three questions",
    "recalculated classifications exactly matched the question summary",
]

for phrase in qa_checks:
    found = phrase in phase5
    print(
        f"{phrase}: "
        f"{'PASS' if found else 'FAIL'}"
    )
    assert found

print("Step 08 QA documentation: PASS")

# ---------------------------------------------------------------------
# 11. External-data handoff
# ---------------------------------------------------------------------

print("\n[11] EXTERNAL-DATA HANDOFF")

handoff_checks = [
    "Australian CME population and sector distribution",
    "Australian CME state/territory distribution",
    "Australian occupation names/codes",
    "occupation-to-industry or occupation-to-sector linkage",
    "current occupation shortage status and/or severity",
    "projected employment growth or workforce demand",
    "training-related shortage drivers",
    "suitability-related shortage drivers",
    "employee-retention-related shortage drivers",
]

missing_handoff = [
    item
    for item in handoff_checks
    if item not in phase5
]

print(f"Required handoff topics: {len(handoff_checks)}")
print(f"Missing handoff topics:  {len(missing_handoff)}")

if missing_handoff:
    for item in missing_handoff:
        print(f"MISSING: {item}")

assert not missing_handoff

print("External-data handoff documentation: PASS")

# ---------------------------------------------------------------------
# 12. Confirm Phase 1-4 still exist
# ---------------------------------------------------------------------

print("\n[12] MASTER LOG CONTINUITY")

earlier_phases = [
    "Phase 1",
    "Phase 2",
    "Phase 3",
    "Phase 4",
]

for phase in earlier_phases:
    found = phase in text
    print(f"{phase} present: {'PASS' if found else 'FAIL'}")
    assert found

print("Earlier phase history retained: PASS")

# ---------------------------------------------------------------------
# Final
# ---------------------------------------------------------------------

print("\n" + "=" * 108)
print("STEP 10 PHASE 5 PROCESS LOG VALIDATION: PASS")
print("=" * 108)

print("\nConfirmed:")
print("- One Phase 5 section exists.")
print("- Steps 01-08 are documented.")
print("- Step 09 script is traceable.")
print("- Q1 = PARTIAL.")
print("- Q2 = MISSING.")
print("- Q3 = PARTIAL.")
print("- Q2 methodology refinement is documented.")
print("- Correct Q3 definition is protected.")
print("- Phase 5 outputs and external-data gaps are documented.")
print("- Phase 1-4 history remains in the master log.")

print("\nRead-only validation:")
print("- PROCESS_LOG.md was not modified.")
print("- Raw datasets were not modified.")
print("- Cleaned datasets were not modified.")
print("- Feasibility outputs were not modified.")
