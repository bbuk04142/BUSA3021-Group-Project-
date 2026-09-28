# Phase 3-1 — Official external source gap fill and WPP validation

Date: 2026-09-29

## Purpose

Check official sources that address the remaining Persona 3 workforce-data gaps. Preserve the classmate workbooks as received. Distinguish files obtained, values checked against official sources, and data still unavailable for the final Q1–Q3 analysis.

## 1. JSA Internet Vacancy Index (IVI)

Official source file obtained:

- File: `internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx`
- Publisher: Jobs and Skills Australia (JSA).
- Direct source: https://www.jobsandskills.gov.au/sites/default/files/2026-09/internet_vacancies_anzsco4_occupations_states_and_territories_-_august_2026.xlsx
- Local folder: `raw_official_gapfill/`
- Relevant sheet: `4 digit 3 month average`.
- Latest available column in the inspected file: August 2026.
- Geographic coverage in the inspected sheet: Australia plus NSW, VIC, QLD, SA, WA, TAS, NT and ACT.
- This file was identified, but not ingested, in the classmate workbook's Gap Register. Its source-file status is now **OBTAINED; NOT YET INTEGRATED INTO QUESTION-LEVEL ANALYSIS**.

Checks performed:

- Inspected workbook structure, dates, regional coverage and the official notes.
- Of the 39 occupation codes in the classmate Q2 sheet, 38 had a matching IVI code and August 2026 value across Australia and all eight jurisdictions.
- Code `4518` had no IVI row. Its absence is not a zero vacancy value.
- Code `1311` matched by code, but the IVI title differed from the classmate/OSL title; retain the title/version caveat.
- The IVI figures are online job advertisements reported as three-month moving averages. The official workbook warns about four-digit coding errors, variation in online advertising between occupations, monthly fluctuations, suppression of some occupations, and the absence of trending or seasonal adjustment.

Decision: IVI can provide contextual occupation-by-state online-advertising evidence after preparation and mapping checks. Do not label IVI figures CME vacancies, the total number of vacancies, or a continuous shortage-severity measure.

## 2. ABS 2021 Working Population Profile W12

Official source files obtained from the Australian Bureau of Statistics (ABS):

- NSW: https://www.abs.gov.au/census/find-census-data/community-profiles/2021/1/download/WPP_1.xlsx
- VIC: https://www.abs.gov.au/census/find-census-data/community-profiles/2021/2/download/WPP_2.xlsx
- QLD: https://www.abs.gov.au/census/find-census-data/community-profiles/2021/3/download/WPP_3.xlsx
- SA: https://www.abs.gov.au/census/find-census-data/community-profiles/2021/4/download/WPP_4.xlsx
- WA: https://www.abs.gov.au/census/find-census-data/community-profiles/2021/5/download/WPP_5.xlsx
- TAS: https://www.abs.gov.au/census/find-census-data/community-profiles/2021/6/download/WPP_6.xlsx
- NT: https://www.abs.gov.au/census/find-census-data/community-profiles/2021/7/download/WPP_7.xlsx
- ACT: https://www.abs.gov.au/census/find-census-data/community-profiles/2021/8/download/WPP_8.xlsx

All eight downloaded files are stored in `raw_official_gapfill/`. The relevant sheet in each is `W12 — Industry of Employment by Occupation`.

Source definition: 2021 Census counts of employed persons aged 15 years and over, based on place of work. These are workers across each ANZSIC industry, not workers employed specifically by CMEs. Occupations in W12 are major groups, not four-digit occupation unit groups.

Validation against the classmate `Persona3_Workforce_Gap_Closing_Dataset.xlsx / WPP Raw` sheet:

- Eight states and territories checked.
- Four selected ANZSIC divisions per jurisdiction: Agriculture, Forestry and Fishing; Wholesale Trade; Financial and Insurance Services; Other Services.
- Eight occupation major-group values per division.
- **256 classmate major-group counts compared against the corresponding official W12 values; zero differences.**
- The classmate's repeated industry totals, not-stated counts, eight-group denominators and calculated shares also passed the checks performed.
- In some industries, the sum of displayed component cells differs slightly from the displayed official total minus not-stated count. The maximum absolute difference reported for a jurisdiction was 7–16 persons. No values were changed or forced to reconcile.

Decision: The checked WPP Raw values are supported by official source cells. WPP supplies broad 2021 state-by-industry-by-occupation-major-group structure. It does not supply CME-specific employment or four-digit occupation counts.

## 3. BCCM / SGS co-op and mutual directory

Primary-source candidate pages:

- BCCM directory: https://bccm.coop/about-co-ops-mutuals/coop-directory/
- SGS interactive directory: https://sgsep.com.au/maps/2025/bccm-directory/geolocator/

The interactive directory permitted an Industry = Financial Services and State = New South Wales filter. Clicking a map point showed an organisation name, industry label, website, phone number and street address; `experteq` was one observed example in Sydney. The map also displays clusters that split into separate points as the user zooms.

Decision: Retain this directory as a possible source for organisation and location identification. A displayed cluster count such as `46` is not an independently verified count of distinct NSW Financial Services CME organisations. Completeness, duplicate branches/locations, classification compatibility and comparability with NME counts have not been established. No sector-by-state CME organisation count has been added to the analysis.

## 4. Updated gap status

| Requirement | Current Phase 3-1 assessment |
| --- | --- |
| State × industry × occupation structure | PARTIAL: ABS WPP W12 values checked for the selected four divisions in all eight jurisdictions; 2021 major groups and all-industry workforce only. |
| Current four-digit occupation × state online-ad activity | SOURCE OBTAINED: JSA August 2026 IVI inspected; analysis-ready extraction and joins are pending. |
| Sector × state CME organisation counts | STILL UNVERIFIED: the directory is a candidate, not a validated joint count. |
| CME organisation × occupation vacancies or demand | MISSING: no organisation-level demand data established. |
| Shortage drivers | PARTIAL: retain the Phase 2-2 official OSD checks and the classmate coverage limitation. |
| Continuous shortage severity | MISSING: shortage ratings and IVI advertisements must not be relabelled as a severity score. |
| Number of affected CME organisations | MISSING as a measured count; national sector totals and state-wide totals must not be joined into an invented joint count. |
| Intervention costs and outcomes | MISSING: would require BCCM programme evidence or primary research. |

## Next work

1. Review this log against the diagnostic outputs and stage only Phase 3-1 files for Git.
2. Prepare the IVI data needed by Q1–Q3, including its `4518` and `1311` exceptions.
3. Decide whether the directory has usable organisation-level records and documented coverage; otherwise keep the sector-by-state CME count gap explicit.
4. Build question-level datasets only from measures whose grain and meaning have been verified.
