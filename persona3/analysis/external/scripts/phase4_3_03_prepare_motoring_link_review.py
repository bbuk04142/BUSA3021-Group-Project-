from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
workbook = external / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"
destination = external / "outputs" / "prepared" / "phase4_3_motoring_link_review.csv"

q2 = pd.read_excel(workbook, sheet_name="Q2_Occupations", header=3)
q2["ANZSCO_v13_Unit_Group"] = (
    q2["ANZSCO_v13_Unit_Group"].astype(str).str.strip()
)
motoring = q2.loc[
    q2["CME_Sectors"].fillna("").astype(str)
    .str.split(";")
    .apply(lambda names: "Motoring Services" in [name.strip() for name in names])
].copy()

official_lists = {
    "Other Services": {
        "codes": {
            "3212", "3911", "4511", "3232", "4518",
            "3611", "4521", "3421", "2722", "8115",
        },
        "url": (
            "https://www.jobsandskills.gov.au/data/"
            "occupation-and-industry-profiles/industries/other-services"
        ),
    },
    "Financial and Insurance Services": {
        "codes": {
            "2221", "2223", "5521", "5523", "5522",
            "2613", "2211", "1322", "2247", "1499",
        },
        "url": (
            "https://www.jobsandskills.gov.au/data/"
            "occupation-and-industry-profiles/industries/"
            "financial-and-insurance-services"
        ),
    },
}
all_official_codes = set().union(
    *(item["codes"] for item in official_lists.values())
)
team_codes = set(motoring["ANZSCO_v13_Unit_Group"])

if len(motoring) != 20 or len(team_codes) != 20:
    raise ValueError("Unexpected Motoring occupation count or duplicate codes.")
if team_codes != all_official_codes:
    raise ValueError(
        f"Official-list mismatch: team_only={sorted(team_codes - all_official_codes)}, "
        f"official_only={sorted(all_official_codes - team_codes)}"
    )

def source_division(code):
    matches = [
        name for name, details in official_lists.items()
        if code in details["codes"]
    ]
    if len(matches) != 1:
        raise ValueError(f"Expected one division source for code {code}: {matches}")
    return matches[0]

review = pd.DataFrame({
    "ANZSCO_v13_Unit_Group": motoring["ANZSCO_v13_Unit_Group"],
    "Occupation_v13": motoring["Occupation_v13"],
    "Classmate_National_In_Shortage": motoring["National_In_Shortage"],
    "Classmate_Jurisdictions_In_Shortage": motoring["Jurisdictions_In_Shortage"],
    "Classmate_CME_Sectors": motoring["CME_Sectors"],
})
review["JSA_Source_Division"] = review["ANZSCO_v13_Unit_Group"].map(
    source_division
)
review["JSA_Source_URL"] = review["JSA_Source_Division"].map(
    lambda name: official_lists[name]["url"]
)
review["JSA_Source_Grain"] = "ANZSIC division: top 10 employing occupations"
review["Official_Top10_Code_Match"] = True
review["Motoring_CME_Relevance_Status"] = (
    "NOT_ESTABLISHED_BY_DIVISION_TOP10"
)
review["Q1_Motoring_5_of_20_Use"] = (
    "HOLD: broad-division top occupations do not measure Motoring CME workforce"
)
review["Review_Note"] = review["JSA_Source_Division"].map({
    "Other Services": (
        "This division includes automotive repair alongside unrelated personal, "
        "beauty, religious and other services."
    ),
    "Financial and Insurance Services": (
        "This division includes banking, insurance and other financial activities; "
        "the top-ten list does not isolate motoring mutuals."
    ),
})

review = review.sort_values(
    ["JSA_Source_Division", "ANZSCO_v13_Unit_Group"]
).reset_index(drop=True)
destination.parent.mkdir(parents=True, exist_ok=True)
review.to_csv(destination, index=False, encoding="utf-8-sig")

print(f"OUTPUT: {destination}")
print(f"ROWS: {len(review)}")
print("SOURCE DIVISIONS:")
print(review["JSA_Source_Division"].value_counts().to_dict())
print("CLASSMATE NATIONAL SHORTAGE FLAGS:")
print(review.groupby("JSA_Source_Division")[
    "Classmate_National_In_Shortage"
].sum().to_dict())
print("OFFICIAL TOP-10 CODE MISMATCHES: 0")
print("Q1 MOTORING AGGREGATE USE: HOLD")
print(f"FILE SIZE: {destination.stat().st_size:,} bytes")
