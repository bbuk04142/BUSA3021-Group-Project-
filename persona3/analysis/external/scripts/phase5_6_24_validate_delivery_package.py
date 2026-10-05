from pathlib import Path
from collections import Counter
from decimal import Decimal, InvalidOperation
import csv
import hashlib

repo = Path(__file__).resolve().parents[4]
delivery = repo / "persona3/analysis/integrated/final_delivery"
external = repo / "persona3/analysis/external"
issues = []
checks = Counter()

def require(condition, message):
    if not condition:
        issues.append(message)

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        rows = list(reader)
    if len(fields) != len(set(fields)):
        raise ValueError(f"Duplicate headers: {path.name}")
    if any(None in row or any(v is None for v in row.values()) for row in rows):
        raise ValueError(f"Malformed CSV: {path.name}")
    return fields, rows

def same(a, b):
    a, b = str(a).strip(), str(b).strip()
    if a == b:
        return True
    if not a or not b:
        return False
    try:
        x, y = Decimal(a), Decimal(b)
        if not x.is_finite() or not y.is_finite():
            return False
        return abs(x-y) <= max(Decimal("0.000001"), abs(y)*Decimal("1e-12"))
    except InvalidOperation:
        return False

def compare(a, b, columns, label):
    for column in columns:
        checks[label] += 1
        require(same(a[column], b[column]), f"{label}: {column}: {a[column]!r} != {b[column]!r}")

specs = {
    "q1": ("Persona3_Q1_Sector_State_Context.csv", 40, 32, ["CME_Sector", "State"]),
    "detail": ("Persona3_Q1_Sector_Occupation_State_Detail.csv", 480, 42,
               ["CME_Sector", "ANZSCO_v13_Unit_Group", "State"]),
    "summary": ("Persona3_Q2_Occupation_Summary.csv", 39, 42, ["ANZSCO_v13_Unit_Group"]),
    "state": ("Persona3_Q2_Occupation_State_Evidence.csv", 312, 46,
              ["ANZSCO_v13_Unit_Group", "State"]),
    "q3": ("Persona3_Q3_Candidate_State_Evidence.csv", 88, 57,
           ["ANZSCO_v13_Unit_Group", "State"]),
    "wcm": ("Persona3_WCM_Organisation_Context.csv", 13, 22, ["Analysis_Record_ID"]),
}

required_paths = [
    delivery / spec[0] for spec in specs.values()
] + [
    delivery / "Persona3_Source_Index.csv",
    delivery / "Persona3_Data_Dictionary.csv",
    delivery / "Persona3_README.md",
    delivery / "Persona3_Integrated_Handover_Log.md",
    external / "logs/phase5_6_integrated_delivery_package.md",
    repo / "persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv",
    repo / "persona3/analysis/WCM_internal/final_delivery/WCM_Persona3_Analysis_Master.csv",
]
for path in required_paths:
    if not path.is_file():
        raise FileNotFoundError(path)

before = {path: hashlib.sha256(path.read_bytes()).hexdigest() for path in required_paths}
tables, indexes = {}, {}

for name, (filename, nr, nc, keys) in specs.items():
    fields, rows = read_csv(delivery / filename)
    require(len(rows) == nr and len(fields) == nc, f"{filename}: dimensions")
    index = {tuple(row[k] for k in keys): row for row in rows}
    require(len(index) == len(rows), f"{filename}: duplicate keys")
    require(all(all(row[k].strip() for k in keys) for row in rows), f"{filename}: blank keys")
    tables[name], indexes[name] = rows, index
    print(f"FILE: {filename} | rows={len(rows)} | columns={len(fields)} | unique_keys={len(index)}")

states = {"NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"}
codes = {row["ANZSCO_v13_Unit_Group"] for row in tables["summary"]}
require(len(codes) == 39, "Q2 distinct occupation count")
require(set(indexes["state"]) == {(code, state) for code in codes for state in states},
        "Q2 state coverage differs from 39 occupations x eight states")
q3_codes = {row["ANZSCO_v13_Unit_Group"] for row in tables["q3"]}
require(len(q3_codes) == 11 and q3_codes <= codes, "Q3 candidate coverage")
require(set(indexes["q3"]) == {(code, state) for code in q3_codes for state in states},
        "Q3 state coverage")
sectors = {row["CME_Sector"] for row in tables["q1"]}
require(len(sectors) == 5, "Q1 sector count")
require(set(indexes["q1"]) == {(sector, state) for sector in sectors for state in states},
        "Q1 sector-state coverage")

rating_columns = [
    "Official_OSL_National_Ratings_By_2022_Code",
    "Official_OSL_Source_Rows", "Shortage_Interpretation_Status",
    "Shortage_Final_Use_Note", "Official_OSL_Source_URL"
]
ivi_columns = [
    "IVI_3Month_Average_2025_08", "IVI_3Month_Average_2026_07",
    "IVI_3Month_Average_2026_08", "IVI_Match_Status",
    "IVI_Title_Match_Status", "IVI_Source_File",
    "IVI_Source_Sheet", "IVI_Source_Excel_Row", "IVI_Source_URL"
]
occupation_columns = [
    "Occupation_v13", "Team_Driver", "National_Growth_2025_2035",
    "Team_Jurisdictions_In_Shortage"
]

for row in tables["state"]:
    code = row["ANZSCO_v13_Unit_Group"]
    summary = indexes["summary"][(code,)]
    compare(row, summary, rating_columns + occupation_columns +
            ["Team_National_In_Shortage", "Linked_CME_Sector_Count",
             "Linked_CME_Sectors"], "Q2_STATE_SUMMARY")

for name in ["detail", "q3"]:
    for row in tables[name]:
        code, state = row["ANZSCO_v13_Unit_Group"], row["State"]
        key = (code, state)
        if key not in indexes["state"]:
            issues.append(f"{name}: missing Q2 state key {key}")
            continue
        compare(row, indexes["state"][key],
                ivi_columns + occupation_columns + ["Team_State_In_Shortage"],
                f"{name.upper()}_Q2_STATE")
        compare(row, indexes["summary"][(code,)], rating_columns,
                f"{name.upper()}_Q2_RATINGS")

links = {(row["CME_Sector"], row["ANZSCO_v13_Unit_Group"]) for row in tables["detail"]}
require(len(links) == 60, "Q1 detail sector-occupation link count")
require(set(indexes["detail"]) ==
        {(sector, code, state) for sector, code in links for state in states},
        "Q1 detail link-state coverage")

for code in codes:
    summary = indexes["summary"][(code,)]
    observed_sectors = {sector for sector, c in links if c == code}
    listed_sectors = {s.strip() for s in summary["Linked_CME_Sectors"].split(";") if s.strip()}
    require(observed_sectors == listed_sectors, f"{code}: sector-link set mismatch")
    require(same(summary["Linked_CME_Sector_Count"], len(observed_sectors)),
            f"{code}: sector-link count mismatch")
    for suffix in ["2025_08", "2026_07", "2026_08"]:
        national = summary[f"National_IVI_3Month_Average_{suffix}"]
        values = [indexes["state"][(code, s)][f"IVI_3Month_Average_{suffix}"] for s in states]
        checks["NATIONAL_STATE_IVI"] += 1
        if summary["National_IVI_Match_Status"] == "NO_IVI_CODE":
            require(not national.strip() and all(not v.strip() for v in values),
                    f"{code}: unavailable IVI unexpectedly populated")
        else:
            require(all(v.strip() for v in values), f"{code}: missing state IVI")
            if all(v.strip() for v in values):
                total = sum((Decimal(v) for v in values), Decimal(0))
                require(national.strip() and abs(total-Decimal(national)) <= Decimal("0.0001"),
                        f"{code}: national-state IVI mismatch {suffix}")

_, nme = read_csv(required_paths[-2])
nme_index = {row["Record_ID"]: row for row in nme}
require(len(nme_index) == len(nme), "NME duplicate Record_ID")

q1_links = [
    ("NME_Sector_Organisations_Record_ID", "Sector_National_CME_Organisations", "Industry", "Total_CME_Organisations"),
    ("NME_Sector_Turnover_Record_ID", "Sector_National_Turnover_AUD", "Industry", "Combined_Turnover_AUD"),
    ("NME_Sector_Assets_Record_ID", "Sector_National_Assets_AUD", "Industry", "Combined_Assets_AUD"),
    ("NME_Sector_Employment_Record_ID", "Sector_National_Direct_Employment", "Industry", "Direct_Employment"),
    ("NME_State_Organisations_Record_ID", "State_All_CME_Organisations", "State", "Total_CME_Organisations"),
    ("NME_State_Turnover_Record_ID", "State_All_CME_Turnover_AUD", "State", "Combined_Turnover_AUD"),
    ("NME_State_Employment_Record_ID", "State_All_CME_Direct_Employment", "State", "Direct_Employment"),
    ("NME_Top100_Sector_State_Turnover_Record_ID", "Top100_Sector_State_Turnover_AUD",
     "State x Industry", "Top100_State_Industry_Turnover_AUD"),
]
for row in tables["q1"]:
    require(not row["Sector_State_CME_Organisation_Count"].strip(), "Q1 inferred organisation count")
    for id_field, value_field, level, metric in q1_links:
        rid = row[id_field].strip()
        if not rid:
            require(level == "State x Industry" and not row[value_field].strip() and
                    row["Top100_Reporting_Status"] == "NOT_REPORTED",
                    f"Q1 missing source link: {id_field}")
            continue
        checks["Q1_NME_LINKS"] += 1
        src = nme_index.get(rid)
        if src is None:
            issues.append(f"Unknown NME ID: {rid}")
            continue
        require(src["Record_Level"] == level and src["Metric"] == metric,
                f"{rid}: wrong level or metric")
        require(same(row[value_field], src["Value"]), f"{rid}: Q1 value mismatch")
        if level in {"Industry", "State x Industry"}:
            require(src["Industry"] == row["CME_Sector"], f"{rid}: sector mismatch")
        if level in {"State", "State x Industry"}:
            require(src["State"] == row["State"], f"{rid}: state mismatch")

for row in tables["q3"]:
    require(not row["Actual_Affected_CME_Organisation_Count"].strip(), "Q3 inferred affected count")
    require(row["Actual_Affected_CME_Organisation_Count_Status"] == "NOT_MEASURED",
            "Q3 affected-count status changed")
    candidate_sectors = {s.strip() for s in row["Linked_CME_Sectors"].split(";") if s.strip()}
    ids = [s.strip() for s in row["NME_National_Candidate_Sectors_Record_IDs"].split(";") if s.strip()]
    srcs = [nme_index.get(rid) for rid in ids]
    require(len(ids) == len(set(ids)) and all(srcs), "Q3 national source IDs invalid")
    if all(srcs):
        require({s["Industry"] for s in srcs} == candidate_sectors, "Q3 national source sectors")
        require(all(s["Record_Level"] == "Industry" and s["Metric"] == "Total_CME_Organisations"
                    for s in srcs), "Q3 national source metric")
        require(same(sum(Decimal(s["Value"]) for s in srcs),
                     row["National_Candidate_Sector_Organisation_Context"]), "Q3 national context value")
    rid = row["NME_All_Sector_State_Organisations_Record_ID"]
    src = nme_index.get(rid)
    require(src is not None, f"Q3 unknown state ID {rid}")
    if src:
        require(src["Record_Level"] == "State" and src["Metric"] == "Total_CME_Organisations"
                and src["State"] == row["State"] and same(src["Value"], row["State_All_CME_Organisations"]),
                f"Q3 state source mismatch {rid}")
    reported = [s for s in nme if s["Record_Level"] == "State x Industry"
                and s["Metric"] == "Top100_State_Industry_Turnover_AUD"
                and s["State"] == row["State"] and s["Industry"] in candidate_sectors]
    recorded_ids = {s.strip() for s in row["NME_Top100_Candidate_Sector_State_Record_IDs"].split(";") if s.strip()}
    require(recorded_ids == {s["Record_ID"] for s in reported}, "Q3 Top100 source IDs")
    require(same(row["Reported_Candidate_Sectors_with_Top100_Turnover"], len(reported)),
            "Q3 Top100 reporting count")
    missing = candidate_sectors - {s["Industry"] for s in reported}
    require(missing == {s.strip() for s in row["Unreported_Candidate_Sectors"].split(";") if s.strip()},
            "Q3 unreported-sector list")
    status = ("NO_REPORTED_TOP100_CONTEXT" if not reported else
              "PARTIAL_CANDIDATE_SECTOR_REPORTING_TOP100_ONLY" if missing else
              "ALL_CANDIDATE_SECTORS_REPORTED_TOP100_ONLY")
    require(row["Top100_Reporting_Status"] == status, "Q3 Top100 status")
    value = row["Reported_Top100_Candidate_Sector_State_Turnover_AUD"]
    require(same(value, sum(Decimal(s["Value"]) for s in reported)) if reported else not value.strip(),
            "Q3 Top100 sum or blank mismatch")
    checks["Q3_NME_CONTEXT_ROWS"] += 1

expected_ratings = {
    "OFFICIAL_SHORTAGE_S": 6, "OFFICIAL_NO_SHORTAGE_NS": 27,
    "MIXED_MAPPED_RATINGS_HOLD": 1, "REGIONAL_SHORTAGE_R": 1,
    "NO_OFFICIAL_ROW": 3, "PARTIAL_OFFICIAL_COVERAGE": 1
}
require(dict(Counter(r["Shortage_Interpretation_Status"] for r in tables["summary"])) == expected_ratings,
        "Q2 rating distribution changed")
for code, status in [("2254", "MIXED_MAPPED_RATINGS_HOLD"), ("7211", "REGIONAL_SHORTAGE_R")]:
    require(indexes["summary"][(code,)]["Shortage_Interpretation_Status"] == status,
            f"{code}: critical rating safeguard")
motoring = [r for r in tables["detail"] if r["CME_Sector"] == "Motoring Services"]
require(len(motoring) == 160 and all("HOLD" in r["Sector_Share_Use"] for r in motoring),
        "Motoring HOLD safeguard")
require(all(r["Team_Candidate_Tier"] ==
            ("A - investigate shared initiative" if r["ANZSCO_v13_Unit_Group"] == "7331" else "C - monitor")
            for r in tables["q3"]), "Q3 candidate tiers changed")

wcm_fields, wcm_master = read_csv(required_paths[-1])
wcm_index = {r["Analysis_Record_ID"]: r for r in wcm_master}
for row in tables["wcm"]:
    src = wcm_index.get(row["Analysis_Record_ID"])
    require(src is not None, "WCM source ID absent")
    if src:
        compare(row, src, wcm_fields, "WCM_MASTER_CELLS")
    require(row["Country"] == "Australia" and row["Record_Level"] == "Organisation",
            "WCM delivery scope")
require(len({r["Organisation_Match_Key"] for r in tables["wcm"]}) == 3, "WCM organisation count")

for filename in ["Persona3_README.md", "Persona3_Integrated_Handover_Log.md"]:
    text = (delivery / filename).read_text(encoding="utf-8-sig")
    require("IN_PREPARATION" in text, f"{filename}: current status absent")
    for spec in specs.values():
        require(spec[0] in text, f"{filename}: missing delivery filename {spec[0]}")
    require("Persona3_Source_Index.csv" in text and "Persona3_Data_Dictionary.csv" in text,
            f"{filename}: supporting-file references absent")

changed = [p.name for p in required_paths if hashlib.sha256(p.read_bytes()).hexdigest() != before[p]]
require(not changed, f"Inputs changed during validation: {changed}")

print("\nSUMMARY")
for label, count in checks.items():
    print(f"{label}: {count}")
print("DOCUMENTATION FILE REFERENCES: CHECKED")
print(f"INPUT FILES CHANGED: {len(changed)}")
print(f"ISSUES: {len(issues)}")
for issue in issues[:60]:
    print(f"  ISSUE: {issue}")
print("BOUNDARY: Package consistency and selected source links were checked. This does not re-audit every official value, validate every sentence, or establish CME-specific workforce demand.")
if issues:
    print("PACKAGE VALIDATION: FAILED")
    raise ValueError("Delivery package validation failed.")
print("PACKAGE VALIDATION: PASSED")
print("PACKAGE STATUS: IN_PREPARATION — completion documentation update pending")
