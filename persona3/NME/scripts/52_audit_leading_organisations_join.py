from pathlib import Path
import pandas as pd
import re
import unicodedata

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"
OUT_DIR.mkdir(parents=True, exist_ok=True)

INDUSTRY_FILE = (
    DATA_DIR / "industry" /
    "nme_industry_leading_organisations_2024_25.csv"
)

STATE_FILE = (
    DATA_DIR / "state" /
    "nme_state_leading_organisations_2024_25.csv"
)

AUDIT_OUT = (
    OUT_DIR /
    "04h_leading_organisations_join_audit.csv"
)

MATCH_OUT = (
    OUT_DIR /
    "04h_leading_organisations_matches.csv"
)

UNMATCHED_OUT = (
    OUT_DIR /
    "04h_leading_organisations_unmatched.csv"
)

DUPLICATE_OUT = (
    OUT_DIR /
    "04h_leading_organisations_duplicate_keys.csv"
)


# ------------------------------------------------------------
# Conservative organisation-name normalisation.
#
# This is only for detecting superficial formatting
# differences. It does not create semantic entity mappings.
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
# Load datasets
# ------------------------------------------------------------

industry = pd.read_csv(INDUSTRY_FILE)
state = pd.read_csv(STATE_FILE)

if "Organisation" not in industry.columns:
    raise ValueError(
        "Industry Leading Organisations dataset is missing "
        "the Organisation column."
    )

if "Organisation" not in state.columns:
    raise ValueError(
        "State Leading Organisations dataset is missing "
        "the Organisation column."
    )


# ------------------------------------------------------------
# Prepare keys
# ------------------------------------------------------------

industry_work = industry.copy()
state_work = state.copy()

industry_work["Organisation_Key"] = (
    industry_work["Organisation"]
    .apply(normalise_name)
)

state_work["Organisation_Key"] = (
    state_work["Organisation"]
    .apply(normalise_name)
)


# ------------------------------------------------------------
# Basic structure
# ------------------------------------------------------------

industry_rows = len(industry_work)
state_rows = len(state_work)

industry_non_null = int(
    industry_work["Organisation"]
    .notna()
    .sum()
)

state_non_null = int(
    state_work["Organisation"]
    .notna()
    .sum()
)

industry_unique_original = int(
    industry_work["Organisation"]
    .dropna()
    .nunique()
)

state_unique_original = int(
    state_work["Organisation"]
    .dropna()
    .nunique()
)

industry_unique_normalised = int(
    industry_work["Organisation_Key"]
    .dropna()
    .nunique()
)

state_unique_normalised = int(
    state_work["Organisation_Key"]
    .dropna()
    .nunique()
)


# ------------------------------------------------------------
# Exact overlap
# ------------------------------------------------------------

industry_exact_names = set(
    industry_work["Organisation"].dropna()
)

state_exact_names = set(
    state_work["Organisation"].dropna()
)

exact_overlap = (
    industry_exact_names
    & state_exact_names
)

industry_only_exact = (
    industry_exact_names
    - state_exact_names
)

state_only_exact = (
    state_exact_names
    - industry_exact_names
)


# ------------------------------------------------------------
# Normalised overlap
# ------------------------------------------------------------

industry_keys = set(
    industry_work["Organisation_Key"].dropna()
)

state_keys = set(
    state_work["Organisation_Key"].dropna()
)

normalised_overlap = (
    industry_keys
    & state_keys
)

industry_only_normalised = (
    industry_keys
    - state_keys
)

state_only_normalised = (
    state_keys
    - industry_keys
)


# ------------------------------------------------------------
# Key frequency
# ------------------------------------------------------------

industry_counts = (
    industry_work
    .groupby("Organisation_Key")
    .size()
    .rename("Industry_Row_Count")
)

state_counts = (
    state_work
    .groupby("Organisation_Key")
    .size()
    .rename("State_Row_Count")
)

key_counts = pd.concat(
    [industry_counts, state_counts],
    axis=1
).fillna(0).reset_index()

key_counts["Industry_Row_Count"] = (
    key_counts["Industry_Row_Count"]
    .astype(int)
)

key_counts["State_Row_Count"] = (
    key_counts["State_Row_Count"]
    .astype(int)
)


# ------------------------------------------------------------
# Cardinality classification
# ------------------------------------------------------------

def classify_relationship(row):

    left = row["Industry_Row_Count"]
    right = row["State_Row_Count"]

    if left == 0 or right == 0:
        return "UNMATCHED"

    if left == 1 and right == 1:
        return "1:1"

    if left == 1 and right > 1:
        return "1:M"

    if left > 1 and right == 1:
        return "M:1"

    return "M:M"


key_counts["Relationship"] = (
    key_counts.apply(
        classify_relationship,
        axis=1
    )
)


# ------------------------------------------------------------
# Duplicate evidence
# ------------------------------------------------------------

industry_duplicate_keys = set(
    industry_counts[
        industry_counts > 1
    ].index
)

state_duplicate_keys = set(
    state_counts[
        state_counts > 1
    ].index
)

duplicate_keys = (
    industry_duplicate_keys
    | state_duplicate_keys
)

duplicate_rows = []

for key in sorted(duplicate_keys):

    industry_subset = industry_work[
        industry_work["Organisation_Key"] == key
    ]

    state_subset = state_work[
        state_work["Organisation_Key"] == key
    ]

    for _, row in industry_subset.iterrows():
        duplicate_rows.append({
            "Organisation_Key": key,
            "Source": "Industry Leading Organisations",
            "Organisation": row.get("Organisation"),
            "State": row.get("State"),
            "Industry": row.get("Industry"),
        })

    for _, row in state_subset.iterrows():
        duplicate_rows.append({
            "Organisation_Key": key,
            "Source": "State Leading Organisations",
            "Organisation": row.get("Organisation"),
            "State": row.get("State"),
            "Industry": row.get("Industry"),
        })

duplicate_df = pd.DataFrame(
    duplicate_rows,
    columns=[
        "Organisation_Key",
        "Source",
        "Organisation",
        "State",
        "Industry",
    ]
)

duplicate_df.to_csv(
    DUPLICATE_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Prepare selected columns for matched evidence
# ------------------------------------------------------------

industry_columns = [
    col for col in [
        "Organisation",
        "State",
        "Industry",
        "National_Rank",
    ]
    if col in industry_work.columns
]

state_columns = [
    col for col in [
        "Organisation",
        "State",
        "Industry",
        "National_Rank",
        "State_Rank",
    ]
    if col in state_work.columns
]

industry_selected = industry_work[
    industry_columns + ["Organisation_Key"]
].copy()

state_selected = state_work[
    state_columns + ["Organisation_Key"]
].copy()

industry_selected = industry_selected.rename(
    columns={
        col: f"IndustrySource_{col}"
        for col in industry_columns
    }
)

state_selected = state_selected.rename(
    columns={
        col: f"StateSource_{col}"
        for col in state_columns
    }
)


# ------------------------------------------------------------
# Actual matched join
#
# No validate='one_to_one' is used here because detecting
# non-1:1 relationships is part of the audit itself.
# ------------------------------------------------------------

matched = industry_selected.merge(
    state_selected,
    on="Organisation_Key",
    how="inner"
)


# ------------------------------------------------------------
# Compare State and Industry attributes where available
# ------------------------------------------------------------

industry_state_col = "IndustrySource_State"
state_state_col = "StateSource_State"

if (
    industry_state_col in matched.columns
    and state_state_col in matched.columns
):
    matched["State_Attribute_Match"] = (
        matched[industry_state_col]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.upper()
        ==
        matched[state_state_col]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.upper()
    )

    state_attribute_comparable = int(
        (
            matched[industry_state_col].notna()
            & matched[state_state_col].notna()
        ).sum()
    )

    state_attribute_matches = int(
        (
            matched["State_Attribute_Match"]
            & matched[industry_state_col].notna()
            & matched[state_state_col].notna()
        ).sum()
    )

else:
    matched["State_Attribute_Match"] = pd.NA
    state_attribute_comparable = 0
    state_attribute_matches = 0


industry_industry_col = "IndustrySource_Industry"
state_industry_col = "StateSource_Industry"

if (
    industry_industry_col in matched.columns
    and state_industry_col in matched.columns
):
    matched["Industry_Attribute_Match"] = (
        matched[industry_industry_col]
        .apply(normalise_name)
        ==
        matched[state_industry_col]
        .apply(normalise_name)
    )

    industry_attribute_comparable = int(
        (
            matched[industry_industry_col].notna()
            & matched[state_industry_col].notna()
        ).sum()
    )

    industry_attribute_matches = int(
        (
            matched["Industry_Attribute_Match"]
            & matched[industry_industry_col].notna()
            & matched[state_industry_col].notna()
        ).sum()
    )

else:
    matched["Industry_Attribute_Match"] = pd.NA
    industry_attribute_comparable = 0
    industry_attribute_matches = 0


matched.to_csv(
    MATCH_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Unmatched evidence
# ------------------------------------------------------------

unmatched_rows = []

industry_unmatched = industry_work[
    ~industry_work["Organisation_Key"]
    .isin(normalised_overlap)
]

for _, row in industry_unmatched.iterrows():
    unmatched_rows.append({
        "Source": "Industry Leading Organisations",
        "Organisation": row["Organisation"],
        "Organisation_Key": row["Organisation_Key"],
        "State": row.get("State"),
        "Industry": row.get("Industry"),
    })

state_unmatched = state_work[
    ~state_work["Organisation_Key"]
    .isin(normalised_overlap)
]

for _, row in state_unmatched.iterrows():
    unmatched_rows.append({
        "Source": "State Leading Organisations",
        "Organisation": row["Organisation"],
        "Organisation_Key": row["Organisation_Key"],
        "State": row.get("State"),
        "Industry": row.get("Industry"),
    })

unmatched_df = pd.DataFrame(
    unmatched_rows,
    columns=[
        "Source",
        "Organisation",
        "Organisation_Key",
        "State",
        "Industry",
    ]
)

unmatched_df.to_csv(
    UNMATCHED_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Overall cardinality for MATCHED organisations
# ------------------------------------------------------------

matched_counts = key_counts[
    key_counts["Organisation_Key"]
    .isin(normalised_overlap)
].copy()

relationship_counts = (
    matched_counts["Relationship"]
    .value_counts()
    .to_dict()
)

matched_1_to_1 = int(
    relationship_counts.get("1:1", 0)
)

matched_1_to_many = int(
    relationship_counts.get("1:M", 0)
)

matched_many_to_1 = int(
    relationship_counts.get("M:1", 0)
)

matched_many_to_many = int(
    relationship_counts.get("M:M", 0)
)

if matched_counts.empty:
    overall_cardinality = "NO MATCH"
    multiplication_risk = "NOT ASSESSABLE"

elif matched_many_to_many > 0:
    overall_cardinality = "MIXED / M:M PRESENT"
    multiplication_risk = "HIGH"

elif (
    matched_1_to_many > 0
    or matched_many_to_1 > 0
):
    overall_cardinality = "MIXED / NON-1:1 PRESENT"
    multiplication_risk = "PRESENT"

else:
    overall_cardinality = "1:1"
    multiplication_risk = "LOW"


# ------------------------------------------------------------
# Compare expected merge rows
# ------------------------------------------------------------

expected_merge_rows = int(
    (
        matched_counts["Industry_Row_Count"]
        * matched_counts["State_Row_Count"]
    ).sum()
)

actual_merge_rows = len(matched)


# ------------------------------------------------------------
# Preliminary judgement
# ------------------------------------------------------------

if (
    len(normalised_overlap) == 0
):
    join_judgement = "UNSAFE"

elif multiplication_risk in {
    "PRESENT",
    "HIGH",
}:
    join_judgement = "CONDITIONAL"

else:
    join_judgement = "CONDITIONAL"


judgement_note = (
    "Organisation can link overlapping records, but the two "
    "leading-organisation tables are not assumed to contain "
    "identical organisation populations. Any duplicate "
    "organisation key or inconsistent State/Industry attribute "
    "must be reviewed before analytical merging."
)


# ------------------------------------------------------------
# Audit summary
# ------------------------------------------------------------

audit = pd.DataFrame([
    {
        "Audit_Item": "Industry Leading rows",
        "Result": industry_rows,
    },
    {
        "Audit_Item": "State Leading rows",
        "Result": state_rows,
    },
    {
        "Audit_Item": "Industry unique original organisations",
        "Result": industry_unique_original,
    },
    {
        "Audit_Item": "State unique original organisations",
        "Result": state_unique_original,
    },
    {
        "Audit_Item": "Industry unique normalised organisations",
        "Result": industry_unique_normalised,
    },
    {
        "Audit_Item": "State unique normalised organisations",
        "Result": state_unique_normalised,
    },
    {
        "Audit_Item": "Exact organisation overlap",
        "Result": len(exact_overlap),
    },
    {
        "Audit_Item": "Normalised organisation overlap",
        "Result": len(normalised_overlap),
    },
    {
        "Audit_Item": "Industry-only after normalisation",
        "Result": len(industry_only_normalised),
    },
    {
        "Audit_Item": "State-only after normalisation",
        "Result": len(state_only_normalised),
    },
    {
        "Audit_Item": "Industry duplicate organisation keys",
        "Result": len(industry_duplicate_keys),
    },
    {
        "Audit_Item": "State duplicate organisation keys",
        "Result": len(state_duplicate_keys),
    },
    {
        "Audit_Item": "Matched 1:1 organisation keys",
        "Result": matched_1_to_1,
    },
    {
        "Audit_Item": "Matched 1:M organisation keys",
        "Result": matched_1_to_many,
    },
    {
        "Audit_Item": "Matched M:1 organisation keys",
        "Result": matched_many_to_1,
    },
    {
        "Audit_Item": "Matched M:M organisation keys",
        "Result": matched_many_to_many,
    },
    {
        "Audit_Item": "Expected matched merge rows",
        "Result": expected_merge_rows,
    },
    {
        "Audit_Item": "Actual matched merge rows",
        "Result": actual_merge_rows,
    },
    {
        "Audit_Item": "Comparable State attributes",
        "Result": state_attribute_comparable,
    },
    {
        "Audit_Item": "Matching State attributes",
        "Result": state_attribute_matches,
    },
    {
        "Audit_Item": "Comparable Industry attributes",
        "Result": industry_attribute_comparable,
    },
    {
        "Audit_Item": "Matching Industry attributes",
        "Result": industry_attribute_matches,
    },
    {
        "Audit_Item": "Overall cardinality",
        "Result": overall_cardinality,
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
        "Audit_Item": "Judgement note",
        "Result": judgement_note,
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

print("=" * 122)
print(
    "STEP 4C-6 — INDUSTRY LEADING ORGANISATIONS ↔ "
    "STATE LEADING ORGANISATIONS JOIN AUDIT"
)
print("=" * 122)
print()

print("DATASET STRUCTURE")
print("-" * 122)

print(
    f"Industry Leading Organisations: "
    f"{industry_rows} rows | "
    f"{industry_unique_original} unique original organisations | "
    f"{industry_unique_normalised} unique normalised keys"
)

print(
    f"State Leading Organisations: "
    f"{state_rows} rows | "
    f"{state_unique_original} unique original organisations | "
    f"{state_unique_normalised} unique normalised keys"
)


print()
print("ORGANISATION OVERLAP")
print("-" * 122)

print(
    f"Exact organisation overlap: "
    f"{len(exact_overlap)}"
)

print(
    f"Normalised organisation overlap: "
    f"{len(normalised_overlap)}"
)

print(
    f"Industry-only after normalisation: "
    f"{len(industry_only_normalised)}"
)

print(
    f"State-only after normalisation: "
    f"{len(state_only_normalised)}"
)


print()
print("DUPLICATE ORGANISATION KEYS")
print("-" * 122)

print(
    f"Industry table duplicate keys: "
    f"{len(industry_duplicate_keys)}"
)

print(
    f"State table duplicate keys: "
    f"{len(state_duplicate_keys)}"
)

if duplicate_df.empty:
    print("No duplicate organisation keys detected.")
else:
    print()

    for key in sorted(duplicate_keys):
        print(f"Key: {key}")

        subset = duplicate_df[
            duplicate_df["Organisation_Key"] == key
        ]

        for _, row in subset.iterrows():
            print(
                f"  {row['Source']} | "
                f"{row['Organisation']} | "
                f"State={row['State']} | "
                f"Industry={row['Industry']}"
            )


print()
print("MATCHED CARDINALITY")
print("-" * 122)

print(
    f"Matched 1:1 keys: "
    f"{matched_1_to_1}"
)

print(
    f"Matched 1:M keys: "
    f"{matched_1_to_many}"
)

print(
    f"Matched M:1 keys: "
    f"{matched_many_to_1}"
)

print(
    f"Matched M:M keys: "
    f"{matched_many_to_many}"
)

print(
    f"Expected matched merge rows: "
    f"{expected_merge_rows}"
)

print(
    f"Actual matched merge rows: "
    f"{actual_merge_rows}"
)

print(
    f"Overall cardinality: "
    f"{overall_cardinality}"
)

print(
    f"Row multiplication risk: "
    f"{multiplication_risk}"
)


print()
print("ATTRIBUTE CONSISTENCY")
print("-" * 122)

print(
    f"Comparable State attributes: "
    f"{state_attribute_comparable}"
)

print(
    f"Matching State attributes: "
    f"{state_attribute_matches}"
)

if state_attribute_comparable > 0:
    print(
        f"State attribute match rate: "
        f"{state_attribute_matches / state_attribute_comparable:.2%}"
    )

print(
    f"Comparable Industry attributes: "
    f"{industry_attribute_comparable}"
)

print(
    f"Matching Industry attributes: "
    f"{industry_attribute_matches}"
)

if industry_attribute_comparable > 0:
    print(
        f"Industry attribute match rate: "
        f"{industry_attribute_matches / industry_attribute_comparable:.2%}"
    )


# ------------------------------------------------------------
# Show inconsistencies
# ------------------------------------------------------------

if (
    "State_Attribute_Match" in matched.columns
    and state_attribute_comparable > state_attribute_matches
):
    print()
    print("STATE ATTRIBUTE MISMATCHES")
    print("-" * 122)

    mismatches = matched[
        (matched["State_Attribute_Match"] == False)
        & matched[industry_state_col].notna()
        & matched[state_state_col].notna()
    ]

    for _, row in mismatches.iterrows():
        print(
            f"  {row.get('IndustrySource_Organisation')} | "
            f"Industry source State="
            f"{row.get(industry_state_col)} | "
            f"State source State="
            f"{row.get(state_state_col)}"
        )


if (
    "Industry_Attribute_Match" in matched.columns
    and industry_attribute_comparable > industry_attribute_matches
):
    print()
    print("INDUSTRY ATTRIBUTE MISMATCHES")
    print("-" * 122)

    mismatches = matched[
        (matched["Industry_Attribute_Match"] == False)
        & matched[industry_industry_col].notna()
        & matched[state_industry_col].notna()
    ]

    for _, row in mismatches.iterrows():
        print(
            f"  {row.get('IndustrySource_Organisation')} | "
            f"Industry source Industry="
            f"{row.get(industry_industry_col)} | "
            f"State source Industry="
            f"{row.get(state_industry_col)}"
        )


print()
print("PRELIMINARY JOIN JUDGEMENT")
print("-" * 122)

print(
    f"Judgement: {join_judgement}"
)

print(
    "Organisation is the candidate join dimension. "
    "Rank is not treated as a universal join key."
)

print(
    "Only overlapping organisations can be linked, and "
    "duplicate keys or conflicting attributes must be "
    "handled before analytical use."
)


# ------------------------------------------------------------
# Validation
# ------------------------------------------------------------

print()
print("=" * 122)
print("VALIDATION")
print("=" * 122)

industry_structure_pass = (
    industry_rows > 0
    and industry_non_null == industry_rows
    and industry_unique_normalised > 0
)

state_structure_pass = (
    state_rows > 0
    and state_non_null == state_rows
    and state_unique_normalised > 0
)

merge_count_pass = (
    expected_merge_rows
    == actual_merge_rows
)

audit_pass = AUDIT_OUT.exists()
match_pass = MATCH_OUT.exists()
unmatched_pass = UNMATCHED_OUT.exists()
duplicate_pass = DUPLICATE_OUT.exists()

print(
    "Industry Leading structure readable: "
    + (
        "PASS"
        if industry_structure_pass
        else "FAIL"
    )
)

print(
    "State Leading structure readable: "
    + (
        "PASS"
        if state_structure_pass
        else "FAIL"
    )
)

print(
    "Expected merge-row calculation valid: "
    + ("PASS" if merge_count_pass else "FAIL")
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

print(
    "Duplicate-key evidence created: "
    + ("PASS" if duplicate_pass else "FAIL")
)

overall_pass = all([
    industry_structure_pass,
    state_structure_pass,
    merge_count_pass,
    audit_pass,
    match_pass,
    unmatched_pass,
    duplicate_pass,
])

print()
print(
    "STEP 4C-6 EXECUTION VALIDATION: "
    + ("PASS" if overall_pass else "FAIL")
)

print()
print(
    "Important: execution PASS does not automatically "
    "mean all overlapping organisation records are "
    "analytically interchangeable."
)

print()
print(f"Audit output: {AUDIT_OUT.as_posix()}")
print(f"Matched output: {MATCH_OUT.as_posix()}")
print(f"Unmatched output: {UNMATCHED_OUT.as_posix()}")
print(f"Duplicate output: {DUPLICATE_OUT.as_posix()}")

print()
print("No source datasets were modified.")
print("No final analytical dataset was created.")
print("Nothing has been staged, committed or pushed.")
print("=" * 122)
