import csv
import hashlib
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
results = analysis / "outputs/analysis"
delivery = repo / "persona3/analysis/integrated/final_delivery"
output = analysis / "handover/Persona3_PowerBI_Data_Guide.md"

specs = [
    (
        "Q1_Context",
        results / "phase6_06_q1_sector_state_comparison.csv",
        40, ["CME_Sector", "State"],
        "One selected sector-state combination. CME scale context and descriptive comparison.",
    ),
    (
        "Occupation_State_IVI",
        results / "phase6_03_occupation_state_ivi_yoy.csv",
        312, ["ANZSCO_v13_Unit_Group", "State"],
        "One occupation-state combination. State advertisement levels, changes and retained evidence.",
    ),
    (
        "Occupation_Summary",
        results / "phase6_15_q2_national_evidence_comparison.csv",
        39, ["ANZSCO_v13_Unit_Group"],
        "One occupation. National evidence, projections and analyst review category.",
    ),
    (
        "Recommendation_Actions",
        results / "phase6_20_q3_recommendation_actions.csv",
        5, ["Recommendation_ID"],
        "One proposed action. Partner types, decision gates and proposed evaluation measures.",
    ),
    (
        "Sector_Occupation_Detail",
        results / "phase6_05_q1_detail_with_ivi_yoy.csv",
        480, ["CME_Sector", "ANZSCO_v13_Unit_Group", "State"],
        "One selected sector-occupation-state link. Source for sector linkage and Q1 detail.",
    ),
    (
        "WCM_Context",
        delivery / "Persona3_WCM_Organisation_Context.csv",
        13, ["Analysis_Record_ID"],
        "Separate organisation-context records. Optional context, not Australian shortage measurement.",
    ),
]

tables = {}
before = {}

for label, path, count, keys, purpose in specs:
    before[path] = hashlib.sha256(path.read_bytes()).hexdigest()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames or []
        rows = list(reader)

    if len(columns) != len(set(columns)) or not set(keys).issubset(columns):
        raise ValueError(f"Invalid columns: {path.name}")
    if len(rows) != count:
        raise ValueError(f"Unexpected row count: {path.name}")
    if any(None in row or any(value is None for value in row.values())
           for row in rows):
        raise ValueError(f"Malformed CSV: {path.name}")

    values = [tuple(row[key] for key in keys) for row in rows]
    if len(set(values)) != len(values) or any(
        any(not value.strip() for value in key) for key in values
    ):
        raise ValueError(f"Invalid keys: {path.name}")

    tables[label] = (columns, rows)
    print(f"  {label}: PASSED | rows={len(rows)} | columns={len(columns)}")

occupation_codes = {
    row["ANZSCO_v13_Unit_Group"]
    for row in tables["Occupation_Summary"][1]
}
state_codes = {row["State"] for row in tables["Occupation_State_IVI"][1]}
if state_codes != {"NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"}:
    raise ValueError("Unexpected jurisdiction scope")

for label in ["Occupation_State_IVI", "Sector_Occupation_Detail"]:
    if any(row["ANZSCO_v13_Unit_Group"] not in occupation_codes
           for row in tables[label][1]):
        raise ValueError(f"Occupation reference mismatch: {label}")

sector_links = {
    (row["CME_Sector"], row["ANZSCO_v13_Unit_Group"])
    for row in tables["Sector_Occupation_Detail"][1]
}
action_links = set()
for row in tables["Recommendation_Actions"][1]:
    codes = [
        value.strip() for value in row["Occupation_Codes"].split(";")
        if value.strip()
    ]
    if len(codes) != len(set(codes)):
        raise ValueError("Duplicate action occupation codes")
    for code in codes:
        if code not in occupation_codes:
            raise ValueError(f"Unknown action occupation: {code}")
        action_links.add((row["Recommendation_ID"], code))

if len(action_links) != 18:
    raise ValueError("Unexpected recommendation bridge scope")

parts = [
    "# Persona 3 — Power BI data guide",
    "",
    "Status: MODEL_SPECIFICATION_PENDING_IMPLEMENTATION_AND_TESTING.",
    "",
    "## Start here",
    "",
    (
        "Read Persona3_Integrated_Analysis_Summary.md for answers, rationale "
        "and interpretation limits. Use the CSVs below for the dashboard. "
        "Do not import every diagnostic or claim-review file as dashboard data."
    ),
    "",
    (
        "Resolve file paths from the repository root when building Power Query. "
        "The paths below are relative to this guide for navigation. "
        "Use a configurable repository-root parameter for portable refresh."
    ),
    "",
    "## Data tables",
    "",
]

for label, path, count, keys, purpose in specs:
    relative = Path(
        "../outputs/analysis/" + path.name
        if path.parent == results
        else "../../final_delivery/" + path.name
    ).as_posix()
    columns, rows = tables[label]
    parts.extend([
        f"### {label}",
        "",
        f"- Source: [{path.name}]({relative})",
        f"- Rows: {count}.",
        f"- Key: {' + '.join(keys)}.",
        f"- Purpose: {purpose}",
        "- Observed columns:",
        "",
        "```text",
        "\n".join(columns),
        "```",
        "",
    ])

parts.extend([
    "## Proposed model",
    "",
    "- Create Dim_State with one row per jurisdiction and Dim_Sector with one row per selected sector.",
    "- Occupation_Summary has a unique occupation code and can act as the occupation lookup.",
    "- Relate Dim_State to Q1_Context and Occupation_State_IVI using State: one-to-many, single direction.",
    "- Relate Dim_Sector to Q1_Context using CME_Sector: one-to-many, single direction.",
    "- Relate Occupation_Summary to Occupation_State_IVI using occupation code: one-to-many, single direction.",
    "",
    "### Sector-to-occupation filtering",
    "",
    (
        f"Derive a distinct CME_Sector × occupation-code bridge from "
        f"Sector_Occupation_Detail. Observed distinct pairs: {len(sector_links)}."
    ),
    "",
    (
        "Use Dim_Sector and Occupation_Summary as the unique lookup tables. "
        "Both can filter the bridge through single-direction relationships. "
        "These relationships alone do not propagate a sector selection back "
        "to Occupation_Summary or onward to state IVI facts."
    ),
    "",
    (
        "For sector-filtered occupation or IVI measures, apply the selected "
        "bridge occupation codes explicitly, for example using TREATAS. "
        "Define expected behaviour and test it before finalising measures. "
        "Do not enable model-wide bidirectional filtering automatically."
    ),
    "",
    "### Recommendation-to-occupation filtering",
    "",
    "- Split Recommendation_Actions.Occupation_Codes on semicolons, trim codes and create a distinct action-occupation bridge.",
    f"- Expected distinct action-occupation pairs: {len(action_links)}.",
    "- Relate Recommendation_Actions and Occupation_Summary to this bridge through their unique keys.",
    "- Single-direction relationships do not automatically make an action selection filter occupation evidence.",
    "- Use an explicit selected-code measure or controlled visual filtering to show related occupation evidence.",
    "",
    "### Detailed and optional context",
    "",
    "- Sector_Occupation_Detail can support a dedicated detail table with lookup relationships if required.",
    "- Do not directly join the two state-grain fact tables to each other.",
    "- Keep WCM_Context separate initially; no validated workforce join is specified.",
    "- National evidence is not state-specific. A state filter must not imply state-specific national projections.",
    "",
    "## Data types and aggregation",
    "",
    "- Keep occupation codes, record IDs and recommendation IDs as text.",
    "- Load CSVs as UTF-8 and retain blank values as nulls.",
    "- Type numeric columns explicitly; check locale and decimal parsing.",
    "- Format growth fractions as percentages: 0.10 displays as 10%.",
    "- Keep missing coverage distinct from an observed zero.",
    "- National sector totals repeat by state: select the appropriate context value, not SUM across states.",
    "- All-sector state totals repeat by sector: do not SUM across sectors.",
    "- Top100 turnover is partial reporting context, not total sector-state turnover.",
    "- State advertisement evidence is duplicated across linked sectors in Sector_Occupation_Detail.",
    "- Use the unique Occupation_State_IVI table for IVI totals, not repeated sector-detail rows.",
    "- Do not SUM occupation projections or average percentage changes to create national growth.",
    "- National IVI measures use retained national AUST levels.",
    "- If a selected-occupation aggregate growth measure is introduced, define its coverage and calculate from baseline/latest levels.",
    "- When a baseline is zero or evidence is unavailable, display percentage growth as blank with an explanation.",
    "- Recommendation counts are action counts; occupation counts are not employer or employee counts.",
    "",
    "## Page specifications",
    "",
    "### Q1 — Sector and state context",
    "",
    "- Sector and state context table with explicit national, all-sector-state and Top100 labels.",
    "- Occupation-state IVI table or bars showing baseline, latest, absolute change and percentage change.",
    "- Sector, occupation and state controls; implement and test bridge filtering.",
    "- Show mapping confidence, missing coverage and the absence of a validated severity ranking.",
    "",
    "### Q2 — Occupation risk and drivers",
    "",
    "- National occupation comparison with shortage interpretation, driver interpretation, IVI change and projections.",
    "- Separate current advertisement movement from the ten-year employment outlook.",
    "- Filters for occupation, review category and official interpretation.",
    "- State evidence drill-through; label national context clearly within the state view.",
    "- Retain regional R, classification HOLD and official-coverage review distinctly.",
    "",
    "### Q3 — Proposed actions",
    "",
    "- Five-row action table and selected-action detail panel.",
    "- Display partner types, decision gate, proposed measures and evidence limit.",
    "- Optional related-occupation panel using the validated action bridge and explicit filtering.",
    "- Label action order as analyst sequencing, not an official severity score.",
    "- Show unconfirmed costs, feasibility and partner participation.",
    "",
    "## Minimum implementation checks",
    "",
    "- Confirm imported table counts and unique keys against this guide.",
    "- Confirm bridge pair counts and absence of unknown occupation codes.",
    "- Verify sector and action selections return the expected occupation sets.",
    "- Verify totals do not increase merely because an occupation links to multiple sectors.",
    "- Reconcile displayed Truck Driver national values with the national evidence CSV.",
    "- Reconcile state values with Occupation_State_IVI and show their reference periods.",
    "- Test blank, zero-baseline, regional, hold and missing-coverage cases.",
    "- Test single selection, multiple selection, no selection and conflicting filters.",
    "- Check that national context is not presented as state-level evidence.",
    "- Test refresh using a second repository location or the configured root parameter.",
    "",
    "## Readiness boundary",
    "",
    (
        "This guide records observed schemas and proposed modelling behaviour. "
        "It does not create Power Query tables, DAX measures, relationships or "
        "visuals. Bridge counts were profiled as sets in Python; bridge CSVs "
        "have not been produced by this step."
    ),
    "",
    (
        "The dashboard becomes implementation-ready after the derived tables "
        "and explicit filter measures are prepared and validated. It becomes "
        "complete only after Power BI behaviour and displayed values are tested."
    ),
])

text = "\n".join(parts).rstrip() + "\n"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(text, encoding="utf-8-sig")

if output.read_text(encoding="utf-8-sig") != text:
    raise ValueError("Power BI guide write/read mismatch")
for path, digest in before.items():
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Input changed: {path.name}")

print(f"\nOUTPUT: {output}")
print(f"DATA TABLES PROFILED: {len(specs)}")
print(f"SECTOR-OCCUPATION DISTINCT PAIRS: {len(sector_links)}")
print(f"ACTION-OCCUPATION DISTINCT PAIRS: {len(action_links)}")
print("INPUT FILES CHANGED: 0")
print("WRITE/READ CHECK: PASSED")
print("ISSUES: 0")
print("POWER BI DATA GUIDE PREPARATION: PASSED")
print("POWER BI IMPLEMENTATION: PENDING")
