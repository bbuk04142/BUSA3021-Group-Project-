from pathlib import Path
import pandas as pd

external = Path(__file__).resolve().parents[1]
evidence_file = external / "raw_classmate_provided" / "Persona3_External_Workforce_Evidence.xlsx"
gap_file = external / "raw_classmate_provided" / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
q2_file = external / "outputs" / "prepared" / "phase4_2_q2_occupation_state_ivi.csv"
links_file = external / "outputs" / "prepared" / "phase4_3_sector_occupation_link_review.csv"

def read_table(path, sheet, required):
    preview = pd.read_excel(path, sheet_name=sheet, header=None, nrows=12)
    header = None
    for index, row in preview.iterrows():
        if set(required).issubset({str(value).strip() for value in row.dropna()}):
            header = index
            break
    if header is None:
        raise ValueError(f"Cannot identify header: {sheet}")
    data = pd.read_excel(path, sheet_name=sheet, header=header).dropna(how="all")
    print(f"{sheet}: header Excel row={header + 1}, data rows={len(data)}")
    return data

q1_state = read_table(
    evidence_file, "Q1_State", ["CME_Sector", "State"]
)
q1_context = read_table(
    gap_file, "Q1 Context", ["CME_Sector", "State"]
)
q2_state = pd.read_csv(q2_file, dtype={"ANZSCO_v13_Unit_Group": str})
links = pd.read_csv(links_file, dtype={"ANZSCO_v13_Unit_Group": str})

for data in (q1_state, q1_context, q2_state):
    data["State"] = data["State"].astype(str).str.strip()
for data in (q1_state, q1_context, links):
    data["CME_Sector"] = data["CME_Sector"].astype(str).str.strip()

key = ["CME_Sector", "State"]
state_keys = set(map(tuple, q1_state[key].to_numpy()))
context_keys = set(map(tuple, q1_context[key].to_numpy()))

print("\nQ1 KEY CHECK")
print(f"Q1_State unique keys: {q1_state[key].drop_duplicates().shape[0]}")
print(f"Q1 Context unique keys: {q1_context[key].drop_duplicates().shape[0]}")
print(f"Keys only in Q1_State: {len(state_keys - context_keys)}")
print(f"Keys only in Q1 Context: {len(context_keys - state_keys)}")
print(f"Sectors: {q1_state['CME_Sector'].nunique()}")
print(f"States and territories: {q1_state['State'].nunique()}")

print("\nQ1 ORGANISATION AND TURNOVER GRAIN")
print(
    "Q1 Context sector-state CME organisation values present: "
    f"{q1_context['Sector_State_CME_Organisation_Count'].notna().sum()}"
)
print(
    "Q1_State observed Top 100 sector-state turnover values: "
    f"{q1_state['Top100_Sector_State_Turnover_AUD'].notna().sum()}"
)
print(
    "Q1_State all-sector state CME organisation values present: "
    f"{q1_state['CME_Organisations'].notna().sum()}"
)

print("\nQ2 AND SECTOR-LINK GRAIN")
print(f"Q2 occupation-state rows: {len(q2_state)}")
print(f"Sector-occupation links: {len(links)}")
print(
    "Potential sector-occupation-state links at eight states: "
    f"{len(links) * 8}"
)
print("No IVI values have been added or summed into Q1 in this step.")
