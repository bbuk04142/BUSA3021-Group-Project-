from decimal import Decimal
from pathlib import Path
import csv
import hashlib

# Phase 3, Step 06: verify Top 100 outputs and write the process log.
# Script location: persona3/analysis/NME_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
output_dir = analysis_dir / "outputs"
log_path = analysis_dir / "logs" / "03_NME_Internal_Analysis_Phase3_Log.md"

industry_path = output_dir / "phase3_top100_industry_counts.csv"
state_path = output_dir / "phase3_top100_state_counts.csv"
pair_path = output_dir / "phase3_top100_state_industry_turnover.csv"

if log_path.exists():
    raise FileExistsError(f"Log already exists: {log_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

industry = read_csv(industry_path)
states = read_csv(state_path)
pairs = read_csv(pair_path)

if (len(industry), len(states), len(pairs)) != (14, 8, 28):
    raise ValueError("Unexpected Phase 3 output row counts")

industry_total = sum(
    Decimal(row["Top100_Organisation_Count"]) for row in industry
)
state_total = sum(
    Decimal(row["Top100_Organisation_Count"]) for row in states
)
if industry_total != 100 or state_total != 100:
    raise ValueError("Top 100 organisation count does not total 100")

pair_keys = [(row["State"], row["Industry"]) for row in pairs]
if len(set(pair_keys)) != 28:
    raise ValueError("Duplicate State x Industry pair")

if any(
    row["Scope"] != "Top 100" or row["Period"] != "FY2024-25"
    for row in industry + states + pairs
):
    raise ValueError("Unexpected scope or period")

if any(
    row["Coverage"] != "Top 100 organisations only"
    for row in pairs
):
    raise ValueError("Unexpected State x Industry coverage")

highest = max(
    pairs, key=lambda row: Decimal(row["Top100_Turnover_AUD"])
)

log = f"""# NME Internal Analysis - Phase 3 Log

## Purpose

Create restricted-scope Top 100 CME context for Persona 3. These
results describe large organisations, not the full Australian CME
population or workforce shortage.

## Scripts run in order

1. `phase3_01_inspect_top100_structure.py` - identified 85 Top 100
   Master observations across nine source x metric x grain groups.
2. `phase3_02_inspect_top100_sources.py` - inspected the underlying
   industry count, industry revenue, state summary and State x Industry
   turnover source files.
3. `phase3_03_create_top100_industry_counts.py` - matched 14 detailed
   industry counts to source and exported them.
4. `phase3_04_create_top100_state_industry_turnover.py` - matched all
   28 observed State x Industry turnover values to source and exported
   them without filling missing pairs with zero.
5. `phase3_05_create_top100_state_counts.py` - matched eight state
   counts to source and exported them.

## Verified outputs

- `outputs/{industry_path.name}`: {len(industry)} industries;
  count sum {industry_total:,.0f}; SHA-256 `{sha256(industry_path)}`.
- `outputs/{state_path.name}`: {len(states)} states/territories;
  count sum {state_total:,.0f}; SHA-256 `{sha256(state_path)}`.
- `outputs/{pair_path.name}`: {len(pairs)} unique observed
  State x Industry pairs; SHA-256 `{sha256(pair_path)}`.

Each exported row retains period, scope and source references.

## Findings

- Financial Services has 39 of the Top 100 organisations and Health
  Insurance has 17 in the detailed industry count source.
- NSW has 41 of the Top 100 organisations and VIC has 20 in the state
  summary source.
- The highest observed State x Industry Top 100 turnover is
  {highest['State']} x {highest['Industry']}:
  AUD {Decimal(highest['Top100_Turnover_AUD']):,.0f}.
- The State x Industry turnover source covers 28 observed combinations
  across six states and five broad industries. Missing combinations
  were not assigned zero.

## Decisions and interpretation boundaries

1. Use the 14-row detailed industry count source as the single
   Top 100 industry-count breakdown. Do not add the five overlapping
   counts from the NME industry overview.
2. Keep Top 100 counts separate from broader CME counts in Phase 2.
3. State x Industry turnover is an economic-context measure; it is
   not an organisation count or a workforce-pressure measure.
4. The detailed industry count source and the five-industry turnover
   source use different category structures. No unvalidated industry
   crosswalk was applied.
5. Industry gross revenue, combined revenue and State x Industry
   turnover were not merged or treated as identical measures.
6. The ACT Top 100 assets-under-management value is blank in its
   source; it must not be imputed as zero.
7. These Top 100 tables cannot identify organisations actually
   affected by an occupation shortage.

## Persona 3 use

Q1 and Q3 can use these results as supplementary context on large
CME presence and economic scale. Q2 occupation risk and shortage
drivers still require external workforce evidence.

## Next phase

Translate the validated NME findings into question-specific CME-side
evidence and specify the fields, classification mapping and external
workforce data required for integration.
"""

log_path.parent.mkdir(parents=True, exist_ok=True)
log_path.write_text(log, encoding="utf-8")

print("PHASE 3 OUTPUT CHECKS: PASS")
print(f"INDUSTRY COUNT ROWS: {len(industry)}; SUM: {industry_total}")
print(f"STATE COUNT ROWS: {len(states)}; SUM: {state_total}")
print(f"OBSERVED STATE x INDUSTRY ROWS: {len(pairs)}")
print(f"LOG CREATED: {log_path}")
