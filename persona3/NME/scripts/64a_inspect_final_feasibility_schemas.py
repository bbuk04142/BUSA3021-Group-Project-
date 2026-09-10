from pathlib import Path
import pandas as pd

ROOT = Path("persona3/NME/feasibility")

FILES = {
    "Q1": ROOT / "05c_q1_final_feasibility.csv",
    "Q2": ROOT / "05f_q2_final_feasibility.csv",
    "Q3": ROOT / "05i_q3_final_feasibility.csv",
}

print()
print("=" * 90)
print("STEP 5D DEBUG — FINAL FEASIBILITY FILE SCHEMA INSPECTION")
print("=" * 90)

for qid, path in FILES.items():

    print()
    print("=" * 90)
    print(qid, "—", path.name)
    print("=" * 90)

    if not path.exists():
        print("FILE NOT FOUND")
        continue

    df = pd.read_csv(path)

    print()
    print("Rows:", len(df))
    print("Columns:", len(df.columns))

    print()
    print("COLUMN NAMES:")
    for i, col in enumerate(df.columns, start=1):
        print(f"{i:02d}. {repr(col)}")

    if len(df) > 0:
        print()
        print("FIRST ROW VALUES:")
        for col in df.columns:
            value = df.iloc[0][col]
            print(f"{repr(col)} = {repr(value)}")

print()
print("=" * 90)
print("INSPECTION COMPLETE")
print("=" * 90)
