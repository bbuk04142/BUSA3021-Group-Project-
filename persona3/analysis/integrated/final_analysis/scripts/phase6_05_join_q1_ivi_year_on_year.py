import hashlib
from pathlib import Path

import pandas as pd

repo = Path(__file__).resolve().parents[5]
analysis = repo / "persona3/analysis/integrated/final_analysis"

detail_path = (
    repo / "persona3/analysis/integrated/final_delivery"
    / "Persona3_Q1_Sector_Occupation_State_Detail.csv"
)
yoy_path = (
    analysis / "outputs/analysis/phase6_03_occupation_state_ivi_yoy.csv"
)
output = (
    analysis / "outputs/analysis/phase6_05_q1_detail_with_ivi_yoy.csv"
)

paths = [detail_path, yoy_path]
hashes_before = {
    path: hashlib.sha256(path.read_bytes()).hexdigest()
    for path in paths
}

def read_csv(path):
    return pd.read_csv(
        path, encoding="utf-8-sig",
        dtype=str, keep_default_na=False
    )

detail = read_csv(detail_path)
yoy = read_csv(yoy_path)
original_columns = list(detail.columns)

join_keys = ["ANZSCO_v13_Unit_Group", "State"]
detail_keys = ["CME_Sector"] + join_keys

added_columns = [
    "IVI_YoY_Absolute_Change_2025_08_to_2026_08",
    "IVI_YoY_Growth_Fraction_2025_08_to_2026_08",
    "IVI_YoY_Calculation_Status",
    "IVI_YoY_Use_Note",
]

shared_fields = [
    "IVI_3Month_Average_2025_08",
    "IVI_3Month_Average_2026_07",
    "IVI_3Month_Average_2026_08",
    "IVI_Match_Status",
]

for label, frame, required in [
    ("Q1 detail", detail, detail_keys + shared_fields),
    ("IVI change", yoy, join_keys + shared_fields + added_columns),
]:
    missing = sorted(set(required) - set(frame.columns))
    if missing:
        raise ValueError(f"{label}: missing columns {missing}")

if len(detail) != 480 or detail.duplicated(detail_keys).any():
    raise ValueError("Unexpected Q1 row count or duplicate sector-occupation-state keys")
if len(yoy) != 312 or yoy.duplicated(join_keys).any():
    raise ValueError("Unexpected IVI row count or duplicate occupation-state keys")

for label, frame, keys in [
    ("Q1", detail, detail_keys),
    ("IVI", yoy, join_keys),
]:
    if frame[keys].apply(lambda col: col.str.strip().eq("")).any().any():
        raise ValueError(f"{label}: blank keys")

if set(added_columns) & set(detail.columns):
    raise ValueError("Calculated columns already exist in the Q1 input")

detail_pair_set = set(
    detail[join_keys].itertuples(index=False, name=None)
)
yoy_pair_set = set(
    yoy[join_keys].itertuples(index=False, name=None)
)
if detail_pair_set != yoy_pair_set:
    raise ValueError("Q1 and IVI occupation-state key sets differ")

# Verify the underlying IVI evidence before attaching the calculations.
comparison = detail[join_keys + shared_fields].merge(
    yoy[join_keys + shared_fields],
    on=join_keys,
    how="left",
    validate="many_to_one",
    suffixes=("_q1", "_yoy"),
    indicator=True,
)

if not comparison["_merge"].eq("both").all():
    raise ValueError("Unmatched IVI comparison keys")

shared_cells_checked = 0
for field in shared_fields:
    left = comparison[f"{field}_q1"]
    right = comparison[f"{field}_yoy"]

    if field == "IVI_Match_Status":
        equal = left.eq(right)
    else:
        left_numeric = pd.to_numeric(
            left.replace("", float("nan")), errors="raise"
        )
        right_numeric = pd.to_numeric(
            right.replace("", float("nan")), errors="raise"
        )
        both_blank = left.eq("") & right.eq("")
        equal = both_blank | (
            left_numeric.notna()
            & right_numeric.notna()
            & (left_numeric - right_numeric).abs().le(1e-8)
        )

    if not equal.all():
        raise ValueError(f"Underlying IVI evidence differs: {field}")
    shared_cells_checked += len(comparison)

joined = detail.merge(
    yoy[join_keys + added_columns],
    on=join_keys,
    how="left",
    validate="many_to_one",
    sort=False,
    indicator=True,
)

if not joined["_merge"].eq("both").all():
    raise ValueError("Unmatched Q1 join keys")
joined = joined.drop(columns="_merge")

if len(joined) != len(detail) or joined.duplicated(detail_keys).any():
    raise ValueError("Join changed Q1 row count or unique keys")
if not joined[original_columns].equals(detail):
    raise ValueError("Join changed original Q1 fields or row order")
if joined[added_columns].isna().any().any():
    raise ValueError("Join produced unexpected missing fields")

joined.to_csv(output, index=False, encoding="utf-8-sig")
reloaded = read_csv(output)

if not reloaded.equals(joined):
    raise ValueError("CSV write/read mismatch")

# Check each attached field directly against its occupation-state source.
lookup = yoy.set_index(join_keys)
attached_cells_checked = 0
for row in reloaded.to_dict("records"):
    key = tuple(row[field] for field in join_keys)
    source_row = lookup.loc[key]
    for field in added_columns:
        if row[field] != source_row[field]:
            raise ValueError(f"Attached value mismatch: {key} | {field}")
        attached_cells_checked += 1

changed = [
    path.name for path in paths
    if hashlib.sha256(path.read_bytes()).hexdigest() != hashes_before[path]
]
if changed:
    raise ValueError(f"Input files changed: {changed}")

print(f"OUTPUT: {output}")
print(f"ROWS: {len(joined)}")
print(f"UNIQUE SECTOR-OCCUPATION-STATE KEYS: {len(joined.drop_duplicates(detail_keys))}")
print(f"ORIGINAL Q1 COLUMNS RETAINED: {len(original_columns)}")
print(f"ADDED COLUMNS: {len(added_columns)}")
print(f"TOTAL COLUMNS: {len(joined.columns)}")
print("UNMATCHED JOIN KEYS: 0")
print(f"UNDERLYING IVI CELLS COMPARED: {shared_cells_checked}")
print(f"ATTACHED CALCULATION FIELDS CHECKED: {attached_cells_checked}")
print(
    "CALCULATION STATUS, INCLUDING REPEATED SECTOR LINKS: "
    f"{joined['IVI_YoY_Calculation_Status'].value_counts().to_dict()}"
)
print(f"UNIQUE OCCUPATION-STATE PAIRS: {len(detail_pair_set)}")
print(
    "MOTORING HOLD ROWS: "
    f"{joined['Sector_Share_Use'].str.startswith('HOLD:').sum()}"
)
print("INPUT FILES CHANGED: 0")
print("ISSUES: 0")
print("Q1 IVI CHANGE JOIN: PASSED")
print(
    "BOUNDARY: IVI changes repeat across linked sectors. "
    "Do not sum across sectors or interpret them as CME-specific demand."
)
