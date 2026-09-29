import csv
from collections import Counter, defaultdict
from pathlib import Path

external = Path(__file__).resolve().parents[1]

def load(filename):
    path = external / "outputs/prepared" / filename
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

q2 = load("phase4_2_q2_occupation_state_ivi.csv")
links = load("phase4_3_sector_occupation_link_review.csv")
q3 = load("phase5_3_q3_candidate_state_nme_trace.csv")

q2_by_code = defaultdict(list)
for row in q2:
    q2_by_code[row["ANZSCO_v13_Unit_Group"]].append(row)

links_by_code = defaultdict(list)
for row in links:
    links_by_code[row["ANZSCO_v13_Unit_Group"]].append(row)

q3_codes = {row["ANZSCO_v13_Unit_Group"] for row in q3}
issues = []
for code, state_rows in q2_by_code.items():
    states = {row["State"] for row in state_rows}
    if len(state_rows) != 8 or len(states) != 8:
        issues.append(f"Expected eight unique state rows: {code}")
    if code not in links_by_code:
        issues.append(f"No sector link: {code}")
    linked_sectors = {row["CME_Sector"] for row in links_by_code[code]}
    declared_sectors = {
        item.strip()
        for item in state_rows[0]["CME_Sectors"].split(";")
        if item.strip()
    }
    if linked_sectors != declared_sectors:
        issues.append(f"Sector set differs: {code}")
    if any(row["CME_Sector_Count"] != str(len(linked_sectors)) for row in state_rows):
        issues.append(f"Sector count differs: {code}")

print(f"Q2 OCCUPATION-STATE ROWS: {len(q2)}")
print(f"Q2 DISTINCT OCCUPATIONS: {len(q2_by_code)}")
print(f"SECTOR-OCCUPATION LINKS: {len(links)}")
print(f"LINK DISTINCT OCCUPATIONS: {len(links_by_code)}")
print(f"Q3 CANDIDATE OCCUPATIONS: {len(q3_codes)}")
print(f"Q3 CODES ABSENT FROM Q2: {sorted(q3_codes - set(q2_by_code))}")
print(f"Q2 CODES WITHOUT SECTOR LINKS: {sorted(set(q2_by_code) - set(links_by_code))}")

print("\nQ2 OCCUPATIONS BY LINKED SECTOR COUNT:")
print(dict(sorted(Counter(len(rows) for rows in links_by_code.values()).items())))

print("\nQ2 NATIONALLY SHORTAGE OCCUPATIONS:")
for code, rows in q2_by_code.items():
    row = rows[0]
    if row["National_In_Shortage"].lower() != "true":
        continue
    sectors = sorted(link["CME_Sector"] for link in links_by_code[code])
    shortage_states = sum(
        state_row["State_In_Shortage"].lower() == "true"
        for state_row in rows
    )
    print(
        f"  {code} | {row['Occupation_Group']} | "
        f"sectors={'; '.join(sectors)} | "
        f"shortage_states={shortage_states} | "
        f"driver={row['Drivers']!r} | "
        f"IVI_status={row['IVI_Match_Status']}"
    )

print(f"\nSTRUCTURAL ISSUES: {len(issues)}")
for issue in issues[:30]:
    print(f"  {issue}")

if issues:
    raise ValueError("Q2 evidence grain check failed")
