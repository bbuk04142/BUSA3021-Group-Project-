from pathlib import Path
import csv

repo = Path(__file__).resolve().parents[4]
delivery = repo / "persona3/analysis/integrated/final_delivery"
filename = "Persona3_Q2_Occupation_State_Evidence.csv"
target = delivery / "Persona3_Data_Dictionary.csv"

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames or [], list(reader)

fields, data = read_csv(delivery / filename)
schema, existing = read_csv(target)
_, source_rows = read_csv(delivery / "Persona3_Source_Index.csv")
valid_ids = {row["Source_ID"] for row in source_rows}

definition_fields = [
    "Definition", "Recommended_Data_Type", "Unit", "Measure_Scope",
    "Reference_Period", "Source_IDs", "Aggregation_And_Use_Rule", "Blank_Meaning"
]
definitions = {}

detail_name = "Persona3_Q1_Sector_Occupation_State_Detail.csv"
summary_name = "Persona3_Q2_Occupation_Summary.csv"
prior = {
    name: {
        row["Column_Name"]: row
        for row in existing if row["Delivery_File"] == name
    }
    for name in [detail_name, summary_name]
}

def reuse(field, prior_name, prior_field=None):
    original = prior[prior_name].get(prior_field or field)
    if original is None:
        raise ValueError(f"Missing prior definition: {prior_name}: {field}")
    if field in definitions:
        raise ValueError(f"Duplicate definition: {field}")
    definitions[field] = {
        name: original[name] for name in definition_fields
    }

for field in [
    "ANZSCO_v13_Unit_Group", "Occupation_v13", "State", "State_Name",
    "Team_State_In_Shortage",
    "IVI_3Month_Average_2025_08",
    "IVI_3Month_Average_2026_07",
    "IVI_3Month_Average_2026_08",
    "IVI_Match_Status", "IVI_Title_Match_Status",
    "IVI_Source_File", "IVI_Source_Sheet", "IVI_Source_Excel_Row",
    "IVI_Source_URL", "State_Shortage_Interpretation",
    "Delivery_Rating_Source_File"
]:
    reuse(field, detail_name)

for field in [
    "Team_Evidence_Order", "ANZSCO_2022_Unit_Groups",
    "Major_Group_Code", "Occupation_Major_Group",
    "Team_National_In_Shortage", "Team_Jurisdictions_In_Shortage",
    "Team_Driver", "Team_Driver_Status", "National_Growth_2025_2035",
    "Linked_CME_Sector_Count", "Linked_CME_Sectors",
    "Mapped_ANZSIC_Divisions", "Team_Widespread_Risk_Flag",
    "Crosswalk_Type_Classmate", "Crosswalk_Confidence_Classmate",
    "Official_OSL_National_Ratings_By_2022_Code",
    "Official_OSL_Source_Rows", "Shortage_Interpretation_Status",
    "Shortage_Final_Use_Note", "Official_OSL_Source_URL",
    "Classification_Review_Note", "CME_Employment_Link_Status",
    "Sector_Link_Interpretation", "Driver_And_Growth_Use"
]:
    reuse(field, summary_name)

definitions["ANZSCO_v13_Unit_Group"]["Aggregation_And_Use_Rule"] = (
    "Part of the occupation-state composite key. Preserve as text. "
    "Use documented correspondence across classification versions."
)

national_fields = [
    "Team_National_In_Shortage", "Team_Jurisdictions_In_Shortage",
    "Team_Driver", "Team_Driver_Status", "National_Growth_2025_2035",
    "Linked_CME_Sector_Count", "Linked_CME_Sectors",
    "Team_Widespread_Risk_Flag",
    "Official_OSL_National_Ratings_By_2022_Code",
    "Shortage_Interpretation_Status"
]
for field in national_fields:
    definitions[field]["Aggregation_And_Use_Rule"] += (
        " This occupation-level evidence is repeated across eight state rows. "
        "Do not sum it across states or reinterpret it as a state-specific measure."
    )

for suffix in ["2025_08", "2026_07", "2026_08"]:
    definitions[f"IVI_3Month_Average_{suffix}"]["Aggregation_And_Use_Rule"] = (
        "State whole-economy online-ad activity, not CME vacancies or shortage "
        "severity. Not seasonally adjusted or trended. Aggregate only distinct "
        "occupation-state observations for the same date and compatible scope; "
        "never add a national total again. Overlapping moving averages are "
        "not independent monthly counts."
    )

def define(field, meaning, dtype, unit, scope, period, ids, rule, blank):
    if field in definitions:
        raise ValueError(f"Duplicate definition: {field}")
    definitions[field] = dict(zip(definition_fields, [
        meaning, dtype, unit, scope, period, ids, rule, blank
    ]))

define(
    "Team_Evidence_Status",
    "Original team assessment of the occupation-state evidence's limitations.",
    "text status", "Not applicable", "Team evidence assessment",
    "Team preparation", "P3-SRC-007",
    "PARTIAL - MAJOR-GROUP STRUCTURAL PROXY is a limitation label, "
    "not an official occupation shortage category or confidence probability.",
    "Team evidence assessment not recorded."
)
define(
    "Team_Interpretation_Boundary",
    "Original team explanation of how the occupation-state evidence may be interpreted.",
    "text", "Not applicable", "Team interpretation instructions",
    "Not applicable", "P3-SRC-007",
    "Read alongside the delivery's additional official-rating and IVI restrictions.",
    "Original interpretation instruction absent."
)
define(
    "IVI_Occupation_Title",
    "Occupation title from the matched official IVI row.",
    "text", "Not applicable", "Official IVI occupation label",
    "August 2026 release", "P3-SRC-008",
    "Use code and state for joins. For 1311, review the title difference before "
    "claiming equivalent scope. The source title is not a CME job title.",
    "No matched official occupation row; code 4518 is absent."
)
define(
    "Join_Interpretation_Note",
    "Specific caution retained from the Q2-to-IVI preparation step.",
    "text", "Not applicable", "Selected join exceptions",
    "Q2 and August 2026 IVI preparation",
    "P3-SRC-006; P3-SRC-007; P3-SRC-008; P3-SRC-009",
    "Read for classification, rating and availability exceptions. "
    "A blank note does not independently establish complete comparability.",
    "No specific join-exception note populated."
)
define(
    "IVI_Interpretation",
    "Instruction describing the scope and limitations of the state IVI values.",
    "text", "Not applicable", "Whole-economy occupation-state IVI",
    "Selected IVI periods", "P3-SRC-008",
    "Not a CME vacancy count, vacancy rate or shortage-severity score. "
    "Keep state values separate from national totals.",
    "IVI interpretation instruction absent."
)
define(
    "Delivery_State_Source_File",
    "Repository path of the prepared Q2 occupation-state IVI input.",
    "text path", "Not applicable", "Transformation lineage",
    "Not applicable", "P3-SRC-006; P3-SRC-007; P3-SRC-008",
    "Resolve the prepared input and its validation log to trace retained state evidence.",
    "Transformation lineage missing."
)

undefined = sorted(set(fields) - set(definitions))
extra = sorted(set(definitions) - set(fields))
if undefined or extra:
    raise ValueError(f"Header mismatch: undefined={undefined}; extra={extra}")
if len(fields) != 46 or len(data) != 312:
    raise ValueError("Unexpected Q2 state dimensions.")
if any(None in row or any(v is None for v in row.values()) for row in data):
    raise ValueError("Malformed analysis CSV row.")

key_fields = {"ANZSCO_v13_Unit_Group", "State"}
new_rows = []

for position, field in enumerate(fields, start=1):
    definition = definitions[field]
    for source_id in definition["Source_IDs"].split("; "):
        if source_id not in valid_ids:
            raise ValueError(f"Unknown Source_ID: {source_id}")
    new_rows.append({
        "Delivery_File": filename,
        "Column_Position": str(position),
        "Column_Name": field,
        "Row_Grain": "One occupation and state per row.",
        "Key_Role": "COMPOSITE_KEY" if field in key_fields else "NON_KEY",
        **definition,
        "Observed_Populated_Rows": str(sum(bool(row[field].strip()) for row in data)),
        "Observed_Blank_Rows": str(sum(not row[field].strip() for row in data)),
    })

if list(new_rows[0]) != schema:
    raise ValueError("Dictionary schema mismatch.")

retained = [row for row in existing if row["Delivery_File"] != filename]
combined = retained + new_rows
keys = [(row["Delivery_File"], row["Column_Name"]) for row in combined]
if len(keys) != len(set(keys)):
    raise ValueError("Duplicate file-column definitions.")

with target.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=schema)
    writer.writeheader()
    writer.writerows(combined)

_, restored = read_csv(target)
if restored != combined:
    raise ValueError("Dictionary write/read mismatch.")

print(f"OUTPUT: {target}")
print(f"Q2 STATE DEFINITIONS: {len(new_rows)}")
print("Q2 STATE COLUMN COVERAGE: 46/46")
print("KEY DEFINITIONS: 2")
print(f"PREVIOUS OTHER DEFINITIONS RETAINED: {len(retained)}")
print(f"TOTAL DICTIONARY DEFINITIONS SO FAR: {len(combined)}")
print("UNDEFINED Q2 STATE COLUMNS: 0")
print("UNKNOWN SOURCE IDs: 0")
print("DUPLICATE FILE-COLUMN DEFINITIONS: 0")
print("WRITE/READ MISMATCHES: 0")
print("ANALYSIS CSV MODIFICATIONS: 0")
print("DICTIONARY STATUS: IN_PREPARATION")
print("PACKAGE STATUS: IN_PREPARATION")
