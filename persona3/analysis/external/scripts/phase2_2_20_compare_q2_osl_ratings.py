from collections import Counter
from pathlib import Path
from openpyxl import load_workbook

base = Path(__file__).resolve().parents[1]

def clean_code(value):
    if value is None:
        return ""
    return str(value).strip().removesuffix(".0")

def read_table(workbook, sheet_name):
    rows = workbook[sheet_name].iter_rows(values_only=True)
    for _ in range(3):
        next(rows)
    headers = [
        str(value).strip() if value is not None else ""
        for value in next(rows)
    ]
    return [
        dict(zip(headers, values))
        for values in rows
        if any(value is not None for value in values)
    ]

official_path = (
    base / "raw_official_spotcheck" /
    "2025_Unit_Group_Shortage_List_4_digit_ANZSCO.xlsx"
)
official_book = load_workbook(official_path, read_only=True, data_only=True)
official = {}
try:
    sheet = official_book["2025 Unit group Shortage List"]
    for row in sheet.iter_rows(min_row=9, values_only=True):
        group = clean_code(row[0] if row else None)
        if group.isdigit() and len(group) == 4:
            official[group] = {
                "title": row[1],
                "national": str(row[2]).strip() if row[2] is not None else "",
                "states": [
                    str(value).strip() if value is not None else ""
                    for value in row[3:11]
                ],
            }
finally:
    official_book.close()

evidence_path = (
    base / "raw_classmate_provided" /
    "Persona3_External_Workforce_Evidence.xlsx"
)
evidence_book = load_workbook(evidence_path, read_only=True, data_only=True)
try:
    q2 = read_table(evidence_book, "Q2_Occupations")
finally:
    evidence_book.close()

gap_path = (
    base / "raw_classmate_provided" /
    "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
)
gap_book = load_workbook(gap_path, read_only=True, data_only=True)
try:
    state_rows = read_table(gap_book, "Q2 Occupation State")
finally:
    gap_book.close()

mapped = {}
for row in state_rows:
    group = clean_code(row.get("ANZSCO_v13_Unit_Group"))
    raw_codes = row.get("ANZSCO_2022_Unit_Groups")
    if group and raw_codes is not None:
        codes = tuple(
            part.strip()
            for part in str(raw_codes).split(";")
            if part.strip()
        )
        mapped.setdefault(group, codes)

issues = []
patterns = Counter()

for row in q2:
    old_code = clean_code(row.get("ANZSCO_v13_Unit_Group"))
    codes = mapped.get(old_code, ())
    missing = [group for group in codes if group not in official]
    ratings = [
        official[group]["national"]
        for group in codes if group in official
    ]
    states_with_shortage = sum(
        any(
            official[group]["states"][index] in {"S", "R", "M"}
            for group in codes if group in official
        )
        for index in range(8)
    )
    rating_set = tuple(sorted(set(ratings)))
    patterns[str(rating_set)] += 1

    team_flag = row.get("National_In_Shortage")
    official_any = any(rating in {"S", "R", "M"} for rating in ratings)
    team_states = row.get("Jurisdictions_In_Shortage")
    recorded_ratings = {
        part.strip()
        for part in str(row.get("National_Ratings") or "").split(";")
        if part.strip()
    }

    reasons = []
    if not codes or missing:
        reasons.append("MISSING_MAPPING_OR_OFFICIAL_CODE")
    if codes and not missing and team_flag is not official_any:
        reasons.append("NATIONAL_FLAG_DIFFERENCE")
    if codes and not missing and team_states != states_with_shortage:
        reasons.append("STATE_COUNT_DIFFERENCE")
    if codes and not missing and recorded_ratings != set(ratings):
        reasons.append("RECORDED_RATINGS_DIFFERENCE")
    if "R" in ratings or "M" in ratings:
        reasons.append("REGIONAL_OR_METROPOLITAN_RATING")
    if len(set(ratings)) > 1:
        reasons.append("MIXED_MAPPED_RATINGS")

    if reasons:
        issues.append(
            f"{old_code} | {row.get('Occupation_v13')} | "
            f"mapped={';'.join(codes) or '<NONE>'} | "
            f"official={';'.join(ratings) or '<NONE>'} | "
            f"team_ratings={row.get('National_Ratings')} | "
            f"team_national={team_flag} | "
            f"team_states={team_states} | official_states={states_with_shortage} | "
            f"review={','.join(reasons)}"
        )

print(f"Q2 ROWS CHECKED: {len(q2)}")
print("OFFICIAL NATIONAL RATING PATTERNS:")
for pattern, count in sorted(patterns.items()):
    print(f"  {pattern}: {count}")

print("\nOFFICIAL 2341:")
print(f"  {official.get('2341')}")

print(f"\nROWS NEEDING INTERPRETATION OR REVIEW: {len(issues)}")
for issue in issues:
    print("  " + issue)
