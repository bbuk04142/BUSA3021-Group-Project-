from decimal import Decimal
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
output_dir = analysis_dir / "outputs"
output_path = output_dir / "phase2_wcm_australian_examples.csv"
check_script = Path(__file__).parent / "phase2_02_reconcile_australian_rows.py"

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

result = subprocess.run(
    [sys.executable, str(check_script)],
    stdout=subprocess.DEVNULL,
    stderr=subprocess.PIPE,
)
if result.returncode != 0:
    raise RuntimeError(
        "Australian source reconciliation failed:\n"
        + result.stderr.decode("utf-8", errors="replace")
    )

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    selected = [
        row for row in csv.DictReader(file)
        if row["country_standardised"].strip() == "Australia"
    ]

if len(selected) != 3:
    raise ValueError(f"Expected 3 Australian rows; found {len(selected)}")

def clean_number(value):
    value = value.strip().replace(",", "")
    if not value:
        return ""
    number = Decimal(value)
    return format(number, "f").rstrip("0").rstrip(".") if "." in format(number, "f") else format(number, "f")

fields = [
    "organisation_match_key",
    "organisation_name",
    "country_standardised",
    "economic_activity_standardised",
    "type_standardised",
    "ranking_membership",
    "turnover_rank_2023",
    "turnover_2023_usd_bn",
    "turnover_economic_data_source",
    "turnover_source_pdf_page",
    "gdp_rank_2023",
    "turnover_gdp_per_capita_2023",
    "gdp_source_standardised",
    "gdp_source_pdf_page",
    "employees_2023",
    "employee_measure_type_standardised",
    "employee_reference_date_standardised",
    "employee_data_availability_flag",
    "interpretation_scope",
]

output_rows = []
for row in sorted(selected, key=lambda item: item["organisation_name"]):
    output = {field: row.get(field, "").strip() for field in fields[:-1]}
    for field in (
        "turnover_rank_2023",
        "turnover_2023_usd_bn",
        "turnover_source_pdf_page",
        "gdp_rank_2023",
        "turnover_gdp_per_capita_2023",
        "gdp_source_pdf_page",
        "employees_2023",
    ):
        output[field] = clean_number(output[field])
    output["interpretation_scope"] = (
        "Australian organisation in WCM rankings; not a census or workforce-pressure measure"
    )
    output_rows.append(output)

output_dir.mkdir(parents=True, exist_ok=True)
with output_path.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(output_rows)

print("AUSTRALIAN SOURCE RECONCILIATION: PASS")
print(f"OUTPUT: {output_path}")
print(f"OUTPUT ROWS: {len(output_rows)}")
for row in output_rows:
    print(
        f"{row['organisation_name']} | "
        f"activity={row['economic_activity_standardised']} | "
        f"turnover_2023_usd_bn={row['turnover_2023_usd_bn']} | "
        f"employees={row['employees_2023'] or '[missing]'}"
    )
