from collections import Counter
from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1] / "raw_classmate_provided"

def read_table(workbook, sheet_name):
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

def show_counts(label, values):
    print(label)
    for value, count in Counter(str(item) for item in values).most_common():
        print(f"  {value}: {count}")

evidence_path = base / "Persona3_External_Workforce_Evidence.xlsx"
evidence = load_workbook(evidence_path, read_only=True, data_only=True)
try:
    _, q1 = read_table(evidence, "Q1_Sector")
    _, q2 = read_table(evidence, "Q2_Occupations")
    _, q3 = read_table(evidence, "Q3_Initiatives")

    print(f"Q1 SECTORS: {len(q1)}")
    for row in q1:
        print(
            f"  {row.get('CME_Sector')} | "
            f"mapping={row.get('Mapping_Confidence')} | "
            f"top_groups={row.get('Top_Occupation_Groups_Count')} | "
            f"any_state_shortage={row.get('Top_Occupation_Groups_Any_State_Shortage')} | "
            f"status={row.get('Evidence_Status')}"
        )

    print(f"\nQ2 OCCUPATIONS: {len(q2)}")
    show_counts(
        "NATIONAL SHORTAGE",
        (row.get("National_In_Shortage") for row in q2),
    )
    show_counts(
        "SECTOR COUNT",
        (row.get("CME_Sector_Count") for row in q2),
    )
    shortage_rows = [
        row for row in q2
        if row.get("National_In_Shortage") is True
    ]
    show_counts(
        "DRIVERS AMONG NATIONAL SHORTAGE ROWS",
        (row.get("Drivers") for row in shortage_rows),
    )
    print("NATIONAL SHORTAGE ROWS LINKED TO MULTIPLE SECTORS:")
    for row in shortage_rows:
        if (row.get("CME_Sector_Count") or 0) >= 2:
            print(
                f"  {row.get('ANZSCO_v13_Unit_Group')} | "
                f"{row.get('Occupation_v13')} | "
                f"sectors={row.get('CME_Sectors')} | "
                f"driver={row.get('Drivers')}"
            )

    print(f"\nQ3 CANDIDATES: {len(q3)}")
    show_counts(
        "CANDIDATE TIERS",
        (row.get("Candidate_Tier") for row in q3),
    )

finally:
    evidence.close()

gap_path = base / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
gap_workbook = load_workbook(gap_path, read_only=True, data_only=True)
try:
    headers, gaps = read_table(gap_workbook, "Gap Register")
    print(f"\nGAP REGISTER: {len(gaps)} rows")
    print("COLUMNS:", " | ".join(headers))
    for index, row in enumerate(gaps, start=1):
        parts = [
            f"{key}={str(value)[:130]}"
            for key, value in row.items()
            if key and value is not None
        ]
        print(f"  GAP {index}: " + " | ".join(parts)[:550])
finally:
    gap_workbook.close()
