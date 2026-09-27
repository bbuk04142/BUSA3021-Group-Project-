from collections import Counter
from pathlib import Path
import csv

# Script location: persona3/analysis/NME_WCM_integration/scripts/
integration_dir = Path(__file__).resolve().parents[1]
analysis_root = integration_dir.parent
nme_path = (
    analysis_root / "NME_internal" / "final_delivery"
    / "NME_Persona3_Analysis_Master.csv"
)
wcm_path = (
    analysis_root / "WCM_internal" / "final_delivery"
    / "WCM_Persona3_Analysis_Master.csv"
)
log_dir = integration_dir / "logs"
log_path = log_dir / "01_NME_WCM_Integration_Phase1_Log.md"

if log_path.exists():
    raise FileExistsError(f"Phase 1 log already exists: {log_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

nme = read_csv(nme_path)
wcm = read_csv(wcm_path)

if len(nme) != 102 or len(wcm) != 83:
    raise ValueError("Unexpected final Master row counts")
if set(row["Period"].strip() for row in nme) != {"FY2024-25"}:
    raise ValueError("NME period changed")
if Counter(row["Record_Level"].strip() for row in nme) != {
    "Industry": 34, "State": 40, "State x Industry": 28
}:
    raise ValueError("NME grain counts changed")
if Counter(row["Record_Level"].strip() for row in wcm) != {
    "Organisation": 13, "WCM Economic Activity": 70
}:
    raise ValueError("WCM grain counts changed")

pairs = [
    row for row in nme
    if row["Record_Level"].strip() == "State x Industry"
]
if len(pairs) != 28 or any(
    row["Metric"].strip() != "Top100_State_Industry_Turnover_AUD"
    or row["Scope"].strip() != "Top 100"
    or row["Coverage"].strip() != "Top 100 organisations only"
    for row in pairs
):
    raise ValueError("NME state x industry coverage changed")
if any(row["Metric"] == "Total_CME_Organisations" for row in pairs):
    raise ValueError("Unexpected state x industry organisation counts")

australian_keys = {
    row["Organisation_Match_Key"].strip()
    for row in wcm
    if row["Record_Level"].strip() == "Organisation"
}
if len(australian_keys) != 3:
    raise ValueError("Unexpected WCM Australian organisation coverage")

content = """# Persona 3 NME + WCM Integration — Phase 1 Log

## Purpose
Inspect the two completed internal-analysis Masters before combining
their evidence for Persona 3 Q1–Q3.

## Inputs
- `persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv`
  contains 102 FY2024-25 numeric observations: 34 industry, 40 state,
  and 28 observed state x industry rows.
- `persona3/analysis/WCM_internal/final_delivery/WCM_Persona3_Analysis_Master.csv`
  contains 83 observations: 13 metrics for three Australian ranked
  organisations and 70 global WCM activity-coverage counts. WCM
  ranking measures mainly refer to 2023.

## Verified boundaries
- NME industry x state rows measure Top 100 turnover only; there is
  no complete state x industry CME organisation-count table here.
- Missing NME state x industry pairs are not zero observations.
- WCM has no Australian state/territory field for the three examples.
- NME provides Australian aggregates; WCM provides selected Australian
  organisations and global ranked-organisation context.
- WCM and NME periods, units, organisation coverage and industry
  definitions differ. No cross-source arithmetic or unverified
  industry/organisation match was performed.
- Neither final Master includes occupation shortages, shortage
  drivers or projected Australian workforce demand.

## Phase 1 scripts
- `phase1_01_inspect_final_master_dimensions.py`
- `phase1_02_inspect_australian_evidence.py`
- `phase1_03_inspect_state_industry_grain.py`
- `phase1_04_write_phase_log.py`

## Next phase
Build a question-level evidence comparison that separates confirmed
NME facts, confirmed WCM examples, unresolved integration decisions,
and specific external workforce data requirements.
"""

log_dir.mkdir(parents=True, exist_ok=True)
log_path.write_text(content, encoding="utf-8")

print("INTEGRATION PHASE 1 CHECKS: PASS")
print("NME FINAL MASTER ROWS: 102")
print("WCM FINAL MASTER ROWS: 83")
print("NME TOP 100 STATE x INDUSTRY TURNOVER ROWS: 28")
print("WCM AUSTRALIAN RANKED ORGANISATIONS: 3")
print(f"LOG CREATED: {log_path}")
