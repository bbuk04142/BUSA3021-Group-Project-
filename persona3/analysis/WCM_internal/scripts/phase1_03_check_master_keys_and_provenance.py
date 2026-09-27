from collections import Counter
from pathlib import Path
import csv

# Script location: persona3/analysis/WCM_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
master_path = (
    persona_dir / "WCM" / "analysis_package" / "data"
    / "wcm_persona3_analysis_master.csv"
)

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

if not rows:
    raise ValueError("WCM Master contains no data rows.")

keys = Counter(row["organisation_match_key"].strip() for row in rows)
duplicate_keys = {
    key: count for key, count in keys.items() if count > 1
}

print(f"MASTER ROWS: {len(rows)}")
print(f"UNIQUE ORGANISATION KEYS: {len(keys)}")
print(f"DUPLICATE ORGANISATION KEYS: {duplicate_keys}")

for rank_field in ("turnover_rank_2023", "gdp_rank_2023"):
    ranks = [row[rank_field].strip() for row in rows if row[rank_field].strip()]
    duplicates = {
        rank: count
        for rank, count in Counter(ranks).items()
        if count > 1
    }
    print(f"\n{rank_field}:")
    print(f"  NON-BLANK ROWS: {len(ranks)}")
    print(f"  UNIQUE RANK VALUES: {len(set(ranks))}")
    print(f"  DUPLICATE RANK VALUES: {duplicates}")

print("\nRANKING MEMBERSHIP × DATA AVAILABILITY:")
for membership in sorted(set(row["ranking_membership"].strip() for row in rows)):
    group = [
        row for row in rows
        if row["ranking_membership"].strip() == membership
    ]
    print(
        f"  {membership}: rows={len(group)}, "
        f"turnover={sum(bool(row['turnover_2023_usd_bn'].strip()) for row in group)}, "
        f"gdp_metric={sum(bool(row['turnover_gdp_per_capita_2023'].strip()) for row in group)}, "
        f"employees={sum(bool(row['employees_2023'].strip()) for row in group)}"
    )

print("\nAUSTRALIAN ROW PROVENANCE:")
for row in rows:
    if row["country_standardised"].strip().casefold() != "australia":
        continue
    print(f"\n  ORGANISATION: {row['organisation_name']}")
    for field in (
        "organisation_match_key",
        "turnover_rank_2023",
        "turnover_2023_usd_bn",
        "turnover_economic_data_source",
        "turnover_source_quality_flag",
        "turnover_source_pdf_page",
        "gdp_rank_2023",
        "turnover_gdp_per_capita_2023",
        "gdp_source_standardised",
        "gdp_source_quality_flag",
        "gdp_source_pdf_page",
        "employees_2023",
        "employee_measure_type_standardised",
        "employee_reference_date_raw",
        "employee_reference_date_standardised",
        "employee_reference_date_quality_flag",
        "employee_data_source_standardised",
    ):
        print(f"    {field}: {row[field].strip() or '[blank]'}")

if duplicate_keys:
    raise ValueError("Organisation keys are not unique.")

print("\nKEY CHECK: PASS")
