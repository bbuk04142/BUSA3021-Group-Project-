import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.stdout.reconfigure(errors="backslashreplace")

external = Path(__file__).resolve().parents[1]
persona = external.parents[1]
master = persona / "analysis" / "WCM_internal" / "final_delivery" / "WCM_Persona3_Analysis_Master.csv"
brief = persona / "analysis" / "WCM_internal" / "final_delivery" / "WCM_Persona3_Team_Brief.md"

with master.open("r", encoding="utf-8-sig", newline="") as handle:
    rows = list(csv.DictReader(handle))

print(f"MASTER ROWS: {len(rows)}")
for field in [
    "Record_Level", "Country", "Metric", "Ranking_Coverage",
    "Population_Scope", "Relevant_Questions"
]:
    counts = Counter((row.get(field) or "<BLANK>").strip() for row in rows)
    print(f"\n{field}: {len(counts)} distinct value(s)")
    for value, count in counts.most_common(20):
        print(f"  {count} | {value[:170]}")

australian = [row for row in rows if (row.get("Country") or "").strip().lower() == "australia"]
print(f"\nAUSTRALIAN-COUNTRY ROWS: {len(australian)}")
by_org = defaultdict(list)
for row in australian:
    by_org[row.get("Organisation_Name") or "<BLANK>"].append(row)

print(f"AUSTRALIAN ORGANISATIONS: {len(by_org)}")
for name, org_rows in sorted(by_org.items()):
    print(f"  ORGANISATION: {name} | records={len(org_rows)}")
    for row in org_rows:
        print(
            f"    {row.get('Analysis_Record_ID')} | {row.get('Metric')}={row.get('Value')} "
            f"{row.get('Unit')} | period={row.get('Measure_Period')} "
            f"| page={row.get('Source_PDF_Page')}"
        )

print("\nWCM TEAM BRIEF:")
for number, line in enumerate(brief.read_text(encoding="utf-8-sig").splitlines(), 1):
    if line.strip():
        print(f"  L{number}: {line[:230]}")
