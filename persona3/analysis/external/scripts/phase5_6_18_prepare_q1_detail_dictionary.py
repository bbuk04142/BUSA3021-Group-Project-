from pathlib import Path
import csv

repo = Path(__file__).resolve().parents[4]
delivery = repo / "persona3/analysis/integrated/final_delivery"
filename = "Persona3_Q1_Sector_Occupation_State_Detail.csv"
target = delivery / "Persona3_Data_Dictionary.csv"

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames or [], list(reader)

fields, data = read_csv(delivery / filename)
output_fields, existing = read_csv(target)
_, sources = read_csv(delivery / "Persona3_Source_Index.csv")
valid_source_ids = {row["Source_ID"] for row in sources}

definitions = {}

def define(field, meaning, dtype, unit, scope, period, ids, rule, blank):
    if field in definitions:
        raise ValueError(f"Duplicate definition: {field}")
    definitions[field] = {
        "Definition": meaning,
        "Recommended_Data_Type": dtype,
        "Unit": unit,
        "Measure_Scope": scope,
        "Reference_Period": period,
        "Source_IDs": ids,
        "Aggregation_And_Use_Rule": rule,
        "Blank_Meaning": blank,
    }

define(
    "CME_Sector", "Selected CME sector associated through a broad industry occupation link.",
    "text", "Not applicable", "Selected CME sector", "Not applicable",
    "P3-SRC-006; P3-SRC-007",
    "Part of the composite key. A sector link does not establish measured CME employment.",
    "Not permitted for a key."
)
define(
    "ANZSCO_v13_Unit_Group", "Four-digit ANZSCO Version 1.3 occupation identifier.",
    "text identifier", "Not applicable", "Occupation unit group", "ANZSCO Version 1.3",
    "P3-SRC-006; P3-SRC-012; P3-SRC-013",
    "Part of the composite key. Preserve as text and use documented correspondence when comparing classification versions.",
    "Not permitted for a key."
)
define(
    "Occupation_v13", "Team-recorded occupation title associated with the Version 1.3 code.",
    "text", "Not applicable", "Occupation label", "ANZSCO Version 1.3",
    "P3-SRC-006",
    "Display label; join using the code. Similar titles do not establish identical scope.",
    "Title not recorded."
)
define(
    "State", "Australian state or territory abbreviation.",
    "text", "Not applicable", "State or territory", "Not applicable",
    "P3-SRC-007",
    "Part of the composite key. No national total row is included.",
    "Not permitted for a key."
)
define(
    "State_Name", "Full state or territory name.",
    "text", "Not applicable", "State or territory", "Not applicable",
    "P3-SRC-007",
    "Display label; use State for geographic joins.",
    "Display label not recorded."
)

for field, scope, meaning in [
    ("Team_State_In_Shortage", "Occupation-state",
     "Original team-derived state shortage Boolean."),
    ("Team_National_In_Shortage", "National occupation",
     "Original team-derived national shortage Boolean.")
]:
    define(
        field, meaning, "Boolean", "True / False", scope, "2025 OSL",
        "P3-SRC-006; P3-SRC-007; P3-SRC-009",
        "Retained for lineage, not a replacement for official categorical ratings. Read mapping and final-use notes; True does not distinguish national S from regional R.",
        "Team flag unavailable; not False."
    )

define(
    "Team_Jurisdictions_In_Shortage",
    "Team-derived number of jurisdictions flagged for shortage for this occupation.",
    "integer", "jurisdictions", "Occupation across eight jurisdictions", "2025 OSL",
    "P3-SRC-006; P3-SRC-007; P3-SRC-009",
    "Repeated by sector and state. Do not sum rows. This is geographic coverage, not shortage severity.",
    "Count unavailable; not zero."
)
define(
    "Team_Driver", "Retained team occupation-level shortage-driver category.",
    "category", "Driver label", "National occupation driver evidence", "2025 OSD",
    "P3-SRC-006; P3-SRC-010",
    "Repeated across state and sector rows. Not a local or CME-specific diagnosis. Uncertain must not be assigned to a specific intervention; inspect classification notes.",
    "No driver populated in the team input; this is not evidence of no recruitment or retention problem."
)
define(
    "National_Growth_2025_2035",
    "Retained projected proportional national employment change from 2025 to 2035.",
    "numeric", "fraction; 0.10 means 10%", "National occupation projection",
    "May 2025-May 2035", "P3-SRC-006; P3-SRC-011",
    "Repeated across sectors and states. Do not sum or interpret as state-specific growth. Review split classification scope.",
    "Projection unavailable; not zero growth."
)

for suffix, period in [
    ("2025_08", "August 2025"),
    ("2026_07", "July 2026"),
    ("2026_08", "August 2026")
]:
    define(
        f"IVI_3Month_Average_{suffix}",
        "Official three-month moving average of online job advertisements for the occupation and state.",
        "numeric", "online advertisements; three-month average",
        "Whole-economy occupation-state", period, "P3-SRC-008",
        "Repeated across linked CME sectors: never sum across sectors. Not CME vacancies or shortage severity. Series is not seasonally adjusted or trended; overlapping averages are not independent monthly counts.",
        "No matched official value; code 4518 is absent. A populated zero remains an observed zero."
    )

define(
    "IVI_Match_Status", "Whether the selected code-state has a matching official IVI row.",
    "category", "MATCHED / NO_IVI_CODE", "IVI row availability",
    "Selected IVI periods", "P3-SRC-008",
    "MATCHED confirms a source-row match, not equivalent classification scope or CME-specific demand.",
    "Status absent; requires review."
)
define(
    "IVI_Title_Match_Status", "Comparison of the IVI and team occupation titles.",
    "category", "MATCH / TITLE_DIFFERENCE / NOT_APPLICABLE",
    "Occupation title comparison", "Selected IVI release",
    "P3-SRC-006; P3-SRC-008",
    "Code 1311 has a title difference requiring scope caution. A title match alone does not validate classification equivalence.",
    "Comparison status absent."
)

for field, meaning, dtype, unit in [
    ("IVI_Source_File", "Filename of the official IVI workbook.", "text", "Not applicable"),
    ("IVI_Source_Sheet", "Official workbook sheet used for IVI values.", "text", "Not applicable"),
    ("IVI_Source_Excel_Row", "One-based Excel row containing the matched IVI observation.", "nullable integer", "Excel row number"),
    ("IVI_Source_URL", "Recorded official IVI download URL.", "text URL", "Not applicable")
]:
    define(
        field, meaning, dtype, unit, "IVI source lineage",
        "August 2026 release", "P3-SRC-008",
        "Use with occupation code, state and date column to resolve the source. A recorded URL is not a fresh live-access check.",
        "No matching source row for Excel_Row; other blanks indicate missing provenance."
    )

industry_ids = "P3-SRC-014; P3-SRC-015; P3-SRC-016; P3-SRC-017"
for field, meaning in [
    ("JSA_Source_Division", "Broad JSA industry division supplying the occupation link."),
    ("JSA_Source_URL", "Recorded official industry profile URL supplying the occupation link."),
    ("JSA_Source_Grain", "Recorded level of the industry occupation evidence.")
]:
    define(
        field, meaning, "text", "Not applicable", "Broad industry occupation link",
        "Team industry reference: February 2026", industry_ids,
        "Division-level evidence is not establishment-level or CME-specific employment. Live profiles may change.",
        "Source linkage not documented."
    )

define(
    "Official_Top10_Code_Match",
    "Whether the retained occupation code matched the reviewed official industry top-ten code set.",
    "Boolean", "True / False", "Industry-occupation code-set check",
    "Reviewed industry profile evidence", industry_ids,
    "A successful code match validates the broad source link only; it does not establish a CME employer relationship.",
    "Code-set check not recorded."
)
define(
    "CME_Employment_Link_Status",
    "Explicit statement of whether employment in CME organisations is measured by this link.",
    "text status", "Not applicable", "CME employment-link limitation",
    "Not applicable", "P3-SRC-006; " + industry_ids,
    "All rows are NOT_MEASURED. Do not interpret broad industry presence as a measured CME occupation count.",
    "Link status undocumented."
)
define(
    "Sector_Share_Use",
    "Restriction on using the linked occupation set as a sector shortage share.",
    "text status", "Not applicable", "Broad sector proxy use", "Not applicable",
    "P3-SRC-006; " + industry_ids,
    "Other sectors are broad-division proxies only. Motoring is HOLD because its two broad division lists do not establish a CME shortage share.",
    "Use restriction absent."
)
define(
    "Sector_Classification_Note",
    "Specific classification caution retained from the sector-link review.",
    "text", "Not applicable", "Sector-occupation mapping exception",
    "Classification review", "P3-SRC-006; P3-SRC-012; P3-SRC-013",
    "Read alongside official rating interpretation; this is not a numerical confidence score.",
    "No specific note populated; not proof that the link is exact."
)
define(
    "Shared_Division_Note",
    "Caution concerning multiple CME sectors linked to the same broad industry evidence.",
    "text", "Not applicable", "Shared broad industry mapping",
    "Not applicable", "P3-SRC-006; P3-SRC-007",
    "Shared division evidence is not an independent workforce observation for each CME sector.",
    "No shared-division note populated."
)
define(
    "Same_Occupation_Linked_Sector_Count",
    "Number of distinct selected CME sectors linked to this occupation.",
    "integer", "selected linked sectors", "Occupation across selected sectors",
    "Selected analysis scope", "P3-SRC-006; " + industry_ids,
    "Repeated across sector-state rows. Count describes reviewed broad links, not confirmed CME employers or all sectors in the economy.",
    "Linked-sector count unavailable."
)
define(
    "IVI_Interpretation",
    "Instruction describing the whole-economy scope and sector repetition of IVI.",
    "text", "Not applicable", "IVI interpretation", "Not applicable",
    "P3-SRC-008",
    "Read before aggregation; do not sum repeated occupation-state values across sectors.",
    "Interpretation instruction absent."
)
define(
    "CME_Sector_State_Organisation_Count_Status",
    "Availability of a measured joint CME-sector-by-state organisation count.",
    "category", "NOT_AVAILABLE", "Sector-state organisation evidence",
    "Not available", "P3-SRC-001; P3-SRC-007",
    "No count can be inferred from occupation links or national and state marginal totals.",
    "Availability status absent."
)

define(
    "ANZSCO_2022_Unit_Groups",
    "Team-recorded 2022 occupation codes mapped from the Version 1.3 unit group.",
    "text list", "Not applicable", "Classification correspondence",
    "ANZSCO 2022", "P3-SRC-006; P3-SRC-012; P3-SRC-013",
    "Preserve one-to-many and partial relationships. Do not treat all mapped groups as equivalent to the original occupation.",
    "Mapped codes unavailable."
)
define(
    "Official_OSL_National_Ratings_By_2022_Code",
    "Official national OSL rating, or explicit absence marker, for each mapped 2022 code.",
    "text code-rating list", "Categorical rating; not severity",
    "National mapped occupation ratings", "2025 OSL", "P3-SRC-009",
    "Preserve S, R and NS distinctions. NO_OFFICIAL_ROW means unresolved coverage, not NS. These national ratings are repeated on state rows.",
    "Rating evidence not recorded."
)
define(
    "Official_OSL_Source_Rows",
    "Recorded Excel row references for available mapped official OSL codes.",
    "text row-reference list", "One-based Excel row references",
    "Official rating lineage", "2025 OSL", "P3-SRC-009",
    "Use with mapped codes and the official workbook. Populated references do not guarantee that every mapped code has coverage.",
    "No source row recorded; some occupations have no mapped official row."
)
define(
    "Shortage_Interpretation_Status",
    "Final-use category distinguishing confirmed national S, NS, regional R, mixed mappings and incomplete official coverage.",
    "category", "Interpretation status", "National occupation interpretation",
    "2025 OSL and classification review", "P3-SRC-009; P3-SRC-012; P3-SRC-013",
    "Count distinct occupations, not repeated sector-state rows. MIXED_MAPPED_RATINGS_HOLD for 2254 must not become a blanket shortage flag.",
    "Interpretation status absent."
)
define(
    "Shortage_Final_Use_Note",
    "Explicit restriction on interpreting the occupation's official shortage evidence.",
    "text", "Not applicable", "Occupation rating use",
    "2025 OSL and classification review", "P3-SRC-009; P3-SRC-012; P3-SRC-013",
    "Read before conclusions. Confirmed wider-labour-market shortage is not a measured shortage within CME organisations.",
    "Final-use instruction absent."
)
define(
    "Official_OSL_Source_URL", "Recorded official OSL publication page.",
    "text URL", "Not applicable", "Official rating provenance", "2025 OSL",
    "P3-SRC-009",
    "Use the retained 2025 workbook and row references; the live publication page can change.",
    "Publication reference absent."
)
define(
    "Crosswalk_Type_Classmate",
    "Team classification-link type, such as ONE_TO_ONE or ONE_TO_MANY.",
    "category", "Mapping type", "Version 1.3 to 2022 correspondence",
    "Classification versions", "P3-SRC-006; P3-SRC-012; P3-SRC-013",
    "Mapping type is not proof of identical occupational scope; read confidence and exception notes.",
    "Mapping type undocumented."
)
define(
    "Crosswalk_Confidence_Classmate",
    "Retained team classification confidence, such as HIGH or PARTIAL.",
    "category", "Mapping confidence", "Classification correspondence",
    "Classification versions", "P3-SRC-006; P3-SRC-012; P3-SRC-013",
    "Qualitative assessment, not a probability. PARTIAL mappings require explicit interpretation restrictions.",
    "Mapping confidence undocumented."
)
define(
    "Classification_Review_Note",
    "Occupation-specific caution covering mapping, rating, title or IVI availability.",
    "text", "Not applicable", "Selected occupation exceptions",
    "Multiple reference periods", "P3-SRC-006; P3-SRC-008; P3-SRC-009; P3-SRC-012; P3-SRC-013",
    "Use with the status columns; a blank note does not independently prove complete evidence.",
    "No specific exception note populated."
)
define(
    "State_Shortage_Interpretation",
    "Instruction distinguishing the retained team state flag from national official interpretation annotations.",
    "text", "Not applicable", "State versus national rating use",
    "2025 OSL", "P3-SRC-007; P3-SRC-009",
    "Do not reinterpret repeated national statuses as independently checked categorical state ratings or as state shortage severity.",
    "State-use instruction absent."
)

for field, meaning, ids in [
    ("Delivery_Detail_Source_File",
     "Repository path of the validated prepared sector-occupation-state detail.",
     "P3-SRC-006; P3-SRC-007; P3-SRC-008"),
    ("Delivery_Rating_Source_File",
     "Repository path of the prepared occupation-level official rating review.",
     "P3-SRC-006; P3-SRC-009; P3-SRC-012; P3-SRC-013")
]:
    define(
        field, meaning, "text path", "Not applicable", "Transformation lineage",
        "Not applicable", ids,
        "Resolve this path to inspect the intermediate input and its validation log.",
        "Transformation lineage missing."
    )

undefined = sorted(set(fields) - set(definitions))
extra = sorted(set(definitions) - set(fields))
if undefined or extra:
    raise ValueError(f"Header mismatch: undefined={undefined}; extra={extra}")
if len(fields) != 42 or len(data) != 480:
    raise ValueError("Unexpected Q1 detail dimensions.")
if any(None in row or any(v is None for v in row.values()) for row in data):
    raise ValueError("Malformed analysis CSV row.")

new_rows = []
key_fields = {"CME_Sector", "ANZSCO_v13_Unit_Group", "State"}

for position, field in enumerate(fields, start=1):
    definition = definitions[field]
    for source_id in definition["Source_IDs"].split("; "):
        if source_id not in valid_source_ids:
            raise ValueError(f"Unknown Source_ID: {source_id}")

    new_rows.append({
        "Delivery_File": filename,
        "Column_Position": str(position),
        "Column_Name": field,
        "Row_Grain": "One CME sector, occupation and state per row.",
        "Key_Role": "COMPOSITE_KEY" if field in key_fields else "NON_KEY",
        **definition,
        "Observed_Populated_Rows": str(sum(bool(row[field].strip()) for row in data)),
        "Observed_Blank_Rows": str(sum(not row[field].strip() for row in data)),
    })

if list(new_rows[0]) != output_fields:
    raise ValueError("Dictionary schema differs from the existing section.")

retained = [row for row in existing if row["Delivery_File"] != filename]
combined = retained + new_rows
keys = [(row["Delivery_File"], row["Column_Name"]) for row in combined]
if len(keys) != len(set(keys)):
    raise ValueError("Duplicate file-column definitions.")

with target.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=output_fields)
    writer.writeheader()
    writer.writerows(combined)

_, restored = read_csv(target)
if restored != combined:
    raise ValueError("Dictionary write/read mismatch.")

print(f"OUTPUT: {target}")
print(f"Q1 DETAIL DEFINITIONS: {len(new_rows)}")
print("Q1 DETAIL COLUMN COVERAGE: 42/42")
print("KEY DEFINITIONS: 3")
print(f"PREVIOUS OTHER DEFINITIONS RETAINED: {len(retained)}")
print(f"TOTAL DICTIONARY DEFINITIONS SO FAR: {len(combined)}")
print("UNDEFINED Q1 DETAIL COLUMNS: 0")
print("UNKNOWN SOURCE IDs: 0")
print("DUPLICATE FILE-COLUMN DEFINITIONS: 0")
print("WRITE/READ MISMATCHES: 0")
print("ANALYSIS CSV MODIFICATIONS: 0")
print("DICTIONARY STATUS: IN_PREPARATION")
print("PACKAGE STATUS: IN_PREPARATION")
