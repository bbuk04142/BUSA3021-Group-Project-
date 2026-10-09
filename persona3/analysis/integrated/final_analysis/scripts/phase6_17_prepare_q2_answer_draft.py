import csv
import hashlib
from collections import Counter
from decimal import Decimal
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
source = analysis / "outputs/analysis/phase6_15_q2_national_evidence_comparison.csv"
output = analysis / "outputs/analysis/phase6_17_q2_answer_and_visual_plan.md"

before = hashlib.sha256(source.read_bytes()).hexdigest()
with source.open(encoding="utf-8-sig", newline="") as handle:
    rows = list(csv.DictReader(handle))

lookup = {}
for row in rows:
    code = row["ANZSCO_v13_Unit_Group"]
    if not code.strip() or code in lookup:
        raise ValueError(f"Blank or duplicate occupation code: {code}")
    lookup[code] = row
if len(lookup) != 39:
    raise ValueError("Unexpected occupation count")

growth_col = "National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08"

def percentage(value):
    return f"{Decimal(value):+.2%}" if value.strip() else "Not available"

def clean(value):
    return value.replace("|", "/").replace("\n", " ")

def evidence_table(selected):
    header = (
        "| Code | Occupation | Official interpretation | Linked sectors | "
        "Driver evidence | National IVI YoY | Employment projection 2025–2035 |\n"
        "|---|---|---|---:|---|---:|---:|"
    )
    lines = [header]
    for row in sorted(selected, key=lambda item: item["ANZSCO_v13_Unit_Group"]):
        lines.append(
            f"| {row['ANZSCO_v13_Unit_Group']} | "
            f"{clean(row['Occupation_v13'])} | "
            f"{row['Shortage_Interpretation_Status']} | "
            f"{row['Linked_CME_Sector_Count']} | "
            f"{clean(row['Team_Driver']) or 'Not applicable'} | "
            f"{percentage(row[growth_col])} | "
            f"{percentage(row['National_Growth_2025_2035'])} |"
        )
    return "\n".join(lines)

shared = [
    row for row in rows
    if row["Q2_Analyst_Review_Type"] == "SHARED_SHORTAGE_INVESTIGATION"
]
monitoring = [
    row for row in rows
    if row["Q2_Analyst_Review_Type"] == "SHARED_OCCUPATION_DEMAND_MONITORING"
]
driver_review = [
    row for row in rows
    if row["Q2_Driver_Interpretation"] in {
        "TRAINING_HYPOTHESIS_REQUIRES_CME_CONFIRMATION",
        "RETENTION_HYPOTHESIS_REQUIRES_CME_CONFIRMATION",
    }
]

if [row["ANZSCO_v13_Unit_Group"] for row in shared] != ["7331"]:
    raise ValueError("Unexpected shared shortage candidate")
if len(monitoring) != 10 or len(driver_review) != 6:
    raise ValueError("Unexpected monitoring or driver-review scope")
if not all(
    row["Shortage_Interpretation_Status"] == "OFFICIAL_NO_SHORTAGE_NS"
    for row in monitoring
):
    raise ValueError("Monitoring group contains a non-NS interpretation")

positive_ads = sum(Decimal(row[growth_col]) > 0 for row in monitoring)
negative_ads = sum(Decimal(row[growth_col]) < 0 for row in monitoring)
if positive_ads + negative_ads != 10:
    raise ValueError("Unexpected monitoring advertisement-change coverage")

counts = Counter(row["Q2_Analyst_Review_Type"] for row in rows)
count_table = (
    "| Analyst review category | Occupations |\n|---|---:|\n"
    + "\n".join(
        f"| {category} | {count} |"
        for category, count in sorted(counts.items())
    )
)

truck = shared[0]
document = f"""# Q2 — Occupation risk, drivers and response directions

Status: DRAFT_FOR_Q3_SYNTHESIS_AND_FINAL_REVIEW.
Question: Which occupations create cross-sector workforce risk, and what drives it?

## Proposed answer

Truck Drivers is the clearest current shared-shortage investigation candidate
within the selected broad-industry links: it has official national S and links
to agribusiness and wholesale. Its national advertisement moving average rose
{percentage(truck[growth_col])} year on year, while projected national employment
growth from May 2025 to May 2035 is
{percentage(truck['National_Growth_2025_2035'])}.

Its driver evidence is Uncertain. Recommend a joint employer diagnostic before
committing to a training, recruitment or retention intervention.

Ten other occupations share multiple selected-sector links but currently have
official NS interpretation. Treat these as long-term demand-monitoring candidates,
rather than claiming an existing shared shortage.

The available driver labels suggest training and retention issues for some
other occupations, but actual CME employment links and local causes must be
confirmed before applying those responses to CME employers.

## Current shared-shortage investigation candidate

{evidence_table(shared)}

The sector link is broad-industry evidence, not verified CME employment.
Advertisement activity supports investigation but does not explain the cause.
A modest employment-growth projection does not negate the current S rating.

## Shared occupations for long-term demand monitoring

{evidence_table(monitoring)}

Of these ten occupations, national advertisements increased for {positive_ads}
and decreased for {negative_ads}. Their retained employment projections are positive.

Short-term advertisement movement and long-term employment projections describe
different measures and horizons. They are not contradictory shortage ratings.
Use them to plan monitoring and employer discussions, not to create a combined
severity score or automatically fund a training programme.

The shared links include Motoring, whose composite broad-industry mapping is weak.
Linked-sector counts must not be presented as confirmed CME employer coverage.

## Driver-informed hypotheses to investigate

{evidence_table(driver_review)}

- Long training gap: assess qualification lead times, training capacity,
  apprenticeship pathways and confirmed employer demand.
- Retention gap: investigate turnover, working conditions and reasons for leaving
  before designing retention measures.
- Plant Operators retains regional R: investigate relevant regional employers,
  rather than treating the occupation as national S.
- The five national-S occupations in this section are linked to Motoring through
  broad industry lists. Confirm relevance to CME operations before recommending
  a Motoring-wide programme.

Driver labels come from retained national evidence. They are not independently
measured causes inside the selected CME organisations.

## Classification and missing-evidence safeguards

- Technical Sales Representatives has mixed mapped ratings and stays on hold.
- Three occupations have NO_OFFICIAL_ROW and one has PARTIAL_OFFICIAL_COVERAGE.
  Missing official coverage must not be treated as NS.
- Other Personal Service Workers has no official IVI row in the retained workbook.
- Split mappings and the 1311 title difference remain visible in the evidence tables.
- AVAILABLE driver status includes Uncertain labels; availability is not a causal diagnosis.
- Blank/NOT APPLICABLE driver evidence does not establish that no recruitment problem exists.

## Coverage of all 39 occupations

{count_table}

These are analyst review categories, not official severity rankings.
The full 39-row comparison remains available; the displayed subsets do not remove
other occupations from the analysis.

## Recommendation directions for Q3

1. Prioritise a shared Truck Driver employer diagnostic across agribusiness
   and wholesale before selecting an intervention.
2. Monitor shared NS occupations using recruitment experience, employment
   projections and advertisement levels, with occupation-specific interpretation.
3. Assess training and retention hypotheses where relevant CME employment
   is confirmed. Do not infer programme effectiveness from a driver label.
4. Keep classification holds and incomplete official coverage separate from
   actionable shortage evidence.

These directions are provisional inputs to Q3, not an approved programme or budget.

## Proposed Power BI Q2 page

- Occupation comparison table with official interpretation, linked-sector context,
  driver evidence, national advertisement levels/change and employment projection.
- Filters for occupation, official interpretation and analyst review category.
- Separate current-advertisement and long-term-projection visuals with dates and units.
- Driver panel distinguishing training hypothesis, retention hypothesis,
  unresolved cause and no applicable evidence.
- State drill-through using the existing occupation-state evidence.
- Visible classification, sector-link and missing-data notes.

Do not imply that linked-sector count measures actual employer exposure.
Do not rank severity using a combination of advertisement growth and projections.

## Evidence and validation trail

- `phase6_13_q2_occupation_review_actions.csv`
- `phase6_15_q2_national_evidence_comparison.csv`
- Phase 6-14: source fidelity and decision-rule consistency checks passed.
- Phase 6-16: national calculation and state-level reconciliation checks passed.
- Delivery Source Index and Data Dictionary retain original provenance and definitions.

Displayed values are rounded; stored calculation values retain precision.
This draft's full interpretation and final recommendations remain subject to review.
"""

if hashlib.sha256(source.read_bytes()).hexdigest() != before:
    raise ValueError("Source changed")
output.write_text(document, encoding="utf-8")
if output.read_text(encoding="utf-8") != document:
    raise ValueError("Document write/read mismatch")

print(f"OUTPUT: {output}")
print(f"TOTAL OCCUPATIONS RETAINED IN ANALYSIS: {len(rows)}")
print(f"SHARED SHORTAGE CANDIDATES PRESENTED: {len(shared)}")
print(f"SHARED NS MONITORING OCCUPATIONS PRESENTED: {len(monitoring)}")
print(f"TRAINING/RETENTION REVIEW OCCUPATIONS PRESENTED: {len(driver_review)}")
print(f"SHARED NS ADVERTISEMENT INCREASE/DECREASE: {positive_ads}/{negative_ads}")
print("SOURCE FILES CHANGED: 0")
print("DOCUMENT WRITE/READ CHECK: PASSED")
print("STATUS: DRAFT_FOR_Q3_SYNTHESIS_AND_FINAL_REVIEW")
print("BOUNDARY: Draft response directions, not confirmed CME causes or intervention outcomes.")
