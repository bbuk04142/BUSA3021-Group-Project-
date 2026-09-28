import csv
from collections import defaultdict
from pathlib import Path

external = Path(__file__).resolve().parents[1]
csv_path = (
    external / "outputs" / "prepared"
    / "phase4_1_ivi_occupation_state.csv"
)
fields = {
    "2025-08": "IVI_3Month_Average_2025_08",
    "2026-07": "IVI_3Month_Average_2026_07",
    "2026-08": "IVI_3Month_Average_2026_08",
}
states = {"NSW", "VIC", "QLD", "SA", "WA", "TAS", "NT", "ACT"}

with csv_path.open(newline="", encoding="utf-8-sig") as source:
    rows = list(csv.DictReader(source))

by_code = defaultdict(dict)
for row in rows:
    code = row["ANZSCO_v13_Unit_Group"]
    region = row["Region"]
    if region in by_code[code]:
        raise ValueError(f"Duplicate code-region key: {code}, {region}")
    by_code[code][region] = row

unmatched = []
zero_baselines = []
national_differences = []
exact_national_matches = 0
comparisons = 0

for code, regions in sorted(by_code.items()):
    national = regions.get("AUST")
    if national is None:
        raise ValueError(f"Australia row missing: {code}")

    if national["IVI_Match_Status"] != "MATCHED":
        unmatched.append(code)
        continue

    if set(regions) != states | {"AUST"}:
        raise ValueError(f"Regional rows incomplete: {code}")

    for date, field in fields.items():
        national_value = float(national[field])
        state_values = [float(regions[state][field]) for state in states]
        state_sum = sum(state_values)
        difference = national_value - state_sum
        comparisons += 1

        if abs(difference) <= 0.0001:
            exact_national_matches += 1
        else:
            national_differences.append(
                (code, date, national_value, state_sum, difference)
            )

    for region, row in regions.items():
        baseline = float(row[fields["2025-08"]])
        if baseline == 0:
            zero_baselines.append((code, region))
        for date, field in fields.items():
            if row[field] == "":
                raise ValueError(
                    f"Matched row has missing value: {code}, {region}, {date}"
                )

print(f"OCCUPATION CODES: {len(by_code)}")
print(f"UNMATCHED CODES: {unmatched}")
print(f"NATIONAL-VERSUS-STATE-SUM COMPARISONS: {comparisons}")
print(f"MATCHES WITHIN 0.0001: {exact_national_matches}")
print(f"NONMATCHES: {len(national_differences)}")
print("LARGEST ABSOLUTE NATIONAL-STATE DIFFERENCES:")
for code, date, national_value, state_sum, difference in sorted(
    national_differences,
    key=lambda item: abs(item[4]),
    reverse=True,
)[:10]:
    print(
        f"  {code} | {date} | AUST={national_value:.5f} "
        f"| eight_state_sum={state_sum:.5f} "
        f"| AUST_minus_sum={difference:.5f}"
    )

print(f"ZERO 2025-08 BASELINES: {len(zero_baselines)}")
for code, region in zero_baselines[:15]:
    print(f"  {code} | {region}")
if len(zero_baselines) > 15:
    print(f"  ... {len(zero_baselines) - 15} more")
