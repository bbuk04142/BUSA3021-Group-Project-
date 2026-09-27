from pathlib import Path
import csv

# Phase 4, Step 01: inspect dimensions available for Persona 3 integration.
# Script location: persona3/analysis/NME_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
output_dir = analysis_dir / "outputs"

files = {
    "broader_industry": output_dir / "phase2_industry_cme_context.csv",
    "broader_state": output_dir / "phase2_state_cme_context.csv",
    "top100_industry": output_dir / "phase3_top100_industry_counts.csv",
    "top100_state": output_dir / "phase3_top100_state_counts.csv",
    "top100_state_industry": (
        output_dir / "phase3_top100_state_industry_turnover.csv"
    ),
}

data = {}
for name, path in files.items():
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        data[name] = list(csv.DictReader(file))
    if not data[name]:
        raise ValueError(f"Empty dataset: {path}")

broader_industries = {
    row["Industry"] for row in data["broader_industry"]
}
top100_industries = {
    row["Industry"] for row in data["top100_industry"]
}
pair_industries = {
    row["Industry"] for row in data["top100_state_industry"]
}

broader_states = {row["State"] for row in data["broader_state"]}
top100_states = {row["State"] for row in data["top100_state"]}
pair_states = {row["State"] for row in data["top100_state_industry"]}

print("DATASETS:")
for name, path in files.items():
    print(f"  {name}: {len(data[name])} rows | {path.name}")

print("\nINDUSTRY LABELS:")
print("  Broader industry overview:")
for label in sorted(broader_industries):
    print(f"    {label}")

print("  Detailed Top 100 industry count:")
for label in sorted(top100_industries):
    print(f"    {label}")

print("  Exact label overlap:")
for label in sorted(broader_industries & top100_industries):
    print(f"    {label}")

print("  Top 100 State x Industry turnover labels:")
for label in sorted(pair_industries):
    print(f"    {label}")

print("\nSTATE CODES:")
print(f"  Broader state overview: {', '.join(sorted(broader_states))}")
print(f"  Top 100 state count: {', '.join(sorted(top100_states))}")
print(f"  Top 100 State x Industry turnover: "
      f"{', '.join(sorted(pair_states))}")

print("\nMISSING DIMENSIONS IN THESE NME OUTPUTS:")
print("  Occupation code/name, shortage status/severity,")
print("  projected demand, shortage drivers, and organisation-level")
print("  occupation employment are not present.")

print("\nExact text overlap is diagnostic only; it is not a")
print("validated cross-source industry classification mapping.")
