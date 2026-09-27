from decimal import Decimal
from pathlib import Path
import csv
import hashlib

# Phase 2, Step 05: verify outputs and write the team process log.
# Script location: persona3/analysis/NME_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
output_dir = analysis_dir / "outputs"
log_path = analysis_dir / "logs" / "02_NME_Internal_Analysis_Phase2_Log.md"

industry_path = output_dir / "phase2_industry_cme_context.csv"
state_path = output_dir / "phase2_state_cme_context.csv"

if log_path.exists():
    raise FileExistsError(f"Log already exists: {log_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

industry = read_csv(industry_path)
states = read_csv(state_path)

metrics = (
    "Total_CME_Organisations",
    "Combined_Turnover_AUD",
    "Combined_Assets_AUD",
    "Direct_Employment_Persons",
)

for label, rows, expected_count, expected_scope, key in (
    ("industry", industry, 5, "NME industry overview", "Industry"),
    ("state", states, 8, "NME state overview", "State"),
):
    if len(rows) != expected_count:
        raise ValueError(f"Unexpected {label} row count")
    if len({row[key] for row in rows}) != expected_count:
        raise ValueError(f"Duplicate {label} key")
    for row in rows:
        if row["Scope"] != expected_scope or row["Period"] != "FY2024-25":
            raise ValueError(f"Scope or period mismatch in {label}")
        for metric in metrics:
            if Decimal(row[metric]) < 0:
                raise ValueError(f"Negative {metric} in {label}")

def leader(rows, key, metric):
    maximum = max(Decimal(row[metric]) for row in rows)
    winners = sorted(
        row[key] for row in rows if Decimal(row[metric]) == maximum
    )
    return ", ".join(winners), maximum

industry_org = leader(industry, "Industry", "Total_CME_Organisations")
industry_turnover = leader(industry, "Industry", "Combined_Turnover_AUD")
industry_assets = leader(industry, "Industry", "Combined_Assets_AUD")
industry_employment = leader(industry, "Industry", "Direct_Employment_Persons")

state_org = leader(states, "State", "Total_CME_Organisations")
state_turnover = leader(states, "State", "Combined_Turnover_AUD")
state_assets = leader(states, "State", "Combined_Assets_AUD")
state_employment = leader(states, "State", "Direct_Employment_Persons")

sa = next(row for row in states if row["State"] == "SA")
wa = next(row for row in states if row["State"] == "WA")
if sa["Total_CME_Organisations"] != wa["Total_CME_Organisations"]:
    raise ValueError("Expected SA/WA organisation-count tie not found")

log = f"""# NME Internal Analysis - Phase 2 Log

## Purpose

Produce separate industry-level and state-level CME scale and economic
context for Persona 3 Q1 and Q3. This phase does not measure occupation
shortages or workforce pressure.

## Scripts run in order

1. `phase2_01_inspect_industry_context.py` - confirmed that five
   industries each have four comparable Master metrics under the same
   source, scope and FY2024-25 period.
2. `phase2_02_create_industry_context.py` - reconciled 20 Master values
   to `nme_industry_overview_2024_25.csv` and exported five rows.
3. `phase2_03_create_state_context.py` - reconciled 32 Master values
   to `nme_state_overview_2024_25.csv` and exported eight rows.
4. `phase2_04_compare_cme_context.py` - ranked each metric separately
   within its own analytical grain.

## Validated outputs

- `outputs/{industry_path.name}`: {len(industry)} industry rows;
  20 Master-to-source values matched.
  SHA-256: `{sha256(industry_path)}`
- `outputs/{state_path.name}`: {len(states)} state/territory rows;
  32 Master-to-source values matched.
  SHA-256: `{sha256(state_path)}`

Both outputs retain scope, period, source dataset, source row, source
page and Master record IDs. Values are in their original units:
organisations, AUD and persons.

## Findings within the reported scope

- The highest organisation count among the five reported industries
  is {industry_org[0]} ({industry_org[1]:,.0f}).
- The highest industry turnover is {industry_turnover[0]}
  (AUD {industry_turnover[1]:,.0f}).
- The highest industry assets are in {industry_assets[0]}
  (AUD {industry_assets[1]:,.0f}).
- The highest industry direct employment is in
  {industry_employment[0]} ({industry_employment[1]:,.0f} persons).
- {state_org[0]} has the highest state-level organisation count
  ({state_org[1]:,.0f}), turnover (AUD {state_turnover[1]:,.0f}),
  assets (AUD {state_assets[1]:,.0f}) and direct employment
  ({state_employment[1]:,.0f} persons).
- SA and WA each have {Decimal(sa['Total_CME_Organisations']):,.0f}
  organisations in the state overview, while their turnover differs.
  Ties in organisation count must be labelled as ties.

## Analytical boundaries and decisions

1. The five industry categories are the coverage of the industry
   overview source. Do not describe them as a complete breakdown of
   all Australian CMEs.
2. Keep industry and state outputs separate. They are different
   aggregations and must not be joined into State x Industry rows.
3. Do not combine or rank unlike metrics through an unsupported
   composite score.
4. Direct employment is workforce scale context, not evidence of
   shortage, recruitment difficulty or projected demand.
5. These results inform which CME industries and states warrant
   examination when external workforce evidence becomes available.
   They do not establish workforce-priority rankings.

## Next phase

Inspect Top 100 industry and State x Industry evidence separately,
preserving its restricted scope and the source-specific industry
classifications.
"""

log_path.parent.mkdir(parents=True, exist_ok=True)
log_path.write_text(log, encoding="utf-8")

print("PHASE 2 OUTPUT CHECKS: PASS")
print(f"INDUSTRY ROWS: {len(industry)}")
print(f"STATE ROWS: {len(states)}")
print(f"LOG CREATED: {log_path}")
