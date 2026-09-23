from pathlib import Path

print("=" * 108)
print("WCM PHASE 6 - STEP 08")
print("APPEND PHASE 6 TEAM ANALYSIS HANDOFF AUDIT LOG")
print("=" * 108)

log_path = Path(
    "persona3/WCM/logs/PROCESS_LOG.md"
)

assert log_path.exists()

original = log_path.read_text(encoding="utf-8")

phase_marker = "# PHASE 6 — TEAM ANALYSIS HANDOFF PACKAGE"

print("\n[1] PRE-APPEND CHECK")
print(f"Current log characters: {len(original):,}")
print(f"Existing Phase 6 marker count: {original.count(phase_marker)}")

assert original.count(phase_marker) == 0, (
    "Phase 6 section already exists. "
    "Append aborted to prevent duplication."
)

phase6_log = r'''

---

# PHASE 6 — TEAM ANALYSIS HANDOFF PACKAGE

## Purpose

Phase 6 converted the validated WCM cleaned datasets and Persona 3 feasibility findings into a compact, teammate-ready analysis package.

The objective was to allow downstream analysts to use the WCM evidence without rerunning the PDF extraction, reconciliation, cleaning and standardisation workflow completed in Phases 1–5.

This phase did not create new workforce evidence and did not attempt to make WCM answer requirements that were classified as missing or only partially supported in Phase 5.

The final package contains:

- `analysis_package/data/wcm_persona3_analysis_master.csv`
- `analysis_package/WCM_Team_Analysis_Handoff_Log.md`

The detailed cleaned datasets remain the source-specific provenance layer.

---

## Step 01 — Validate Master Join Design

Script:

`phase6_01_validate_master_join_design.py`

The two cleaned WCM datasets were evaluated before any analysis master was created.

Validated inputs:

- turnover cleaned dataset: 300 organisations
- turnover/GDP-per-capita cleaned dataset: 300 organisations
- blank organisation match keys: 0
- duplicate organisation match keys: 0

Validated overlap:

- matched in both rankings: 261
- turnover-only: 39
- GDP-only: 39
- union: 339

Candidate join sizes were:

- inner join: 261
- left join: 300
- outer join: 339

For matched organisations, the standardised descriptive fields were checked before adopting the union design:

- country mismatches: 0
- economic-activity mismatches: 0
- organisation-type mismatches: 0

Decision:

Use a validated one-to-one OUTER JOIN on `organisation_match_key`.

The resulting analysis grain is:

**one row per source-supported organisation appearing in either WCM ranking dataset.**

Important interpretation:

The resulting 339 organisations are the union of two separate Top 300 rankings. They do not constitute a WCM Top 339 ranking.

---

## Step 02 — Validate Master Column Design

Script:

`phase6_02_validate_master_column_design.py`

The turnover cleaned dataset contained 26 columns and the GDP cleaned dataset contained 18 columns.

Fourteen fields were shared across the two source datasets.

The proposed compact analysis master separated fields into:

1. unified identity fields;
2. turnover-ranking-specific fields;
3. GDP-ranking-specific fields.

The proposed design contained 27 columns.

For matched organisations, candidate unified fields were validated:

- `country_standardised`: 0 mismatches
- `economic_activity_standardised`: 0 mismatches
- `type_standardised`: 0 mismatches

The compact master was deliberately designed not to duplicate every raw and standardised source-specific field.

The full cleaned datasets remain available for detailed provenance and source-level investigation.

Nine matched organisations had different source display-name representations across the two rankings. These included formatting differences and previously validated source-supported aliases.

No display-name rule was finalised until those differences were examined separately.

---

## Step 03 — Validate Organisation Display-Name Rule

Script:

`phase6_03_validate_organisation_display_name_rule.py`

The proposed display-name rule was:

1. use the turnover `organisation_name_standardised` when available;
2. otherwise, for GDP-only organisations, use the GDP `organisation_name_standardised`.

Availability:

- turnover standardised names: 300
- GDP standardised names: 300
- organisations with neither source name: 0

Among the 261 matched organisations, nine had different display-name representations between the two ranking datasets.

For all nine:

- country mismatch: 0
- economic-activity mismatch: 0
- organisation-type mismatch: 0

The technical organisation linkage continued to use the previously validated `organisation_match_key`; the display-name rule did not create or alter organisation matches.

Candidate display names:

- turnover-derived: 300
- GDP-only-derived: 39
- blank names: 0

Simple display-name collision rows: 0.

Decision:

The turnover-first display-name rule was accepted as an analyst-friendly representative label.

The detailed source-specific names remain preserved in the cleaned datasets.

No synthetic organisation names, fuzzy matching or unsupported aliases were introduced in this phase.

---

## Step 04 — Create Persona 3 Analysis Master

Script:

`phase6_04_create_analysis_master.py`

Created:

`analysis_package/data/wcm_persona3_analysis_master.csv`

The master was constructed using the validated one-to-one outer join.

Final shape:

- 339 rows
- 27 columns

Ranking membership:

- `BOTH`: 261
- `TURNOVER_ONLY`: 39
- `GDP_ONLY`: 39

The master contains six unified identity fields:

- `organisation_match_key`
- `organisation_name`
- `country_standardised`
- `economic_activity_standardised`
- `type_standardised`
- `ranking_membership`

It also retains ranking-specific turnover, employee, GDP-ratio, source-quality and PDF-page fields.

Pre-write and read-back checks confirmed:

- unique organisation keys
- no blank representative organisation names
- correct ranking-membership counts
- 300 turnover-ranking records
- 300 GDP-ranking records
- three Australian organisations

Important structural rule:

Missing ranking-specific values for organisations appearing in only one ranking are structural missingness and must not automatically be treated as data-quality errors or imputed.

---

## Step 05 — Independent Analysis Master QA

Script:

`phase6_05_validate_analysis_master.py`

The saved master CSV was independently reopened and validated rather than relying only on the creation script.

Results:

- shape: 339 × 27
- expected column schema: PASS
- duplicate organisation match keys: 0
- blank unified identity fields: 0
- display-name collision rows: 0

Ranking membership:

- BOTH: 261
- TURNOVER_ONLY: 39
- GDP_ONLY: 39

Ranking coverage:

- turnover 2023 ranks: exactly 1–300
- GDP 2023 ranks: exactly 1–300
- duplicate 2023 ranks: 0

Measure alignment:

- turnover values present: 300
- GDP-ratio values present: 300
- ranking/measure structural alignment: PASS

Employee data:

- COMPLETE: 154
- MISSING: 146

The employee value/availability relationship remained consistent.

Employee reference-date quality remained:

- `VALID_STANDARDISED_DATE`: 150
- `REPORTING_PERIOD_RETAINED_RAW`: 3
- `INVALID_SOURCE_DATE_RETAINED_RAW`: 1
- `MISSING`: 146

The known Danish Crown Amba source-level date anomaly remained preserved:

`31/9/2023`

The raw invalid date was retained and the standardised date remained missing rather than being silently corrected.

Australian organisations remained:

- Co-operative Bulk Handling (CBH Group)
- Hospital Contribution Fund (HCF)
- Capricorn Society

All three remained members of both ranking datasets.

Final result:

`MASTER DATASET QA: PASS`

---

## Step 06 — Create Team Analysis Handoff Guide

Script:

`phase6_06_create_team_analysis_handoff_guide.py`

Created:

`analysis_package/WCM_Team_Analysis_Handoff_Log.md`

The team-facing guide documents:

- package purpose;
- master dataset grain;
- ranking-membership interpretation;
- core identity fields;
- turnover-ranking fields;
- employee fields and limitations;
- turnover/GDP-per-capita fields and interpretation;
- the three Australian WCM organisations;
- Persona 3 Q1/Q2/Q3 feasibility;
- relationship to NME and future external workforce evidence;
- analytical limitations;
- provenance paths;
- recommended team use.

The authoritative Persona 3 question wording was retained.

Final WCM-only feasibility remained:

- Q1: PARTIAL
- Q2: MISSING
- Q3: PARTIAL

The guide explicitly prevents incorrect interpretation of:

- the 339-row union as a Top 339 ranking;
- the three Australian organisations as the full Australian CME population;
- turnover/GDP-per-capita as national GDP contribution;
- Headcount and FTE as automatically equivalent;
- WCM categories as automatically equivalent to ABS/ANZSIC/JSA classifications.

Read-back validation confirmed all required traceability and interpretation items.

---

## Step 07 — Final Analysis Package Cross-Validation

Primary script:

`phase6_07_validate_analysis_package.py`

The package was tested as a combined handoff product rather than validating the CSV and documentation independently.

The test checked:

- required package files;
- master readability;
- handoff readability;
- master membership counts;
- handoff/master count consistency;
- Australian organisation consistency;
- structural missingness;
- authoritative Persona 3 Q1/Q2/Q3 wording;
- Q1/Q2/Q3 WCM feasibility classifications;
- interpretation safeguards;
- provenance paths;
- NME/WCM next-stage guidance.

### Initial Step 07 Validation Failure

The first Step 07 run stopped during interpretation-safeguard validation.

The validator searched for:

`not be interpreted as a WCM “Top 339” ranking`

The handoff document actually contained:

`They must **not** be interpreted as a WCM “Top 339” ranking.`

The safeguard itself was present and correct, but Markdown bold markers around `not` prevented the exact substring test from matching.

This was treated as a validator-design issue rather than changing the validated handoff document without evidence.

---

## Step 07A — Diagnose Handoff Safeguard Text

Script:

`phase6_07a_diagnose_handoff_safeguard_text.py`

The diagnostic script was read-only.

It confirmed:

- the handoff contained the Top 339 safeguard;
- the actual line was `They must **not** be interpreted as a WCM “Top 339” ranking.`;
- the curly quotation marks were valid Unicode U+201C and U+201D;
- `Top 339` and `Top 339 ranking` were present;
- the failure was caused by Markdown `**` markers around `not`, not by missing content or quotation-mark corruption.

Decision:

Do not modify the handoff guide.

Modify the validator so semantic safeguard validation is not dependent on Markdown bold formatting.

---

## Step 07 — Corrected Validator and Final Rerun

The interpretation-safeguard block in:

`phase6_07_validate_analysis_package.py`

was updated to create a validation-only plain-text representation using:

`handoff.replace("**", "")`

The handoff document itself was not modified.

The corrected Step 07 validation then passed all sections.

Final package inventory:

- `analysis_package/data/wcm_persona3_analysis_master.csv`
- `analysis_package/WCM_Team_Analysis_Handoff_Log.md`

Final result:

`WCM ANALYSIS PACKAGE QA: PASS`

---

## Phase 6 Decisions

The following decisions were finalised:

1. Use a one-to-one outer union of the two validated WCM ranking datasets.
2. Preserve `organisation_match_key` as the technical linkage key.
3. Use a turnover-first, GDP-fallback representative organisation display name.
4. Keep source-specific cleaned datasets as the detailed provenance layer.
5. Use `ranking_membership` to distinguish BOTH, TURNOVER_ONLY and GDP_ONLY records.
6. Preserve structural missingness rather than imputing unavailable ranking-specific values.
7. Keep turnover and turnover/GDP-per-capita as distinct analytical measures.
8. Preserve incomplete and mixed employee measurement evidence without unsupported harmonisation.
9. Provide a compact analysis master rather than duplicating every cleaned-source field.
10. Provide a separate team-facing handoff guide rather than requiring teammates to read the full technical process log.
11. Preserve the Phase 5 WCM-only feasibility conclusions: Q1 PARTIAL, Q2 MISSING, Q3 PARTIAL.
12. Treat WCM as supporting evidence for Persona 3 rather than a standalone workforce dataset.

---

## Phase 6 Outputs

Created:

`analysis_package/data/wcm_persona3_analysis_master.csv`

`analysis_package/WCM_Team_Analysis_Handoff_Log.md`

Scripts used:

- `phase6_01_validate_master_join_design.py`
- `phase6_02_validate_master_column_design.py`
- `phase6_03_validate_organisation_display_name_rule.py`
- `phase6_04_create_analysis_master.py`
- `phase6_05_validate_analysis_master.py`
- `phase6_06_create_team_analysis_handoff_guide.py`
- `phase6_07_validate_analysis_package.py`
- `phase6_07a_diagnose_handoff_safeguard_text.py`

---

## Remaining Limitations

The Phase 6 handoff package does not remove the underlying WCM limitations.

WCM still does not directly provide:

- Australian state or territory location;
- occupation identity or occupation codes;
- occupation shortage status or severity;
- industry × occupation employment structure;
- projected workforce demand;
- training-gap shortage drivers;
- suitability-gap shortage drivers;
- employee-retention shortage drivers;
- a complete Australian CME population by sector/state.

Additional limitations remain:

- WCM Top 300 is not exhaustive.
- The three Australian WCM organisations are not the Australian CME population.
- WCM economic-activity categories require explicit mapping before integration with ABS/ANZSIC/JSA classifications.
- Turnover is not fully comparable across all sectors.
- Turnover/GDP-per-capita is contextual and is not national GDP contribution.
- Employee data are available for only 154 of the 300 turnover-ranking organisations.
- Employee measures mix Headcount and FTE.
- Source-level anomalies and unresolved published-summary differences remain documented rather than silently corrected.

---

## Next Analytical Stage

The WCM handoff package is ready for downstream integration.

The recommended next sequence is:

**NME master + WCM master coverage review → Persona 3 combined data-gap matrix → exact external workforce dataset requirements → external data collection → cross-source integration → Q1/Q2/Q3 analysis**

This does not require forcing NME and WCM into one giant physical CSV before their coverage and conceptual compatibility are reviewed.

WCM Phase 6 should be considered operationally complete only after this log entry is validated and the Phase 6 changes are reviewed, committed and pushed to Git.
'''

print("\n[2] APPEND PHASE 6 SECTION")

updated = original.rstrip() + "\n" + phase6_log

log_path.write_text(
    updated,
    encoding="utf-8"
)

print(f"Updated log characters: {len(updated):,}")
print(f"Characters appended:     {len(updated) - len(original):,}")

# ------------------------------------------------------------------
# Read-back checks
# ------------------------------------------------------------------

print("\n[3] READ-BACK VALIDATION")

check = log_path.read_text(encoding="utf-8")

assert check.count(phase_marker) == 1

required_items = [
    "phase6_01_validate_master_join_design.py",
    "phase6_02_validate_master_column_design.py",
    "phase6_03_validate_organisation_display_name_rule.py",
    "phase6_04_create_analysis_master.py",
    "phase6_05_validate_analysis_master.py",
    "phase6_06_create_team_analysis_handoff_guide.py",
    "phase6_07_validate_analysis_package.py",
    "phase6_07a_diagnose_handoff_safeguard_text.py",
    "339 rows",
    "261",
    "TURNOVER_ONLY",
    "GDP_ONLY",
    "MASTER DATASET QA: PASS",
    "Initial Step 07 Validation Failure",
    "Markdown",
    "WCM ANALYSIS PACKAGE QA: PASS",
    "Q1 PARTIAL",
    "Q2 MISSING",
    "Q3 PARTIAL",
    "NME master + WCM master coverage review",
]

missing = [
    item
    for item in required_items
    if item not in check
]

print(f"Phase 6 marker count: {check.count(phase_marker)}")
print(f"Required audit items missing: {len(missing)}")

for item in missing:
    print(f"MISSING: {item}")

assert not missing

print("Phase 6 audit entry: PASS")

print("\n" + "=" * 108)
print("PHASE 6 STEP 08 PROCESS LOG APPEND COMPLETE")
print("=" * 108)

print("\nModified:")
print(f"- {log_path}")
print("- Analysis package was NOT modified.")
print("- Cleaned datasets were NOT modified.")
