from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]
targets = {"2254", "7211", "7331"}

def code(value):
    if value is None:
        return ""
    return str(value).strip().removesuffix(".0")

def table_rows(workbook, sheet_name):
    rows = workbook[sheet_name].iter_rows(values_only=True)
    for _ in range(3):
        next(rows)
    headers = [
        str(value).strip() if value is not None else ""
        for value in next(rows)
    ]
    return headers, [
        dict(zip(headers, values))
        for values in rows
        if any(value is not None for value in values)
    ]

evidence_path = (
    base / "raw_classmate_provided" /
    "Persona3_External_Workforce_Evidence.xlsx"
)
workbook = load_workbook(evidence_path, read_only=True, data_only=True)
try:
    _, rows = table_rows(workbook, "Q2_Occupations")
    print("CLASSMATE Q2_OCCUPATIONS")
    for row in rows:
        if code(row.get("ANZSCO_v13_Unit_Group")) not in targets:
            continue
        for key in (
            "ANZSCO_v13_Unit_Group", "Occupation_v13",
            "National_In_Shortage", "National_Ratings",
            "Jurisdictions_In_Shortage", "Shortage_Jurisdictions",
            "Crosswalk_Type", "Crosswalk_Confidence", "Evidence_Status",
        ):
            print(f"  {key}: {row.get(key)!r}")
        print()
finally:
    workbook.close()

gap_path = (
    base / "raw_classmate_provided" /
    "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
)
workbook = load_workbook(gap_path, read_only=True, data_only=True)
try:
    headers, rows = table_rows(workbook, "Q2 Occupation State")
    print("CLASSMATE Q2 OCCUPATION STATE")
    print("RELEVANT COLUMNS:", " | ".join(
        key for key in headers
        if any(word in key.lower() for word in (
            "anzsco", "state", "rating", "shortage", "crosswalk"
        ))
    ))
    for row in rows:
        if code(row.get("ANZSCO_v13_Unit_Group")) not in targets:
            continue
        print(
            f"  code={row.get('ANZSCO_v13_Unit_Group')!r} | "
            f"state={row.get('State')!r} | "
            f"mapped_2022={row.get('ANZSCO_2022_Unit_Groups')!r} | "
            f"state_shortage={row.get('State_In_Shortage')!r} | "
            f"national_shortage={row.get('National_In_Shortage')!r}"
        )
finally:
    workbook.close()

official_path = (
    base / "raw_official_spotcheck" /
    "2025_Unit_Group_Shortage_List_4_digit_ANZSCO.xlsx"
)
workbook = load_workbook(official_path, read_only=True, data_only=True)
try:
    worksheet = workbook["2025 Unit group Shortage List"]
    print("\nOFFICIAL OSL HEADERS")
    for row_number in (7, 8, 9, 10):
        values = [
            f"C{index}={value!r}"
            for index, value in enumerate(
                next(worksheet.iter_rows(
                    min_row=row_number,
                    max_row=row_number,
                    values_only=True
                )),
                start=1
            )
            if value is not None
        ]
        print(f"  R{row_number}: " + " | ".join(values[:15]))

    print("OFFICIAL OSL TARGETS")
    for row_number, values in enumerate(
        worksheet.iter_rows(values_only=True), start=1
    ):
        if code(values[0] if values else None) not in targets:
            continue
        print(
            f"  R{row_number}: " +
            " | ".join(
                f"C{index}={value!r}"
                for index, value in enumerate(values[:11], start=1)
            )
        )
finally:
    workbook.close()
