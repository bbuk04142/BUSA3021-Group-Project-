from pathlib import Path
import pandas as pd
import re
import unicodedata

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"
OUT_DIR.mkdir(parents=True, exist_ok=True)

TURNOVER_FILE = (
    DATA_DIR / "superannuation" /
    "nme_superannuation_top10_turnover_2024_25.csv"
)

ASSETS_FILE = (
    DATA_DIR / "superannuation" /
    "nme_superannuation_top10_assets_2024_25.csv"
)

AUDIT_OUT = (
    OUT_DIR /
    "04d_superannuation_turnover_assets_join_audit.csv"
)

MATCH_OUT = (
    OUT_DIR /
    "04d_superannuation_turnover_assets_matches.csv"
)

UNMATCHED_OUT = (
    OUT_DIR /
    "04d_superannuation_turnover_assets_unmatched.csv"
)


def normalise_name(value):
    if pd.isna(value):
        return None

    text = str(value).strip()

    if not text:
        return None

    text = unicodedata.normalize("NFKC", text)
    text = text.casefold()
    text = text.replace("&", " and ")

    text = re.sub(
        r"[^a-z0-9]+",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    return text


# ------------------------------------------------------------
# Load datasets
# ------------------------------------------------------------

turnover = pd.read_csv(TURNOVER_FILE)
assets = pd.read_csv(ASSETS_FILE)

required_columns = {"Rank", "Name"}

if not required_columns.issubset(turnover.columns):
    raise ValueError(
        "Superannuation turnover dataset is missing "
        "required Rank or Name columns."
    )

if not required_columns.issubset(assets.columns):
    raise ValueError(
        "Superannuation assets dataset is missing "
        "required Rank or Name columns."
    )


# ------------------------------------------------------------
# Prepare join keys
# ------------------------------------------------------------

turnover_work = turnover[["Rank", "Name"]].copy()

turnover_work = turnover_work.rename(
    columns={
        "Rank": "Turnover_Rank",
        "Name": "Turnover_Name",
    }
)

assets_work = assets[["Rank", "Name"]].copy()

assets_work = assets_work.rename(
    columns={
        "Rank": "Assets_Rank",
        "Name": "Assets_Name",
    }
)

turnover_work["Normalised_Name"] = (
    turnover_work["Turnover_Name"]
    .apply(normalise_name)
)

assets_work["Normalised_Name"] = (
    assets_work["Assets_Name"]
    .apply(normalise_name)
)


# ------------------------------------------------------------
# Key-quality checks
# ------------------------------------------------------------

turnover_rows = len(turnover_work)
assets_rows = len(assets_work)

turnover_unique = int(
    turnover_work["Normalised_Name"]
    .dropna()
    .nunique()
)

assets_unique = int(
    assets_work["Normalised_Name"]
    .dropna()
    .nunique()
)

turnover_duplicates = int(
    turnover_work["Normalised_Name"]
    .dropna()
    .duplicated(keep=False)
    .sum()
)

assets_duplicates = int(
    assets_work["Normalised_Name"]
    .dropna()
    .duplicated(keep=False)
    .sum()
)


# ------------------------------------------------------------
# Exact and normalised overlap
# ------------------------------------------------------------

turnover_exact = set(
    turnover_work["Turnover_Name"].dropna()
)

assets_exact = set(
    assets_work["Assets_Name"].dropna()
)

exact_overlap = turnover_exact & assets_exact

turnover_norm = set(
    turnover_work["Normalised_Name"].dropna()
)

assets_norm = set(
    assets_work["Normalised_Name"].dropna()
)

normalised_overlap = turnover_norm & assets_norm


# ------------------------------------------------------------
# Join by organisation name
# ------------------------------------------------------------

matched = turnover_work.merge(
    assets_work,
    on="Normalised_Name",
    how="inner",
    validate="one_to_one",
)

matched["Rank_Same"] = (
    matched["Turnover_Rank"]
    == matched["Assets_Rank"]
)

matched["Rank_Difference"] = (
    matched["Assets_Rank"]
    - matched["Turnover_Rank"]
)

matched.to_csv(
    MATCH_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Unmatched evidence
# ------------------------------------------------------------

turnover_unmatched = turnover_work[
    ~turnover_work["Normalised_Name"]
    .isin(normalised_overlap)
].copy()

turnover_unmatched["Source"] = (
    "Superannuation Turnover"
)

assets_unmatched = assets_work[
    ~assets_work["Normalised_Name"]
    .isin(normalised_overlap)
].copy()

assets_unmatched["Source"] = (
    "Superannuation Assets"
)

unmatched = pd.concat(
    [
        turnover_unmatched,
        assets_unmatched,
    ],
    ignore_index=True,
    sort=False,
)

unmatched.to_csv(
    UNMATCHED_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Cardinality
# ------------------------------------------------------------

if matched.empty:
    cardinality = "NO MATCH"
    multiplication_risk = "NOT ASSESSABLE"

elif (
    turnover_duplicates == 0
    and assets_duplicates == 0
):
    cardinality = "1:1"
    multiplication_risk = "LOW"

else:
    cardinality = "REQUIRES REVIEW"
    multiplication_risk = "PRESENT"


# ------------------------------------------------------------
# Rank comparison
# ------------------------------------------------------------

same_rank_count = int(
    matched["Rank_Same"].sum()
)

different_rank_count = int(
    (~matched["Rank_Same"]).sum()
)


# ------------------------------------------------------------
# Audit summary
# ------------------------------------------------------------

audit = pd.DataFrame([
    {
        "Audit_Item": "Turnover rows",
        "Result": turnover_rows,
    },
    {
        "Audit_Item": "Assets rows",
        "Result": assets_rows,
    },
    {
        "Audit_Item": "Turnover unique organisation keys",
        "Result": turnover_unique,
    },
    {
        "Audit_Item": "Assets unique organisation keys",
        "Result": assets_unique,
    },
    {
        "Audit_Item": "Exact name overlap",
        "Result": len(exact_overlap),
    },
    {
        "Audit_Item": "Normalised name overlap",
        "Result": len(normalised_overlap),
    },
    {
        "Audit_Item": "Turnover unmatched",
        "Result": len(turnover_unmatched),
    },
    {
        "Audit_Item": "Assets unmatched",
        "Result": len(assets_unmatched),
    },
    {
        "Audit_Item": "Matched cardinality",
        "Result": cardinality,
    },
    {
        "Audit_Item": "Row multiplication risk",
        "Result": multiplication_risk,
    },
    {
        "Audit_Item": "Same rank organisations",
        "Result": same_rank_count,
    },
    {
        "Audit_Item": "Different rank organisations",
        "Result": different_rank_count,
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
    "STEP 4C-2 — SUPERANNUATION TOP10 "
    "TURNOVER ↔ ASSETS JOIN AUDIT"
)
print("=" * 116)
print()

print("DATASET STRUCTURE")
print("-" * 116)

print(
    f"Turnover Top10: "
    f"{turnover_rows} rows, "
    f"{turnover_unique} unique organisation keys"
)

print(
    f"Assets Top10:   "
    f"{assets_rows} rows, "
    f"{assets_unique} unique organisation keys"
)

print()
print("ORGANISATION OVERLAP")
print("-" * 116)

print(
    f"Exact name overlap: "
    f"{len(exact_overlap)}"
)

print(
    f"Normalised name overlap: "
    f"{len(normalised_overlap)}"
)

print(
    f"Turnover unmatched: "
    f"{len(turnover_unmatched)}"
)

print(
    f"Assets unmatched: "
    f"{len(assets_unmatched)}"
)

print()
print("CARDINALITY")
print("-" * 116)

print(
    f"Turnover duplicate keys: "
    f"{turnover_duplicates}"
)

print(
    f"Assets duplicate keys: "
    f"{assets_duplicates}"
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
print("RANK COMPARISON")
print("-" * 116)

print(
    f"Organisations with same turnover/assets rank: "
    f"{same_rank_count}"
)

print(
    f"Organisations with different ranks: "
    f"{different_rank_count}"
)

print()

for _, row in matched.sort_values(
    "Turnover_Rank"
).iterrows():

    marker = (
        "SAME"
        if row["Rank_Same"]
        else "DIFFERENT"
    )

    print(
        f"  {row['Turnover_Name']}: "
        f"Turnover Rank {row['Turnover_Rank']} | "
        f"Assets Rank {row['Assets_Rank']} | "
        f"{marker}"
    )


if not unmatched.empty:

    print()
    print("UNMATCHED ORGANISATIONS")
    print("-" * 116)

    for _, row in unmatched.iterrows():

        name = (
            row.get("Turnover_Name")
            if pd.notna(row.get("Turnover_Name"))
            else row.get("Assets_Name")
        )

        print(
            f"  {row['Source']}: {name}"
        )


# ------------------------------------------------------------
# Validation
# ------------------------------------------------------------

print()
print("=" * 116)
print("VALIDATION")
print("=" * 116)

turnover_rows_pass = turnover_rows == 10
assets_rows_pass = assets_rows == 10

turnover_key_pass = (
    turnover_unique == turnover_rows
    and turnover_duplicates == 0
)

assets_key_pass = (
    assets_unique == assets_rows
    and assets_duplicates == 0
)

audit_pass = AUDIT_OUT.exists()
match_pass = MATCH_OUT.exists()
unmatched_pass = UNMATCHED_OUT.exists()

print(
    f"Turnover expected 10 rows: "
    f"{'PASS' if turnover_rows_pass else 'FAIL'} "
    f"({turnover_rows}/10)"
)

print(
    f"Assets expected 10 rows: "
    f"{'PASS' if assets_rows_pass else 'FAIL'} "
    f"({assets_rows}/10)"
)

print(
    "Turnover organisation key unique: "
    + ("PASS" if turnover_key_pass else "FAIL")
)

print(
    "Assets organisation key unique: "
    + ("PASS" if assets_key_pass else "FAIL")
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
    turnover_rows_pass,
    assets_rows_pass,
    turnover_key_pass,
    assets_key_pass,
    audit_pass,
    match_pass,
    unmatched_pass,
])

print()
print(
    "STEP 4C-2 EXECUTION VALIDATION: "
    + ("PASS" if overall_pass else "FAIL")
)

print()
print(
    "Important: Rank is being compared as an "
    "attribute, not used as the join key."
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
