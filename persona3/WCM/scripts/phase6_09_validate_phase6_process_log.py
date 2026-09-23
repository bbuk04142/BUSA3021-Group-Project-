from pathlib import Path

print("=" * 108)
print("WCM PHASE 6 - STEP 09")
print("INDEPENDENT PHASE 6 PROCESS LOG VALIDATION")
print("=" * 108)

log_path = Path(
    "persona3/WCM/logs/PROCESS_LOG.md"
)

assert log_path.exists()

text = log_path.read_text(encoding="utf-8")

phase6_marker = "# PHASE 6 — TEAM ANALYSIS HANDOFF PACKAGE"

print("\n[1] LOG FILE")
print(f"Path: {log_path}")
print(f"Total characters: {len(text):,}")
print(f"Phase 6 marker count: {text.count(phase6_marker)}")

assert text.count(phase6_marker) == 1

phase6 = text.split(phase6_marker, 1)[1]

assert len(phase6.strip()) > 0

print(f"Phase 6 section characters: {len(phase6):,}")
print("Single Phase 6 section: PASS")

# ------------------------------------------------------------------
# Section structure
# ------------------------------------------------------------------

print("\n[2] REQUIRED PHASE 6 SECTIONS")

required_sections = [
    "## Purpose",
    "## Step 01 — Validate Master Join Design",
    "## Step 02 — Validate Master Column Design",
    "## Step 03 — Validate Organisation Display-Name Rule",
    "## Step 04 — Create Persona 3 Analysis Master",
    "## Step 05 — Independent Analysis Master QA",
    "## Step 06 — Create Team Analysis Handoff Guide",
    "## Step 07 — Final Analysis Package Cross-Validation",
    "## Step 07A — Diagnose Handoff Safeguard Text",
    "## Step 07 — Corrected Validator and Final Rerun",
    "## Phase 6 Decisions",
    "## Phase 6 Outputs",
    "## Remaining Limitations",
    "## Next Analytical Stage",
]

for section in required_sections:
    present = section in phase6
    print(f"{section}: {'PASS' if present else 'FAIL'}")
    assert present

print("Required Phase 6 structure: PASS")

# ------------------------------------------------------------------
# Script traceability
# ------------------------------------------------------------------

print("\n[3] SCRIPT TRACEABILITY")

required_scripts = [
    "phase6_01_validate_master_join_design.py",
    "phase6_02_validate_master_column_design.py",
    "phase6_03_validate_organisation_display_name_rule.py",
    "phase6_04_create_analysis_master.py",
    "phase6_05_validate_analysis_master.py",
    "phase6_06_create_team_analysis_handoff_guide.py",
    "phase6_07_validate_analysis_package.py",
    "phase6_07a_diagnose_handoff_safeguard_text.py",
]

for script in required_scripts:
    present = script in phase6
    print(f"{script}: {'PASS' if present else 'FAIL'}")
    assert present

print("Phase 6 script traceability: PASS")

# ------------------------------------------------------------------
# Master design facts
# ------------------------------------------------------------------

print("\n[4] MASTER DESIGN FACTS")

required_master_facts = [
    "matched in both rankings: 261",
    "turnover-only: 39",
    "GDP-only: 39",
    "union: 339",
    "one row per source-supported organisation appearing in either WCM ranking dataset",
    "339 rows",
    "27 columns",
    "`BOTH`: 261",
    "`TURNOVER_ONLY`: 39",
    "`GDP_ONLY`: 39",
    "300 turnover-ranking records",
    "300 GDP-ranking records",
]

for fact in required_master_facts:
    present = fact in phase6
    print(f"{fact}: {'PASS' if present else 'FAIL'}")
    assert present

print("Master design facts: PASS")

# ------------------------------------------------------------------
# Master QA evidence
# ------------------------------------------------------------------

print("\n[5] MASTER QA EVIDENCE")

qa_items = [
    "MASTER DATASET QA: PASS",
    "COMPLETE: 154",
    "MISSING: 146",
    "`VALID_STANDARDISED_DATE`: 150",
    "`REPORTING_PERIOD_RETAINED_RAW`: 3",
    "`INVALID_SOURCE_DATE_RETAINED_RAW`: 1",
    "`31/9/2023`",
    "Co-operative Bulk Handling (CBH Group)",
    "Hospital Contribution Fund (HCF)",
    "Capricorn Society",
]

for item in qa_items:
    present = item in phase6
    print(f"{item}: {'PASS' if present else 'FAIL'}")
    assert present

print("Master QA evidence: PASS")

# ------------------------------------------------------------------
# Persona 3 feasibility
# ------------------------------------------------------------------

print("\n[6] PERSONA 3 FEASIBILITY")

feasibility_items = [
    "Q1: PARTIAL",
    "Q2: MISSING",
    "Q3: PARTIAL",
]

for item in feasibility_items:
    present = item in phase6
    print(f"{item}: {'PASS' if present else 'FAIL'}")
    assert present

print("Final WCM-only feasibility: PASS")

# ------------------------------------------------------------------
# Failed validation audit trail
# ------------------------------------------------------------------

print("\n[7] FAILED-VALIDATION AUDIT TRAIL")

failure_items = [
    "Initial Step 07 Validation Failure",
    "Markdown bold markers",
    "validator-design issue",
    "Step 07A",
    "U+201C",
    "U+201D",
    'handoff.replace("**", "")',
    "WCM ANALYSIS PACKAGE QA: PASS",
]

for item in failure_items:
    present = item in phase6
    print(f"{item}: {'PASS' if present else 'FAIL'}")
    assert present

print("Failed-validation audit trail: PASS")

# ------------------------------------------------------------------
# Output traceability
# ------------------------------------------------------------------

print("\n[8] OUTPUT TRACEABILITY")

outputs = [
    "analysis_package/data/wcm_persona3_analysis_master.csv",
    "analysis_package/WCM_Team_Analysis_Handoff_Log.md",
]

for output in outputs:
    present = output in phase6
    print(f"{output}: {'PASS' if present else 'FAIL'}")
    assert present

print("Phase 6 output traceability: PASS")

# ------------------------------------------------------------------
# Limitations
# ------------------------------------------------------------------

print("\n[9] REMAINING LIMITATIONS")

limitations = [
    "Australian state or territory location",
    "occupation identity or occupation codes",
    "occupation shortage status or severity",
    "projected workforce demand",
    "training-gap shortage drivers",
    "suitability-gap shortage drivers",
    "employee-retention shortage drivers",
    "complete Australian CME population",
    "Turnover is not fully comparable across all sectors",
    "Employee measures mix Headcount and FTE",
]

for limitation in limitations:
    present = limitation in phase6
    print(f"{limitation}: {'PASS' if present else 'FAIL'}")
    assert present

print("Remaining limitations documented: PASS")

# ------------------------------------------------------------------
# Next-stage guidance
# ------------------------------------------------------------------

print("\n[10] NEXT-STAGE GUIDANCE")

next_stage_items = [
    "NME master + WCM master coverage review",
    "Persona 3 combined data-gap matrix",
    "exact external workforce dataset requirements",
    "external data collection",
    "cross-source integration",
    "Q1/Q2/Q3 analysis",
]

for item in next_stage_items:
    present = item in phase6
    print(f"{item}: {'PASS' if present else 'FAIL'}")
    assert present

print("Next-stage guidance: PASS")

# ------------------------------------------------------------------
# Prior-phase continuity
# ------------------------------------------------------------------

print("\n[11] PRIOR-PHASE CONTINUITY")

# Validate prior-phase continuity case-insensitively because
# historical phase headings use mixed capitalisation.
text_lower = text.lower()

prior_markers = [
    "phase 1",
    "phase 2",
    "phase 3",
    "phase 4",
    "phase 5",
]

for marker in prior_markers:
    present = marker in text_lower
    print(f"{marker.title()}: {'PASS' if present else 'FAIL'}")
    assert present

print("Phase 1-5 continuity: PASS")

# ------------------------------------------------------------------
# Final result
# ------------------------------------------------------------------

print("\n[12] FINAL LOG VALIDATION RESULT")
print("PHASE 6 PROCESS LOG VALIDATION: PASS")

print("\nValidated:")
print("- exactly one Phase 6 section")
print("- complete Step 01-07/07A traceability")
print("- master design and QA facts")
print("- Persona 3 feasibility conclusions")
print("- initial Step 07 failure and diagnosis")
print("- final package QA result")
print("- output traceability")
print("- remaining limitations")
print("- next-stage NME/WCM integration guidance")
print("- Phase 1-5 continuity")

print("\n" + "=" * 108)
print("PHASE 6 STEP 09 PROCESS LOG VALIDATION COMPLETE")
print("=" * 108)

print("\nRead-only:")
print("- PROCESS_LOG.md was not modified.")
print("- Analysis package was not modified.")
print("- Cleaned datasets were not modified.")

