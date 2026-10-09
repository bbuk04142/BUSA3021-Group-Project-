import csv
import hashlib
from decimal import Decimal
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
source = analysis / "outputs/analysis/phase6_15_q2_national_evidence_comparison.csv"
q3_path = (
    repo / "persona3/analysis/integrated/final_delivery"
    / "Persona3_Q3_Candidate_State_Evidence.csv"
)
output = analysis / "outputs/analysis/phase6_20_q3_recommendation_actions.csv"

paths = [source, q3_path]
before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in paths
}

def read_rows(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

rows = read_rows(source)
q3_rows = read_rows(q3_path)
lookup = {row["ANZSCO_v13_Unit_Group"]: row for row in rows}
if len(rows) != 39 or len(lookup) != 39 or len(q3_rows) != 88:
    raise ValueError("Unexpected input dimensions")

def codes_for(field, value):
    return sorted(
        row["ANZSCO_v13_Unit_Group"] for row in rows if row[field] == value
    )

shared = codes_for("Q2_Analyst_Review_Type", "SHARED_SHORTAGE_INVESTIGATION")
monitoring = codes_for("Q2_Analyst_Review_Type", "SHARED_OCCUPATION_DEMAND_MONITORING")
training = codes_for(
    "Q2_Driver_Interpretation", "TRAINING_HYPOTHESIS_REQUIRES_CME_CONFIRMATION"
)
retention = codes_for(
    "Q2_Driver_Interpretation", "RETENTION_HYPOTHESIS_REQUIRES_CME_CONFIRMATION"
)
holds = codes_for("Q2_Analyst_Review_Type", "CLASSIFICATION_HOLD")

if (
    shared != ["7331"] or len(monitoring) != 10
    or training != ["3212", "3232", "3421"]
    or retention != ["3911", "4511", "7211"]
    or holds != ["2254"]
):
    raise ValueError("Input groups differ from reviewed Q2 evidence")

if any(row["Actual_Affected_CME_Organisation_Count"].strip() for row in q3_rows):
    raise ValueError("Unexpected populated affected-organisation counts")

records = []

def add(action_id, priority, codes, action, rationale, partners,
        geography, gate, measures, boundary):
    sectors = sorted({
        sector.strip()
        for code in codes
        for sector in lookup[code]["Linked_CME_Sectors"].split(";")
        if sector.strip()
    })
    evidence = []
    for code in codes:
        row = lookup[code]
        yoy = row["National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08"]
        evidence.append(
            f"{code}: {row['Shortage_Interpretation_Status']}; "
            f"driver={row['Team_Driver'] or 'NOT_APPLICABLE'}; "
            f"IVI_YoY={format(Decimal(yoy), '.2%') if yoy else 'UNAVAILABLE'}; "
            f"employment_growth_2025_2035="
            f"{Decimal(row['National_Growth_2025_2035']):.2%}"
        )
    records.append({
        "Recommendation_ID": action_id,
        "Analyst_Action_Priority": priority,
        "Occupation_Codes": "; ".join(codes),
        "Occupation_Count": str(len(codes)),
        "Linked_Sector_Context": "; ".join(sectors),
        "Recommended_Action": action,
        "Priority_Rationale": rationale,
        "Supporting_Evidence": " | ".join(evidence),
        "Proposed_Partner_Types": partners,
        "Geographic_Approach": geography,
        "Decision_Gate": gate,
        "Proposed_Success_Measures": measures,
        "Evidence_Boundary": boundary,
        "Evidence_File": source.name,
        "Recommendation_Status": "ANALYST_PROPOSAL_PENDING_FINAL_SYNTHESIS",
        "Cost_And_Feasibility_Status": "NOT_ESTABLISHED",
        "Partner_Commitment_Status": "NOT_CONFIRMED",
        "Outcome_Target_Status": "NO_NUMERIC_TARGET_SET",
    })

add(
    "Q3-A01", "FIRST_SHARED_DIAGNOSTIC", shared,
    "BCCM should convene agribusiness and wholesale CME employers for a joint Truck Driver demand and recruitment diagnostic.",
    "This is the sole confirmed national-S occupation shared across the selected sector lists; cause evidence remains Uncertain.",
    "BCCM; relevant CME employers; employer recruitment and operations representatives.",
    "Invite employers across jurisdictions; locate actual operations and recruitment needs before choosing pilot locations.",
    "Confirm participating employers use the occupation and share a material recruitment problem; diagnose causes and agree feasibility before selecting an intervention.",
    "Participating employers; confirmed vacancies; vacancy duration; hiring difficulty; turnover evidence; proportion of reported needs verified. Set targets after the baseline.",
    "No actual affected-employer count, state severity ranking or intervention effect is established."
)
add(
    "Q3-A02", "PARALLEL_DEMAND_MONITORING", monitoring,
    "Maintain a shared occupation monitoring programme and periodic employer discussions for the ten shared NS occupations.",
    "Shared broad-sector links and positive employment projections support planning; they do not establish a current shortage.",
    "BCCM; relevant CME workforce planners and recruitment teams.",
    "Use employer operating locations and occupation-state evidence; do not allocate national sector totals to states.",
    "Escalate to a targeted diagnostic when employers report persistent recruitment difficulties or other corroborating shortage evidence.",
    "Employer-reported hiring difficulty; vacancy duration; advertisement levels and change; projection updates. Assess occupations separately.",
    "Motoring links are composite proxies. No specific training intervention follows from an NS rating or positive projection."
)
add(
    "Q3-A03", "CONDITIONAL_TRAINING_ASSESSMENT", training,
    "Assess training partnerships for the three long-training-gap occupations where relevant CME demand is confirmed.",
    "National S and Long training gap labels justify checking training pathways; broad Motoring links require employer confirmation.",
    "Relevant CME employers; vocational training providers; apprenticeship coordination bodies.",
    "Select locations using confirmed employer demand and training access, not advertisement growth alone.",
    "Verify CME relevance, demand volume, qualification requirements, lead times, provider capacity and funding before approving a pilot.",
    "If approved: enrolment, completion, placement into relevant roles and employer vacancy duration, compared with an agreed baseline.",
    "Provider capacity, funding, partner participation and programme impact have not been established."
)
add(
    "Q3-A04", "CONDITIONAL_RETENTION_ASSESSMENT", retention,
    "Investigate retention barriers and assess employer-led retention pilots for the three retention-gap occupations.",
    "Retention labels provide a hypothesis; Plant Operators is regional R and the other two occupations have uncertain Motoring CME relevance.",
    "Relevant CME employers; workforce representatives; regional employer groups where appropriate.",
    "Identify relevant regional Plant Operator employers separately from the two Motoring-linked occupations.",
    "Confirm actual CME employment and local turnover causes; agree an appropriate response and evaluation plan before launching a pilot.",
    "If approved: voluntary turnover, tenure, reasons for leaving and retained staff, using comparable definitions and an agreed baseline.",
    "Do not infer local CME turnover causes or expected improvement from national driver labels."
)
add(
    "Q3-A05", "CLASSIFICATION_PREREQUISITE", holds,
    "Resolve Technical Sales split classification before making an occupation-wide shortage recommendation.",
    "Mapped ratings are mixed: 2254 NS and 2341 S.",
    "Project analysts; relevant employer role specialists; official classification documentation.",
    "Clarify role and code scope before any geographical prioritisation.",
    "Document which roles correspond to each mapped code; retain the hold if the shortage evidence cannot be attributed to the relevant roles.",
    "Documented role-code correspondence and traceable rating attribution; record unresolved roles explicitly.",
    "Classification review is a prerequisite, not a workforce intervention or demonstrated shortage."
)

for path in paths:
    if hashlib.sha256(path.read_bytes()).hexdigest() != before[path]:
        raise ValueError(f"Input changed: {path.name}")

with output.open("w", encoding="utf-8-sig", newline="") as handle:
    writer = csv.DictWriter(handle, fieldnames=list(records[0]))
    writer.writeheader()
    writer.writerows(records)

if read_rows(output) != records:
    raise ValueError("Recommendation CSV write/read mismatch")

print(f"OUTPUT: {output}")
print(f"RECOMMENDATION ACTIONS: {len(records)}")
print(f"UNIQUE RECOMMENDATION IDs: {len({row['Recommendation_ID'] for row in records})}")
for row in records:
    print(
        f"  {row['Recommendation_ID']} | {row['Analyst_Action_Priority']} "
        f"| occupation_count={row['Occupation_Count']} "
        f"| codes={row['Occupation_Codes']}"
    )
print("INPUT FILES CHANGED: 0")
print("WRITE/READ CHECK: PASSED")
print("STATUS: ANALYST_PROPOSAL_PENDING_FINAL_SYNTHESIS")
print("COST/FEASIBILITY: NOT_ESTABLISHED")
print("PARTNER COMMITMENTS: NOT_CONFIRMED")
print("BOUNDARY: Action sequencing is analyst judgement, not an official severity or return-on-investment ranking.")
