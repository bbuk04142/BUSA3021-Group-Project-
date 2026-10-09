import csv
import hashlib
from collections import Counter
from decimal import Decimal
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
folder = analysis / "outputs/analysis"
source = folder / "phase6_15_q2_national_evidence_comparison.csv"
draft_path = folder / "phase6_17_q2_answer_and_visual_plan.md"
output = folder / "phase6_18_q2_claim_evidence_review.csv"

paths = [source, draft_path]
before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in paths
}

with source.open(encoding="utf-8-sig", newline="") as handle:
    rows = list(csv.DictReader(handle))
lookup = {row["ANZSCO_v13_Unit_Group"]: row for row in rows}
if len(rows) != 39 or len(lookup) != 39:
    raise ValueError("Unexpected occupation count or duplicate codes")

draft = draft_path.read_text(encoding="utf-8-sig")
if "DRAFT_FOR_Q3_SYNTHESIS_AND_FINAL_REVIEW" not in draft:
    raise ValueError("Unexpected draft status")

growth_col = "National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08"
review = []

def checked(claim_id, claim, condition, evidence, boundary):
    if not condition:
        raise ValueError(f"Claim condition failed: {claim_id}")
    review.append({
        "Claim_ID": claim_id,
        "Claim": claim,
        "Claim_Type": "DESCRIPTIVE_FACT",
        "Review_Status": "DATA_CONDITION_CHECKED",
        "Observed_Evidence": evidence,
        "Evidence_File": source.name,
        "Interpretation_Boundary": boundary,
    })

shared = [
    row for row in rows
    if row["Q2_Analyst_Review_Type"] == "SHARED_SHORTAGE_INVESTIGATION"
]
truck = lookup["7331"]
checked(
    "Q2-01",
    "Truck Drivers is the sole shared national-S investigation candidate in the selected scope.",
    len(shared) == 1
    and shared[0]["ANZSCO_v13_Unit_Group"] == "7331"
    and truck["Shortage_Interpretation_Status"] == "OFFICIAL_SHORTAGE_S"
    and int(truck["Linked_CME_Sector_Count"]) == 2,
    "7331; national S; two selected-sector links.",
    "Selected broad-industry links do not establish actual CME employment."
)

truck_yoy = Decimal(truck[growth_col])
truck_projection = Decimal(truck["National_Growth_2025_2035"])
checked(
    "Q2-02",
    "Truck Driver advertisements rose approximately 9.18%; employment projection is approximately 4.04%.",
    f"{truck_yoy:.2%}" == "9.18%"
    and f"{truck_projection:.2%}" == "4.04%"
    and "9.18%" in draft and "4.04%" in draft,
    f"Stored IVI growth={truck_yoy}; stored employment growth={truck_projection}",
    "One-year advertisement change and ten-year employment projection are different measures."
)
checked(
    "Q2-03",
    "Truck Driver cause evidence remains unresolved.",
    truck["Team_Driver"] == "Uncertain"
    and truck["Q2_Driver_Interpretation"] == "CAUSE_UNRESOLVED",
    "Driver=Uncertain; analyst interpretation=CAUSE_UNRESOLVED.",
    "Do not select a specific intervention from this label alone."
)

monitoring = [
    row for row in rows
    if row["Q2_Analyst_Review_Type"] == "SHARED_OCCUPATION_DEMAND_MONITORING"
]
checked(
    "Q2-04",
    "Ten shared occupations are NS monitoring candidates with positive employment projections.",
    len(monitoring) == 10
    and all(
        row["Shortage_Interpretation_Status"] == "OFFICIAL_NO_SHORTAGE_NS"
        and int(row["Linked_CME_Sector_Count"]) > 1
        and Decimal(row["National_Growth_2025_2035"]) > 0
        for row in monitoring
    ),
    "Ten shared NS occupations; all retained 2025–2035 employment projections are positive.",
    "Projected growth does not establish a current shortage."
)
increasing = sum(Decimal(row[growth_col]) > 0 for row in monitoring)
decreasing = sum(Decimal(row[growth_col]) < 0 for row in monitoring)
checked(
    "Q2-05",
    "Advertisements increased for three shared NS occupations and decreased for seven.",
    increasing == 3 and decreasing == 7,
    f"Increasing={increasing}; decreasing={decreasing}",
    "These are occupation counts, not advertisement totals or severity weights."
)

drivers = Counter(row["Q2_Driver_Interpretation"] for row in rows)
checked(
    "Q2-06",
    "Three occupations have training hypotheses and three have retention hypotheses.",
    drivers["TRAINING_HYPOTHESIS_REQUIRES_CME_CONFIRMATION"] == 3
    and drivers["RETENTION_HYPOTHESIS_REQUIRES_CME_CONFIRMATION"] == 3,
    "Training hypotheses=3; retention hypotheses=3.",
    "National driver labels require CME relevance and local cause confirmation."
)

training_retention = [
    row for row in rows
    if row["Q2_Driver_Interpretation"] in {
        "TRAINING_HYPOTHESIS_REQUIRES_CME_CONFIRMATION",
        "RETENTION_HYPOTHESIS_REQUIRES_CME_CONFIRMATION",
    }
]
motoring_s = [
    row for row in training_retention
    if row["Shortage_Interpretation_Status"] == "OFFICIAL_SHORTAGE_S"
]
checked(
    "Q2-07",
    "Five S occupations in the driver-review subset link only to Motoring; Plant Operators retains R.",
    len(motoring_s) == 5
    and all(row["Linked_CME_Sectors"].strip() == "Motoring Services" for row in motoring_s)
    and lookup["7211"]["Shortage_Interpretation_Status"] == "REGIONAL_SHORTAGE_R",
    "Five selected Motoring-linked S occupations; 7211 is R.",
    "Motoring's composite mapping does not establish sector-wide CME exposure."
)

ratings = Counter(row["Shortage_Interpretation_Status"] for row in rows)
checked(
    "Q2-08",
    "Mixed classifications and incomplete official coverage remain separate from NS.",
    ratings["MIXED_MAPPED_RATINGS_HOLD"] == 1
    and ratings["NO_OFFICIAL_ROW"] == 3
    and ratings["PARTIAL_OFFICIAL_COVERAGE"] == 1
    and lookup["2254"]["Q2_Analyst_Review_Type"] == "CLASSIFICATION_HOLD",
    "Mixed hold=1; no official row=3; partial coverage=1.",
    "Missing or mixed evidence must not be relabelled as NS or S."
)

missing_ivi = [
    row["ANZSCO_v13_Unit_Group"] for row in rows
    if row["National_IVI_Match_Status"] == "NO_IVI_CODE"
]
checked(
    "Q2-09",
    "Other Personal Service Workers has no retained national IVI observation.",
    missing_ivi == ["4518"]
    and lookup["4518"][growth_col] == "",
    "4518 is the only NO_IVI_CODE occupation; growth remains blank.",
    "Missing advertisements are not observed zero advertisements."
)

review.append({
    "Claim_ID": "Q2-10",
    "Claim": "Prioritise a shared Truck Driver employer diagnostic; monitor shared NS occupations and assess relevant driver hypotheses.",
    "Claim_Type": "ANALYST_PROPOSAL",
    "Review_Status": "PROVISIONAL_FOR_Q3_SYNTHESIS",
    "Observed_Evidence": "Q2-01 through Q2-09 provide the descriptive basis.",
    "Evidence_File": source.name,
    "Interpretation_Boundary": "No intervention cost, effectiveness or confirmed CME-specific cause has been established.",
})

for path in paths:
    if hashlib.sha256(path.read_bytes()).hexdigest() != before[path]:
        raise ValueError(f"Input changed: {path.name}")

with output.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(review[0]))
    writer.writeheader()
    writer.writerows(review)

with output.open(encoding="utf-8-sig", newline="") as handle:
    if list(csv.DictReader(handle)) != review:
        raise ValueError("Review CSV write/read mismatch")

print(f"OUTPUT: {output}")
print(f"CLAIM RECORDS: {len(review)}")
print("DESCRIPTIVE DATA CONDITIONS CHECKED: 9")
print("ANALYST PROPOSALS RETAINED FOR Q3: 1")
print(f"SHARED NS ADVERTISEMENT INCREASE/DECREASE: {increasing}/{decreasing}")
print("INPUT FILES CHANGED: 0")
print("WRITE/READ CHECK: PASSED")
print("ISSUES: 0")
print("Q2 STATUS: ANSWER_DRAFT_WITH_EVIDENCE_REVIEW")
print("BOUNDARY: Selected claims checked; full narrative interpretation and final recommendations remain under review.")
