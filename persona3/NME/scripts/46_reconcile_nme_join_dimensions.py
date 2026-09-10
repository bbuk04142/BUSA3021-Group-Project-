from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"
OUT_DIR.mkdir(parents=True, exist_ok=True)

COLUMN_OUT = OUT_DIR / "04b_nme_column_inventory.csv"
RECON_OUT = OUT_DIR / "04b_nme_join_dimension_reconciliation.csv"

# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def normalise_column_name(name):
    text = str(name).strip().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_")


def sample_values(series, limit=8):
    values = (
        series.dropna()
        .astype(str)
        .str.strip()
    )

    values = values[values != ""]

    return " | ".join(
        values.drop_duplicates().head(limit).tolist()
    )


# ---------------------------------------------------------------------
# Dimension rules
#
# HIGH = strong candidate for a real join dimension.
# REVIEW = related name, but must not automatically be treated as a key.
#
# Measures such as Organisation_Count, employment measures and changes
# are deliberately not promoted to join keys.
# ---------------------------------------------------------------------

STRONG_RULES = {
    "State": {
        "state",
        "state_name",
        "state_territory",
        "state_or_territory",
        "jurisdiction",
    },

    "Industry": {
        "industry",
        "industry_name",
        "sector",
        "sector_name",
    },

    "Organisation": {
        "organisation",
        "organisation_name",
        "organization",
        "organization_name",
        "entity",
        "entity_name",
        "name",
        "cme",
        "cme_name",
        "fund",
        "fund_name",
    },

    "Period": {
        "year",
        "period",
        "financial_year",
        "reporting_year",
        "financial_period",
        "reporting_period",
    },
}


RELATED_TOKENS = {
    "State": [
        "state",
        "territory",
        "jurisdiction",
    ],

    "Industry": [
        "industry",
        "sector",
    ],

    "Organisation": [
        "organisation",
        "organization",
        "entity",
        "name",
        "cme",
        "fund",
        "company",
        "cooperative",
        "co_op",
    ],

    "Period": [
        "year",
        "period",
        "date",
    ],
}


# Known measure / non-key concepts.
NON_KEY_TOKENS = [
    "count",
    "total",
    "change",
    "growth",
    "employment",
    "turnover",
    "revenue",
    "asset",
    "membership",
    "percentage",
    "percent",
    "share",
    "rate",
    "ebit",
    "npat",
]


column_rows = []
reconciliation_rows = []

csv_files = sorted(DATA_DIR.rglob("*.csv"))

# ---------------------------------------------------------------------
# Inspect every column in every NME CSV.
# ---------------------------------------------------------------------

for file_path in csv_files:

    df = pd.read_csv(file_path)

    relative_path = file_path.relative_to(BASE).as_posix()

    for column in df.columns:

        original = str(column)
        normalised = normalise_column_name(original)

        series = df[column]

        non_null = series.dropna()
        non_null_count = int(len(non_null))

        unique_non_null = int(
            non_null.astype(str).nunique()
        )

        uniqueness_ratio = (
            unique_non_null / non_null_count
            if non_null_count > 0
            else None
        )

        samples = sample_values(series)

        # Full column inventory.
        column_rows.append({
            "Dataset": file_path.name,
            "Relative_Path": relative_path,
            "Rows": len(df),
            "Column": original,
            "Normalised_Column": normalised,
            "Data_Type": str(series.dtype),
            "Non_Null_Count": non_null_count,
            "Unique_Non_Null": unique_non_null,
            "Uniqueness_Ratio": (
                round(uniqueness_ratio, 4)
                if uniqueness_ratio is not None
                else None
            ),
            "Sample_Values": samples,
        })

        # -------------------------------------------------------------
        # Evaluate each core join dimension.
        # -------------------------------------------------------------

        for dimension in [
            "State",
            "Industry",
            "Organisation",
            "Period",
        ]:

            confidence = None
            reason = None

            # Strong exact-name candidate.
            if normalised in STRONG_RULES[dimension]:

                confidence = "HIGH"
                reason = "Exact or recognised join-dimension column name"

            else:
                related = any(
                    token in normalised
                    for token in RELATED_TOKENS[dimension]
                )

                if related:
                    confidence = "REVIEW"
                    reason = (
                        "Column name is related to the dimension "
                        "but requires manual review"
                    )

            if confidence is None:
                continue

            non_key_measure_flag = any(
                token in normalised
                for token in NON_KEY_TOKENS
            )

            # A recognised exact dimension such as State or Industry
            # should remain HIGH. Related measure columns are flagged
            # for review rather than promoted to keys.
            if (
                confidence == "REVIEW"
                and non_key_measure_flag
            ):
                reason = (
                    "Related dimension term found, but column appears "
                    "to be a measure or attribute rather than a join key"
                )

            reconciliation_rows.append({
                "Dataset": file_path.name,
                "Relative_Path": relative_path,
                "Rows": len(df),
                "Candidate_Dimension": dimension,
                "Column": original,
                "Normalised_Column": normalised,
                "Confidence": confidence,
                "Non_Key_Measure_Flag": (
                    "YES" if non_key_measure_flag else "NO"
                ),
                "Non_Null_Count": non_null_count,
                "Unique_Non_Null": unique_non_null,
                "Uniqueness_Ratio": (
                    round(uniqueness_ratio, 4)
                    if uniqueness_ratio is not None
                    else None
                ),
                "Sample_Values": samples,
                "Reason": reason,
            })


column_df = pd.DataFrame(column_rows)
recon_df = pd.DataFrame(reconciliation_rows)

column_df = column_df.sort_values(
    ["Dataset", "Column"]
).reset_index(drop=True)

if not recon_df.empty:
    recon_df = recon_df.sort_values(
        [
            "Candidate_Dimension",
            "Confidence",
            "Dataset",
            "Column",
        ]
    ).reset_index(drop=True)


column_df.to_csv(
    COLUMN_OUT,
    index=False,
    encoding="utf-8-sig"
)

recon_df.to_csv(
    RECON_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ---------------------------------------------------------------------
# Terminal summary
# ---------------------------------------------------------------------

print("=" * 118)
print("STEP 4B — NME JOIN DIMENSION SCHEMA RECONCILIATION")
print("=" * 118)
print()

print(f"NME CSV datasets scanned: {len(csv_files)}")
print(f"Total columns inspected: {len(column_df)}")
print(f"Dimension-related candidates found: {len(recon_df)}")
print()


for dimension in [
    "State",
    "Industry",
    "Organisation",
    "Period",
]:

    subset = recon_df[
        recon_df["Candidate_Dimension"] == dimension
    ]

    high = subset[
        subset["Confidence"] == "HIGH"
    ]

    review = subset[
        subset["Confidence"] == "REVIEW"
    ]

    print("-" * 118)
    print(f"[{dimension}]")
    print("-" * 118)

    print(
        f"HIGH candidates:   {len(high)} "
        f"across {high['Dataset'].nunique()} datasets"
    )

    print(
        f"REVIEW candidates: {len(review)} "
        f"across {review['Dataset'].nunique()} datasets"
    )

    if not high.empty:
        print()
        print("HIGH:")
        for _, row in high.iterrows():
            print(
                f"  {row['Dataset']} -> "
                f"{row['Column']} "
                f"[unique {row['Unique_Non_Null']}/"
                f"{row['Non_Null_Count']}]"
            )
            print(
                f"    Samples: {row['Sample_Values']}"
            )

    if not review.empty:
        print()
        print("REVIEW:")
        for _, row in review.iterrows():
            print(
                f"  {row['Dataset']} -> "
                f"{row['Column']} "
                f"(Measure flag: "
                f"{row['Non_Key_Measure_Flag']})"
            )
            print(
                f"    Samples: {row['Sample_Values']}"
            )

    print()


# ---------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------

print("=" * 118)
print("VALIDATION")
print("=" * 118)

dataset_pass = len(csv_files) == 22
column_output_pass = COLUMN_OUT.exists()
recon_output_pass = RECON_OUT.exists()

column_schema_required = {
    "Dataset",
    "Relative_Path",
    "Rows",
    "Column",
    "Normalised_Column",
    "Data_Type",
    "Non_Null_Count",
    "Unique_Non_Null",
    "Uniqueness_Ratio",
    "Sample_Values",
}

recon_schema_required = {
    "Dataset",
    "Relative_Path",
    "Rows",
    "Candidate_Dimension",
    "Column",
    "Normalised_Column",
    "Confidence",
    "Non_Key_Measure_Flag",
    "Non_Null_Count",
    "Unique_Non_Null",
    "Uniqueness_Ratio",
    "Sample_Values",
    "Reason",
}

column_schema_pass = (
    column_schema_required
    .issubset(set(column_df.columns))
)

recon_schema_pass = (
    recon_schema_required
    .issubset(set(recon_df.columns))
)

print(
    f"Expected 22 NME CSV datasets: "
    f"{'PASS' if dataset_pass else 'FAIL'} "
    f"({len(csv_files)}/22)"
)

print(
    "Column inventory created: "
    + ("PASS" if column_output_pass else "FAIL")
)

print(
    "Reconciliation output created: "
    + ("PASS" if recon_output_pass else "FAIL")
)

print(
    "Column inventory schema valid: "
    + ("PASS" if column_schema_pass else "FAIL")
)

print(
    "Reconciliation schema valid: "
    + ("PASS" if recon_schema_pass else "FAIL")
)

overall_pass = (
    dataset_pass
    and column_output_pass
    and recon_output_pass
    and column_schema_pass
    and recon_schema_pass
)

print()
print(
    "STEP 4B VALIDATION: "
    + ("PASS" if overall_pass else "FAIL")
)

print()
print(f"Output 1: {COLUMN_OUT.as_posix()}")
print(f"Output 2: {RECON_OUT.as_posix()}")
print()
print("No source datasets were modified.")
print("No datasets were joined.")
print("Nothing has been staged, committed or pushed.")
print("=" * 118)
