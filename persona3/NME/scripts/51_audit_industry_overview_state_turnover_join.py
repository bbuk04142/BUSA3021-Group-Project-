from pathlib import Path
import pandas as pd
import re
import unicodedata

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"
OUT_DIR.mkdir(parents=True, exist_ok=True)

OVERVIEW_FILE = (
    DATA_DIR / "industry" /
    "nme_industry_overview_2024_25.csv"
)

STATE_TURNOVER_FILE = (
    DATA_DIR / "industry" /
    "nme_industry_state_turnover_2024_25.csv"
)

AUDIT_OUT = (
    OUT_DIR /
    "04g_industry_overview_state_turnover_join_audit.csv"
)

CARDINALITY_OUT = (
    OUT_DIR /
    "04g_industry_state_cardinality.csv"
)

UNMATCHED_OUT = (
    OUT_DIR /
    "04g_industry_overview_state_turnover_unmatched.csv"
)


# ------------------------------------------------------------
# Conservative label normalisation.
#
# This only standardises case, whitespace, punctuation and &.
# It does NOT manually map semantically different labels.
# ------------------------------------------------------------

def normalise_label(value):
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

overview = pd.read_csv(OVERVIEW_FILE)
state_turnover = pd.read_csv(STATE_TURNOVER_FILE)

if "Industry" not in overview.columns:
    raise ValueError(
        "Industry Overview is missing required Industry column."
    )

if "Industry" not in state_turnover.columns:
    raise ValueError(
        "Industry×State Turnover is missing required Industry column."
    )

if "State" not in state_turnover.columns:
    raise ValueError(
        "Industry×State Turnover is missing required State column."
    )


# ------------------------------------------------------------
# Prepare Industry keys
# ------------------------------------------------------------

overview_work = overview.copy()
state_turnover_work = state_turnover.copy()

overview_work["Industry_Key"] = (
    overview_work["Industry"]
    .apply(normalise_label)
)

state_turnover_work["Industry_Key"] = (
    state_turnover_work["Industry"]
    .apply(normalise_label)
)


# ------------------------------------------------------------
# Dataset structure
# ------------------------------------------------------------

overview_rows = len(overview_work)
state_turnover_rows = len(state_turnover_work)

overview_unique_original = int(
    overview_work["Industry"]
    .dropna()
    .nunique()
)

state_turnover_unique_original = int(
    state_turnover_work["Industry"]
    .dropna()
    .nunique()
)

overview_unique_normalised = int(
    overview_work["Industry_Key"]
    .dropna()
    .nunique()
)

state_turnover_unique_normalised = int(
    state_turnover_work["Industry_Key"]
    .dropna()
    .nunique()
)

unique_states = int(
    state_turnover_work["State"]
    .dropna()
    .nunique()
)


# ------------------------------------------------------------
# Exact original-label overlap
# ------------------------------------------------------------

overview_exact = set(
    overview_work["Industry"].dropna()
)

state_turnover_exact = set(
    state_turnover_work["Industry"].dropna()
)

exact_overlap = (
    overview_exact
    & state_turnover_exact
)

overview_only_exact = (
    overview_exact
    - state_turnover_exact
)

state_turnover_only_exact = (
    state_turnover_exact
    - overview_exact
)


# ------------------------------------------------------------
# Normalised-label overlap
# ------------------------------------------------------------

overview_keys = set(
    overview_work["Industry_Key"].dropna()
)

state_turnover_keys = set(
    state_turnover_work["Industry_Key"].dropna()
)

normalised_overlap = (
    overview_keys
    & state_turnover_keys
)

overview_only_normalised = (
    overview_keys
    - state_turnover_keys
)

state_turnover_only_normalised = (
    state_turnover_keys
    - overview_keys
)


# ------------------------------------------------------------
# Key frequency / cardinality
# ------------------------------------------------------------

overview_counts = (
    overview_work
    .groupby("Industry_Key")
    .size()
    .rename("Overview_Row_Count")
)

state_turnover_counts = (
    state_turnover_work
    .groupby("Industry_Key")
    .size()
    .rename("State_Turnover_Row_Count")
)

cardinality_df = pd.concat(
    [overview_counts, state_turnover_counts],
    axis=1
).fillna(0).reset_index()

cardinality_df[
    "Overview_Row_Count"
] = cardinality_df[
    "Overview_Row_Count"
].astype(int)

cardinality_df[
    "State_Turnover_Row_Count"
] = cardinality_df[
    "State_Turnover_Row_Count"
].astype(int)


# ------------------------------------------------------------
# Count distinct States per Industry
# ------------------------------------------------------------

state_counts = (
    state_turnover_work
    .groupby("Industry_Key")["State"]
    .nunique()
    .rename("Distinct_State_Count")
    .reset_index()
)

cardinality_df = cardinality_df.merge(
    state_counts,
    on="Industry_Key",
    how="left"
)

cardinality_df[
    "Distinct_State_Count"
] = (
    cardinality_df["Distinct_State_Count"]
    .fillna(0)
    .astype(int)
)


# ------------------------------------------------------------
# Preserve original labels for evidence
# ------------------------------------------------------------

overview_labels = (
    overview_work
    .groupby("Industry_Key")["Industry"]
    .apply(
        lambda s: " | ".join(
            sorted(set(map(str, s.dropna())))
        )
    )
    .rename("Overview_Original_Label")
    .reset_index()
)

turnover_labels = (
    state_turnover_work
    .groupby("Industry_Key")["Industry"]
    .apply(
        lambda s: " | ".join(
            sorted(set(map(str, s.dropna())))
        )
    )
    .rename("State_Turnover_Original_Label")
    .reset_index()
)

cardinality_df = cardinality_df.merge(
    overview_labels,
    on="Industry_Key",
    how="left"
)

cardinality_df = cardinality_df.merge(
    turnover_labels,
    on="Industry_Key",
    how="left"
)


# ------------------------------------------------------------
# Relationship classification
# ------------------------------------------------------------

def classify_relationship(row):

    left = row["Overview_Row_Count"]
    right = row["State_Turnover_Row_Count"]

    if left == 0 or right == 0:
        return "UNMATCHED"

    if left == 1 and right == 1:
        return "1:1"

    if left == 1 and right > 1:
        return "1:M"

    if left > 1 and right == 1:
        return "M:1"

    return "M:M"


cardinality_df["Relationship"] = (
    cardinality_df.apply(
        classify_relationship,
        axis=1
    )
)

cardinality_df[
    "Industry_Level_Value_Repetition_Risk"
] = cardinality_df[
    "State_Turnover_Row_Count"
].apply(
    lambda x: "YES" if x > 1 else "NO"
)


# ------------------------------------------------------------
# Expected join behaviour
# ------------------------------------------------------------

matched_cardinality = cardinality_df[
    cardinality_df["Industry_Key"].isin(
        normalised_overlap
    )
].copy()

expected_join_rows = int(
    (
        matched_cardinality["Overview_Row_Count"]
        * matched_cardinality["State_Turnover_Row_Count"]
    ).sum()
)

stateside_matching_rows = int(
    state_turnover_work[
        state_turnover_work["Industry_Key"].isin(
            overview_keys
        )
    ].shape[0]
)

industries_with_repetition = int(
    (
        matched_cardinality[
            "Industry_Level_Value_Repetition_Risk"
        ] == "YES"
    ).sum()
)


# ------------------------------------------------------------
# Overall cardinality
# ------------------------------------------------------------

if matched_cardinality.empty:
    overall_cardinality = "NO MATCH"
    multiplication_risk = "NOT ASSESSABLE"

else:
    max_left = int(
        matched_cardinality[
            "Overview_Row_Count"
        ].max()
    )

    max_right = int(
        matched_cardinality[
            "State_Turnover_Row_Count"
        ].max()
    )

    if max_left == 1 and max_right == 1:
        overall_cardinality = "1:1"
        multiplication_risk = "LOW"

    elif max_left == 1 and max_right > 1:
        overall_cardinality = "1:M"
        multiplication_risk = "PRESENT"

    elif max_left > 1 and max_right == 1:
        overall_cardinality = "M:1"
        multiplication_risk = "PRESENT"

    else:
        overall_cardinality = "M:M"
        multiplication_risk = "HIGH"


# ------------------------------------------------------------
# Build unmatched evidence using ORIGINAL labels
# ------------------------------------------------------------

unmatched_rows = []

for label in sorted(overview_only_exact):
    unmatched_rows.append({
        "Source": "Industry Overview",
        "Original_Industry_Label": label,
        "Normalised_Industry_Key": normalise_label(label),
        "Match_Level": "NO EXACT ORIGINAL-LABEL MATCH",
    })

for label in sorted(state_turnover_only_exact):
    unmatched_rows.append({
        "Source": "Industry×State Turnover",
        "Original_Industry_Label": label,
        "Normalised_Industry_Key": normalise_label(label),
        "Match_Level": "NO EXACT ORIGINAL-LABEL MATCH",
    })

unmatched_df = pd.DataFrame(
    unmatched_rows,
    columns=[
        "Source",
        "Original_Industry_Label",
        "Normalised_Industry_Key",
        "Match_Level",
    ]
)

unmatched_df.to_csv(
    UNMATCHED_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Preliminary join judgement
#
# SAFE is intentionally not assigned merely because labels
# match. A 1:M relationship repeats Industry Overview values,
# and scope must remain explicit.
# ------------------------------------------------------------

if (
    len(normalised_overlap) > 0
    and overall_cardinality == "1:M"
):
    join_judgement = "CONDITIONAL"
else:
    join_judgement = "REQUIRES REVIEW"


scope_note = (
    "Industry Overview contains industry-level CME context, "
    "while Industry×State Turnover contains Top100 turnover "
    "observations by Industry and State. A join on Industry "
    "can repeat one Industry Overview row across multiple "
    "State rows. Industry-level measures must not be summed "
    "after the join without preserving original granularity."
)


# ------------------------------------------------------------
# Save detailed cardinality evidence
# ------------------------------------------------------------

cardinality_df = cardinality_df.sort_values(
    "Industry_Key"
).reset_index(drop=True)

cardinality_df.to_csv(
    CARDINALITY_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Save audit summary
# ------------------------------------------------------------

audit = pd.DataFrame([
    {
        "Audit_Item": "Industry Overview rows",
        "Result": overview_rows,
    },
    {
        "Audit_Item": "Industry×State Turnover rows",
        "Result": state_turnover_rows,
    },
    {
        "Audit_Item": "Industry Overview unique original labels",
        "Result": overview_unique_original,
    },
    {
        "Audit_Item": "Industry×State unique original labels",
        "Result": state_turnover_unique_original,
    },
    {
        "Audit_Item": "Industry×State unique States",
        "Result": unique_states,
    },
    {
        "Audit_Item": "Exact original-label overlap",
        "Result": len(exact_overlap),
    },
    {
        "Audit_Item": "Normalised-label overlap",
        "Result": len(normalised_overlap),
    },
    {
        "Audit_Item": "Industry Overview only after normalisation",
        "Result": len(overview_only_normalised),
    },
    {
        "Audit_Item": "Industry×State only after normalisation",
        "Result": len(state_turnover_only_normalised),
    },
    {
        "Audit_Item": "Overall cardinality",
        "Result": overall_cardinality,
    },
    {
        "Audit_Item": "Expected matched inner-join rows",
        "Result": expected_join_rows,
    },
    {
        "Audit_Item": "Industries with repetition risk",
        "Result": industries_with_repetition,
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

print("=" * 120)
print(
    "STEP 4C-5 — INDUSTRY OVERVIEW ↔ "
    "INDUSTRY×STATE TURNOVER JOIN AUDIT"
)
print("=" * 120)
print()

print("DATASET STRUCTURE")
print("-" * 120)

print(
    f"Industry Overview: "
    f"{overview_rows} rows, "
    f"{overview_unique_original} unique original Industry labels"
)

print(
    f"Industry×State Turnover: "
    f"{state_turnover_rows} rows, "
    f"{state_turnover_unique_original} unique Industry labels, "
    f"{unique_states} unique States"
)

print()

print("INDUSTRY LABEL OVERLAP")
print("-" * 120)

print(
    f"Exact original-label overlap: "
    f"{len(exact_overlap)}"
)

print(
    f"Normalised-label overlap: "
    f"{len(normalised_overlap)}"
)

print(
    f"Industry Overview only after normalisation: "
    f"{len(overview_only_normalised)}"
)

print(
    f"Industry×State only after normalisation: "
    f"{len(state_turnover_only_normalised)}"
)

print()

print("Exact matched labels:")
for label in sorted(exact_overlap):
    print(f"  {label}")

if overview_only_exact:
    print()
    print("Industry Overview labels without exact match:")
    for label in sorted(overview_only_exact):
        print(f"  {label}")

if state_turnover_only_exact:
    print()
    print("Industry×State labels without exact match:")
    for label in sorted(state_turnover_only_exact):
        print(f"  {label}")


print()
print("INDUSTRY-LEVEL CARDINALITY")
print("-" * 120)

for _, row in cardinality_df.iterrows():

    overview_label = (
        row["Overview_Original_Label"]
        if pd.notna(row["Overview_Original_Label"])
        else "-"
    )

    turnover_label = (
        row["State_Turnover_Original_Label"]
        if pd.notna(row["State_Turnover_Original_Label"])
        else "-"
    )

    print(
        f"  Key={row['Industry_Key']} | "
        f"Overview='{overview_label}' | "
        f"StateTurnover='{turnover_label}' | "
        f"Overview rows={row['Overview_Row_Count']} | "
        f"State rows={row['State_Turnover_Row_Count']} | "
        f"States={row['Distinct_State_Count']} | "
        f"Relationship={row['Relationship']} | "
        f"Repetition risk="
        f"{row['Industry_Level_Value_Repetition_Risk']}"
    )


print()
print("JOIN BEHAVIOUR")
print("-" * 120)

print(
    f"Overall matched cardinality: "
    f"{overall_cardinality}"
)

print(
    f"Expected rows from matched Industry inner join: "
    f"{expected_join_rows}"
)

print(
    f"Actual State×Industry rows whose Industry "
    f"matches Overview: {stateside_matching_rows}"
)

print(
    f"Matched Industries with repetition risk: "
    f"{industries_with_repetition}"
)

print(
    f"Row multiplication risk: "
    f"{multiplication_risk}"
)


print()
print("ANALYTICAL RISK")
print("-" * 120)

print(
    "Joining on Industry can repeat one Industry Overview "
    "row across multiple State rows."
)

print(
    "Industry-level measures must NOT be summed across "
    "those repeated rows."
)

print(
    "Industry naming must also remain explicit because "
    "other NME datasets contain known label variations; "
    "this audit does not invent a semantic crosswalk."
)


print()
print("SCOPE COMPATIBILITY")
print("-" * 120)

print(
    "Industry Overview scope: industry-level CME context"
)

print(
    "Industry×State turnover scope: "
    "Top100 turnover by Industry and State"
)

print(
    "Scope compatibility: CONDITIONAL"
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
print("=" * 120)
print("VALIDATION")
print("=" * 120)

overview_structure_pass = (
    overview_rows > 0
    and overview_unique_original > 0
)

state_turnover_structure_pass = (
    state_turnover_rows > 0
    and state_turnover_unique_original > 0
    and unique_states > 0
)

join_row_pass = (
    expected_join_rows
    == stateside_matching_rows
)

audit_pass = AUDIT_OUT.exists()
cardinality_pass = CARDINALITY_OUT.exists()
unmatched_pass = UNMATCHED_OUT.exists()

print(
    "Industry Overview structure readable: "
    + (
        "PASS"
        if overview_structure_pass
        else "FAIL"
    )
)

print(
    "Industry×State structure readable: "
    + (
        "PASS"
        if state_turnover_structure_pass
        else "FAIL"
    )
)

print(
    "Expected matched join-row calculation valid: "
    + ("PASS" if join_row_pass else "FAIL")
)

print(
    "Audit evidence created: "
    + ("PASS" if audit_pass else "FAIL")
)

print(
    "Cardinality evidence created: "
    + ("PASS" if cardinality_pass else "FAIL")
)

print(
    "Unmatched evidence created: "
    + ("PASS" if unmatched_pass else "FAIL")
)

overall_pass = all([
    overview_structure_pass,
    state_turnover_structure_pass,
    join_row_pass,
    audit_pass,
    cardinality_pass,
    unmatched_pass,
])

print()
print(
    "STEP 4C-5 EXECUTION VALIDATION: "
    + ("PASS" if overall_pass else "FAIL")
)

print()
print(
    "Important: execution PASS does not automatically "
    "mean Industry labels are semantically interchangeable "
    "across all NME datasets."
)

print()
print(f"Audit output: {AUDIT_OUT.as_posix()}")

print(
    f"Cardinality output: "
    f"{CARDINALITY_OUT.as_posix()}"
)

print(
    f"Unmatched output: "
    f"{UNMATCHED_OUT.as_posix()}"
)

print()
print("No source datasets were modified.")
print("No final analytical dataset was created.")
print("Nothing has been staged, committed or pushed.")
print("=" * 120)
