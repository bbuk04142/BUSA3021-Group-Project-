import csv
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]
q1_path = external / "outputs/prepared/phase4_4_q1_sector_state_context.csv"
nme_path = repo / "persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv"

def load(path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

def number(value):
    if value is None or str(value).strip() == "":
        return None
    try:
        return Decimal(str(value).strip().replace(",", ""))
    except InvalidOperation:
        raise ValueError(f"Non-numeric value: {value!r}")

q1 = load(q1_path)
nme = load(nme_path)
issues = []
indexes = {}

for row in nme:
    key = (row["Record_Level"], row["Industry"], row["State"], row["Metric"])
    if key in indexes:
        issues.append(f"Duplicate NME key: {key}")
    indexes[key] = row

checks = (
    ("Industry", "CME_Sector", "Total_CME_Organisations",
     "Team_Q1_Context_Sector_National_CME_Organisations"),
    ("Industry", "CME_Sector", "Combined_Turnover_AUD",
     "Team_Q1_Context_Sector_National_Turnover_AUD"),
    ("Industry", "CME_Sector", "Combined_Assets_AUD",
     "Team_Q1_Context_Sector_National_Assets_AUD"),
    ("Industry", "CME_Sector", "Direct_Employment",
     "Team_Q1_Context_Sector_National_Direct_Employment"),
    ("State", "State", "Total_CME_Organisations",
     "Team_Q1_Context_State_All_CME_Organisations"),
    ("State", "State", "Combined_Turnover_AUD",
     "Team_Q1_Context_State_All_CME_Turnover_AUD"),
    ("State", "State", "Direct_Employment",
     "Team_Q1_Context_State_All_CME_Direct_Employment"),
)

counts = Counter()
for row in q1:
    sector, state = row["CME_Sector"], row["State"]
    for level, key_field, metric, q1_field in checks:
        key = (
            level,
            sector if key_field == "CME_Sector" else "",
            state if key_field == "State" else "",
            metric,
        )
        source = indexes.get(key)
        if source is None:
            issues.append(f"Missing NME record: {sector} | {state} | {metric}")
            continue
        actual, expected = number(row[q1_field]), number(source["Value"])
        if actual != expected:
            issues.append(
                f"Mismatch: {sector} | {state} | {q1_field} "
                f"Q1={actual} NME={expected} ({source['Record_ID']})"
            )
        else:
            counts[level] += 1

    key = ("State x Industry", sector, state, "Top100_State_Industry_Turnover_AUD")
    source = indexes.get(key)
    for field in (
        "Team_Q1_State_Top100_Sector_State_Turnover_AUD",
        "Team_Q1_Context_Top100_Sector_State_Turnover_AUD",
    ):
        actual = number(row[field])
        expected = number(source["Value"]) if source else None
        if actual != expected:
            issues.append(
                f"Top100 mismatch: {sector} | {state} | {field} "
                f"Q1={actual} NME={expected}"
            )
        else:
            counts["Top100 field matches"] += 1
    counts["Top100 reported" if source else "Top100 not reported"] += 1

print(f"Q1 ROWS: {len(q1)}")
print(f"NME RECORDS: {len(nme)}")
print(f"NME UNIQUE INDEX KEYS: {len(indexes)}")
for label in (
    "Industry",
    "State",
    "Top100 reported",
    "Top100 not reported",
    "Top100 field matches",
):
    print(f"{label}: {counts[label]}")
print(f"ISSUES: {len(issues)}")
for issue in issues[:30]:
    print(f"  {issue}")

if issues:
    raise ValueError("Q1-to-NME value validation failed")
