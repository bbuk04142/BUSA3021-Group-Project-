from decimal import Decimal
from pathlib import Path
import csv

# Script location: persona3/analysis/WCM_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
delivery_dir = analysis_dir / "final_delivery"
master_path = delivery_dir / "WCM_Persona3_Analysis_Master.csv"
register_path = (
    analysis_dir / "outputs" / "phase3_wcm_question_evidence_register.csv"
)
backlog_path = (
    analysis_dir / "outputs"
    / "phase3_wcm_nme_integration_review_backlog.csv"
)
brief_path = delivery_dir / "WCM_Persona3_Team_Brief.md"

if brief_path.exists():
    raise FileExistsError(f"Team Brief already exists: {brief_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

master = read_csv(master_path)
register = {row["Question_ID"]: row for row in read_csv(register_path)}
backlog = read_csv(backlog_path)

if len(master) != 83 or set(register) != {"Q1", "Q2", "Q3"}:
    raise ValueError("Unexpected final Master or question register")
if len(backlog) != 19:
    raise ValueError("Unexpected integration review backlog")

organisations = [
    row for row in master if row["Record_Level"] == "Organisation"
]
activities = [
    row for row in master if row["Record_Level"] == "WCM Economic Activity"
]
if len(organisations) != 13 or len(activities) != 70:
    raise ValueError("Unexpected final Master grains")

def organisation_value(name, metric):
    matches = [
        row for row in organisations
        if row["Organisation_Name"] == name and row["Metric"] == metric
    ]
    if len(matches) != 1:
        raise ValueError(f"Expected one observation: {name}, {metric}")
    return matches[0]

def activity_value(name, metric):
    matches = [
        row for row in activities
        if row["WCM_Economic_Activity"] == name and row["Metric"] == metric
    ]
    if len(matches) != 1:
        raise ValueError(f"Expected one observation: {name}, {metric}")
    return matches[0]

def display(row):
    value = Decimal(row["Value"])
    return f"{value:,.2f}".rstrip("0").rstrip(".") if value % 1 else f"{value:,.0f}"

examples = (
    ("Co-operative Bulk Handling (CBH Group)", "Agriculture and food industries"),
    ("Hospital Contribution Fund (HCF)", "Insurance"),
    ("Capricorn Society", "Wholesale and retail trade"),
)

lines = [
    "# WCM Persona 3 — Team Brief",
    "",
    "## Read this first",
    "",
    "This brief and `WCM_Persona3_Analysis_Master.csv` are the two team-facing "
    "WCM internal-analysis files. The Master has 83 numeric observations: "
    "13 at Australian organisation level and 70 counts at global WCM "
    "economic-activity level. Each row states its grain, measure, ranking "
    "coverage and source. The original WCM analysis Master contains 339 "
    "unique organisations across the union of two separate Top 300 rankings.",
    "",
    "**Decision boundary:** WCM offers selected large-organisation examples "
    "and global ranking context. It cannot identify Australian workforce "
    "shortages or set BCCM workforce priorities by itself.",
    "",
    "## What WCM directly shows for Australia",
    "",
    "| WCM-ranked organisation | WCM activity | 2023 turnover (USD bn) | "
    "Turnover rank | Employee observation |",
    "|---|---|---:|---:|---|",
]

for name, activity in examples:
    turnover = organisation_value(name, "turnover_2023_usd_bn")
    rank = organisation_value(name, "turnover_rank_2023")
    employee = [
        row for row in organisations
        if row["Organisation_Name"] == name and row["Metric"] == "employees_2023"
    ]
    if len(employee) > 1:
        raise ValueError(f"Duplicate employee observation for {name}")
    employee_text = (
        f"{display(employee[0])} {employee[0]['Employee_Measure_Type']} "
        f"({employee[0]['Employee_Reference_Date']}; "
        f"{employee[0]['Analysis_Record_ID']})"
        if employee else "Not reported in this WCM ranking"
    )
    lines.append(
        f"| {name} | {activity} | "
        f"{display(turnover)} ({turnover['Analysis_Record_ID']}) | "
        f"{display(rank)} ({rank['Analysis_Record_ID']}) | {employee_text} |"
    )

lines.extend([
    "",
    "These are **three ranked Australian examples**, not all Australian "
    "CMEs. Their turnover figures are retained separately: WCM uses "
    "sector-specific economic measures, so do not add them as a "
    "cross-sector total. HCF and Capricorn Society have no employee "
    "observation in the source ranking.",
    "",
    "## Global WCM context",
    "",
    "The global turnover Top 300 includes "
    f"{display(activity_value('Agriculture and food industries', 'Turnover_Top300_Organisation_Count'))} "
    "Agriculture and food industries entries "
    f"({activity_value('Agriculture and food industries', 'Turnover_Top300_Organisation_Count')['Analysis_Record_ID']}), "
    f"{display(activity_value('Insurance', 'Turnover_Top300_Organisation_Count'))} "
    "Insurance entries "
    f"({activity_value('Insurance', 'Turnover_Top300_Organisation_Count')['Analysis_Record_ID']}), "
    "and "
    f"{display(activity_value('Wholesale and retail trade', 'Turnover_Top300_Organisation_Count'))} "
    "Wholesale and retail trade entries "
    f"({activity_value('Wholesale and retail trade', 'Turnover_Top300_Organisation_Count')['Analysis_Record_ID']}). "
    "These are **counts within a global ranking**, not estimates of "
    "Australian sector populations or shortage levels.",
    "",
    "## Persona 3 questions: what can we answer now?",
    "",
    "| Question | WCM assessment | Evidence WCM contributes | "
    "What remains unanswered |",
    "|---|---|---|---|",
])

question_text = {
    "Q1": (
        "Which Australian CME sectors and states face the greatest combined "
        "workforce pressure?"
    ),
    "Q2": (
        "Which occupations create the most widespread cross-sector workforce "
        "risk, and what drives the shortages?"
    ),
    "Q3": (
        "Where should BCCM prioritise cross-CME workforce initiatives?"
    ),
}
short_contribution = {
    "Q1": (
        "Three Australian ranked organisation examples, 2023 economic-scale "
        "values, and broad global WCM activity categories."
    ),
    "Q2": (
        "Broad economic-activity labels only; no occupation-level answer."
    ),
    "Q3": (
        "Three organisation identities and broad activity/country context; "
        "no workforce-priority answer."
    ),
}

for question in ("Q1", "Q2", "Q3"):
    row = register[question]
    if row["Can_WCM_Answer_Alone"] != "NO":
        raise ValueError(f"Unexpected standalone answer for {question}")
    lines.append(
        f"| **{question}** — {question_text[question]} | "
        f"{row['WCM_Feasibility']}; WCM alone: NO | "
        f"{short_contribution[question]} | "
        f"{row['WCM_Critical_Gaps']} |"
    )

lines.extend([
    "",
    "**Current conclusion:** WCM alone cannot rank Australian sector/state "
    "workforce pressure, identify at-risk occupations or their shortage "
    "drivers, or recommend BCCM workforce priority locations. Do not use "
    "turnover, employee headcount or global ranking positions as a "
    "shortage score.",
    "",
    "## What the team should obtain next",
    "",
    "1. Use the completed NME final delivery for Australian CME industry "
    "and state aggregates; check its scope before using any count.",
    "2. Obtain Australian occupation shortage status and, if available, "
    "severity by occupation and geography from suitable workforce sources.",
    "3. Obtain occupation-to-industry links and documented classification "
    "mappings before associating shortages with CME sectors.",
    "4. Obtain employment projections with compatible occupation, "
    "industry, period and geography.",
    "5. Seek credible evidence on training, applicant suitability and "
    "employee-retention shortage drivers for Q2.",
    "6. Compare NME and WCM coverage, periods, units, definitions and "
    "potential organisation overlap before combined interpretation. "
    "Use the Phase 3 integration review backlog as the check list.",
    "",
    "## NME + WCM integration rules",
    "",
    "- NME observations are Australian industry/state aggregates; WCM "
    "observations here are selected organisations and global ranking counts.",
    "- WCM named ranking figures are for 2023; NME final measures are "
    "FY2024-25. Keep dates visible.",
    "- WCM economic activities are not an approved NME or ABS/ANZSIC "
    "crosswalk. Exact spelling does not establish equivalence.",
    "- WCM turnover is in USD billions and varies by sector definition; "
    "NME turnover is in AUD. No amounts have been combined.",
    "- WCM employee data are incomplete and mix Headcount and FTE. "
    "The turnover/GDP-per-capita ranking ratio is not GDP contribution.",
    "- Phase 3 lists 10 unmapped WCM activities, three unchecked "
    "Australian organisation overlaps, and six comparability issues. "
    "All remain open for the later NME+WCM integration stage.",
    "",
    "## Trace the evidence",
    "",
    "- Each table figure shows its `Analysis_Record_ID`. Find that ID in "
    "`WCM_Persona3_Analysis_Master.csv` for the measure, scope and source.",
    "- The source Master is "
    "`persona3/WCM/analysis_package/data/wcm_persona3_analysis_master.csv`.",
    "- Existing feasibility: "
    "`persona3/WCM/feasibility_results/`.",
    "- Detailed checks and unresolved mappings: "
    "`persona3/analysis/WCM_internal/logs/` and `outputs/`.",
    "",
])

delivery_dir.mkdir(parents=True, exist_ok=True)
brief_path.write_text("\n".join(lines), encoding="utf-8")

print(f"TEAM BRIEF CREATED: {brief_path}")
print("FINAL MASTER OBSERVATIONS REFERENCED: 83")
print("AUSTRALIAN ORGANISATION EXAMPLES: 3")
print("Q1: PARTIAL | Q2: MISSING | Q3: PARTIAL")
print("EXTERNAL-DATA WORK SEQUENCE: 6 steps")
