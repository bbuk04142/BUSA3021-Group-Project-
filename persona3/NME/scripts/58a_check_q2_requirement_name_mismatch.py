from pathlib import Path
import pandas as pd

ROOT = Path("persona3/NME")

step2 = pd.read_csv(
    ROOT / "feasibility" / "02_persona3_data_requirements.csv"
)

step3 = pd.read_csv(
    ROOT / "feasibility" / "03_nme_granularity_audit.csv"
)

q2_ids = [
    "R08",
    "R09",
    "R11",
    "R12",
    "R15",
    "R16",
    "R17",
    "R18",
    "R21",
]

print()
print("=" * 78)
print("Q2 STEP 2 ↔ STEP 3 REQUIREMENT NAME CHECK")
print("=" * 78)

all_pass = True

for rid in q2_ids:

    s2 = step2.loc[
        step2["Requirement_ID"] == rid,
        "Requirement"
    ].iloc[0]

    s3 = step3.loc[
        step3["Requirement_ID"] == rid,
        "Requirement"
    ].iloc[0]

    match = str(s2).strip() == str(s3).strip()

    if not match:
        all_pass = False

    print()
    print(rid)
    print("Step 2 :", repr(str(s2)))
    print("Step 3 :", repr(str(s3)))
    print("Match  :", "PASS" if match else "FAIL")

print()
print("=" * 78)
print(
    "OVERALL:",
    "PASS" if all_pass else "FAIL"
)
print("=" * 78)
