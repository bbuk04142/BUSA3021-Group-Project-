from pathlib import Path

# Phase 5, Step 03: create the final package entry point.
# Script location: persona3/analysis/NME_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
readme_path = analysis_dir / "README.md"

if readme_path.exists():
    raise FileExistsError(f"README already exists: {readme_path}")

required_files = [
    "NME_Persona3_Internal_Analysis_Handoff.md",
    "outputs/phase2_industry_cme_context.csv",
    "outputs/phase2_state_cme_context.csv",
    "outputs/phase3_top100_industry_counts.csv",
    "outputs/phase3_top100_state_counts.csv",
    "outputs/phase3_top100_state_industry_turnover.csv",
    "outputs/phase4_question_evidence_register.csv",
    "outputs/phase4_external_mapping_backlog.csv",
]

for relative in required_files:
    if not (analysis_dir / relative).is_file():
        raise FileNotFoundError(f"Missing package file: {relative}")

readme = """# Persona 3 - NME Internal Analysis

## Where to start

1. Read `NME_Persona3_Internal_Analysis_Handoff.md` for the
   question-by-question explanation and interpretation boundaries.
2. Open `outputs/phase4_question_evidence_register.csv` to see which
   NME output contributes to Q1, Q2 or Q3.
3. Use the relevant result CSV listed below. Keep its `Scope`,
   `Period` and source-reference columns with any chart or analysis.
4. If working with JSA, ABS or other external workforce data, review
   `outputs/phase4_external_mapping_backlog.csv` before joining.

## Result files

| File | Content | Scope |
| --- | --- | --- |
| `outputs/phase2_industry_cme_context.csv` | Organisation count, turnover, assets and direct employment for five reported industries | NME industry overview |
| `outputs/phase2_state_cme_context.csv` | The same four measures for eight states/territories | NME state overview |
| `outputs/phase3_top100_industry_counts.csv` | Organisation counts across 14 detailed industries | Top 100 |
| `outputs/phase3_top100_state_counts.csv` | Organisation counts across eight states/territories | Top 100 |
| `outputs/phase3_top100_state_industry_turnover.csv` | Turnover for 28 observed State x Industry pairs | Top 100 only |

The two Phase 4 CSVs are decision and integration guides rather than
additional measurements.

## What the package can support

- **Q1:** CME industry and state scale and economic context. External
  occupation shortage and projected-demand data are still required.
- **Q2:** NME industry context for later classification mapping.
  Occupation risk and training, suitability and retention drivers
  require external workforce evidence.
- **Q3:** CME distribution and economic context for later
  prioritisation. NME does not measure the number of organisations
  actually affected by a shortage.

There is no full-population State x Industry CME organisation-count
table in this package. The 28 State x Industry rows are Top 100
turnover only. Unobserved combinations are not zero.

## Audit trail

- `logs/`: phase-by-phase process logs, checks and interpretation
  decisions.
- `scripts/`: the Python scripts used to inspect, reconcile and
  create the deliverables.
- The validated NME Master and its seven structured source CSVs
  remain in `persona3/NME/analysis_package/`.

The industry mapping backlog contains unverified labels. Validate
classification definitions, geography, reference periods and join
cardinality before combining this package with external data.
"""

readme_path.write_text(readme, encoding="utf-8")
print(f"PACKAGE README CREATED: {readme_path}")
print(f"REQUIRED TEAM-FACING FILES VERIFIED: {len(required_files)}")
