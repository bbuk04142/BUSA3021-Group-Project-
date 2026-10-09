import csv
import hashlib
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
folder = analysis / "outputs/analysis"

detail_path = folder / "phase6_05_q1_detail_with_ivi_yoy.csv"
context_path = folder / "phase6_06_q1_sector_state_comparison.csv"
levels_path = folder / "phase6_09_ivi_change_level_review.csv"
draft_path = folder / "phase6_10_q1_answer_draft.md"
output = folder / "phase6_11_q1_claim_evidence_review.csv"

paths = [detail_path, context_path, levels_path, draft_path]
before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in paths
}

def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

detail = read_rows(detail_path)
context = read_rows(context_path)
levels = read_rows(levels_path)
draft = draft_path.read_text(encoding="utf-8-sig")

if len(detail) != 480 or len(context) != 40 or len(levels) != 64:
    raise ValueError("Unexpected input dimensions")

level_lookup = {}
for row in levels:
    key = (row["ANZSCO_v13_Unit_Group"], row["State"])
    if key in level_lookup:
        raise ValueError(f"Duplicate occupation-state key: {key}")
    level_lookup[key] = row

sectors_by_code = defaultdict(set)
statuses_by_code = defaultdict(set)
for row in detail:
    code = row["ANZSCO_v13_Unit_Group"]
    sectors_by_code[code].add(row["CME_Sector"])
    statuses_by_code[code].add(row["Shortage_Interpretation_Status"])

if any(len(values) != 1 for values in statuses_by_code.values()):
    raise ValueError("National interpretation differs across copies")

shared_s_codes = sorted(
    code for code, sectors in sectors_by_code.items()
    if len(sectors) > 1
    and statuses_by_code[code] == {"OFFICIAL_SHORTAGE_S"}
)

truck = [
    row for row in levels
    if row["ANZSCO_v13_Unit_Group"] == "7331"
]
growth = "IVI_YoY_Growth_Fraction_2025_08_to_2026_08"
increasing = sum(Decimal(row[growth]) > 0 for row in truck)
decreasing = sum(Decimal(row[growth]) < 0 for row in truck)

motoring = [
    row for row in context if row["CME_Sector"] == "Motoring Services"
]
financial_codes = {
    row["ANZSCO_v13_Unit_Group"] for row in detail
    if row["CME_Sector"] == "Financial Services"
}
health_codes = {
    row["ANZSCO_v13_Unit_Group"] for row in detail
    if row["CME_Sector"] == "Health Insurance"
}

review = []

def add_checked(claim_id, claim, condition, evidence, source, boundary):
    if not condition:
        raise ValueError(f"Claim evidence check failed: {claim_id}")
    review.append({
        "Claim_ID": claim_id,
        "Claim": claim,
        "Claim_Type": "DESCRIPTIVE_FACT",
        "Review_Status": "DATA_CONDITION_CHECKED",
        "Observed_Evidence": evidence,
        "Evidence_File": source,
        "Interpretation_Boundary": boundary,
    })

add_checked(
    "Q1-01",
    "Truck Drivers is the only confirmed national-S occupation shared across selected sector lists.",
    shared_s_codes == ["7331"]
    and sectors_by_code["7331"] == {
        "Agribusiness and Fisheries", "Wholesaling and Purchasing Services"
    },
    f"Shared national-S codes: {shared_s_codes}",
    detail_path.name,
    "Selected broad-industry links do not prove CME employer demand."
)
add_checked(
    "Q1-02",
    "Truck Driver advertisements increased in six jurisdictions and decreased in two.",
    len(truck) == 8 and increasing == 6 and decreasing == 2,
    f"Increasing={increasing}; decreasing={decreasing}",
    levels_path.name,
    "Advertisement changes are not changes in shortage severity."
)
add_checked(
    "Q1-03",
    "Plant Operators retains regional-shortage interpretation R.",
    statuses_by_code["7211"] == {"REGIONAL_SHORTAGE_R"},
    "7211: REGIONAL_SHORTAGE_R",
    detail_path.name,
    "Do not relabel R as national S."
)
add_checked(
    "Q1-04",
    "Technical Sales retains mixed mapped ratings and a classification hold.",
    statuses_by_code["2254"] == {"MIXED_MAPPED_RATINGS_HOLD"},
    "2254: MIXED_MAPPED_RATINGS_HOLD",
    detail_path.name,
    "Do not attribute mapped Agricultural Scientists shortage to all Technical Sales."
)
add_checked(
    "Q1-05",
    "Motoring sector aggregate use remains on hold.",
    len(motoring) == 8
    and all(
        row["Q1_Comparison_Use_Status"] == "HOLD_COMPOSITE_SECTOR_AGGREGATE"
        for row in motoring
    ),
    "Eight Motoring sector-state rows remain HOLD.",
    context_path.name,
    "Five S occupations in broad lists are not a measured Motoring CME shortage rate."
)
add_checked(
    "Q1-06",
    "Financial Services and Health Insurance share ten selected NS occupations.",
    financial_codes == health_codes
    and len(financial_codes) == 10
    and all(
        statuses_by_code[code] == {"OFFICIAL_NO_SHORTAGE_NS"}
        for code in financial_codes
    ),
    "Identical selected code sets; ten national NS interpretations.",
    detail_path.name,
    "Does not rule out local CME recruitment difficulties."
)

for claim_id, code in [("Q1-07", "7211"), ("Q1-08", "3911")]:
    row = level_lookup[(code, "NT")]
    baseline = Decimal(row["IVI_3Month_Average_2025_08"])
    latest = Decimal(row["IVI_3Month_Average_2026_08"])
    change = Decimal(row[growth])
    add_checked(
        claim_id,
        f"{row['Occupation_v13']} in NT has a large relative change from a small displayed baseline.",
        baseline > 0 and latest > baseline,
        f"Baseline={baseline}; latest={latest}; YoY={change:.2%}",
        levels_path.name,
        "Display levels and absolute change. 'Small' is contextual; no formal threshold was applied."
    )

review.append({
    "Claim_ID": "Q1-09",
    "Claim": "Investigate shared Truck Driver demand with CME employers.",
    "Claim_Type": "ANALYST_PROPOSAL",
    "Review_Status": "PROPOSAL_REQUIRES_Q2_Q3_REVIEW",
    "Observed_Evidence": "Shared selected-sector link and national S provide a rationale for investigation.",
    "Evidence_File": detail_path.name,
    "Interpretation_Boundary": "Feasibility, intervention type and employer demand are not established.",
})

if any(row["Sector_State_CME_Organisation_Count"].strip() for row in context):
    raise ValueError("Expected organisation-count gap is no longer blank")

review.append({
    "Claim_ID": "Q1-10",
    "Claim": "An exact combined sector-state CME pressure ranking is not established.",
    "Claim_Type": "EVIDENCE_LIMITATION",
    "Review_Status": "RECORDED_GAP_AND_SCOPE_REVIEW",
    "Observed_Evidence": "All 40 sector-state CME organisation counts are blank; workforce evidence has broader scope.",
    "Evidence_File": context_path.name,
    "Interpretation_Boundary": "A missing count alone is not proof no ranking method could exist; no validated combined method is available here.",
})

if "DRAFT_PENDING_FINAL_REVIEW" not in draft:
    raise ValueError("Unexpected answer-draft status")

for path in paths:
    if hashlib.sha256(path.read_bytes()).hexdigest() != before[path]:
        raise ValueError(f"Input changed: {path.name}")

with output.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(review[0]))
    writer.writeheader()
    writer.writerows(review)

if read_rows(output) != review:
    raise ValueError("Review table write/read mismatch")

print(f"OUTPUT: {output}")
print(f"CLAIM RECORDS: {len(review)}")
print("DESCRIPTIVE DATA CONDITIONS CHECKED: 8")
print("ANALYST PROPOSALS RETAINED FOR REVIEW: 1")
print("EVIDENCE LIMITATIONS RECORDED: 1")
print(f"SHARED NATIONAL-S OCCUPATIONS: {shared_s_codes}")
print(f"TRUCK DRIVER INCREASING/DECREASING STATES: {increasing}/{decreasing}")
print("INPUT FILES CHANGED: 0")
print("WRITE/READ CHECK: PASSED")
print("ISSUES: 0")
print("BOUNDARY: Selected data conditions checked; full narrative interpretation is not automatically validated.")
print("Q1 STATUS: ANSWER_DRAFT_WITH_EVIDENCE_REVIEW")
