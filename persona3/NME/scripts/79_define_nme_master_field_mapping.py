from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 8D
# NME Persona 3 Master Field Mapping Specification
#
# Purpose:
# Define exactly how every column from the seven core INCLUDE
# datasets should be treated before creation of the final
# NME Persona 3 Internal Analysis Master CSV.
#
# Field classes:
#   DIMENSION
#   METRIC
#   METADATA
#   EXCLUDE
#
# IMPORTANT:
# - No source CSV is modified
# - No data are joined
# - No Master CSV is created yet
# - Every one of the 56 profiled source columns must receive
#   exactly one controlled mapping decision
# ============================================================

ROOT = Path("persona3/NME")

PROFILE_FILE = (
    ROOT
    / "curation"
    / "08c_nme_core_dataset_schema_profile.csv"
)

OUTPUT_FILE = (
    ROOT
    / "curation"
    / "08d_nme_master_field_mapping.csv"
)

# ============================================================
# 1. Load Step 8C schema profile
# ============================================================

if not PROFILE_FILE.exists():
    print(
        f"ERROR: Missing Step 8C schema profile: "
        f"{PROFILE_FILE}"
    )
    sys.exit(1)

profile = pd.read_csv(
    PROFILE_FILE,
    keep_default_na=False
)

# ============================================================
# 2. Helper constructors
# ============================================================

def dimension(
    master_field,
    rationale,
    transformation="Preserve source value exactly"
):
    return {
        "Field_Class": "DIMENSION",
        "Include_In_Master": "YES",
        "Master_Field": master_field,
        "Canonical_Metric": "",
        "Unit": "",
        "Transformation_Rule": transformation,
        "Rationale": rationale
    }


def metric(
    canonical_metric,
    unit,
    rationale,
    transformation="Preserve numeric source value exactly"
):
    return {
        "Field_Class": "METRIC",
        "Include_In_Master": "YES",
        "Master_Field": "Value",
        "Canonical_Metric": canonical_metric,
        "Unit": unit,
        "Transformation_Rule": transformation,
        "Rationale": rationale
    }


def metadata(
    master_field,
    rationale,
    transformation="Preserve source value exactly"
):
    return {
        "Field_Class": "METADATA",
        "Include_In_Master": "YES",
        "Master_Field": master_field,
        "Canonical_Metric": "",
        "Unit": "",
        "Transformation_Rule": transformation,
        "Rationale": rationale
    }


def exclude(rationale):
    return {
        "Field_Class": "EXCLUDE",
        "Include_In_Master": "NO",
        "Master_Field": "",
        "Canonical_Metric": "",
        "Unit": "",
        "Transformation_Rule": "Do not transfer to Master",
        "Rationale": rationale
    }


# ============================================================
# 3. Controlled mapping specification
# ============================================================

mapping = {

    # ========================================================
    # NATIONAL EMPLOYMENT
    # ========================================================

    "nme_employment_2025.csv": {

        "Year":
            metadata(
                "Period",
                "Required to preserve the time reference.",
                "Convert year to a standard period label without "
                "changing its meaning."
            ),

        "Total_Direct_Employment":
            metric(
                "Direct_Employment",
                "Persons",
                "Core NME workforce-scale context for Q1 and Q3."
            ),

        "Full_Time_pct":
            exclude(
                "Employment composition is not directly required "
                "for the current Q1-Q3 workforce-pressure analysis."
            ),

        "Part_Time_Casual_pct":
            exclude(
                "Employment composition is not directly required "
                "for the current Q1-Q3 workforce-pressure analysis."
            )
    },

    # ========================================================
    # INDUSTRY OVERVIEW
    # ========================================================

    "nme_industry_overview_2024_25.csv": {

        "Industry":
            dimension(
                "Industry",
                "Primary industry dimension for CME sector analysis."
            ),

        "Source_Page":
            metadata(
                "Source_Page",
                "Required for traceability back to the NME report."
            ),

        "Total_Organisations":
            metric(
                "Total_CME_Organisations",
                "Organisations",
                "Directly supports CME scale by industry for Q1/Q3."
            ),

        "Organisation_Change":
            exclude(
                "Historical organisation-count change is not a "
                "core variable in the current Persona 3 questions."
            ),

        "Combined_Turnover_AUD":
            metric(
                "Combined_Turnover_AUD",
                "AUD",
                "Core economic-significance measure for Q1/Q3."
            ),

        "Turnover_Change_pct":
            exclude(
                "Historical turnover change is not projected "
                "workforce demand and is outside the core Master."
            ),

        "Combined_Assets_AUD":
            metric(
                "Combined_Assets_AUD",
                "AUD",
                "Useful supplementary measure of CME economic "
                "significance by industry."
            ),

        "Assets_Change_pct":
            exclude(
                "Asset growth/change is not directly required for "
                "the three current strategic questions."
            ),

        "Membership":
            exclude(
                "Membership is informative CME context but is not "
                "required for the current workforce-pressure questions."
            ),

        "Membership_Type":
            exclude(
                "Only relevant to the excluded membership measure."
            ),

        "Membership_Change_pct":
            exclude(
                "Membership change is outside the current analytical "
                "requirements."
            ),

        "Direct_Employment":
            metric(
                "Direct_Employment",
                "Persons",
                "Validated industry-level CME employment context."
            ),

        "Employment_Change_pct":
            exclude(
                "Historical employment change must not be substituted "
                "for projected workforce demand."
            ),

        "Top100_Count":
            metric(
                "Top100_Organisation_Count",
                "Organisations",
                "Useful Top 100 industry scale measure.",
                "Preserve value exactly and retain Top 100 metric "
                "scope in the Master."
            ),

        "Top100_Combined_Revenue_AUD":
            metric(
                "Top100_Combined_Revenue_AUD",
                "AUD",
                "Useful industry-level Top 100 economic-significance "
                "measure.",
                "Preserve value exactly; blank source values remain "
                "missing and must not be imputed."
            ),

        "Top100_Assets_Under_Management_AUD":
            metric(
                "Top100_Assets_Under_Management_AUD",
                "AUD",
                "Supplementary Top 100 economic-significance measure.",
                "Preserve value exactly; blank source values remain "
                "missing and must not be imputed."
            ),

        "Period":
            metadata(
                "Period",
                "Required to preserve FY2024-25 time context."
            )
    },

    # ========================================================
    # STATE x INDUSTRY TURNOVER
    # ========================================================

    "nme_industry_state_turnover_2024_25.csv": {

        "Industry":
            dimension(
                "Industry",
                "Industry dimension of the State x Industry grain."
            ),

        "State":
            dimension(
                "State",
                "State dimension of the State x Industry grain."
            ),

        "Turnover_AUD":
            metric(
                "Top100_State_Industry_Turnover_AUD",
                "AUD",
                "Key internal economic-significance measure at "
                "State x Industry grain.",
                "Preserve value exactly; Master scope must explicitly "
                "retain Top 100 coverage."
            ),

        "Source_Page":
            metadata(
                "Source_Page",
                "Required for report traceability."
            ),

        "Period":
            metadata(
                "Period",
                "Required to preserve FY2024-25 time context."
            ),

        "Coverage":
            metadata(
                "Coverage",
                "Critical scope control identifying that the data "
                "cover Top 100 organisations only."
            )
    },

    # ========================================================
    # TOP 100 INDUSTRY COUNT
    # ========================================================

    "nme_top100_industry_count_2024_25.csv": {

        "Industry":
            dimension(
                "Industry",
                "Industry dimension for Top 100 organisation count."
            ),

        "Organisation_Count":
            metric(
                "Top100_Organisation_Count",
                "Organisations",
                "Provides industry-level Top 100 organisation scale.",
                "Preserve value exactly and mark scope as Top 100."
            ),

        "Source_Page":
            metadata(
                "Source_Page",
                "Required for traceability."
            ),

        "Period":
            metadata(
                "Period",
                "Required to preserve FY2024-25 time context."
            )
    },

    # ========================================================
    # TOP 100 INDUSTRY REVENUE
    # ========================================================

    "nme_top100_industry_revenue_2024_25.csv": {

        "Industry":
            dimension(
                "Industry",
                "Industry dimension for Top 100 revenue."
            ),

        "Gross_Revenue_AUD":
            metric(
                "Top100_Gross_Revenue_AUD",
                "AUD",
                "Industry-level Top 100 economic-significance measure.",
                "Preserve value exactly and mark scope as Top 100."
            ),

        "Source_Page":
            metadata(
                "Source_Page",
                "Required for traceability."
            ),

        "Period":
            metadata(
                "Period",
                "Required to preserve FY2024-25 time context."
            )
    },

    # ========================================================
    # STATE OVERVIEW
    # ========================================================

    "nme_state_overview_2024_25.csv": {

        "State":
            dimension(
                "State",
                "Primary state/territory code for geographic analysis."
            ),

        "State_Name":
            dimension(
                "State_Name",
                "Readable state/territory name for team analysis."
            ),

        "Total_CME_Count":
            metric(
                "Total_CME_Organisations",
                "Organisations",
                "Core CME scale measure by state for Q1/Q3."
            ),

        "CME_Count_Change":
            exclude(
                "Historical CME-count change is not directly required "
                "for current Q1-Q3 analysis."
            ),

        "Combined_Turnover_AUD":
            metric(
                "Combined_Turnover_AUD",
                "AUD",
                "Core state-level CME economic-significance measure."
            ),

        "Turnover_Change_Pct":
            exclude(
                "Historical turnover change is not projected workforce "
                "demand."
            ),

        "Combined_Assets_AUD":
            metric(
                "Combined_Assets_AUD",
                "AUD",
                "Useful state-level supplementary economic-significance "
                "measure."
            ),

        "Assets_Change_Pct":
            exclude(
                "Asset change is not required for the current three "
                "strategic questions."
            ),

        "Combined_Membership":
            exclude(
                "Membership is not a required workforce-pressure input "
                "for Q1-Q3."
            ),

        "Membership_Change_Pct":
            exclude(
                "Membership change is outside the current scope."
            ),

        "SME_Sole_Trader_Membership":
            exclude(
                "Useful CME context but not required for the current "
                "Persona 3 workforce-pressure analysis."
            ),

        "SME_Membership_Change_Pct":
            exclude(
                "Membership change is outside the current scope."
            ),

        "Direct_Employment":
            metric(
                "Direct_Employment",
                "Persons",
                "Core state-level CME employment context."
            ),

        "Employment_Change_Pct":
            exclude(
                "Historical employment change must not be interpreted "
                "as projected workforce demand."
            ),

        "Source_Page":
            metadata(
                "Source_Page",
                "Required for report traceability."
            )
    },

    # ========================================================
    # STATE TOP 100 SUMMARY
    # ========================================================

    "nme_state_top100_summary_2024_25.csv": {

        "State":
            dimension(
                "State",
                "State dimension for Top 100 state summary."
            ),

        "Top100_Count":
            metric(
                "Top100_Organisation_Count",
                "Organisations",
                "State-level Top 100 organisation-scale context.",
                "Preserve value exactly and retain Top 100 scope."
            ),

        "Top100_Combined_Revenue_AUD":
            metric(
                "Top100_Combined_Revenue_AUD",
                "AUD",
                "State-level Top 100 economic-significance context.",
                "Preserve value exactly and retain Top 100 scope."
            ),

        "Top100_Assets_Under_Management_AUD":
            metric(
                "Top100_Assets_Under_Management_AUD",
                "AUD",
                "Supplementary state-level Top 100 economic context.",
                "Preserve value exactly and retain Top 100 scope."
            ),

        "Summary_Source_Page":
            metadata(
                "Source_Page",
                "Primary source page for the state Top 100 summary."
            ),

        "Snapshot_Source_Page":
            metadata(
                "Secondary_Source_Page",
                "State snapshot page retained for additional "
                "traceability."
            )
    }
}

# ============================================================
# 4. Step 8B metadata by dataset
# ============================================================

dataset_metadata = (
    profile[
        [
            "Dataset_File",
            "Analytical_Grain",
            "Dataset_Scope",
            "Relevant_Questions"
        ]
    ]
    .drop_duplicates()
    .set_index("Dataset_File")
    .to_dict("index")
)

# ============================================================
# 5. Validate specification coverage before output
# ============================================================

profile_pairs = set(
    zip(
        profile["Dataset_File"],
        profile["Column_Name"]
    )
)

mapping_pairs = set()

for dataset, columns in mapping.items():
    for column in columns:
        mapping_pairs.add(
            (dataset, column)
        )

missing_mappings = sorted(
    profile_pairs - mapping_pairs
)

unexpected_mappings = sorted(
    mapping_pairs - profile_pairs
)

exact_mapping_coverage_pass = (
    len(missing_mappings) == 0
    and
    len(unexpected_mappings) == 0
)

# ============================================================
# 6. Build field mapping register
# ============================================================

records = []

for _, row in profile.iterrows():

    dataset = row["Dataset_File"]
    column = row["Column_Name"]

    if dataset not in mapping:
        continue

    if column not in mapping[dataset]:
        continue

    decision = mapping[dataset][column]
    meta = dataset_metadata[dataset]

    records.append({
        "Dataset_File":
            dataset,

        "Source_Column":
            column,

        "Field_Class":
            decision["Field_Class"],

        "Include_In_Master":
            decision["Include_In_Master"],

        "Master_Field":
            decision["Master_Field"],

        "Canonical_Metric":
            decision["Canonical_Metric"],

        "Unit":
            decision["Unit"],

        "Record_Level":
            meta["Analytical_Grain"],

        "Dataset_Scope":
            meta["Dataset_Scope"],

        "Relevant_Questions":
            meta["Relevant_Questions"],

        "Source_Pandas_Dtype":
            row["Pandas_Dtype"],

        "Source_Missing_Count":
            row["Missing_Count"],

        "Source_Unique_Count":
            row["Unique_Count"],

        "Transformation_Rule":
            decision["Transformation_Rule"],

        "Mapping_Rationale":
            decision["Rationale"]
    })

result = pd.DataFrame(records)

# ============================================================
# 7. Validation
# ============================================================

expected_column_count_pass = (
    len(result) == 56
)

dataset_count_pass = (
    result["Dataset_File"].nunique() == 7
)

unique_source_mapping_pass = (
    result[
        [
            "Dataset_File",
            "Source_Column"
        ]
    ]
    .drop_duplicates()
    .shape[0]
    == len(result)
)

allowed_classes = {
    "DIMENSION",
    "METRIC",
    "METADATA",
    "EXCLUDE"
}

field_class_pass = (
    set(result["Field_Class"])
    .issubset(allowed_classes)
)

include_logic_pass = (
    (
        result.loc[
            result["Field_Class"] == "EXCLUDE",
            "Include_In_Master"
        ]
        .eq("NO")
        .all()
    )
    and
    (
        result.loc[
            result["Field_Class"] != "EXCLUDE",
            "Include_In_Master"
        ]
        .eq("YES")
        .all()
    )
)

included_mapping_populated_pass = (
    result.loc[
        result["Include_In_Master"] == "YES",
        "Master_Field"
    ]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
)

metric_definition_pass = (
    result.loc[
        result["Field_Class"] == "METRIC",
        "Canonical_Metric"
    ]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
)

metric_unit_pass = (
    result.loc[
        result["Field_Class"] == "METRIC",
        "Unit"
    ]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
)

# Required core analytical measures.
required_metrics = {
    "Direct_Employment",
    "Total_CME_Organisations",
    "Combined_Turnover_AUD",
    "Combined_Assets_AUD",
    "Top100_Organisation_Count",
    "Top100_Combined_Revenue_AUD",
    "Top100_Assets_Under_Management_AUD",
    "Top100_State_Industry_Turnover_AUD",
    "Top100_Gross_Revenue_AUD"
}

actual_metrics = set(
    result.loc[
        result["Field_Class"] == "METRIC",
        "Canonical_Metric"
    ]
)

required_metrics_pass = (
    required_metrics
    .issubset(actual_metrics)
)

# Workforce-pressure controls.
excluded_projection_proxy_columns = {
    "Employment_Change_pct",
    "Employment_Change_Pct",
    "Turnover_Change_pct",
    "Turnover_Change_Pct"
}

proxy_rows = result[
    result["Source_Column"]
    .isin(excluded_projection_proxy_columns)
]

projection_proxy_control_pass = (
    len(proxy_rows) > 0
    and
    proxy_rows["Field_Class"]
    .eq("EXCLUDE")
    .all()
)

# State x Industry turnover must keep coverage.
coverage_row = result[
    (
        result["Dataset_File"]
        == "nme_industry_state_turnover_2024_25.csv"
    )
    &
    (
        result["Source_Column"]
        == "Coverage"
    )
]

coverage_control_pass = (
    len(coverage_row) == 1
    and
    coverage_row.iloc[0]["Field_Class"]
    == "METADATA"
    and
    coverage_row.iloc[0]["Master_Field"]
    == "Coverage"
)

# Top 100 datasets must remain visibly scoped.
top100_scope_pass = (
    result.loc[
        result["Dataset_File"].isin(
            [
                "nme_industry_state_turnover_2024_25.csv",
                "nme_top100_industry_count_2024_25.csv",
                "nme_top100_industry_revenue_2024_25.csv",
                "nme_state_top100_summary_2024_25.csv"
            ]
        ),
        "Dataset_Scope"
    ]
    .astype(str)
    .str.contains(
        "Top 100",
        case=False,
        regex=False
    )
    .all()
)

overall_pass = all([
    exact_mapping_coverage_pass,
    expected_column_count_pass,
    dataset_count_pass,
    unique_source_mapping_pass,
    field_class_pass,
    include_logic_pass,
    included_mapping_populated_pass,
    metric_definition_pass,
    metric_unit_pass,
    required_metrics_pass,
    projection_proxy_control_pass,
    coverage_control_pass,
    top100_scope_pass,
])

# ============================================================
# 8. Save mapping specification
# ============================================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

result.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ============================================================
# 9. Console output
# ============================================================

print()
print("=" * 150)
print("STEP 8D — NME MASTER FIELD MAPPING SPECIFICATION")
print("=" * 150)

display_columns = [
    "Dataset_File",
    "Source_Column",
    "Field_Class",
    "Include_In_Master",
    "Master_Field",
    "Canonical_Metric",
    "Unit"
]

print()
print(
    result[display_columns]
    .to_string(index=False)
)

print()
print("=" * 150)
print("FIELD CLASS COUNTS")
print("=" * 150)

counts = result["Field_Class"].value_counts()

for field_class in [
    "DIMENSION",
    "METRIC",
    "METADATA",
    "EXCLUDE"
]:
    print(
        f"{field_class}: "
        f"{int(counts.get(field_class, 0))}"
    )

print()
print(
    "Included source columns:",
    int(
        result["Include_In_Master"]
        .eq("YES")
        .sum()
    )
)

print(
    "Excluded source columns:",
    int(
        result["Include_In_Master"]
        .eq("NO")
        .sum()
    )
)

print()
print("=" * 150)
print("CANONICAL MASTER METRICS")
print("=" * 150)

metrics = sorted(
    result.loc[
        result["Field_Class"] == "METRIC",
        "Canonical_Metric"
    ]
    .drop_duplicates()
    .tolist()
)

for metric_name in metrics:
    print(f"  - {metric_name}")

print()
print("=" * 150)
print("VALIDATION")
print("=" * 150)

checks = [
    (
        "All 56 Step 8C source columns mapped exactly",
        exact_mapping_coverage_pass
        and expected_column_count_pass
    ),
    (
        "All seven core datasets represented",
        dataset_count_pass
    ),
    (
        "Every source field has one unique mapping",
        unique_source_mapping_pass
    ),
    (
        "Only controlled field classes used",
        field_class_pass
    ),
    (
        "INCLUDE/EXCLUDE logic consistent",
        include_logic_pass
    ),
    (
        "All included fields have Master destinations",
        included_mapping_populated_pass
    ),
    (
        "All metric fields have canonical metric names",
        metric_definition_pass
    ),
    (
        "All metrics have explicit units",
        metric_unit_pass
    ),
    (
        "Required Persona 3 internal metrics preserved",
        required_metrics_pass
    ),
    (
        "Historical change fields not used as workforce projections",
        projection_proxy_control_pass
    ),
    (
        "State x Industry Top 100 coverage retained as metadata",
        coverage_control_pass
    ),
    (
        "Top 100 dataset scope preserved",
        top100_scope_pass
    ),
]

for label, passed in checks:
    print(
        f"{label}: "
        f"{'PASS' if passed else 'FAIL'}"
    )

if missing_mappings:
    print()
    print("MISSING FIELD MAPPINGS:")
    for dataset, column in missing_mappings:
        print(
            f"  - {dataset} :: {column}"
        )

if unexpected_mappings:
    print()
    print("UNEXPECTED FIELD MAPPINGS:")
    for dataset, column in unexpected_mappings:
        print(
            f"  - {dataset} :: {column}"
        )

print()
print(
    "STEP 8D VALIDATION:",
    "PASS" if overall_pass else "FAIL"
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NEXT: Step 8E will use this controlled mapping "
    "specification to reshape the selected NME datasets into "
    "a common long-format structure and construct the first "
    "version of the Persona 3 Internal Analysis Master CSV."
)

if not overall_pass:
    sys.exit(1)

