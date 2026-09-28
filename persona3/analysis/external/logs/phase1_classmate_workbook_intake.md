# Phase 1 - Classmate workbook intake and initial diagnostics

Date: 2026-09-28

## Files received

- NME_Persona3_Internal_Analysis.xlsx
- Persona3_External_Workforce_Evidence.xlsx
- Persona3_Workforce_Gap_Closing_Dataset.xlsx

These are processed analysis workbooks, not three independent raw external datasets.
The received files were read without modification.

## Checks performed

- Inspected workbook sheets, headers, example rows, source registers, validation claims and gap registers.
- Compared the classmate NME workbook with the existing NME_Persona3_Analysis_Master.csv.
- Inspected the NME records present only in the classmate workbook.
- Checked the grain of NME values repeated in Q1 sheets and their interpretation boundaries.
- Searched file names under persona3 for the cited JSA and ABS source workbooks.

## NME comparison

- Existing Persona 3 NME analysis master: 102 rows and 102 unique Record_ID values.
- All 102 IDs occur in both the classmate Master Audit and Clean Data sheets.
- No differences were found in the ten compared fields on these 102 shared IDs.
- Master Audit has 138 rows; Clean Data has 135 rows. The workbook documents exclusion of three duplicate analytical rows.
- The 33 Clean Data rows beyond the existing analysis master comprise one national direct-employment record and 32 mostly Top 100 industry/state revenue or asset records.
- These 33 rows have not been independently checked against the NME source report in this phase. Do not add them to the existing analysis master automatically.

## Q1 grain and boundary checks

- In External Workforce Evidence / Q1_State, the 40 CME organisation, direct-employment and turnover values matched NME STATE overview values. They are state-wide totals repeated across sector rows, not sector-by-state CME values.
- In Workforce Gap Closing / Q1 Context, the 40 sector-national organisation, turnover and asset values matched NME INDUSTRY overview values. They are national sector totals repeated across state rows.
- Repeated state and national sector totals must not be summed across the 40 sector-by-state rows.
- Q1_State has 28 observed Top 100 state-by-industry turnover entries and 12 unreported entries. Unreported does not mean zero.
- Q1 Context has no sector-by-state CME organisation count in any of its 40 rows; all are marked MISSING.
- The workbooks label broader workforce measures as proxies rather than CME-specific employment or a final priority score.

## Source and validation status

- The existing NME analysis master was found in persona3/analysis/NME_internal/final_delivery/.
- File-name search under persona3 did not find the cited JSA OSL/OSD/projections, ABS EQ/WPP or JSA IVI source workbooks. This does not establish that the files do not exist elsewhere or under other names.
- PASS and INGESTED entries in the received workbooks are classmate-reported checks. External source figures, calculations and classification mappings have not yet been independently validated here.

## Phase 1 decision

Preserve all three workbooks as received. Reuse the matching NME records without rebuilding them. Treat external workforce results as provisional until source provenance, calculation rules and mapping are checked. Proceed to the question-by-question requirements and gap assessment before searching for additional data.
