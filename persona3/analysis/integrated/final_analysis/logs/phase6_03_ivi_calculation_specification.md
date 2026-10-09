# Phase 6-03 — IVI year-on-year calculation specification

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
