import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

repo = Path(__file__).resolve().parents[5]
phase6 = repo / "persona3/analysis/integrated/final_analysis"
source = (
    repo / "persona3/analysis/integrated/final_delivery"
    / "Persona3_Q2_Occupation_State_Evidence.csv"
)
output = phase6 / "outputs/analysis/phase6_03_occupation_state_ivi_yoy.csv"
spec_path = phase6 / "logs/phase6_03_ivi_calculation_specification.md"

source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
df = pd.read_csv(
    source, encoding="utf-8-sig", dtype=str, keep_default_na=False
)
original_columns = list(df.columns)

keys = ["ANZSCO_v13_Unit_Group", "State"]
baseline_column = "IVI_3Month_Average_2025_08"
latest_column = "IVI_3Month_Average_2026_08"

required = keys + [
    "Occupation_v13", "IVI_Match_Status",
    baseline_column, latest_column
]
missing = sorted(set(required) - set(df.columns))
if missing:
    raise ValueError(f"Required columns missing: {missing}")

if len(df) != 312 or df.duplicated(keys).any():
    raise ValueError("Unexpected input row count or duplicate keys")
if df[keys].apply(lambda column: column.str.strip().eq("")).any().any():
    raise ValueError("Blank input key")

matched = df["IVI_Match_Status"].eq("MATCHED")
unavailable = df["IVI_Match_Status"].eq("NO_IVI_CODE")
if not (matched | unavailable).all():
    raise ValueError("Unexpected IVI match status")

def numeric_values(column):
    values = pd.to_numeric(
        df[column].replace("", np.nan), errors="raise"
    )
    if values[matched].isna().any():
        raise ValueError(f"Matched row has missing value: {column}")
    if values[unavailable].notna().any():
        raise ValueError(f"Unavailable row has populated value: {column}")
    if not np.isfinite(values[matched]).all():
        raise ValueError(f"Non-finite value: {column}")
    if values[matched].lt(0).any():
        raise ValueError(f"Negative IVI value: {column}")
    return values

baseline = numeric_values(baseline_column)
latest = numeric_values(latest_column)

positive_baseline = matched & baseline.gt(0)
zero_baseline = matched & baseline.eq(0)

absolute_change = latest - baseline
growth_fraction = pd.Series(np.nan, index=df.index, dtype=float)
growth_fraction.loc[positive_baseline] = (
    absolute_change.loc[positive_baseline]
    / baseline.loc[positive_baseline]
)

status = pd.Series("NO_IVI_CODE", index=df.index, dtype=str)
status.loc[positive_baseline] = "CALCULATED"
status.loc[zero_baseline] = "ZERO_BASELINE_NO_PERCENT_CHANGE"

result = df.copy()
result["IVI_YoY_Absolute_Change_2025_08_to_2026_08"] = absolute_change
result["IVI_YoY_Growth_Fraction_2025_08_to_2026_08"] = growth_fraction
result["IVI_YoY_Calculation_Status"] = status
result["IVI_YoY_Use_Note"] = (
    "Change in whole-economy online-advertisement three-month moving averages; "
    "not seasonally adjusted; not CME vacancy growth or shortage severity."
)

# Check the calculation identity without rounding the stored results.
if not np.allclose(
    baseline[positive_baseline]
    * (1 + growth_fraction[positive_baseline]),
    latest[positive_baseline],
    rtol=1e-12, atol=1e-8
):
    raise ValueError("Year-on-year calculation identity failed")
if growth_fraction[~positive_baseline].notna().any():
    raise ValueError("Percentage change calculated for an invalid baseline")

result.to_csv(output, index=False, encoding="utf-8-sig", na_rep="")

reloaded = pd.read_csv(
    output, encoding="utf-8-sig", dtype=str, keep_default_na=False
)
if not reloaded[original_columns].equals(df):
    raise ValueError("Original source fields changed in output")
if not reloaded["IVI_YoY_Calculation_Status"].equals(status):
    raise ValueError("Calculation statuses changed on reload")

for column in [
    "IVI_YoY_Absolute_Change_2025_08_to_2026_08",
    "IVI_YoY_Growth_Fraction_2025_08_to_2026_08",
]:
    restored = pd.to_numeric(
        reloaded[column].replace("", np.nan), errors="raise"
    )
    if not np.allclose(
        restored, result[column], rtol=1e-12,
        atol=1e-8, equal_nan=True
    ):
        raise ValueError(f"Numeric write/read mismatch: {column}")

if hashlib.sha256(source.read_bytes()).hexdigest() != source_hash:
    raise ValueError("Source file changed")

specification = """# Phase 6-03 — IVI year-on-year calculation specification

## Input and grain

Input: `Persona3_Q2_Occupation_State_Evidence.csv`.
One ANZSCO v1.3 occupation code and state/territory per row.
The 312 rows represent 39 selected occupations across eight jurisdictions.
National Australia rows are not included.

## Calculations

Baseline: August 2025 IVI three-month moving average.
Comparison: August 2026 IVI three-month moving average.
Absolute change = comparison minus baseline.
Growth fraction = absolute change divided by baseline, only when baseline > 0.
A fraction of 0.10 represents 10%; use percentage formatting in Power BI.
Stored results are not rounded.

## Missing values and zero baselines

NO_IVI_CODE: both changes remain blank.
ZERO_BASELINE_NO_PERCENT_CHANGE: absolute change is retained; growth fraction is blank.
A zero-to-zero comparison also has no calculated growth fraction.
Missing values are not replaced with zero.

## Interpretation and aggregation

IVI measures whole-economy online advertisements, not CME-specific vacancies.
The four-digit series uses three-month moving averages and is not seasonally adjusted.
Year-on-year change is descriptive and does not establish shortage severity,
the cause of shortages, or the effect of a workforce intervention.
Large percentage changes from small baselines require the underlying levels to be shown.
Growth fractions must not be summed or simply averaged to produce an aggregate rate.
Occupation-state values repeated across linked CME sectors must not be added across sectors.
Classification and sector-link limitations remain applicable.

## Output and checks

Output: `outputs/analysis/phase6_03_occupation_state_ivi_yoy.csv`.
All input columns are retained, with four calculated or explanatory columns added.
Checks cover keys, numeric validity, missing-value handling, the calculation identity,
CSV write/read fidelity and source-file preservation.
Final question-level interpretation remains pending.
"""
spec_path.write_text(specification, encoding="utf-8")

print(f"OUTPUT: {output}")
print(f"SPECIFICATION: {spec_path}")
print(f"ROWS: {len(result)}")
print(f"UNIQUE OCCUPATION-STATE KEYS: {len(result.drop_duplicates(keys))}")
print(f"ORIGINAL COLUMNS RETAINED: {len(original_columns)}")
print("ADDED COLUMNS: 4")
print(f"CALCULATION STATUS: {status.value_counts().to_dict()}")
print(f"SOURCE SHA256: {source_hash}")

print("\nTRUCK DRIVER EXAMPLES")
for state in ["NSW", "QLD", "WA"]:
    index = df.index[
        df["ANZSCO_v13_Unit_Group"].eq("7331")
        & df["State"].eq(state)
    ]
    if len(index) != 1:
        raise ValueError(f"Missing or duplicate example: {state}")
    i = index[0]
    print(
        f"  {state} | baseline={baseline[i]:.5f} "
        f"| latest={latest[i]:.5f} "
        f"| YoY={growth_fraction[i]:.2%}"
    )

print("\nSOURCE FILES CHANGED: 0")
print("CALCULATION AND WRITE/READ CHECKS: PASSED")
print("BOUNDARY: Descriptive IVI change, not a CME workforce-pressure ranking.")
