import csv
import hashlib
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"
handover = analysis / "handover"
data = handover / "powerbi_data"
guide_path = handover / "Persona3_PowerBI_Data_Guide.md"

specs = [
    ("Dim_Sector.csv", ["CME_Sector"], 5),
    ("Dim_State.csv", ["State"], 8),
    ("Bridge_Sector_Occupation.csv",
     ["CME_Sector", "ANZSCO_v13_Unit_Group"], 60),
    ("Bridge_Action_Occupation.csv",
     ["Recommendation_ID", "ANZSCO_v13_Unit_Group"], 18),
]

before = {}
for name, keys, expected in specs:
    path = data / name
    before[path] = hashlib.sha256(path.read_bytes()).hexdigest()
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        rows = list(reader)
    if len(headers) != len(set(headers)) or not set(keys).issubset(headers):
        raise ValueError(f"Invalid columns: {name}")
    if any(None in row or any(value is None for value in row.values())
           for row in rows):
        raise ValueError(f"Malformed CSV: {name}")
    values = [tuple(row[key] for key in keys) for row in rows]
    if len(rows) != expected or len(set(values)) != expected:
        raise ValueError(f"Unexpected count or duplicate keys: {name}")
    if any(any(not value.strip() for value in key) for key in values):
        raise ValueError(f"Blank key: {name}")

guide = guide_path.read_text(encoding="utf-8-sig")

old_boundary = (
    "This guide records observed schemas and proposed modelling behaviour. "
    "It does not create Power Query tables, DAX measures, relationships or "
    "visuals. Bridge counts were profiled as sets in Python; bridge CSVs "
    "have not been produced by this step."
)
new_boundary = (
    "This guide records observed schemas and proposed modelling behaviour. "
    "Phase 6-29 generated and validated the dimension and bridge CSVs. "
    "Power Query imports, DAX measures, relationships and visuals "
    "have not yet been implemented or tested in Power BI."
)
heading = "## Prepared connection files and implementation instructions"

if heading in guide:
    guide = guide.split(heading, 1)[0].rstrip() + "\n"

if old_boundary in guide:
    guide = guide.replace(old_boundary, new_boundary, 1)
elif "Phase 6-29 generated and validated the dimension and bridge CSVs" not in guide:
    raise ValueError("Expected readiness paragraph not found")

addition = r"""
## Prepared connection files and implementation instructions

### Prepared files

Import using the exact table names below.

| File | Table name | Rows |
|---|---|---:|
| [Dim_Sector.csv](powerbi_data/Dim_Sector.csv) | Dim_Sector | 5 |
| [Dim_State.csv](powerbi_data/Dim_State.csv) | Dim_State | 8 |
| [Bridge_Sector_Occupation.csv](powerbi_data/Bridge_Sector_Occupation.csv) | Bridge_Sector_Occupation | 60 |
| [Bridge_Action_Occupation.csv](powerbi_data/Bridge_Action_Occupation.csv) | Bridge_Action_Occupation | 18 |

These files preserve analytical links, not confirmed CME employment.
Keep occupation codes and recommendation IDs as text.
Use UTF-8 imports and explicitly check numeric data types.

Use the analysis-table names specified earlier in this guide.
Inspect automatically detected relationships before configuring the model.

### Relationships

Create active one-to-many relationships with single-direction filtering
from the unique lookup side to the many side.

| One side | Many side | Join field |
|---|---|---|
| Dim_State | Q1_Context | State |
| Dim_State | Occupation_State_IVI | State |
| Dim_Sector | Q1_Context | CME_Sector |
| Occupation_Summary | Occupation_State_IVI | ANZSCO_v13_Unit_Group |
| Dim_Sector | Bridge_Sector_Occupation | CME_Sector |
| Occupation_Summary | Bridge_Sector_Occupation | ANZSCO_v13_Unit_Group |
| Recommendation_Actions | Bridge_Action_Occupation | Recommendation_ID |
| Occupation_Summary | Bridge_Action_Occupation | ANZSCO_v13_Unit_Group |

Do not directly relate the two state-grain fact tables.
Keep WCM_Context disconnected initially.

Sector_Occupation_Detail is optional for a dedicated detail visual.
If imported, connect through unique state, sector and occupation lookups.
Do not use its repeated IVI values for advertisement totals.

### Occupation visual filtering

Single-direction bridge relationships do not automatically propagate sector
or action selections back to Occupation_Summary.

Create this example measure and apply it as a visual-level filter equal to 1
on an occupation-level table using fields from Occupation_Summary.

```dax
Show Occupation =
VAR OccupationCode =
    SELECTEDVALUE ( Occupation_Summary[ANZSCO_v13_Unit_Group] )
VAR SectorSelected =
    ISCROSSFILTERED ( Dim_Sector )
VAR ActionSelected =
    ISCROSSFILTERED ( Recommendation_Actions )
VAR SectorMatch =
    CALCULATE (
        COUNTROWS ( Bridge_Sector_Occupation ),
        KEEPFILTERS (
            TREATAS (
                { OccupationCode },
                Bridge_Sector_Occupation[ANZSCO_v13_Unit_Group]
            )
        )
    ) > 0
VAR ActionMatch =
    CALCULATE (
        COUNTROWS ( Bridge_Action_Occupation ),
        KEEPFILTERS (
            TREATAS (
                { OccupationCode },
                Bridge_Action_Occupation[ANZSCO_v13_Unit_Group]
            )
        )
    ) > 0
RETURN
    IF (
        NOT ISBLANK ( OccupationCode )
            && ( NOT SectorSelected || SectorMatch )
            && ( NOT ActionSelected || ActionMatch ),
        1,
        0
    )
```

Multiple sectors return their union of linked occupations.
Multiple actions return their union of linked occupations.
When both selector types are active, this example returns their intersection.

This measure is for occupation-level rows. A grand total without one
occupation code returns 0. It is not a numeric aggregation measure.

State selections do not filter the national occupation summary in this model.
Use Occupation_State_IVI for state evidence.

### Numeric measures

The Show Occupation measure affects its own visual. It does not automatically
filter separate cards or charts.

For each sector/action-filtered numeric measure:

1. Obtain selected occupation-code sets from the bridges.
2. Apply each bridge restriction only when its selector is active.
3. Intersect sector and action sets when both are active.
4. Apply the resulting codes to Occupation_Summary using TREATAS and
   KEEPFILTERS to preserve explicit occupation selections.
5. Calculate state IVI from Occupation_State_IVI while preserving Dim_State filters.
6. Test aggregation, blanks and zero-baseline behaviour.

Do not average row growth percentages to obtain national growth.
National change uses retained AUST observations.
For any explicitly defined selected-occupation aggregate, calculate growth
from comparable baseline and latest levels and document its coverage.

The numeric-measure set remains pending implementation and testing.

### Expected tests

- No sector or action restriction: retain all 39 occupations.
- Q3-A01 alone: related occupation 7331.
- Q3-A02 alone: 10 occupations.
- Q3-A03 alone: 3 occupations.
- Q3-A04 alone: 3 occupations.
- Q3-A05 alone: 1 occupation.
- All five actions: 18 distinct occupations.
- Clear action restrictions: restore access to the remaining 21 occupations.
- Sector selections: match the prepared sector bridge.
- Conflicting sector/action selections: no matching occupation rows.
- National projections: remain explicitly national under state selections.
- Test cards and charts separately from the occupation table.
- Check single, multiple, cleared and conflicting selections.
- Reconcile displayed values with source CSVs and test refresh.

### Implementation status

The four CSVs were generated and validated in Phase 6-29.
This step adds implementation instructions and an unexecuted DAX example.

Power BI relationships, DAX execution, numeric measures, filter interactions,
totals, visuals and refresh remain pending implementation and testing.
"""

updated = guide.rstrip() + "\n\n" + addition.strip() + "\n"

for name, _, _ in specs:
    if f"powerbi_data/{name}" not in updated:
        raise ValueError(f"Missing prepared-file link: {name}")

if old_boundary in updated:
    raise ValueError("Stale bridge status remains")

for path, digest in before.items():
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Connection input changed: {path.name}")

guide_path.write_text(updated, encoding="utf-8-sig")
if guide_path.read_text(encoding="utf-8-sig") != updated:
    raise ValueError("Guide write/read mismatch")

print(f"UPDATED: {guide_path}")
print("PREPARED CONNECTION FILES CHECKED: 4")
print("RELATIONSHIP SPECIFICATIONS: 8")
print("OCCUPATION FILTER DAX EXAMPLE: INCLUDED")
print("NUMERIC MEASURE IMPLEMENTATION: PENDING")
print("STALE BRIDGE-CREATION STATUS: REMOVED")
print("CONNECTION FILES CHANGED: 0")
print("WRITE/READ CHECK: PASSED")
print("ISSUES: 0")
print("POWER BI IMPLEMENTATION GUIDE UPDATE: PASSED")
print("POWER BI EXECUTION AND FILTER TESTS: PENDING")
