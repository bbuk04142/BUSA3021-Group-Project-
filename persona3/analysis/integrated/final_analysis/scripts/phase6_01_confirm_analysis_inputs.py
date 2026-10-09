import csv
import hashlib
import subprocess
from collections import Counter
from pathlib import Path

repo = Path(__file__).resolve().parents[5]
delivery = repo / "persona3/analysis/integrated/final_delivery"

specs = [
    ("Persona3_Q1_Sector_State_Context.csv",
     40, 32, ["CME_Sector", "State"]),
    ("Persona3_Q1_Sector_Occupation_State_Detail.csv",
     480, 42, ["CME_Sector", "ANZSCO_v13_Unit_Group", "State"]),
    ("Persona3_Q2_Occupation_Summary.csv",
     39, 42, ["ANZSCO_v13_Unit_Group"]),
    ("Persona3_Q2_Occupation_State_Evidence.csv",
     312, 46, ["ANZSCO_v13_Unit_Group", "State"]),
    ("Persona3_Q3_Candidate_State_Evidence.csv",
     88, 57, ["ANZSCO_v13_Unit_Group", "State"]),
    ("Persona3_WCM_Organisation_Context.csv",
     13, 22, ["Analysis_Record_ID"]),
]

commit = subprocess.run(
    ["git", "rev-parse", "HEAD"],
    cwd=repo, check=True, capture_output=True, text=True
).stdout.strip()

print(f"CURRENT COMMIT: {commit}")
issues = []

for filename, expected_rows, expected_columns, key_columns in specs:
    path = delivery / filename
    if not path.is_file():
        issues.append(f"Missing file: {filename}")
        continue

    before = path.read_bytes()
    digest = hashlib.sha256(before).hexdigest()

    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = reader.fieldnames or []
        rows = list(reader)

    if len(rows) != expected_rows:
        issues.append(f"{filename}: unexpected row count {len(rows)}")
    if len(columns) != expected_columns:
        issues.append(f"{filename}: unexpected column count {len(columns)}")
    if len(columns) != len(set(columns)):
        issues.append(f"{filename}: duplicate column names")
    if any(None in row for row in rows):
        issues.append(f"{filename}: extra fields in a data row")
    if any(value is None for row in rows for value in row.values()):
        issues.append(f"{filename}: incomplete data row")

    missing_keys = [name for name in key_columns if name not in columns]
    if missing_keys:
        issues.append(f"{filename}: missing key columns {missing_keys}")
        continue

    keys = [
        tuple(row[name].strip() for name in key_columns)
        for row in rows
    ]
    duplicate_keys = sum(count - 1 for count in Counter(keys).values())
    blank_keys = sum(any(not value for value in key) for key in keys)

    if duplicate_keys or blank_keys:
        issues.append(
            f"{filename}: duplicates={duplicate_keys}, blank_keys={blank_keys}"
        )

    relative = path.relative_to(repo).as_posix()
    tracked = subprocess.run(
        ["git", "ls-files", "--error-unmatch", "--", relative],
        cwd=repo, capture_output=True, text=True
    )
    if tracked.returncode != 0:
        issues.append(f"{filename}: not tracked in Git")
    else:
        committed = subprocess.run(
            ["git", "show", f"HEAD:{relative}"],
            cwd=repo, check=True, capture_output=True
        ).stdout

        # Git may normalise Windows CRLF line endings to LF.
        if before.replace(b"\r\n", b"\n") != committed.replace(b"\r\n", b"\n"):
            issues.append(f"{filename}: differs from committed version")

    if path.read_bytes() != before:
        issues.append(f"{filename}: changed during inspection")

    print(f"\nFILE: {filename}")
    print(f"ROWS: {len(rows)} | COLUMNS: {len(columns)}")
    print(f"KEY: {' + '.join(key_columns)}")
    print(f"DUPLICATE KEYS: {duplicate_keys} | BLANK KEYS: {blank_keys}")
    print(f"SHA256: {digest}")

print(f"\nFILES EXPECTED: {len(specs)}")
print(f"ISSUES: {len(issues)}")
for issue in issues:
    print(f"  {issue}")

print("BOUNDARY: This checks input identity and structure, not final analytical conclusions.")
if issues:
    raise ValueError("Phase 6 input confirmation failed")

print("INPUT CONFIRMATION: PASSED")
print("ANALYSIS STATUS: NOT YET CALCULATED")
