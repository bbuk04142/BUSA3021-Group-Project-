from pathlib import Path
import csv

# Script location: persona3/analysis/WCM_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
persona_dir = analysis_dir.parents[1]
wcm_path = (
    persona_dir / "WCM" / "analysis_package" / "data"
    / "wcm_persona3_analysis_master.csv"
)
nme_path = (
    persona_dir / "analysis" / "NME_internal" / "final_delivery"
    / "NME_Persona3_Analysis_Master.csv"
)
output_dir = analysis_dir / "outputs"
output_path = output_dir / "phase3_wcm_nme_integration_review_backlog.csv"

if output_path.exists():
    raise FileExistsError(f"Output already exists: {output_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

wcm = read_csv(wcm_path)
nme = read_csv(nme_path)

if len(wcm) != 339 or len(nme) != 102:
    raise ValueError("Unexpected WCM or NME Master row count")

wcm_activities = sorted({
    row["economic_activity_standardised"].strip()
    for row in wcm
})
nme_industries = {
    row["Industry"].strip()
    for row in nme
    if row["Industry"].strip()
}
australian = sorted(
    (
        row for row in wcm
        if row["country_standardised"].strip() == "Australia"
    ),
    key=lambda row: row["organisation_name"]
)

if len(wcm_activities) != 10 or len(australian) != 3:
    raise ValueError("Unexpected WCM activity or Australian example count")

fields = [
    "Review_ID",
    "Review_Type",
    "WCM_Value_Or_Issue",
    "NME_Exact_Text_Overlap",
    "Status",
    "Review_Action",
    "Decision_Rule",
]

rows = []
for index, activity in enumerate(wcm_activities, start=1):
    rows.append({
        "Review_ID": f"WCM-ACT-{index:02}",
        "Review_Type": "Industry classification",
        "WCM_Value_Or_Issue": activity,
        "NME_Exact_Text_Overlap": (
            activity if activity in nme_industries else ""
        ),
        "Status": "UNMAPPED",
        "Review_Action": (
            "Review WCM and NME category definitions; document any "
            "mapping and its limits before cross-source grouping."
        ),
        "Decision_Rule": (
            "Identical wording alone is not a validated classification "
            "crosswalk."
        ),
    })

for index, organisation in enumerate(australian, start=1):
    rows.append({
        "Review_ID": f"WCM-ORG-{index:02}",
        "Review_Type": "Australian organisation overlap",
        "WCM_Value_Or_Issue": organisation["organisation_name"].strip(),
        "NME_Exact_Text_Overlap": "",
        "Status": "NOT_CHECKED",
        "Review_Action": (
            "Check whether an organisation-level NME source exists; "
            "verify identity and coverage before claiming overlap."
        ),
        "Decision_Rule": (
            "NME final analysis Master contains aggregate observations, "
            "not organisation-level identifiers."
        ),
    })

issues = [
    (
        "Geographic grain",
        "WCM has country, while NME includes Australian state and industry aggregates.",
        "Do not assign an Australian state to a WCM organisation without evidence.",
    ),
    (
        "Population and coverage",
        "WCM global ranked organisations and NME Australian CME aggregates differ.",
        "Do not treat WCM ranked counts as Australian CME population counts.",
    ),
    (
        "Reference period",
        "WCM named ranking measures are 2023; NME final observations are FY2024-25.",
        "State both periods; do not present them as same-year measurements.",
    ),
    (
        "Currency and measure definition",
        "WCM turnover is USD billions with sector-specific definitions; NME turnover is AUD.",
        "Do not add or directly rank cross-source amounts without verified definitions and conversion.",
    ),
    (
        "Employee measure",
        "WCM organisation employees mix Headcount and FTE and are incomplete; NME reports aggregate direct employment.",
        "Do not sum or directly compare employee measures without checking coverage and definitions.",
    ),
    (
        "GDP-per-capita ratio",
        "WCM turnover/GDP-per-capita is a contextual ranking ratio with no matching NME measure.",
        "Do not interpret the ratio as contribution to GDP or join it to NME turnover.",
    ),
]

for index, (issue, description, rule) in enumerate(issues, start=1):
    rows.append({
        "Review_ID": f"WCM-COMP-{index:02}",
        "Review_Type": "Comparability",
        "WCM_Value_Or_Issue": f"{issue}: {description}",
        "NME_Exact_Text_Overlap": "",
        "Status": "REQUIRES_REVIEW",
        "Review_Action": "Document scope and definition before integration.",
        "Decision_Rule": rule,
    })

if len(rows) != 19:
    raise ValueError(f"Unexpected review entry count: {len(rows)}")

output_dir.mkdir(parents=True, exist_ok=True)
with output_path.open("w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)

print(f"INTEGRATION REVIEW BACKLOG CREATED: {output_path}")
print("WCM ACTIVITIES: 10 - UNMAPPED")
print("AUSTRALIAN ORGANISATIONS: 3 - OVERLAP NOT CHECKED")
print("COMPARABILITY ISSUES: 6 - REQUIRE REVIEW")
print(f"TOTAL REVIEW ENTRIES: {len(rows)}")
print("No crosswalk, organisation match, or combined metric was asserted.")
