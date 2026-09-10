from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 8F
# NME Persona 3 Master Reconciliation
#
# Purpose:
# Independently reconstruct the expected Master observations
# from the seven selected source datasets and compare them
# against the actual Internal Analysis Master.
#
# Validation focus:
# - observation completeness
# - unexpected observations
# - numeric value preservation
# - grain preservation
# - scope preservation
# - period preservation
# - source traceability
# - duplicate control
#
# IMPORTANT:
# - Source CSVs are not modified
# - Master CSV is not modified
# ============================================================

ROOT = Path("persona3/NME")

SELECTION_FILE = (
    ROOT / "curation"
    / "08b_nme_dataset_selection_register.csv"
)

MAPPING_FILE = (
    ROOT / "curation"
    / "08d_nme_master_field_mapping.csv"
)

MASTER_FILE = (
    ROOT / "curation"
    / "NME_Persona3_Internal_Analysis_Master.csv"
)

OUTPUT_FILE = (
    ROOT / "curation"
    / "08f_nme_master_reconciliation_results.csv"
)

# ============================================================
# 1. Load control files
# ============================================================

for required_file in [
    SELECTION_FILE,
    MAPPING_FILE,
    MASTER_FILE
]:
    if not required_file.exists():
        print(f"ERROR: Missing required file: {required_file}")
        sys.exit(1)

selection = pd.read_csv(
    SELECTION_FILE,
    keep_default_na=False
)

mapping = pd.read_csv(
    MAPPING_FILE,
    keep_default_na=False
)

master = pd.read_csv(
    MASTER_FILE,
    keep_default_na=False
)

include_selection = selection[
    selection["Final_Curation_Decision"] == "INCLUDE"
].copy()

# ============================================================
# 2. Helper functions
# ============================================================

def clean_period(value):
    text = str(value).strip()

    if text == "":
        return ""

    try:
        number = float(text)
        if number.is_integer():
            return str(int(number))
    except (ValueError, TypeError):
        pass

    return text


def clean_text(value):
    return str(value).strip()


def clean_numeric(value):
    text = str(value).strip()

    if text == "":
        return None

    numeric = pd.to_numeric(
        text
        .replace(",", "")
        .replace("$", ""),
        errors="coerce"
    )

    if pd.isna(numeric):
        return None

    return float(numeric)


def determine_scope(dataset_file, dataset_scope, metric_name):

    if dataset_file == "nme_industry_state_turnover_2024_25.csv":
        return "Top 100"

    if dataset_file in {
        "nme_top100_industry_count_2024_25.csv",
        "nme_top100_industry_revenue_2024_25.csv",
        "nme_state_top100_summary_2024_25.csv"
    }:
        return "Top 100"

    if dataset_file == "nme_industry_overview_2024_25.csv":
        if metric_name.startswith("Top100_"):
            return "Top 100"
        return "NME industry overview"

    if dataset_file == "nme_state_overview_2024_25.csv":
        return "NME state overview"

    if dataset_file == "nme_employment_2025.csv":
        return "NME national"

    return clean_text(dataset_scope)


def expected_interpretation_note(metric_name, scope):

    notes = []

    if metric_name == "Direct_Employment":
        notes.append(
            "CME employment context only; does not measure "
            "occupation shortage, shortage severity or "
            "projected workforce demand."
        )

    if metric_name == "Total_CME_Organisations":
        notes.append(
            "CME scale measure; does not directly represent "
            "the number of organisations affected by a "
            "specific workforce shortage."
        )

    if scope == "Top 100":
        notes.append(
            "Top 100 scope only; do not interpret as a "
            "full-CME population measure."
        )

    if metric_name == "Top100_State_Industry_Turnover_AUD":
        notes.append(
            "State x Industry economic-significance context; "
            "CME concentration does not itself establish "
            "workforce pressure."
        )

    if metric_name in {
        "Combined_Turnover_AUD",
        "Combined_Assets_AUD",
        "Top100_Combined_Revenue_AUD",
        "Top100_Gross_Revenue_AUD",
        "Top100_Assets_Under_Management_AUD"
    }:
        notes.append(
            "Economic-significance context only; not a "
            "workforce-pressure measure."
        )

    return " ".join(notes)


# ============================================================
# 3. Reconstruct expected observations independently
# ============================================================

expected_records = []

for _, dataset_meta in include_selection.iterrows():

    dataset_file = dataset_meta["Dataset_File"]
    source_path = ROOT / Path(dataset_meta["Relative_Path"])

    if not source_path.exists():
        print(f"ERROR: Missing source file: {source_path}")
        sys.exit(1)

    df = pd.read_csv(
        source_path,
        keep_default_na=False
    )

    dataset_map = mapping[
        mapping["Dataset_File"] == dataset_file
    ].copy()

    dimension_map = dataset_map[
        dataset_map["Field_Class"] == "DIMENSION"
    ]

    metadata_map = dataset_map[
        dataset_map["Field_Class"] == "METADATA"
    ]

    metric_map = dataset_map[
        dataset_map["Field_Class"] == "METRIC"
    ]

    for source_index, source_row in df.iterrows():

        dimensions = {
            "State": "",
            "State_Name": "",
            "Industry": ""
        }

        metadata_values = {
            "Period": "",
            "Coverage": "",
            "Source_Page": "",
            "Secondary_Source_Page": ""
        }

        # Dimensions
        for _, map_row in dimension_map.iterrows():

            source_column = map_row["Source_Column"]
            master_field = map_row["Master_Field"]

            if master_field in dimensions:
                dimensions[master_field] = clean_text(
                    source_row[source_column]
                )

        # Metadata
        for _, map_row in metadata_map.iterrows():

            source_column = map_row["Source_Column"]
            master_field = map_row["Master_Field"]

            value = clean_text(
                source_row[source_column]
            )

            if master_field in metadata_values:
                if (
                    clean_text(metadata_values[master_field]) == ""
                    and value != ""
                ):
                    metadata_values[master_field] = value

        # Fallback reporting period
        if (
            clean_text(metadata_values["Period"]) == ""
            and "2024_25" in dataset_file
        ):
            metadata_values["Period"] = "FY2024-25"

        metadata_values["Period"] = clean_period(
            metadata_values["Period"]
        )

        # Metrics
        for _, map_row in metric_map.iterrows():

            source_column = map_row["Source_Column"]
            metric_name = map_row["Canonical_Metric"]
            unit = map_row["Unit"]

            numeric_value = clean_numeric(
                source_row[source_column]
            )

            # Preserve source missingness:
            # blank metric cells do not become observations.
            if numeric_value is None:
                continue

            scope = determine_scope(
                dataset_file,
                dataset_meta["Dataset_Scope"],
                metric_name
            )

            coverage = clean_text(
                metadata_values["Coverage"]
            )

            if scope == "Top 100" and coverage == "":
                coverage = "Top 100"

            expected_records.append({
                "Record_Level":
                    clean_text(dataset_meta["Analytical_Grain"]),

                "State":
                    clean_text(dimensions["State"]),

                "State_Name":
                    clean_text(dimensions["State_Name"]),

                "Industry":
                    clean_text(dimensions["Industry"]),

                "Metric":
                    clean_text(metric_name),

                "Value":
                    numeric_value,

                "Unit":
                    clean_text(unit),

                "Period":
                    clean_period(metadata_values["Period"]),

                "Scope":
                    clean_text(scope),

                "Coverage":
                    clean_text(coverage),

                "Relevant_Questions":
                    clean_text(dataset_meta["Relevant_Questions"]),

                "Source_Dataset":
                    clean_text(dataset_file),

                "Source_Row":
                    int(source_index) + 1,

                "Source_Page":
                    clean_text(metadata_values["Source_Page"]),

                "Secondary_Source_Page":
                    clean_text(
                        metadata_values["Secondary_Source_Page"]
                    ),

                "Interpretation_Note":
                    expected_interpretation_note(
                        metric_name,
                        scope
                    )
            })

expected = pd.DataFrame(expected_records)

# ============================================================
# 4. Normalise actual Master for comparison
# ============================================================

comparison_columns = [
    "Record_Level",
    "State",
    "State_Name",
    "Industry",
    "Metric",
    "Value",
    "Unit",
    "Period",
    "Scope",
    "Coverage",
    "Relevant_Questions",
    "Source_Dataset",
    "Source_Row",
    "Source_Page",
    "Secondary_Source_Page",
    "Interpretation_Note"
]

missing_master_columns = [
    col
    for col in comparison_columns
    if col not in master.columns
]

if missing_master_columns:
    print("ERROR: Missing Master columns:")
    for col in missing_master_columns:
        print(f"  - {col}")
    sys.exit(1)

actual = master[comparison_columns].copy()

text_columns = [
    "Record_Level",
    "State",
    "State_Name",
    "Industry",
    "Metric",
    "Unit",
    "Period",
    "Scope",
    "Coverage",
    "Relevant_Questions",
    "Source_Dataset",
    "Source_Page",
    "Secondary_Source_Page",
    "Interpretation_Note"
]

for col in text_columns:
    actual[col] = actual[col].apply(clean_text)
    expected[col] = expected[col].apply(clean_text)

actual["Period"] = actual["Period"].apply(clean_period)
expected["Period"] = expected["Period"].apply(clean_period)

actual["Value"] = pd.to_numeric(
    actual["Value"],
    errors="coerce"
)

expected["Value"] = pd.to_numeric(
    expected["Value"],
    errors="coerce"
)

actual["Source_Row"] = pd.to_numeric(
    actual["Source_Row"],
    errors="coerce"
).astype("Int64")

expected["Source_Row"] = pd.to_numeric(
    expected["Source_Row"],
    errors="coerce"
).astype("Int64")

# ============================================================
# 5. Define reconciliation key
#
# Source_Dataset + Source_Row + Metric uniquely identifies
# a transferred source metric observation.
# ============================================================

KEY_COLUMNS = [
    "Source_Dataset",
    "Source_Row",
    "Metric"
]

expected_key_unique_pass = (
    expected.duplicated(KEY_COLUMNS).sum() == 0
)

actual_key_unique_pass = (
    actual.duplicated(KEY_COLUMNS).sum() == 0
)

# ============================================================
# 6. Outer reconciliation
# ============================================================

merged = expected.merge(
    actual,
    on=KEY_COLUMNS,
    how="outer",
    suffixes=("_Expected", "_Actual"),
    indicator=True
)

missing_from_master = merged[
    merged["_merge"] == "left_only"
].copy()

unexpected_in_master = merged[
    merged["_merge"] == "right_only"
].copy()

matched = merged[
    merged["_merge"] == "both"
].copy()

# ============================================================
# 7. Compare matched observation fields
# ============================================================

fields_to_compare = [
    "Record_Level",
    "State",
    "State_Name",
    "Industry",
    "Value",
    "Unit",
    "Period",
    "Scope",
    "Coverage",
    "Relevant_Questions",
    "Source_Page",
    "Secondary_Source_Page",
    "Interpretation_Note"
]

reconciliation_rows = []

for _, row in matched.iterrows():

    mismatches = []

    for field in fields_to_compare:

        expected_value = row[f"{field}_Expected"]
        actual_value = row[f"{field}_Actual"]

        if field == "Value":
            same = (
                pd.notna(expected_value)
                and pd.notna(actual_value)
                and abs(
                    float(expected_value)
                    - float(actual_value)
                ) < 0.000001
            )
        else:
            same = (
                clean_text(expected_value)
                == clean_text(actual_value)
            )

        if not same:
            mismatches.append(field)

    reconciliation_rows.append({
        "Source_Dataset":
            row["Source_Dataset"],

        "Source_Row":
            row["Source_Row"],

        "Metric":
            row["Metric"],

        "Status":
            "MATCH"
            if len(mismatches) == 0
            else "MISMATCH",

        "Mismatch_Fields":
            " | ".join(mismatches)
    })

reconciliation = pd.DataFrame(
    reconciliation_rows
)

# Add missing/unexpected records to output.
for _, row in missing_from_master.iterrows():

    reconciliation.loc[len(reconciliation)] = {
        "Source_Dataset":
            row["Source_Dataset"],

        "Source_Row":
            row["Source_Row"],

        "Metric":
            row["Metric"],

        "Status":
            "MISSING_FROM_MASTER",

        "Mismatch_Fields":
            "Entire observation missing"
    }

for _, row in unexpected_in_master.iterrows():

    reconciliation.loc[len(reconciliation)] = {
        "Source_Dataset":
            row["Source_Dataset"],

        "Source_Row":
            row["Source_Row"],

        "Metric":
            row["Metric"],

        "Status":
            "UNEXPECTED_IN_MASTER",

        "Mismatch_Fields":
            "Observation not expected from controlled source mapping"
    }

# ============================================================
# 8. Reconciliation validation
# ============================================================

expected_count = len(expected)
actual_count = len(actual)

observation_count_pass = (
    expected_count == actual_count
)

missing_count = len(missing_from_master)
unexpected_count = len(unexpected_in_master)

missing_records_pass = (
    missing_count == 0
)

unexpected_records_pass = (
    unexpected_count == 0
)

mismatch_count = int(
    (
        reconciliation["Status"]
        == "MISMATCH"
    ).sum()
)

field_match_pass = (
    mismatch_count == 0
)

all_expected_matched_pass = (
    (
        reconciliation["Status"]
        == "MATCH"
    ).sum()
    == expected_count
)

# ------------------------------------------------------------
# Source coverage
# ------------------------------------------------------------

source_dataset_count_pass = (
    expected["Source_Dataset"].nunique() == 7
    and
    actual["Source_Dataset"].nunique() == 7
)

# ------------------------------------------------------------
# Grain coverage
# ------------------------------------------------------------

expected_grains = set(
    expected["Record_Level"]
)

actual_grains = set(
    actual["Record_Level"]
)

grain_set_pass = (
    expected_grains == actual_grains
)

# ------------------------------------------------------------
# Metric coverage
# ------------------------------------------------------------

expected_metrics = set(
    expected["Metric"]
)

actual_metrics = set(
    actual["Metric"]
)

metric_set_pass = (
    expected_metrics == actual_metrics
)

# ------------------------------------------------------------
# Period reconciliation
# ------------------------------------------------------------

period_set_pass = (
    set(expected["Period"])
    == set(actual["Period"])
)

# ------------------------------------------------------------
# Top100 scope integrity
# ------------------------------------------------------------

expected_top100 = expected[
    expected["Metric"]
    .str.startswith("Top100_")
]

actual_top100 = actual[
    actual["Metric"]
    .str.startswith("Top100_")
]

top100_scope_pass = (
    expected_top100["Scope"]
    .eq("Top 100")
    .all()
    and
    actual_top100["Scope"]
    .eq("Top 100")
    .all()
)

# ------------------------------------------------------------
# Source-row bounds
# ------------------------------------------------------------

source_row_bounds_pass = True

for _, meta in include_selection.iterrows():

    dataset_file = meta["Dataset_File"]
    source_path = ROOT / Path(meta["Relative_Path"])

    source_df = pd.read_csv(
        source_path,
        keep_default_na=False
    )

    rows_for_dataset = actual[
        actual["Source_Dataset"] == dataset_file
    ]

    if len(rows_for_dataset) == 0:
        source_row_bounds_pass = False
        continue

    if not (
        rows_for_dataset["Source_Row"].min() >= 1
        and
        rows_for_dataset["Source_Row"].max() <= len(source_df)
    ):
        source_row_bounds_pass = False

# ------------------------------------------------------------
# Final status
# ------------------------------------------------------------

overall_pass = all([
    expected_key_unique_pass,
    actual_key_unique_pass,
    observation_count_pass,
    missing_records_pass,
    unexpected_records_pass,
    field_match_pass,
    all_expected_matched_pass,
    source_dataset_count_pass,
    grain_set_pass,
    metric_set_pass,
    period_set_pass,
    top100_scope_pass,
    source_row_bounds_pass
])

# ============================================================
# 9. Save reconciliation evidence
# ============================================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

reconciliation = reconciliation.sort_values(
    by=[
        "Source_Dataset",
        "Source_Row",
        "Metric"
    ]
)

reconciliation.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ============================================================
# 10. Console summary
# ============================================================

print()
print("=" * 150)
print("STEP 8F — NME MASTER SOURCE RECONCILIATION")
print("=" * 150)

print()
print(f"Expected observations reconstructed: {expected_count}")
print(f"Actual Master observations:          {actual_count}")

print()
print("RECONCILIATION STATUS COUNTS")
print("-" * 80)

print(
    reconciliation["Status"]
    .value_counts()
    .to_string()
)

print()
print("SOURCE-BY-SOURCE RECONCILIATION")
print("-" * 100)

source_summary = (
    reconciliation
    .groupby(
        ["Source_Dataset", "Status"]
    )
    .size()
    .unstack(
        fill_value=0
    )
)

print(
    source_summary
    .to_string()
)

print()
print("=" * 150)
print("VALIDATION")
print("=" * 150)

checks = [
    (
        "Expected reconstruction keys unique",
        expected_key_unique_pass
    ),
    (
        "Actual Master keys unique",
        actual_key_unique_pass
    ),
    (
        "Expected and actual observation counts match",
        observation_count_pass
    ),
    (
        "No expected observations missing from Master",
        missing_records_pass
    ),
    (
        "No unexpected observations in Master",
        unexpected_records_pass
    ),
    (
        "All matched observation fields exactly reconcile",
        field_match_pass
    ),
    (
        "Every expected observation matched",
        all_expected_matched_pass
    ),
    (
        "All seven source datasets preserved",
        source_dataset_count_pass
    ),
    (
        "Record-level/grain set preserved",
        grain_set_pass
    ),
    (
        "Canonical metric set preserved",
        metric_set_pass
    ),
    (
        "Period labels preserved",
        period_set_pass
    ),
    (
        "Top 100 scope preserved",
        top100_scope_pass
    ),
    (
        "Source-row traceability within source bounds",
        source_row_bounds_pass
    ),
]

for label, passed in checks:
    print(
        f"{label}: "
        f"{'PASS' if passed else 'FAIL'}"
    )

print()
print(f"Missing from Master:   {missing_count}")
print(f"Unexpected in Master:  {unexpected_count}")
print(f"Field mismatches:      {mismatch_count}")

print()
print(
    "STEP 8F RECONCILIATION:",
    "PASS" if overall_pass else "FAIL"
)

print()
print("Output:")
print(OUTPUT_FILE)

print()

if overall_pass:
    print(
        "RESULT: The Master reconciles exactly to the seven "
        "selected NME source datasets under the controlled "
        "Step 8D field mapping."
    )
    print()
    print(
        "NEXT: Step 8G will create the final Step 8 curation "
        "audit log, document the Master structure/limitations, "
        "perform the final package-level checks, and prepare "
        "the Step 8 files for selective Git staging."
    )
else:
    print(
        "RESULT: Reconciliation failed. Do not proceed to "
        "Step 8G until the mismatch is investigated."
    )
    sys.exit(1)

