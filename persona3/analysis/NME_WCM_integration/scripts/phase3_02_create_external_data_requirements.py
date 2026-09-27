from pathlib import Path
import csv

# Script location: persona3/analysis/NME_WCM_integration/scripts/
integration_dir = Path(__file__).resolve().parents[1]
matrix_path = integration_dir / "outputs" / "phase2_question_coverage_matrix.csv"
output_dir = integration_dir / "outputs"
output_path = output_dir / "phase3_external_data_requirements.csv"

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

with matrix_path.open("r", encoding="utf-8-sig", newline="") as file:
    questions = {row["Question_ID"] for row in csv.DictReader(file)}
if questions != {"Q1", "Q2", "Q3"}:
    raise ValueError("Question coverage matrix does not contain Q1-Q3")

fields = [
    "Requirement_ID",
    "Relevant_Questions",
    "Data_Requirement",
    "Required_Fields",
    "Preferred_Grain",
    "Australian_Geography",
    "Why_NME_WCM_Insufficient",
    "Minimum_Usability_Check",
    "Fallback_If_Unavailable",
    "Priority",
    "Status",
]

items = [
    (
        "R01", "Q1;Q2;Q3", "Current occupation shortage evidence",
        "Occupation code and name; shortage status; reference year; evidence definition",
        "Occupation x geography where available",
        "Australia and state/territory where published",
        "Neither Master identifies shortage occupations.",
        "Identify classification version and shortage definition; preserve missing states.",
        "Use national evidence only and state that local shortage is unknown.", "HIGH"
    ),
    (
        "R02", "Q1;Q3", "Shortage severity or defensible intensity measure",
        "Occupation; geography; severity measure or ordered status; methodology; period",
        "Occupation x state/territory if available",
        "Eight Australian states/territories",
        "CME turnover, counts and employment are not shortage severity.",
        "Confirm published scale can be compared across states and occupations.",
        "Report shortage status without ranking severity.", "HIGH"
    ),
    (
        "R03", "Q1;Q3", "Projected occupation employment demand",
        "Occupation code; forecast employment or growth; base and horizon years; geography",
        "Occupation x state/territory and forecast horizon if available",
        "Australia and states/territories",
        "WCM/NME contain no Australian occupation projections.",
        "Record base year, forecast horizon, units and forecast method.",
        "Use broader forecasts only with explicit loss of geographic or occupation detail.", "HIGH"
    ),
    (
        "R04", "Q1;Q2;Q3", "Occupation-to-industry exposure",
        "Occupation code; industry code; employment or share; geography; reference year",
        "Occupation x industry; add state where available",
        "Australia; state when available",
        "Industry labels alone do not show which occupations CMEs employ.",
        "Use documented classification versions and occupation/industry crosswalks.",
        "Treat plausible links as hypotheses; do not count affected CME sectors.", "HIGH"
    ),
    (
        "R05", "Q1;Q2;Q3", "Validated NME and WCM industry mapping",
        "Original industry label; target industry code; inclusion rule; exceptions; evidence",
        "Source category x target category mapping",
        "Australian workforce classification coverage",
        "NME 19 and WCM 10 industry labels remain unmapped.",
        "Review category definitions; flag one-to-many and unmappable labels.",
        "Report each source separately without cross-source industry joins.", "HIGH"
    ),
    (
        "R06", "Q2", "Training gap evidence",
        "Occupation; training or qualification gap measure; geography; period; source definition",
        "Occupation x geography, or stated coarser grain",
        "Australia; state if available",
        "No training-gap driver exists in either Master.",
        "Confirm evidence concerns shortage causes, not training availability alone.",
        "Mark training contribution unverified.", "HIGH"
    ),
    (
        "R07", "Q2", "Applicant suitability gap evidence",
        "Occupation; suitability or skills mismatch indicator; geography; period; definition",
        "Occupation x geography, or stated coarser grain",
        "Australia; state if available",
        "No suitability or applicant-quality measure exists in either Master.",
        "Distinguish source-defined suitability from an analyst assumption.",
        "Mark suitability contribution unverified.", "HIGH"
    ),
    (
        "R08", "Q2", "Employee retention gap evidence",
        "Occupation or industry; retention/attrition measure; geography; period; definition",
        "Occupation preferred; industry if occupation unavailable",
        "Australia; state if available",
        "WCM employee counts and NME employment totals do not measure retention.",
        "Check whether turnover means employee attrition or business revenue.",
        "Do not conclude retention is a shortage driver.", "HIGH"
    ),
    (
        "R09", "Q1;Q3", "Australian CME organisation counts by state and industry",
        "CME count; state; industry; reference period; population definition",
        "State x industry",
        "Eight states/territories",
        "NME supplies separate state and industry aggregates; 28 cross-pairs are Top 100 turnover only.",
        "Verify full-population coverage and suppression rules before counting exposure.",
        "Use separate state and industry context; do not estimate affected organisation counts.", "HIGH"
    ),
    (
        "R10", "Q3", "Geographic overlap of shortage occupations",
        "Occupation; comparable shortage status/severity; state; period",
        "Occupation x state",
        "States/territories where comparable data exist",
        "No occupation-level state overlap can be derived from CME aggregates.",
        "Use same occupation definition and period across states.",
        "Describe locations independently without an overlap ranking.", "HIGH"
    ),
    (
        "R11", "Q1;Q3", "CME-relevant economic and organisation coverage check",
        "Sector definition; CME count and economic measure; geography; year",
        "Industry and state; ideally state x industry",
        "Australia",
        "WCM has three ranked examples; NME aggregates require scope checks.",
        "Avoid double counting and record whether sources measure the same population.",
        "Keep NME evidence as context and WCM as named examples.", "MEDIUM"
    ),
    (
        "R12", "Q1;Q2;Q3", "Source compatibility and documentation",
        "Dataset URL/reference; publisher; version; release date; period; units; exclusions",
        "One record per candidate dataset",
        "Document available geographic resolution",
        "Periods, currencies, classification definitions and populations differ.",
        "Check provenance, legal accessibility, missing values and fit to target question.",
        "Stop unsupported joins and mark the question element unresolved.", "HIGH"
    ),
]

rows = []
for item in items:
    (
        requirement_id, questions, name, required_fields, grain,
        geography, gap, check, fallback, priority
    ) = item
    rows.append(dict(zip(fields, (
        requirement_id, questions, name, required_fields, grain,
        geography, gap, check, fallback, priority, "TO_SOURCE_AND_VALIDATE"
    ))))

if len(rows) != 12 or len({row["Requirement_ID"] for row in rows}) != 12:
    raise ValueError("Expected 12 distinct external-data requirements")

output_dir.mkdir(parents=True, exist_ok=True)
with output_path.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

print(f"EXTERNAL DATA REQUIREMENTS CREATED: {output_path}")
print(f"REQUIREMENTS: {len(rows)}")
for question in ("Q1", "Q2", "Q3"):
    count = sum(question in row["Relevant_Questions"].split(";") for row in rows)
    print(f"{question}: {count} relevant requirements")
print("No external dataset availability or classification mapping was assumed.")
