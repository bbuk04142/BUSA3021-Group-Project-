from pathlib import Path
from datetime import datetime, timezone, timedelta
from urllib.parse import urlsplit, unquote
import hashlib
import re

base = Path(__file__).resolve().parents[1]
handover = base / "handover"
summary = handover / "Persona3_Integrated_Analysis_Summary.md"
guide = handover / "Persona3_PowerBI_Data_Guide.md"
review = base / "outputs" / "diagnostics" / "phase6_34_completed_handover_review.txt"
log = base / "logs" / "phase6_integrated_analysis_and_handover_review.md"

for path in [summary, guide, review]:
    if not path.is_file():
        raise FileNotFoundError(path)

review_text = review.read_text(encoding="utf-8-sig")
if "COMPLETED HANDOVER DOCUMENT CHECKS: PASSED" not in review_text:
    raise RuntimeError("Required Phase 6-34 pass result is missing.")
if not re.search(r"(?m)^ISSUES:\s*0\s*$", review_text):
    raise RuntimeError("Phase 6-34 does not report zero issues.")

originals = {p: p.read_bytes() for p in [summary, guide]}
texts = {
    p: raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    for p, raw in originals.items()
}
protected = sorted(
    set((base / "outputs" / "analysis").glob("*.csv"))
    | set((handover / "powerbi_data").glob("*.csv"))
    | {review}
)
hashes = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}

def replace_once(text, old, new):
    if old in text:
        if text.count(old) != 1:
            raise ValueError(f"Replacement is not unique: {old[:90]}")
        return text.replace(old, new, 1)
    if new in text:
        return text
    raise ValueError(f"Expected wording not found: {old[:90]}")

s = texts[summary]
replacements = [
    (
        "Status: INTEGRATED_DRAFT_PENDING_CONTENT_REVIEW.",
        "Status: ANALYST_HANDOVER_CONTENT_REVIEWED."
    ),
    (
        "The complete integrated narrative remains pending content review.",
        "The integrated narrative has been read for cross-question consistency. "
        "No clear contradiction in the core conclusions was identified in that review. "
        "This is an analyst content review, not independent approval or an exhaustive external-source audit."
    ),
    (
        "Checkpoint logs document earlier work and its limits. Their pending statuses refer to the time each log was written. This summary remains a draft awaiting integrated content review.",
        "Checkpoint logs document earlier work and its limits. Their pending statuses refer to the time each log was written. This summary records the reviewed analyst handover; proposed interventions still require employer confirmation and feasibility assessment."
    ),
    (
        "The full integrated narrative remains subject to content review.",
        "The integrated summary and Power BI guide have been read together for consistency. "
        "The review does not establish employer exposure, optimal action sequencing, "
        "intervention effectiveness or executed Power BI behaviour."
    ),
]
for old, new in replacements:
    s = replace_once(s, old, new)

# Separate Markdown table endings from following headings.
s = re.sub(r"(?m)^(\|[^\n]*\|)\n(?=### )", r"\1\n\n", s)

next_pattern = r"(?m)^## Next delivery steps\s*\n.*?(?=^## |\Z)"
next_text = """## Next delivery steps

1. Assemble the team delivery package with these documents, required CSVs and accessible evidence links.
2. Verify the package inventory and file integrity before sharing it.
3. Implement numeric Power BI measures using the documented aggregation rules.
4. Implement and test relationships, filters, measures, visuals and refresh.

The integrated analytical handover has received a content consistency review.
The Power BI data guide and four dimension/bridge CSVs have been prepared.
Power BI model execution, numeric measures and filter tests remain pending.
The integrated answer is one document; Power BI retains separate tables where
their row units differ.

"""
if len(re.findall(r"(?m)^## Next delivery steps\s*$", s)) != 1:
    raise ValueError("Expected one next-delivery section.")
s, count = re.subn(next_pattern, lambda match: next_text, s, flags=re.S)
if count != 1:
    raise ValueError("Next-delivery update failed.")

g = texts[guide]
guide_replacements = [
    (
        "- Create Dim_State with one row per jurisdiction and Dim_Sector with one row per selected sector.",
        "- Import the prepared Dim_State and Dim_Sector CSVs listed below; they contain one row per jurisdiction and selected sector respectively."
    ),
    (
        "Derive a distinct CME_Sector × occupation-code bridge from Sector_Occupation_Detail. Observed distinct pairs: 60.",
        "Use the prepared Bridge_Sector_Occupation.csv, derived from Sector_Occupation_Detail. It contains 60 distinct sector-occupation pairs."
    ),
    (
        "- Split Recommendation_Actions.Occupation_Codes on semicolons, trim codes and create a distinct action-occupation bridge.",
        "- Use the prepared Bridge_Action_Occupation.csv. Its preparation split the semicolon-delimited action codes, trimmed them and retained distinct action-occupation pairs."
    ),
    (
        "The dashboard becomes implementation-ready after the derived tables and explicit filter measures are prepared and validated. It becomes complete only after Power BI behaviour and displayed values are tested.",
        "The prepared tables and modelling instructions support dashboard construction. "
        "The example filter measure still requires execution and testing, and numeric measures remain to be implemented. "
        "The dashboard becomes complete only after Power BI behaviour, displayed values and refresh are tested."
    ),
    (
        "This step adds implementation instructions and an unexecuted DAX example.",
        "Phase 6-30 added implementation instructions and an unexecuted DAX example. "
        "The subsequent document review clarified the use of the prepared files."
    ),
]
for old, new in guide_replacements:
    g = replace_once(g, old, new)

date = datetime.now(timezone(timedelta(hours=11))).date().isoformat()
checkpoint = f"""# Phase 6 — Integrated analysis and handover review checkpoint

Date: {date}
Status: ANALYST_HANDOVER_CONTENT_REVIEWED.
Delivery package: PENDING_ASSEMBLY_AND_VALIDATION.
Power BI implementation and execution tests: PENDING.
Git commit and push for this checkpoint: PENDING.

## Reviewed outputs

- [Integrated analysis summary](../handover/Persona3_Integrated_Analysis_Summary.md)
- [Power BI data guide](../handover/Persona3_PowerBI_Data_Guide.md)
- [Phase 6-34 document inspection](../outputs/diagnostics/phase6_34_completed_handover_review.txt)

## Preparation and evidence review

- Phase 6-24 profiled the six original delivery tables, analytical outputs and answer drafts.
- Phase 6-25 reported 41,292 field comparisons with zero differences across retained source fields and selected shared evidence.
- Phases 6-26 and 6-27 assembled the Q1–Q2–Q3 narrative and documented methods and selected evidence checks.
- Phases 6-28 through 6-30 prepared the Power BI guide, four dimension/bridge CSVs and modelling instructions.
- Phases 6-31 and 6-32 inspected the handover and actual fields before supplementing it.
- Phase 6-33 added five sector comparisons, eight state context rows, eight Truck Driver state comparisons, 18 action-occupation evidence rows and 21 retained Q2 occupation rows.
- Phase 6-34 reported 105 passed checks, zero issues, 26 local link occurrences and 16 distinct existing linked files.
- Phase 6-34 checked all 18 displayed action-occupation rows and the remaining 21 Q2 rows against the analytical CSV.
- The integrated summary and guide were read in full for cross-question and modelling-instruction consistency.
- No clear contradiction in the core Q1–Q2–Q3 conclusions was identified during that content review.

## Finalisation in Phase 6-35

- Recorded analyst content-review status in the integrated summary.
- Retained all numerical evidence and proposed action directions.
- Clarified that the Power BI dimensions and bridges are already prepared.
- Separated table endings from following headings.
- Updated remaining delivery tasks.
- Preserved the analytical CSVs and dimension/bridge CSVs.

## Analytical boundaries retained

- Broad-industry links do not establish actual CME occupation employment or affected-employer counts.
- A combined sector-state CME shortage-severity ranking is not established.
- Truck Driver cause evidence remains Uncertain.
- Shared NS occupations support monitoring rather than a confirmed current-shortage claim.
- Training and retention assessments require employer relevance, local evidence and feasibility checks.
- Regional R, mixed-mapping holds and incomplete coverage remain distinct.
- Advertisement movement and employment projections have different measures and reference periods.
- WCM remains separate organisational context.
- Costs, partner commitments, numeric targets and intervention effectiveness remain unestablished.
- Source preservation and content review do not independently re-audit all external evidence or approve every analytical judgement.

## Remaining delivery and implementation work

1. Assemble and validate a portable team package with the required documents and data.
2. Complete the scoped Git checkpoint.
3. Implement Power BI imports, relationships and numeric measures.
4. Test selections, totals, missing values, displayed evidence and refresh.

Existing historical logs and CSV proposal statuses retain their original stage-specific values.
This checkpoint records the current document-review state; it does not convert proposals
into approved or funded interventions.
"""

updates = {summary: s, guide: g, log: checkpoint}
link_count = 0
for document, text in updates.items():
    for target in re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", text):
        parsed = urlsplit(target.strip())
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        resolved = (document.parent / unquote(parsed.path)).resolve()
        if not resolved.is_file():
            raise FileNotFoundError(f"Broken link in {document.name}: {target}")
        link_count += 1

if "INTEGRATED_DRAFT_PENDING_CONTENT_REVIEW" in s:
    raise ValueError("Old summary status remains.")
if "Status: MODEL_SPECIFICATION_PENDING_IMPLEMENTATION_AND_TESTING." not in g:
    raise ValueError("Power BI pending status was not retained.")

# Preserve every table row, including numerical and classification evidence.
def table_rows(text):
    return [line for line in text.splitlines() if line.startswith("|")]
for document, updated in [(summary, s), (guide, g)]:
    if table_rows(texts[document]) != table_rows(updated):
        raise ValueError(f"Table evidence changed: {document.name}")

for path, raw in originals.items():
    if path.read_bytes() != raw:
        raise RuntimeError(f"Document changed during preparation: {path.name}")

old_outputs = {p: p.read_bytes() if p.exists() else None for p in updates}
try:
    for path, text in updates.items():
        temporary = path.with_name(path.name + ".phase6_35.tmp")
        try:
            temporary.write_bytes(text.encode("utf-8"))
            if temporary.read_text(encoding="utf-8") != text:
                raise RuntimeError(f"Temporary write/read failure: {path.name}")
            temporary.replace(path)
        finally:
            if temporary.exists():
                temporary.unlink()

    for path, text in updates.items():
        if path.read_text(encoding="utf-8") != text:
            raise RuntimeError(f"Output verification failure: {path.name}")

    for path in protected:
        if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[path]:
            raise RuntimeError(f"Protected input changed: {path.name}")
except Exception:
    for path, raw in old_outputs.items():
        if raw is None:
            if path.exists():
                path.unlink()
        else:
            path.write_bytes(raw)
    raise

print(f"UPDATED: {summary}")
print(f"UPDATED: {guide}")
print(f"CHECKPOINT: {log}")
print("SUMMARY STATUS: ANALYST_HANDOVER_CONTENT_REVIEWED")
print("POWER BI STATUS: MODEL_SPECIFICATION_PENDING_IMPLEMENTATION_AND_TESTING")
print("TABLE EVIDENCE: PRESERVED")
print(f"LOCAL LINKS CHECKED: {link_count}")
print(f"PROTECTED FILES CHECKED: {len(protected)}")
print("PROTECTED FILES CHANGED: 0")
print("HANDOVER DOCUMENTS WRITTEN: 2")
print("CHECKPOINT LOGS WRITTEN: 1")
print("WRITE/READ CHECKS: PASSED")
print("ISSUES: 0")
print("REVIEWED HANDOVER DOCUMENT FINALISATION: PASSED")
print("TEAM PACKAGE: PENDING_ASSEMBLY_AND_VALIDATION")
print("GIT COMMIT AND PUSH: NOT_RUN")
print("BOUNDARY: Records the completed analyst content review and preserves table evidence. It does not approve interventions, re-audit all external sources or execute Power BI.")
