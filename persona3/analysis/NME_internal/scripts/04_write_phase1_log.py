from pathlib import Path
import csv
import hashlib

# Script location: persona3/analysis/NME_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
analysis_dir = Path(__file__).resolve().parents[1]
package_dir = persona_dir / "NME" / "analysis_package"

master_path = package_dir / "NME_Persona3_Internal_Analysis_Master.csv"
industry_path = package_dir / "core_sources" / "nme_industry_overview_2024_25.csv"
state_path = package_dir / "core_sources" / "nme_state_overview_2024_25.csv"
top100_path = package_dir / "core_sources" / "nme_top100_industry_count_2024_25.csv"
log_path = analysis_dir / "logs" / "01_NME_Internal_Analysis_Phase1_Log.md"

if log_path.exists():
    raise FileExistsError(f"Log already exists: {log_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

master = read_csv(master_path)
industry = read_csv(industry_path)
states = read_csv(state_path)
top100 = read_csv(top100_path)

industry_count = sum(int(row["Total_Organisations"]) for row in industry)
state_count = sum(int(row["Total_CME_Count"]) for row in states)
top100_count = sum(int(row["Organisation_Count"]) for row in top100)

checks = {
    "Master rows": (len(master), 138),
    "Industry overview rows": (len(industry), 5),
    "State overview rows": (len(states), 8),
    "Top 100 industry rows": (len(top100), 14),
    "Industry overview organisation sum": (industry_count, 386),
    "State overview organisation sum": (state_count, 1810),
    "Top 100 industry organisation sum": (top100_count, 100),
}

for name, (actual, expected) in checks.items():
    if actual != expected:
        raise ValueError(f"{name}: expected {expected}, found {actual}")

sources = [
    ("Master", master_path),
    ("Industry overview", industry_path),
    ("State overview", state_path),
    ("Top 100 industry count", top100_path),
]

source_lines = "\n".join(
    f"- `{name}`: `persona3/{path.relative_to(persona_dir).as_posix()}`; "
    f"SHA-256 `{file_hash(path)}`"
    for name, path in sources
)

log = f"""# NME Internal Analysis - Phase 1 Log

## Purpose

Identify which validated NME Master observations can support Persona 3
before calculating analytical comparisons. This phase does not repeat
the completed extraction, validation or feasibility assessment.

## Scripts run

1. `01_inspect_master_for_analysis.py` - inspected Master columns and
   Metric x Record_Level x Scope x Period combinations.
2. `02_inspect_organisation_counts.py` - inspected organisation-count
   observations and their source references.
3. `03_inspect_count_source_tables.py` - inspected three underlying
   structured source tables.

## Inputs and reproducibility

{source_lines}

## Verified results

- Master: {len(master)} observations, 17 columns, and 17 distinct
  Metric x Record_Level x Scope x Period combinations.
- Industry overview: {len(industry)} industry rows; organisation-count
  sum across these five rows: {industry_count:,}.
- State overview: {len(states)} state/territory rows; organisation-count
  sum across these eight rows: {state_count:,}.
- Separate Top 100 industry count table: {len(top100)} rows;
  organisation-count sum: {top100_count:,}.
- The Master contains no total-CME organisation-count observations at
  State x Industry grain. Its 28 State x Industry observations are
  Top 100 turnover values.

## Analysis decisions

1. Keep National, State, Industry and State x Industry grains separate.
2. Treat the five-industry overview as the five reported industry
   categories in that source. Do not label its sum of {industry_count:,}
   as the total Australian CME population.
3. Use the eight-row state overview for state-level CME organisation
   counts. Do not treat its sum of {state_count:,} as a denominator for
   the five-industry breakdown without further evidence of matching
   coverage.
4. Use `nme_top100_industry_count_2024_25.csv` as the single detailed
   source for Top 100 industry counts. Do not add its 14 rows to the five
   Top 100 counts repeated in the industry overview.
5. Do not infer State x Industry CME organisation counts from separate
   state and industry totals or from Top 100 turnover.
6. Do not automatically equate combined industry labels such as
   `Agribusiness and Fisheries` with detailed labels such as
   `Agribusiness` and `Fishing`.
7. Organisation count, turnover, assets and employment describe CME
   scale or context. They do not establish occupation shortages or the
   number of organisations actually affected by a shortage.

## Persona 3 relevance

- Q1: industry and state CME context can be analysed separately;
  combined workforce pressure needs external shortage and projection data.
- Q2: NME industry labels provide context for later mapping, but
  occupation risk and shortage drivers need external workforce data.
- Q3: state and industry CME scale can inform later prioritisation;
  actual affected-organisation counts cannot be claimed from NME alone.

## Next phase

Analyse CME scale and economic context within each valid grain and
scope, recording the source and interpretation of each output.
"""

log_path.parent.mkdir(parents=True, exist_ok=True)
log_path.write_text(log, encoding="utf-8")

print("PHASE 1 CHECKS: PASS")
for name, (actual, _) in checks.items():
    print(f"  {name}: {actual}")
print(f"LOG CREATED: {log_path}")
