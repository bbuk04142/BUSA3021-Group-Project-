from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"
OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_OUT = (
    OUT_DIR /
    "04i_nme_time_scope_compatibility_audit.csv"
)

TIME_INVENTORY_OUT = (
    OUT_DIR /
    "04i_nme_time_field_inventory.csv"
)


# ------------------------------------------------------------
# Join pairs already audited in Step 4C.
#
# Scope descriptions are explicit analytical labels used
# only for this feasibility audit. They do not modify source
# data or redefine the original measures.
# ------------------------------------------------------------

PAIRS = [
    {
        "Pair_ID": "J01",
        "Pair_Name": "Top100 Turnover ↔ Top100 Assets",
        "Left_File": (
            DATA_DIR / "top100" /
            "nme_top100_turnover_2024_25.csv"
        ),
        "Right_File": (
            DATA_DIR / "top100" /
            "nme_top100_assets_2024_25.csv"
        ),
        "Join_Key": "Organisation / Name",
        "Left_Scope": "Top100 organisations ranked by turnover",
        "Right_Scope": (
            "Top100 organisations ranked by assets; "
            "superannuation funds excluded"
        ),
        "Scope_Compatibility": "CONDITIONAL",
        "Scope_Rationale": (
            "Both are Top100-style organisation rankings, "
            "but they contain different organisation populations "
            "and the assets list excludes superannuation funds."
        ),
        "Step4C_Result": "CONDITIONAL",
    },
    {
        "Pair_ID": "J02",
        "Pair_Name": "Superannuation Turnover ↔ Assets",
        "Left_File": (
            DATA_DIR / "superannuation" /
            "nme_superannuation_top10_turnover_2024_25.csv"
        ),
        "Right_File": (
            DATA_DIR / "superannuation" /
            "nme_superannuation_top10_assets_2024_25.csv"
        ),
        "Join_Key": "Organisation / Name",
        "Left_Scope": "Top10 superannuation funds by turnover",
        "Right_Scope": "Top10 superannuation funds by assets",
        "Scope_Compatibility": "ALIGNED",
        "Scope_Rationale": (
            "The same 10 superannuation organisations were "
            "confirmed in both datasets."
        ),
        "Step4C_Result": "SAFE",
    },
    {
        "Pair_ID": "J03",
        "Pair_Name": "State Overview ↔ State Top100 Summary",
        "Left_File": (
            DATA_DIR / "state" /
            "nme_state_overview_2024_25.csv"
        ),
        "Right_File": (
            DATA_DIR / "state" /
            "nme_state_top100_summary_2024_25.csv"
        ),
        "Join_Key": "State",
        "Left_Scope": "Broader CME state-level context",
        "Right_Scope": "Top100 organisation state-level summary",
        "Scope_Compatibility": "CONDITIONAL",
        "Scope_Rationale": (
            "State keys align 8/8, but the measures represent "
            "different populations and must remain separately labelled."
        ),
        "Step4C_Result": "CONDITIONAL",
    },
    {
        "Pair_ID": "J04",
        "Pair_Name": "State Overview ↔ State×Industry Turnover",
        "Left_File": (
            DATA_DIR / "state" /
            "nme_state_overview_2024_25.csv"
        ),
        "Right_File": (
            DATA_DIR / "industry" /
            "nme_industry_state_turnover_2024_25.csv"
        ),
        "Join_Key": "State",
        "Left_Scope": "Broader CME state-level context",
        "Right_Scope": (
            "Top100 organisation turnover by State and Industry"
        ),
        "Scope_Compatibility": "CONDITIONAL",
        "Scope_Rationale": (
            "Only 6 of 8 State/Territory keys occur in the "
            "State×Industry dataset, and the join is 1:M. "
            "State-level measures repeat across Industry rows."
        ),
        "Step4C_Result": "CONDITIONAL",
    },
    {
        "Pair_ID": "J05",
        "Pair_Name": "Industry Overview ↔ Industry×State Turnover",
        "Left_File": (
            DATA_DIR / "industry" /
            "nme_industry_overview_2024_25.csv"
        ),
        "Right_File": (
            DATA_DIR / "industry" /
            "nme_industry_state_turnover_2024_25.csv"
        ),
        "Join_Key": "Industry",
        "Left_Scope": "Industry-level CME snapshot context",
        "Right_Scope": (
            "Top100 organisation turnover by Industry and State"
        ),
        "Scope_Compatibility": "CONDITIONAL",
        "Scope_Rationale": (
            "The five Industry labels match exactly for this pair, "
            "but the join is 1:M and Industry-level measures repeat "
            "across State rows."
        ),
        "Step4C_Result": "CONDITIONAL",
    },
    {
        "Pair_ID": "J06",
        "Pair_Name": (
            "Industry Leading Organisations ↔ "
            "State Leading Organisations"
        ),
        "Left_File": (
            DATA_DIR / "industry" /
            "nme_industry_leading_organisations_2024_25.csv"
        ),
        "Right_File": (
            DATA_DIR / "state" /
            "nme_state_leading_organisations_2024_25.csv"
        ),
        "Join_Key": "Organisation",
        "Left_Scope": "Leading organisations within Industry snapshots",
        "Right_Scope": "Leading organisations within State snapshots",
        "Scope_Compatibility": "CONDITIONAL",
        "Scope_Rationale": (
            "Organisation populations overlap only partially, "
            "one organisation has a 1:M State relationship, and "
            "Industry labels are not fully consistent across sources."
        ),
        "Step4C_Result": "CONDITIONAL",
    },
]


# ------------------------------------------------------------
# Helper: format unique values safely.
# ------------------------------------------------------------

def unique_values_as_text(series, max_values=20):

    values = []

    for value in series.dropna().tolist():

        text = str(value).strip()

        if text and text not in values:
            values.append(text)

    if len(values) > max_values:
        return " | ".join(values[:max_values]) + " | ..."

    return " | ".join(values)


# ------------------------------------------------------------
# Helper: identify explicit time fields.
#
# Only clear Year / Period fields are treated as time
# dimensions. We do not infer time from every numeric column.
# ------------------------------------------------------------

def identify_time_fields(df):

    recognised = []

    for col in df.columns:

        col_norm = str(col).strip().casefold()

        if col_norm in {
            "year",
            "period",
            "financial_year",
            "financial year",
            "reporting_year",
            "reporting year",
        }:
            recognised.append(col)

    return recognised


# ------------------------------------------------------------
# Helper: derive a broad comparable time token.
#
# This is deliberately conservative.
# It does NOT automatically declare 2025 identical to
# FY2024-25.
# ------------------------------------------------------------

def classify_time_value(value):

    if value is None:
        return None

    text = str(value).strip().upper()

    if not text:
        return None

    compact = re.sub(r"\s+", "", text)

    if re.fullmatch(
        r"FY?2024[-/]25",
        compact
    ):
        return "FY2024-25"

    if re.fullmatch(
        r"2024[-/]2025",
        compact
    ):
        return "FY2024-25"

    if compact == "2025":
        return "YEAR_2025"

    if compact == "2024":
        return "YEAR_2024"

    return compact


# ------------------------------------------------------------
# Inspect time fields across all pair datasets.
# ------------------------------------------------------------

time_inventory_rows = []

loaded = {}

all_files = []

for pair in PAIRS:
    all_files.extend([
        pair["Left_File"],
        pair["Right_File"],
    ])

# Deduplicate paths while preserving order.
unique_files = []

for path in all_files:
    if path not in unique_files:
        unique_files.append(path)


for path in unique_files:

    if not path.exists():
        raise FileNotFoundError(
            f"Required dataset not found: {path}"
        )

    df = pd.read_csv(path)
    loaded[path] = df

    time_fields = identify_time_fields(df)

    if not time_fields:

        time_inventory_rows.append({
            "Dataset": path.name,
            "Relative_Path": path.as_posix(),
            "Time_Field": "NONE",
            "Unique_Time_Values": "NONE EXPLICIT",
            "Normalised_Time_Tokens": "NONE EXPLICIT",
        })

        continue

    for field in time_fields:

        raw_text = unique_values_as_text(
            df[field]
        )

        tokens = []

        for value in df[field].dropna():

            token = classify_time_value(value)

            if token and token not in tokens:
                tokens.append(token)

        time_inventory_rows.append({
            "Dataset": path.name,
            "Relative_Path": path.as_posix(),
            "Time_Field": field,
            "Unique_Time_Values": raw_text,
            "Normalised_Time_Tokens": (
                " | ".join(tokens)
                if tokens
                else "NONE"
            ),
        })


time_inventory = pd.DataFrame(
    time_inventory_rows
)

time_inventory.to_csv(
    TIME_INVENTORY_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Helper: gather time evidence for one dataset.
# ------------------------------------------------------------

def get_dataset_time_evidence(path):

    df = loaded[path]

    fields = identify_time_fields(df)

    if not fields:
        return {
            "Fields": "NONE",
            "Raw": "NONE EXPLICIT",
            "Tokens": set(),
        }

    raw_parts = []
    token_set = set()

    for field in fields:

        raw_values = unique_values_as_text(
            df[field]
        )

        raw_parts.append(
            f"{field}={raw_values}"
        )

        for value in df[field].dropna():

            token = classify_time_value(value)

            if token:
                token_set.add(token)

    return {
        "Fields": " | ".join(fields),
        "Raw": "; ".join(raw_parts),
        "Tokens": token_set,
    }


# ------------------------------------------------------------
# Conservative time compatibility rule.
#
# ALIGNED:
#   Both sides have explicit time fields and identical tokens.
#
# PARTIAL / REVIEW:
#   Both have time evidence but token sets differ.
#
# NOT EXPLICIT:
#   One or both datasets do not contain an explicit time field.
#
# This avoids guessing from file names alone.
# ------------------------------------------------------------

def assess_time_compatibility(left_evidence, right_evidence):

    left_tokens = left_evidence["Tokens"]
    right_tokens = right_evidence["Tokens"]

    if not left_tokens or not right_tokens:

        return (
            "NOT EXPLICIT / REVIEW",
            "One or both datasets lack an explicit recognised "
            "Year/Period field. File names may indicate 2024-25, "
            "but this audit does not treat file naming alone as "
            "field-level time evidence."
        )

    if left_tokens == right_tokens:

        return (
            "ALIGNED",
            "Both datasets contain the same explicit normalised "
            "time token(s)."
        )

    if left_tokens & right_tokens:

        return (
            "PARTIAL / REVIEW",
            "The datasets share at least one time token but are "
            "not identical across all explicit time values."
        )

    return (
        "REVIEW",
        "The explicit time tokens differ. They must not be treated "
        "as automatically equivalent without checking source meaning."
    )


# ------------------------------------------------------------
# Build Step 4D consolidation.
# ------------------------------------------------------------

audit_rows = []

for pair in PAIRS:

    left_path = pair["Left_File"]
    right_path = pair["Right_File"]

    left_time = get_dataset_time_evidence(
        left_path
    )

    right_time = get_dataset_time_evidence(
        right_path
    )

    time_status, time_rationale = (
        assess_time_compatibility(
            left_time,
            right_time
        )
    )

    # Final Step 4D compatibility does not override the
    # Step 4C result. It adds time/scope conditions.
    if (
        pair["Step4C_Result"] == "SAFE"
        and pair["Scope_Compatibility"] == "ALIGNED"
        and time_status == "ALIGNED"
    ):
        combined_status = "SAFE"

    elif pair["Step4C_Result"] in {
        "SAFE",
        "CONDITIONAL",
    }:
        combined_status = "CONDITIONAL"

    else:
        combined_status = "REQUIRES REVIEW"

    audit_rows.append({
        "Pair_ID": pair["Pair_ID"],
        "Pair_Name": pair["Pair_Name"],
        "Join_Key": pair["Join_Key"],
        "Left_Dataset": left_path.name,
        "Right_Dataset": right_path.name,
        "Left_Time_Fields": left_time["Fields"],
        "Left_Time_Evidence": left_time["Raw"],
        "Right_Time_Fields": right_time["Fields"],
        "Right_Time_Evidence": right_time["Raw"],
        "Time_Compatibility": time_status,
        "Time_Rationale": time_rationale,
        "Left_Scope": pair["Left_Scope"],
        "Right_Scope": pair["Right_Scope"],
        "Scope_Compatibility": pair["Scope_Compatibility"],
        "Scope_Rationale": pair["Scope_Rationale"],
        "Step4C_Result": pair["Step4C_Result"],
        "Step4D_Combined_Status": combined_status,
    })


audit = pd.DataFrame(
    audit_rows
)

audit.to_csv(
    AUDIT_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Terminal output
# ------------------------------------------------------------

print("=" * 124)
print(
    "STEP 4D — NME TIME & SCOPE "
    "COMPATIBILITY CONSOLIDATION"
)
print("=" * 124)
print()

print("TIME FIELD INVENTORY")
print("-" * 124)

for _, row in time_inventory.iterrows():

    print(
        f"{row['Dataset']} | "
        f"Field={row['Time_Field']} | "
        f"Values={row['Unique_Time_Values']} | "
        f"Tokens={row['Normalised_Time_Tokens']}"
    )


print()
print("=" * 124)
print("PAIR-BY-PAIR TIME / SCOPE REVIEW")
print("=" * 124)

for _, row in audit.iterrows():

    print()
    print(
        f"{row['Pair_ID']} — "
        f"{row['Pair_Name']}"
    )

    print("-" * 124)

    print(
        f"Join key: "
        f"{row['Join_Key']}"
    )

    print(
        f"Left time: "
        f"{row['Left_Time_Evidence']}"
    )

    print(
        f"Right time: "
        f"{row['Right_Time_Evidence']}"
    )

    print(
        f"Time compatibility: "
        f"{row['Time_Compatibility']}"
    )

    print(
        f"Time rationale: "
        f"{row['Time_Rationale']}"
    )

    print(
        f"Left scope: "
        f"{row['Left_Scope']}"
    )

    print(
        f"Right scope: "
        f"{row['Right_Scope']}"
    )

    print(
        f"Scope compatibility: "
        f"{row['Scope_Compatibility']}"
    )

    print(
        f"Scope rationale: "
        f"{row['Scope_Rationale']}"
    )

    print(
        f"Step 4C result: "
        f"{row['Step4C_Result']}"
    )

    print(
        f"Step 4D combined status: "
        f"{row['Step4D_Combined_Status']}"
    )


# ------------------------------------------------------------
# Summary counts
# ------------------------------------------------------------

print()
print("=" * 124)
print("STEP 4D SUMMARY")
print("=" * 124)

time_counts = (
    audit["Time_Compatibility"]
    .value_counts()
)

scope_counts = (
    audit["Scope_Compatibility"]
    .value_counts()
)

combined_counts = (
    audit["Step4D_Combined_Status"]
    .value_counts()
)

print()
print("Time compatibility counts:")

for status, count in time_counts.items():
    print(f"  {status}: {count}")

print()
print("Scope compatibility counts:")

for status, count in scope_counts.items():
    print(f"  {status}: {count}")

print()
print("Combined status counts:")

for status, count in combined_counts.items():
    print(f"  {status}: {count}")


# ------------------------------------------------------------
# Validation
# ------------------------------------------------------------

print()
print("=" * 124)
print("VALIDATION")
print("=" * 124)

pair_count_pass = len(audit) == 6

time_inventory_pass = (
    TIME_INVENTORY_OUT.exists()
    and len(time_inventory) > 0
)

audit_output_pass = (
    AUDIT_OUT.exists()
    and len(audit) == 6
)

required_columns = {
    "Pair_ID",
    "Pair_Name",
    "Join_Key",
    "Left_Dataset",
    "Right_Dataset",
    "Time_Compatibility",
    "Scope_Compatibility",
    "Step4C_Result",
    "Step4D_Combined_Status",
}

schema_pass = required_columns.issubset(
    audit.columns
)

pair_ids_pass = (
    audit["Pair_ID"].tolist()
    == [
        "J01",
        "J02",
        "J03",
        "J04",
        "J05",
        "J06",
    ]
)

print(
    f"Expected 6 audited join pairs: "
    f"{'PASS' if pair_count_pass else 'FAIL'} "
    f"({len(audit)}/6)"
)

print(
    "Time-field inventory created: "
    + (
        "PASS"
        if time_inventory_pass
        else "FAIL"
    )
)

print(
    "Time/scope audit created: "
    + (
        "PASS"
        if audit_output_pass
        else "FAIL"
    )
)

print(
    "Audit schema valid: "
    + (
        "PASS"
        if schema_pass
        else "FAIL"
    )
)

print(
    "Join pair order J01-J06 valid: "
    + (
        "PASS"
        if pair_ids_pass
        else "FAIL"
    )
)

overall_pass = all([
    pair_count_pass,
    time_inventory_pass,
    audit_output_pass,
    schema_pass,
    pair_ids_pass,
])

print()
print(
    "STEP 4D EXECUTION VALIDATION: "
    + (
        "PASS"
        if overall_pass
        else "FAIL"
    )
)

print()
print(
    "Important: this step consolidates time and scope "
    "compatibility. It does not yet create the final "
    "Step 4 joinability matrix."
)

print()
print(
    f"Time inventory output: "
    f"{TIME_INVENTORY_OUT.as_posix()}"
)

print(
    f"Time/scope audit output: "
    f"{AUDIT_OUT.as_posix()}"
)

print()
print("No source datasets were modified.")
print("No final analytical dataset was created.")
print("Nothing has been staged, committed or pushed.")
print("=" * 124)
