import hashlib
from pathlib import Path

import pandas as pd

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
comparison_path = (
    analysis / "outputs/analysis/phase6_06_q1_sector_state_comparison.csv"
)
yoy_path = (
    analysis / "outputs/analysis/phase6_03_occupation_state_ivi_yoy.csv"
)
output = analysis / "outputs/analysis/phase6_08_q1_findings_and_visual_plan.md"

paths = [comparison_path, yoy_path]
before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in paths
}

def read_csv(path):
    return pd.read_csv(
        path, encoding="utf-8-sig", dtype=str, keep_default_na=False
    )

comparison = read_csv(comparison_path)
yoy = read_csv(yoy_path)

if len(comparison) != 40 or len(yoy) != 312:
    raise ValueError("Unexpected input dimensions")
if yoy.duplicated(["ANZSCO_v13_Unit_Group", "State"]).any():
    raise ValueError("Duplicate occupation-state keys")

selected_statuses = {
    "OFFICIAL_SHORTAGE_S",
    "REGIONAL_SHORTAGE_R",
    "MIXED_MAPPED_RATINGS_HOLD",
}
selected = yoy.loc[
    yoy["Shortage_Interpretation_Status"].isin(selected_statuses)
].copy()

growth_column = "IVI_YoY_Growth_Fraction_2025_08_to_2026_08"
latest_column = "IVI_3Month_Average_2026_08"

occupation_lines = []
for code, group in selected.groupby("ANZSCO_v13_Unit_Group", sort=True):
    constant_fields = [
        "Occupation_v13", "Shortage_Interpretation_Status",
        "Official_OSL_National_Ratings_By_2022_Code",
    ]
    for field in constant_fields:
        if group[field].nunique() != 1:
            raise ValueError(f"Inconsistent occupation context: {code} | {field}")
    if len(group) != 8 or group["State"].nunique() != 8:
        raise ValueError(f"Incomplete state coverage: {code}")

    rates = pd.to_numeric(
        group[growth_column].replace("", float("nan")), errors="raise"
    )
    levels = pd.to_numeric(
        group[latest_column].replace("", float("nan")), errors="raise"
    )
    available_rates = rates.dropna()

    if available_rates.empty:
        rate_range = "Not available"
    else:
        rate_range = (
            f"{available_rates.min():.2%} to "
            f"{available_rates.max():.2%}"
        )

    label = group["Shortage_Interpretation_Status"].iloc[0]
    title = group["Occupation_v13"].iloc[0]
    occupation_lines.append(
        f"| {code} | {title} | {label} | "
        f"{len(available_rates)}/8 | "
        f"{int(available_rates.gt(0).sum())} | "
        f"{int(available_rates.lt(0).sum())} | "
        f"{int(available_rates.eq(0).sum())} | {rate_range} |"
    )

    print(
        f"{code} | {title} | {label} "
        f"| calculable_states={len(available_rates)} "
        f"| increasing={int(available_rates.gt(0).sum())} "
        f"| decreasing={int(available_rates.lt(0).sum())} "
        f"| unchanged={int(available_rates.eq(0).sum())} "
        f"| YoY_range={rate_range}"
    )

sector_lines = []
for sector, group in comparison.groupby("CME_Sector", sort=True):
    national_fields = [
        "Selected_Linked_Occupation_Count",
        "Linked_Occupations_National_S_Count",
        "Linked_Occupations_National_R_Count",
        "Linked_Occupations_Mixed_Ratings_Hold_Count",
        "Q1_Comparison_Use_Status",
    ]
    if any(group[field].nunique() != 1 for field in national_fields):
        raise ValueError(f"Inconsistent national context: {sector}")
    row = group.iloc[0]
    sector_lines.append(
        f"| {sector} | {row['Selected_Linked_Occupation_Count']} | "
        f"{row['Linked_Occupations_National_S_Count']} | "
        f"{row['Linked_Occupations_National_R_Count']} | "
        f"{row['Linked_Occupations_Mixed_Ratings_Hold_Count']} | "
        f"{row['Q1_Comparison_Use_Status']} |"
    )

if (
    comparison["Sector_State_CME_Organisation_Count"]
    .str.strip().ne("").any()
):
    raise ValueError("Unexpected populated sector-state organisation counts")

document = """# Q1 — Findings draft and visual plan

Status: DRAFT_FOR_INTERPRETATION_REVIEW.
This is an analysis planning document, not a final sector/state ranking.

## Evidence inputs

- `phase6_06_q1_sector_state_comparison.csv`: 40 sector-state context rows.
- `phase6_03_occupation_state_ivi_yoy.csv`: 312 unique occupation-state rows.
- Official national OSL interpretation is retained separately from team state flags.
- IVI compares August 2025 and August 2026 three-month moving averages.
- NME economic context refers to FY2024-25.

## Selected broad-industry occupation evidence

These counts describe selected occupation lists linked to broad industries.
They do not count CME employees or measure CME shortage rates.
National rating composition repeats across states and must not be added across them.

| CME sector | Selected linked occupations | National S | National R | Mixed hold | Use status |
|---|---:|---:|---:|---:|---|
""" + "\n".join(sector_lines) + """

## Occupation-state advertisement change

Selection includes every occupation with official S, regional R or mixed mapped ratings.
It is not a ranking or a selection based on large growth rates.
Increasing/decreasing counts refer only to states with a calculable IVI growth fraction.
The range describes state variation in advertisements, not shortage severity.

| Code | Occupation | National interpretation | Calculable states | Increasing | Decreasing | Unchanged | State YoY range |
|---|---|---|---:|---:|---:|---:|---|
""" + "\n".join(occupation_lines) + """

## Findings supported so far

- Truck Drivers is the confirmed national-S occupation appearing in both the selected
  agribusiness and wholesale industry lists. This supports investigation of a shared
  workforce issue; it does not establish actual CME employer demand.
- Agricultural, Forestry and Horticultural Plant Operators has national rating R.
  It must be described as regional shortage, separately from national S.
- Technical Sales Representatives has mixed mapped ratings. Its combined shortage
  interpretation remains on hold.
- Motoring combines Financial and Insurance Services with Other Services.
  The five national-S occupations in the combined list do not establish a Motoring
  CME shortage rate. Sector aggregate use remains on hold.
- Financial Services and Health Insurance share the same selected broad-industry list.
  Ten NS occupations in that list do not establish absence of local CME recruitment issues.
- IVI state variation adds current advertisement context. It cannot by itself identify
  the state with the most severe CME workforce shortage.

## Unanswered part of Q1

An exact combined sector-state workforce-pressure ranking is not established.
Sector-state CME organisation counts and CME occupation demand are unavailable.
Top 100 turnover is economic context for reported organisations only.
Missing Top 100 entries are not observed zero values.

## Proposed Power BI Q1 page

1. Sector and state filters.
2. CME context panel:
   national sector scale, all-sector state scale and reported Top 100 turnover,
   clearly labelled with their different scopes and reporting coverage.
3. Selected linked-occupation table:
   occupation, national S/R/NS or review status, sector-link limitation,
   state advertisement baseline, latest level and year-on-year change.
4. State comparison chart for one selected occupation:
   advertisement levels and a separately displayed year-on-year growth fraction.
   Show levels alongside growth; preserve blank growth for zero baselines.
5. Visible interpretation note:
   whole-economy advertisements and broad-industry links, not measured CME demand.

Do not create a combined pressure score, Motoring shortage-rate card,
or a sum of advertisement values across repeated sector links.
Do not colour missing evidence as no shortage.
WCM examples may support separate context, not the workforce-pressure calculation.

## Next review

Review the recorded occupation-state patterns and decide which specific comparisons
best answer Q1 within these boundaries. Final narrative and visual choices remain pending.
"""

for path in paths:
    if hashlib.sha256(path.read_bytes()).hexdigest() != before[path]:
        raise ValueError(f"Input changed: {path.name}")

output.write_text(document, encoding="utf-8")
if output.read_text(encoding="utf-8") != document:
    raise ValueError("Document write/read mismatch")

print(f"\nOUTPUT: {output}")
print(f"SECTORS SUMMARISED: {len(sector_lines)}")
print(f"S/R/MIXED OCCUPATIONS REVIEWED: {len(occupation_lines)}")
print(f"OCCUPATION-STATE ROWS REVIEWED: {len(selected)}")
print("INPUT FILES CHANGED: 0")
print("DOCUMENT WRITE/READ CHECK: PASSED")
print("STATUS: DRAFT_FOR_INTERPRETATION_REVIEW")
print("BOUNDARY: Final Q1 answer and dashboard implementation remain pending.")
