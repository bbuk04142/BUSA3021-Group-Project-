from pathlib import Path
import csv

repo = Path(__file__).resolve().parents[4]
delivery = repo / "persona3/analysis/integrated/final_delivery"
filename = "Persona3_Q2_Occupation_Summary.csv"
target = delivery / "Persona3_Data_Dictionary.csv"

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames or [], list(reader)

fields, data = read_csv(delivery / filename)
schema, existing = read_csv(target)
_, sources = read_csv(delivery / "Persona3_Source_Index.csv")
valid_ids = {row["Source_ID"] for row in sources}

definition_fields = [
    "Definition", "Recommended_Data_Type", "Unit", "Measure_Scope",
    "Reference_Period", "Source_IDs", "Aggregation_And_Use_Rule", "Blank_Meaning"
]
definitions = {}

# Reuse only explicitly selected definitions with equivalent field meaning.
prior_file = "Persona3_Q1_Sector_Occupation_State_Detail.csv"
prior = {
    row["Column_Name"]: row
    for row in existing if row["Delivery_File"] == prior_file
}
shared = [
    "ANZSCO_v13_Unit_Group", "Occupation_v13",
    "Team_National_In_Shortage", "Team_Jurisdictions_In_Shortage",
    "Team_Driver", "National_Growth_2025_2035",
    "CME_Employment_Link_Status", "ANZSCO_2022_Unit_Groups",
    "Official_OSL_National_Ratings_By_2022_Code",
    "Official_OSL_Source_Rows", "Shortage_Interpretation_Status",
    "Shortage_Final_Use_Note", "Official_OSL_Source_URL",
    "Crosswalk_Type_Classmate", "Crosswalk_Confidence_Classmate",
    "Classification_Review_Note"
]
for field in shared:
    if field not in prior:
        raise ValueError(f"Required earlier definition missing: {field}")
    definitions[field] = {
        name: prior[field][name] for name in definition_fields
    }

# Remove detail-table repetition instructions that do not describe this file.
definitions["ANZSCO_v13_Unit_Group"]["Aggregation_And_Use_Rule"] = (
    "Unique occupation key in this file. Preserve as text; use documented "
    "correspondence to compare classification versions."
)
definitions["Team_Jurisdictions_In_Shortage"]["Aggregation_And_Use_Rule"] = (
    "Number of jurisdictions flagged by the team, not shortage severity. "
    "Do not sum across occupations to estimate people or organisations."
)
definitions["Team_Driver"]["Aggregation_And_Use_Rule"] = (
    "National occupation-level driver evidence, not a state or CME diagnosis. "
    "Uncertain does not identify a specific intervention. "
    "Read classification notes and Team_Driver_Status."
)
definitions["National_Growth_2025_2035"]["Aggregation_And_Use_Rule"] = (
    "Proportional national occupation growth, not state or CME growth. "
    "Do not sum growth fractions across occupations. "
    "Review classification scope before comparison."
)
definitions["Shortage_Interpretation_Status"]["Aggregation_And_Use_Rule"] = (
    "One interpretation per occupation. Preserve regional R, mixed mappings "
    "and missing coverage separately from confirmed national S and NS. "
    "Not a CME-specific shortage measure."
)
definitions["Official_OSL_National_Ratings_By_2022_Code"]["Aggregation_And_Use_Rule"] = (
    "Preserve S, R and NS distinctions. NO_OFFICIAL_ROW is unresolved "
    "coverage, not NS. Mixed mapped ratings are not a blanket shortage flag."
)

def define(field, meaning, dtype, unit, scope, period, ids, rule, blank):
    if field in definitions:
        raise ValueError(f"Duplicate definition: {field}")
    definitions[field] = dict(zip(definition_fields, [
        meaning, dtype, unit, scope, period, ids, rule, blank
    ]))

define(
    "Team_Evidence_Order", "Original team order of the selected occupation evidence.",
    "integer", "ordering position", "Team evidence presentation",
    "Not applicable", "P3-SRC-006",
    "Presentation order, not an official severity ranking or final recommendation.",
    "Order not recorded."
)
define(
    "Major_Group_Code", "Occupation major-group identifier retained from the team input.",
    "text identifier", "Not applicable", "Occupation classification",
    "Team classification reference", "P3-SRC-006",
    "Group label for organisation and display; not a numeric magnitude.",
    "Major-group code not recorded."
)
define(
    "Occupation_Major_Group", "Retained occupation major-group title.",
    "text", "Not applicable", "Occupation classification",
    "Team classification reference", "P3-SRC-006",
    "Display or grouping label; a major group is broader than a unit-group occupation.",
    "Major-group title not recorded."
)
define(
    "Team_Driver_Status", "Original team availability or applicability status of driver evidence.",
    "category", "AVAILABLE / NOT APPLICABLE", "National occupation driver evidence",
    "2025 OSD and team selection", "P3-SRC-006; P3-SRC-010",
    "AVAILABLE may contain Uncertain. NOT APPLICABLE is a team annotation, not proof that no employer has a workforce problem.",
    "Driver status not recorded."
)
define(
    "Linked_CME_Sector_Count", "Number of selected CME sectors linked through reviewed broad industry occupation evidence.",
    "integer", "linked selected sectors", "Occupation across selected CME sectors",
    "Selected analysis scope", "P3-SRC-006",
    "Count of broad links, not confirmed employers. Do not interpret as all sectors in the economy.",
    "Linked-sector count unavailable."
)
define(
    "Linked_CME_Sectors", "List of selected CME sectors associated with this occupation.",
    "text list", "Not applicable", "Reviewed broad sector links",
    "Selected analysis scope", "P3-SRC-006",
    "Links support investigation; they do not establish CME organisation employment or vacancy demand.",
    "Sector links not recorded."
)
define(
    "Mapped_ANZSIC_Divisions", "Broad industry divisions associated with the occupation's selected CME sector links.",
    "text list", "Not applicable", "Broad industry mapping",
    "Team mapping reference", "P3-SRC-006; P3-SRC-007",
    "Not a measured employer relationship. Motoring links require the documented composite-mapping caution.",
    "Industry mapping unavailable."
)
define(
    "Team_Widespread_Risk_Flag", "Original team-derived widespread-risk Boolean.",
    "Boolean", "True / False", "Team occupation screening",
    "Team analysis", "P3-SRC-006; P3-SRC-007",
    "Retained screening output, not independently measured CME risk. Read official rating and sector-link restrictions.",
    "Screening flag unavailable; not False."
)
define(
    "State_Rows", "Number of state-evidence rows associated with this occupation during summary preparation.",
    "integer", "rows", "Prepared occupation-state coverage",
    "Package preparation", "P3-SRC-007",
    "Expected eight rows. Coverage count, not people, vacancies or organisations.",
    "Coverage count unavailable."
)
define(
    "Team_States_In_Shortage_Checked", "Number of state rows with a positive retained team shortage flag.",
    "integer", "jurisdictions", "Team occupation-state flags",
    "2025 OSL-derived team evidence", "P3-SRC-007; P3-SRC-009",
    "Internal count check of team flags; not independent categorical state-rating validation or a severity measure.",
    "Flag count unavailable."
)

industry_ids = "P3-SRC-014; P3-SRC-015; P3-SRC-016; P3-SRC-017"
define(
    "JSA_Source_Divisions", "List of broad JSA industry divisions supplying reviewed occupation links.",
    "text list", "Not applicable", "Broad industry occupation evidence",
    "Team reference: February 2026", industry_ids,
    "Shared divisions are shared source evidence, not independent CME employment observations.",
    "Industry source divisions not recorded."
)
define(
    "JSA_Source_URLs", "Recorded official industry profile URLs associated with the occupation links.",
    "text URL list", "Not applicable", "Industry source lineage",
    "Recorded industry references", industry_ids,
    "Use with retained link-review evidence; live profile content can change.",
    "Industry source URLs not recorded."
)
define(
    "Sector_Link_Interpretation", "Instruction limiting the interpretation of broad industry-to-CME occupation links.",
    "text", "Not applicable", "CME employment-link limitation",
    "Not applicable", "P3-SRC-006; " + industry_ids,
    "Read before cross-sector conclusions. Broad links do not measure CME occupation demand.",
    "Interpretation instruction absent."
)

for suffix, period in [
    ("2025_08", "August 2025"),
    ("2026_07", "July 2026"),
    ("2026_08", "August 2026")
]:
    define(
        f"National_IVI_3Month_Average_{suffix}",
        "Official AUST three-month moving average of online advertisements for this occupation.",
        "numeric", "online advertisements; three-month average",
        "National whole-economy occupation", period, "P3-SRC-008",
        "Not CME vacancies or shortage severity. Not seasonally adjusted or trended. Do not combine with state totals as additional observations; overlapping averages are not independent monthly counts.",
        "No matched official value; 4518 is absent. A populated zero is an observed zero."
    )

define(
    "National_IVI_Match_Status", "Availability of a matching official AUST IVI occupation row.",
    "category", "MATCHED / NO_IVI_CODE", "National IVI row availability",
    "August 2026 release", "P3-SRC-008",
    "A row match does not establish equivalent classification scope or CME-specific demand.",
    "Match status not recorded."
)
define(
    "National_IVI_Title_Status", "Comparison of the team occupation title with the matched IVI title.",
    "category", "MATCH / TITLE_DIFFERENCE / NOT_APPLICABLE",
    "Occupation title comparison", "August 2026 release",
    "P3-SRC-006; P3-SRC-008",
    "1311 has a title difference requiring scope caution; title equality alone does not prove equivalent scope.",
    "Title comparison not recorded."
)
for field, meaning, dtype, unit in [
    ("National_IVI_Source_File", "Official IVI workbook filename.", "text", "Not applicable"),
    ("National_IVI_Source_Sheet", "Official sheet supplying the AUST row.", "text", "Not applicable"),
    ("National_IVI_Source_Excel_Row", "One-based Excel row of the matched AUST occupation.", "nullable integer", "Excel row number"),
    ("National_IVI_Source_URL", "Recorded official IVI download URL.", "text URL", "Not applicable")
]:
    define(
        field, meaning, dtype, unit, "National IVI source lineage",
        "August 2026 release", "P3-SRC-008",
        "Resolve with occupation code, AUST region and selected date column. A recorded URL is not a fresh access check.",
        "No source row for unmatched code; other blanks indicate missing provenance."
    )
define(
    "National_IVI_Interpretation", "Instruction describing the scope and limitations of national IVI.",
    "text", "Not applicable", "National IVI interpretation",
    "Not applicable", "P3-SRC-008",
    "Whole-economy online-ad activity only; read before comparison or aggregation.",
    "Interpretation instruction absent."
)
define(
    "Q2_Evidence_Use", "Instruction for using the occupation summary to address Q2.",
    "text", "Not applicable", "Question-level evidence use",
    "Not applicable", "P3-SRC-006; P3-SRC-009",
    "Interpret with official rating status, mapping scope, driver coverage and broad sector-link limitations.",
    "Question-use instruction absent."
)
define(
    "Driver_And_Growth_Use", "Instruction distinguishing national driver and projection evidence from CME or state observations.",
    "text", "Not applicable", "Driver and projection interpretation",
    "2025 OSD; May 2025-May 2035 projections", "P3-SRC-010; P3-SRC-011",
    "No local cause or intervention effect is established. Do not convert uncertain driver evidence into a specific training or retention recommendation.",
    "Use instruction absent."
)
define(
    "Delivery_Source_File", "Repository path of the prepared official-rating review used to build this summary.",
    "text path", "Not applicable", "Transformation lineage",
    "Not applicable", "P3-SRC-006; P3-SRC-008; P3-SRC-009",
    "Resolve the prepared input and phase logs for the retained values and added interpretation fields.",
    "Transformation lineage missing."
)

undefined = sorted(set(fields) - set(definitions))
extra = sorted(set(definitions) - set(fields))
if undefined or extra:
    raise ValueError(f"Header mismatch: undefined={undefined}; extra={extra}")
if len(fields) != 42 or len(data) != 39:
    raise ValueError("Unexpected Q2 summary dimensions.")
if any(None in row or any(v is None for v in row.values()) for row in data):
    raise ValueError("Malformed analysis CSV row.")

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
        "Row_Grain": "One occupation per row.",
        "Key_Role": "PRIMARY_KEY" if field == "ANZSCO_v13_Unit_Group" else "NON_KEY",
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
print(f"Q2 SUMMARY DEFINITIONS: {len(new_rows)}")
print("Q2 SUMMARY COLUMN COVERAGE: 42/42")
print("KEY DEFINITIONS: 1")
print(f"PREVIOUS OTHER DEFINITIONS RETAINED: {len(retained)}")
print(f"TOTAL DICTIONARY DEFINITIONS SO FAR: {len(combined)}")
print("UNDEFINED Q2 SUMMARY COLUMNS: 0")
print("UNKNOWN SOURCE IDs: 0")
print("DUPLICATE FILE-COLUMN DEFINITIONS: 0")
print("WRITE/READ MISMATCHES: 0")
print("ANALYSIS CSV MODIFICATIONS: 0")
print("DICTIONARY STATUS: IN_PREPARATION")
print("PACKAGE STATUS: IN_PREPARATION")
