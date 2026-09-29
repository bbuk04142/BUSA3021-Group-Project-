import csv
from collections import Counter
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]
q3_path = external / "outputs/prepared/phase4_5_q3_candidate_state_ivi.csv"
nme_path = repo / "persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv"

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

q3 = read_csv(q3_path)
nme = read_csv(nme_path)

nme_industry_org = {
    row["Industry"]: row
    for row in nme
    if row["Record_Level"] == "Industry"
    and row["Metric"] == "Total_CME_Organisations"
}
nme_state_org = {
    row["State"]: row
    for row in nme
    if row["Record_Level"] == "State"
    and row["Metric"] == "Total_CME_Organisations"
}

candidates = {}
for row in q3:
    code = row["ANZSCO_v13_Unit_Group"]
    candidates.setdefault(code, row)

print(f"Q3 ROWS: {len(q3)}")
print(f"Q3 DISTINCT OCCUPATIONS: {len(candidates)}")
print(f"Q3 STATES: {sorted({row['State'] for row in q3})}")
print(f"NME NATIONAL SECTOR ORGANISATION RECORDS: {len(nme_industry_org)}")
print(f"NME ALL-SECTOR STATE ORGANISATION RECORDS: {len(nme_state_org)}")

print("\nCANDIDATE SECTOR CONTEXT:")
for code, row in candidates.items():
    sectors = [part.strip() for part in row["CME_Sectors"].split(";") if part.strip()]
    source_records = [nme_industry_org.get(sector) for sector in sectors]
    missing = [sector for sector, record in zip(sectors, source_records) if record is None]
    print(
        f"  {code} | {row['Occupation_Group']} | "
        f"tier={row['Candidate_Tier']} | sectors={sectors}"
    )
    print(
        "    national sector organisation records: "
        + "; ".join(
            f"{record['Industry']}={record['Value']} ({record['Record_ID']})"
            for record in source_records if record
        )
    )
    print(
        f"    team potential exposure context="
        f"{row['Potentially_Exposed_CME_Organisations_Context']!r} | "
        f"missing NME sectors={missing}"
    )

print("\nTRUCK DRIVER STATE CONTEXT:")
for row in q3:
    if row["ANZSCO_v13_Unit_Group"] != "7331":
        continue
    state_record = nme_state_org.get(row["State"])
    print(
        f"  {row['State']} | Q3 all-sector state orgs="
        f"{row['State_All_CME_Organisations']} | "
        f"NME={state_record['Value'] if state_record else 'MISSING'} "
        f"({state_record['Record_ID'] if state_record else 'NO ID'}) | "
        f"Q3 potential context="
        f"{row['Potentially_Exposed_CME_Organisations_Context']}"
    )

print("\nQ3 CONTEXT VALUE FREQUENCY:")
for column in (
    "Potentially_Exposed_CME_Organisations_Context",
    "Candidate_Sector_Count",
    "Candidate_Tier",
):
    print(f"  {column}: {dict(Counter(row[column] for row in q3))}")

print(
    "\nBOUNDARY: NME industry totals are national sector counts; "
    "NME state totals cover all CME sectors. Neither identifies organisations "
    "employing a candidate occupation within a particular state."
)
