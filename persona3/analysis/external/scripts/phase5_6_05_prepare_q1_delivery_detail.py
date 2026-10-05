import csv
from collections import Counter
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]
detail_path = external / "outputs/prepared/phase4_4_q1_sector_occupation_state_detail.csv"
rating_path = external / "outputs/prepared/phase5_5_q2_official_rating_review.csv"
destination = (
    repo / "persona3/analysis/integrated/final_delivery"
    / "Persona3_Q1_Sector_Occupation_State_Detail.csv"
)

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames, list(reader)

_, detail = read_csv(detail_path)
_, ratings = read_csv(rating_path)
rating_by_code = {r["ANZSCO_v13_Unit_Group"]: r for r in ratings}
if len(rating_by_code) != len(ratings):
    raise ValueError("Duplicate occupation in official rating input")

column_map = {
    "CME_Sector": "CME_Sector",
    "ANZSCO_v13_Unit_Group": "ANZSCO_v13_Unit_Group",
    "Occupation_v13": "Occupation_v13",
    "State": "State",
    "State_Name": "Q2_State_Name",
    "Team_State_In_Shortage": "Q2_State_In_Shortage",
    "Team_National_In_Shortage": "Q2_National_In_Shortage",
    "Team_Jurisdictions_In_Shortage": "Q2_Jurisdictions_In_Shortage",
    "Team_Driver": "Q2_Drivers",
    "National_Growth_2025_2035": "Q2_Growth_2025_2035",
    "IVI_3Month_Average_2025_08": "Q2_IVI_3Month_Average_2025_08",
    "IVI_3Month_Average_2026_07": "Q2_IVI_3Month_Average_2026_07",
    "IVI_3Month_Average_2026_08": "Q2_IVI_3Month_Average_2026_08",
    "IVI_Match_Status": "Q2_IVI_Match_Status",
    "IVI_Title_Match_Status": "Q2_Title_Match_Status",
    "IVI_Source_File": "Q2_Source_File",
    "IVI_Source_Sheet": "Q2_Source_Sheet",
    "IVI_Source_Excel_Row": "Q2_Source_Excel_Row",
    "IVI_Source_URL": "Q2_Source_URL",
    "JSA_Source_Division": "JSA_Source_Division",
    "JSA_Source_URL": "JSA_Source_URL",
    "JSA_Source_Grain": "JSA_Source_Grain",
    "Official_Top10_Code_Match": "Official_Top10_Code_Match",
    "CME_Employment_Link_Status": "CME_Employment_Link_Status",
    "Sector_Share_Use": "Sector_Share_Use",
    "Sector_Classification_Note": "Classification_Note",
    "Shared_Division_Note": "Shared_Division_Note",
    "Same_Occupation_Linked_Sector_Count": "Same_Occupation_Linked_Sector_Count",
    "IVI_Interpretation": "IVI_Interpretation",
    "CME_Sector_State_Organisation_Count_Status": "CME_Sector_State_Organisation_Count_Status",
}
rating_columns = [
    "ANZSCO_2022_Unit_Groups",
    "Official_OSL_National_Ratings_By_2022_Code",
    "Official_OSL_Source_Rows",
    "Shortage_Interpretation_Status",
    "Shortage_Final_Use_Note",
    "Official_OSL_Source_URL",
    "Crosswalk_Type_Classmate",
    "Crosswalk_Confidence_Classmate",
    "Classification_Review_Note",
]
extra_columns = [
    "State_Shortage_Interpretation",
    "Delivery_Detail_Source_File",
    "Delivery_Rating_Source_File",
]

keys = [
    (r["CME_Sector"], r["ANZSCO_v13_Unit_Group"], r["State"])
    for r in detail
]
if len(detail) != 480 or len(set(keys)) != 480:
    raise ValueError("Expected 480 unique sector-occupation-state rows")

result = []
for original in detail:
    code = original["ANZSCO_v13_Unit_Group"]
    if code not in rating_by_code:
        raise ValueError(f"No official rating review row: {code}")
    rating = rating_by_code[code]

    if original["Occupation_v13"] != rating["Occupation_Group"]:
        raise ValueError(f"Occupation title disagreement: {code}")

    row = {output: original[input_column] for output, input_column in column_map.items()}
    row.update({column: rating[column] for column in rating_columns})
    row["State_Shortage_Interpretation"] = (
        "Team state Boolean retained. Official national rating status does not "
        "replace a state-specific S/R/M/NS rating. Apply classification and "
        "sector-link limitations before interpreting the state Boolean."
    )
    row["Delivery_Detail_Source_File"] = detail_path.relative_to(repo).as_posix()
    row["Delivery_Rating_Source_File"] = rating_path.relative_to(repo).as_posix()
    result.append(row)

destination.parent.mkdir(parents=True, exist_ok=True)
with destination.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(
        handle, fieldnames=list(column_map) + rating_columns + extra_columns
    )
    writer.writeheader()
    writer.writerows(result)

with destination.open(encoding="utf-8-sig", newline="") as handle:
    written = list(csv.DictReader(handle))

original_by_key = dict(zip(keys, detail))
written_keys = [
    (r["CME_Sector"], r["ANZSCO_v13_Unit_Group"], r["State"])
    for r in written
]
if len(written) != 480 or len(set(written_keys)) != 480:
    raise ValueError("Written detail has incorrect row count or duplicate keys")
if set(written_keys) != set(original_by_key):
    raise ValueError("Written detail keys differ from source")

detail_checks = 0
rating_checks = 0
for row in written:
    original = original_by_key[
        (row["CME_Sector"], row["ANZSCO_v13_Unit_Group"], row["State"])
    ]
    rating = rating_by_code[row["ANZSCO_v13_Unit_Group"]]
    for output, input_column in column_map.items():
        if row[output] != original[input_column]:
            raise ValueError(f"Detail source value changed: {output}")
        detail_checks += 1
    for column in rating_columns:
        if row[column] != rating[column]:
            raise ValueError(f"Official rating field changed: {column}")
        rating_checks += 1

print(f"OUTPUT: {destination}")
print(f"ROWS: {len(written)}")
print(f"UNIQUE SECTOR-OCCUPATION-STATE KEYS: {len(set(written_keys))}")
print(f"COLUMNS: {len(column_map) + len(rating_columns) + len(extra_columns)}")
print(f"DETAIL SOURCE CELLS VERIFIED: {detail_checks}")
print(f"RATING SOURCE CELLS VERIFIED: {rating_checks}")
print(f"IVI STATUS: {dict(Counter(r['IVI_Match_Status'] for r in written))}")
print(f"MOTORING ROWS: {sum(r['CME_Sector'] == 'Motoring Services' for r in written)}")
print("SOURCE VALUE MISMATCHES: 0")
print("PACKAGE STATUS: IN_PREPARATION")
