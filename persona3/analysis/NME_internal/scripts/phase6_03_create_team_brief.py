from decimal import Decimal
from pathlib import Path
import csv

# Phase 6, Step 03: create one concise team brief from the final Master.
# Script location: persona3/analysis/NME_internal/scripts/
analysis_dir = Path(__file__).resolve().parents[1]
delivery_dir = analysis_dir / "final_delivery"
master_path = delivery_dir / "NME_Persona3_Analysis_Master.csv"
brief_path = delivery_dir / "NME_Persona3_Team_Brief.md"

if brief_path.exists():
    raise FileExistsError(f"Team Brief already exists: {brief_path}")

with master_path.open("r", encoding="utf-8-sig", newline="") as file:
    rows = list(csv.DictReader(file))

if len(rows) != 102 or len({row["Record_ID"] for row in rows}) != 102:
    raise ValueError("Final Master must contain 102 unique observations")

def ranking(metric, level, scope):
    selected = [
        row for row in rows
        if row["Metric"] == metric
        and row["Record_Level"] == level
        and row["Scope"] == scope
        and row["Period"] == "FY2024-25"
    ]
    expected = 5 if level == "Industry" else 8
    if len(selected) != expected:
        raise ValueError(
            f"Unexpected rows for {metric}/{level}/{scope}: "
            f"{len(selected)}"
        )
    key = "Industry" if level == "Industry" else "State"
    return sorted(
        selected,
        key=lambda row: (-Decimal(row["Value"]), row[key])
    )

industry_count = ranking(
    "Total_CME_Organisations", "Industry", "NME industry overview"
)
industry_turnover = ranking(
    "Combined_Turnover_AUD", "Industry", "NME industry overview"
)
industry_assets = ranking(
    "Combined_Assets_AUD", "Industry", "NME industry overview"
)
industry_employment = ranking(
    "Direct_Employment", "Industry", "NME industry overview"
)

state_count = ranking(
    "Total_CME_Organisations", "State", "NME state overview"
)
state_turnover = ranking(
    "Combined_Turnover_AUD", "State", "NME state overview"
)

pairs = [
    row for row in rows
    if row["Metric"] == "Top100_State_Industry_Turnover_AUD"
    and row["Record_Level"] == "State x Industry"
    and row["Scope"] == "Top 100"
]
if len(pairs) != 28:
    raise ValueError("Expected 28 observed Top 100 State x Industry pairs")

top_pair = max(pairs, key=lambda row: Decimal(row["Value"]))

def fmt(row):
    return f"{Decimal(row['Value']):,.0f}"

brief = f"""# Persona 3 — NME findings and external data brief

**Read time: about 3 minutes.** Data file:
`NME_Persona3_Analysis_Master.csv` (102 observations).
All observations in this delivery have period `FY2024-25`.
Filter by `Metric`, `Record_Level`, `Scope` and `Period` before use.

## What NME contributes

NME shows Australian CME presence, industry and state distribution,
economic scale and direct employment context. **It does not measure
occupation shortages, projected workforce demand or shortage drivers.**

## Q1 — Which CME sectors and states face combined workforce pressure?

**What NME shows:** Among the five industries reported in the NME
industry overview, {industry_count[0]['Industry']} has the highest CME
organisation count ({fmt(industry_count[0])}; Master
`{industry_count[0]['Record_ID']}`). {industry_turnover[0]['Industry']}
has the highest combined turnover (AUD {fmt(industry_turnover[0])};
`{industry_turnover[0]['Record_ID']}`), assets
(AUD {fmt(industry_assets[0])}; `{industry_assets[0]['Record_ID']}`)
and direct employment ({fmt(industry_employment[0])} persons;
`{industry_employment[0]['Record_ID']}`).

At state level, {state_count[0]['State']} has the highest CME count
({fmt(state_count[0])}; `{state_count[0]['Record_ID']}`) and turnover
(AUD {fmt(state_turnover[0])}; `{state_turnover[0]['Record_ID']}`).
The highest **observed Top 100** State x Industry turnover pair is
{top_pair['State']} x {top_pair['Industry']} (AUD {fmt(top_pair)};
`{top_pair['Record_ID']}`).

**What NME cannot answer:** None of those numbers measures workforce
pressure. The Master has no full-population **State x Industry CME
organisation count**. The five-industry overview is not a complete
industry breakdown of every Australian CME, and the 28 observed
State x Industry pairs are **Top 100 turnover**, not CME counts.

**External data needed:** Occupation shortage status or severity by
state; projected employment demand with its period; occupation x
industry evidence; and a documented mapping from NME industries to
the external industry classification. Check whether the external
data actually support the required industry x state combination.

## Q2 — Which occupations create cross-sector risk, and why?

**NME answer:** No occupation-level answer is possible from NME.
Its industry labels and CME scale provide context for a later,
validated industry mapping. The detailed 14-industry Top 100 count
table describes large CMEs only.

**External data needed:** Standard occupation codes; occupation x
industry employment or representation; shortage status and geographic
coverage; and evidence that distinguishes training/qualification,
applicant suitability and employee-retention factors. A shortage
label alone does not establish its cause. Verify that the same
occupation code and definitions are used across sources.

## Q3 — Where should BCCM prioritise cross-CME initiatives?

**What NME shows:** The industry and state measures above identify
where CME presence or economic scale is reported. Top 100 industry,
state and observed State x Industry results add **large-CME context**.

**What NME cannot answer:** NME cannot rank workforce initiative
priorities, measure shortage severity or count CMEs actually affected
by a particular occupation shortage. For example, a state CME count
must not be reported as an affected-organisation count.

**External data needed:** Shortage severity, geographic spread,
projected demand and occupation x industry evidence. Any estimate of
potentially exposed CMEs must describe its linkage assumptions and
coverage; it is not an observed affected-organisation count.

## External-data search order for the team

1. **Classification bridge:** Identify the external industry and
   occupation codes and document how they relate to NME's industry
   labels. Leave uncertain or many-to-many mappings visible.
2. **Current shortage:** Find occupation shortage status and any
   supported severity or recruitment-difficulty measure, with
   state/territory and reference year where available.
3. **Future demand:** Find actual employment projections, their
   baseline and horizon, by occupation and/or industry, with
   geographic detail where available. Historical growth is not a
   projection.
4. **Cross-sector exposure:** Find occupation x industry employment
   or another evidenced link. Separate occupation-by-state and
   occupation-by-industry totals do not prove an occupation x industry
   x state cell.
5. **Drivers:** Find sourced training, suitability and retention
   evidence for Q2. Mark a driver unknown when evidence is absent.
6. **Integration check:** Before joining, verify definitions,
   reporting periods, geography, join cardinality and unmatched
   records. Jobs and Skills Australia and ABS are candidate
   source organisations; assess each specific dataset independently.

## Master usage rules

- One row is **one metric at one grain and scope**. A row marked
  `Top 100` represents that restricted set, not all CMEs.
- Use `Record_Level=Industry` for industry context or
  `Record_Level=State` for state context. Do not join those aggregate
  rows to manufacture State x Industry CME counts.
- `Record_Level=State x Industry` contains only the 28 observed
  Top 100 turnover pairs. An absent pair is **not a confirmed zero**.
- Use `Record_ID`, `Source_Dataset`, `Source_Row` and `Source_Page`
  to trace any number. `Relevant_Questions` signals possible
  relevance, not that NME alone answers the question.
- Do not add the Top 100 industry and state count totals together:
  each is a separate breakdown of the same Top 100.

Phase 1–5 scripts, outputs and logs remain in the parent
`NME_internal/` folder if an audit is needed. This delivery is the
NME-side input for the later WCM comparison and workforce-data work.
"""

brief_path.write_text(brief, encoding="utf-8")
print(f"TEAM BRIEF CREATED: {brief_path}")
print(f"MASTER OBSERVATIONS USED: {len(rows)}")
print(
    "Q1 evidence: industry count leader, industry economic leader, "
    "state leaders and observed Top 100 pair"
)
print("Q2: occupation-level answer explicitly unavailable from NME")
print("Q3: CME context provided; workforce priority left unresolved")
print("EXTERNAL SEARCH ORDER: 6 steps")
