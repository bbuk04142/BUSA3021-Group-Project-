# Q1 — Evidence-based answer draft

Status: DRAFT_PENDING_FINAL_REVIEW.
Question: Which Australian CME sectors and states show workforce pressure?

## Proposed answer

Within the selected broad-industry occupation lists, agribusiness and wholesale
share a confirmed national-shortage occupation: Truck Drivers.
This makes their shared transport workforce a reasonable starting point for
BCCM employer investigation. It does not establish actual CME vacancies
or prove that these sectors have the greatest overall workforce pressure.

The current evidence cannot establish a defensible combined sector-state
CME workforce-pressure ranking. National sector scale, all-sector state scale,
Top 100 turnover, occupation shortage ratings and online advertisements
describe different populations and measures.

## Truck Drivers: state advertisement context

The 2025 official national rating is S.
State advertisement comparisons are a separate measure for August 2025
and August 2026, using three-month moving averages.
These figures cover the wider labour market, not just CME employers.

| State | August 2025 baseline | August 2026 latest | Absolute change | YoY change |
|---|---:|---:|---:|---:|
| NSW | 622.33 | 712.67 | +90.33 | +14.52% |
| VIC | 380.33 | 382.33 | +2.00 | +0.53% |
| QLD | 886.00 | 931.33 | +45.33 | +5.12% |
| SA | 214.00 | 223.33 | +9.33 | +4.36% |
| WA | 455.67 | 554.33 | +98.67 | +21.65% |
| TAS | 47.67 | 44.33 | -3.33 | -6.99% |
| NT | 50.67 | 44.33 | -6.33 | -12.50% |
| ACT | 30.33 | 41.00 | +10.67 | +35.16% |

Advertisements increased in 6 jurisdictions and decreased in
2. The variation supports state-specific investigation.
It does not identify the jurisdiction with the greatest shortage severity.
Changes in advertisements do not establish changes in shortage status.

## Other sector evidence and limitations

- Agribusiness includes Plant Operators with national rating R: regional shortage.
  Keep this distinct from national S.
- Technical Sales Representatives has mixed mapped ratings and remains on hold.
- Motoring's five national-S linked occupations come from a composite of two broad
  industry lists. The combined count is not a measured Motoring CME shortage rate.
- Financial Services and Health Insurance use the same selected financial-industry
  occupation list. Its ten NS ratings do not rule out local CME recruitment problems.
- The analysis covers five selected CME sectors and selected occupation lists,
  not all CME sectors or every occupation employed in them.

## Why advertisement levels must accompany percentages

- Agricultural, Forestry and Horticultural Plant Operators in NT: 0.33 to 1.67; absolute change +1.33; year-on-year change +400.01%.
- Hairdressers in NT: 3.33 to 6.67; absolute change +3.33; year-on-year change +100.00%.

These large percentage changes arise from small baseline advertisement levels.
They should not be used as headline evidence of the greatest workforce pressure.
Fractional levels are expected because these are three-month moving averages.

## Proposed BCCM follow-up, subject to Q2 and Q3 analysis

Investigate Truck Driver demand with agribusiness and wholesale CME employers.
Collect employer occupation demand, operating locations, vacancy duration,
recruitment difficulties and turnover before selecting an intervention.
Do not assume training, recruitment or retention is the cause from IVI change.
Regional investigation for Plant Operators should preserve its R classification.

## What the evidence does not establish

- Actual affected CME organisation counts by sector, occupation and state.
- CME-specific vacancy or shortage rates.
- A continuous state shortage-severity ranking.
- Intervention costs, feasibility or expected impact.
- That a fall in advertisements means a shortage has been resolved.

## Power BI presentation requirements

Use the 40-row sector-state comparison for separately labelled CME scale context.
Use occupation-state detail for advertisement levels and changes.
Offer sector, occupation and state filters; keep national and state scopes visible.
Show classification holds and missing evidence explicitly.
Do not add repeated national totals across states or state totals across sectors.
Do not sum repeated occupation-state advertisements across linked sectors.
Show baseline and latest levels alongside percentage change.

## Evidence trail

- `phase6_06_q1_sector_state_comparison.csv`
- `phase6_05_q1_detail_with_ivi_yoy.csv`
- `phase6_09_ivi_change_level_review.csv`
- Delivery Source Index and Data Dictionary in `../final_delivery/`
- IVI calculations independently checked in Phase 6-04.
- Sector-state descriptive counts independently checked in Phase 6-07.
- Phase 6-09 checked source fidelity after correcting its pandas index lookup
  to retain key columns with `set_index(keys, drop=False)`.

Tables display rounded figures; calculation CSVs retain their stored precision.
This draft does not complete Q2, Q3 or dashboard implementation.
