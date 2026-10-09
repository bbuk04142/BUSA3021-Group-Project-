from pathlib import Path
from urllib.parse import urlsplit, unquote
from datetime import datetime, timezone
import csv
import hashlib
import json
import re
import zipfile

base = Path(__file__).resolve().parents[1]
repo = base.parents[3]
handover = base / "handover"
summary = handover / "Persona3_Integrated_Analysis_Summary.md"
guide = handover / "Persona3_PowerBI_Data_Guide.md"
checkpoint = base / "logs" / "phase6_integrated_analysis_and_handover_review.md"
finalisation = base / "outputs" / "diagnostics" / "phase6_35_handover_finalisation.txt"
destination = handover / "Persona3_Team_Handover.zip"

for path in [summary, guide, checkpoint, finalisation]:
    if not path.is_file():
        raise FileNotFoundError(path)

if "REVIEWED HANDOVER DOCUMENT FINALISATION: PASSED" not in finalisation.read_text(encoding="utf-8-sig"):
    raise RuntimeError("Required Phase 6-35 pass result is missing.")
if "Status: ANALYST_HANDOVER_CONTENT_REVIEWED." not in summary.read_text(encoding="utf-8-sig"):
    raise RuntimeError("Summary content-review status is missing.")

def local_targets(document):
    text = document.read_text(encoding="utf-8-sig")
    targets = []
    for raw in re.findall(r"\[[^\]\n]+\]\(([^)\n]+)\)", text):
        target = raw.strip()
        if target.startswith("<") and ">" in target:
            target = target[1:target.index(">")]
        else:
            target = re.split(r'\s+["\']', target, maxsplit=1)[0]
        parsed = urlsplit(target)
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue
        resolved = (document.parent / unquote(parsed.path)).resolve()
        if not resolved.is_file():
            raise FileNotFoundError(f"Missing link: {document.name} -> {target}")
        resolved.relative_to(repo)
        targets.append(resolved)
    return targets

# Include direct dependencies of the two primary documents.
primary_links = {
    document: local_targets(document) for document in [summary, guide]
}
files = {summary.resolve(), guide.resolve(), checkpoint.resolve()}
for targets in primary_links.values():
    files.update(targets)

def archive_name(path):
    return path.relative_to(repo).as_posix()

payload = {archive_name(path): path.read_bytes() for path in sorted(files)}
source_hashes = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in files | {finalisation.resolve()}
}

expected_tables = {
    base / "outputs" / "analysis" / "phase6_06_q1_sector_state_comparison.csv":
        (40, ["CME_Sector", "State"]),
    base / "outputs" / "analysis" / "phase6_03_occupation_state_ivi_yoy.csv":
        (312, ["ANZSCO_v13_Unit_Group", "State"]),
    base / "outputs" / "analysis" / "phase6_15_q2_national_evidence_comparison.csv":
        (39, ["ANZSCO_v13_Unit_Group"]),
    base / "outputs" / "analysis" / "phase6_20_q3_recommendation_actions.csv":
        (5, ["Recommendation_ID"]),
    base / "outputs" / "analysis" / "phase6_05_q1_detail_with_ivi_yoy.csv":
        (480, ["CME_Sector", "ANZSCO_v13_Unit_Group", "State"]),
    base.parent / "final_delivery" / "Persona3_WCM_Organisation_Context.csv":
        (13, ["Analysis_Record_ID"]),
    handover / "powerbi_data" / "Dim_Sector.csv":
        (5, ["CME_Sector"]),
    handover / "powerbi_data" / "Dim_State.csv":
        (8, ["State"]),
    handover / "powerbi_data" / "Bridge_Sector_Occupation.csv":
        (60, ["CME_Sector", "ANZSCO_v13_Unit_Group"]),
    handover / "powerbi_data" / "Bridge_Action_Occupation.csv":
        (18, ["Recommendation_ID", "ANZSCO_v13_Unit_Group"]),
}

for path, (expected_rows, keys) in expected_tables.items():
    if archive_name(path) not in payload:
        raise RuntimeError(f"Required table absent from package: {path.name}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not set(keys).issubset(reader.fieldnames or []):
            raise ValueError(f"Missing key fields: {path.name}")
        rows = list(reader)
    actual_keys = [tuple(row[k] for k in keys) for row in rows]
    if len(rows) != expected_rows or len(actual_keys) != len(set(actual_keys)):
        raise ValueError(f"Row count or unique-key failure: {path.name}")
    print(f"PACKAGED TABLE: {path.name} | rows={len(rows)} | unique keys=PASSED")

summary_link = archive_name(summary)
guide_link = archive_name(guide)
checkpoint_link = archive_name(checkpoint)

start_here = f"""# Persona 3 team handover

## Read these first

1. [Integrated analytical answer]({summary_link})
   - Q1, Q2 and Q3 answers, rationale, comparison tables, proposed actions,
     decision gates, methods and interpretation limits.
2. [Power BI data guide]({guide_link})
   - Exact source tables, row counts, keys, relationships, aggregation rules,
     page specifications, a filter-measure example and expected tests.

## Use this package

Extract the entire ZIP and preserve its folder structure.
Open the two documents above through this file.
Their direct local Markdown links resolve to files included in this package.
Use the CSVs identified by the Power BI guide; do not import checkpoint logs
or claim-review documents as dashboard data.

The package includes six documented analytical/context data tables and four
dimension/bridge tables. Sector detail and WCM context are optional as explained
in the guide. These are separate tables with different row units.

For Power Query, configure the repository-root parameter to the extracted
package folder. This folder contains the retained persona3 directory structure.
Test imports and refresh after configuring paths.

## Delivery status

- Integrated analytical document: analyst content review completed.
- Dimension and bridge CSV preparation: completed.
- Power BI model, numeric measures, visual interactions and refresh tests: pending.
- Proposed partnerships: conditional analyst recommendations.
- Costs, commitments, numeric outcome targets and intervention effects: unestablished.

## Supporting records

[Integrated checkpoint]({checkpoint_link})

The source answer drafts and historical Q1–Q2–Q3 checkpoint records directly
linked by the primary documents are included for optional reference.
Some supplementary records may refer to earlier repository files, raw sources
or scripts beyond this focused package. This ZIP is not the complete audit
archive or the full project repository.

For full reproducibility and earlier preparation history, use the project
repository. For report citations, follow original source provenance retained
in the CSVs and supporting documentation.

## Integrity

PACKAGE_MANIFEST.json records packaged source paths, byte sizes and SHA-256
hashes. Package construction also checks source equality, table row counts,
unique keys and direct links from the two primary documents.
"""
payload["START_HERE.md"] = start_here.encode("utf-8")

manifest = {
    "package": destination.name,
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "summary_status": "ANALYST_HANDOVER_CONTENT_REVIEWED",
    "powerbi_execution": "PENDING",
    "scope": "Primary handover documents, their direct local dependencies, and integrated checkpoint.",
    "full_repository_archive": False,
    "files": [
        {
            "path": name,
            "bytes": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
        for name, raw in sorted(payload.items())
    ],
}
payload["PACKAGE_MANIFEST.json"] = json.dumps(
    manifest, ensure_ascii=False, indent=2
).encode("utf-8")

temporary = destination.with_name(destination.name + ".tmp")
try:
    with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, raw in sorted(payload.items()):
            archive.writestr(name, raw)

    with zipfile.ZipFile(temporary, "r") as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or set(names) != set(payload):
            raise RuntimeError("ZIP inventory mismatch.")
        if archive.testzip() is not None:
            raise RuntimeError("ZIP CRC check failed.")
        for name, raw in payload.items():
            if archive.read(name) != raw:
                raise RuntimeError(f"ZIP byte mismatch: {name}")
        for document, targets in primary_links.items():
            for path in targets:
                if archive_name(path) not in names:
                    raise RuntimeError(f"Missing primary document dependency: {path.name}")

    for path, digest in source_hashes.items():
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise RuntimeError(f"Source changed during packaging: {path.name}")

    temporary.replace(destination)
finally:
    if temporary.exists():
        temporary.unlink()

print(f"\nOUTPUT: {destination}")
print(f"PACKAGED SOURCE FILES: {len(files)}")
print(f"DATA TABLES CHECKED: {len(expected_tables)}")
print(f"PRIMARY DOCUMENT LOCAL LINKS CHECKED: {sum(map(len, primary_links.values()))}")
print(f"TOTAL ZIP ENTRIES: {len(payload)}")
print("ENTRY DOCUMENT: START_HERE.md")
print("MANIFEST: PACKAGE_MANIFEST.json")
print("SOURCE FILES CHANGED: 0")
print("ZIP INVENTORY CHECK: PASSED")
print("ZIP CRC CHECK: PASSED")
print("ZIP BYTE COMPARISON: PASSED")
print("PRIMARY DOCUMENT LINK COVERAGE: PASSED")
print("ISSUES: 0")
print("TEAM HANDOVER PACKAGE PREPARATION: PASSED")
print("POWER BI EXECUTION: PENDING")
print("GIT COMMIT AND PUSH: NOT_RUN")
print("BOUNDARY: This is a focused team handover package. It checks packaged bytes, required table keys/counts and direct primary-document links. It is not the full raw-data/code audit archive and does not test Power BI execution.")
