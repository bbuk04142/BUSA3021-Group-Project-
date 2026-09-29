import csv
from collections import Counter, defaultdict
from pathlib import Path

external = Path(__file__).resolve().parents[1]

def load(name):
    with (external / "outputs/prepared" / name).open(
        encoding="utf-8-sig", newline=""
    ) as handle:
        return list(csv.DictReader(handle))

q2 = load("phase4_2_q2_occupation_state_ivi.csv")
ivi = load("phase4_1_ivi_occupation_state.csv")
links = load("phase4_3_sector_occupation_link_review.csv")

q2_by_code = defaultdict(list)
for row in q2:
    q2_by_code[row["ANZSCO_v13_Unit_Group"]].append(row)

national_ivi = defaultdict(list)
for row in ivi:
    if row["Region"] == "AUST":
        national_ivi[row["ANZSCO_v13_Unit_Group"]].append(row)

links_by_code = defaultdict(list)
for row in links:
    links_by_code[row["ANZSCO_v13_Unit_Group"]].append(row)

issues = []
print(f"Q2 OCCUPATIONS: {len(q2_by_code)}")
print(f"NATIONAL IVI CODES: {len(national_ivi)}")
print(f"SECTOR-LINK OCCUPATIONS: {len(links_by_code)}")
print(f"NATIONAL IVI KEYS MISSING FROM Q2: {sorted(set(q2_by_code) - set(national_ivi))}")
print(f"EXTRA NATIONAL IVI KEYS: {sorted(set(national_ivi) - set(q2_by_code))}")

print("\nCLASSIFICATION AND NATIONAL IVI EXCEPTIONS:")
for code, state_rows in q2_by_code.items():
    row = state_rows[0]
    national_rows = national_ivi.get(code, [])
    if len(national_rows) != 1:
        issues.append(f"Expected one AUST IVI row for {code}: {len(national_rows)}")
        continue
    national = national_rows[0]
    if (
        row["Crosswalk_Confidence_Classmate"] == "HIGH"
        and national["IVI_Match_Status"] == "MATCHED"
        and national["Title_Match_Status"] == "MATCH"
        and code not in ("7211", "2254")
    ):
        continue
    print(
        f"  {code} | {row['Occupation_Group']} | "
        f"crosswalk={row['Crosswalk_Type_Classmate']}/"
        f"{row['Crosswalk_Confidence_Classmate']} | "
        f"national_shortage={row['National_In_Shortage']} | "
        f"national_IVI_status={national['IVI_Match_Status']} | "
        f"title_status={national['Title_Match_Status']} | "
        f"sectors={'; '.join(link['CME_Sector'] for link in links_by_code[code])}"
    )

print("\nNATIONAL IVI MATCH STATUS:")
print(dict(Counter(rows[0]["IVI_Match_Status"] for rows in national_ivi.values())))
print(f"STRUCTURAL ISSUES: {len(issues)}")
for issue in issues:
    print(f"  {issue}")

if issues:
    raise ValueError("Q2 national input profile failed")
