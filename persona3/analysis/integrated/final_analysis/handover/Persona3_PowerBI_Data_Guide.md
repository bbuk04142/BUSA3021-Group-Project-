# Persona 3 — Power BI data guide

Status: MODEL_SPECIFICATION_PENDING_IMPLEMENTATION_AND_TESTING.

## Start here

Read Persona3_Integrated_Analysis_Summary.md for answers, rationale and interpretation limits. Use the CSVs below for the dashboard. Do not import every diagnostic or claim-review file as dashboard data.

Resolve file paths from the repository root when building Power Query. The paths below are relative to this guide for navigation. Use a configurable repository-root parameter for portable refresh.

## Data tables

### Q1_Context

- Source: [phase6_06_q1_sector_state_comparison.csv](../outputs/analysis/phase6_06_q1_sector_state_comparison.csv)
- Rows: 40.
- Key: CME_Sector + State.
- Purpose: One selected sector-state combination. CME scale context and descriptive comparison.
- Observed columns:

```text
CME_Sector
State
State_Name
Mapped_ANZSIC_Divisions
Mapping_Confidence
Sector_National_CME_Organisations
Sector_National_Turnover_AUD
Sector_National_Assets_AUD
Sector_National_Direct_Employment
State_All_CME_Organisations
State_All_CME_Turnover_AUD
State_All_CME_Direct_Employment
Top100_Sector_State_Turnover_AUD
Top100_Reporting_Status
Sector_State_CME_Organisation_Count
Sector_State_CME_Organisation_Count_Status
NME_Sector_Organisations_Record_ID
NME_Sector_Turnover_Record_ID
NME_Sector_Assets_Record_ID
NME_Sector_Employment_Record_ID
NME_State_Organisations_Record_ID
NME_State_Turnover_Record_ID
NME_State_Employment_Record_ID
NME_Top100_Sector_State_Turnover_Record_ID
National_Sector_Total_Use
State_CME_Total_Use
Top100_Turnover_Use
Sector_State_CME_Count_Use
NME_Interpretation
Q1_Workforce_Evidence_Use
Delivery_Source_File
NME_Source_Master
Selected_Linked_Occupation_Count
Linked_Occupations_National_S_Count
Linked_Occupations_National_R_Count
Linked_Occupations_National_NS_Count
Linked_Occupations_Mixed_Ratings_Hold_Count
Linked_Occupations_No_Official_Row_Count
Linked_Occupations_Partial_Coverage_Count
Linked_Occupations_IVI_YoY_Calculated_Count
Linked_Occupations_IVI_Zero_Baseline_Count
Linked_Occupations_No_IVI_Code_Count
Q1_Comparison_Use_Status
National_Rating_Count_Use
IVI_Availability_Count_Use
```

### Occupation_State_IVI

- Source: [phase6_03_occupation_state_ivi_yoy.csv](../outputs/analysis/phase6_03_occupation_state_ivi_yoy.csv)
- Rows: 312.
- Key: ANZSCO_v13_Unit_Group + State.
- Purpose: One occupation-state combination. State advertisement levels, changes and retained evidence.
- Observed columns:

```text
ANZSCO_v13_Unit_Group
Occupation_v13
State
State_Name
Team_Evidence_Order
ANZSCO_2022_Unit_Groups
Major_Group_Code
Occupation_Major_Group
Team_State_In_Shortage
Team_National_In_Shortage
Team_Jurisdictions_In_Shortage
Team_Driver
Team_Driver_Status
National_Growth_2025_2035
Linked_CME_Sector_Count
Linked_CME_Sectors
Mapped_ANZSIC_Divisions
Team_Widespread_Risk_Flag
Team_Evidence_Status
Team_Interpretation_Boundary
IVI_Occupation_Title
IVI_3Month_Average_2025_08
IVI_3Month_Average_2026_07
IVI_3Month_Average_2026_08
Crosswalk_Type_Classmate
Crosswalk_Confidence_Classmate
IVI_Match_Status
IVI_Title_Match_Status
IVI_Source_File
IVI_Source_Sheet
IVI_Source_Excel_Row
IVI_Source_URL
Join_Interpretation_Note
Official_OSL_National_Ratings_By_2022_Code
Official_OSL_Source_Rows
Shortage_Interpretation_Status
Shortage_Final_Use_Note
Official_OSL_Source_URL
Classification_Review_Note
CME_Employment_Link_Status
Sector_Link_Interpretation
State_Shortage_Interpretation
IVI_Interpretation
Driver_And_Growth_Use
Delivery_State_Source_File
Delivery_Rating_Source_File
IVI_YoY_Absolute_Change_2025_08_to_2026_08
IVI_YoY_Growth_Fraction_2025_08_to_2026_08
IVI_YoY_Calculation_Status
IVI_YoY_Use_Note
```

### Occupation_Summary

- Source: [phase6_15_q2_national_evidence_comparison.csv](../outputs/analysis/phase6_15_q2_national_evidence_comparison.csv)
- Rows: 39.
- Key: ANZSCO_v13_Unit_Group.
- Purpose: One occupation. National evidence, projections and analyst review category.
- Observed columns:

```text
ANZSCO_v13_Unit_Group
Occupation_v13
Team_Evidence_Order
ANZSCO_2022_Unit_Groups
Major_Group_Code
Occupation_Major_Group
Team_National_In_Shortage
Team_Jurisdictions_In_Shortage
Team_Driver
Team_Driver_Status
National_Growth_2025_2035
Linked_CME_Sector_Count
Linked_CME_Sectors
Mapped_ANZSIC_Divisions
Team_Widespread_Risk_Flag
Crosswalk_Type_Classmate
Crosswalk_Confidence_Classmate
State_Rows
Team_States_In_Shortage_Checked
JSA_Source_Divisions
JSA_Source_URLs
CME_Employment_Link_Status
National_IVI_3Month_Average_2025_08
National_IVI_3Month_Average_2026_07
National_IVI_3Month_Average_2026_08
National_IVI_Match_Status
National_IVI_Title_Status
National_IVI_Source_File
National_IVI_Source_Sheet
National_IVI_Source_Excel_Row
National_IVI_Source_URL
Classification_Review_Note
Sector_Link_Interpretation
National_IVI_Interpretation
Official_OSL_National_Ratings_By_2022_Code
Official_OSL_Source_Rows
Shortage_Interpretation_Status
Shortage_Final_Use_Note
Official_OSL_Source_URL
Q2_Evidence_Use
Driver_And_Growth_Use
Delivery_Source_File
Q2_Analyst_Review_Type
Q2_Proposed_Next_Action
Q2_Driver_Interpretation
Q2_Driver_Response_To_Assess
Q2_Recommendation_Status
Q2_Analysis_Use_Note
National_IVI_YoY_Absolute_Change_2025_08_to_2026_08
National_IVI_YoY_Growth_Fraction_2025_08_to_2026_08
National_IVI_YoY_Calculation_Status
Q2_Time_Horizon_Use_Note
```

### Recommendation_Actions

- Source: [phase6_20_q3_recommendation_actions.csv](../outputs/analysis/phase6_20_q3_recommendation_actions.csv)
- Rows: 5.
- Key: Recommendation_ID.
- Purpose: One proposed action. Partner types, decision gates and proposed evaluation measures.
- Observed columns:

```text
Recommendation_ID
Analyst_Action_Priority
Occupation_Codes
Occupation_Count
Linked_Sector_Context
Recommended_Action
Priority_Rationale
Supporting_Evidence
Proposed_Partner_Types
Geographic_Approach
Decision_Gate
Proposed_Success_Measures
Evidence_Boundary
Evidence_File
Recommendation_Status
Cost_And_Feasibility_Status
Partner_Commitment_Status
Outcome_Target_Status
```

### Sector_Occupation_Detail

- Source: [phase6_05_q1_detail_with_ivi_yoy.csv](../outputs/analysis/phase6_05_q1_detail_with_ivi_yoy.csv)
- Rows: 480.
- Key: CME_Sector + ANZSCO_v13_Unit_Group + State.
- Purpose: One selected sector-occupation-state link. Source for sector linkage and Q1 detail.
- Observed columns:

```text
CME_Sector
ANZSCO_v13_Unit_Group
Occupation_v13
State
State_Name
Team_State_In_Shortage
Team_National_In_Shortage
Team_Jurisdictions_In_Shortage
Team_Driver
National_Growth_2025_2035
IVI_3Month_Average_2025_08
IVI_3Month_Average_2026_07
IVI_3Month_Average_2026_08
IVI_Match_Status
IVI_Title_Match_Status
IVI_Source_File
IVI_Source_Sheet
IVI_Source_Excel_Row
IVI_Source_URL
JSA_Source_Division
JSA_Source_URL
JSA_Source_Grain
Official_Top10_Code_Match
CME_Employment_Link_Status
Sector_Share_Use
Sector_Classification_Note
Shared_Division_Note
Same_Occupation_Linked_Sector_Count
IVI_Interpretation
CME_Sector_State_Organisation_Count_Status
ANZSCO_2022_Unit_Groups
Official_OSL_National_Ratings_By_2022_Code
Official_OSL_Source_Rows
Shortage_Interpretation_Status
Shortage_Final_Use_Note
Official_OSL_Source_URL
Crosswalk_Type_Classmate
Crosswalk_Confidence_Classmate
Classification_Review_Note
State_Shortage_Interpretation
Delivery_Detail_Source_File
Delivery_Rating_Source_File
IVI_YoY_Absolute_Change_2025_08_to_2026_08
IVI_YoY_Growth_Fraction_2025_08_to_2026_08
IVI_YoY_Calculation_Status
IVI_YoY_Use_Note
```

### WCM_Context

- Source: [Persona3_WCM_Organisation_Context.csv](../../final_delivery/Persona3_WCM_Organisation_Context.csv)
- Rows: 13.
- Key: Analysis_Record_ID.
- Purpose: Separate organisation-context records. Optional context, not Australian shortage measurement.
- Observed columns:

```text
Analysis_Record_ID
Record_Level
Organisation_Match_Key
Organisation_Name
Country
WCM_Economic_Activity
Metric
Value
Unit
Measure_Period
Ranking_Coverage
Population_Scope
Employee_Measure_Type
Employee_Reference_Date
Economic_Data_Source
Source_PDF_Page
Source_Master
Analysis_Source_Output
Relevant_Questions
Interpretation_Note
Delivery_Source_Master
Persona3_Context_Use
```

## Proposed model

- Import the prepared Dim_State and Dim_Sector CSVs listed below; they contain one row per jurisdiction and selected sector respectively.
- Occupation_Summary has a unique occupation code and can act as the occupation lookup.
- Relate Dim_State to Q1_Context and Occupation_State_IVI using State: one-to-many, single direction.
- Relate Dim_Sector to Q1_Context using CME_Sector: one-to-many, single direction.
- Relate Occupation_Summary to Occupation_State_IVI using occupation code: one-to-many, single direction.

### Sector-to-occupation filtering

Use the prepared Bridge_Sector_Occupation.csv, derived from Sector_Occupation_Detail. It contains 60 distinct sector-occupation pairs.

Use Dim_Sector and Occupation_Summary as the unique lookup tables. Both can filter the bridge through single-direction relationships. These relationships alone do not propagate a sector selection back to Occupation_Summary or onward to state IVI facts.

For sector-filtered occupation or IVI measures, apply the selected bridge occupation codes explicitly, for example using TREATAS. Define expected behaviour and test it before finalising measures. Do not enable model-wide bidirectional filtering automatically.

### Recommendation-to-occupation filtering

- Use the prepared Bridge_Action_Occupation.csv. Its preparation split the semicolon-delimited action codes, trimmed them and retained distinct action-occupation pairs.
- Expected distinct action-occupation pairs: 18.
- Relate Recommendation_Actions and Occupation_Summary to this bridge through their unique keys.
- Single-direction relationships do not automatically make an action selection filter occupation evidence.
- Use an explicit selected-code measure or controlled visual filtering to show related occupation evidence.

### Detailed and optional context

- Sector_Occupation_Detail can support a dedicated detail table with lookup relationships if required.
- Do not directly join the two state-grain fact tables to each other.
- Keep WCM_Context separate initially; no validated workforce join is specified.
- National evidence is not state-specific. A state filter must not imply state-specific national projections.

## Data types and aggregation

- Keep occupation codes, record IDs and recommendation IDs as text.
- Load CSVs as UTF-8 and retain blank values as nulls.
- Type numeric columns explicitly; check locale and decimal parsing.
- Format growth fractions as percentages: 0.10 displays as 10%.
- Keep missing coverage distinct from an observed zero.
- National sector totals repeat by state: select the appropriate context value, not SUM across states.
- All-sector state totals repeat by sector: do not SUM across sectors.
- Top100 turnover is partial reporting context, not total sector-state turnover.
- State advertisement evidence is duplicated across linked sectors in Sector_Occupation_Detail.
- Use the unique Occupation_State_IVI table for IVI totals, not repeated sector-detail rows.
- Do not SUM occupation projections or average percentage changes to create national growth.
- National IVI measures use retained national AUST levels.
- If a selected-occupation aggregate growth measure is introduced, define its coverage and calculate from baseline/latest levels.
- When a baseline is zero or evidence is unavailable, display percentage growth as blank with an explanation.
- Recommendation counts are action counts; occupation counts are not employer or employee counts.

## Page specifications

### Q1 — Sector and state context

- Sector and state context table with explicit national, all-sector-state and Top100 labels.
- Occupation-state IVI table or bars showing baseline, latest, absolute change and percentage change.
- Sector, occupation and state controls; implement and test bridge filtering.
- Show mapping confidence, missing coverage and the absence of a validated severity ranking.

### Q2 — Occupation risk and drivers

- National occupation comparison with shortage interpretation, driver interpretation, IVI change and projections.
- Separate current advertisement movement from the ten-year employment outlook.
- Filters for occupation, review category and official interpretation.
- State evidence drill-through; label national context clearly within the state view.
- Retain regional R, classification HOLD and official-coverage review distinctly.

### Q3 — Proposed actions

- Five-row action table and selected-action detail panel.
- Display partner types, decision gate, proposed measures and evidence limit.
- Optional related-occupation panel using the validated action bridge and explicit filtering.
- Label action order as analyst sequencing, not an official severity score.
- Show unconfirmed costs, feasibility and partner participation.

## Minimum implementation checks

- Confirm imported table counts and unique keys against this guide.
- Confirm bridge pair counts and absence of unknown occupation codes.
- Verify sector and action selections return the expected occupation sets.
- Verify totals do not increase merely because an occupation links to multiple sectors.
- Reconcile displayed Truck Driver national values with the national evidence CSV.
- Reconcile state values with Occupation_State_IVI and show their reference periods.
- Test blank, zero-baseline, regional, hold and missing-coverage cases.
- Test single selection, multiple selection, no selection and conflicting filters.
- Check that national context is not presented as state-level evidence.
- Test refresh using a second repository location or the configured root parameter.

## Readiness boundary

This guide records observed schemas and proposed modelling behaviour. Phase 6-29 generated and validated the dimension and bridge CSVs. Power Query imports, DAX measures, relationships and visuals have not yet been implemented or tested in Power BI.

The prepared tables and modelling instructions support dashboard construction. The example filter measure still requires execution and testing, and numeric measures remain to be implemented. The dashboard becomes complete only after Power BI behaviour, displayed values and refresh are tested.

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
Phase 6-30 added implementation instructions and an unexecuted DAX example. The subsequent document review clarified the use of the prepared files.

Power BI relationships, DAX execution, numeric measures, filter interactions,
totals, visuals and refresh remain pending implementation and testing.
