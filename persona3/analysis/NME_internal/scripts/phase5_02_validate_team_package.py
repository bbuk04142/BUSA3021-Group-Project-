from collections import Counter
from pathlib import Path
import csv
import re

# Phase 5, Step 02: validate team-facing references and mapping backlog.
# Script location: persona3/analysis/NME_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
output_dir = analysis_dir / "outputs"
handoff_path = analysis_dir / "NME_Persona3_Internal_Analysis_Handoff.md"

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

register = read_csv(output_dir / "phase4_question_evidence_register.csv")
backlog = read_csv(output_dir / "phase4_external_mapping_backlog.csv")

if len(register) != 9 or len(backlog) != 27:
    raise ValueError("Unexpected register or backlog size")

question_counts = Counter(row["Question"] for row in register)
if question_counts != {"Q1": 3, "Q2": 2, "Q3": 4}:
    raise ValueError(f"Unexpected question coverage: {question_counts}")

source_cache = {}
for row in register:
    filename = row["NME_Output"]
    path = output_dir / filename
    if not path.is_file():
        raise ValueError(f"Missing evidence output: {filename}")
    if filename not in source_cache:
        source_cache[filename] = read_csv(path)

    expected_grain = row["Grain"]
    if expected_grain == "State x Industry":
        required = {"State", "Industry"}
    elif expected_grain in {"State", "Industry"}:
        required = {expected_grain}
    else:
        raise ValueError(f"Unknown grain: {expected_grain}")

    if not required <= set(source_cache[filename][0]):
        raise ValueError(f"Grain/columns mismatch: {filename}")

for row in backlog:
    filename = row["NME_Source_Output"]
    path = output_dir / filename
    if not path.is_file():
        raise ValueError(f"Missing backlog source: {filename}")
    if filename not in source_cache:
        source_cache[filename] = read_csv(path)

    dimension = row["Dimension"]
    column = "Industry" if dimension == "Industry" else "State"
    if dimension not in {"Industry", "Geography"}:
        raise ValueError(f"Unknown dimension: {dimension}")
    if row["NME_Label"] not in {
        source[column] for source in source_cache[filename]
    }:
        raise ValueError(
            f"Backlog label absent from source: {row['NME_Label']}"
        )
    if row["Target_Workforce_Classification"].strip():
        raise ValueError("Unreviewed target classification populated")
    if row["Proposed_External_Label_or_Code"].strip():
        raise ValueError("Unreviewed external code populated")
    if row["Evidence_or_Rule"].strip():
        raise ValueError("Unreviewed mapping rule populated")

statuses = Counter(
    (row["Dimension"], row["Mapping_Status"]) for row in backlog
)
if statuses != {
    ("Industry", "UNMAPPED"): 19,
    ("Geography", "PENDING_EXTERNAL_CHECK"): 8,
}:
    raise ValueError(f"Unexpected mapping status: {statuses}")

handoff = handoff_path.read_text(encoding="utf-8")
referenced_outputs = set(
    re.findall(r"outputs/([A-Za-z0-9_]+\.csv)", handoff)
)
for filename in referenced_outputs:
    if not (output_dir / filename).is_file():
        raise ValueError(f"Broken handoff output reference: {filename}")

required_outputs = {
    "phase2_industry_cme_context.csv",
    "phase2_state_cme_context.csv",
    "phase3_top100_industry_counts.csv",
    "phase3_top100_state_counts.csv",
    "phase3_top100_state_industry_turnover.csv",
    "phase4_question_evidence_register.csv",
    "phase4_external_mapping_backlog.csv",
}
if referenced_outputs != required_outputs:
    raise ValueError(
        f"Handoff references differ: {referenced_outputs ^ required_outputs}"
    )

for phase in range(1, 5):
    log_path = (
        analysis_dir / "logs"
        / f"{phase:02d}_NME_Internal_Analysis_Phase{phase}_Log.md"
    )
    if not log_path.is_file():
        raise ValueError(f"Missing phase log: {log_path}")

print("TEAM PACKAGE CHECK: PASS")
print(f"QUESTION EVIDENCE ENTRIES: {len(register)}")
print(f"MAPPING BACKLOG ENTRIES: {len(backlog)}")
print(f"HANDOFF OUTPUT REFERENCES: {len(referenced_outputs)}")
print("PRIOR PHASE LOGS: 4")
print("No external industry mapping was asserted.")
