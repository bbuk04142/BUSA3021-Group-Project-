from collections import Counter
from pathlib import Path
import csv
import subprocess
import sys

# Script location: persona3/analysis/WCM_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
persona_dir = analysis_dir.parents[1]
master_path = (
    persona_dir / "WCM" / "analysis_package" / "data"
    / "wcm_persona3_analysis_master.csv"
)
log_dir = analysis_dir / "logs"
log_path = log_dir / "01_WCM_Internal_Analysis_Phase1_Log.md"

if log_path.exists():
    raise FileExistsError(f"Phase 1 log already exists: {log_path}")

for name in (
    "phase1_01_inspect_wcm_master.py",
    "phase1_02_inspect_australian_coverage.py",
    "phase1_03_check_master_keys_and_provenance.py",
):
    script = Path(__file__).parent / name
    result = subprocess.run(
        [sys.executable, str(script)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
    )
    if result.returncode != 0:
        error_text = result.stderr.decode("utf-8", errors="replace")
        raise RuntimeError(f"{name} failed:\n{error_text}")
    print(f"PASS: {name}")

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

membership = Counter(row["ranking_membership"].strip() for row in rows)
australian = [
    row for row in rows
    if row["country_standardised"].strip() == "Australia"
]

if len(rows) != 339:
    raise ValueError(f"Unexpected Master row count: {len(rows)}")
if membership != {"BOTH": 261, "GDP_ONLY": 39, "TURNOVER_ONLY": 39}:
    raise ValueError(f"Unexpected ranking membership: {membership}")
if len(australian) != 3:
    raise ValueError(f"Unexpected Australian organisation count: {len(australian)}")
if sum(bool(row["employees_2023"].strip()) for row in australian) != 1:
    raise ValueError("Unexpected Australian employee coverage.")

content = """# WCM Persona 3 Internal Analysis — Phase 1 Log

## Purpose
Inspect the existing validated WCM analysis Master and define a safe scope
for the Persona 3 internal analysis.

## Input
- `persona3/WCM/analysis_package/data/wcm_persona3_analysis_master.csv`
- 339 unique organisation rows across 31 country labels.
- 2023 turnover ranking: 300 unique ranks.
- 2023 turnover/GDP-per-capita ranking: 300 unique ranks.
- Ranking membership: BOTH 261; GDP_ONLY 39; TURNOVER_ONLY 39.

## Australian coverage
- Three ranked Australian organisations: Co-operative Bulk Handling
  (CBH Group), Hospital Contribution Fund (HCF), and Capricorn Society.
- All three have 2023 turnover and turnover/GDP-per-capita values.
- Only CBH Group has an employee figure: 1,200, labelled Headcount,
  with a 2023-09-30 reference date.
- Each Australian row retains source and PDF page fields for its ranking
  values. Missing HCF and Capricorn Society employee values stay missing.

## Analysis rules
- Treat each row as one organisation appearing in at least one WCM Top 300
  ranking; this is not a census of Australian CMEs.
- Keep the two ranking populations separate when describing totals,
  industry composition, or ranks. The 339 rows are their deduplicated union.
- Use 2023 as the year for the named turnover and ranking measures;
  do not infer the measure year from the 2025 report title.
- Do not sum Headcount and FTE as if they were the same measure.
  Employee coverage is incomplete and employee reference dates differ.
- Do not use turnover/GDP-per-capita as an organisation employment or
  workforce-pressure measure.
- Do not use the three Australian organisations to estimate the number
  of Australian CMEs by sector or state.
- WCM contains no occupation shortages, shortage drivers, projected
  Australian occupation demand, or state-level Australian workforce data.
  Persona 3 Q1–Q3 require other evidence for these elements.
- Compare WCM with NME later only after checking scope, definitions,
  units, periods, industry categories, and possible organisation overlap.

## Checks performed
- Inspected column completeness and example rows.
- Checked Australian rows and their available measures.
- Checked organisation-key uniqueness, ranking uniqueness, ranking
  membership, and source fields for the Australian rows.
- Earlier source-PDF validation is outside this Phase 1 structural check.

## Next phase
Examine WCM's usable Australian organisation examples and global sector
context separately. Reconcile each selected value with the existing
validated Master before creating analysis outputs.
"""

log_dir.mkdir(parents=True, exist_ok=True)
log_path.write_text(content, encoding="utf-8")

print("PHASE 1 CHECKS: PASS")
print(f"MASTER ROWS: {len(rows)}")
print(f"AUSTRALIAN ORGANISATIONS: {len(australian)}")
print(f"LOG CREATED: {log_path}")
