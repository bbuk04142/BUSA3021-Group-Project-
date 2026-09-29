from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
workbook = external / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"

q1 = pd.read_excel(workbook, sheet_name="Q1_Sector", header=3)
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

print(f"Q1 SECTOR ROWS: {len(q1)}")
print(f"Q2 OCCUPATION ROWS: {len(q2)}")
print(f"SECTOR-OCCUPATION LINKS: {len(links)}")

print("\nQ1 COUNTS VERSUS Q2 LINKED OCCUPATIONS")
for _, sector in q1.iterrows():
    name = str(sector["CME_Sector"]).strip()
    subset = links.loc[links["CME_Sector"].eq(name)]
    national = subset["National_In_Shortage"].eq(True).sum()
    any_state = subset["Jurisdictions_In_Shortage"].fillna(0).gt(0).sum()
    print(
        f"{name} | Q1_top_groups={sector['Top_Occupation_Groups_Count']}"
        f" | Q2_links={len(subset)}"
        f" | Q1_national_shortage={sector['Top_Occupation_Groups_National_Shortage']}"
        f" | Q2_national_flags={national}"
        f" | Q1_any_state_shortage={sector['Top_Occupation_Groups_Any_State_Shortage']}"
        f" | Q2_any_state_flags={any_state}"
        f" | mapping={sector['Mapping_Confidence']}"
    )

print("\nMOTORING: ALL LINKED OCCUPATIONS")
motoring = links.loc[
    links["CME_Sector"].eq("Motoring Services")
].sort_values("ANZSCO_v13_Unit_Group")
for _, row in motoring.iterrows():
    print(
        f"{row['ANZSCO_v13_Unit_Group']} | {row['Occupation_v13']}"
        f" | national_shortage={row['National_In_Shortage']}"
        f" | states_in_shortage={row['Jurisdictions_In_Shortage']}"
        f" | all_linked_sectors={row['CME_Sectors']}"
    )

print("\nNATIONALLY SHORTAGE-FLAGGED OCCUPATIONS: ALL SECTOR LINKS")
shortage = links.loc[links["National_In_Shortage"].eq(True)].sort_values(
    ["CME_Sector", "ANZSCO_v13_Unit_Group"]
)
for _, row in shortage.iterrows():
    print(
        f"{row['CME_Sector']} | {row['ANZSCO_v13_Unit_Group']}"
        f" | {row['Occupation_v13']}"
        f" | states={row['Jurisdictions_In_Shortage']}"
        f" | crosswalk={row['Crosswalk_Type']}/{row['Crosswalk_Confidence']}"
    )
