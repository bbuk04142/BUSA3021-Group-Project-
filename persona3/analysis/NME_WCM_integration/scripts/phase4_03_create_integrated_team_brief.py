from pathlib import Path
import csv

# Script location: persona3/analysis/NME_WCM_integration/scripts/
integration_dir = Path(__file__).resolve().parents[1]
delivery_dir = integration_dir / "final_delivery"
master_path = (
    delivery_dir / "Persona3_NME_WCM_Integrated_Evidence_Master.csv"
)
brief_path = delivery_dir / "Persona3_NME_WCM_Integrated_Team_Brief.md"
outputs = integration_dir / "outputs"

if brief_path.exists():
    raise FileExistsError(f"Team Brief already exists: {brief_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

master = read_csv(master_path)
matrix = read_csv(outputs / "phase2_question_coverage_matrix.csv")
insights = read_csv(
    outputs / "phase3_confirmed_insights_and_open_decisions.csv"
)
requirements = read_csv(outputs / "phase3_external_data_requirements.csv")

if (
    len(master) != 22 or len(matrix) != 3
    or len(insights) != 5 or len(requirements) != 12
):
    raise ValueError("Unexpected integrated input row count")

master_ids = {row["Integration_Record_ID"] for row in master}
if len(master_ids) != 22:
    raise ValueError("Duplicate integrated evidence Master ID")

for row in insights:
    cited = set(row["Supporting_Evidence_Link_IDs"].split(";"))
    needed = set(row["External_Requirement_IDs"].split(";"))
    if not cited | needed <= master_ids:
        raise ValueError(f"Missing Master link: {row['Insight_ID']}")

question_titles = {
    "Q1": "Which Australian CME sectors and states face the greatest combined workforce pressure?",
    "Q2": "Which occupations create cross-sector workforce risk, and what drives their shortages?",
    "Q3": "Where should BCCM prioritise cross-CME workforce initiatives?",
}
question_rows = {row["Question_ID"]: row for row in matrix}
if set(question_rows) != set(question_titles):
    raise ValueError("Missing Persona 3 question")

lines = [
    "# Persona 3 — NME + WCM Integrated Team Brief",
    "",
    "## What to use",
    "",
    "This brief is the team's starting point for external workforce research. "
    "The accompanying `Persona3_NME_WCM_Integrated_Evidence_Master.csv` "
    "has **10 verified internal evidence rows** (`E01`–`E10`) and "
    "**12 external data requests** (`R01`–`R12`). Use its "
    "`Record_Type` column to distinguish observed numbers from work "
    "that has not yet been sourced.",
    "",
    "**Current answer status:** NME and WCM provide CME scale and "
    "economic context. Together they do **not yet answer** which "
    "occupations are in shortage, where workforce pressure is greatest, "
    "why shortages occur, or which BCCM initiative should come first.",
    "",
    "## Q1–Q3: answerable now and still open",
    "",
]

for question in ("Q1", "Q2", "Q3"):
    row = question_rows[question]
    lines.extend([
        f"### {question} — {question_titles[question]}",
        "",
        f"**What the two sources establish:** {row['Currently_Supported_Finding']}",
        "",
        f"**Decision still open:** {row['Unresolved_Decision']}",
        "",
        f"**Use rule:** {row['Integration_Safeguard']}",
        "",
    ])

lines.extend([
    "## Five confirmed descriptive insights",
    "",
    "These describe **CME scale or WCM examples**. None is a "
    "ranking of occupation shortages or workforce priority.",
    "",
])

for insight in insights:
    lines.extend([
        f"- **{insight['Insight_ID']} — {insight['Confirmed_Descriptive_Finding']}** "
        f"Evidence: `{insight['Supporting_Evidence_Link_IDs']}`. "
        f"Scope: {insight['Evidence_Scope']} "
        f"Open decision: {insight['Decision_Not_Yet_Supported']} "
        f"Needed: `{insight['External_Requirement_IDs']}`.",
        "",
    ])

lines.extend([
    "## External data handoff: what to source and check",
    "",
    "Work through the requirements below. For every candidate dataset, "
    "record the publisher, release/reference dates, geographic coverage, "
    "occupation and industry classification versions, units, missing "
    "values and downloadable source. **A requested variable has not "
    "been confirmed available merely because it appears below.**",
    "",
])

for requirement in requirements:
    lines.extend([
        f"### {requirement['Requirement_ID']} — {requirement['Data_Requirement']}",
        "",
        f"- **Questions:** {requirement['Relevant_Questions']}. "
        f"**Priority:** {requirement['Priority']}.",
        f"- **Find:** {requirement['Required_Fields']}.",
        f"- **Preferred unit of analysis:** {requirement['Preferred_Grain']}. "
        f"**Geography:** {requirement['Australian_Geography']}.",
        f"- **Acceptance check:** {requirement['Minimum_Usability_Check']}",
        f"- **If unavailable:** {requirement['Fallback_If_Unavailable']}",
        "",
    ])

lines.extend([
    "## Integration rules before making a workforce recommendation",
    "",
    "1. **Keep populations separate.** NME reports Australian CME "
    "aggregates; WCM contains global ranked organisations and just "
    "three Australian ranked examples. WCM is not an Australian CME "
    "census.",
    "2. **Keep industry labels separate until validated.** NME has "
    "unmapped industry labels; WCM's broad activities are also "
    "unmapped. Matching words alone do not prove equivalent coverage.",
    "3. **Keep dates and units visible.** NME observations are "
    "FY2024-25 AUD aggregates; WCM ranking measures are mainly 2023, "
    "with organisation turnover in USD billions. No currency "
    "conversion or cross-source total has been produced.",
    "4. **Respect geography and grain.** NME's 28 observed "
    "state x industry pairs are Top 100 turnover only. Missing pairs "
    "are not zero; there is no full-population state x industry CME "
    "count here. WCM supplies no Australian state field.",
    "5. **Separate headcount, FTE and shortage measures.** WCM "
    "employee availability is incomplete; NME direct employment "
    "describes scale. Neither measures shortage severity or "
    "employee-retention gaps.",
    "6. **Do not publish a priority ranking yet.** First verify "
    "occupation shortages, projected demand, occupation-to-industry "
    "links, state coverage and relevant CME exposure. If a required "
    "link cannot be supported, report the limitation.",
    "",
    "## Where each number came from",
    "",
    "- In the accompanying CSV, filter `Record_Type = EVIDENCE` to "
    "see values, units, periods, source PDF pages and original "
    "`Source_Record_ID` values.",
    "- Filter `Record_Type = EXTERNAL_REQUIREMENT` to assign and "
    "track the 12 external research tasks. All currently have "
    "`TO_SOURCE_AND_VALIDATE` status.",
    "- Original final Masters: "
    "`persona3/analysis/NME_internal/final_delivery/` and "
    "`persona3/analysis/WCM_internal/final_delivery/`.",
    "- Detailed integration checks remain in "
    "`persona3/analysis/NME_WCM_integration/logs/`.",
    "",
])

brief_path.write_text("\n".join(lines), encoding="utf-8")

print(f"INTEGRATED TEAM BRIEF CREATED: {brief_path}")
print("QUESTIONS: Q1, Q2, Q3")
print("CONFIRMED DESCRIPTIVE INSIGHTS: 5")
print("EXTERNAL RESEARCH TASKS: 12")
print("No unsupported workforce-pressure conclusion was added.")
