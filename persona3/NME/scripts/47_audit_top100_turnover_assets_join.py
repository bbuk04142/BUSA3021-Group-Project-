from pathlib import Path
import pandas as pd
import re
import unicodedata

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"
OUT_DIR.mkdir(parents=True, exist_ok=True)

TURNOVER_FILE = (
    DATA_DIR / "top100" /
    "nme_top100_turnover_2024_25.csv"
)

ASSETS_FILE = (
    DATA_DIR / "top100" /
    "nme_top100_assets_2024_25.csv"
)

AUDIT_OUT = (
    OUT_DIR /
    "04c_top100_turnover_assets_join_audit.csv"
)

UNMATCHED_OUT = (
    OUT_DIR /
    "04c_top100_turnover_assets_unmatched.csv"
)


# ------------------------------------------------------------
# Helper: conservative organisation-name normalisation.
#
# This is used only to investigate possible naming variation.
# Original names are preserved and source files are not changed.
# ------------------------------------------------------------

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
# Load datasets.
# ------------------------------------------------------------

turnover = pd.read_csv(TURNOVER_FILE)
assets = pd.read_csv(ASSETS_FILE)

required_columns = {"Name", "Rank"}

turnover_schema_pass = required_columns.issubset(
    set(turnover.columns)
)

assets_schema_pass = required_columns.issubset(
    set(assets.columns)
)

if not turnover_schema_pass:
    raise ValueError(
        "Turnover dataset does not contain required "
        "Name and Rank columns."
    )

if not assets_schema_pass:
    raise ValueError(
        "Assets dataset does not contain required "
        "Name and Rank columns."
    )


# ------------------------------------------------------------
# Prepare original and normalised keys.
# ------------------------------------------------------------

turnover_work = turnover[["Rank", "Name"]].copy()
assets_work = assets[["Rank", "Name"]].copy()

turnover_work = turnover_work.rename(
    columns={"Rank": "Turnover_Rank"}
)

assets_work = assets_work.rename(
    columns={"Rank": "Assets_Rank"}
)

turnover_work["Normalised_Name"] = (
    turnover_work["Name"].apply(normalise_name)
)

assets_work["Normalised_Name"] = (
    assets_work["Name"].apply(normalise_name)
)


# ------------------------------------------------------------
# Basic key quality.
# ------------------------------------------------------------

turnover_rows = len(turnover_work)
assets_rows = len(assets_work)

turnover_non_null = int(
    turnover_work["Name"].notna().sum()
)

assets_non_null = int(
    assets_work["Name"].notna().sum()
)

turnover_unique_original = int(
    turnover_work["Name"].dropna().nunique()
)

assets_unique_original = int(
    assets_work["Name"].dropna().nunique()
)

turnover_unique_normalised = int(
    turnover_work["Normalised_Name"]
    .dropna()
    .nunique()
)

assets_unique_normalised = int(
    assets_work["Normalised_Name"]
    .dropna()
    .nunique()
)

turnover_duplicate_normalised = int(
    turnover_work["Normalised_Name"]
    .dropna()
    .duplicated(keep=False)
    .sum()
)

assets_duplicate_normalised = int(
    assets_work["Normalised_Name"]
    .dropna()
    .duplicated(keep=False)
    .sum()
)


# ------------------------------------------------------------
# Exact original-name overlap.
# ------------------------------------------------------------

turnover_original_names = set(
    turnover_work["Name"].dropna()
)

assets_original_names = set(
    assets_work["Name"].dropna()
)

exact_overlap = (
    turnover_original_names
    & assets_original_names
)

turnover_only_exact = (
    turnover_original_names
    - assets_original_names
)

assets_only_exact = (
    assets_original_names
    - turnover_original_names
)


# ------------------------------------------------------------
# Normalised-name overlap.
# ------------------------------------------------------------

turnover_norm_names = set(
    turnover_work["Normalised_Name"].dropna()
)

assets_norm_names = set(
    assets_work["Normalised_Name"].dropna()
)

normalised_overlap = (
    turnover_norm_names
    & assets_norm_names
)

turnover_only_normalised = (
    turnover_norm_names
    - assets_norm_names
)

assets_only_normalised = (
    assets_norm_names
    - turnover_norm_names
)


# ------------------------------------------------------------
# Cardinality based on matched normalised keys.
# ------------------------------------------------------------

turnover_counts = (
    turnover_work
    .dropna(subset=["Normalised_Name"])
    .groupby("Normalised_Name")
    .size()
    .rename("Turnover_Key_Count")
)

assets_counts = (
    assets_work
    .dropna(subset=["Normalised_Name"])
    .groupby("Normalised_Name")
    .size()
    .rename("Assets_Key_Count")
)

matched_counts = pd.concat(
    [turnover_counts, assets_counts],
    axis=1,
    join="inner"
).reset_index()

if matched_counts.empty:
    cardinality = "NO MATCH"
    row_multiplication_risk = "NOT ASSESSABLE"

else:
    turnover_max = int(
        matched_counts["Turnover_Key_Count"].max()
    )

    assets_max = int(
        matched_counts["Assets_Key_Count"].max()
    )

    if turnover_max == 1 and assets_max == 1:
        cardinality = "1:1"
        row_multiplication_risk = "LOW"

    elif turnover_max == 1 and assets_max > 1:
        cardinality = "1:M"
        row_multiplication_risk = "PRESENT"

    elif turnover_max > 1 and assets_max == 1:
        cardinality = "M:1"
        row_multiplication_risk = "PRESENT"

    else:
        cardinality = "M:M"
        row_multiplication_risk = "HIGH"


# ------------------------------------------------------------
# Build unmatched evidence.
# ------------------------------------------------------------

turnover_unmatched = turnover_work[
    ~turnover_work["Normalised_Name"].isin(
        normalised_overlap
    )
].copy()

turnover_unmatched["Source"] = "Top100 Turnover"
turnover_unmatched["Match_Status"] = (
    "UNMATCHED AFTER NORMALISATION"
)

assets_unmatched = assets_work[
    ~assets_work["Normalised_Name"].isin(
        normalised_overlap
    )
].copy()

assets_unmatched["Source"] = "Top100 Assets"
assets_unmatched["Match_Status"] = (
    "UNMATCHED AFTER NORMALISATION"
)

unmatched = pd.concat(
    [turnover_unmatched, assets_unmatched],
    ignore_index=True,
    sort=False
)

unmatched.to_csv(
    UNMATCHED_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Build audit summary.
# ------------------------------------------------------------

audit_rows = [
    {
        "Audit_Item": "Turnover rows",
        "Result": turnover_rows,
    },
    {
        "Audit_Item": "Assets rows",
        "Result": assets_rows,
    },
    {
        "Audit_Item": "Turnover non-null organisation names",
        "Result": turnover_non_null,
    },
    {
        "Audit_Item": "Assets non-null organisation names",
        "Result": assets_non_null,
    },
    {
        "Audit_Item": "Turnover unique original names",
        "Result": turnover_unique_original,
    },
    {
        "Audit_Item": "Assets unique original names",
        "Result": assets_unique_original,
    },
    {
        "Audit_Item": "Exact original-name overlap",
        "Result": len(exact_overlap),
    },
    {
        "Audit_Item": "Turnover-only exact names",
        "Result": len(turnover_only_exact),
    },
    {
        "Audit_Item": "Assets-only exact names",
        "Result": len(assets_only_exact),
    },
    {
        "Audit_Item": "Turnover unique normalised names",
        "Result": turnover_unique_normalised,
    },
    {
        "Audit_Item": "Assets unique normalised names",
        "Result": assets_unique_normalised,
    },
    {
        "Audit_Item": "Normalised-name overlap",
        "Result": len(normalised_overlap),
    },
    {
        "Audit_Item": "Turnover-only normalised names",
        "Result": len(turnover_only_normalised),
    },
    {
        "Audit_Item": "Assets-only normalised names",
        "Result": len(assets_only_normalised),
    },
    {
        "Audit_Item": "Turnover duplicate normalised-key rows",
        "Result": turnover_duplicate_normalised,
    },
    {
        "Audit_Item": "Assets duplicate normalised-key rows",
        "Result": assets_duplicate_normalised,
    },
    {
        "Audit_Item": "Matched-key cardinality",
        "Result": cardinality,
    },
    {
        "Audit_Item": "Row multiplication risk",
        "Result": row_multiplication_risk,
    },
]

audit = pd.DataFrame(audit_rows)

audit.to_csv(
    AUDIT_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Terminal output.
# ------------------------------------------------------------

print("=" * 112)
print(
    "STEP 4C-1 — TOP100 TURNOVER ↔ "
    "TOP100 ASSETS JOIN AUDIT"
)
print("=" * 112)
print()

print("DATASET STRUCTURE")
print("-" * 112)

print(
    f"Top100 Turnover: "
    f"{turnover_rows} rows, "
    f"{turnover_unique_original} unique original names"
)

print(
    f"Top100 Assets:   "
    f"{assets_rows} rows, "
    f"{assets_unique_original} unique original names"
)

print()
print("ORIGINAL NAME OVERLAP")
print("-" * 112)

print(
    f"Exact organisation-name overlap: "
    f"{len(exact_overlap)}"
)

print(
    f"Turnover-only exact names: "
    f"{len(turnover_only_exact)}"
)

print(
    f"Assets-only exact names: "
    f"{len(assets_only_exact)}"
)

print()
print("NORMALISED NAME OVERLAP")
print("-" * 112)

print(
    f"Normalised organisation-name overlap: "
    f"{len(normalised_overlap)}"
)

print(
    f"Turnover-only after normalisation: "
    f"{len(turnover_only_normalised)}"
)

print(
    f"Assets-only after normalisation: "
    f"{len(assets_only_normalised)}"
)

print()
print("KEY UNIQUENESS / CARDINALITY")
print("-" * 112)

print(
    f"Turnover duplicate normalised-key rows: "
    f"{turnover_duplicate_normalised}"
)

print(
    f"Assets duplicate normalised-key rows: "
    f"{assets_duplicate_normalised}"
)

print(
    f"Matched-key cardinality: {cardinality}"
)

print(
    f"Row multiplication risk: "
    f"{row_multiplication_risk}"
)


# ------------------------------------------------------------
# Show unmatched organisations.
# ------------------------------------------------------------

print()
print("UNMATCHED ORGANISATIONS AFTER NORMALISATION")
print("-" * 112)

if unmatched.empty:
    print("None — all organisation names overlap.")
else:

    if not turnover_unmatched.empty:
        print()
        print("[Top100 Turnover only]")
        for _, row in turnover_unmatched.iterrows():
            print(
                f"  Rank {row['Turnover_Rank']}: "
                f"{row['Name']}"
            )

    if not assets_unmatched.empty:
        print()
        print("[Top100 Assets only]")
        for _, row in assets_unmatched.iterrows():
            print(
                f"  Rank {row['Assets_Rank']}: "
                f"{row['Name']}"
            )


# ------------------------------------------------------------
# Validation.
# ------------------------------------------------------------

print()
print("=" * 112)
print("VALIDATION")
print("=" * 112)

turnover_rows_pass = turnover_rows == 100
assets_rows_pass = assets_rows == 100

turnover_name_pass = (
    turnover_non_null == 100
    and turnover_unique_original == 100
)

assets_name_pass = (
    assets_non_null == 100
    and assets_unique_original == 100
)

audit_output_pass = AUDIT_OUT.exists()
unmatched_output_pass = UNMATCHED_OUT.exists()

print(
    f"Turnover expected 100 rows: "
    f"{'PASS' if turnover_rows_pass else 'FAIL'} "
    f"({turnover_rows}/100)"
)

print(
    f"Assets expected 100 rows: "
    f"{'PASS' if assets_rows_pass else 'FAIL'} "
    f"({assets_rows}/100)"
)

print(
    "Turnover Name key complete and unique: "
    + ("PASS" if turnover_name_pass else "FAIL")
)

print(
    "Assets Name key complete and unique: "
    + ("PASS" if assets_name_pass else "FAIL")
)

print(
    "Audit evidence created: "
    + ("PASS" if audit_output_pass else "FAIL")
)

print(
    "Unmatched evidence created: "
    + ("PASS" if unmatched_output_pass else "FAIL")
)

overall_pass = all([
    turnover_rows_pass,
    assets_rows_pass,
    turnover_name_pass,
    assets_name_pass,
    audit_output_pass,
    unmatched_output_pass,
])

print()
print(
    "STEP 4C-1 EXECUTION VALIDATION: "
    + ("PASS" if overall_pass else "FAIL")
)

print()
print(
    "Important: PASS means the audit executed "
    "correctly; it does NOT automatically mean "
    "the join is safe."
)

print()
print(f"Audit output: {AUDIT_OUT.as_posix()}")
print(
    f"Unmatched output: "
    f"{UNMATCHED_OUT.as_posix()}"
)

print()
print("No source datasets were modified.")
print("No merged analytical dataset was created.")
print("Nothing has been staged, committed or pushed.")
print("=" * 112)
