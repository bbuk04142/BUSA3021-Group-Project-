from pathlib import Path
import pandas as pd
import sys

# ============================================================
# STEP 8E
# Build NME Persona 3 Internal Analysis Master
#
# Purpose:
# Transform the seven selected core NME datasets into one
# traceable, grain-safe, long-format internal analytical CSV.
#
# IMPORTANT:
# - Source CSVs are never modified.
# - Datasets are NOT joined together.
# - Each source metric becomes its own Master observation.
# - Original grain, scope, period and source traceability
#   are preserved.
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

OUTPUT_FILE = (
    ROOT / "curation"
    / "NME_Persona3_Internal_Analysis_Master.csv"
)

# ============================================================
# 1. Load control files
# ============================================================

selection = pd.read_csv(
    SELECTION_FILE,
    keep_default_na=False
)

mapping = pd.read_csv(
    MAPPING_FILE,
    keep_default_na=False
)

include_selection = selection[
    selection["Final_Curation_Decision"] == "INCLUDE"
].copy()

# ============================================================
# 2. Controlled Master columns
# ============================================================

MASTER_COLUMNS = [
    "Record_ID",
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

records = []

# ============================================================
# 3. Helper: determine metric-specific scope
# ============================================================

def determine_scope(dataset_file, dataset_scope, metric_name):

    # State x Industry file is explicitly Top 100 only.
    if dataset_file == "nme_industry_state_turnover_2024_25.csv":
        return "Top 100"

    # Explicit Top100 datasets.
    if dataset_file in {
        "nme_top100_industry_count_2024_25.csv",
        "nme_top100_industry_revenue_2024_25.csv",
        "nme_state_top100_summary_2024_25.csv"
    }:
        return "Top 100"

    # Industry overview contains both broader NME measures
    # and Top100-specific measures.
    if dataset_file == "nme_industry_overview_2024_25.csv":
        if metric_name.startswith("Top100_"):
            return "Top 100"
        return "NME industry overview"

    # State overview contains broader state-level NME measures.
    if dataset_file == "nme_state_overview_2024_25.csv":
        return "NME state overview"

    # National employment.
    if dataset_file == "nme_employment_2025.csv":
        return "NME national"

    return dataset_scope


# ============================================================
# 4. Helper: interpretation controls
# ============================================================

def interpretation_note(dataset_file, metric_name, scope):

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
# 5. Transform each INCLUDE dataset
# ============================================================

for _, dataset_meta in include_selection.iterrows():

    dataset_file = dataset_meta["Dataset_File"]
    source_path = ROOT / Path(dataset_meta["Relative_Path"])

    if not source_path.exists():
        print(f"ERROR: Missing source dataset: {source_path}")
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

    # --------------------------------------------------------
    # Each metric cell becomes one Master observation.
    # --------------------------------------------------------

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
                dimensions[master_field] = source_row[source_column]

        # Metadata
        for _, map_row in metadata_map.iterrows():

            source_column = map_row["Source_Column"]
            master_field = map_row["Master_Field"]

            value = source_row[source_column]

            # If multiple source columns map to the same metadata
            # destination, preserve the first non-empty value.
            if master_field in metadata_values:
                if (
                    str(metadata_values[master_field]).strip() == ""
                    and str(value).strip() != ""
                ):
                    metadata_values[master_field] = value

        # ----------------------------------------------------
        # Dataset with no explicit Period column:
        # retain the reporting period from the dataset identity.
        # ----------------------------------------------------

        if (
            str(metadata_values["Period"]).strip() == ""
            and "2024_25" in dataset_file
        ):
            metadata_values["Period"] = "FY2024-25"

        # Normalise numeric year labels such as 2025.0 -> 2025.
        period_text = str(metadata_values["Period"]).strip()

        try:
            period_number = float(period_text)

            if period_number.is_integer():
                metadata_values["Period"] = str(int(period_number))

        except (ValueError, TypeError):
            pass

        # ----------------------------------------------------
        # Metrics
        # ----------------------------------------------------

        for _, map_row in metric_map.iterrows():

            source_column = map_row["Source_Column"]
            metric_name = map_row["Canonical_Metric"]
            unit = map_row["Unit"]

            raw_value = source_row[source_column]

            # Preserve source missingness.
            if str(raw_value).strip() == "":
                continue

            # Convert analytical metric to numeric.
            numeric_value = pd.to_numeric(
                str(raw_value)
                .replace(",", "")
                .replace("$", ""),
                errors="coerce"
            )

            if pd.isna(numeric_value):
                print()
                print(
                    "ERROR: Non-numeric value found in metric field"
                )
                print(f"Dataset: {dataset_file}")
                print(f"Column:  {source_column}")
                print(f"Value:   {raw_value}")
                sys.exit(1)

            scope = determine_scope(
                dataset_file,
                dataset_meta["Dataset_Scope"],
                metric_name
            )

            coverage = metadata_values["Coverage"]

            if (
                scope == "Top 100"
                and str(coverage).strip() == ""
            ):
                coverage = "Top 100"

            records.append({
                "Record_ID": "",

                "Record_Level":
                    dataset_meta["Analytical_Grain"],

                "State":
                    dimensions["State"],

                "State_Name":
                    dimensions["State_Name"],

                "Industry":
                    dimensions["Industry"],

                "Metric":
                    metric_name,

                "Value":
                    numeric_value,

                "Unit":
                    unit,

                "Period":
                    metadata_values["Period"],

                "Scope":
                    scope,

                "Coverage":
                    coverage,

                "Relevant_Questions":
                    dataset_meta["Relevant_Questions"],

                "Source_Dataset":
                    dataset_file,

                # Human-readable source row:
                # pandas row 0 becomes source data row 1.
                "Source_Row":
                    int(source_index) + 1,

                "Source_Page":
                    metadata_values["Source_Page"],

                "Secondary_Source_Page":
                    metadata_values["Secondary_Source_Page"],

                "Interpretation_Note":
                    interpretation_note(
                        dataset_file,
                        metric_name,
                        scope
                    )
            })

# ============================================================
# 6. Build Master
# ============================================================

master = pd.DataFrame(
    records,
    columns=MASTER_COLUMNS
)

master.insert(
    0,
    "_Temporary_Order",
    range(1, len(master) + 1)
)

master["Record_ID"] = [
    f"NME-{i:04d}"
    for i in range(1, len(master) + 1)
]

master = master.drop(
    columns=["_Temporary_Order"]
)

# ============================================================
# 7. Structural validation
# ============================================================

record_id_unique_pass = (
    master["Record_ID"].nunique()
    == len(master)
)

record_id_complete_pass = (
    master["Record_ID"]
    .str.match(r"^NME-\d{4}$")
    .all()
)

seven_sources_pass = (
    master["Source_Dataset"].nunique()
    == 7
)

all_metrics_numeric_pass = (
    pd.to_numeric(
        master["Value"],
        errors="coerce"
    )
    .notna()
    .all()
)

metric_names_populated_pass = (
    master["Metric"]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
)

units_populated_pass = (
    master["Unit"]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
)

source_traceability_pass = (
    master["Source_Dataset"]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
    and
    pd.to_numeric(
        master["Source_Row"],
        errors="coerce"
    )
    .notna()
    .all()
)

# ------------------------------------------------------------
# Grain controls
# ------------------------------------------------------------

national_rows = master[
    master["Record_Level"] == "National"
]

national_grain_pass = (
    national_rows["State"]
    .astype(str).str.strip().eq("").all()
    and
    national_rows["Industry"]
    .astype(str).str.strip().eq("").all()
)

state_rows = master[
    master["Record_Level"] == "State"
]

state_grain_pass = (
    len(state_rows) > 0
    and
    state_rows["State"]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
)

industry_rows = master[
    master["Record_Level"] == "Industry"
]

industry_grain_pass = (
    len(industry_rows) > 0
    and
    industry_rows["Industry"]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
)

state_industry_rows = master[
    master["Record_Level"] == "State x Industry"
]

state_industry_grain_pass = (
    len(state_industry_rows) > 0
    and
    state_industry_rows["State"]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
    and
    state_industry_rows["Industry"]
    .astype(str)
    .str.strip()
    .ne("")
    .all()
)

# ------------------------------------------------------------
# Scope controls
# ------------------------------------------------------------

state_industry_scope_pass = (
    len(state_industry_rows) > 0
    and
    state_industry_rows["Scope"]
    .eq("Top 100")
    .all()
)

top100_rows = master[
    master["Metric"]
    .str.startswith("Top100_")
]

top100_scope_pass = (
    len(top100_rows) > 0
    and
    top100_rows["Scope"]
    .eq("Top 100")
    .all()
)

# ------------------------------------------------------------
# Required core metrics
# ------------------------------------------------------------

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

required_metrics_pass = (
    required_metrics
    .issubset(set(master["Metric"]))
)

# ------------------------------------------------------------
# No historical-change proxy fields
# ------------------------------------------------------------

forbidden_metric_terms = [
    "Change",
    "Growth",
    "Projection",
    "Shortage"
]

no_false_proxy_pass = (
    ~master["Metric"]
    .astype(str)
    .apply(
        lambda x:
        any(
            term.lower() in x.lower()
            for term in forbidden_metric_terms
        )
    )
).all()

overall_pass = all([
    len(master) > 0,
    record_id_unique_pass,
    record_id_complete_pass,
    seven_sources_pass,
    all_metrics_numeric_pass,
    metric_names_populated_pass,
    units_populated_pass,
    source_traceability_pass,
    national_grain_pass,
    state_grain_pass,
    industry_grain_pass,
    state_industry_grain_pass,
    state_industry_scope_pass,
    top100_scope_pass,
    required_metrics_pass,
    no_false_proxy_pass
])

# ============================================================
# 8. Save Master
# ============================================================

OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

master.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# ============================================================
# 9. Console summary
# ============================================================

print()
print("=" * 150)
print("STEP 8E — NME PERSONA 3 INTERNAL ANALYSIS MASTER")
print("=" * 150)

print()
print(f"Master observations: {len(master)}")
print(f"Source datasets:     {master['Source_Dataset'].nunique()}")
print(f"Record levels:       {master['Record_Level'].nunique()}")
print(f"Canonical metrics:   {master['Metric'].nunique()}")

print()
print("RECORD LEVEL COUNTS")
print("-" * 80)
print(
    master["Record_Level"]
    .value_counts()
    .to_string()
)

print()
print("METRIC COUNTS")
print("-" * 80)
print(
    master["Metric"]
    .value_counts()
    .sort_index()
    .to_string()
)

print()
print("SOURCE DATASET COUNTS")
print("-" * 80)
print(
    master["Source_Dataset"]
    .value_counts()
    .to_string()
)

print()
print("FIRST 20 MASTER OBSERVATIONS")
print("-" * 150)

preview_columns = [
    "Record_ID",
    "Record_Level",
    "State",
    "Industry",
    "Metric",
    "Value",
    "Unit",
    "Period",
    "Scope",
    "Source_Dataset",
    "Source_Row"
]

print(
    master[preview_columns]
    .head(20)
    .to_string(index=False)
)

print()
print("=" * 150)
print("VALIDATION")
print("=" * 150)

checks = [
    (
        "Master contains observations",
        len(master) > 0
    ),
    (
        "Record IDs unique",
        record_id_unique_pass
    ),
    (
        "Record IDs complete and controlled",
        record_id_complete_pass
    ),
    (
        "All seven core source datasets represented",
        seven_sources_pass
    ),
    (
        "All Master metric values numeric",
        all_metrics_numeric_pass
    ),
    (
        "All metric names populated",
        metric_names_populated_pass
    ),
    (
        "All metric units populated",
        units_populated_pass
    ),
    (
        "Every observation traceable to source dataset and row",
        source_traceability_pass
    ),
    (
        "National grain preserved",
        national_grain_pass
    ),
    (
        "State grain preserved",
        state_grain_pass
    ),
    (
        "Industry grain preserved",
        industry_grain_pass
    ),
    (
        "State x Industry grain preserved",
        state_industry_grain_pass
    ),
    (
        "State x Industry data retain Top 100 scope",
        state_industry_scope_pass
    ),
    (
        "All Top100 metrics retain Top 100 scope",
        top100_scope_pass
    ),
    (
        "All required internal metrics represented",
        required_metrics_pass
    ),
    (
        "No historical-change/shortage/projection proxy introduced",
        no_false_proxy_pass
    ),
]

for label, passed in checks:
    print(
        f"{label}: "
        f"{'PASS' if passed else 'FAIL'}"
    )

print()
print(
    "STEP 8E VALIDATION:",
    "PASS" if overall_pass else "FAIL"
)

print()
print("Output:")
print(OUTPUT_FILE)

print()
print(
    "NEXT: Step 8F will independently reconstruct expected "
    "observations from the seven selected source datasets and "
    "reconcile them against this Master at record/value/grain/"
    "scope/period/source level."
)

if not overall_pass:
    sys.exit(1)

