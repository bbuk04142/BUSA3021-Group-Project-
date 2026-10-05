import csv
from collections import Counter
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]
source = external / "outputs/prepared/phase4_2_q2_occupation_state_ivi.csv"
rating_source = external / "outputs/prepared/phase5_5_q2_official_rating_review.csv"
delivery = repo / "persona3/analysis/integrated/final_delivery"
output = delivery / "Persona3_Q2_Occupation_State_Evidence.csv"

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader), reader.fieldnames

rows, source_columns = read_csv(source)
ratings, rating_columns = read_csv(rating_source)

mapping = {
    "ANZSCO_v13_Unit_Group": "ANZSCO_v13_Unit_Group",
    "Occupation_v13": "Occupation_Group",
    "State": "State",
    "State_Name": "State_Name",
    "Team_Evidence_Order": "Evidence_Order",
    "ANZSCO_2022_Unit_Groups": "ANZSCO_2022_Unit_Groups",
    "Major_Group_Code": "Major_Group_Code",
    "Occupation_Major_Group": "Occupation_Major_Group",
    "Team_State_In_Shortage": "State_In_Shortage",
    "Team_National_In_Shortage": "National_In_Shortage",
    "Team_Jurisdictions_In_Shortage": "Jurisdictions_In_Shortage",
    "Team_Driver": "Drivers",
    "Team_Driver_Status": "Driver_Status",
    "National_Growth_2025_2035": "Growth_2025_2035",
    "Linked_CME_Sector_Count": "CME_Sector_Count",
    "Linked_CME_Sectors": "CME_Sectors",
    "Mapped_ANZSIC_Divisions": "Mapped_ANZSIC_Divisions",
    "Team_Widespread_Risk_Flag": "Widespread_Risk_Flag",
    "Team_Evidence_Status": "Evidence_Status",
    "Team_Interpretation_Boundary": "Interpretation_Boundary",
    "IVI_Occupation_Title": "IVI_Occupation_Title",
    "IVI_3Month_Average_2025_08": "IVI_3Month_Average_2025_08",
    "IVI_3Month_Average_2026_07": "IVI_3Month_Average_2026_07",
    "IVI_3Month_Average_2026_08": "IVI_3Month_Average_2026_08",
    "Crosswalk_Type_Classmate": "Crosswalk_Type_Classmate",
    "Crosswalk_Confidence_Classmate": "Crosswalk_Confidence_Classmate",
    "IVI_Match_Status": "IVI_Match_Status",
    "IVI_Title_Match_Status": "Title_Match_Status",
    "IVI_Source_File": "Source_File",
    "IVI_Source_Sheet": "Source_Sheet",
    "IVI_Source_Excel_Row": "Source_Excel_Row",
    "IVI_Source_URL": "Source_URL",
    "Join_Interpretation_Note": "Join_Interpretation_Note",
}

rating_fields = [
    "Official_OSL_National_Ratings_By_2022_Code",
    "Official_OSL_Source_Rows",
    "Shortage_Interpretation_Status",
    "Shortage_Final_Use_Note",
    "Official_OSL_Source_URL",
    "Classification_Review_Note",
    "CME_Employment_Link_Status",
    "Sector_Link_Interpretation",
]

missing = set(mapping.values()) - set(source_columns)
missing_ratings = set(rating_fields) - set(rating_columns)
if missing or missing_ratings:
    raise ValueError(
        f"Missing columns: state={sorted(missing)}, "
        f"rating={sorted(missing_ratings)}"
    )

rating_index = {}
for row in ratings:
    code = row["ANZSCO_v13_Unit_Group"]
    if code in rating_index:
        raise ValueError(f"Duplicate rating occupation: {code}")
    rating_index[code] = row

states = {"ACT", "NSW", "NT", "QLD", "SA", "TAS", "VIC", "WA"}
source_index = {}
for row in rows:
    key = (row["ANZSCO_v13_Unit_Group"], row["State"])
    if key in source_index:
        raise ValueError(f"Duplicate source key: {key}")
    if row["State"] not in states:
        raise ValueError(f"Unexpected state: {key}")
    source_index[key] = row

if len(rows) != 312 or len(rating_index) != 39:
    raise ValueError("Expected 312 state rows and 39 rating occupations")

expected_keys = {(code, state) for code in rating_index for state in states}
if set(source_index) != expected_keys:
    raise ValueError("Source does not contain exactly 39 occupations x 8 states")

prepared = []
for row in rows:
    code = row["ANZSCO_v13_Unit_Group"]
    rating = rating_index[code]

    for column in (
        "ANZSCO_2022_Unit_Groups",
        "Crosswalk_Type_Classmate",
        "Crosswalk_Confidence_Classmate",
    ):
        if row[column] != rating[column]:
            raise ValueError(f"Classification disagreement: {code}, {column}")
    if row["Occupation_Group"] != rating["Occupation_Group"]:
        raise ValueError(f"Occupation title disagreement: {code}")

    record = {
        target: row[source_column]
        for target, source_column in mapping.items()
    }
    record.update({column: rating[column] for column in rating_fields})
    record["State_Shortage_Interpretation"] = (
        "Team state Boolean retained. The attached official OSL interpretation "
        "describes national ratings by mapped 2022 code; it does not supply "
        "a state-specific S/R/M/NS rating. Mixed mappings and incomplete "
        "official coverage require review before interpreting the Boolean."
    )
    record["IVI_Interpretation"] = (
        "Three-month moving average of whole-economy online advertisements "
        "for this occupation and state; not seasonally adjusted, CME vacancies "
        "or an official shortage-severity score. Missing values are not zero."
    )
    record["Driver_And_Growth_Use"] = (
        "Team driver and national occupation projection retained. Selected "
        "official-source spot checks were performed; this step verifies "
        "preservation, not every original driver or projection. These are "
        "not state-specific or CME-specific measures. Uncertain is not "
        "a confirmed training, suitability or retention cause."
    )
    record["Delivery_State_Source_File"] = source.relative_to(repo).as_posix()
    record["Delivery_Rating_Source_File"] = rating_source.relative_to(repo).as_posix()
    prepared.append(record)

extra_fields = [
    "State_Shortage_Interpretation",
    "IVI_Interpretation",
    "Driver_And_Growth_Use",
    "Delivery_State_Source_File",
    "Delivery_Rating_Source_File",
]
fields = list(mapping) + rating_fields + extra_fields

delivery.mkdir(parents=True, exist_ok=True)
with output.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    writer.writerows(prepared)

actual, actual_columns = read_csv(output)
if actual_columns != fields:
    raise ValueError("Unexpected delivery schema")

actual_index = {}
for row in actual:
    key = (row["ANZSCO_v13_Unit_Group"], row["State"])
    if key in actual_index:
        raise ValueError(f"Duplicate delivery key: {key}")
    actual_index[key] = row

if set(actual_index) != expected_keys:
    raise ValueError("Delivery keys differ from expected keys")

source_checks = 0
rating_checks = 0
issues = []
for key, row in source_index.items():
    delivered = actual_index[key]
    rating = rating_index[key[0]]
    for target, source_column in mapping.items():
        source_checks += 1
        if delivered[target] != row[source_column]:
            issues.append((key, target))
    for column in rating_fields:
        rating_checks += 1
        if delivered[column] != rating[column]:
            issues.append((key, column))
    for column in extra_fields:
        if not delivered[column].strip():
            issues.append((key, f"Missing {column}"))

ivi_status = dict(Counter(row["IVI_Match_Status"] for row in actual))
if ivi_status != {"MATCHED": 304, "NO_IVI_CODE": 8}:
    issues.append(("Unexpected IVI status", ivi_status))

print(f"OUTPUT: {output}")
print(f"ROWS: {len(actual)}")
print(f"UNIQUE OCCUPATION-STATE KEYS: {len(actual_index)}")
print(f"COLUMNS: {len(actual_columns)}")
print(f"STATE SOURCE CELLS VERIFIED: {source_checks}")
print(f"RATING SOURCE CELLS VERIFIED: {rating_checks}")
print(f"IVI STATUS: {ivi_status}")
print("NATIONAL INTERPRETATION STATUS REPEATED BY STATE:")
print(dict(Counter(row["Shortage_Interpretation_Status"] for row in actual)))
print(f"SOURCE VALUE MISMATCHES: {len(issues)}")

if issues:
    for issue in issues[:20]:
        print(f"  {issue}")
    raise ValueError("Q2 delivery state verification failed")

print("PACKAGE STATUS: IN_PREPARATION")
