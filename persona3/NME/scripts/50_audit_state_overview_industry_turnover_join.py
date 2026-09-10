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

STATE_INDUSTRY_FILE = (
    DATA_DIR / "industry" /
    "nme_industry_state_turnover_2024_25.csv"
)

AUDIT_OUT = (
    OUT_DIR /
    "04f_state_overview_industry_turnover_join_audit.csv"
)

CARDINALITY_OUT = (
    OUT_DIR /
    "04f_state_industry_cardinality.csv"
)

UNMATCHED_OUT = (
    OUT_DIR /
    "04f_state_overview_industry_turnover_unmatched.csv"
)


# ------------------------------------------------------------
# Load source datasets
# ------------------------------------------------------------

overview = pd.read_csv(OVERVIEW_FILE)
state_industry = pd.read_csv(STATE_INDUSTRY_FILE)

if "State" not in overview.columns:
    raise ValueError(
        "State overview dataset is missing required State column."
    )

if "State" not in state_industry.columns:
    raise ValueError(
        "State×Industry turnover dataset is missing required State column."
    )

if "Industry" not in state_industry.columns:
    raise ValueError(
        "State×Industry turnover dataset is missing required Industry column."
    )


# ------------------------------------------------------------
# Prepare standardised State keys
# ------------------------------------------------------------

overview_work = overview.copy()
state_industry_work = state_industry.copy()

overview_work["State_Key"] = (
    overview_work["State"]
    .astype(str)
    .str.strip()
    .str.upper()
)

state_industry_work["State_Key"] = (
    state_industry_work["State"]
    .astype(str)
    .str.strip()
    .str.upper()
)


# ------------------------------------------------------------
# Basic dataset structure
# ------------------------------------------------------------

overview_rows = len(overview_work)
state_industry_rows = len(state_industry_work)

overview_unique_states = int(
    overview_work["State_Key"].nunique()
)

state_industry_unique_states = int(
    state_industry_work["State_Key"].nunique()
)

state_industry_unique_industries = int(
    state_industry_work["Industry"]
    .dropna()
    .astype(str)
    .nunique()
)


# ------------------------------------------------------------
# State overlap
# ------------------------------------------------------------

overview_states = set(
    overview_work["State_Key"].dropna()
)

state_industry_states = set(
    state_industry_work["State_Key"].dropna()
)

matched_states = (
    overview_states
    & state_industry_states
)

overview_only = (
    overview_states
    - state_industry_states
)

state_industry_only = (
    state_industry_states
    - overview_states
)


# ------------------------------------------------------------
# Key frequency / cardinality
# ------------------------------------------------------------

overview_counts = (
    overview_work
    .groupby("State_Key")
    .size()
    .rename("Overview_Row_Count")
)

state_industry_counts = (
    state_industry_work
    .groupby("State_Key")
    .size()
    .rename("State_Industry_Row_Count")
)

cardinality_df = pd.concat(
    [overview_counts, state_industry_counts],
    axis=1
).fillna(0).reset_index()

cardinality_df[
    "Overview_Row_Count"
] = cardinality_df[
    "Overview_Row_Count"
].astype(int)

cardinality_df[
    "State_Industry_Row_Count"
] = cardinality_df[
    "State_Industry_Row_Count"
].astype(int)


# Count distinct industries represented in each State.
industry_counts = (
    state_industry_work
    .groupby("State_Key")["Industry"]
    .nunique()
    .rename("Distinct_Industry_Count")
    .reset_index()
)

cardinality_df = cardinality_df.merge(
    industry_counts,
    on="State_Key",
    how="left"
)

cardinality_df[
    "Distinct_Industry_Count"
] = (
    cardinality_df["Distinct_Industry_Count"]
    .fillna(0)
    .astype(int)
)


# ------------------------------------------------------------
# Determine relationship for each State
# ------------------------------------------------------------

def classify_relationship(row):

    left = row["Overview_Row_Count"]
    right = row["State_Industry_Row_Count"]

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


# ------------------------------------------------------------
# Expected joined-row count
#
# For an inner join on State, each State Overview row is
# repeated once for every matching State×Industry row.
# ------------------------------------------------------------

cardinality_df["Expected_Joined_Rows"] = (
    cardinality_df["Overview_Row_Count"]
    * cardinality_df["State_Industry_Row_Count"]
)

expected_join_rows = int(
    cardinality_df[
        "Expected_Joined_Rows"
    ].sum()
)


# ------------------------------------------------------------
# Duplication / overcounting risk
# ------------------------------------------------------------

cardinality_df[
    "State_Level_Value_Repetition_Risk"
] = cardinality_df[
    "State_Industry_Row_Count"
].apply(
    lambda x: "YES" if x > 1 else "NO"
)

states_with_repetition = int(
    (
        cardinality_df[
            "State_Level_Value_Repetition_Risk"
        ] == "YES"
    ).sum()
)


# ------------------------------------------------------------
# Overall cardinality
# ------------------------------------------------------------

matched_cardinality = cardinality_df[
    cardinality_df["State_Key"].isin(
        matched_states
    )
]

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
            "State_Industry_Row_Count"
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
# Unmatched evidence
# ------------------------------------------------------------

unmatched_rows = []

for state in sorted(overview_only):
    unmatched_rows.append({
        "State_Key": state,
        "Source": "State Overview",
        "Reason": (
            "State exists in State Overview but not in "
            "State×Industry turnover dataset"
        ),
    })

for state in sorted(state_industry_only):
    unmatched_rows.append({
        "State_Key": state,
        "Source": "State×Industry Turnover",
        "Reason": (
            "State exists in State×Industry turnover dataset "
            "but not in State Overview"
        ),
    })

unmatched_df = pd.DataFrame(
    unmatched_rows,
    columns=[
        "State_Key",
        "Source",
        "Reason",
    ]
)

unmatched_df.to_csv(
    UNMATCHED_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Preliminary analytical judgement
# ------------------------------------------------------------

scope_note = (
    "State Overview contains broader CME state-level measures, "
    "while the State×Industry turnover dataset contains "
    "Top100 organisation turnover by State and Industry. "
    "State-level measures will repeat across multiple industry "
    "rows after a State-only join."
)

if (
    overall_cardinality == "1:M"
    and len(matched_states) > 0
):
    join_judgement = "CONDITIONAL"
else:
    join_judgement = "REQUIRES REVIEW"


# ------------------------------------------------------------
# Save cardinality evidence
# ------------------------------------------------------------

cardinality_df = cardinality_df.sort_values(
    "State_Key"
).reset_index(drop=True)

cardinality_df.to_csv(
    CARDINALITY_OUT,
    index=False,
    encoding="utf-8-sig"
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
        "Audit_Item": "State×Industry turnover rows",
        "Result": state_industry_rows,
    },
    {
        "Audit_Item": "State Overview unique States",
        "Result": overview_unique_states,
    },
    {
        "Audit_Item": "State×Industry unique States",
        "Result": state_industry_unique_states,
    },
    {
        "Audit_Item": "State×Industry unique Industries",
        "Result": state_industry_unique_industries,
    },
    {
        "Audit_Item": "Matched States",
        "Result": len(matched_states),
    },
    {
        "Audit_Item": "State Overview unmatched States",
        "Result": len(overview_only),
    },
    {
        "Audit_Item": "State×Industry unmatched States",
        "Result": len(state_industry_only),
    },
    {
        "Audit_Item": "Overall cardinality",
        "Result": overall_cardinality,
    },
    {
        "Audit_Item": "Expected inner-join rows",
        "Result": expected_join_rows,
    },
    {
        "Audit_Item": "States with State-level repetition risk",
        "Result": states_with_repetition,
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

print("=" * 118)
print(
    "STEP 4C-4 — STATE OVERVIEW ↔ "
    "STATE×INDUSTRY TURNOVER JOIN AUDIT"
)
print("=" * 118)
print()

print("DATASET STRUCTURE")
print("-" * 118)

print(
    f"State Overview: "
    f"{overview_rows} rows, "
    f"{overview_unique_states} unique States"
)

print(
    f"State×Industry Turnover: "
    f"{state_industry_rows} rows, "
    f"{state_industry_unique_states} unique States, "
    f"{state_industry_unique_industries} unique Industries"
)

print()

print("STATE OVERLAP")
print("-" * 118)

print(
    f"Matched States: {len(matched_states)}"
)

print(
    f"State Overview unmatched: "
    f"{len(overview_only)}"
)

print(
    f"State×Industry unmatched: "
    f"{len(state_industry_only)}"
)

print()

print("Matched States:")
for state in sorted(matched_states):
    print(f"  {state}")

if overview_only:
    print()
    print("State Overview only:")
    for state in sorted(overview_only):
        print(f"  {state}")

if state_industry_only:
    print()
    print("State×Industry only:")
    for state in sorted(state_industry_only):
        print(f"  {state}")


print()
print("STATE-LEVEL CARDINALITY")
print("-" * 118)

for _, row in cardinality_df.iterrows():

    print(
        f"  {row['State_Key']}: "
        f"Overview rows={row['Overview_Row_Count']} | "
        f"State×Industry rows="
        f"{row['State_Industry_Row_Count']} | "
        f"Industries="
        f"{row['Distinct_Industry_Count']} | "
        f"Relationship={row['Relationship']} | "
        f"Repetition risk="
        f"{row['State_Level_Value_Repetition_Risk']}"
    )


print()
print("JOIN BEHAVIOUR")
print("-" * 118)

print(
    f"Overall cardinality: "
    f"{overall_cardinality}"
)

print(
    f"Expected rows after State-only inner join: "
    f"{expected_join_rows}"
)

print(
    f"States with State-level value repetition risk: "
    f"{states_with_repetition}"
)

print(
    f"Row multiplication risk: "
    f"{multiplication_risk}"
)


print()
print("ANALYTICAL RISK")
print("-" * 118)

print(
    "A State-only join repeats the single State Overview "
    "row for each matching Industry row."
)

print(
    "Therefore, State-level measures must NOT be summed "
    "across the joined State×Industry rows."
)

print(
    "The join may be useful for attaching State context "
    "to Industry rows, but aggregation must preserve the "
    "original granularity and scope."
)

print()

print("SCOPE COMPATIBILITY")
print("-" * 118)

print(
    "State Overview scope: broader CME state-level context"
)

print(
    "State×Industry turnover scope: "
    "Top100 organisation turnover by State and Industry"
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
print("=" * 118)
print("VALIDATION")
print("=" * 118)

overview_expected_pass = overview_rows == 8
overview_key_pass = (
    overview_unique_states == 8
    and overview_work["State_Key"]
    .duplicated()
    .sum() == 0
)

state_industry_structure_pass = (
    state_industry_rows > 0
    and state_industry_unique_states > 0
    and state_industry_unique_industries > 0
)

expected_join_pass = (
    expected_join_rows
    == state_industry_work[
        state_industry_work["State_Key"].isin(
            overview_states
        )
    ].shape[0]
)

audit_pass = AUDIT_OUT.exists()
cardinality_pass = CARDINALITY_OUT.exists()
unmatched_pass = UNMATCHED_OUT.exists()

print(
    f"State Overview expected 8 rows: "
    f"{'PASS' if overview_expected_pass else 'FAIL'} "
    f"({overview_rows}/8)"
)

print(
    "State Overview key unique: "
    + ("PASS" if overview_key_pass else "FAIL")
)

print(
    "State×Industry structure readable: "
    + (
        "PASS"
        if state_industry_structure_pass
        else "FAIL"
    )
)

print(
    "Expected join-row calculation valid: "
    + ("PASS" if expected_join_pass else "FAIL")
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
    overview_expected_pass,
    overview_key_pass,
    state_industry_structure_pass,
    expected_join_pass,
    audit_pass,
    cardinality_pass,
    unmatched_pass,
])

print()
print(
    "STEP 4C-4 EXECUTION VALIDATION: "
    + ("PASS" if overall_pass else "FAIL")
)

print()
print(
    "Important: execution PASS does not mean that "
    "State-level measures can be freely aggregated "
    "after the 1:M join."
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
print("=" * 118)
