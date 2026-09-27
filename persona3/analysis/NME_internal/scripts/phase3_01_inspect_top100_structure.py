from collections import defaultdict
from pathlib import Path
import csv

# Phase 3, Step 01: inspect Top 100 source, metric and grain structure.
# Script location: persona3/analysis/NME_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
master_path = (
    persona_dir / "NME" / "analysis_package"
    / "NME_Persona3_Internal_Analysis_Master.csv"
)

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

top100 = [row for row in rows if row["Scope"].strip() == "Top 100"]
groups = defaultdict(list)

for row in top100:
    key = (
        row["Source_Dataset"].strip(),
        row["Metric"].strip(),
        row["Record_Level"].strip(),
        row["Period"].strip(),
        row["Unit"].strip(),
    )
    groups[key].append(row)

print(f"MASTER ROWS: {len(rows)}")
print(f"TOP 100 ROWS: {len(top100)}")
print(f"TOP 100 SOURCE × METRIC × GRAIN GROUPS: {len(groups)}")

for key in sorted(groups):
    source, metric, level, period, unit = key
    members = groups[key]

    industries = sorted({
        row["Industry"].strip()
        for row in members if row["Industry"].strip()
    })
    states = sorted({
        row["State"].strip()
        for row in members if row["State"].strip()
    })
    combinations = sorted({
        (row["State"].strip(), row["Industry"].strip())
        for row in members
        if row["State"].strip() and row["Industry"].strip()
    })

    print(f"\n{'=' * 80}")
    print(f"SOURCE: {source}")
    print(f"METRIC: {metric}")
    print(f"GRAIN: {level} | PERIOD: {period} | UNIT: {unit}")
    print(f"ROWS: {len(members)}")
    print(f"INDUSTRIES ({len(industries)}): {', '.join(industries) or '[none]'}")
    print(f"STATES ({len(states)}): {', '.join(states) or '[none]'}")

    if combinations:
        print("STATE x INDUSTRY COMBINATIONS:")
        for state, industry in combinations:
            print(f"  {state} | {industry}")

print("\nNo Top 100 values have been summed or merged.")
