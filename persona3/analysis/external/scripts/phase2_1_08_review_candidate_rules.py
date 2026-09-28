from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]
path = base / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"
wb = load_workbook(path, read_only=True, data_only=True)

def read_table(name):
    it = wb[name].iter_rows(values_only=True)
    for _ in range(3):
        next(it)
    headers = [str(v).strip() if v is not None else "" for v in next(it)]
    return [dict(zip(headers, row)) for row in it if any(v is not None for v in row)]

try:
    print("Q3 CANDIDATES")
    for row in read_table("Q3_Initiatives"):
        keys = [
            "ANZSCO_v13_Unit_Group", "Occupation_v13", "Candidate_Tier",
            "CME_Sector_Count", "National_In_Shortage",
            "Jurisdictions_In_Shortage", "Drivers",
            "Growth_2025_2035", "Potentially_Exposed_CME_Organisations_Context",
            "Suggested_Initiative", "Evidence_Status"
        ]
        print(" | ".join(f"{key}={row.get(key)}" for key in keys))

    print("\nSECTOR MAPPINGS")
    for row in read_table("Mappings"):
        print(" | ".join(
            f"{key}={row.get(key)}"
            for key in ["CME_Sector", "ANZSIC_Division", "Mapping_Role",
                        "Mapping_Confidence", "Mapping_Note"]
        ))
finally:
    wb.close()
