import csv
from collections import Counter
from decimal import Decimal
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]
source = external / "outputs/prepared/phase5_3_q3_candidate_state_nme_trace.csv"
rating_source = external / "outputs/prepared/phase5_5_q2_official_rating_review.csv"
nme_source = repo / "persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv"
delivery = repo / "persona3/analysis/integrated/final_delivery"
output = delivery / "Persona3_Q3_Candidate_State_Evidence.csv"

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return list(reader), reader.fieldnames

def number(value):
    text = str(value).strip()
    if text.lower() in {"", "nan", "none", "null"}:
        return None
    result = Decimal(text)
    if not result.is_finite():
        raise ValueError(f"Non-finite numeric value: {value!r}")
    return result

rows, columns = read_csv(source)
ratings, _ = read_csv(rating_source)
nme, _ = read_csv(nme_source)

mapping = {
    "ANZSCO_v13_Unit_Group": "ANZSCO_v13_Unit_Group",
    "Occupation_v13": "Occupation_Group",
    "State": "State",
    "State_Name": "State_Name",
    "Team_Evidence_Order": "Evidence_Order",
    "Occupation_Major_Group": "Occupation_Major_Group",
    "Team_State_In_Shortage": "State_In_Shortage",
    "Team_Jurisdictions_In_Shortage": "Jurisdictions_In_Shortage",
    "Team_Driver": "Drivers",
    "Team_Driver_Status": "Driver_Status",
    "National_Growth_2025_2035": "Growth_2025_2035",
    "Linked_CME_Sector_Count": "CME_Sector_Count",
    "Linked_CME_Sectors": "CME_Sectors",
    "Mapped_ANZSIC_Divisions": "Mapped_ANZSIC_Divisions",
    "State_All_CME_Organisations": "State_All_CME_Organisations",
    "National_Candidate_Sector_Organisation_Context": "Potentially_Exposed_CME_Organisations_Context",
    "Team_Candidate_Sector_Count": "Candidate_Sector_Count",
    "Team_Candidate_Tier": "Candidate_Tier",
    "Team_Suggested_Initiative": "Suggested_Initiative",
    "Team_Evidence_Status": "Evidence_Status",
    "Team_Interpretation_Boundary": "Interpretation_Boundary",
    "IVI_Occupation_Title": "IVI_IVI_Occupation_Title",
    "IVI_3Month_Average_2025_08": "IVI_IVI_3Month_Average_2025_08",
    "IVI_3Month_Average_2026_07": "IVI_IVI_3Month_Average_2026_07",
    "IVI_3Month_Average_2026_08": "IVI_IVI_3Month_Average_2026_08",
    "IVI_Match_Status": "IVI_IVI_Match_Status",
    "IVI_Title_Match_Status": "IVI_Title_Match_Status",
    "IVI_Source_File": "IVI_Source_File",
    "IVI_Source_Sheet": "IVI_Source_Sheet",
    "IVI_Source_Excel_Row": "IVI_Source_Excel_Row",
    "IVI_Source_URL": "IVI_Source_URL",
    "IVI_Interpretation_Boundary": "IVI_Interpretation_Boundary",
    "NME_National_Candidate_Sectors_Record_IDs": "NME_National_Candidate_Sectors_Record_IDs",
    "NME_All_Sector_State_Organisations_Record_ID": "NME_All_Sector_State_Organisations_Record_ID",
    "NME_National_Sector_Context_Use": "NME_National_Sector_Context_Use",
    "NME_State_Context_Use": "NME_State_Context_Use",
}

rating_fields = [
    "Official_OSL_National_Ratings_By_2022_Code",
    "Shortage_Interpretation_Status",
    "Shortage_Final_Use_Note",
    "Official_OSL_Source_Rows",
    "Official_OSL_Source_URL",
    "CME_Employment_Link_Status",
    "Sector_Link_Interpretation",
]

if set(mapping.values()) - set(columns):
    raise ValueError("Required Q3 source columns are missing")

rating_index = {}
for row in ratings:
    code = row["ANZSCO_v13_Unit_Group"]
    if code in rating_index:
        raise ValueError(f"Duplicate rating code: {code}")
    rating_index[code] = row

top100_index = {}
for row in nme:
    if (
        row["Record_Level"] == "State x Industry"
        and row["Metric"] == "Top100_State_Industry_Turnover_AUD"
    ):
        key = (row["Industry"], row["State"])
        if key in top100_index:
            raise ValueError(f"Duplicate NME Top 100 key: {key}")
        if number(row["Value"]) is None:
            raise ValueError(f"Missing reported turnover: {key}")
        top100_index[key] = row

def top100_context(row):
    sectors = [s.strip() for s in row["CME_Sectors"].split(";") if s.strip()]
    if not sectors or len(sectors) != len(set(sectors)):
        raise ValueError("Invalid candidate sector list")

    records = []
    missing = []
    for sector in sectors:
        record = top100_index.get((sector, row["State"]))
        if record is None:
            missing.append(sector)
        else:
            records.append(record)

    if number(row["Reported_Candidate_Sectors_with_Top100_Turnover"]) != Decimal(len(records)):
        raise ValueError("Reported candidate-sector count differs from NME")

    team_value = number(row["Reported_Top100_Candidate_Sector_State_Turnover_AUD"])
    if records:
        total = sum((number(r["Value"]) for r in records), Decimal(0))
        if team_value is None or abs(team_value - total) > Decimal("0.01"):
            raise ValueError("Reported candidate turnover differs from NME")
        status = (
            "ALL_CANDIDATE_SECTORS_REPORTED_TOP100_ONLY"
            if not missing
            else "PARTIAL_CANDIDATE_SECTOR_REPORTING_TOP100_ONLY"
        )
    else:
        total = None
        status = "NO_REPORTED_TOP100_CONTEXT"
        if team_value not in (None, Decimal(0)):
            raise ValueError("Turnover present without reported NME records")

    return {
        "Reported_Top100_Candidate_Sector_State_Turnover_AUD":
            "" if total is None else str(total),
        "Reported_Candidate_Sectors_with_Top100_Turnover": str(len(records)),
        "Top100_Reporting_Status": status,
        "NME_Top100_Candidate_Sector_State_Record_IDs":
            "; ".join(r["Record_ID"] for r in records),
        "Unreported_Candidate_Sectors": "; ".join(missing),
    }

states = {"ACT", "NSW", "NT", "QLD", "SA", "TAS", "VIC", "WA"}
source_index = {}
prepared = []

for row in rows:
    key = (row["ANZSCO_v13_Unit_Group"], row["State"])
    if key in source_index:
        raise ValueError(f"Duplicate Q3 key: {key}")
    source_index[key] = row

    rating = rating_index[key[0]]
    if row["Occupation_Group"] != rating["Occupation_Group"]:
        raise ValueError(f"Occupation title disagreement: {key}")

    record = {target: row[col] for target, col in mapping.items()}
    record.update({field: rating[field] for field in rating_fields})
    record.update(top100_context(row))
    record["Actual_Affected_CME_Organisation_Count"] = ""
    record["Actual_Affected_CME_Organisation_Count_Status"] = "NOT_MEASURED"
    record["Q3_Candidate_Use"] = (
        "Team investigation shortlist retained, not a final recommendation "
        "or measured intervention impact. National sector totals and all-sector "
        "state totals do not identify organisations employing this occupation "
        "in this state. Do not sum repeated organisation context across rows."
    )
    record["Top100_Context_Use"] = (
        "Sum of reported NME Top 100 turnover records for linked candidate "
        "sectors in this state. Unreported sectors remain unknown; this is "
        "not total CME turnover, shortage severity or workforce demand."
    )
    record["State_Rating_Use"] = (
        "Team state Boolean retained. Attached official national ratings "
        "do not replace state-specific S/R/M/NS ratings."
    )
    record["Driver_And_Growth_Use"] = (
        "Team driver and national occupation projection retained. Selected "
        "official-source spot checks were performed; this step verifies "
        "preservation, not every original driver or projection. Uncertain "
        "does not establish a training, suitability or retention cause."
    )
    record["Delivery_Source_File"] = source.relative_to(repo).as_posix()
    record["Delivery_Rating_Source_File"] = rating_source.relative_to(repo).as_posix()
    record["NME_Source_Master"] = nme_source.relative_to(repo).as_posix()
    prepared.append(record)

codes = {key[0] for key in source_index}
if len(rows) != 88 or len(codes) != 11:
    raise ValueError("Expected 88 rows and 11 candidate occupations")
if set(source_index) != {(code, state) for code in codes for state in states}:
    raise ValueError("Expected all eight states for every candidate")

fields = list(prepared[0])
delivery.mkdir(parents=True, exist_ok=True)
with output.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    writer.writerows(prepared)

actual, actual_fields = read_csv(output)
if actual_fields != fields:
    raise ValueError("Unexpected delivery schema")

actual_index = {}
for row in actual:
    key = (row["ANZSCO_v13_Unit_Group"], row["State"])
    if key in actual_index:
        raise ValueError(f"Duplicate delivery key: {key}")
    actual_index[key] = row

if set(actual_index) != set(source_index):
    raise ValueError("Delivery keys differ from source")

source_checks = 0
rating_checks = 0
top100_checks = 0
issues = []

for key, row in source_index.items():
    delivered = actual_index[key]
    for target, column in mapping.items():
        source_checks += 1
        if delivered[target] != row[column]:
            issues.append((key, target))
    for field in rating_fields:
        rating_checks += 1
        if delivered[field] != rating_index[key[0]][field]:
            issues.append((key, field))
    for field, value in top100_context(row).items():
        top100_checks += 1
        if delivered[field] != value:
            issues.append((key, field))
    if delivered["Actual_Affected_CME_Organisation_Count"] != "":
        issues.append((key, "Affected organisation count must remain blank"))
    if delivered["Actual_Affected_CME_Organisation_Count_Status"] != "NOT_MEASURED":
        issues.append((key, "Unexpected affected organisation status"))
    for field in (
        "Q3_Candidate_Use", "Top100_Context_Use", "State_Rating_Use",
        "Driver_And_Growth_Use", "Delivery_Source_File",
        "Delivery_Rating_Source_File", "NME_Source_Master",
    ):
        if not delivered[field].strip():
            issues.append((key, f"Missing {field}"))

print(f"OUTPUT: {output}")
print(f"ROWS: {len(actual)}")
print(f"UNIQUE OCCUPATION-STATE KEYS: {len(actual_index)}")
print(f"COLUMNS: {len(actual_fields)}")
print(f"Q3 SOURCE CELLS VERIFIED: {source_checks}")
print(f"RATING SOURCE CELLS VERIFIED: {rating_checks}")
print(f"TOP100 CONTEXT FIELDS VERIFIED: {top100_checks}")
print("TOP100 REPORTING STATUS:")
print(dict(Counter(r["Top100_Reporting_Status"] for r in actual)))
print("TEAM CANDIDATE TIERS:")
print(dict(Counter(r["Team_Candidate_Tier"] for r in actual)))
print("IVI STATUS:")
print(dict(Counter(r["IVI_Match_Status"] for r in actual)))
print(f"SOURCE VALUE MISMATCHES: {len(issues)}")

if issues:
    for issue in issues[:20]:
        print(f"  {issue}")
    raise ValueError("Q3 delivery candidate verification failed")

print("PACKAGE STATUS: IN_PREPARATION")
