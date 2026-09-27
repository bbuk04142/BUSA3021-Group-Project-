from pathlib import Path
from collections import Counter
import csv
import hashlib

# Phase 4, Step 05: verify question handoff and write the phase log.
# Script location: persona3/analysis/NME_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
output_dir = analysis_dir / "outputs"

register_path = output_dir / "phase4_question_evidence_register.csv"
backlog_path = output_dir / "phase4_external_mapping_backlog.csv"
handoff_path = analysis_dir / "NME_Persona3_Internal_Analysis_Handoff.md"
log_path = analysis_dir / "logs" / "04_NME_Internal_Analysis_Phase4_Log.md"

if log_path.exists():
    raise FileExistsError(f"Log already exists: {log_path}")

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

register = read_csv(register_path)
backlog = read_csv(backlog_path)
handoff = handoff_path.read_text(encoding="utf-8")

question_counts = Counter(row["Question"] for row in register)
if question_counts != {"Q1": 3, "Q2": 2, "Q3": 4}:
    raise ValueError(f"Unexpected question counts: {question_counts}")

mapping_counts = Counter(
    (row["Dimension"], row["Mapping_Status"]) for row in backlog
)
expected_mapping = {
    ("Industry", "UNMAPPED"): 19,
    ("Geography", "PENDING_EXTERNAL_CHECK"): 8,
}
if mapping_counts != expected_mapping:
    raise ValueError(f"Unexpected mapping statuses: {mapping_counts}")

required_phrases = (
    "Top 100 turnover only",
    "not a completed crosswalk",
    "Organisation count is not the count of organisations affected",
    "occupation x industry and occupation x geography",
)
for phrase in required_phrases:
    if phrase not in " ".join(handoff.split()):
        raise ValueError(f"Missing handoff safeguard: {phrase}")

log = f"""# NME Internal Analysis - Phase 4 Log

## Purpose

Turn validated NME results into question-specific CME-side evidence
and an explicit backlog for external workforce integration. No
workforce-pressure score or unverified crosswalk was created.

## Scripts run in order

1. `phase4_01_inspect_integration_dimensions.py` - compared the
   industry and state dimensions across five NME outputs.
2. `phase4_02_create_question_evidence_register.py` - documented
   NME contribution, grain, scope, boundary and external requirement
   for each Persona 3 question.
3. `phase4_03_create_mapping_backlog.py` - listed NME industry labels
   and state codes requiring external classification checks.
4. `phase4_04_create_team_handoff.py` - wrote the question-focused
   team guide and safeguards.

## Verified deliverables

- `outputs/{register_path.name}`: {len(register)} entries
  (Q1: {question_counts['Q1']}; Q2: {question_counts['Q2']};
  Q3: {question_counts['Q3']}).
  SHA-256: `{sha256(register_path)}`
- `outputs/{backlog_path.name}`: {len(backlog)} review entries;
  19 industry labels marked UNMAPPED and eight state codes marked
  PENDING_EXTERNAL_CHECK.
  SHA-256: `{sha256(backlog_path)}`
- `{handoff_path.name}`: question-level usage guidance.
  SHA-256: `{sha256(handoff_path)}`

## Decisions

- Keep the five-industry NME overview distinct from the 14-industry
  Top 100 count breakdown.
- Industry names shared between NME tables are diagnostic overlap,
  not an approved mapping to ABS or JSA classifications.
- Broader state totals and industry totals do not create a
  full-population State x Industry CME organisation table.
- The observed 28 State x Industry Top 100 values measure turnover,
  not CME counts or workforce pressure.
- Q2 depends primarily on external occupation, industry and
  shortage-driver evidence.
- For Q3, 'potentially affected' must not be reported as an
  observed affected-organisation count without a supported linkage.

## External integration gate

Before integration, verify industry definitions and mapping evidence,
state definitions, period alignment, occupation x industry and
occupation x geography coverage, join cardinality and unmatched
records. Preserve source scope and unresolved mappings.

## Next phase

Conduct final package-level checks across scripts, outputs, logs and
handoff guidance; then prepare the final team delivery summary.
"""

log_path.parent.mkdir(parents=True, exist_ok=True)
log_path.write_text(log, encoding="utf-8")

print("PHASE 4 CHECKS: PASS")
print(f"QUESTION EVIDENCE ENTRIES: {len(register)}")
print(f"MAPPING REVIEW ENTRIES: {len(backlog)}")
print(f"LOG CREATED: {log_path}")
