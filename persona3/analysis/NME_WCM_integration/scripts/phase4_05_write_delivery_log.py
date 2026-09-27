from hashlib import sha256
from pathlib import Path
import csv
import subprocess
import sys

# Script location: persona3/analysis/NME_WCM_integration/scripts/
integration_dir = Path(__file__).resolve().parents[1]
delivery_dir = integration_dir / "final_delivery"
log_dir = integration_dir / "logs"
log_path = log_dir / "04_NME_WCM_Integration_Final_Delivery_Log.md"
validator = Path(__file__).parent / "phase4_04_validate_final_delivery.py"

if log_path.exists():
    raise FileExistsError(f"Final delivery log already exists: {log_path}")

result = subprocess.run(
    [sys.executable, str(validator)],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE,
)
if result.returncode != 0:
    raise RuntimeError(
        "Final delivery validation failed:\n"
        + result.stderr.decode("utf-8", errors="replace")
    )
validation = result.stdout.decode("utf-8", errors="replace")
if "FINAL INTEGRATED DELIVERY VALIDATION: PASS" not in validation:
    raise ValueError("Validator did not report PASS")

names = (
    "Persona3_NME_WCM_Integrated_Evidence_Master.csv",
    "Persona3_NME_WCM_Integrated_Team_Brief.md",
)
actual = sorted(path.name for path in delivery_dir.iterdir() if path.is_file())
if actual != sorted(names):
    raise ValueError(f"Unexpected final delivery files: {actual}")

with (delivery_dir / names[0]).open(
    "r", encoding="utf-8-sig", newline=""
) as file:
    rows = list(csv.DictReader(file))
if len(rows) != 22:
    raise ValueError(f"Unexpected integrated Master row count: {len(rows)}")

hash_lines = [
    f"- `{name}`: SHA-256 `{sha256((delivery_dir / name).read_bytes()).hexdigest()}`"
    for name in names
]

content = f"""# Persona 3 NME + WCM Integration — Phase 4 Final Delivery Log

## Delivery
The integration final delivery contains exactly two team-facing files:

1. `final_delivery/Persona3_NME_WCM_Integrated_Team_Brief.md`
2. `final_delivery/Persona3_NME_WCM_Integrated_Evidence_Master.csv`

The Evidence Master contains ten verified internal evidence records
and twelve external-data requirements. The Brief covers Q1–Q3,
five confirmed descriptive CME insights and twelve research tasks.

## Validation
- Ten evidence values reconcile to their original NME or WCM final
  analysis Master records.
- All twelve external requests match the Phase 3 requirements.
- Every external request remains `TO_SOURCE_AND_VALIDATE`.
- The Brief includes three question assessments, five descriptive
  insights, twelve external tasks and interpretation safeguards.
- The validator was rerun successfully before this log was written.

## Decision boundary
No occupation shortage, shortage driver, projected workforce demand,
affected-CME count or BCCM workforce initiative priority was inferred
from the NME and WCM evidence alone. No unapproved industry
crosswalk, currency conversion or cross-source numeric total was
introduced. Follow-up workforce evidence must be sourced and
validated before the Persona 3 questions can be answered fully.

## Process trace
- NME individual analysis: `persona3/analysis/NME_internal/`
- WCM individual analysis: `persona3/analysis/WCM_internal/`
- Integration working outputs: `persona3/analysis/NME_WCM_integration/outputs/`
- Integration scripts: `persona3/analysis/NME_WCM_integration/scripts/`
- Integration phase logs: `persona3/analysis/NME_WCM_integration/logs/`

## Final file hashes
{chr(10).join(hash_lines)}
"""

log_dir.mkdir(parents=True, exist_ok=True)
log_path.write_text(content, encoding="utf-8")

print("INTEGRATION PHASE 4 DELIVERY CHECK: PASS")
print("FINAL TEAM-FACING FILES: 2")
print("INTEGRATED MASTER ROWS: 22")
print("EVIDENCE: 10 | EXTERNAL REQUIREMENTS: 12")
print(f"LOG CREATED: {log_path}")
