import csv
from collections import Counter
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]

q1_path = external / "outputs" / "prepared" / "phase4_4_q1_sector_state_context.csv"
nme_path = (
    repo
    / "persona3"
    / "analysis"
    / "NME_internal"
    / "final_delivery"
    / "NME_Persona3_Analysis_Master.csv"
)

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        return reader.fieldnames, list(reader)

q1_columns, q1 = read_csv(q1_path)
nme_columns, nme = read_csv(nme_path)

print(f"Q1 FILE: {q1_path.name} | rows={len(q1)}")
print(f"NME FILE: {nme_path.name} | rows={len(nme)}")
print("\nNME COLUMNS:")
for column in nme_columns:
    print(f"  {column}")

print("\nQ1 KEY VALUES:")
for column in ("CME_Sector", "State"):
    print(f"  {column}: {sorted({row[column] for row in q1})}")

print("\nNME RECORD LEVELS AND METRICS:")
for (level, metric), count in sorted(
    Counter(
        (row.get("Record_Level", ""), row.get("Metric", ""))
        for row in nme
    ).items()
):
    print(f"  {level!r} | {metric!r} | rows={count}")

print("\nNME INDUSTRY AND STATE VALUES BY RELEVANT LEVEL:")
for level in ("Industry", "State", "State x Industry"):
    rows = [row for row in nme if row.get("Record_Level") == level]
    print(f"  {level}: rows={len(rows)}")
    for column in ("Industry", "State"):
        if column in nme_columns:
            values = sorted({
                row[column].strip()
                for row in rows
                if row.get(column) and row[column].strip()
            })
            print(f"    {column}: {values}")

print("\nDIRECT SECTOR-STATE KEY CHECK:")
q1_keys = {(row["CME_Sector"], row["State"]) for row in q1}
nme_top100 = [
    row for row in nme
    if row.get("Record_Level") == "State x Industry"
    and row.get("Metric") == "Top100_State_Industry_Turnover_AUD"
]
nme_keys = {
    (row.get("Industry", ""), row.get("State", ""))
    for row in nme_top100
}
print(f"  Q1 keys: {len(q1_keys)}")
print(f"  NME Top 100 keys: {len(nme_keys)}")
print(f"  Directly matching keys: {len(q1_keys & nme_keys)}")
print(f"  NME keys without direct Q1 match: {sorted(nme_keys - q1_keys)}")

print("\nNME TOP 100 SOURCE RECORD EXAMPLES:")
for row in nme_top100[:5]:
    print(
        f"  {row.get('Record_ID', '<no Record_ID>')} | "
        f"industry={row.get('Industry')!r} | "
        f"state={row.get('State')!r} | "
        f"value={row.get('Value')!r}"
    )
