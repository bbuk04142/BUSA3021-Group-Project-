import csv
import hashlib
import re
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
handover = analysis / "handover"

summary_path = handover / "Persona3_Integrated_Analysis_Summary.md"
guide_path = handover / "Persona3_PowerBI_Data_Guide.md"

specs = [
    ("Dim_Sector.csv", ["CME_Sector"], 5),
    ("Dim_State.csv", ["State"], 8),
    ("Bridge_Sector_Occupation.csv",
     ["CME_Sector", "ANZSCO_v13_Unit_Group"], 60),
    ("Bridge_Action_Occupation.csv",
     ["Recommendation_ID", "ANZSCO_v13_Unit_Group"], 18),
]
paths = [summary_path, guide_path] + [
    handover / "powerbi_data" / name for name, _, _ in specs
]
for path in paths:
    if not path.is_file():
        raise FileNotFoundError(path)

before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in paths
}
summary = summary_path.read_text(encoding="utf-8-sig")
guide = guide_path.read_text(encoding="utf-8-sig")

summary_sections = [
    "## Q1 — Which sectors and states show workforce pressure?",
    "## Q2 — Which occupations create cross-sector risk, and why?",
    "## Q3 — Which priority partnerships should BCCM pursue?",
    "## How the three answers connect",
    "## Proposed BCCM actions and decision gates",
    "## Interpretation limits",
    "## WCM treatment",
    "## Data and validation basis",
    "## How the files were prepared and analysed",
    "## Evidence files for the team",
]
guide_sections = [
    "## Data tables",
    "## Proposed model",
    "## Data types and aggregation",
    "## Page specifications",
    "## Minimum implementation checks",
    "## Prepared connection files and implementation instructions",
]

for label, text, headings in [
    ("Summary", summary, summary_sections),
    ("Guide", guide, guide_sections),
]:
    lines = text.splitlines()
    for heading in headings:
        if lines.count(heading) != 1:
            raise ValueError(f"{label}: missing or duplicate section {heading}")
    if "\ufffd" in text:
        raise ValueError(f"{label}: Unicode replacement character found")
    print(f"{label.upper()} REQUIRED SECTIONS: {len(headings)} | PASSED")

for action_id in ["Q3-A01", "Q3-A02", "Q3-A03", "Q3-A04", "Q3-A05"]:
    if summary.splitlines().count(f"### {action_id}") != 1:
        raise ValueError(f"Missing or duplicate action section: {action_id}")

if "Status: INTEGRATED_DRAFT_PENDING_CONTENT_REVIEW." not in summary:
    raise ValueError("Unexpected summary review status")
if "Power BI implementation and validation: PENDING." not in summary:
    raise ValueError("Unexpected summary Power BI status")
if "MODEL_SPECIFICATION_PENDING_IMPLEMENTATION_AND_TESTING" not in guide:
    raise ValueError("Unexpected guide implementation status")
if "bridge CSVs\nhave not been produced by this step" in guide:
    raise ValueError("Stale bridge readiness statement")
if "have not yet been implemented or tested in Power BI" not in guide:
    raise ValueError("Power BI execution boundary missing")

print("\nCONNECTION CSV CHECKS")
tables = {}
for name, keys, expected in specs:
    path = handover / "powerbi_data" / name
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        rows = list(reader)
    if len(headers) != len(set(headers)) or not set(keys).issubset(headers):
        raise ValueError(f"Invalid headers: {name}")
    if any(None in row or any(value is None for value in row.values())
           for row in rows):
        raise ValueError(f"Malformed CSV: {name}")
    values = [tuple(row[key] for key in keys) for row in rows]
    if len(rows) != expected or len(set(values)) != expected:
        raise ValueError(f"Row count or uniqueness failed: {name}")
    if any(any(not value.strip() for value in key) for key in values):
        raise ValueError(f"Blank keys: {name}")
    tables[name] = rows
    print(f"  {name}: PASSED | rows={len(rows)}")

sectors = {row["CME_Sector"] for row in tables["Dim_Sector.csv"]}
if any(row["CME_Sector"] not in sectors
       for row in tables["Bridge_Sector_Occupation.csv"]):
    raise ValueError("Bridge contains an unknown sector")

print("\nLOCAL DOCUMENT LINKS")
link_count = 0
for path, text in [(summary_path, summary), (guide_path, guide)]:
    for target in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
        if target.startswith(("http://", "https://", "#")):
            continue
        if not (path.parent / target).resolve().is_file():
            raise FileNotFoundError(f"{path.name}: broken link {target}")
        link_count += 1
print(f"EXISTING LOCAL FILE LINKS: {link_count}")
print(
    "PORTABILITY: Documents link to analysis files and logs outside handover. "
    "Sharing only the handover folder will not include those linked sources. "
    "Use the repository structure or include the referenced sources in a later package."
)

for path, digest in before.items():
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Handover file changed: {path.name}")

print("\nPACKAGE CHECK SUMMARY")
print("HANDOVER DOCUMENTS CHECKED: 2")
print("CONNECTION CSV FILES CHECKED: 4")
print("ACTION SECTIONS CHECKED: 5")
print("FILE LINKS: PASSED")
print("REVIEW AND IMPLEMENTATION STATUSES: PASSED")
print("HANDOVER FILES CHANGED: 0")
print("ISSUES: 0")
print("HANDOVER STRUCTURE AND LINK REVIEW: PASSED")
print("FINAL NARRATIVE CONTENT REVIEW: PENDING")
print("POWER BI EXECUTION AND VISUAL VALIDATION: PENDING")
print(
    "BOUNDARY: Checks package structure, link existence, selected CSV keys "
    "and status statements. It does not approve every narrative statement, "
    "verify task-rubric coverage or execute Power BI."
)

print("\n===== CURRENT INTEGRATED SUMMARY FOR CONTENT REVIEW =====\n")
print(summary.rstrip())
