from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from collections import Counter
import csv
import hashlib
import re

base = Path(__file__).resolve().parents[1]
data = base / "outputs" / "analysis"
summary = base / "handover" / "Persona3_Integrated_Analysis_Summary.md"
guide = base / "handover" / "Persona3_PowerBI_Data_Guide.md"

paths = {
    "context": data / "phase6_06_q1_sector_state_comparison.csv",
    "state": data / "phase6_03_occupation_state_ivi_yoy.csv",
    "occupation": data / "phase6_15_q2_national_evidence_comparison.csv",
    "action": data / "phase6_20_q3_recommendation_actions.csv",
}
protected = list(paths.values()) + [guide]
for path in protected + [summary]:
    if not path.is_file():
        raise FileNotFoundError(path)

hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
original_bytes = summary.read_bytes()
original = original_bytes.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")

def read_table(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        if len(fields) != len(set(fields)):
            raise ValueError(f"Duplicate columns: {path.name}")
        rows = list(reader)
        if any(None in row for row in rows):
            raise ValueError(f"Malformed CSV rows: {path.name}")
        return rows, set(fields)

loaded = {name: read_table(path) for name, path in paths.items()}
context, state, occupations, actions = [
    loaded[name][0] for name in ("context", "state", "occupation", "action")
]

def require(name, fields):
    missing = set(fields) - loaded[name][1]
    if missing:
        raise ValueError(f"{name}: missing fields {sorted(missing)}")

count_fields = [
    "Selected_Linked_Occupation_Count",
    "Linked_Occupations_National_S_Count",
    "Linked_Occupations_National_R_Count",
    "Linked_Occupations_National_NS_Count",
    "Linked_Occupations_Mixed_Ratings_Hold_Count",
    "Linked_Occupations_No_Official_Row_Count",
    "Linked_Occupations_Partial_Coverage_Count",
]
require("context", ["CME_Sector", "State", "State_Name",
    "Mapping_Confidence", "Q1_Comparison_Use_Status",
    "Sector_National_CME_Organisations", "State_All_CME_Organisations",
    "State_All_CME_Direct_Employment"] + count_fields)

require("state", ["ANZSCO_v13_Unit_Group", "State", "State_Name",
    "IVI_3Month_Average_2025_08", "IVI_3Month_Average_2026_08",
    "IVI_YoY_Absolute_Change_2025_08_to_2026_08",
    "IVI_YoY_Growth_Fraction_2025_08_to_2026_08",
    "IVI_YoY_Calculation_Status"])

require("occupation", ["ANZSCO_v13_Unit_Group", "Occupation_v13",
    "Official_OSL_National_Ratings_By_2022_Code",
    "Shortage_Interpretation_Status", "Team_Driver",
    "National_Growth_2025_2035", "Q2_Analyst_Review_Type",
    "Linked_CME_Sectors",
    "National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08",
    "National_IVI_YoY_Calculation_Status"])

require("action", ["Recommendation_ID", "Occupation_Codes",
    "Occupation_Count", "Analyst_Action_Priority"])

def unique(rows, keys, label):
    values = [tuple(row[k] for k in keys) for row in rows]
    if len(values) != len(set(values)):
        raise ValueError(f"Duplicate keys: {label}")

unique(context, ["CME_Sector", "State"], "sector-state")
unique(state, ["ANZSCO_v13_Unit_Group", "State"], "occupation-state")
unique(occupations, ["ANZSCO_v13_Unit_Group"], "occupation")
unique(actions, ["Recommendation_ID"], "action")

if (len(context), len(state), len(occupations), len(actions)) != (40, 312, 39, 5):
    raise ValueError("Unexpected source row counts; review before updating.")

def decimal(value):
    number = Decimal(value)
    if not number.is_finite():
        raise ValueError(f"Non-finite numeric value: {value}")
    return number

def number(value):
    if value == "":
        return "Not available"
    return f"{decimal(value).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):,.2f}"

def percent(value):
    if value == "":
        return "Not available"
    result = (decimal(value) * 100).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{result:+.2f}%"

def cell(value):
    text = str(value).replace("|", r"\|")
    return re.sub(r"\s+", " ", text).strip() or "Not available"

def table(headers, rows):
    lines = [
        "| " + " | ".join(cell(x) for x in headers) + " |",
        "| " + " | ".join("---" for _ in headers) + " |",
    ]
    lines.extend("| " + " | ".join(cell(x) for x in row) + " |" for row in rows)
    return "\n".join(lines)

sectors = sorted({row["CME_Sector"] for row in context})
states = sorted({row["State"] for row in context})
if len(sectors) != 5 or len(states) != 8:
    raise ValueError("Expected five sectors and eight jurisdictions.")

sector_rows = []
sector_fields = count_fields + [
    "Mapping_Confidence", "Q1_Comparison_Use_Status",
    "Sector_National_CME_Organisations",
]
for sector in sectors:
    group = [r for r in context if r["CME_Sector"] == sector]
    if {r["State"] for r in group} != set(states):
        raise ValueError(f"Incomplete state coverage: {sector}")
    for field in sector_fields:
        if len({r[field] for r in group}) != 1:
            raise ValueError(f"Repeated national field differs: {sector}, {field}")
    row = group[0]
    counts = [int(row[f]) for f in count_fields]
    if sum(counts[1:]) != counts[0]:
        raise ValueError(f"Rating counts do not reconcile: {sector}")
    sector_rows.append([
        sector, row["Mapping_Confidence"], *counts,
        row["Q1_Comparison_Use_Status"],
    ])

state_context_rows = []
for jurisdiction in states:
    group = [r for r in context if r["State"] == jurisdiction]
    fields = ["State_Name", "State_All_CME_Organisations",
              "State_All_CME_Direct_Employment"]
    for field in fields:
        if len({r[field] for r in group}) != 1:
            raise ValueError(f"Repeated state context differs: {jurisdiction}, {field}")
    row = group[0]
    state_context_rows.append([
        jurisdiction, row["State_Name"],
        row["State_All_CME_Organisations"] or "Not available",
        row["State_All_CME_Direct_Employment"] or "Not available",
    ])

truck = sorted(
    [r for r in state if r["ANZSCO_v13_Unit_Group"] == "7331"],
    key=lambda r: r["State"],
)
if len(truck) != 8 or {r["State"] for r in truck} != set(states):
    raise ValueError("Truck Driver state coverage is incomplete.")

truck_rows = []
for row in truck:
    if row["IVI_YoY_Calculation_Status"] != "CALCULATED":
        raise ValueError(f"Truck IVI not calculated: {row['State']}")
    baseline = decimal(row["IVI_3Month_Average_2025_08"])
    latest = decimal(row["IVI_3Month_Average_2026_08"])
    change = decimal(row["IVI_YoY_Absolute_Change_2025_08_to_2026_08"])
    growth = decimal(row["IVI_YoY_Growth_Fraction_2025_08_to_2026_08"])
    if baseline <= 0:
        raise ValueError("Truck IVI baseline must be positive.")
    if abs((latest - baseline) - change) > Decimal("0.000001"):
        raise ValueError(f"Truck absolute-change mismatch: {row['State']}")
    if abs((latest - baseline) / baseline - growth) > Decimal("0.00000001"):
        raise ValueError(f"Truck growth mismatch: {row['State']}")
    truck_rows.append([
        row["State"], number(str(baseline)), number(str(latest)),
        number(str(change)), percent(str(growth)),
    ])

lookup = {r["ANZSCO_v13_Unit_Group"]: r for r in occupations}
action_codes = {}
membership = {}
for action in sorted(actions, key=lambda r: r["Recommendation_ID"]):
    action_id = action["Recommendation_ID"]
    codes = [x.strip() for x in action["Occupation_Codes"].split(";") if x.strip()]
    if len(codes) != len(set(codes)) or len(codes) != int(action["Occupation_Count"]):
        raise ValueError(f"Action membership count mismatch: {action_id}")
    for code in codes:
        if code not in lookup or code in membership:
            raise ValueError(f"Unknown or overlapping action occupation: {code}")
        membership[code] = action_id
    action_codes[action_id] = codes

if len(membership) != 18 or len(action_codes) != 5:
    raise ValueError("Expected 18 occupations across five action groups.")

occupation_tables = []
for action in sorted(actions, key=lambda r: r["Recommendation_ID"]):
    action_id = action["Recommendation_ID"]
    rows = []
    for code in action_codes[action_id]:
        row = lookup[code]
        growth = row["National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08"]
        if row["National_IVI_YoY_Calculation_Status"] == "CALCULATED":
            if growth == "":
                raise ValueError(f"Calculated national growth is blank: {code}")
            display_growth = percent(growth)
        else:
            if growth != "":
                raise ValueError(f"Unexpected growth for non-calculated row: {code}")
            display_growth = row["National_IVI_YoY_Calculation_Status"]
        rows.append([
            code, row["Occupation_v13"],
            row["Official_OSL_National_Ratings_By_2022_Code"],
            row["Shortage_Interpretation_Status"], row["Team_Driver"],
            display_growth, percent(row["National_Growth_2025_2035"]),
        ])
    occupation_tables.append(
        f"### {action_id} occupation evidence\n\n"
        f"Action sequence: `{action['Analyst_Action_Priority']}`.\n\n" +
        table(
            ["Code (v1.3)", "Occupation", "Mapped official national ratings",
             "Interpretation", "Retained driver", "National IVI YoY",
             "National employment projection"],
            rows,
        )
    )

remaining = sorted(
    [r for r in occupations if r["ANZSCO_v13_Unit_Group"] not in membership],
    key=lambda r: r["ANZSCO_v13_Unit_Group"],
)
if len(remaining) != 21:
    raise ValueError("Expected 21 retained occupations outside the shortlist.")
remaining_counts = Counter(r["Q2_Analyst_Review_Type"] for r in remaining)

start_marker = "<!-- PHASE6_33_EVIDENCE_START -->"
end_marker = "<!-- PHASE6_33_EVIDENCE_END -->"

block = f"""
{start_marker}
## Detailed evidence for report writing

### Q1 sector comparison

The table describes selected occupations linked through broad industries.
S means national shortage, R means regional shortage and NS means no national
shortage in the retained official interpretation. Mixed mappings and incomplete
coverage remain separate. Counts are not CME employee counts, shortage rates,
or a sector-state pressure ranking. National counts repeat across eight state
rows; each sector appears once below.

{table(
    ["CME sector", "Mapping confidence", "Selected occupations", "S", "R", "NS",
     "Mixed hold", "No official row", "Partial coverage", "Aggregate use"],
    sector_rows
)}

Agribusiness and wholesale share Truck Drivers as a national-S occupation.
Financial Services and Health Insurance use the same selected broad-industry
occupation list; NS does not establish absence of local CME recruitment problems.
Motoring is a composite proxy, and its aggregate interpretation remains on hold.
Different list sizes and mappings prevent treating these counts as comparable
CME shortage rates.

Source: [Q1 sector-state comparison](../outputs/analysis/phase6_06_q1_sector_state_comparison.csv).

### Q1 state economic context

These are retained NME all-sector CME figures for each jurisdiction, shown once
rather than summed across repeated sector rows. They provide economic context;
they do not identify the number of employers using a particular occupation.
Sector-state CME organisation counts remain unavailable. Reported Top 100
sector-state turnover is a separate coverage-limited measure; missing entries
must not be described as zero.

{table(
    ["State", "Jurisdiction", "All-sector CME organisations",
     "All-sector CME direct employment"],
    state_context_rows
)}

Source: [Q1 sector-state comparison](../outputs/analysis/phase6_06_q1_sector_state_comparison.csv).
The retained Q1 findings identify the NME economic reference period as FY2024-25.

### Q1 Truck Driver state advertisement comparison

Levels are whole-economy online-advertisement three-month moving averages,
not CME vacancies. Decimal levels arise from averaging.
The comparison is August 2025 to August 2026, and is not seasonally adjusted.
States are presented alphabetically rather than as a shortage-severity ranking.
Read absolute levels and changes alongside percentages, especially for small baselines.

{table(
    ["State", "Aug 2025 level", "Aug 2026 level", "Absolute change", "YoY change"],
    truck_rows
)}

National shortage interpretation is separate from these state advertisement
changes. Rising advertisements do not measure CME employer exposure or prove
a training or retention cause.

Source: [Occupation-state IVI evidence](../outputs/analysis/phase6_03_occupation_state_ivi_yoy.csv).

### Q2 and Q3 occupation detail and time horizons

The following tables identify all 18 occupations in the five proposed action
groups. Codes in the first column use ANZSCO v1.3; the mapped national-rating
column retains the ANZSCO 2022 codes and ratings from the source.
Do not interpret a mixed mapping as one confirmed national shortage.

IVI YoY compares August 2025 and August 2026 national three-month advertisement
moving averages. Employment projections compare May 2025 and May 2035.
They have different measures and horizons and must not be combined into a
shortage score. Both describe the national occupation rather than CME demand.

Drivers are retained evidence labels. An Uncertain label does not establish a
training or retention cause. Training and retention assessments remain
conditional on employer role confirmation, cause investigation and feasibility.
The action sequence is analyst judgement rather than an official severity or
return-on-investment ranking.

{chr(10).join(occupation_tables)}

Sources: [Q2 national occupation evidence](../outputs/analysis/phase6_15_q2_national_evidence_comparison.csv)
and [Q3 proposed actions](../outputs/analysis/phase6_20_q3_recommendation_actions.csv).
Partner types, decision gates and proposed measures are recorded in the
existing action sections of this document. Costs, commitments and numeric
outcome targets remain unestablished.

### Other Q2 occupations retained in the analysis

These 21 occupations remain in the full Q2 evidence table. Their absence from
the five selected action groups does not mean that they were deleted or that
CME recruitment risk has been ruled out.

{table(
    ["Code (v1.3)", "Occupation", "National interpretation", "Q2 review category"],
    [[r["ANZSCO_v13_Unit_Group"], r["Occupation_v13"],
      r["Shortage_Interpretation_Status"], r["Q2_Analyst_Review_Type"]]
     for r in remaining]
)}

Source: [Full Q2 occupation evidence](../outputs/analysis/phase6_15_q2_national_evidence_comparison.csv).

### Source trace and citation use

For report references, use the original source titles, periods and URLs retained
in the evidence files and delivery documentation. The analytical CSV filenames
identify the calculation trail; they do not replace original source attribution.

- Q1 context retains NME master record IDs and its source-master path.
- Occupation-state IVI retains source file, sheet, Excel row and URL.
- National IVI retains its own source file, sheet, Excel row and URL.
- Official national ratings retain mapped codes, source rows and source URL.
- Driver and projection fields retain their stated provenance and interpretation limits.
  Earlier selected source spot checks do not constitute a complete re-audit of
  every original driver or projection.
- WCM remains separate organisational context and is excluded from a workforce
  pressure calculation.

This addition checks selected calculations, table coverage and output integrity.
The complete integrated narrative remains pending content review.
{end_marker}
""".strip()

if start_marker in original or end_marker in original:
    if original.count(start_marker) != 1 or original.count(end_marker) != 1:
        raise ValueError("Invalid existing completion block markers.")
    updated, count = re.subn(
        re.escape(start_marker) + r".*?" + re.escape(end_marker),
        lambda match: block, original, flags=re.S,
    )
    if count != 1:
        raise ValueError("Could not replace existing completion block.")
else:
    anchor = "## How the three answers connect"
    if original.count(anchor) != 1:
        raise ValueError("Expected one integration heading.")
    updated = original.replace(anchor, block + "\n\n" + anchor, 1)

next_heading = "## Next delivery steps"
if updated.count(next_heading) != 1:
    raise ValueError("Expected one next-delivery section.")
next_pattern = r"(?m)^## Next delivery steps\s*\n.*?(?=^## |\Z)"
next_text = """## Next delivery steps

1. Review the supplemented integrated narrative and displayed evidence tables.
2. Finalise the team handover and verify that its linked evidence is accessible.
3. Complete numeric Power BI measures and their aggregation rules.
4. Implement and test model relationships, filters, measures and visuals.

The Power BI data guide and four dimension/bridge CSVs have been prepared.
Power BI model execution, numeric measure implementation and filter tests remain
pending. The integrated answer is one document; Power BI retains separate tables
where their row units differ.

"""
updated, count = re.subn(next_pattern, lambda match: next_text, updated, flags=re.S)
if count != 1:
    raise ValueError("Could not refresh next-delivery section.")

# Preserve everything outside the two deliberately refreshed sections.
def untouched(text):
    text = re.sub(
        re.escape(start_marker) + r".*?" + re.escape(end_marker),
        "", text, flags=re.S,
    )
    text = re.sub(next_pattern, "", text, flags=re.S)
    return re.sub(r"\s+", " ", text).strip()

if untouched(original) != untouched(updated):
    raise ValueError("Content outside authorised sections changed.")

if updated.count(start_marker) != 1 or updated.count(end_marker) != 1:
    raise ValueError("Completion block presence check failed.")
if block not in updated:
    raise ValueError("Evidence block inclusion check failed.")

for path in protected:
    if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[path]:
        raise RuntimeError(f"Source changed before write: {path.name}")

# Replace only after all preparation checks pass.
temporary = summary.with_name(summary.name + ".phase6_33.tmp")
try:
    temporary.write_text(updated, encoding="utf-8")
    if temporary.read_text(encoding="utf-8") != updated:
        raise RuntimeError("Temporary write/read check failed.")
    if summary.read_bytes() != original_bytes:
        raise RuntimeError("Summary changed during preparation.")
    temporary.replace(summary)
    if summary.read_text(encoding="utf-8") != updated:
        summary.write_bytes(original_bytes)
        raise RuntimeError("Summary write/read mismatch; original restored.")
finally:
    if temporary.exists():
        temporary.unlink()

changed = [
    p.name for p in protected
    if hashlib.sha256(p.read_bytes()).hexdigest() != hashes[p]
]
if changed:
    summary.write_bytes(original_bytes)
    raise RuntimeError("Protected source changed: " + ", ".join(changed))

print(f"UPDATED: {summary}")
print(f"SECTOR COMPARISON ROWS: {len(sector_rows)}")
print(f"STATE ECONOMIC CONTEXT ROWS: {len(state_context_rows)}")
print(f"TRUCK DRIVER STATE CALCULATIONS CHECKED: {len(truck_rows)}")
print(f"ACTION GROUPS INCLUDED: {len(action_codes)}")
print(f"ACTION OCCUPATIONS INCLUDED: {len(membership)}")
print(f"OTHER Q2 OCCUPATIONS INCLUDED: {len(remaining)}")
print(f"OTHER Q2 REVIEW CATEGORIES: {dict(sorted(remaining_counts.items()))}")
print("EXISTING CONTENT OUTSIDE UPDATED SECTIONS: PRESERVED")
print("POWER BI PREPARATION STATUS: REFRESHED")
print("PROTECTED SOURCE FILES CHANGED: 0")
print("HANDOVER SUMMARY UPDATED: 1")
print("NEW ANALYSIS CSV FILES: 0")
print("WRITE/READ CHECK: PASSED")
print("ISSUES: 0")
print("INTEGRATED SUMMARY EVIDENCE COMPLETION: PASSED")
print("STATUS: INTEGRATED_DRAFT_PENDING_CONTENT_REVIEW")
print("BOUNDARY: Checks selected source consistency, eight Truck Driver calculations, occupation coverage and document preservation. It does not re-audit all external evidence, approve the entire narrative or test Power BI.")
print("\nADDED EVIDENCE CONTENT FOR REVIEW\n")
print(block)
