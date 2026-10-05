from pathlib import Path
import csv

repo = Path(__file__).resolve().parents[4]
delivery = repo / "persona3/analysis/integrated/final_delivery"
filename = "Persona3_Q1_Sector_State_Context.csv"
source = delivery / filename
target = delivery / "Persona3_Data_Dictionary.csv"

with source.open(encoding="utf-8-sig", newline="") as handle:
    reader = csv.DictReader(handle)
    fields = reader.fieldnames or []
    data = list(reader)

definitions = {}

def define(field, meaning, dtype, unit, scope, period, source_ids, rule, blank):
    if field in definitions:
        raise ValueError(f"Duplicate definition: {field}")
    definitions[field] = {
        "Definition": meaning,
        "Recommended_Data_Type": dtype,
        "Unit": unit,
        "Measure_Scope": scope,
        "Reference_Period": period,
        "Source_IDs": source_ids,
        "Aggregation_And_Use_Rule": rule,
        "Blank_Meaning": blank,
    }

define(
    "CME_Sector", "CME sector label used in the selected NME analysis.",
    "text", "Not applicable", "Selected CME sector", "Not applicable",
    "P3-SRC-001",
    "Part of the sector-state key. Not an ANZSIC division code.",
    "Not permitted for a key."
)
define(
    "State", "Australian state or territory abbreviation.",
    "text", "Not applicable", "NSW, VIC, QLD, SA, WA, TAS, NT or ACT",
    "Not applicable", "P3-SRC-001",
    "Part of the sector-state key. This file contains no national total row.",
    "Not permitted for a key."
)
define(
    "State_Name", "Full name of the state or territory.",
    "text", "Not applicable", "State or territory", "Not applicable",
    "P3-SRC-007",
    "Display label; use State as the geographic join key.",
    "Missing display label; not a numeric zero."
)
define(
    "Mapped_ANZSIC_Divisions",
    "Team-recorded broad ANZSIC divisions associated with the CME sector.",
    "text or list", "Not applicable", "Broad industry mapping",
    "Classification mapping; not a measurement period", "P3-SRC-007",
    "Mapping supports context only. Do not infer equivalent populations or measured CME occupation demand.",
    "Mapping not documented."
)
define(
    "Mapping_Confidence",
    "Team-assigned confidence in the broad CME-sector-to-industry mapping.",
    "category", "HIGH / MEDIUM / LOW", "Sector mapping",
    "Not applicable", "P3-SRC-007",
    "Qualitative assessment, not a statistical probability. Motoring is LOW.",
    "Confidence not documented."
)

sector_metrics = [
    ("Sector_National_CME_Organisations", "Organisation count", "organisations",
     "Reported number of CME organisations in this sector nationally."),
    ("Sector_National_Turnover_AUD", "Turnover", "AUD",
     "Reported national CME sector turnover."),
    ("Sector_National_Assets_AUD", "Assets", "AUD",
     "Reported national CME sector assets."),
    ("Sector_National_Direct_Employment", "Direct employment",
     "reported direct-employment count",
     "Reported national CME sector direct employment; preserve the NME definition.")
]
for field, metric, unit, meaning in sector_metrics:
    define(
        field, meaning, "numeric", unit, "National sector total",
        "FY2024-25; consult linked NME record", "P3-SRC-001",
        "Repeated across eight state rows. Deduplicate by sector and source Record_ID before reporting the national figure. Do not allocate it to states or infer affected organisations.",
        "Not reported; do not replace with zero."
    )

state_metrics = [
    ("State_All_CME_Organisations", "organisations",
     "Reported number of organisations across all CME sectors in this state."),
    ("State_All_CME_Turnover_AUD", "AUD",
     "Reported turnover across all CME sectors in this state."),
    ("State_All_CME_Direct_Employment", "reported direct-employment count",
     "Reported direct employment across all CME sectors in this state.")
]
for field, unit, meaning in state_metrics:
    define(
        field, meaning, "numeric", unit, "State total across all CME sectors",
        "FY2024-25; consult linked NME record", "P3-SRC-001",
        "Repeated across five sector rows. Deduplicate by state and source Record_ID. Do not interpret as the selected sector's state figure.",
        "Not reported; do not replace with zero."
    )

define(
    "Top100_Sector_State_Turnover_AUD",
    "Reported NME Top 100 turnover for the matching sector-state combination.",
    "numeric", "AUD", "Reported Top 100 organisations only",
    "FY2024-25", "P3-SRC-001",
    "Subset context, not the turnover of all CMEs in this sector and state. Any aggregation must retain Top 100 coverage and disclose unreported combinations.",
    "No matching reported record; unknown, not observed zero."
)
define(
    "Top100_Reporting_Status",
    "Whether a matching NME Top 100 sector-state turnover record is reported.",
    "category", "OBSERVED_TOP100_ONLY / NOT_REPORTED",
    "Sector-state Top 100 record availability", "FY2024-25", "P3-SRC-001",
    "Use alongside turnover. NOT_REPORTED must not be treated as zero turnover.",
    "Status missing; requires review."
)
define(
    "Sector_State_CME_Organisation_Count",
    "Reserved field for a measured CME organisation count jointly by sector and state.",
    "nullable numeric", "organisations", "Sector and state jointly",
    "Not available", "P3-SRC-001; P3-SRC-007",
    "Unavailable in this package. Do not construct by multiplying or allocating national sector and all-sector state totals.",
    "Unavailable evidence. All 40 values intentionally blank."
)
define(
    "Sector_State_CME_Organisation_Count_Status",
    "Availability status of the joint sector-state CME organisation count.",
    "category", "MISSING", "Sector and state jointly", "Not available",
    "P3-SRC-001; P3-SRC-007",
    "Documents a remaining evidence gap; MISSING does not mean no organisations.",
    "Status missing; requires review."
)

record_links = {
    "NME_Sector_Organisations_Record_ID": "Sector_National_CME_Organisations",
    "NME_Sector_Turnover_Record_ID": "Sector_National_Turnover_AUD",
    "NME_Sector_Assets_Record_ID": "Sector_National_Assets_AUD",
    "NME_Sector_Employment_Record_ID": "Sector_National_Direct_Employment",
    "NME_State_Organisations_Record_ID": "State_All_CME_Organisations",
    "NME_State_Turnover_Record_ID": "State_All_CME_Turnover_AUD",
    "NME_State_Employment_Record_ID": "State_All_CME_Direct_Employment",
    "NME_Top100_Sector_State_Turnover_Record_ID": "Top100_Sector_State_Turnover_AUD",
}
for field, linked_measure in record_links.items():
    define(
        field,
        f"NME master Record_ID supporting {linked_measure}.",
        "text identifier", "Not applicable", "Source observation",
        "See linked NME record", "P3-SRC-001",
        "Join to Record_ID in the NME analysis master. Repeated IDs are repeated references, not additional observations.",
        "No source link; for Top 100 this occurs when the combination is not reported."
    )

notes = {
    "National_Sector_Total_Use":
        "Instruction for using national sector totals repeated across state rows.",
    "State_CME_Total_Use":
        "Instruction for using all-sector state totals repeated across sector rows.",
    "Top100_Turnover_Use":
        "Instruction describing observed Top 100 coverage or unreported turnover.",
    "Sector_State_CME_Count_Use":
        "Instruction prohibiting inference of missing joint sector-state organisation counts.",
    "NME_Interpretation":
        "Explanation of the different grains and populations of the NME measures.",
    "Q1_Workforce_Evidence_Use":
        "Instruction for relating Q1 economic context to the separate workforce evidence."
}
for field, meaning in notes.items():
    define(
        field, meaning, "text", "Not applicable",
        "Interpretation instruction", "Not applicable",
        "P3-SRC-001; P3-SRC-007",
        "Read before analysis. This is documentation, not a numeric measure or evidence-strength score.",
        "Instruction absent; requires review."
    )

define(
    "Delivery_Source_File",
    "Repository path of the validated prepared CSV used to build this delivery table.",
    "text path", "Not applicable", "Transformation lineage",
    "Not applicable", "P3-SRC-001; P3-SRC-007",
    "Use to trace delivery fields back to the intermediate preparation output.",
    "Lineage path missing."
)
define(
    "NME_Source_Master",
    "Repository path of the NME analysis master containing the linked Record_ID values.",
    "text path", "Not applicable", "Source lineage",
    "Not applicable", "P3-SRC-001",
    "Open the master and resolve Record_ID links for period, scope, unit and original source details.",
    "Source master path missing."
)

undefined = sorted(set(fields) - set(definitions))
extra = sorted(set(definitions) - set(fields))
if undefined or extra:
    raise ValueError(f"Definition/header mismatch: undefined={undefined}; extra={extra}")
if len(fields) != 32 or len(data) != 40:
    raise ValueError("Unexpected Q1 context dimensions.")

with (delivery / "Persona3_Source_Index.csv").open(
    encoding="utf-8-sig", newline=""
) as handle:
    valid_source_ids = {row["Source_ID"] for row in csv.DictReader(handle)}

new_rows = []
for position, field in enumerate(fields, start=1):
    definition = definitions[field]
    for source_id in definition["Source_IDs"].split("; "):
        if source_id not in valid_source_ids:
            raise ValueError(f"Unknown Source_ID: {source_id}")

    new_rows.append({
        "Delivery_File": filename,
        "Column_Position": str(position),
        "Column_Name": field,
        "Row_Grain": "One CME sector and state per row.",
        "Key_Role": "COMPOSITE_KEY" if field in {"CME_Sector", "State"} else "NON_KEY",
        **definition,
        "Observed_Populated_Rows": str(sum(bool(row[field].strip()) for row in data)),
        "Observed_Blank_Rows": str(sum(not row[field].strip() for row in data)),
    })

output_fields = list(new_rows[0])
existing = []
if target.exists():
    with target.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != output_fields:
            raise ValueError("Existing dictionary has a different schema.")
        existing = list(reader)

# Replace only this file's definitions; retain other completed sections.
combined = [
    row for row in existing if row["Delivery_File"] != filename
] + new_rows

keys = [(row["Delivery_File"], row["Column_Name"]) for row in combined]
if len(keys) != len(set(keys)):
    raise ValueError("Duplicate file-column dictionary definitions.")

with target.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(combined)

with target.open(encoding="utf-8-sig", newline="") as handle:
    restored = list(csv.DictReader(handle))
if restored != combined:
    raise ValueError("Dictionary write/read mismatch.")

print(f"OUTPUT: {target}")
print(f"Q1 CONTEXT DEFINITIONS: {len(new_rows)}")
print("Q1 CONTEXT COLUMN COVERAGE: 32/32")
print("KEY DEFINITIONS: 2")
print(f"TOTAL DICTIONARY DEFINITIONS SO FAR: {len(combined)}")
print("UNDEFINED Q1 CONTEXT COLUMNS: 0")
print("UNKNOWN SOURCE IDs: 0")
print("DUPLICATE FILE-COLUMN DEFINITIONS: 0")
print("WRITE/READ MISMATCHES: 0")
print("ANALYSIS CSV MODIFICATIONS: 0")
print("DICTIONARY STATUS: IN_PREPARATION")
print("PACKAGE STATUS: IN_PREPARATION")
