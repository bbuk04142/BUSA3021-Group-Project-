from decimal import Decimal, InvalidOperation
from pathlib import Path
import csv

# Script location: persona3/analysis/WCM_internal/scripts/
persona_dir = Path(__file__).resolve().parents[3]
wcm_dir = persona_dir / "WCM"
master_path = (
    wcm_dir / "analysis_package" / "data"
    / "wcm_persona3_analysis_master.csv"
)
turnover_path = wcm_dir / "cleaned_data" / "wcm_top300_turnover_cleaned.csv"
gdp_path = (
    wcm_dir / "cleaned_data"
    / "wcm_top300_turnover_gdp_per_capita_cleaned.csv"
)

def read_rows(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

def australian_by_key(rows, label):
    selected = [
        row for row in rows
        if row["country_standardised"].strip() == "Australia"
    ]
    indexed = {}
    for row in selected:
        key = row["organisation_match_key"].strip()
        if not key or key in indexed:
            raise ValueError(f"{label}: blank or duplicate Australian key: {key}")
        indexed[key] = row
    return indexed

def number(value):
    cleaned = value.strip().replace(",", "")
    if not cleaned:
        return None
    try:
        return Decimal(cleaned)
    except InvalidOperation as error:
        raise ValueError(f"Invalid numeric value: {value!r}") from error

master = australian_by_key(read_rows(master_path), "Master")
turnover = australian_by_key(read_rows(turnover_path), "Turnover source")
gdp = australian_by_key(read_rows(gdp_path), "GDP source")

if not (len(master) == 3 and set(master) == set(turnover) == set(gdp)):
    raise ValueError(
        "Australian organisation keys do not match across the three files."
    )

turnover_fields = {
    "turnover_rank_2023": "rank_2023",
    "turnover_rank_2021": "rank_2021",
    "turnover_2023_usd_bn": "turnover_2023_usd_bn",
    "employees_2023": "employees_2023",
    "employee_reference_date_raw": "employee_reference_date",
    "employee_reference_date_standardised": "employee_reference_date_standardised",
    "employee_measure_type_standardised": "employee_measure_type_standardised",
    "employee_data_source_standardised": "employee_data_source_standardised",
    "employee_data_availability_flag": "employee_data_availability_flag",
    "turnover_economic_data_source": "economic_data_source",
    "turnover_source_quality_flag": "source_quality_flag",
    "turnover_source_pdf_page": "source_pdf_page",
}
gdp_fields = {
    "gdp_rank_2023": "rank_2023",
    "gdp_rank_2021": "rank_2021",
    "turnover_gdp_per_capita_2023": "turnover_gdp_per_capita_2023",
    "gdp_source_standardised": "source_standardised",
    "gdp_economic_activity_quality_flag": "economic_activity_quality_flag",
    "gdp_source_quality_flag": "source_quality_flag",
    "gdp_source_pdf_page": "source_pdf_page",
}
shared_fields = (
    "country_standardised",
    "economic_activity_standardised",
    "type_standardised",
)
numeric_fields = {
    "turnover_rank_2023", "turnover_rank_2021",
    "turnover_2023_usd_bn", "employees_2023",
    "turnover_source_pdf_page", "gdp_rank_2023",
    "gdp_rank_2021", "turnover_gdp_per_capita_2023",
    "gdp_source_pdf_page",
}
checks = 0

for key in sorted(master):
    m, t, g = master[key], turnover[key], gdp[key]
    if m["ranking_membership"].strip() != "BOTH":
        raise ValueError(f"{key}: expected BOTH ranking membership")

    for source_label, source_row, mapping in (
        ("turnover", t, turnover_fields),
        ("GDP", g, gdp_fields),
    ):
        for master_field, source_field in mapping.items():
            left = m[master_field].strip()
            right = source_row[source_field].strip()
            equal = (
                number(left) == number(right)
                if master_field in numeric_fields
                else left == right
            )
            if not equal:
                raise ValueError(
                    f"{key}: {source_label} {master_field} mismatch: "
                    f"Master={left!r}, source={right!r}"
                )
            checks += 1

        for field in shared_fields:
            if m[field].strip() != source_row[field].strip():
                raise ValueError(
                    f"{key}: {source_label} {field} mismatch"
                )
            checks += 1

    print(
        f"PASS: {m['organisation_name']} | "
        f"turnover rank={number(m['turnover_rank_2023'])} | "
        f"GDP ranking rank={number(m['gdp_rank_2023'])} | "
        f"employees={m['employees_2023'] or '[missing]'}"
    )

print(f"\nAUSTRALIAN RECONCILIATION: PASS - {checks} field comparisons")
print("Three Australian organisations matched across Master and cleaned CSVs.")
print("No files were modified.")
