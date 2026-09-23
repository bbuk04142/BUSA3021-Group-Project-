from pathlib import Path
import pandas as pd

print("=" * 108)
print("WCM PHASE 6 - STEP 07")
print("FINAL ANALYSIS PACKAGE CROSS-VALIDATION")
print("=" * 108)

package_dir = Path("persona3/WCM/analysis_package")

master_path = (
    package_dir
    / "data"
    / "wcm_persona3_analysis_master.csv"
)

handoff_path = (
    package_dir
    / "WCM_Team_Analysis_Handoff_Log.md"
)

# ------------------------------------------------------------------
# 1. Required package files
# ------------------------------------------------------------------

print("\n[1] REQUIRED PACKAGE FILES")

required_files = [
    master_path,
    handoff_path,
]

for path in required_files:
    print(f"{path}: {'FOUND' if path.exists() else 'MISSING'}")
    assert path.exists()

print("Required package files: PASS")

# ------------------------------------------------------------------
# 2. Read package
# ------------------------------------------------------------------

print("\n[2] READ PACKAGE")

master = pd.read_csv(master_path)
handoff = handoff_path.read_text(encoding="utf-8")

print(f"Master:  {master.shape[0]} rows x {master.shape[1]} columns")
print(f"Handoff: {len(handoff):,} characters")

assert master.shape == (339, 27)
assert len(handoff) > 0

print("Package readable: PASS")

# ------------------------------------------------------------------
# 3. Master core integrity
# ------------------------------------------------------------------

print("\n[3] MASTER CORE INTEGRITY")

assert master["organisation_match_key"].notna().all()
assert master["organisation_match_key"].is_unique

membership = (
    master["ranking_membership"]
    .value_counts()
    .to_dict()
)

assert membership == {
    "BOTH": 261,
    "TURNOVER_ONLY": 39,
    "GDP_ONLY": 39,
}

assert master["turnover_rank_2023"].notna().sum() == 300
assert master["gdp_rank_2023"].notna().sum() == 300

print("339 unique organisation rows: PASS")
print("261 / 39 / 39 membership:     PASS")
print("Turnover coverage = 300:      PASS")
print("GDP coverage = 300:           PASS")

# ------------------------------------------------------------------
# 4. Handoff vs actual master counts
# ------------------------------------------------------------------

print("\n[4] HANDOFF / MASTER COUNT CONSISTENCY")

required_count_statements = [
    "339 unique organisations",
    "**261** organisations appearing in both rankings",
    "**39** organisations appearing only in the turnover ranking",
    "**39** organisations appearing only in the turnover/GDP-per-capita ranking",
    "154",
    "146",
]

for statement in required_count_statements:
    present = statement in handoff
    print(f"{statement}: {'PASS' if present else 'FAIL'}")
    assert present

employee_counts = (
    master.loc[
        master["turnover_rank_2023"].notna(),
        "employee_data_availability_flag"
    ]
    .value_counts()
    .to_dict()
)

assert employee_counts == {
    "COMPLETE": 154,
    "MISSING": 146,
}

print("Employee counts match documented handoff: PASS")

# ------------------------------------------------------------------
# 5. Australian records vs handoff
# ------------------------------------------------------------------

print("\n[5] AUSTRALIAN COVERAGE CONSISTENCY")

australia = master[
    master["country_standardised"].eq("Australia")
].copy()

expected_australia = {
    "Co-operative Bulk Handling (CBH Group)",
    "Hospital Contribution Fund (HCF)",
    "Capricorn Society",
}

assert len(australia) == 3
assert set(australia["organisation_name"]) == expected_australia

for organisation in sorted(expected_australia):
    present = organisation in handoff
    print(f"{organisation}: {'PASS' if present else 'FAIL'}")
    assert present

print("Australian master/handoff consistency: PASS")

# ------------------------------------------------------------------
# 6. Structural missingness
# ------------------------------------------------------------------

print("\n[6] STRUCTURAL MISSINGNESS")

turnover_only = master["ranking_membership"].eq("TURNOVER_ONLY")
gdp_only = master["ranking_membership"].eq("GDP_ONLY")

assert master.loc[
    turnover_only,
    "gdp_rank_2023"
].isna().all()

assert master.loc[
    turnover_only,
    "turnover_gdp_per_capita_2023"
].isna().all()

assert master.loc[
    gdp_only,
    "turnover_rank_2023"
].isna().all()

assert master.loc[
    gdp_only,
    "turnover_2023_usd_bn"
].isna().all()

assert "Structural blanks" in handoff
assert "not automatically be treated as data-quality errors or imputed" in handoff

print("Structural missingness in master: PASS")
print("Structural missingness documented: PASS")

# ------------------------------------------------------------------
# 7. Persona 3 feasibility consistency
# ------------------------------------------------------------------

print("\n[7] PERSONA 3 FEASIBILITY CONSISTENCY")

q1 = """Which Australian CME sectors and states face the greatest combined workforce pressure, considering occupation shortages, projected employment growth and the number and economic significance of CMEs operating in each sector?"""

q2 = """Which occupations create the most widespread workforce risk across multiple CME sectors, and are these shortages primarily associated with training, suitability or employee-retention gaps?"""

q3 = """Where should BCCM prioritise cross-CME workforce initiatives, based on shortage severity, geographic overlap, projected demand and the number of potentially affected organisations?"""

assert q1 in handoff
assert q2 in handoff
assert q3 in handoff

q1_section = handoff.split("### Q1", 1)[1].split("### Q2", 1)[0]
q2_section = handoff.split("### Q2", 1)[1].split("### Q3", 1)[0]
q3_section = handoff.split("### Q3", 1)[1].split("## 10.", 1)[0]

assert "WCM contribution: **PARTIAL**" in q1_section
assert "WCM contribution: **MISSING**" in q2_section
assert "WCM contribution: **PARTIAL**" in q3_section

print("Q1 wording + PARTIAL: PASS")
print("Q2 wording + MISSING: PASS")
print("Q3 wording + PARTIAL: PASS")

# ------------------------------------------------------------------
# 8. Interpretation safeguards
# ------------------------------------------------------------------

print("\n[8] INTERPRETATION SAFEGUARDS")

# Remove Markdown bold markers before validating semantic safeguard text.
handoff_plain = handoff.replace("**", "")

safeguards = [
    "not be interpreted as a WCM “Top 339” ranking",
    "must not be treated as the full Australian co-operative and mutual enterprise population",
    "not fully economically comparable across all sectors",
    "must not be interpreted as:",
    "Headcount",
    "FTE",
    "Cross-source sector mapping must be explicitly documented",
]

for phrase in safeguards:
    present = phrase in handoff_plain
    print(f"{phrase}: {'PASS' if present else 'FAIL'}")
    assert present

print("Interpretation safeguards: PASS")

# ------------------------------------------------------------------
# 9. Provenance / next-stage guidance
# ------------------------------------------------------------------

print("\n[9] PROVENANCE AND NEXT-STAGE GUIDANCE")

required_guidance = [
    "../../cleaned_data/wcm_top300_turnover_cleaned.csv",
    "../../cleaned_data/wcm_top300_turnover_gdp_per_capita_cleaned.csv",
    "../../logs/PROCESS_LOG.md",
    "NME + WCM coverage review",
    "remaining data-gap identification",
    "external workforce data collection",
    "cross-source integration",
    "Q1/Q2/Q3 analysis",
]

for phrase in required_guidance:
    present = phrase in handoff
    print(f"{phrase}: {'PASS' if present else 'FAIL'}")
    assert present

print("Provenance and next-stage guidance: PASS")

# ------------------------------------------------------------------
# 10. Package file inventory
# ------------------------------------------------------------------

print("\n[10] PACKAGE INVENTORY")

package_files = sorted(
    p
    for p in package_dir.rglob("*")
    if p.is_file()
)

for path in package_files:
    print(f"- {path}")

print(f"\nPackage file count: {len(package_files)}")

assert master_path in package_files
assert handoff_path in package_files

# ------------------------------------------------------------------
# Final result
# ------------------------------------------------------------------

print("\n[11] FINAL PACKAGE QA RESULT")

print("WCM ANALYSIS PACKAGE QA: PASS")

print("\nValidated package:")
print("- analysis-ready master CSV")
print("- team-facing handoff guide")
print("- master/handoff counts agree")
print("- Australian coverage agrees")
print("- structural missingness documented")
print("- Q1/Q2/Q3 feasibility preserved")
print("- interpretation safeguards preserved")
print("- provenance paths documented")
print("- NME/WCM next-stage integration guidance preserved")

print("\nIMPORTANT:")
print("- This QA does not close Phase 6 by itself.")
print("- PROCESS_LOG.md still requires the detailed Phase 6 audit entry.")
print("- Git review, commit and push are still required.")

print("\n" + "=" * 108)
print("PHASE 6 STEP 07 FINAL PACKAGE QA COMPLETE")
print("=" * 108)

print("\nRead-only:")
print("- Analysis master was not modified.")
print("- Handoff guide was not modified.")
print("- Cleaned datasets were not modified.")
print("- PROCESS_LOG.md was not modified.")

