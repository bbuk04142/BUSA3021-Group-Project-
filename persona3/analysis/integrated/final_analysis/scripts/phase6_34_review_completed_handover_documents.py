from pathlib import Path
from urllib.parse import urlsplit, unquote
from decimal import Decimal, ROUND_HALF_UP
import csv
import hashlib
import re

base = Path(__file__).resolve().parents[1]
handover = base / "handover"
data = base / "outputs" / "analysis"

summary = handover / "Persona3_Integrated_Analysis_Summary.md"
guide = handover / "Persona3_PowerBI_Data_Guide.md"
occupation_path = data / "phase6_15_q2_national_evidence_comparison.csv"
action_path = data / "phase6_20_q3_recommendation_actions.csv"

connection_files = [
    handover / "powerbi_data" / name for name in [
        "Dim_Sector.csv",
        "Dim_State.csv",
        "Bridge_Sector_Occupation.csv",
        "Bridge_Action_Occupation.csv",
    ]
]
required = [summary, guide, occupation_path, action_path] + connection_files

for path in required:
    if not path.is_file():
        raise FileNotFoundError(path)

hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in required}
texts = {
    p: p.read_text(encoding="utf-8-sig")
    for p in [summary, guide]
}

def normalise(value):
    return re.sub(r"\s+", " ", value).strip()

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

occupations = read_csv(occupation_path)
actions = read_csv(action_path)
lookup = {r["ANZSCO_v13_Unit_Group"]: r for r in occupations}
if len(occupations) != 39 or len(lookup) != 39 or len(actions) != 5:
    raise ValueError("Unexpected occupation or action coverage.")

issues = []
checks = 0

def check(condition, label):
    global checks
    checks += 1
    print(f"{label}: {'PASSED' if condition else 'FAILED'}")
    if not condition:
        issues.append(label)

content = texts[summary]
flat = normalise(content)

check(
    "INTEGRATED_DRAFT_PENDING_CONTENT_REVIEW" in content,
    "Draft status retained",
)

required_headings = [
    "## Purpose and decision scope",
    "## Detailed evidence for report writing",
    "### Q1 sector comparison",
    "### Q1 state economic context",
    "### Q1 Truck Driver state advertisement comparison",
    "### Q2 and Q3 occupation detail and time horizons",
    "### Other Q2 occupations retained in the analysis",
    "### Source trace and citation use",
    "## How the three answers connect",
    "## Proposed BCCM actions and decision gates",
    "## Interpretation limits",
    "## WCM treatment",
    "## Data and validation basis",
    "## How the files were prepared and analysed",
    "## Next delivery steps",
]
for heading in required_headings:
    check(
        heading in content.splitlines(),
        f"Summary section — {heading.lstrip('# ')}",
    )

check(
    content.count("<!-- PHASE6_33_EVIDENCE_START -->") == 1
    and content.count("<!-- PHASE6_33_EVIDENCE_END -->") == 1,
    "Single supplementary evidence block",
)

block_match = re.search(
    r"<!-- PHASE6_33_EVIDENCE_START -->(.*?)"
    r"<!-- PHASE6_33_EVIDENCE_END -->",
    content, flags=re.S,
)
block = block_match.group(1) if block_match else ""

def escape_cell(value):
    return normalise(str(value).replace("|", r"\|")) or "Not available"

def percent(value):
    if value == "":
        return "Not available"
    number = Decimal(value)
    if not number.is_finite():
        raise ValueError("Non-finite percentage source.")
    return f"{(number * 100).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):+.2f}%"

membership = {}
display_rows_checked = 0

for action in actions:
    action_id = action["Recommendation_ID"]
    codes = [x.strip() for x in action["Occupation_Codes"].split(";") if x.strip()]
    check(
        len(codes) == len(set(codes)) == int(action["Occupation_Count"]),
        f"{action_id} membership count",
    )

    section = re.search(
        rf"(?m)^### {re.escape(action_id)} occupation evidence\s*\n"
        r"(.*?)(?=^### |\Z)",
        block, flags=re.S,
    )
    section_text = section.group(1) if section else ""
    check(bool(section), f"{action_id} evidence section")

    for code in codes:
        if code not in lookup or code in membership:
            issues.append(f"Unknown or overlapping action occupation: {code}")
            continue
        membership[code] = action_id
        row = lookup[code]
        if row["National_IVI_YoY_Calculation_Status"] == "CALCULATED":
            ivi = percent(row["National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08"])
        else:
            ivi = row["National_IVI_YoY_Calculation_Status"]

        values = [
            code,
            row["Occupation_v13"],
            row["Official_OSL_National_Ratings_By_2022_Code"],
            row["Shortage_Interpretation_Status"],
            row["Team_Driver"],
            ivi,
            percent(row["National_Growth_2025_2035"]),
        ]
        expected = "| " + " | ".join(escape_cell(v) for v in values) + " |"
        check(expected in section_text.splitlines(), f"{action_id} displayed evidence — {code}")
        display_rows_checked += 1

remaining = [r for r in occupations if r["ANZSCO_v13_Unit_Group"] not in membership]
remaining_match = re.search(
    r"(?m)^### Other Q2 occupations retained in the analysis\s*\n"
    r"(.*?)(?=^### |\Z)", block, flags=re.S,
)
remaining_section = remaining_match.group(1) if remaining_match else ""

for row in remaining:
    values = [
        row["ANZSCO_v13_Unit_Group"], row["Occupation_v13"],
        row["Shortage_Interpretation_Status"], row["Q2_Analyst_Review_Type"],
    ]
    expected = "| " + " | ".join(escape_cell(v) for v in values) + " |"
    check(
        expected in remaining_section.splitlines(),
        f"Retained Q2 occupation — {row['ANZSCO_v13_Unit_Group']}",
    )

check(len(membership) == 18 and len(remaining) == 21, "39 occupations accounted for")

check(
    "August 2025 and August 2026" in flat
    and "May 2025 and May 2035" in flat,
    "Different evidence horizons explicitly described",
)
check(
    "Prepare the Power BI data guide with table grain" not in content,
    "Outdated guide-preparation step removed",
)
check(
    "Power BI data guide and four dimension/bridge CSVs have been prepared" in flat,
    "Prepared Power BI files acknowledged",
)
check(
    "Power BI model execution, numeric measure implementation and filter tests remain pending" in flat,
    "Unexecuted Power BI work remains pending",
)

# Check local inline Markdown links without fetching external URLs.
link_re = re.compile(r"\[[^\]\n]+\]\(([^)\n]+)\)")
local_links = 0
external_links = 0
linked_files = set()

for document, text in texts.items():
    for raw in link_re.findall(text):
        target = raw.strip()
        if target.startswith("<") and ">" in target:
            target = target[1:target.index(">")]
        else:
            target = re.split(r'\s+["\']', target, maxsplit=1)[0]
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc:
            external_links += 1
            continue
        if not parsed.path:
            continue
        resolved = (document.parent / unquote(parsed.path)).resolve()
        local_links += 1
        check(resolved.is_file(), f"Local link — {document.name} → {target}")
        if resolved.is_file():
            linked_files.add(resolved)

for path in required:
    check(
        hashlib.sha256(path.read_bytes()).hexdigest() == hashes[path],
        f"Unchanged input — {path.name}",
    )

print("\nSUMMARY")
print(f"DOCUMENTS READ: {len(texts)}")
print(f"CHECKS PERFORMED: {checks}")
print(f"ACTION EVIDENCE ROWS CHECKED: {display_rows_checked}")
print(f"OTHER Q2 EVIDENCE ROWS CHECKED: {len(remaining)}")
print(f"LOCAL LINK OCCURRENCES CHECKED: {local_links}")
print(f"DISTINCT EXISTING LINKED FILES: {len(linked_files)}")
print(f"EXTERNAL LINKS NOT FETCHED: {external_links}")
print(f"ISSUES: {len(issues)}")
print("INPUT FILES CHANGED: 0")
print("HANDOVER DOCUMENTS CHANGED: 0")
print("STATUS: INTEGRATED_DRAFT_PENDING_CONTENT_REVIEW")
print("POWER BI EXECUTION: PENDING")
print("BOUNDARY: Checks source-derived displayed occupation rows, document sections, local link existence and preserved files. Link existence does not establish standalone package completeness. Narrative judgement and Power BI execution require separate review.")

if issues:
    print("\nISSUE DETAILS")
    for issue in issues:
        print(f"  {issue}")
    raise RuntimeError("Completed handover document checks failed.")

print("COMPLETED HANDOVER DOCUMENT CHECKS: PASSED")

for document, text in texts.items():
    print(f"\n===== FULL DOCUMENT: {document.name} =====\n")
    print(text)
    print(f"\n===== END DOCUMENT: {document.name} =====\n")
