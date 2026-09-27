from pathlib import Path
import hashlib
import subprocess
import sys

# Phase 6, Step 05: rerun delivery validation and write the phase log.
# Script location: persona3/analysis/NME_internal/scripts/
script_dir = Path(__file__).resolve().parent
analysis_dir = script_dir.parent
delivery_dir = analysis_dir / "final_delivery"
log_path = analysis_dir / "logs" / "06_NME_Final_Delivery_Phase6_Log.md"

if log_path.exists():
    raise FileExistsError(f"Phase 6 log already exists: {log_path}")

check = subprocess.run(
    [sys.executable, str(script_dir / "phase6_04_validate_final_delivery.py")],
    capture_output=True,
    text=True,
    check=False,
)
if (
    check.returncode != 0
    or "FINAL DELIVERY VALIDATION: PASS" not in check.stdout
):
    raise RuntimeError(
        f"Final delivery check failed.\n"
        f"STDOUT:\n{check.stdout}\nSTDERR:\n{check.stderr}"
    )

master_path = delivery_dir / "NME_Persona3_Analysis_Master.csv"
brief_path = delivery_dir / "NME_Persona3_Team_Brief.md"

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

log = f"""# NME Final Delivery - Phase 6 Log

## Purpose

Convert completed NME internal analysis into two files that the
Persona 3 team can use immediately, without reading Phase 1-5 logs.

## Scripts and results

1. `phase6_01_inspect_final_master_inputs.py` - confirmed five
   validated input CSVs contain 102 numeric observations with
   102 distinct original Master Record IDs.
2. `phase6_02_create_final_analysis_master.py` - created the
   long-form final Master from those observations, preserving grain,
   scope, period, unit, source references and interpretation notes.
3. `phase6_03_create_team_brief.py` - created one question-by-question
   brief containing NME findings, unanswered workforce requirements,
   external-data search order and Master usage rules.
4. `phase6_04_validate_final_delivery.py` - checked that the
   delivery folder contains exactly two files; compared all 102
   final values and metadata to the original NME Master; checked
   seven IDs cited by the brief and its interpretation safeguards.
5. `phase6_05_write_delivery_log.py` - reran the final validation
   before writing this log.

## Team-facing deliverables

- `final_delivery/{master_path.name}`
  - 102 unique metric observations
  - 34 industry, 40 state and 28 State x Industry observations
  - Scope: 20 NME industry overview, 32 NME state overview,
    50 Top 100 observations
  - SHA-256: `{sha256(master_path)}`
- `final_delivery/{brief_path.name}`
  - Q1, Q2 and Q3 NME-side findings and limits
  - External workforce-data requirements and search sequence
  - SHA-256: `{sha256(brief_path)}`

**Team instruction:** Read the Team Brief, then filter the final
Master for the required metric, grain and scope. Phase 1-5 outputs,
scripts and logs remain in the parent analysis folder for audit only.

## Boundaries

The two files are NME-side evidence for the ongoing Persona 3 project.
They do not establish occupation shortages, future employment demand,
shortage drivers, actual affected-organisation counts or BCCM
initiative priorities. Top 100 is a restricted reporting scope.
No NME-to-JSA/ABS industry crosswalk has been validated.

## Future work

Analyse WCM separately, then compare NME and WCM with their respective
population, industry definition, geography, metric and period
restrictions. External workforce evidence must be validated before
any final question-level integration or prioritisation.

## Release check

Local final delivery validation: PASS. Git staging, commit and push
must be verified separately after this log is generated.
"""

log_path.parent.mkdir(parents=True, exist_ok=True)
log_path.write_text(log, encoding="utf-8")

print("PHASE 6 DELIVERY CHECK: PASS")
print("FINAL DELIVERY FILES: 2")
print("FINAL MASTER OBSERVATIONS: 102")
print(f"LOG CREATED: {log_path}")
