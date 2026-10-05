import csv
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]
q3_path = external / "outputs/prepared/phase5_3_q3_candidate_state_nme_trace.csv"
nme_path = repo / "persona3/analysis/NME_internal/final_delivery/NME_Persona3_Analysis_Master.csv"

def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))

def number(value):
    text = str(value).strip()
    if text.lower() in {"", "nan", "none", "null"}:
        return None
    try:
        result = Decimal(text)
    except InvalidOperation:
        raise ValueError(f"Invalid numeric value: {value!r}")
    if not result.is_finite():
        raise ValueError(f"Non-finite numeric value: {value!r}")
    return result

q3 = read_csv(q3_path)
nme = read_csv(nme_path)

index = {}
for row in nme:
    if (
        row["Record_Level"] == "State x Industry"
        and row["Metric"] == "Top100_State_Industry_Turnover_AUD"
    ):
        key = (row["Industry"], row["State"])
        if key in index:
            raise ValueError(f"Duplicate NME Top 100 key: {key}")
        if number(row["Value"]) is None:
            raise ValueError(f"Missing reported NME value: {key}")
        index[key] = row

seen = set()
issues = []
coverage = Counter()
value_checks = 0
count_checks = 0
source_links = 0
examples = []

for row in q3:
    key = (row["ANZSCO_v13_Unit_Group"], row["State"])
    if key in seen:
        raise ValueError(f"Duplicate Q3 key: {key}")
    seen.add(key)

    sectors = [
        item.strip() for item in row["CME_Sectors"].split(";")
        if item.strip()
    ]
    if not sectors or len(sectors) != len(set(sectors)):
        raise ValueError(f"Invalid candidate sector list: {key}")

    records = []
    missing_sectors = []
    for sector in sectors:
        record = index.get((sector, row["State"]))
        if record is None:
            missing_sectors.append(sector)
        else:
            records.append(record)

    source_links += len(records)
    team_count = number(row["Reported_Candidate_Sectors_with_Top100_Turnover"])
    count_checks += 1
    if team_count != Decimal(len(records)):
        issues.append(
            f"{key}: reported-sector count={team_count}; NME={len(records)}"
        )

    team_value = number(row["Reported_Top100_Candidate_Sector_State_Turnover_AUD"])
    if records:
        reported_sum = sum(
            (number(record["Value"]) for record in records), Decimal(0)
        )
        value_checks += 1
        if team_value is None or abs(team_value - reported_sum) > Decimal("0.01"):
            issues.append(
                f"{key}: team turnover={team_value}; reported NME sum={reported_sum}"
            )
        status = (
            "ALL_CANDIDATE_SECTORS_REPORTED_TOP100_ONLY"
            if not missing_sectors
            else "PARTIAL_CANDIDATE_SECTOR_REPORTING_TOP100_ONLY"
        )
    else:
        reported_sum = None
        status = "NO_REPORTED_TOP100_CONTEXT"
        if team_value is not None and team_value != 0:
            issues.append(
                f"{key}: turnover={team_value} but no matching NME record"
            )

    coverage[status] += 1

    if row["ANZSCO_v13_Unit_Group"] == "7331":
        examples.append(
            (
                row["State"],
                team_value,
                reported_sum,
                status,
                "; ".join(record["Record_ID"] for record in records),
                "; ".join(missing_sectors),
            )
        )

if len(q3) != 88 or len(seen) != 88:
    issues.append(f"Expected 88 unique Q3 rows; found {len(q3)}/{len(seen)}")

print(f"Q3 ROWS: {len(q3)}")
print(f"NME TOP100 SECTOR-STATE RECORDS: {len(index)}")
print(f"REPORTED-SECTOR COUNT COMPARISONS: {count_checks}")
print(f"REPORTED TURNOVER SUM COMPARISONS: {value_checks}")
print(f"NME SOURCE LINKS CHECKED INCLUDING REPEATS: {source_links}")
print(f"REPORTING COVERAGE: {dict(coverage)}")

print("TRUCK DRIVER CANDIDATE-SECTOR CONTEXT:")
for state, team_value, reported_sum, status, ids, missing in examples:
    print(
        f"  {state} | team={team_value} | reported_NME_sum={reported_sum} "
        f"| status={status} | source_ids={ids or '<none>'} "
        f"| unreported_sectors={missing or '<none>'}"
    )

print(
    "BOUNDARY: A reported sum covers matching NME Top 100 records only. "
    "Unreported sectors remain unknown. A team zero where no source record "
    "exists must not be interpreted as observed zero turnover."
)
print(f"ISSUES: {len(issues)}")
for issue in issues[:20]:
    print(f"  {issue}")

if issues:
    raise ValueError("Q3 Top 100 context comparison requires review")
