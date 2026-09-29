import csv
from collections import Counter
from pathlib import Path

external = Path(__file__).resolve().parents[1]
prepared = external / "outputs" / "prepared"

specs = [
    (
        "Q1 sector-state context",
        "phase4_4_q1_sector_state_context.csv",
        ["CME_Sector", "State"],
    ),
    (
        "Q1 sector-occupation-state detail",
        "phase4_4_q1_sector_occupation_state_detail.csv",
        ["CME_Sector", "ANZSCO_v13_Unit_Group", "State"],
    ),
    (
        "Q2 occupation-state IVI",
        "phase4_2_q2_occupation_state_ivi.csv",
        ["ANZSCO_v13_Unit_Group", "State"],
    ),
    (
        "Sector-occupation link review",
        "phase4_3_sector_occupation_link_review.csv",
        ["CME_Sector", "ANZSCO_v13_Unit_Group"],
    ),
    (
        "Q3 candidate-state IVI",
        "phase4_5_q3_candidate_state_ivi.csv",
        ["ANZSCO_v13_Unit_Group", "State"],
    ),
]

for label, filename, key_fields in specs:
    path = prepared / filename
    if not path.is_file():
        raise FileNotFoundError(path)

    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames or []
        rows = list(reader)

    missing_fields = [field for field in key_fields if field not in headers]
    if missing_fields:
        raise ValueError(f"{filename}: missing key columns {missing_fields}")

    keys = [
        tuple(str(row[field]).strip() for field in key_fields)
        for row in rows
    ]
    duplicate_keys = [(key, count) for key, count in Counter(keys).items() if count > 1]

    print(f"\nINPUT: {label}")
    print(f"FILE: {filename}")
    print(f"ROWS: {len(rows)} | COLUMNS: {len(headers)} | BYTES: {path.stat().st_size:,}")
    print(f"KEY: {' + '.join(key_fields)}")
    print(f"UNIQUE KEYS: {len(set(keys))} | DUPLICATE KEYS: {len(duplicate_keys)}")
    for key, count in duplicate_keys[:5]:
        print(f"  DUPLICATE: {key} | rows={count}")
    print(f"OCCUPATIONS: {len({r['ANZSCO_v13_Unit_Group'] for r in rows}) if 'ANZSCO_v13_Unit_Group' in headers else 'N/A'}")
    print(f"SECTORS: {len({r['CME_Sector'] for r in rows}) if 'CME_Sector' in headers else 'N/A'}")
    print(f"STATES: {len({r['State'] for r in rows}) if 'State' in headers else 'N/A'}")
    print("COLUMNS: " + " | ".join(headers))
