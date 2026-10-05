from pathlib import Path
import csv
import hashlib

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]
delivery = repo / "persona3/analysis/integrated/final_delivery"

if not delivery.is_dir():
    raise FileNotFoundError(f"Delivery folder not found: {delivery}")

rows = []

def add(source_id, title, owner, period, role, url, local_path,
        validation, boundary, sha256=""):
    if local_path and not (repo / local_path).is_file():
        raise FileNotFoundError(f"{source_id}: {local_path}")
    rows.append({
        "Source_ID": source_id,
        "Source_Title": title,
        "Source_Owner": owner,
        "Reference_Period": period,
        "Package_Role": role,
        "Official_URL": url,
        "Local_Source_Path": local_path,
        "Validation_Scope": validation,
        "Interpretation_Boundary": boundary,
        "Verified_SHA256": sha256,
    })

add(
    "P3-SRC-001", "NME Persona 3 analysis master", "BCCM; project analysis",
    "FY2024-25; see individual records", "INTERNAL_ANALYSIS_INPUT",
    "https://bccm.coop/about/what-we-do/research/national-mutual-economy-report/",
    "persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv",
    "102 analysis records; Q1 and Q3 retained context values and Record_ID links checked.",
    "National sector totals, all-sector state totals and Top 100 sector-state turnover have different populations and grains. Missing Top 100 records are not zero."
)

wcm_path = "persona3/WCM/raw/wcm_2025_final.pdf"
expected_hash = "1b7fcd4bb8e29fb255e80eab5f765b82c8f71576462159c1bd1d6b432fca2a87"
actual_hash = hashlib.sha256((repo / wcm_path).read_bytes()).hexdigest()
if actual_hash != expected_hash:
    raise ValueError("WCM original no longer matches the verified official PDF hash.")

add(
    "P3-SRC-002", "World Cooperative Monitor 2025 official report",
    "ICA and EURICSE", "2025 edition; selected economic observations for 2023",
    "OFFICIAL_ORIGINAL_REFERENCE",
    "https://monitor.coop/en/media/library/research-and-reviews-world-cooperative-monitor/world-cooperative-monitor-2025-edition",
    wcm_path,
    "Phase 5-6-14 established byte identity with the official PDF: 172 pages and 4,842,431 bytes.",
    "Exact-file provenance does not independently validate every extracted observation. Ranked organisations are not the Australian CME population.",
    actual_hash
)

add(
    "P3-SRC-003", "WCM 2025 official PDF download", "ICA and EURICSE",
    "2025 edition", "OFFICIAL_DOWNLOAD_VERIFICATION",
    "https://monitor.coop/sites/default/files/2025-11/wcm_2025_final.pdf",
    "persona3/analysis/external/raw_official_reference_check/wcm_2025_official_reference.pdf",
    "Official download matched the original PDF byte for byte in Phase 5-6-14.",
    "Verification copy of P3-SRC-002; not a separate dataset.",
    actual_hash
)

verification_path = repo / rows[-1]["Local_Source_Path"]
if hashlib.sha256(verification_path.read_bytes()).hexdigest() != expected_hash:
    raise ValueError("WCM verification copy hash mismatch.")

add(
    "P3-SRC-004", "WCM Persona 3 analysis master", "Project analysis",
    "See individual records", "INTERNAL_ANALYSIS_INPUT", "",
    "persona3/analysis/WCM_internal/final_delivery/WCM_Persona3_Analysis_Master.csv",
    "13 Australian organisation observations retained from the 83-row master; 260 original cells compared in delivery preparation.",
    "Three selected Australian examples only. Keep USD measures, sector definitions and employee measurement types visible; no workforce shortage join."
)

team_files = [
    ("005", "NME_Persona3_Internal_Analysis.xlsx",
     "Team NME analysis and question context"),
    ("006", "Persona3_External_Workforce_Evidence.xlsx",
     "Team occupation, shortage, driver, projection and mapping evidence"),
    ("007", "Persona3_Workforce_Gap_Closing_Dataset.xlsx",
     "Team state structure and Q1-Q3 context"),
]
for suffix, filename, title in team_files:
    add(
        f"P3-SRC-{suffix}", title, "Team member",
        "Multiple periods; see workbook and underlying sources",
        "TEAM_INPUT_LINEAGE", "",
        f"persona3/analysis/external/raw_classmate_provided/{filename}",
        "Intake and question-level checks recorded in phase logs; selected official evidence cross-checked. Delivery preservation checks do not establish exhaustive original-source validation.",
        "Derived workbook, not an independent official publication. Original team flags are retained separately from official interpretation statuses."
    )

base = "persona3/analysis/external/"
add(
    "P3-SRC-008", "Internet Vacancy Index: four-digit occupations by region",
    "Jobs and Skills Australia", "August 2026; selected August 2025 and July 2026 comparisons",
    "OFFICIAL_NUMERIC_INPUT",
    "https://www.jobsandskills.gov.au/sites/default/files/2026-09/internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx",
    base + "raw_official_gapfill/internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx",
    "38 selected occupation codes matched across nine regions; 1,026 selected numeric values compared with the official workbook. Code 4518 absent; code 1311 title differs.",
    "Three-month moving average of whole-economy online advertisements; not seasonally adjusted or trended. Not CME vacancies or a shortage-severity measure."
)

add(
    "P3-SRC-009", "2025 Unit Group Shortage List",
    "Jobs and Skills Australia", "2025", "OFFICIAL_RATING_REFERENCE",
    "https://www.jobsandskills.gov.au/data/occupation-shortage/occupation-shortage-list",
    base + "raw_official_spotcheck/2025_Unit_Group_Shortage_List_4_digit_ANZSCO.xlsx",
    "National ratings reviewed for 44 mapped code links across 39 selected occupations. Missing official rows and partial coverage retained explicitly.",
    "National S, R and NS categories remain distinct. Mixed mapped ratings for 2254 are on hold. National interpretation annotations do not independently validate every state flag."
)

add(
    "P3-SRC-010", "2025 Occupation Shortage Driver analysis",
    "Jobs and Skills Australia", "2025", "UNDERLYING_DRIVER_REFERENCE",
    "https://www.jobsandskills.gov.au/data/occupation-shortage/occupation-shortage-driver-analysis",
    base + "raw_official_spotcheck/2025_OSD_downloadable_Tables_and_Figures.xlsx",
    "Selected driver evidence checked during official-source spot validation; team recoverable coverage was 85 of 103 occupation-driver rows.",
    "Driver coverage is partial. Uncertain is not evidence for a specific training, suitability or retention intervention. Do not infer CME-specific causes."
)

add(
    "P3-SRC-011", "Employment projections May 2025 to May 2035",
    "Jobs and Skills Australia", "May 2025-May 2035",
    "UNDERLYING_PROJECTION_REFERENCE",
    "https://www.jobsandskills.gov.au/data/employment-projections",
    base + "raw_official_spotcheck/employment_projections_-_may_2025_to_may_2035.xlsx",
    "Selected projection rows spot-checked; retained delivery values compared with prepared inputs.",
    "National occupation projections are not state-specific or CME-specific forecasts. Preservation checks are not exhaustive official-source validation."
)

for suffix, year, filename in [
    ("012", "2021", "ANZSCO_2021_correspondence.xlsx"),
    ("013", "2022", "ANZSCO_2022_correspondence_tables.xlsx"),
]:
    encoded = (
        "anzsco%202021%20correspondence.xlsx" if year == "2021"
        else "anzsco%202022%20correspondence%20tables.xlsx"
    )
    add(
        f"P3-SRC-{suffix}", f"ANZSCO {year} correspondence tables",
        "Australian Bureau of Statistics", year, "CLASSIFICATION_REFERENCE",
        "https://www.abs.gov.au/statistics/classifications/"
        "anzsco-australian-and-new-zealand-standard-classification-occupations/"
        f"{year}/{encoded}",
        base + f"raw_official_spotcheck/{filename}",
        "Selected mapping chains and exceptions inspected, including the partial 2254 correspondence.",
        "Correspondence can be partial or one-to-many. A code match alone does not establish equivalent occupation scope or justify assigning all mapped shortage evidence to the original group."
    )

industries = [
    ("014", "Agriculture, Forestry and Fishing", "agriculture-forestry-and-fishing"),
    ("015", "Financial and Insurance Services", "financial-and-insurance-services"),
    ("016", "Other Services", "other-services"),
    ("017", "Wholesale Trade", "wholesale-trade"),
]
for suffix, title, slug in industries:
    add(
        f"P3-SRC-{suffix}", f"Industry profile: {title}",
        "Jobs and Skills Australia", "Team reference: February 2026",
        "INDUSTRY_OCCUPATION_LINK_REFERENCE",
        "https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/" + slug,
        "",
        "Selected top-ten occupation code sets reviewed against recorded official industry evidence; 60 sector-occupation links checked.",
        "Broad industry presence does not establish CME employment. Motoring uses a low-confidence composite of Financial and Insurance Services and Other Services. Live pages may change."
    )

states = ["NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"]
for number, state in enumerate(states, start=1):
    add(
        f"P3-SRC-{17 + number:03d}", f"Working Population Profile W12: {state}",
        "Australian Bureau of Statistics", "2021 Census",
        "STRUCTURAL_VALIDATION_REFERENCE",
        f"https://www.abs.gov.au/census/find-census-data/community-profiles/2021/{number}/download/WPP_{number}.xlsx",
        base + f"raw_official_gapfill/WPP_{number}.xlsx",
        "32 occupation-major-group cells compared for four selected industry divisions; 256 cells across eight jurisdictions, with no mismatches.",
        "All employed persons aged 15 years and over by place of work; not CME workers. Major-group structure is not unit-group demand. Published totals can differ from component sums."
    )

ids = [row["Source_ID"] for row in rows]
if len(ids) != len(set(ids)):
    raise ValueError("Duplicate source IDs.")

target = delivery / "Persona3_Source_Index.csv"
fields = list(rows[0])
with target.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

with target.open(encoding="utf-8-sig", newline="") as handle:
    restored = list(csv.DictReader(handle))
if restored != rows:
    raise ValueError("Source index write/read comparison failed.")

print(f"OUTPUT: {target}")
print(f"SOURCE RECORDS: {len(rows)}")
print(f"UNIQUE SOURCE IDs: {len(set(ids))}")
print(f"RECORDS WITH OFFICIAL URL: {sum(bool(r['Official_URL']) for r in rows)}")
print(f"RECORDS WITH LOCAL FILE: {sum(bool(r['Local_Source_Path']) for r in rows)}")
print("LOCAL FILE EXISTENCE ISSUES: 0")
print("WCM ORIGINAL AND VERIFICATION HASH: MATCH")
print("WRITE/READ MISMATCHES: 0")
print("BOUNDARY: This index records established source lineage and validation scope; it does not newly verify every web link or every underlying value.")
print("PACKAGE STATUS: IN_PREPARATION")
