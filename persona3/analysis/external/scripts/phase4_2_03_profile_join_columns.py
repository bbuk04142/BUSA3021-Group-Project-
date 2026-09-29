from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
team_file = external / "raw_classmate_provided" / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
ivi_file = external / "outputs" / "prepared" / "phase4_1_ivi_occupation_state.csv"

q2 = pd.read_excel(team_file, sheet_name="Q2 Occupation State", header=3)
ivi = pd.read_csv(ivi_file, dtype={"ANZSCO_v13_Unit_Group": str})

print("Q2 OCCUPATION STATE COLUMNS")
for index, column in enumerate(q2.columns, start=1):
    print(f"  {index}: {column}")

print("\nPREPARED IVI COLUMNS")
for index, column in enumerate(ivi.columns, start=1):
    print(f"  {index}: {column}")

print("\nROW COUNTS")
print(f"  Q2: {len(q2)}")
print(f"  IVI: {len(ivi)}")
