from pathlib import Path
import csv

repo = Path(__file__).resolve().parents[4]
delivery = repo / "persona3/analysis/integrated/final_delivery"
filename = "Persona3_WCM_Organisation_Context.csv"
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
wcm_ids = "P3-SRC-002; P3-SRC-004"

def define(field, meaning, dtype, unit, scope, period, ids, rule, blank):
    if field in definitions:
        raise ValueError(f"Duplicate definition: {field}")
    definitions[field] = dict(zip(definition_fields, [
        meaning, dtype, unit, scope, period, ids, rule, blank
    ]))

define(
    "Analysis_Record_ID",
    "Unique observation identifier in the WCM Persona 3 analysis master.",
    "text identifier", "Not applicable", "One analysis observation",
    "Not applicable", "P3-SRC-004",
    "Primary key. Resolve against the WCM analysis master; do not confuse observation count with organisation count.",
    "Not permitted for the primary key."
)
define(
    "Record_Level", "Recorded level of the source observation.",
    "category", "Organisation", "Selected named organisation",
    "Not applicable", "P3-SRC-004",
    "This delivery contains organisation-level observations only; global ranking counts are not included.",
    "Record level not documented."
)
define(
    "Organisation_Match_Key",
    "Prepared organisation identifier used within the WCM analysis workflow.",
    "text identifier", "Not applicable", "Named organisation",
    "Not applicable", "P3-SRC-004",
    "Groups observations within WCM. It is not an ABN or a verified NME organisation match.",
    "Organisation identifier not recorded."
)
define(
    "Organisation_Name",
    "Name of the selected Australian organisation as retained in the WCM analysis.",
    "text", "Not applicable", "Three selected Australian ranked organisations",
    "2025 edition; underlying observations for 2023", wcm_ids,
    "Multiple metric rows refer to the same organisation. Count distinct organisation keys, not rows. Name similarity does not validate overlap with NME.",
    "Organisation name not recorded."
)
define(
    "Country", "Country label retained for the selected organisation.",
    "text", "Australia", "Organisation country context",
    "WCM source reference", wcm_ids,
    "Country context does not identify a state, establishment or workforce location.",
    "Country not recorded."
)
define(
    "WCM_Economic_Activity",
    "WCM economic-activity category assigned to the organisation.",
    "text category", "Not applicable", "WCM organisation activity classification",
    "2025 edition", wcm_ids,
    "Not an approved ANZSIC or NME sector crosswalk. Do not join sectors merely by similar labels.",
    "Activity category not recorded."
)
define(
    "Metric", "Identifier of the economic, ranking or employee measure.",
    "text category", "See Unit",
    "Organisation-specific reported measure", "See Measure_Period", wcm_ids,
    "Read with Value, Unit and coverage. The gdp_rank_2023 label refers to the turnover/GDP-per-capita ranking, not a ranking of GDP contribution.",
    "Metric not recorded."
)
define(
    "Value", "Numeric value of the measure identified by Metric.",
    "numeric", "Variable: see Unit",
    "Organisation-specific reported observation", "See Measure_Period", wcm_ids,
    "Never sum this column across different metrics. USD turnover, ranks, ratios and employee counts are different measures. No cross-sector economic total is established.",
    "Observation not reported; not zero."
)
define(
    "Unit", "Reported unit or measurement-unit explanation for Value.",
    "text category", "Ranking position / USD billions / WCM reported ratio / employee unit",
    "Observation-specific unit", "See Measure_Period", wcm_ids,
    "Turnover is in USD billions, not AUD. For employees, use Employee_Measure_Type to distinguish Headcount and FTE.",
    "Unit not documented; do not interpret Value without it."
)
define(
    "Measure_Period", "Period or date associated with the individual measure.",
    "text period", "Year or date",
    "Observation reference period", "2023 or 2023-09-30 in this delivery", wcm_ids,
    "Keep separate from the 2025 publication year and NME FY2024-25. Do not assume simultaneous observations.",
    "Measure reference period not documented."
)
define(
    "Ranking_Coverage", "WCM ranking population associated with the observation.",
    "text category", "Not applicable",
    "Turnover Top 300 or turnover/GDP-per-capita ranking coverage",
    "2025 edition", wcm_ids,
    "Ranking inclusion is selected coverage, not a census of Australian CMEs. Two rankings can include the same organisation.",
    "Ranking coverage not documented."
)
define(
    "Population_Scope", "Description of the population represented by the record.",
    "text", "Not applicable", "Selected Australian WCM ranked organisation",
    "2025 edition", wcm_ids,
    "Three named examples do not represent all Australian CME organisations or a full sector population.",
    "Population scope not documented."
)
define(
    "Employee_Measure_Type", "Measurement basis of an employee observation.",
    "category", "Headcount when populated in this delivery",
    "Organisation employee observation", "2023-09-30 for the retained CBH observation",
    wcm_ids,
    "Only the CBH employee row is populated. Headcount is not FTE and must not be mixed with FTE without an explicit method.",
    "Not populated for non-employee metrics; does not imply zero employees."
)
define(
    "Employee_Reference_Date", "Reference date for the employee observation.",
    "date text", "YYYY-MM-DD", "Organisation employee observation",
    "2023-09-30 when populated", wcm_ids,
    "Use with the employee metric and measurement type. Not the reference date for every financial or ranking observation.",
    "Not populated for non-employee metrics."
)
define(
    "Economic_Data_Source", "Economic-data source attribution retained from the WCM master.",
    "text", "Not applicable", "Source attribution",
    "See source observation", wcm_ids,
    "Retained attribution is provenance information; it does not mean this package independently re-audited the organisation's original accounts.",
    "Attribution not documented."
)
define(
    "Source_PDF_Page", "Recorded PDF page reference for the observation.",
    "integer", "PDF page reference", "WCM report source location",
    "2025 edition", wcm_ids,
    "Resolve against the verified 172-page PDF. PDF page references may differ from printed page labels.",
    "PDF page reference not recorded."
)
define(
    "Source_Master", "Underlying WCM structured source-master path retained from the analysis master.",
    "text path", "Not applicable", "Upstream source lineage",
    "Not applicable", "P3-SRC-004",
    "An upstream structured file, distinct from the team-facing analysis master and the original PDF.",
    "Upstream source path not documented."
)
define(
    "Analysis_Source_Output", "Analysis-output reference retained from the WCM analysis master.",
    "text path or reference", "Not applicable", "Intermediate analysis lineage",
    "Not applicable", "P3-SRC-004",
    "Use for tracing the analysis workflow. Not an additional independent data source.",
    "Analysis-output reference not recorded."
)
define(
    "Relevant_Questions", "Question-use labels retained from the WCM analysis master.",
    "text list", "Q1 / Q3 labels", "Intended contextual use",
    "Not applicable", "P3-SRC-004",
    "A relevance label does not establish that WCM can answer the question alone. WCM supplies no occupation shortage or shortage-driver evidence for Q2.",
    "Question use not documented."
)
define(
    "Interpretation_Note", "Source-analysis explanation of the observation's scope and limitations.",
    "text", "Not applicable", "Observation interpretation",
    "Not applicable", wcm_ids,
    "Read with Metric, Unit, period and ranking coverage. The turnover/GDP-per-capita ratio is not GDP contribution.",
    "Interpretation note not recorded."
)
define(
    "Delivery_Source_Master", "Repository path of the WCM analysis master used to prepare the delivery file.",
    "text path", "Not applicable", "Delivery transformation lineage",
    "Not applicable", "P3-SRC-004",
    "Resolve Analysis_Record_ID in this master to inspect the original retained observation.",
    "Delivery source-master path missing."
)
define(
    "Persona3_Context_Use", "Instruction restricting WCM to selected organisation-level context.",
    "text", "Not applicable", "Persona 3 contextual use",
    "Not applicable", wcm_ids,
    "Separate reference examples only. Do not use these records to estimate CME workforce shortages, sector-state organisation counts or intervention impact.",
    "Context-use instruction absent."
)

undefined = sorted(set(fields) - set(definitions))
extra = sorted(set(definitions) - set(fields))
if undefined or extra:
    raise ValueError(f"Header mismatch: undefined={undefined}; extra={extra}")
if len(fields) != 22 or len(data) != 13:
    raise ValueError("Unexpected WCM delivery dimensions.")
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
        "Row_Grain": "One source observation per row; multiple metrics per organisation.",
        "Key_Role": "PRIMARY_KEY" if field == "Analysis_Record_ID" else "NON_KEY",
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
print(f"WCM DEFINITIONS: {len(new_rows)}")
print("WCM COLUMN COVERAGE: 22/22")
print("KEY DEFINITIONS: 1")
print(f"PREVIOUS OTHER DEFINITIONS RETAINED: {len(retained)}")
print(f"TOTAL DICTIONARY DEFINITIONS: {len(combined)}")
print("UNDEFINED WCM COLUMNS: 0")
print("UNKNOWN SOURCE IDs: 0")
print("DUPLICATE FILE-COLUMN DEFINITIONS: 0")
print("WRITE/READ MISMATCHES: 0")
print("ANALYSIS CSV MODIFICATIONS: 0")
print("DICTIONARY STATUS: ALL_SECTIONS_WRITTEN_PENDING_FULL_VALIDATION")
print("PACKAGE STATUS: IN_PREPARATION")
