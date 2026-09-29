from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
workbook = external / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"
destination = external / "outputs" / "prepared" / "phase4_3_sector_occupation_link_review.csv"

official = {
    "Agriculture, Forestry and Fishing": {
        "codes": {
            "1213", "1212", "1214", "8412", "8415",
            "7211", "5512", "8419", "8414", "7331",
        },
        "url": "https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/agriculture-forestry-and-fishing",
    },
    "Wholesale Trade": {
        "codes": {
            "7411", "5911", "6113", "1311", "6211",
            "1333", "7213", "2254", "1421", "7331",
        },
        "url": "https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/wholesale-trade",
    },
    "Financial and Insurance Services": {
        "codes": {
            "2221", "2223", "5521", "5523", "5522",
            "2613", "2211", "1322", "2247", "1499",
        },
        "url": "https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/financial-and-insurance-services",
    },
    "Other Services": {
        "codes": {
            "3212", "3911", "4511", "3232", "4518",
            "3611", "4521", "3421", "2722", "8115",
        },
        "url": "https://www.jobsandskills.gov.au/data/occupation-and-industry-profiles/industries/other-services",
    },
}
sector_divisions = {
    "Agribusiness and Fisheries": ["Agriculture, Forestry and Fishing"],
    "Wholesaling and Purchasing Services": ["Wholesale Trade"],
    "Financial Services": ["Financial and Insurance Services"],
    "Health Insurance": ["Financial and Insurance Services"],
    "Motoring Services": [
        "Financial and Insurance Services", "Other Services"
    ],
}

q2 = pd.read_excel(workbook, sheet_name="Q2_Occupations", header=3)
q2["ANZSCO_v13_Unit_Group"] = (
    q2["ANZSCO_v13_Unit_Group"].astype(str).str.strip()
)
q2["CME_Sectors"] = q2["CME_Sectors"].fillna("").astype(str)

links = q2.assign(
    CME_Sector=q2["CME_Sectors"].str.split(";")
).explode("CME_Sector")
links["CME_Sector"] = links["CME_Sector"].astype(str).str.strip()
links = links.loc[links["CME_Sector"].ne("")].copy()

if len(q2) != 39 or len(links) != 60:
    raise ValueError(f"Unexpected Q2 or link count: {len(q2)}, {len(links)}")
if links.duplicated(["CME_Sector", "ANZSCO_v13_Unit_Group"]).any():
    raise ValueError("Duplicate sector-occupation link.")
if set(links["CME_Sector"]) != set(sector_divisions):
    raise ValueError("Unexpected CME sector.")

def identify_division(row):
    code = row["ANZSCO_v13_Unit_Group"]
    sector = row["CME_Sector"]
    matches = [
        name for name in sector_divisions[sector]
        if code in official[name]["codes"]
    ]
    if len(matches) != 1:
        raise ValueError(
            f"Official top-ten match must be unique: {sector}, {code}, {matches}"
        )
    return matches[0]

links["JSA_Source_Division"] = links.apply(identify_division, axis=1)
links["JSA_Source_URL"] = links["JSA_Source_Division"].map(
    lambda name: official[name]["url"]
)
links["JSA_Source_Grain"] = (
    "ANZSIC division; top ten occupations across all employers"
)
links["Official_Top10_Code_Match"] = True
links["CME_Employment_Link_Status"] = (
    "NOT_MEASURED: division-level presence does not prove CME employment"
)
links["Sector_Share_Use"] = links["CME_Sector"].map(
    lambda sector: (
        "HOLD: Motoring 5/20 combines two broad divisions"
        if sector == "Motoring Services"
        else "BROAD_DIVISION_PROXY_ONLY: not a CME shortage share"
    )
)
links["Classification_Note"] = links["ANZSCO_v13_Unit_Group"].map({
    "2254": (
        "Official 2022 mapped ratings include NS for 2254 and S for 2341; "
        "do not assign S to all Technical Sales Representatives."
    ),
    "7211": (
        "Official national rating is R (regional shortage); preserve this category."
    ),
}).fillna("")
links["Shared_Division_Note"] = links["JSA_Source_Division"].map({
    "Financial and Insurance Services": (
        "The same division-level top-ten list is used for Financial Services "
        "and Health Insurance, and also for part of Motoring Services."
    ),
}).fillna("")

columns = [
    "CME_Sector",
    "ANZSCO_v13_Unit_Group",
    "Occupation_v13",
    "Classmate_National_In_Shortage",
    "Classmate_Jurisdictions_In_Shortage",
    "JSA_Source_Division",
    "JSA_Source_URL",
    "JSA_Source_Grain",
    "Official_Top10_Code_Match",
    "CME_Employment_Link_Status",
    "Sector_Share_Use",
    "Classification_Note",
    "Shared_Division_Note",
]
links = links.rename(columns={
    "National_In_Shortage": "Classmate_National_In_Shortage",
    "Jurisdictions_In_Shortage": "Classmate_Jurisdictions_In_Shortage",
})
review = links[columns].sort_values(
    ["CME_Sector", "JSA_Source_Division", "ANZSCO_v13_Unit_Group"]
).reset_index(drop=True)

expected = {
    "Agribusiness and Fisheries": 10,
    "Wholesaling and Purchasing Services": 10,
    "Financial Services": 10,
    "Health Insurance": 10,
    "Motoring Services": 20,
}
if review["CME_Sector"].value_counts().to_dict() != expected:
    raise ValueError("Unexpected sector link counts.")

destination.parent.mkdir(parents=True, exist_ok=True)
review.to_csv(destination, index=False, encoding="utf-8-sig")

print(f"OUTPUT: {destination}")
print(f"ROWS: {len(review)}")
print(f"UNIQUE OCCUPATIONS: {review['ANZSCO_v13_Unit_Group'].nunique()}")
print("LINKS BY CME SECTOR:")
print(review["CME_Sector"].value_counts().to_dict())
print("LINKS BY JSA SOURCE DIVISION:")
print(review["JSA_Source_Division"].value_counts().to_dict())
print("OFFICIAL TOP-10 CODE MISMATCHES: 0")
print("MOTORING SECTOR SHARE: HOLD")
print(f"FILE SIZE: {destination.stat().st_size:,} bytes")
