import hashlib
from collections import Counter
from decimal import Decimal
from pathlib import Path

import pandas as pd

repo = Path(__file__).resolve().parents[5]
source = (
    repo / "persona3/analysis/integrated/final_delivery"
    / "Persona3_Q2_Occupation_Summary.csv"
)

before = hashlib.sha256(source.read_bytes()).hexdigest()
df = pd.read_csv(
    source, encoding="utf-8-sig", dtype=str, keep_default_na=False
)

required = [
    "ANZSCO_v13_Unit_Group",
    "Occupation_v13",
    "Linked_CME_Sector_Count",
    "Linked_CME_Sectors",
    "Shortage_Interpretation_Status",
    "Team_Driver",
    "Team_Driver_Status",
    "National_Growth_2025_2035",
    "National_IVI_Match_Status",
    "Crosswalk_Type_Classmate",
    "Crosswalk_Confidence_Classmate",
    "Classification_Review_Note",
    "CME_Employment_Link_Status",
]
missing = sorted(set(required) - set(df.columns))
if missing:
    raise ValueError(f"Missing columns: {missing}")
if len(df) != 39 or df["ANZSCO_v13_Unit_Group"].duplicated().any():
    raise ValueError("Unexpected occupation count or duplicate codes")

sector_counts = {}
growth_available = 0

for row in df.to_dict("records"):
    code = row["ANZSCO_v13_Unit_Group"]
    sectors = [
        value.strip()
        for value in row["Linked_CME_Sectors"].split(";")
        if value.strip()
    ]
    count = int(row["Linked_CME_Sector_Count"])
    if len(sectors) != len(set(sectors)) or len(sectors) != count:
        raise ValueError(f"Sector count/list mismatch: {code}")
    sector_counts[code] = count

    growth = row["National_Growth_2025_2035"].strip()
    if growth:
        value = Decimal(growth)
        if not value.is_finite() or value < -1:
            raise ValueError(f"Invalid growth fraction: {code}")
        growth_available += 1

print(f"Q2 OCCUPATIONS: {len(df)}")
print(
    "LINKED SECTOR COUNT DISTRIBUTION: "
    f"{dict(sorted(Counter(sector_counts.values()).items()))}"
)
print(
    "OFFICIAL INTERPRETATION STATUS: "
    f"{df['Shortage_Interpretation_Status'].value_counts().to_dict()}"
)
print(
    "TEAM DRIVER STATUS: "
    f"{df['Team_Driver_Status'].value_counts().to_dict()}"
)
print(f"AVAILABLE NATIONAL GROWTH VALUES: {growth_available}/{len(df)}")
print(
    "NATIONAL IVI STATUS: "
    f"{df['National_IVI_Match_Status'].value_counts().to_dict()}"
)

review_statuses = {
    "OFFICIAL_SHORTAGE_S",
    "REGIONAL_SHORTAGE_R",
    "MIXED_MAPPED_RATINGS_HOLD",
}

print("\nOCCUPATIONS WITH MULTIPLE SECTOR LINKS OR S/R/MIXED INTERPRETATION")
for row in df.to_dict("records"):
    code = row["ANZSCO_v13_Unit_Group"]
    if (
        sector_counts[code] <= 1
        and row["Shortage_Interpretation_Status"] not in review_statuses
    ):
        continue

    growth = row["National_Growth_2025_2035"].strip()
    displayed_growth = (
        f"{Decimal(growth):.2%}" if growth else "NOT_AVAILABLE"
    )
    driver = row["Team_Driver"].strip() or "<blank>"

    print(
        f"  {code} | {row['Occupation_v13']} "
        f"| sectors={sector_counts[code]} "
        f"| rating={row['Shortage_Interpretation_Status']} "
        f"| driver={driver!r} "
        f"| driver_status={row['Team_Driver_Status']} "
        f"| national_growth_2025_2035={displayed_growth}"
    )

print("\nDRIVER LABELS BY OFFICIAL INTERPRETATION")
for status, group in df.groupby("Shortage_Interpretation_Status", sort=True):
    labels = group["Team_Driver"].replace("", "<blank>").value_counts().to_dict()
    print(f"  {status}: {labels}")

print("\nCLASSIFICATION REVIEW NOTES")
for row in df.to_dict("records"):
    note = row["Classification_Review_Note"].strip()
    if note:
        print(f"  {row['ANZSCO_v13_Unit_Group']}: {note}")

print("\nCME EMPLOYMENT LINK STATUS")
for value in sorted(df["CME_Employment_Link_Status"].unique()):
    print(f"  {value}")

if hashlib.sha256(source.read_bytes()).hexdigest() != before:
    raise ValueError("Source file changed")

print("\nSOURCE FILES CHANGED: 0")
print("STRUCTURAL ISSUES: 0")
print("Q2 INPUT PROFILE: PASSED")
print(
    "BOUNDARY: Driver labels are retained evidence, not verified CME-specific causes. "
    "Uncertain or blank drivers do not justify a specific intervention."
)
print(
    "NEXT: Distinguish shared shortage investigation candidates, "
    "monitoring occupations and classification holds without inventing a severity score."
)
