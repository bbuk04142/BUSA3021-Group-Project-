from pathlib import Path
import csv
import hashlib
import re

base = Path(__file__).resolve().parents[1]
data = base / "outputs" / "analysis"
handover = base / "handover"

tables = [
    ("Q1 sector-state comparison", data / "phase6_06_q1_sector_state_comparison.csv"),
    ("Q1 sector-occupation detail", data / "phase6_05_q1_detail_with_ivi_yoy.csv"),
    ("Occupation-state IVI", data / "phase6_03_occupation_state_ivi_yoy.csv"),
    ("Q2 occupation evidence", data / "phase6_15_q2_national_evidence_comparison.csv"),
    ("Q3 recommendation actions", data / "phase6_20_q3_recommendation_actions.csv"),
]

documents = [
    data / "phase6_08_q1_findings_and_visual_plan.md",
    handover / "Persona3_Integrated_Analysis_Summary.md",
    handover / "Persona3_PowerBI_Data_Guide.md",
]

paths = [p for _, p in tables] + documents
missing = [str(p) for p in paths if not p.is_file()]
if missing:
    raise FileNotFoundError("Required files missing:\n" + "\n".join(missing))

before = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}

for label, path in tables:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        rows = list(reader)

    if not fields or not rows:
        raise ValueError(f"Empty table: {path.name}")

    print(f"\nTABLE: {label}")
    print(f"FILE: {path.name}")
    print(f"ROWS: {len(rows)}")
    print("FIELDS:")
    for field in fields:
        print(f"  {field}")

    print("FIRST ROW — actual field values:")
    for field in fields:
        value = rows[0].get(field, "")
        print(f"  {field}: {value}")

print("\nQ1 FINDINGS AND VISUAL PLAN — FULL SOURCE TEXT")
print(documents[0].read_text(encoding="utf-8-sig"))

for path in documents[1:]:
    content = path.read_text(encoding="utf-8-sig")
    print(f"\nDOCUMENT HEADINGS: {path.name}")
    for line in content.splitlines():
        if re.match(r"^#{1,6}\s", line):
            print(line)

    if path.name == "Persona3_Integrated_Analysis_Summary.md":
        lines = content.splitlines()
        print("\nCURRENT SUMMARY END — final 35 lines:")
        print("\n".join(lines[-35:]))

changed = [
    p.name for p in paths
    if hashlib.sha256(p.read_bytes()).hexdigest() != before[p]
]
if changed:
    raise RuntimeError("Unexpected input changes: " + ", ".join(changed))

print("\nSUMMARY")
print(f"CSV TABLES PROFILED: {len(tables)}")
print(f"DOCUMENTS READ: {len(documents)}")
print("INPUT FILES CHANGED: 0")
print("HANDOVER CONTENT CHANGES: 0")
print("ISSUES: 0")
print("SUMMARY COMPLETION FIELD PROFILING: PASSED")
print("NEXT: Use these actual fields to add the sector-state comparison and occupation details to the integrated summary.")
print("BOUNDARY: This step profiles existing files. It does not approve narrative content or test Power BI measures.")
