from pathlib import Path
import csv

repo = Path(__file__).resolve().parents[4]
delivery = repo / "persona3/analysis/integrated/final_delivery"
filename = "Persona3_Q3_Candidate_State_Evidence.csv"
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
prior = {
    name: {
        row["Column_Name"]: row
        for row in existing if row["Delivery_File"] == name
    }
    for name in [
        "Persona3_Q2_Occupation_State_Evidence.csv",
        "Persona3_Q1_Sector_State_Context.csv"
    ]
}

def reuse(field, prior_name):
    original = prior[prior_name].get(field)
    if original is None:
        raise ValueError(f"Missing prior definition: {field}")
    if field in definitions:
        raise ValueError(f"Duplicate definition: {field}")
    definitions[field] = {
        name: original[name] for name in definition_fields
    }

state_file = "Persona3_Q2_Occupation_State_Evidence.csv"
for field in [
    "ANZSCO_v13_Unit_Group", "Occupation_v13", "State", "State_Name",
    "Team_Evidence_Order", "Occupation_Major_Group",
    "Team_State_In_Shortage", "Team_Jurisdictions_In_Shortage",
    "Team_Driver", "Team_Driver_Status", "National_Growth_2025_2035",
    "Linked_CME_Sector_Count", "Linked_CME_Sectors", "Mapped_ANZSIC_Divisions",
    "IVI_Occupation_Title",
    "IVI_3Month_Average_2025_08", "IVI_3Month_Average_2026_07",
    "IVI_3Month_Average_2026_08", "IVI_Match_Status", "IVI_Title_Match_Status",
    "IVI_Source_File", "IVI_Source_Sheet", "IVI_Source_Excel_Row",
    "IVI_Source_URL", "Official_OSL_National_Ratings_By_2022_Code",
    "Shortage_Interpretation_Status", "Shortage_Final_Use_Note",
    "Official_OSL_Source_Rows", "Official_OSL_Source_URL",
    "CME_Employment_Link_Status", "Sector_Link_Interpretation",
    "Driver_And_Growth_Use", "Delivery_Rating_Source_File"
]:
    reuse(field, state_file)

for field in ["State_All_CME_Organisations", "NME_Source_Master"]:
    reuse(field, "Persona3_Q1_Sector_State_Context.csv")

definitions["State_All_CME_Organisations"]["Aggregation_And_Use_Rule"] = (
    "All-sector state context repeated across candidate occupations. "
    "Deduplicate by state and NME Record_ID. Not a candidate-sector count "
    "or a count of organisations affected by this occupation."
)
definitions["Team_Evidence_Order"]["Definition"] = (
    "Original team presentation order retained for Q3 candidate evidence."
)
definitions["Team_Evidence_Order"]["Source_IDs"] = "P3-SRC-007"
definitions["IVI_Match_Status"]["Aggregation_And_Use_Rule"] += (
    " All selected Q3 candidates match the retained IVI workbook; "
    "this does not validate the team's intervention recommendation."
)

def define(field, meaning, dtype, unit, scope, period, ids, rule, blank):
    if field in definitions:
        raise ValueError(f"Duplicate definition: {field}")
    definitions[field] = dict(zip(definition_fields, [
        meaning, dtype, unit, scope, period, ids, rule, blank
    ]))

define(
    "National_Candidate_Sector_Organisation_Context",
    "Sum of reported national organisation totals for the selected candidate sectors.",
    "numeric", "reported organisations", "National candidate-sector context",
    "FY2024-25", "P3-SRC-001; P3-SRC-007",
    "239 for the two Truck Driver candidate sectors and 147 for the other "
    "three-sector candidate set. Repeated across states and occupations. "
    "Not a state count, confirmed employer count or actual affected-organisation count.",
    "National context unavailable; not zero."
)
define(
    "Team_Candidate_Sector_Count",
    "Original team count of sectors associated with the candidate.",
    "integer", "selected sectors", "Team candidate-sector set",
    "Team analysis", "P3-SRC-007",
    "A screening context count, not the number of employers or measured partnerships.",
    "Candidate-sector count not recorded."
)
define(
    "Team_Candidate_Tier",
    "Original team investigation tier assigned to the candidate occupation.",
    "category", "A - investigate shared initiative / C - monitor",
    "Team occupation shortlist", "Team analysis", "P3-SRC-007",
    "Repeated across eight state rows. A indicates further investigation, "
    "not approved investment or measured impact. Eight A rows describe one occupation.",
    "Team tier not recorded."
)
define(
    "Team_Suggested_Initiative",
    "Original team suggestion for an initiative or monitoring action.",
    "text", "Not applicable", "Team proposal",
    "Team analysis", "P3-SRC-007",
    "Proposal for assessment, not evidence of feasibility, cost-effectiveness "
    "or programme success. Uncertain drivers require further diagnosis.",
    "No team suggestion populated."
)
define(
    "Team_Evidence_Status",
    "Original team assessment of the Q3 candidate evidence.",
    "text status", "PARTIAL - INVESTIGATION SHORTLIST",
    "Q3 evidence assessment", "Team analysis", "P3-SRC-007",
    "A limitation statement, not an official severity category or final BCCM priority.",
    "Team assessment not recorded."
)
define(
    "Team_Interpretation_Boundary",
    "Original team instructions limiting interpretation of Q3 evidence.",
    "text", "Not applicable", "Q3 interpretation instructions",
    "Not applicable", "P3-SRC-007",
    "Read with the added NME, rating, IVI and Top 100 restrictions.",
    "Original instruction absent."
)
define(
    "IVI_Interpretation_Boundary",
    "Retained instruction describing the whole-economy scope of candidate-state IVI.",
    "text", "Not applicable", "Occupation-state online advertisements",
    "Selected IVI periods", "P3-SRC-008",
    "IVI is not CME vacancies, a shortage-severity score or a measure of "
    "intervention impact. Do not add national totals to state observations.",
    "IVI interpretation instruction absent."
)

for field, meaning, blank in [
    (
        "NME_National_Candidate_Sectors_Record_IDs",
        "NME Record_ID list supporting the national candidate-sector organisation context.",
        "National sector source links unavailable."
    ),
    (
        "NME_All_Sector_State_Organisations_Record_ID",
        "NME Record_ID supporting the all-sector state organisation count.",
        "State source link unavailable."
    ),
    (
        "NME_Top100_Candidate_Sector_State_Record_IDs",
        "NME Record_ID list supporting the reported Top 100 candidate-sector-state turnover sum.",
        "No matching reported Top 100 source records."
    )
]:
    define(
        field, meaning, "text identifier or list", "Not applicable",
        "NME source observations", "FY2024-25", "P3-SRC-001",
        "Resolve IDs in the NME master. Repeated IDs are repeated references, "
        "not additional observations. Top 100 links cover reported records only.",
        blank
    )

define(
    "NME_National_Sector_Context_Use",
    "Instruction restricting use of national candidate-sector organisation totals.",
    "text", "Not applicable", "National context",
    "FY2024-25", "P3-SRC-001",
    "Do not allocate the national context to states or interpret it as affected organisations.",
    "National-context instruction absent."
)
define(
    "NME_State_Context_Use",
    "Instruction restricting use of all-sector state organisation totals.",
    "text", "Not applicable", "All-sector state context",
    "FY2024-25", "P3-SRC-001",
    "These totals include all CME sectors and repeat across candidates. "
    "They do not identify organisations employing the candidate occupation.",
    "State-context instruction absent."
)
define(
    "Reported_Top100_Candidate_Sector_State_Turnover_AUD",
    "Sum of available NME Top 100 turnover records for the candidate sectors in this state.",
    "nullable numeric", "AUD", "Reported Top 100 candidate-sector-state records",
    "FY2024-25", "P3-SRC-001",
    "Subset economic context only. Partial reporting is not a complete sector-set total. "
    "Shared candidate sector sets repeat the same turnover across occupations: do not sum those rows.",
    "No matching reported records; unknown, not observed zero."
)
define(
    "Reported_Candidate_Sectors_with_Top100_Turnover",
    "Number of candidate sectors with a matching reported Top 100 turnover record in this state.",
    "integer", "reported candidate sectors", "Top 100 reporting coverage",
    "FY2024-25", "P3-SRC-001",
    "Zero means no matching reported sector records, not zero turnover or no CME organisations.",
    "Reporting count unavailable."
)
define(
    "Top100_Reporting_Status",
    "Whether all, some or none of the candidate sectors have reported Top 100 turnover context.",
    "category",
    "ALL_CANDIDATE_SECTORS_REPORTED_TOP100_ONLY / PARTIAL_CANDIDATE_SECTOR_REPORTING_TOP100_ONLY / NO_REPORTED_TOP100_CONTEXT",
    "Candidate-sector-set reporting coverage", "FY2024-25", "P3-SRC-001",
    "ALL still covers Top 100 records only. PARTIAL leaves some candidate sectors unknown; "
    "NO_REPORTED does not mean zero economic activity.",
    "Reporting status absent."
)
define(
    "Unreported_Candidate_Sectors",
    "Candidate sectors without a matching reported NME Top 100 turnover record in the state.",
    "text list", "Not applicable", "Top 100 reporting gaps",
    "FY2024-25", "P3-SRC-001",
    "Do not infer zero turnover for these sectors. A blank list means no "
    "unreported sectors within this candidate set, not complete coverage of all CMEs.",
    "No unreported candidate sector in the reviewed set."
)
define(
    "Actual_Affected_CME_Organisation_Count",
    "Reserved field for a measured count of organisations affected by the candidate occupation's workforce problem.",
    "nullable numeric", "organisations", "Actual occupation-related CME exposure",
    "Not measured", "P3-SRC-001; P3-SRC-007",
    "Unavailable in this package. Do not substitute 239, 147, state totals "
    "or counts of broad sector links.",
    "Not measured. All 88 values intentionally blank."
)
define(
    "Actual_Affected_CME_Organisation_Count_Status",
    "Availability status of the measured affected-organisation count.",
    "category", "NOT_MEASURED", "Actual CME organisation exposure",
    "Not measured", "P3-SRC-001; P3-SRC-007",
    "Explicit evidence gap; not evidence that zero organisations are affected.",
    "Measurement status absent."
)
define(
    "Q3_Candidate_Use",
    "Instruction describing the shortlist's permitted use in Q3.",
    "text", "Not applicable", "Q3 investigation shortlist",
    "Not applicable", "P3-SRC-007; P3-SRC-009",
    "Use to guide employer consultation and further assessment, not as "
    "a validated investment ranking or estimate of intervention impact.",
    "Candidate-use instruction absent."
)
define(
    "Top100_Context_Use",
    "Instruction describing Top 100 subset coverage and repetition across candidates.",
    "text", "Not applicable", "Q3 economic context",
    "FY2024-25", "P3-SRC-001",
    "Retain reporting status and source IDs. Do not sum repeated "
    "candidate-sector-set totals or fill missing turnover with zero.",
    "Top 100 use instruction absent."
)
define(
    "State_Rating_Use",
    "Instruction distinguishing retained state flags from national official rating annotations.",
    "text", "Not applicable", "State and national rating interpretation",
    "2025 OSL", "P3-SRC-007; P3-SRC-009",
    "National interpretation categories are repeated across states. "
    "They are not independent state severity measures.",
    "State-rating instruction absent."
)
define(
    "Delivery_Source_File",
    "Repository path of the prepared Q3 candidate-state NME-trace input.",
    "text path", "Not applicable", "Transformation lineage",
    "Not applicable", "P3-SRC-001; P3-SRC-007; P3-SRC-008",
    "Resolve the prepared file and phase logs for retained Q3 values and source links.",
    "Transformation lineage missing."
)

undefined = sorted(set(fields) - set(definitions))
extra = sorted(set(definitions) - set(fields))
if undefined or extra:
    raise ValueError(f"Header mismatch: undefined={undefined}; extra={extra}")
if len(fields) != 57 or len(data) != 88:
    raise ValueError("Unexpected Q3 dimensions.")
if any(None in row or any(v is None for v in row.values()) for row in data):
    raise ValueError("Malformed analysis CSV row.")

new_rows = []
key_fields = {"ANZSCO_v13_Unit_Group", "State"}
for position, field in enumerate(fields, start=1):
    definition = definitions[field]
    for source_id in definition["Source_IDs"].split("; "):
        if source_id not in valid_ids:
            raise ValueError(f"Unknown Source_ID: {source_id}")
    new_rows.append({
        "Delivery_File": filename,
        "Column_Position": str(position),
        "Column_Name": field,
        "Row_Grain": "One candidate occupation and state per row.",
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
print(f"Q3 DEFINITIONS: {len(new_rows)}")
print("Q3 COLUMN COVERAGE: 57/57")
print("KEY DEFINITIONS: 2")
print(f"PREVIOUS OTHER DEFINITIONS RETAINED: {len(retained)}")
print(f"TOTAL DICTIONARY DEFINITIONS SO FAR: {len(combined)}")
print("UNDEFINED Q3 COLUMNS: 0")
print("UNKNOWN SOURCE IDs: 0")
print("DUPLICATE FILE-COLUMN DEFINITIONS: 0")
print("WRITE/READ MISMATCHES: 0")
print("ANALYSIS CSV MODIFICATIONS: 0")
print("DICTIONARY STATUS: IN_PREPARATION")
print("PACKAGE STATUS: IN_PREPARATION")
