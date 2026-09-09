from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_OUT = OUT_DIR / "03k_r10_occupation_geography_audit.csv"
EVIDENCE_OUT = OUT_DIR / "03k_r10_occupation_geography_evidence.csv"


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def normalise(text):
    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(text).lower()
    ).strip("_")


def is_occupation_field(column):
    """
    Detect genuine occupation-dimension candidates.

    Leadership-only roles such as CEO, Chair and Director
    are not treated as general workforce occupations.
    """
    c = normalise(column)

    occupation_terms = [
        "occupation",
        "occupations",
        "anzsco",
        "occupation_code",
        "occupation_name",
        "job_title",
        "job_titles",
    ]

    return any(
        term in c
        for term in occupation_terms
    )


def is_geography_field(column):
    """
    Detect State/Territory or other explicit geographic fields.
    """
    c = normalise(column)

    exact_terms = {
        "state",
        "state_territory",
        "state_or_territory",
        "territory",
        "region",
        "geography",
        "location",
    }

    return (
        c in exact_terms
        or c.endswith("_state")
        or c.endswith("_territory")
        or c.endswith("_region")
    )


def classify_geography_field(column):
    c = normalise(column)

    if c in {
        "state",
        "state_territory",
        "state_or_territory",
    }:
        return "State / Territory"

    if "territory" in c:
        return "Territory"

    if "region" in c:
        return "Region"

    if "location" in c:
        return "Location"

    if "geography" in c:
        return "Geography"

    return "Geographic field"


# ---------------------------------------------------------------------
# Inspect all structured NME CSV datasets
# ---------------------------------------------------------------------

audit_rows = []
evidence_rows = []

csv_files = sorted(DATA_DIR.rglob("*.csv"))

print("=" * 95)
print("R10 — OCCUPATION × GEOGRAPHY INSPECTION")
print("=" * 95)

for path in csv_files:

    try:
        df = pd.read_csv(path)

    except Exception as exc:
        print(f"\nFAILED TO READ: {path}")
        print(f"ERROR: {exc}")
        continue

    occupation_fields = [
        col for col in df.columns
        if is_occupation_field(col)
    ]

    geography_fields = [
        col for col in df.columns
        if is_geography_field(col)
    ]

    has_occupation = bool(occupation_fields)
    has_geography = bool(geography_fields)

    has_complete_combination = (
        has_occupation and has_geography
    )

    audit_rows.append({
        "Dataset": path.name,
        "Relative_Path": path.relative_to(BASE).as_posix(),
        "Rows": len(df),
        "Columns": len(df.columns),
        "Has_Occupation": has_occupation,
        "Occupation_Fields": " | ".join(occupation_fields),
        "Has_Geography": has_geography,
        "Geography_Fields": " | ".join(geography_fields),
        "Has_Occupation_Geography": has_complete_combination,
    })

    # Print datasets containing either component.
    if has_occupation or has_geography:

        print("\n" + "-" * 95)
        print(f"FILE: {path.as_posix()}")

        print(
            "  OCCUPATION: "
            + (
                " | ".join(occupation_fields)
                if occupation_fields
                else "NONE"
            )
        )

        print(
            "  GEOGRAPHY: "
            + (
                " | ".join(geography_fields)
                if geography_fields
                else "NONE"
            )
        )

        print(
            "  COMPLETE OCCUPATION × GEOGRAPHY: "
            + (
                "YES"
                if has_complete_combination
                else "NO"
            )
        )

        # Save detailed geography evidence.
        for field in geography_fields:

            values = (
                df[field]
                .dropna()
                .astype(str)
                .str.strip()
            )

            values = values[values != ""]
            unique_values = sorted(
                values.unique().tolist()
            )

            evidence_rows.append({
                "Dataset": path.name,
                "Relative_Path": path.relative_to(BASE).as_posix(),
                "Evidence_Type": "Geography",
                "Field": field,
                "Field_Classification": classify_geography_field(field),
                "Non_Null_Values": int(df[field].notna().sum()),
                "Distinct_Values": len(unique_values),
                "Sample_Values": " | ".join(unique_values[:20]),
                "Occupation_Coexists": has_occupation,
                "Occupation_Fields": " | ".join(occupation_fields),
            })

        # Save any occupation candidates separately.
        for field in occupation_fields:

            values = (
                df[field]
                .dropna()
                .astype(str)
                .str.strip()
            )

            values = values[values != ""]
            unique_values = sorted(
                values.unique().tolist()
            )

            evidence_rows.append({
                "Dataset": path.name,
                "Relative_Path": path.relative_to(BASE).as_posix(),
                "Evidence_Type": "Occupation",
                "Field": field,
                "Field_Classification": "Occupation",
                "Non_Null_Values": int(df[field].notna().sum()),
                "Distinct_Values": len(unique_values),
                "Sample_Values": " | ".join(unique_values[:20]),
                "Occupation_Coexists": True,
                "Occupation_Fields": " | ".join(occupation_fields),
            })


# ---------------------------------------------------------------------
# Save evidence files
# ---------------------------------------------------------------------

audit_df = pd.DataFrame(audit_rows)

evidence_columns = [
    "Dataset",
    "Relative_Path",
    "Evidence_Type",
    "Field",
    "Field_Classification",
    "Non_Null_Values",
    "Distinct_Values",
    "Sample_Values",
    "Occupation_Coexists",
    "Occupation_Fields",
]

evidence_df = pd.DataFrame(
    evidence_rows,
    columns=evidence_columns
)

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


# ---------------------------------------------------------------------
# Summary statistics
# ---------------------------------------------------------------------

occupation_dataset_count = int(
    audit_df["Has_Occupation"].sum()
)

geography_dataset_count = int(
    audit_df["Has_Geography"].sum()
)

complete_dataset_count = int(
    audit_df["Has_Occupation_Geography"].sum()
)


# Collect geographic coverage across all geography fields.
all_geo_values = set()

for path in csv_files:

    try:
        df = pd.read_csv(path)
    except Exception:
        continue

    for col in df.columns:

        if not is_geography_field(col):
            continue

        values = (
            df[col]
            .dropna()
            .astype(str)
            .str.strip()
        )

        values = values[values != ""]

        all_geo_values.update(
            values.unique().tolist()
        )


# Standard Australian State/Territory coverage.
expected_states = {
    "ACT",
    "NSW",
    "NT",
    "QLD",
    "SA",
    "TAS",
    "VIC",
    "WA",
}

observed_states = (
    expected_states.intersection(all_geo_values)
)

missing_states = (
    expected_states - observed_states
)


# ---------------------------------------------------------------------
# Terminal output
# ---------------------------------------------------------------------

print("\n" + "=" * 95)
print("R10 COMPONENT AVAILABILITY SUMMARY")
print("=" * 95)

print(
    f"Structured CSV datasets searched: "
    f"{len(audit_df)}"
)

print(
    f"Datasets with Occupation: "
    f"{occupation_dataset_count}"
)

print(
    f"Datasets with Geography: "
    f"{geography_dataset_count}"
)

print(
    "Datasets with complete "
    "Occupation × Geography: "
    f"{complete_dataset_count}"
)


print("\n" + "=" * 95)
print("R10 GEOGRAPHIC COVERAGE SUMMARY")
print("=" * 95)

print(
    "Australian States/Territories observed: "
    f"{len(observed_states)}/8"
)

print(
    "Observed: "
    + (
        " | ".join(sorted(observed_states))
        if observed_states
        else "NONE"
    )
)

print(
    "Missing: "
    + (
        " | ".join(sorted(missing_states))
        if missing_states
        else "NONE"
    )
)


print("\n" + "=" * 95)
print("R10 REQUIRED GRANULARITY CHECK")
print("=" * 95)

print(
    "Geography dimension exists: "
    + (
        "YES"
        if geography_dataset_count > 0
        else "NO"
    )
)

print(
    "Occupation dimension exists: "
    + (
        "YES"
        if occupation_dataset_count > 0
        else "NO"
    )
)

print(
    "Occupation × Geography directly available: "
    + (
        "YES"
        if complete_dataset_count > 0
        else "NO"
    )
)

print(
    "Occupation × State/Territory analysis "
    "possible from NME alone: "
    + (
        "YES"
        if complete_dataset_count > 0
        else "NO"
    )
)


print("\n" + "=" * 95)
print("R10 INSPECTION COMPLETE")
print("=" * 95)

print()
print("Full dataset audit saved to:")
print(AUDIT_OUT)

print()
print("Geography/occupation evidence saved to:")
print(EVIDENCE_OUT)

print()
print("IMPORTANT:")
print("- State/Territory availability alone is not Occupation × Geography data.")
print("- Occupation and Geography must coexist at a compatible analytical grain.")
print("- Leadership roles such as CEO, Chair and Director are not treated as general occupations.")
print("- Industry is not treated as geography.")
print("- Employment headcount is not treated as occupation data.")
print("- Geographic coverage across datasets does not create an occupation dimension.")
print("- Components in separate datasets cannot be joined when the occupation key is absent.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R10 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R10 classification.")
