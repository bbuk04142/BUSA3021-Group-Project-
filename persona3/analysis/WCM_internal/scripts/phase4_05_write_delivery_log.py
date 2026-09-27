from hashlib import sha256
from pathlib import Path
import csv
import subprocess
import sys

# Script location: persona3/analysis/WCM_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
delivery_dir = analysis_dir / "final_delivery"
log_dir = analysis_dir / "logs"
log_path = log_dir / "04_WCM_Final_Delivery_Phase4_Log.md"
validator = Path(__file__).parent / "phase4_04_validate_final_delivery.py"

if log_path.exists():
    raise FileExistsError(f"Phase 4 log already exists: {log_path}")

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

validation_output = result.stdout.decode("utf-8", errors="replace")
if "FINAL DELIVERY VALIDATION: PASS" not in validation_output:
    raise ValueError("Validator did not report a PASS result")

expected = (
    "WCM_Persona3_Analysis_Master.csv",
    "WCM_Persona3_Team_Brief.md",
)
files = sorted(path.name for path in delivery_dir.iterdir() if path.is_file())
if files != sorted(expected):
    raise ValueError(f"Unexpected final delivery contents: {files}")

master_path = delivery_dir / expected[0]
with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))
if len(rows) != 83:
    raise ValueError(f"Unexpected final Master rows: {len(rows)}")

hash_lines = []
for name in expected:
    path = delivery_dir / name
    digest = sha256(path.read_bytes()).hexdigest()
    hash_lines.append(f"- `{name}`: SHA-256 `{digest}`")

content = f"""# WCM Persona 3 Internal Analysis — Phase 4 Final Delivery Log

## Result
Final delivery validation passed. The team-facing folder contains
exactly two files:

1. `final_delivery/WCM_Persona3_Team_Brief.md`
2. `final_delivery/WCM_Persona3_Analysis_Master.csv`

The final Master has 83 distinct numeric observations: 13 Australian
organisation observations and 70 WCM economic-activity coverage counts.
The validator reconciled 83/83 values, grain assignments and relevant
source PDF pages with Phase 2 analysis outputs. It also checked ten
evidence IDs cited in the Team Brief, Q1–Q3 feasibility labels and
interpretation safeguards.

## Analysis boundary
- The original WCM Master and cleaned source CSVs were not edited.
- Three Australian entries are ranked organisation examples only.
- Global ranking counts are not Australian CME population counts.
- WCM cannot independently answer Persona 3 Q1, Q2 or Q3.
- NME/WCM industry mapping, organisation overlap, currencies, periods
  and measure comparability remain for the later integration review.
- Australian occupation shortages, projections and shortage drivers
  still require appropriate external evidence.

## Reproducibility
- Input analysis Master:
  `persona3/WCM/analysis_package/data/wcm_persona3_analysis_master.csv`
- Working analysis outputs:
  `persona3/analysis/WCM_internal/outputs/`
- Phase logs:
  `persona3/analysis/WCM_internal/logs/`
- Final validator:
  `scripts/phase4_04_validate_final_delivery.py`

## Final file hashes
{chr(10).join(hash_lines)}
"""

log_dir.mkdir(parents=True, exist_ok=True)
log_path.write_text(content, encoding="utf-8")

print("PHASE 4 DELIVERY CHECK: PASS")
print("FINAL DELIVERY FILES: 2")
print(f"FINAL MASTER OBSERVATIONS: {len(rows)}")
print(f"LOG CREATED: {log_path}")
