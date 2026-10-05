from pathlib import Path
import hashlib

repo = Path(__file__).resolve().parents[4]
external = repo / "persona3/analysis/external"
delivery = repo / "persona3/analysis/integrated/final_delivery"

validation_path = external / "outputs/diagnostics/phase5_6_24_delivery_package_validation.txt"
raw_validation = validation_path.read_bytes()
if raw_validation.startswith((b"\xff\xfe", b"\xfe\xff")):
    validation = raw_validation.decode("utf-16")
    validation_encoding = "UTF-16"
else:
    validation = raw_validation.decode("utf-8-sig")
    validation_encoding = "UTF-8"
print(f"VALIDATION LOG ENCODING: {validation_encoding}")
if "PACKAGE VALIDATION: PASSED" not in validation or "ISSUES: 0" not in validation:
    raise ValueError("A successful package validation result is required.")

csv_paths = [
    delivery / name for name in [
        "Persona3_Q1_Sector_State_Context.csv",
        "Persona3_Q1_Sector_Occupation_State_Detail.csv",
        "Persona3_Q2_Occupation_Summary.csv",
        "Persona3_Q2_Occupation_State_Evidence.csv",
        "Persona3_Q3_Candidate_State_Evidence.csv",
        "Persona3_WCM_Organisation_Context.csv",
        "Persona3_Source_Index.csv",
        "Persona3_Data_Dictionary.csv",
    ]
]
before = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in csv_paths}

readme_path = delivery / "Persona3_README.md"
handover_path = delivery / "Persona3_Integrated_Handover_Log.md"
phase_path = external / "logs/phase5_6_integrated_delivery_package.md"

status = (
    "Package status: READY_FOR_ANALYSIS - preparation and package checks "
    "completed; GitHub commit and push pending."
)
phase_status = (
    "Status: READY_FOR_ANALYSIS - preparation and package checks completed; "
    "GitHub commit and push pending."
)

def replace_once(text, old, new):
    if old not in text:
        if new in text:
            return text
        raise ValueError(f"Expected documentation text absent: {old[:90]}")
    if text.count(old) != 1:
        raise ValueError(f"Ambiguous replacement: {old[:90]}")
    return text.replace(old, new, 1)

def replace_tail(text, heading, new_tail):
    if text.count(heading) != 1:
        raise ValueError(f"Expected exactly one heading: {heading}")
    return text.split(heading, 1)[0] + new_tail

readme = readme_path.read_text(encoding="utf-8-sig")
readme = replace_once(
    readme,
    "Package status: IN_PREPARATION — package-wide checks and handover documentation pending.",
    status
)
readme = replace_tail(readme, "## Package completion", """## Package completion

Preparation and recorded package checks completed on 2026-10-05.

- Six analysis CSVs, the source index and the 241-definition data dictionary are prepared.
- The README, integrated handover log and Phase 5-6 process log are written.
- Dictionary structural validation passed with zero issues.
- Package cross-file consistency and selected source-link validation passed with zero issues.
- Completion documentation has been updated.
- GitHub commit and push remain pending.

Read `Persona3_Integrated_Handover_Log.md` for package lineage and validation scope.

READY_FOR_ANALYSIS describes the bounded analysis input package. It does not mean every original official observation was independently re-audited or that final analysis is complete.

Phase 6 will use this package for Q1-Q3 analysis, visualisations and evidence-qualified recommendations.
""")

handover = handover_path.read_text(encoding="utf-8-sig")
handover = replace_once(
    handover,
    "Package status: IN_PREPARATION — package-wide validation and GitHub upload pending.",
    status
)
handover = replace_once(
    handover,
    "The Phase 5-6 process log is still to be written.",
    "The Phase 5-6 process log is `phase5_6_integrated_delivery_package.md`."
)
handover = replace_tail(handover, "## 9. Completion status and next step", """## 9. Completion status and next step

Analysis input preparation and recorded package checks completed on 2026-10-05.

The package contains six analysis CSVs, the source index, the data dictionary, this handover log and the README. The Phase 5-6 process log is retained separately under `persona3/analysis/external/logs/`.

Package-wide validation recorded:

| Check | Comparisons or rows checked |
|---|---:|
| Q2 state against occupation summary | 3,744 field comparisons |
| Q1 detail against Q2 state | 6,720 field comparisons |
| Q1 detail against Q2 rating evidence | 2,400 field comparisons |
| Q3 against Q2 state | 1,232 field comparisons |
| Q3 against Q2 rating evidence | 440 field comparisons |
| National/state IVI checks | 117 checks |
| Q1 NME value and source links | 308 links |
| Q3 NME context | 88 rows |
| WCM delivery against analysis master | 260 cells |

The 117 IVI checks include 114 numeric national-versus-state-sum comparisons and three missing-value checks for code 4518.

The check also confirmed expected file dimensions, unique keys, selected critical interpretation safeguards and delivery filename references in the README and handover log.

- Issues: 0.
- Input files changed during validation: 0.
- Package validation: PASSED.

This establishes internal package consistency and selected source-link agreement. It does not re-audit every official value, validate every sentence or establish CME-specific workforce demand.

Recorded output:
`persona3/analysis/external/outputs/diagnostics/phase5_6_24_delivery_package_validation.txt`

GitHub commit and push remain pending. Their outcome must be recorded after execution.

The next analysis stage is Phase 6: Q1-Q3 analysis, visualisations and evidence-qualified recommendations within the documented limits.

READY_FOR_ANALYSIS means the analysis inputs are prepared. It does not mean the final analysis or BCCM recommendations are complete.
""")

phase = phase_path.read_text(encoding="utf-8-sig")
phase = replace_once(
    phase,
    "Status: IN_PREPARATION — package-wide validation and GitHub upload pending.",
    phase_status
)
phase = replace_once(
    phase,
    "Full documentation consistency checks remain part of package-wide validation.",
    "The subsequent package check confirmed delivery filename references and pre-completion status markers. It did not independently validate every sentence."
)
phase = replace_tail(phase, "## Pending completion checks", """## Step 24: Package-wide validation

Script:
`phase5_6_24_validate_delivery_package.py`

Saved result:
`outputs/diagnostics/phase5_6_24_delivery_package_validation.txt`

Results:

- Six analysis CSVs had expected dimensions and unique row keys.
- Q2 state-summary comparisons: 3,744.
- Q1 detail-Q2 state comparisons: 6,720.
- Q1 detail-Q2 rating comparisons: 2,400.
- Q3-Q2 state comparisons: 1,232.
- Q3-Q2 rating comparisons: 440.
- National-state IVI checks: 117.
- Q1 NME source/value links: 308.
- Q3 NME context rows: 88.
- WCM master-cell comparisons: 260.
- README and handover delivery filename references checked.
- Input files changed: 0.
- Issues: 0.
- Package validation: PASSED.

The IVI count includes 114 numeric comparisons and three unavailable-value checks for 4518.

Critical safeguards checked included missing joint sector-state counts, missing actual affected-organisation counts, mixed 2254 and regional 7211 interpretation, Motoring HOLD, and retained Q3 tiers.

This is a consistency and selected-source-link check. It does not independently re-audit every official value or validate all narrative interpretations.

## Step 25: Completion documentation update

Updated the README, integrated handover log and this process log to READY_FOR_ANALYSIS.

The completion update records the successful checks and retains the limitations. It does not change analysis CSVs, the source index or the data dictionary.

Step 24 checked IN_PREPARATION status markers before completion. After this documented status transition, its original status assertion is historical; an unchanged rerun will expect the earlier marker. The completion-documentation check separately confirms the new status.

## Current conclusion

The analysis input package is prepared and the recorded dictionary and package checks passed.

READY_FOR_ANALYSIS refers to the bounded input package, not completed final analysis or approved interventions.

GitHub commit and push are still pending. Record their actual outcome after execution.

Phase 6 final analysis, visualisations and evidence-qualified recommendations follow.
""")

updates = {
    readme_path: readme,
    handover_path: handover,
    phase_path: phase,
}

# Validate every prepared document before writing any of them.
for path, text in updates.items():
    text = "\n".join(line.rstrip() for line in text.splitlines()).rstrip() + "\n"
    updates[path] = text
    if "READY_FOR_ANALYSIS" not in text or "GitHub" not in text:
        raise ValueError(f"Completion status incomplete: {path.name}")
    if "Package status: IN_PREPARATION" in text or "Status: IN_PREPARATION" in text:
        raise ValueError(f"Outdated top-level status: {path.name}")

for path, text in updates.items():
    path.write_text(text, encoding="utf-8-sig")
    if path.read_text(encoding="utf-8-sig") != text:
        raise ValueError(f"Document write/read mismatch: {path.name}")

changed_csvs = [
    p.name for p in csv_paths
    if hashlib.sha256(p.read_bytes()).hexdigest() != before[p]
]
if changed_csvs:
    raise ValueError(f"Unexpected CSV changes: {changed_csvs}")

for path in updates:
    print(f"UPDATED: {path.name} | bytes={path.stat().st_size}")
print("DOCUMENTS UPDATED: 3")
print("DOCUMENT WRITE/READ MISMATCHES: 0")
print("CSV FILES CHANGED: 0")
print("PACKAGE STATUS: READY_FOR_ANALYSIS")
print("GITHUB STATUS: COMMIT_AND_PUSH_PENDING")
print("PHASE 6 STATUS: NOT_COMPLETED")
