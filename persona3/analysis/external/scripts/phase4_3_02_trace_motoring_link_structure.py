from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
path = external / "raw_classmate_provided" / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
sheet = "Q1 Detail"

preview = pd.read_excel(path, sheet_name=sheet, header=None, nrows=12)
header_index = None
for index, row in preview.iterrows():
    values = {str(value).strip() for value in row.dropna()}
    if "CME_Sector" in values and "State" in values:
        header_index = index
        break
if header_index is None:
    raise ValueError("Could not identify the Q1 Detail header row.")

data = pd.read_excel(path, sheet_name=sheet, header=header_index)
data = data.dropna(how="all")
motoring = data.loc[
    data["CME_Sector"].astype(str).str.strip().eq("Motoring Services")
].copy()

print(f"HEADER EXCEL ROW: {header_index + 1}")
print(f"ALL DATA ROWS: {len(data)}")
print(f"MOTORING ROWS: {len(motoring)}")
print("COLUMNS:")
for index, column in enumerate(data.columns, start=1):
    print(f"  {index}: {column}")

print("\nMOTORING: DISTINCT VALUES IN MAPPING COLUMNS")
for column in data.columns:
    if any(term in str(column).lower() for term in
           ("anzsic", "mapping", "source", "major_group")):
        counts = motoring[column].fillna("<BLANK>").astype(str).value_counts()
        print(f"  {column}: {len(counts)} distinct")
        for value, count in counts.head(12).items():
            print(f"    {count} | {value[:110]}")

print("\nMOTORING: FIRST TWO ROWS, SELECTED FIELDS")
selected = [
    column for column in data.columns
    if any(term in str(column).lower() for term in
           ("sector", "state", "anzsic", "occupation", "mapping", "source"))
]
for _, row in motoring.head(2).iterrows():
    for column in selected[:18]:
        print(f"  {column}: {str(row[column])[:140]}")
    print("  ---")
