import csv
from collections import Counter, defaultdict
from pathlib import Path

external = Path(__file__).resolve().parents[1]
prepared = external / "outputs/prepared"

def load(name):
    with (prepared / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

summary = load("phase5_4_q2_occupation_summary.csv")
q2 = load("phase4_2_q2_occupation_state_ivi.csv")
ivi = load("phase4_1_ivi_occupation_state.csv")
links = load("phase4_3_sector_occupation_link_review.csv")

issues = []
summary_by_code = {r["ANZSCO_v13_Unit_Group"]: r for r in summary}
q2_by_code = defaultdict(list)
links_by_code = defaultdict(list)
for row in q2:
    q2_by_code[row["ANZSCO_v13_Unit_Group"]].append(row)
for row in links:
    links_by_code[row["ANZSCO_v13_Unit_Group"]].append(row)

national_ivi = {}
for row in ivi:
    if row["Region"] == "AUST":
        code = row["ANZSCO_v13_Unit_Group"]
        if code in national_ivi:
            issues.append(f"Duplicate national IVI code: {code}")
        national_ivi[code] = row

if len(summary_by_code) != len(summary):
    issues.append("Duplicate occupation in summary")
if set(summary_by_code) != set(q2_by_code):
    issues.append("Summary and Q2 occupation sets differ")
if set(summary_by_code) != set(national_ivi):
    issues.append("Summary and national IVI occupation sets differ")

original_checks = (
    "Evidence_Order", "ANZSCO_2022_Unit_Groups", "Occupation_Group",
    "Major_Group_Code", "Occupation_Major_Group", "National_In_Shortage",
    "Jurisdictions_In_Shortage", "Drivers", "Driver_Status",
    "Growth_2025_2035", "CME_Sector_Count", "CME_Sectors",
    "Mapped_ANZSIC_Divisions", "Widespread_Risk_Flag",
    "Crosswalk_Type_Classmate", "Crosswalk_Confidence_Classmate",
)
ivi_checks = (
    ("National_IVI_3Month_Average_2025_08", "IVI_3Month_Average_2025_08"),
    ("National_IVI_3Month_Average_2026_07", "IVI_3Month_Average_2026_07"),
    ("National_IVI_3Month_Average_2026_08", "IVI_3Month_Average_2026_08"),
    ("National_IVI_Match_Status", "IVI_Match_Status"),
    ("National_IVI_Title_Status", "Title_Match_Status"),
    ("National_IVI_Source_File", "Source_File"),
    ("National_IVI_Source_Sheet", "Source_Sheet"),
    ("National_IVI_Source_Excel_Row", "Source_Excel_Row"),
    ("National_IVI_Source_URL", "Source_URL"),
)
q2_cells_checked = 0
ivi_cells_checked = 0
link_sets_checked = 0

for code, row in summary_by_code.items():
    state_rows = q2_by_code.get(code, [])
    national = national_ivi.get(code)
    if len(state_rows) != 8 or national is None:
        issues.append(f"Missing Q2 states or national IVI: {code}")
        continue
    base = state_rows[0]

    for field in original_checks:
        q2_cells_checked += 1
        if row[field] != base[field]:
            issues.append(f"Q2 value mismatch: {code} | {field}")

    expected_shortage_states = sum(
        r["State_In_Shortage"].lower() == "true" for r in state_rows
    )
    if int(row["States_In_Shortage_Checked"]) != expected_shortage_states:
        issues.append(f"State shortage count mismatch: {code}")

    for output_field, input_field in ivi_checks:
        ivi_cells_checked += 1
        if row[output_field] != national[input_field]:
            issues.append(f"National IVI mismatch: {code} | {output_field}")

    linked = {link["CME_Sector"] for link in links_by_code[code]}
    declared = {s.strip() for s in row["CME_Sectors"].split(";") if s.strip()}
    if linked != declared:
        issues.append(f"Sector links mismatch: {code}")
    link_sets_checked += 1

    if code in ("2254", "7211", "1311", "4518") and not row["Classification_Review_Note"]:
        issues.append(f"Required review note missing: {code}")
    if code == "4518":
        for field in (
            "National_IVI_3Month_Average_2025_08",
            "National_IVI_3Month_Average_2026_07",
            "National_IVI_3Month_Average_2026_08",
        ):
            if row[field].strip():
                issues.append(f"Unexpected IVI value for 4518: {field}")

print(f"SUMMARY ROWS: {len(summary)}")
print(f"UNIQUE OCCUPATIONS: {len(summary_by_code)}")
print(f"Q2 FIELDS COMPARED: {q2_cells_checked}")
print(f"NATIONAL IVI FIELDS COMPARED: {ivi_cells_checked}")
print(f"SECTOR LINK SETS COMPARED: {link_sets_checked}")
print("NATIONAL IVI STATUS:")
print(dict(Counter(r["National_IVI_Match_Status"] for r in summary)))
print(f"ISSUES: {len(issues)}")
for issue in issues[:30]:
    print(f"  {issue}")

if issues:
    raise ValueError("Q2 occupation summary validation failed")
