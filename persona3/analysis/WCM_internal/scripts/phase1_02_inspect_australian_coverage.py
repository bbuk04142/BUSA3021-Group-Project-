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

countries = Counter(row["country_standardised"].strip() for row in rows)
print(f"MASTER ROWS: {len(rows)}")
print(f"DISTINCT COUNTRY LABELS: {len(countries)}")
print("\nCOUNTRY LABELS CONTAINING 'AUSTRAL':")
matches = {
    country: count
    for country, count in countries.items()
    if "austral" in country.casefold()
}
for country, count in sorted(matches.items()):
    print(f"  {country}: {count}")
if not matches:
    print("  [none]")

australian_rows = [
    row for row in rows
    if "austral" in row["country_standardised"].casefold()
]
print(f"\nAUSTRALIAN MASTER ROWS: {len(australian_rows)}")
print("RANKING MEMBERSHIP:", dict(sorted(Counter(
    row["ranking_membership"].strip() for row in australian_rows
).items())))
print("ECONOMIC ACTIVITY:", dict(sorted(Counter(
    row["economic_activity_standardised"].strip()
    for row in australian_rows
).items())))

for field in (
    "turnover_2023_usd_bn",
    "employees_2023",
    "turnover_gdp_per_capita_2023",
):
    count = sum(bool(row[field].strip()) for row in australian_rows)
    print(f"{field} PRESENT: {count}/{len(australian_rows)}")

print("\nAUSTRALIAN ORGANISATION ROWS:")
for row in sorted(australian_rows, key=lambda item: item["organisation_name"]):
    print(
        f"  {row['organisation_name']} | "
        f"activity={row['economic_activity_standardised']} | "
        f"membership={row['ranking_membership']} | "
        f"turnover_rank={row['turnover_rank_2023'] or '[blank]'} | "
        f"turnover_usd_bn={row['turnover_2023_usd_bn'] or '[blank]'} | "
        f"employees={row['employees_2023'] or '[blank]'} | "
        f"employee_measure={row['employee_measure_type_standardised'] or '[blank]'} | "
        f"employee_date={row['employee_reference_date_standardised'] or '[blank]'}"
    )

print("\nThese are ranked WCM organisations, not a census of Australian CMEs.")
