from pathlib import Path
import pandas as pd
import re
from collections import defaultdict

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_OUT = OUT_DIR / "03v_r21_industry_classification_crosswalk_audit.csv"
EVIDENCE_OUT = OUT_DIR / "03v_r21_industry_classification_crosswalk_evidence.csv"
LABEL_OUT = OUT_DIR / "03v_r21_industry_label_inventory.csv"


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def normalise(text):
    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(text).lower()
    ).strip("_")


def normalise_label(text):
    text = str(text).strip().lower()
    text = text.replace("&", "and")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def find_columns(df, detector):
    return [
        col for col in df.columns
        if detector(normalise(col))
    ]


# ---------------------------------------------------------------------
# Field detectors
# ---------------------------------------------------------------------

def is_industry_field(n):
    return (
        n in {
            "industry",
            "sector",
            "industry_sector",
            "sector_industry",
        }
        or n.endswith("_industry")
        or n.endswith("_sector")
    )


def is_standard_industry_code_field(n):
    terms = [
        "anzsic",
        "anzsic_code",
        "industry_code",
        "industry_class_code",
        "industry_classification_code",
        "standard_industry_code",
        "standard_sector_code",
    ]

    return any(term in n for term in terms)


def is_standard_industry_name_field(n):
    terms = [
        "anzsic_name",
        "anzsic_description",
        "standard_industry",
        "standard_industry_name",
        "standard_sector",
        "standard_sector_name",
        "industry_classification",
        "industry_classification_name",
    ]

    return any(term in n for term in terms)


def is_crosswalk_field(n):
    terms = [
        "crosswalk",
        "mapping",
        "mapped_industry",
        "mapped_sector",
        "source_industry",
        "source_sector",
        "target_industry",
        "target_sector",
        "canonical_industry",
        "canonical_sector",
        "harmonised_industry",
        "harmonized_industry",
        "harmonised_sector",
        "harmonized_sector",
    ]

    return any(term in n for term in terms)


# ---------------------------------------------------------------------
# Inspect all structured NME CSV datasets
# ---------------------------------------------------------------------

audit_rows = []
evidence_rows = []
label_rows = []

csv_files = sorted(DATA_DIR.rglob("*.csv"))

print("=" * 116)
print("R21 — INDUSTRY CLASSIFICATION CROSSWALK INSPECTION")
print("=" * 116)

for path in csv_files:

    try:
        df = pd.read_csv(path)

    except Exception as exc:
        print(f"\nFAILED TO READ: {path}")
        print(f"ERROR: {exc}")
        continue

    industry_cols = find_columns(
        df,
        is_industry_field,
    )

    standard_code_cols = find_columns(
        df,
        is_standard_industry_code_field,
    )

    standard_name_cols = find_columns(
        df,
        is_standard_industry_name_field,
    )

    crosswalk_cols = find_columns(
        df,
        is_crosswalk_field,
    )

    # Avoid double-counting ordinary Industry fields as explicit
    # standard/crosswalk fields.
    standard_name_cols = [
        col for col in standard_name_cols
        if col not in industry_cols
    ]

    crosswalk_cols = [
        col for col in crosswalk_cols
        if col not in industry_cols
    ]

    has_industry = len(industry_cols) > 0
    has_standard_code = len(standard_code_cols) > 0
    has_standard_name = len(standard_name_cols) > 0
    has_crosswalk = len(crosswalk_cols) > 0

    has_explicit_standard_classification = (
        has_standard_code
        or has_standard_name
    )

    has_explicit_crosswalk_structure = (
        has_crosswalk
        or (
            has_industry
            and has_explicit_standard_classification
        )
    )

    dataset_labels = []

    for col in industry_cols:

        values = (
            df[col]
            .dropna()
            .astype(str)
            .str.strip()
        )

        values = values[values != ""]

        for value in sorted(values.unique()):

            dataset_labels.append(value)

            label_rows.append({
                "Dataset": path.name,
                "Relative_Path":
                    path.relative_to(BASE).as_posix(),
                "Field": col,
                "Original_Label": value,
                "Normalised_Label":
                    normalise_label(value),
            })

    audit_rows.append({
        "Dataset": path.name,
        "Relative_Path": path.relative_to(BASE).as_posix(),
        "Rows": len(df),
        "Columns": len(df.columns),

        "Industry_Field_Count": len(industry_cols),
        "Industry_Fields": " | ".join(industry_cols),

        "Industry_Label_Count":
            len(set(dataset_labels)),

        "Industry_Labels":
            " | ".join(sorted(set(dataset_labels))),

        "Standard_Code_Field_Count":
            len(standard_code_cols),
        "Standard_Code_Fields":
            " | ".join(standard_code_cols),

        "Standard_Name_Field_Count":
            len(standard_name_cols),
        "Standard_Name_Fields":
            " | ".join(standard_name_cols),

        "Crosswalk_Field_Count":
            len(crosswalk_cols),
        "Crosswalk_Fields":
            " | ".join(crosswalk_cols),

        "Has_Industry": has_industry,
        "Has_Standard_Industry_Code":
            has_standard_code,
        "Has_Standard_Industry_Name":
            has_standard_name,
        "Has_Explicit_Standard_Classification":
            has_explicit_standard_classification,
        "Has_Explicit_Crosswalk_Structure":
            has_explicit_crosswalk_structure,
    })

    if (
        has_industry
        or has_standard_code
        or has_standard_name
        or has_crosswalk
    ):

        print("\n" + "-" * 116)
        print(f"FILE: {path.as_posix()}")

        print(
            "  INDUSTRY FIELDS: "
            + (
                " | ".join(industry_cols)
                if industry_cols
                else "(none)"
            )
        )

        print(
            "  INDUSTRY LABELS: "
            + (
                " | ".join(sorted(set(dataset_labels)))
                if dataset_labels
                else "(none)"
            )
        )

        print(
            "  STANDARD INDUSTRY CODE FIELDS: "
            + (
                " | ".join(standard_code_cols)
                if standard_code_cols
                else "(none)"
            )
        )

        print(
            "  STANDARD INDUSTRY NAME FIELDS: "
            + (
                " | ".join(standard_name_cols)
                if standard_name_cols
                else "(none)"
            )
        )

        print(
            "  EXPLICIT CROSSWALK FIELDS: "
            + (
                " | ".join(crosswalk_cols)
                if crosswalk_cols
                else "(none)"
            )
        )

        print(
            "  EXPLICIT CROSSWALK STRUCTURE: "
            + (
                "YES"
                if has_explicit_crosswalk_structure
                else "NO"
            )
        )

    evidence_groups = [
        ("Industry/Sector field", industry_cols),
        ("Standard industry code", standard_code_cols),
        ("Standard industry name", standard_name_cols),
        ("Explicit crosswalk field", crosswalk_cols),
    ]

    for evidence_type, columns in evidence_groups:

        for col in columns:

            values = (
                df[col]
                .dropna()
                .astype(str)
                .str.strip()
            )

            values = values[values != ""]
            unique_values = values.unique().tolist()

            evidence_rows.append({
                "Dataset": path.name,
                "Relative_Path":
                    path.relative_to(BASE).as_posix(),
                "Evidence_Type": evidence_type,
                "Field": col,
                "Non_Null_Values": len(values),
                "Distinct_Values": len(unique_values),
                "Sample_Values":
                    " | ".join(unique_values[:20]),
                "Has_Industry": has_industry,
                "Has_Standard_Industry_Code":
                    has_standard_code,
                "Has_Explicit_Crosswalk_Structure":
                    has_explicit_crosswalk_structure,
            })


# ---------------------------------------------------------------------
# Build dataframes
# ---------------------------------------------------------------------

audit_df = pd.DataFrame(audit_rows)

evidence_columns = [
    "Dataset",
    "Relative_Path",
    "Evidence_Type",
    "Field",
    "Non_Null_Values",
    "Distinct_Values",
    "Sample_Values",
    "Has_Industry",
    "Has_Standard_Industry_Code",
    "Has_Explicit_Crosswalk_Structure",
]

evidence_df = pd.DataFrame(
    evidence_rows,
    columns=evidence_columns,
)

label_columns = [
    "Dataset",
    "Relative_Path",
    "Field",
    "Original_Label",
    "Normalised_Label",
]

label_df = pd.DataFrame(
    label_rows,
    columns=label_columns,
)


# ---------------------------------------------------------------------
# Detect label variation across datasets
# ---------------------------------------------------------------------

label_to_datasets = defaultdict(set)

if not label_df.empty:

    for _, row in label_df.iterrows():

        label_to_datasets[
            row["Original_Label"]
        ].add(row["Dataset"])

all_original_labels = sorted(
    label_to_datasets.keys()
)

all_normalised_labels = sorted(
    label_df["Normalised_Label"].dropna().unique()
) if not label_df.empty else []


# ---------------------------------------------------------------------
# Known lexical/category variation evidence
#
# This is NOT an automatic semantic crosswalk.
# It only reports labels that differ in wording and may require
# harmonisation during integration.
# ---------------------------------------------------------------------

variation_groups = [
    {
        "Agribusiness",
        "Agribusiness and Fisheries",
    },
    {
        "Purchasing",
        "Purchasing Services",
        "Wholesaling and Purchasing Services",
        "Wholesaling",
    },
    {
        "Sport & Recreation",
        "Sport and Recreation",
    },
    {
        "Medical Services",
        "Medical & Health Services",
        "Medical",
        "Health Services",
    },
]

observed_variation_groups = []

for group in variation_groups:

    observed = sorted(
        label
        for label in group
        if label in all_original_labels
    )

    if len(observed) >= 2:
        observed_variation_groups.append(observed)


# ---------------------------------------------------------------------
# Save outputs
# ---------------------------------------------------------------------

audit_df.to_csv(
    AUDIT_OUT,
    index=False,
    encoding="utf-8-sig",
)

evidence_df.to_csv(
    EVIDENCE_OUT,
    index=False,
    encoding="utf-8-sig",
)

label_df.to_csv(
    LABEL_OUT,
    index=False,
    encoding="utf-8-sig",
)


# ---------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------

datasets_with_industry = int(
    audit_df["Has_Industry"].sum()
)

datasets_with_standard_code = int(
    audit_df["Has_Standard_Industry_Code"].sum()
)

datasets_with_standard_classification = int(
    audit_df[
        "Has_Explicit_Standard_Classification"
    ].sum()
)

datasets_with_crosswalk = int(
    audit_df[
        "Has_Explicit_Crosswalk_Structure"
    ].sum()
)

standard_code_fields_total = int(
    audit_df["Standard_Code_Field_Count"].sum()
)

crosswalk_fields_total = int(
    audit_df["Crosswalk_Field_Count"].sum()
)


# ---------------------------------------------------------------------
# R21 support checks
# ---------------------------------------------------------------------

industry_dimension_exists = (
    datasets_with_industry > 0
)

explicit_standard_classification_exists = (
    datasets_with_standard_classification > 0
)

explicit_crosswalk_exists = (
    datasets_with_crosswalk > 0
)

internal_label_variation_exists = (
    len(observed_variation_groups) > 0
)

# A crosswalk is not considered derivable merely because labels
# look similar. Semantic equivalence to a standard classification
# requires an explicit mapping or an external classification source.
derivable_from_nme_alone = (
    explicit_crosswalk_exists
)


# ---------------------------------------------------------------------
# Terminal summary
# ---------------------------------------------------------------------

print("\n" + "=" * 116)
print("R21 INDUSTRY CLASSIFICATION CROSSWALK SEARCH SUMMARY")
print("=" * 116)

print(
    f"Structured CSV datasets searched: "
    f"{len(audit_df)}"
)

print(
    f"Datasets with Industry/Sector: "
    f"{datasets_with_industry}"
)

print(
    f"Distinct original Industry/Sector labels: "
    f"{len(all_original_labels)}"
)

print(
    f"Distinct normalised Industry/Sector labels: "
    f"{len(all_normalised_labels)}"
)

print(
    f"Standard industry-code fields identified: "
    f"{standard_code_fields_total}"
)

print(
    f"Datasets with standard industry code: "
    f"{datasets_with_standard_code}"
)

print(
    "Datasets with explicit standard industry classification: "
    f"{datasets_with_standard_classification}"
)

print(
    f"Explicit crosswalk fields identified: "
    f"{crosswalk_fields_total}"
)

print(
    f"Datasets with explicit crosswalk structure: "
    f"{datasets_with_crosswalk}"
)


print("\nOBSERVED LABEL-VARIATION GROUPS")

if observed_variation_groups:

    for i, group in enumerate(
        observed_variation_groups,
        start=1,
    ):
        print(
            f"  {i}. "
            + " <-> ".join(group)
        )

else:
    print("  (none detected from configured review groups)")


print("\n" + "=" * 116)
print("R21 SUPPORT / DERIVABILITY CHECK")
print("=" * 116)

print(
    "Industry/Sector dimension exists in NME: "
    + (
        "YES"
        if industry_dimension_exists
        else "NO"
    )
)

print(
    "Internal Industry/Sector label variation exists: "
    + (
        "YES"
        if internal_label_variation_exists
        else "NO"
    )
)

print(
    "Explicit standard industry classification exists: "
    + (
        "YES"
        if explicit_standard_classification_exists
        else "NO"
    )
)

print(
    "Explicit Industry classification crosswalk exists: "
    + (
        "YES"
        if explicit_crosswalk_exists
        else "NO"
    )
)

print(
    "Industry classification crosswalk derivable from NME alone: "
    + (
        "YES"
        if derivable_from_nme_alone
        else "NO"
    )
)


print("\n" + "=" * 116)
print("R21 INSPECTION COMPLETE")
print("=" * 116)

print()
print("Full search audit saved to:")
print(AUDIT_OUT)

print()
print("Field-level evidence saved to:")
print(EVIDENCE_OUT)

print()
print("Industry-label inventory saved to:")
print(LABEL_OUT)

print()
print("IMPORTANT:")
print("- The existence of Industry/Sector labels does not itself constitute a classification crosswalk.")
print("- Similar-looking labels must not automatically be treated as equivalent classifications.")
print("- Internal wording harmonisation and mapping to an external standard classification are separate tasks.")
print("- ANZSIC or another standard industry code/name would provide stronger integration support if explicitly available.")
print("- If no explicit standard classification or crosswalk exists, external classification evidence will be required for defensible mapping.")
print("- Label variation is retained as evidence for later joinability and crosswalk work.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R21 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R21 classification.")
