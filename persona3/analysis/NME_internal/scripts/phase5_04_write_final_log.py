from pathlib import Path
import hashlib
import subprocess
import sys

# Phase 5, Step 04: rerun final checks and write the completion log.
# Script location: persona3/analysis/NME_internal/scripts/
script_dir = Path(__file__).resolve().parent
analysis_dir = script_dir.parent
log_path = analysis_dir / "logs" / "05_NME_Internal_Analysis_Phase5_Log.md"

if log_path.exists():
    raise FileExistsError(f"Final log already exists: {log_path}")

checks = (
    ("phase5_01_validate_output_lineage.py", "FINAL LINEAGE CHECK: PASS"),
    ("phase5_02_validate_team_package.py", "TEAM PACKAGE CHECK: PASS"),
)

for filename, required_text in checks:
    result = subprocess.run(
        [sys.executable, str(script_dir / filename)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0 or required_text not in result.stdout:
        raise RuntimeError(
            f"Final check failed: {filename}\n"
            f"STDOUT:\n{result.stdout}\nSTDERR:\n{result.stderr}"
        )
    print(f"PASS: {filename}")

required_files = [
    "README.md",
    "NME_Persona3_Internal_Analysis_Handoff.md",
    "outputs/phase2_industry_cme_context.csv",
    "outputs/phase2_state_cme_context.csv",
    "outputs/phase3_top100_industry_counts.csv",
    "outputs/phase3_top100_state_counts.csv",
    "outputs/phase3_top100_state_industry_turnover.csv",
    "outputs/phase4_question_evidence_register.csv",
    "outputs/phase4_external_mapping_backlog.csv",
]

for relative in required_files:
    if not (analysis_dir / relative).is_file():
        raise FileNotFoundError(f"Missing final package file: {relative}")

prior_logs = [
    analysis_dir / "logs"
    / f"{phase:02d}_NME_Internal_Analysis_Phase{phase}_Log.md"
    for phase in range(1, 5)
]
if not all(path.is_file() for path in prior_logs):
    raise FileNotFoundError("One or more prior phase logs are missing")

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

manifest = "\n".join(
    f"- `{relative}` — SHA-256 `{sha256(analysis_dir / relative)}`"
    for relative in required_files
)

log = f"""# NME Internal Analysis - Phase 5 Final Log

## Purpose

Confirm that the Persona 3 NME internal-analysis deliverables are
traceable, internally consistent and ready for team use.

## Scripts run in order

1. `phase5_01_validate_output_lineage.py` - checked 102 numeric
   values across five result CSVs against their cited Master records,
   including scope, period and source references.
2. `phase5_02_validate_team_package.py` - checked nine question
   evidence entries, 27 mapping review entries, seven handoff CSV
   references and the four prior phase logs.
3. `phase5_03_create_package_readme.py` - created the team entry point
   and confirmed eight required team-facing files.
4. `phase5_04_write_final_log.py` - reran checks 01 and 02, confirmed
   package files and recorded their hashes.

## Final check results

- Numeric output-to-Master lineage: PASS, 102 values.
- Question evidence and mapping backlog references: PASS.
- Handoff CSV references: PASS, seven files.
- Prior phase logs present: PASS, four logs.
- Final package entry point: `README.md`.

## Team-facing file manifest

{manifest}

## Handoff sequence

Start with `README.md`, then
`NME_Persona3_Internal_Analysis_Handoff.md`. Use the relevant CSVs
for Q1, Q2 and Q3; consult the mapping backlog before attempting
external workforce integration. Phase logs and scripts provide the
audit trail when a decision or number needs review.

## Analytical boundaries

The NME outputs describe CME presence and economic context.
Top 100 values remain restricted to the Top 100. The package does
not measure occupation shortages, projected workforce demand,
shortage drivers or organisations actually affected by a shortage.
There is no validated NME-to-JSA/ABS industry crosswalk and no
full-population State x Industry CME organisation-count table.

## Completion status

NME internal analysis package validated locally. Git commit and
push are a separate final handoff step after reviewing staged files.
"""

log_path.parent.mkdir(parents=True, exist_ok=True)
log_path.write_text(log, encoding="utf-8")

print("FINAL NME PACKAGE CHECK: PASS")
print(f"TEAM-FACING FILES: {len(required_files)}")
print(f"PRIOR PHASE LOGS: {len(prior_logs)}")
print(f"FINAL LOG CREATED: {log_path}")
