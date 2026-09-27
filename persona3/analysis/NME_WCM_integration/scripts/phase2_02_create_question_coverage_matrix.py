from collections import Counter
from pathlib import Path
import csv

# Script location: persona3/analysis/NME_WCM_integration/scripts/
integration_dir = Path(__file__).resolve().parents[1]
analysis_root = integration_dir.parent
nme_path = (
    analysis_root / "NME_internal" / "outputs"
    / "phase4_question_evidence_register.csv"
)
wcm_path = (
    analysis_root / "WCM_internal" / "outputs"
    / "phase3_wcm_question_evidence_register.csv"
)
output_dir = integration_dir / "outputs"
output_path = output_dir / "phase2_question_coverage_matrix.csv"

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

nme = read_csv(nme_path)
wcm = read_csv(wcm_path)

nme_counts = Counter(row["Question"].strip() for row in nme)
wcm_by_question = {row["Question_ID"].strip(): row for row in wcm}

if nme_counts != {"Q1": 3, "Q2": 2, "Q3": 4}:
    raise ValueError(f"Unexpected NME question coverage: {nme_counts}")
if len(wcm) != 3 or set(wcm_by_question) != {"Q1", "Q2", "Q3"}:
    raise ValueError("Unexpected WCM question coverage")

current_findings = {
    "Q1": (
        "NME reports Australian CME organisation counts, turnover, assets "
        "and direct employment separately by five reported industries "
        "and eight states/territories. Its 28 observed state x industry "
        "pairs report Top 100 turnover only. WCM supplies three ranked "
        "Australian organisation examples and global ranking context."
    ),
    "Q2": (
        "NME supplies reported CME industry labels and scale; WCM supplies "
        "broad economic-activity labels. Neither identifies a shortage "
        "occupation or measures training, suitability or retention drivers."
    ),
    "Q3": (
        "NME provides separate Australian state and industry scale context, "
        "plus Top 100 state counts and observed state x industry turnover. "
        "WCM adds three Australian ranked-organisation examples, with "
        "no Australian state information."
    ),
}
unresolved_decisions = {
    "Q1": (
        "Cannot identify the sector/state with greatest combined workforce "
        "pressure: shortage and projected demand are absent; NME lacks "
        "full-population state x industry organisation counts."
    ),
    "Q2": (
        "Cannot name or rank cross-sector shortage occupations or determine "
        "whether training, suitability or retention is the main driver."
    ),
    "Q3": (
        "Cannot prioritise BCCM workforce initiatives or count organisations "
        "actually affected by a given occupation shortage."
    ),
}
interpretation_rules = {
    "Q1": (
        "CME scale is context, not shortage. Keep NME aggregates and WCM "
        "ranked examples separate; do not add AUD and USD values."
    ),
    "Q2": (
        "Do not infer occupation use or shortage drivers from industry "
        "labels or employee totals; industry crosswalks are unvalidated."
    ),
    "Q3": (
        "Top 100 state x industry turnover is neither an organisation count "
        "nor a complete matrix; missing pairs are not zero."
    ),
}

fields = [
    "Question_ID",
    "NME_Evidence_Entries",
    "NME_Contributions",
    "NME_Boundaries",
    "WCM_Feasibility",
    "WCM_Verified_Evidence",
    "WCM_Critical_Gaps",
    "Currently_Supported_Finding",
    "Unresolved_Decision",
    "External_Workforce_Data_Needed",
    "Integration_Safeguard",
    "Question_Answer_Status",
]
rows = []
for question in ("Q1", "Q2", "Q3"):
    nme_rows = [row for row in nme if row["Question"] == question]
    wcm_row = wcm_by_question[question]
    if wcm_row["Can_WCM_Answer_Alone"] != "NO":
        raise ValueError(f"Unexpected WCM answer flag: {question}")

    rows.append({
        "Question_ID": question,
        "NME_Evidence_Entries": len(nme_rows),
        "NME_Contributions": " | ".join(
            row["Contribution"].strip() for row in nme_rows
        ),
        "NME_Boundaries": " | ".join(
            row["Boundary"].strip() for row in nme_rows
        ),
        "WCM_Feasibility": wcm_row["WCM_Feasibility"].strip(),
        "WCM_Verified_Evidence": wcm_row["Verified_Internal_Evidence"].strip(),
        "WCM_Critical_Gaps": wcm_row["WCM_Critical_Gaps"].strip(),
        "Currently_Supported_Finding": current_findings[question],
        "Unresolved_Decision": unresolved_decisions[question],
        "External_Workforce_Data_Needed": " | ".join(
            sorted({
                row["External_Data_Required"].strip()
                for row in nme_rows
            })
        ) + " | " + wcm_row["External_Data_Priority"].strip(),
        "Integration_Safeguard": interpretation_rules[question],
        "Question_Answer_Status": "PARTIAL_CONTEXT_ONLY",
    })

output_dir.mkdir(parents=True, exist_ok=True)
with output_path.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

print(f"QUESTION COVERAGE MATRIX CREATED: {output_path}")
for row in rows:
    print(
        f"{row['Question_ID']}: NME entries={row['NME_Evidence_Entries']} | "
        f"WCM={row['WCM_Feasibility']} | "
        f"combined status={row['Question_Answer_Status']}"
    )
print("No workforce-pressure ranking or final BCCM priority was asserted.")
