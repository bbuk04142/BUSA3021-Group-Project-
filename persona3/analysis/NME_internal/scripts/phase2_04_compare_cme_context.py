from decimal import Decimal
from pathlib import Path
import csv

# Phase 2, Step 04: compare metrics within each valid analytical grain.
# Script location: persona3/analysis/NME_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
output_dir = analysis_dir / "outputs"

datasets = (
    (
        "INDUSTRY: five categories in the NME industry overview",
        output_dir / "phase2_industry_cme_context.csv",
        "Industry",
        5,
        "NME industry overview",
    ),
    (
        "STATE: eight states and territories in the NME state overview",
        output_dir / "phase2_state_cme_context.csv",
        "State",
        8,
        "NME state overview",
    ),
)

metrics = (
    ("Total_CME_Organisations", "organisations"),
    ("Combined_Turnover_AUD", "AUD turnover"),
    ("Combined_Assets_AUD", "AUD assets"),
    ("Direct_Employment_Persons", "persons employed"),
)

for title, path, label_column, expected_rows, expected_scope in datasets:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    if len(rows) != expected_rows:
        raise ValueError(f"Unexpected row count in {path.name}")

    labels = [row[label_column].strip() for row in rows]
    if len(set(labels)) != len(labels) or any(not label for label in labels):
        raise ValueError(f"Duplicate or blank labels in {path.name}")

    if any(
        row["Scope"].strip() != expected_scope
        or row["Period"].strip() != "FY2024-25"
        for row in rows
    ):
        raise ValueError(f"Unexpected scope or period in {path.name}")

    print(f"\n{'=' * 80}")
    print(title)

    for metric, unit in metrics:
        ranked = sorted(
            rows,
            key=lambda row: (-Decimal(row[metric]), row[label_column])
        )
        print(f"\n{metric} ({unit}), highest to lowest:")

        for rank, row in enumerate(ranked, start=1):
            value = Decimal(row[metric])
            print(f"  {rank:>2}. {row[label_column]}: {value:,.0f}")

print("\nINTERPRETATION: These rankings describe CME scale and economic context.")
print("They do not rank occupation shortages or workforce pressure.")
