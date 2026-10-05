import csv
from collections import Counter
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]
source = external / "outputs/prepared/phase5_5_q2_official_rating_review.csv"
delivery = repo / "persona3/analysis/integrated/final_delivery"
output = delivery / "Persona3_Q2_Occupation_Summary.csv"

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader), reader.fieldnames

rows, source_columns = read_csv(source)

mapping = {
    "ANZSCO_v13_Unit_Group": "ANZSCO_v13_Unit_Group",
    "Occupation_v13": "Occupation_Group",
    "Team_Evidence_Order": "Evidence_Order",
    "ANZSCO_2022_Unit_Groups": "ANZSCO_2022_Unit_Groups",
    "Major_Group_Code": "Major_Group_Code",
    "Occupation_Major_Group": "Occupation_Major_Group",
    "Team_National_In_Shortage": "National_In_Shortage",
    "Team_Jurisdictions_In_Shortage": "Jurisdictions_In_Shortage",
    "Team_Driver": "Drivers",
    "Team_Driver_Status": "Driver_Status",
    "National_Growth_2025_2035": "Growth_2025_2035",
    "Linked_CME_Sector_Count": "CME_Sector_Count",
    "Linked_CME_Sectors": "CME_Sectors",
    "Mapped_ANZSIC_Divisions": "Mapped_ANZSIC_Divisions",
    "Team_Widespread_Risk_Flag": "Widespread_Risk_Flag",
    "Crosswalk_Type_Classmate": "Crosswalk_Type_Classmate",
    "Crosswalk_Confidence_Classmate": "Crosswalk_Confidence_Classmate",
    "State_Rows": "State_Rows",
    "Team_States_In_Shortage_Checked": "States_In_Shortage_Checked",
    "JSA_Source_Divisions": "JSA_Source_Divisions",
    "JSA_Source_URLs": "JSA_Source_URLs",
    "CME_Employment_Link_Status": "CME_Employment_Link_Status",
    "National_IVI_3Month_Average_2025_08": "National_IVI_3Month_Average_2025_08",
    "National_IVI_3Month_Average_2026_07": "National_IVI_3Month_Average_2026_07",
    "National_IVI_3Month_Average_2026_08": "National_IVI_3Month_Average_2026_08",
    "National_IVI_Match_Status": "National_IVI_Match_Status",
    "National_IVI_Title_Status": "National_IVI_Title_Status",
    "National_IVI_Source_File": "National_IVI_Source_File",
    "National_IVI_Source_Sheet": "National_IVI_Source_Sheet",
    "National_IVI_Source_Excel_Row": "National_IVI_Source_Excel_Row",
    "National_IVI_Source_URL": "National_IVI_Source_URL",
    "Classification_Review_Note": "Classification_Review_Note",
    "Sector_Link_Interpretation": "Sector_Link_Interpretation",
    "National_IVI_Interpretation": "National_IVI_Interpretation",
    "Official_OSL_National_Ratings_By_2022_Code": "Official_OSL_National_Ratings_By_2022_Code",
    "Official_OSL_Source_Rows": "Official_OSL_Source_Rows",
    "Shortage_Interpretation_Status": "Shortage_Interpretation_Status",
    "Shortage_Final_Use_Note": "Shortage_Final_Use_Note",
    "Official_OSL_Source_URL": "Official_OSL_Source_URL",
}

missing_columns = set(mapping.values()) - set(source_columns)
if missing_columns:
    raise ValueError(f"Missing source columns: {sorted(missing_columns)}")

keys = [row["ANZSCO_v13_Unit_Group"] for row in rows]
if len(rows) != 39 or len(set(keys)) != 39:
    raise ValueError("Expected 39 unique occupation rows")

expected_status = {
    "OFFICIAL_SHORTAGE_S": 6,
    "OFFICIAL_NO_SHORTAGE_NS": 27,
    "MIXED_MAPPED_RATINGS_HOLD": 1,
    "REGIONAL_SHORTAGE_R": 1,
    "NO_OFFICIAL_ROW": 3,
    "PARTIAL_OFFICIAL_COVERAGE": 1,
}
if dict(Counter(row["Shortage_Interpretation_Status"] for row in rows)) != expected_status:
    raise ValueError("Unexpected official interpretation status counts")

prepared = []
for row in rows:
    record = {
        target: row[source_column]
        for target, source_column in mapping.items()
    }
    record["Q2_Evidence_Use"] = (
        "Occupation evidence for investigation within the selected broad-industry "
        "links. Use Shortage_Interpretation_Status and Shortage_Final_Use_Note "
        "when interpreting team shortage flags. Linked sectors do not establish "
        "occupation employment or shortages within CME organisations."
    )
    record["Driver_And_Growth_Use"] = (
        "Retained from the team workbook via validated preparation inputs. "
        "Selected official-source spot checks were performed; this delivery "
        "step verifies preservation, not every original driver or projection. "
        "Uncertain is not a confirmed training, suitability or retention cause. "
        "Growth is a national occupation projection, not CME-specific growth."
    )
    record["Delivery_Source_File"] = source.relative_to(repo).as_posix()
    prepared.append(record)

fields = list(mapping) + [
    "Q2_Evidence_Use",
    "Driver_And_Growth_Use",
    "Delivery_Source_File",
]

delivery.mkdir(parents=True, exist_ok=True)
with output.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    writer.writerows(prepared)

actual, actual_columns = read_csv(output)
if actual_columns != fields:
    raise ValueError("Delivery columns differ from the expected schema")

actual_index = {}
for row in actual:
    code = row["ANZSCO_v13_Unit_Group"]
    if code in actual_index:
        raise ValueError(f"Duplicate delivery occupation: {code}")
    actual_index[code] = row

if set(actual_index) != set(keys):
    raise ValueError("Delivery occupation keys differ from source")

compared = 0
mismatches = []
for row in rows:
    code = row["ANZSCO_v13_Unit_Group"]
    delivered = actual_index[code]
    for target, source_column in mapping.items():
        compared += 1
        if delivered[target] != row[source_column]:
            mismatches.append((code, target))
    for column in fields[len(mapping):]:
        if not delivered[column].strip():
            mismatches.append((code, f"Missing {column}"))

print(f"OUTPUT: {output}")
print(f"ROWS: {len(actual)}")
print(f"UNIQUE OCCUPATIONS: {len(actual_index)}")
print(f"COLUMNS: {len(actual_columns)}")
print(f"SOURCE CELLS VERIFIED: {compared}")
print("OFFICIAL INTERPRETATION STATUS:")
print(dict(Counter(row["Shortage_Interpretation_Status"] for row in actual)))
print("NATIONAL IVI STATUS:")
print(dict(Counter(row["National_IVI_Match_Status"] for row in actual)))
print(f"SOURCE VALUE MISMATCHES: {len(mismatches)}")

if mismatches:
    for issue in mismatches[:20]:
        print(f"  {issue}")
    raise ValueError("Q2 delivery summary verification failed")

print("PACKAGE STATUS: IN_PREPARATION")
