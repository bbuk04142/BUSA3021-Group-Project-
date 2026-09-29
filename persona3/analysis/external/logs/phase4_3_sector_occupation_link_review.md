# Phase 4-3 — Review CME sector-to-occupation links

Date: 2026-09-29

## Purpose

Trace the classmate's CME sector-to-occupation links to the official Jobs and Skills Australia (JSA) industry top-ten lists. Record which links can serve as broad workforce context and where a sector-specific CME interpretation must be held back.

## Inputs

- `raw_classmate_provided/Persona3_External_Workforce_Evidence.xlsx`, sheets `Q1_Sector` and `Q2_Occupations`.
- `raw_classmate_provided/Persona3_Workforce_Gap_Closing_Dataset.xlsx`, sheet `Q1 Detail`.
- Earlier Phase 2 evidence-boundary checks and Phase 4-2 occupation-state IVI preparation.

## Official JSA references

The occupation lists were checked against these official JSA industry profile pages:

- Agriculture, Forestry and Fishing: https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/agriculture-forestry-and-fishing
- Wholesale Trade: https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/wholesale-trade
- Financial and Insurance Services: https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/financial-and-insurance-services
- Other Services: https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/other-services

These lists rank occupations across all employers in each broad ANZSIC division. A code match verifies the source list, not employment within a particular CME organisation.

## Checks and outputs

1. Expanded the 39 classmate Q2 occupation rows into 60 CME sector-to-occupation links: Agribusiness and Fisheries 10, Wholesaling and Purchasing Services 10, Financial Services 10, Health Insurance 10, and Motoring Services 20.
2. Confirmed the Q1 sector top-group and shortage-flag counts agree arithmetically with the expanded Q2 links. This is an internal consistency check, not independent validation of CME-specific relevance.
3. Inspected `Q1 Detail`: Motoring contributes 128 rows, representing eight states and territories, two broad ANZSIC divisions (K and S), and eight occupation major groups. This table has no individual occupation-by-Motoring-CME employment counts.
4. Compared the Motoring-linked 20 codes against official JSA top-ten lists: ten match Financial and Insurance Services and ten match Other Services.
5. Compared all 60 CME sector-to-occupation links with the four relevant official JSA division top-ten code lists. Code mismatches: zero.
6. Created `outputs/prepared/phase4_3_motoring_link_review.csv` (20 rows) and `outputs/prepared/phase4_3_sector_occupation_link_review.csv` (60 rows). The rows include source division, official page URL and interpretation status.
7. Validated the 60-row review against the classmate Q2 links. All 60 keys, occupation titles, national shortage flags and jurisdiction counts match. The Motoring source division and URL agree across both review CSVs for all 20 codes. All 60 rows have a JSA URL; issues: zero.

## Interpretation decisions

- The classmate Motoring `5/20` is an internally consistent count of shortage-flagged occupations in two broad industry top-ten lists. It must not be presented as the share of Motoring CME occupations in shortage. The official Other Services division includes automotive repair as well as beauty, religious and other unrelated services. All 20 Motoring review rows carry a HOLD status for this sector share.
- The other sector top-ten lists are broad-division workforce proxies. Their occupation presence and shortage counts are contextual; they do not establish occupation employment, vacancy counts or shortage rates within CMEs.
- The same Financial and Insurance Services top-ten list appears under Financial Services and Health Insurance and forms part of Motoring's composite. Repetition across CME labels does not independently establish demand across different CME organisations.
- Code `2254` has a partial ANZSCO correspondence with mixed official 2022 ratings (`2254` NS; mapped `2341` S). The classmate's positive shortage flag must not be attributed to the whole v1.3 Technical Sales Representatives group.
- Code `7211` has official national rating R (regional shortage). Preserve that category rather than describing it as general national S.
- The classmate shortage columns were preserved in the review CSVs. This phase verified link-list provenance and internal consistency; it did not independently revalidate every shortage rating or CME employment relationship.

## Phase decision

Use the 60-row review CSV as the reference for occupation-to-broad-industry provenance and evidence limits. Keep Motoring's `5/20` out of final Q1 comparisons. Any later sector-state analysis must distinguish JSA division-wide workforce signals from measured CME organisation or vacancy data.
