from pathlib import Path
import pandas as pd

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"
OUT_DIR.mkdir(parents=True, exist_ok=True)

OVERVIEW_FILE = (
    DATA_DIR / "state" /
    "nme_state_overview_2024_25.csv"
)

TOP100_FILE = (
    DATA_DIR / "state" /
    "nme_state_top100_summary_2024_25.csv"
)

AUDIT_OUT = (
    OUT_DIR /
    "04e_state_overview_top100_summary_join_audit.csv"
)

MATCH_OUT = (
    OUT_DIR /
    "04e_state_overview_top100_summary_matches.csv"
)

UNMATCHED_OUT = (
    OUT_DIR /
    "04e_state_overview_top100_summary_unmatched.csv"
)


# ------------------------------------------------------------
# Load datasets
# ------------------------------------------------------------

overview = pd.read_csv(OVERVIEW_FILE)
top100 = pd.read_csv(TOP100_FILE)

required_overview = {"State"}
required_top100 = {"State"}

if not required_overview.issubset(overview.columns):
    raise ValueError(
        "State overview dataset is missing required State column."
    )

if not required_top100.issubset(top100.columns):
    raise ValueError(
        "State Top100 summary dataset is missing required State column."
    )


# ------------------------------------------------------------
# Prepare State keys
# ------------------------------------------------------------

overview_work = overview.copy()
top100_work = top100.copy()

overview_work["State_Key"] = (
    overview_work["State"]
    .astype(str)
    .str.strip()
    .str.upper()
)

top100_work["State_Key"] = (
    top100_work["State"]
    .astype(str)
    .str.strip()
    .str.upper()
)


# ------------------------------------------------------------
# Basic key quality
# ------------------------------------------------------------

overview_rows = len(overview_work)
top100_rows = len(top100_work)

overview_non_null = int(
    overview_work["State"].notna().sum()
)

top100_non_null = int(
    top100_work["State"].notna().sum()
)

overview_unique = int(
    overview_work["State_Key"].nunique()
)

top100_unique = int(
    top100_work["State_Key"].nunique()
)

overview_duplicates = int(
    overview_work["State_Key"]
    .duplicated(keep=False)
    .sum()
)

top100_duplicates = int(
    top100_work["State_Key"]
    .duplicated(keep=False)
    .sum()
)


# ------------------------------------------------------------
# State overlap
# ------------------------------------------------------------

overview_states = set(
    overview_work["State_Key"].dropna()
)

top100_states = set(
    top100_work["State_Key"].dropna()
)

overlap = overview_states & top100_states

overview_only = overview_states - top100_states
top100_only = top100_states - overview_states


# ------------------------------------------------------------
# Cardinality
# ------------------------------------------------------------

overview_counts = (
    overview_work
    .groupby("State_Key")
    .size()
    .rename("Overview_Key_Count")
)

top100_counts = (
    top100_work
    .groupby("State_Key")
    .size()
    .rename("Top100_Key_Count")
)

matched_counts = pd.concat(
    [overview_counts, top100_counts],
    axis=1,
    join="inner"
).reset_index()

if matched_counts.empty:
    cardinality = "NO MATCH"
    multiplication_risk = "NOT ASSESSABLE"

else:
    overview_max = int(
        matched_counts["Overview_Key_Count"].max()
    )

    top100_max = int(
        matched_counts["Top100_Key_Count"].max()
    )

    if overview_max == 1 and top100_max == 1:
        cardinality = "1:1"
        multiplication_risk = "LOW"

    elif overview_max == 1 and top100_max > 1:
        cardinality = "1:M"
        multiplication_risk = "PRESENT"

    elif overview_max > 1 and top100_max == 1:
        cardinality = "M:1"
        multiplication_risk = "PRESENT"

    else:
        cardinality = "M:M"
        multiplication_risk = "HIGH"


# ------------------------------------------------------------
# Build matched evidence
# ------------------------------------------------------------

overview_selected = overview_work.copy()

overview_selected = overview_selected.rename(
    columns={
        col: f"Overview_{col}"
        for col in overview_selected.columns
        if col != "State_Key"
    }
)

top100_selected = top100_work.copy()

top100_selected = top100_selected.rename(
    columns={
        col: f"Top100_{col}"
        for col in top100_selected.columns
        if col != "State_Key"
    }
)

matched = overview_selected.merge(
    top100_selected,
    on="State_Key",
    how="inner",
    validate="one_to_one",
)

matched.to_csv(
    MATCH_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Build unmatched evidence
# ------------------------------------------------------------

overview_unmatched = overview_work[
    ~overview_work["State_Key"].isin(overlap)
][["State", "State_Key"]].copy()

overview_unmatched["Source"] = "State Overview"

top100_unmatched = top100_work[
    ~top100_work["State_Key"].isin(overlap)
][["State", "State_Key"]].copy()

top100_unmatched["Source"] = "State Top100 Summary"

unmatched = pd.concat(
    [overview_unmatched, top100_unmatched],
    ignore_index=True
)

unmatched.to_csv(
    UNMATCHED_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Scope notes
# ------------------------------------------------------------

scope_note = (
    "State Overview represents broader CME state-level context; "
    "State Top100 Summary represents Top100 organisation scope. "
    "Matching State keys do not make the measures directly interchangeable."
)

join_judgement = (
    "CONDITIONAL"
    if cardinality == "1:1" and len(overlap) == 8
    else "REQUIRES REVIEW"
)


# ------------------------------------------------------------
# Audit summary
# ------------------------------------------------------------

audit = pd.DataFrame([
    {
        "Audit_Item": "State Overview rows",
        "Result": overview_rows,
    },
    {
        "Audit_Item": "State Top100 Summary rows",
        "Result": top100_rows,
    },
    {
        "Audit_Item": "State Overview unique State keys",
        "Result": overview_unique,
    },
    {
        "Audit_Item": "State Top100 Summary unique State keys",
        "Result": top100_unique,
    },
    {
        "Audit_Item": "State overlap",
        "Result": len(overlap),
    },
    {
        "Audit_Item": "State Overview unmatched",
        "Result": len(overview_only),
    },
    {
        "Audit_Item": "State Top100 Summary unmatched",
        "Result": len(top100_only),
    },
    {
        "Audit_Item": "State Overview duplicate-key rows",
        "Result": overview_duplicates,
    },
    {
        "Audit_Item": "State Top100 Summary duplicate-key rows",
        "Result": top100_duplicates,
    },
    {
        "Audit_Item": "Matched-key cardinality",
        "Result": cardinality,
    },
    {
        "Audit_Item": "Row multiplication risk",
        "Result": multiplication_risk,
    },
    {
        "Audit_Item": "Preliminary join judgement",
        "Result": join_judgement,
    },
    {
        "Audit_Item": "Scope note",
        "Result": scope_note,
    },
])

audit.to_csv(
    AUDIT_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Terminal output
# ------------------------------------------------------------

print("=" * 116)
print(
    "STEP 4C-3 — STATE OVERVIEW ↔ "
    "STATE TOP100 SUMMARY JOIN AUDIT"
)
print("=" * 116)
print()

print("DATASET STRUCTURE")
print("-" * 116)

print(
    f"State Overview: "
    f"{overview_rows} rows, "
    f"{overview_unique} unique State keys"
)

print(
    f"State Top100 Summary: "
    f"{top100_rows} rows, "
    f"{top100_unique} unique State keys"
)

print()

print("STATE OVERLAP")
print("-" * 116)

print(
    f"Matched State/Territory keys: "
    f"{len(overlap)}"
)

print(
    f"State Overview unmatched: "
    f"{len(overview_only)}"
)

print(
    f"State Top100 Summary unmatched: "
    f"{len(top100_only)}"
)

print()

print("Matched keys:")
for state in sorted(overlap):
    print(f"  {state}")

if overview_only:
    print()
    print("State Overview only:")
    for state in sorted(overview_only):
        print(f"  {state}")

if top100_only:
    print()
    print("State Top100 Summary only:")
    for state in sorted(top100_only):
        print(f"  {state}")


print()
print("KEY UNIQUENESS / CARDINALITY")
print("-" * 116)

print(
    f"State Overview duplicate-key rows: "
    f"{overview_duplicates}"
)

print(
    f"State Top100 Summary duplicate-key rows: "
    f"{top100_duplicates}"
)

print(
    f"Matched-key cardinality: "
    f"{cardinality}"
)

print(
    f"Row multiplication risk: "
    f"{multiplication_risk}"
)


print()
print("SCOPE COMPATIBILITY")
print("-" * 116)

print(
    "State key compatibility: "
    + (
        "FULL 8/8 overlap"
        if len(overlap) == 8
        else "INCOMPLETE"
    )
)

print(
    "Scope compatibility: CONDITIONAL"
)

print(
    "Reason: State Overview represents broader CME "
    "state-level context, while State Top100 Summary "
    "represents Top100 organisation scope."
)

print(
    "The State key can connect the tables, but their "
    "measures must remain clearly labelled by scope."
)

print()

print(
    f"PRELIMINARY JOIN JUDGEMENT: "
    f"{join_judgement}"
)


# ------------------------------------------------------------
# Validation
# ------------------------------------------------------------

print()
print("=" * 116)
print("VALIDATION")
print("=" * 116)

overview_rows_pass = overview_rows == 8
top100_rows_pass = top100_rows == 8

overview_key_pass = (
    overview_non_null == overview_rows
    and overview_unique == 8
    and overview_duplicates == 0
)

top100_key_pass = (
    top100_non_null == top100_rows
    and top100_unique == 8
    and top100_duplicates == 0
)

overlap_pass = len(overlap) == 8

audit_pass = AUDIT_OUT.exists()
match_pass = MATCH_OUT.exists()
unmatched_pass = UNMATCHED_OUT.exists()

print(
    f"State Overview expected 8 rows: "
    f"{'PASS' if overview_rows_pass else 'FAIL'} "
    f"({overview_rows}/8)"
)

print(
    f"State Top100 Summary expected 8 rows: "
    f"{'PASS' if top100_rows_pass else 'FAIL'} "
    f"({top100_rows}/8)"
)

print(
    "State Overview key complete and unique: "
    + ("PASS" if overview_key_pass else "FAIL")
)

print(
    "State Top100 Summary key complete and unique: "
    + ("PASS" if top100_key_pass else "FAIL")
)

print(
    "Full 8/8 State overlap: "
    + ("PASS" if overlap_pass else "FAIL")
)

print(
    "Audit evidence created: "
    + ("PASS" if audit_pass else "FAIL")
)

print(
    "Matched evidence created: "
    + ("PASS" if match_pass else "FAIL")
)

print(
    "Unmatched evidence created: "
    + ("PASS" if unmatched_pass else "FAIL")
)

overall_pass = all([
    overview_rows_pass,
    top100_rows_pass,
    overview_key_pass,
    top100_key_pass,
    overlap_pass,
    audit_pass,
    match_pass,
    unmatched_pass,
])

print()
print(
    "STEP 4C-3 EXECUTION VALIDATION: "
    + ("PASS" if overall_pass else "FAIL")
)

print()
print(
    "Important: execution PASS does not mean that "
    "the measures have identical scope."
)

print()
print(f"Audit output: {AUDIT_OUT.as_posix()}")
print(f"Matched output: {MATCH_OUT.as_posix()}")
print(f"Unmatched output: {UNMATCHED_OUT.as_posix()}")

print()
print("No source datasets were modified.")
print("No final analytical dataset was created.")
print("Nothing has been staged, committed or pushed.")
print("=" * 116)
