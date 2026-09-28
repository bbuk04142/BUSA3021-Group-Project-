# Phase 2-2 - Risk-based checks against official external sources

Date: 2026-09-28

## Purpose and scope

Check selected high-impact claims in the classmate workbooks against official source files. This is a targeted source check, not a full reconstruction or validation of every workbook row.

The three classmate workbooks and the existing internal NME and WCM masters were not modified.

## Official files downloaded for checking

Stored in `persona3/analysis/external/raw_official_spotcheck/`:

- `2025_Unit_Group_Shortage_List_4_digit_ANZSCO.xlsx` - Jobs and Skills Australia (JSA), 2025 Occupation Shortage List.
- `2025_OSD_downloadable_Tables_and_Figures.xlsx` - JSA, 2025 Occupation Shortage Driver tables.
- `ANZSCO_2022_correspondence_tables.xlsx` - Australian Bureau of Statistics (ABS), ANZSCO 2022 correspondence.
- `ANZSCO_2021_correspondence.xlsx` - ABS, ANZSCO 2021 correspondence.
- `employment_projections_-_may_2025_to_may_2035.xlsx` - JSA employment projections.

Download locations were identified from official JSA and ABS pages and the source register in the received workbooks. Retain the downloaded files as source evidence; do not treat the classmate workbook's source-register entries as independent validation.

## Occupation Shortage List checks

The official 2025 list reports ANZSCO 2022 four-digit unit groups:

- `7331` Truck Drivers: national `S`; `S` in NSW, VIC, QLD, SA, WA, TAS, NT and ACT. The selected classmate Q2 shortage status and eight-jurisdiction count agree.
- `3212` Motor Mechanics: national `S`; `S` in all eight jurisdictions. The selected classmate Q2 shortage status agrees.
- `7211` Agricultural, Forestry and Horticultural Plant Operators: national `R`; seven jurisdictions `R` and ACT `S`. `R` means regional shortage. Do not describe this as an unqualified nationwide `S` rating.
- `2254` Technical Sales Representatives: national `NS`; `NS` in all eight jurisdictions. The classmate's mixed `NS; S` entry requires the classification crosswalk described below.

A targeted check of the classmate's 39 selected Q2 occupations found four rows without a fully resolved official shortage-rating match in that check: `6211`, `8414`, `8419` and `8115`. Their classmate `False` values must not automatically be described as independently verified official `NS` ratings. The targeted comparison also flagged the mixed classification for `2254` and the regional rating for `7211`.

## Occupation shortage driver checks

In the official 2025 OSD workbook:

- `Table 2` lists Truck Drivers under `Uncertain`.
- `Table 2` lists Motor Mechanics under `Long training gap`.
- `Table 2` lists Hairdressers and Beauty Therapists under `Retention gap`.
- `Figure C1`, row 64, lists Agricultural, Forestry and Horticultural Plant Operators under `Retention gap`.

These are checks of driver labels for named occupations. They do not establish that Hairdressers or Beauty Therapists work in motoring CMEs. The classmate's broad Motoring Services proxy remains unsuitable for treating its `5/20` shortage share as measured CME-specific pressure.

## ANZSCO classification check

The ABS 2022 correspondence workbook has separate tables for ANZSCO 2021-to-2022, 2022-to-2021 and ISCO-08 mappings. ISCO-08 codes must not be read as ANZSCO codes.

In the official 2022-to-2021 table, the inspected six-digit occupations within unit groups `2254` and `2341` retain their respective unit-group prefixes. The source of the classmate's mixed mapping appears in the next step, the ABS 2021-to-Version-1.3 correspondence:

- Table 2, row 252: ANZSCO 2021 `234115` Agronomist maps partly (`p`) to ANZSCO Version 1.3 `225499` Technical Sales Representatives nec.
- The same 2021 occupation also maps partly to Version 1.3 `234112` Agricultural Scientist.
- Therefore the classmate's `2254; 2341` link has a documented partial-classification basis.
- The official 2025 OSL rates 2022 `2254` as `NS` and 2022 `2341` as `S`. Applying the `S` rating to every Version-1.3 Technical Sales Representative would overstate what this partial mapping establishes.

Decision: retain `2254` as a mixed, partial-mapping case. Do not use it as an unqualified shortage occupation in the final Q1-Q3 ranking.

## Employment projection spot checks

JSA's official `Table_6 Occupation Unit Group` was compared with three classmate Q2 rows. Values are May 2025 employment in thousands and national growth from May 2025 to May 2035:

| Version-1.3 unit group | Occupation | May 2025 employment (000s) | 2025-2035 growth | Result |
| --- | --- | ---: | ---: | --- |
| 7331 | Truck Drivers | 189.199802 | 4.044261% | Matches classmate Q2 |
| 3212 | Motor Mechanics | 111.201720 | 7.505484% | Matches classmate Q2 |
| 2254 | Technical Sales Representatives | 27.905131 | 24.626647% | Matches classmate Q2 |

The official file includes Truck Drivers at both three-digit group `733` and four-digit unit group `7331`. Do not add these two rows together. The `2254` projection value matches even though its shortage classification remains a partial-mapping case. National occupation projections are context for future demand, not measured CME-specific vacancies or a state-by-occupation forecast.

## Decisions and remaining limits

- Accept the selected checked OSL ratings, named OSD driver labels and three national projection values as matching the cited official files, subject to the interpretation boundaries above.
- Preserve the classmate workbooks as received. Do not silently replace their original ratings, mappings or calculations.
- Keep `2254` out of any unqualified shortage ranking. Treat `7211` as regional shortage (`R`) when reporting its national rating.
- Hold the Motoring Services `5/20` share as a CME workforce-pressure measure because its broad industry proxy includes occupations unrelated to motoring CMEs.
- This phase did not validate every one of the 39 Q2 occupations, all state employment values, ABS EQ08/EQ09, the eight ABS WPP source files, the underlying industry top-ten occupation selections, or all classmate calculations.
- Actual CME organisation-by-occupation demand, sector-by-state CME organisation counts and measured affected-organisation counts remain unavailable in the checked materials.
- Use these findings to decide which additional official inputs require verification or collection before final Q1-Q3 analysis.

## Diagnostic record

The corresponding scripts and outputs are numbered `phase2_2_17` through `phase2_2_27` in `external/scripts/` and `external/outputs/diagnostics/`. Script 22 found the official `7211` driver; its attempt to print the classmate Q2 row returned no row because that worksheet's column headers start on row 4. Earlier Q2 diagnostics had already displayed that classmate row. Script 23 initially encountered a Windows console character-encoding error and was rerun with escaped Unicode output. Its across-sheet code search alone is not valid mapping evidence; scripts 24-26 identified the table directions and the specific ANZSCO correspondence.
