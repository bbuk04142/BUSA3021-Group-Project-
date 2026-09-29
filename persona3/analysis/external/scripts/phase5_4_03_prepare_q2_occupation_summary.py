import csv
from collections import Counter, defaultdict
from pathlib import Path

external = Path(__file__).resolve().parents[1]
prepared = external / "outputs/prepared"
destination = prepared / "phase5_4_q2_occupation_summary.csv"

def load(name):
    with (prepared / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

q2 = load("phase4_2_q2_occupation_state_ivi.csv")
ivi = load("phase4_1_ivi_occupation_state.csv")
links = load("phase4_3_sector_occupation_link_review.csv")

q2_by_code = defaultdict(list)
for row in q2:
    q2_by_code[row["ANZSCO_v13_Unit_Group"]].append(row)

national_ivi = {}
for row in ivi:
    if row["Region"] != "AUST":
        continue
    code = row["ANZSCO_v13_Unit_Group"]
    if code in national_ivi:
        raise ValueError(f"Duplicate national IVI row: {code}")
    national_ivi[code] = row

links_by_code = defaultdict(list)
for row in links:
    links_by_code[row["ANZSCO_v13_Unit_Group"]].append(row)

review_notes = {
    "2254": (
        "HOLD combined shortage flag: v1.3 unit group maps to 2022 codes "
        "2254 (NS) and 2341 (S); do not attribute the 2341 shortage to all "
        "Technical Sales Representatives."
    ),
    "7211": (
        "Official national rating is R (regional shortage), not S "
        "(national shortage across the whole occupation). Preserve this distinction."
    ),
    "1311": (
        "IVI title differs from Q2 title for the same four-digit code; "
        "review classification scope before title-based interpretation."
    ),
    "4518": (
        "No official IVI four-digit row in the downloaded workbook; "
        "leave national IVI values blank."
    ),
}

national_fields = (
    "Evidence_Order",
    "ANZSCO_2022_Unit_Groups",
    "Occupation_Group",
    "Major_Group_Code",
    "Occupation_Major_Group",
    "National_In_Shortage",
    "Jurisdictions_In_Shortage",
    "Drivers",
    "Driver_Status",
    "Growth_2025_2035",
    "CME_Sector_Count",
    "CME_Sectors",
    "Mapped_ANZSIC_Divisions",
    "Widespread_Risk_Flag",
    "Crosswalk_Type_Classmate",
    "Crosswalk_Confidence_Classmate",
)
columns = [
    "ANZSCO_v13_Unit_Group",
    *national_fields,
    "State_Rows",
    "States_In_Shortage_Checked",
    "JSA_Source_Divisions",
    "JSA_Source_URLs",
    "CME_Employment_Link_Status",
    "National_IVI_3Month_Average_2025_08",
    "National_IVI_3Month_Average_2026_07",
    "National_IVI_3Month_Average_2026_08",
    "National_IVI_Match_Status",
    "National_IVI_Title_Status",
    "National_IVI_Source_File",
    "National_IVI_Source_Sheet",
    "National_IVI_Source_Excel_Row",
    "National_IVI_Source_URL",
    "Classification_Review_Note",
    "Sector_Link_Interpretation",
    "National_IVI_Interpretation",
]
result = []

for code, state_rows in q2_by_code.items():
    if len(state_rows) != 8 or len({r["State"] for r in state_rows}) != 8:
        raise ValueError(f"Expected eight state rows: {code}")
    for field in national_fields:
        if len({r[field] for r in state_rows}) != 1:
            raise ValueError(f"Field varies by state: {code} | {field}")

    national = national_ivi[code]
    sector_links = links_by_code[code]
    if len(sector_links) != len({r["CME_Sector"] for r in sector_links}):
        raise ValueError(f"Duplicate sector link: {code}")

    base = state_rows[0]
    linked_sectors = {r["CME_Sector"] for r in sector_links}
    listed_sectors = {s.strip() for s in base["CME_Sectors"].split(";") if s.strip()}
    if linked_sectors != listed_sectors:
        raise ValueError(f"Sector links differ from Q2: {code}")

    row = {"ANZSCO_v13_Unit_Group": code}
    row.update({field: base[field] for field in national_fields})
    row["State_Rows"] = len(state_rows)
    row["States_In_Shortage_Checked"] = sum(
        r["State_In_Shortage"].lower() == "true" for r in state_rows
    )
    row["JSA_Source_Divisions"] = "; ".join(sorted({
        r["JSA_Source_Division"] for r in sector_links
    }))
    row["JSA_Source_URLs"] = "; ".join(sorted({
        r["JSA_Source_URL"] for r in sector_links
    }))
    row["CME_Employment_Link_Status"] = (
        "NOT_MEASURED: industry top-ten presence does not establish CME employment"
    )
    for short_name, source_name in (
        ("National_IVI_3Month_Average_2025_08", "IVI_3Month_Average_2025_08"),
        ("National_IVI_3Month_Average_2026_07", "IVI_3Month_Average_2026_07"),
        ("National_IVI_3Month_Average_2026_08", "IVI_3Month_Average_2026_08"),
        ("National_IVI_Match_Status", "IVI_Match_Status"),
        ("National_IVI_Title_Status", "Title_Match_Status"),
        ("National_IVI_Source_File", "Source_File"),
        ("National_IVI_Source_Sheet", "Source_Sheet"),
        ("National_IVI_Source_Excel_Row", "Source_Excel_Row"),
        ("National_IVI_Source_URL", "Source_URL"),
    ):
        row[short_name] = national[source_name]
    row["Classification_Review_Note"] = review_notes.get(code, (
        "Review split ANZSCO mapping before a code-level shortage interpretation."
        if base["Crosswalk_Confidence_Classmate"] == "PARTIAL" else ""
    ))
    row["Sector_Link_Interpretation"] = (
        "Listed CME sectors inherit broad JSA industry top-ten occupation links; "
        "occupation demand within CME organisations is not measured."
    )
    row["National_IVI_Interpretation"] = (
        "Australia-wide three-month moving average of online advertisements "
        "for this occupation; not CME vacancies or a shortage-severity score."
    )
    result.append(row)

if len(result) != 39 or len({r["ANZSCO_v13_Unit_Group"] for r in result}) != 39:
    raise ValueError("Expected 39 unique occupations")

destination.parent.mkdir(parents=True, exist_ok=True)
with destination.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=columns)
    writer.writeheader()
    writer.writerows(result)

print(f"OUTPUT: {destination}")
print(f"ROWS: {len(result)}")
print(f"UNIQUE OCCUPATIONS: {len({r['ANZSCO_v13_Unit_Group'] for r in result})}")
print(f"COLUMNS: {len(columns)}")
print("NATIONAL IVI STATUS:")
print(dict(Counter(r["National_IVI_Match_Status"] for r in result)))
print("SPECIAL REVIEW NOTES:")
for row in result:
    if row["ANZSCO_v13_Unit_Group"] in review_notes:
        print(f"  {row['ANZSCO_v13_Unit_Group']}: {row['Classification_Review_Note']}")
print(f"FILE SIZE: {destination.stat().st_size:,} bytes")
