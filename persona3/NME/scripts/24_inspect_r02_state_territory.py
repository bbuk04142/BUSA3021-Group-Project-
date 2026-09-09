from pathlib import Path
import pandas as pd

# ---------------------------------------------------------
# NME Persona 3 Feasibility Audit
# Step 3B-R02: Inspect State / Territory evidence
#
# Requirement:
# R02 - State / Territory
#
# Purpose:
# - Find every structured NME CSV containing a State or
#   State/Territory field
# - Inspect actual geographic values
# - Check coverage of all 8 Australian States/Territories
# - Inspect what other dimensions coexist with State
#
# IMPORTANT:
# - Existing structured NME data is READ ONLY
# - No automatic feasibility judgement is made here
# ---------------------------------------------------------

DATA_DIR = Path("persona3/NME/data")
OUTPUT_DIR = Path("persona3/NME/feasibility")

EVIDENCE_FILE = (
    OUTPUT_DIR / "03c_r02_state_territory_evidence.csv"
)

COVERAGE_FILE = (
    OUTPUT_DIR / "03c_r02_state_territory_coverage.csv"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

EXPECTED_STATES = {
    "NSW",
    "VIC",
    "QLD",
    "WA",
    "SA",
    "TAS",
    "ACT",
    "NT",
}

csv_files = sorted(DATA_DIR.rglob("*.csv"))

evidence_rows = []
coverage_rows = []

print("=" * 90)
print("R02 — STATE / TERRITORY EVIDENCE INSPECTION")
print("=" * 90)
print()

for file_path in csv_files:

    df = pd.read_csv(file_path)

    matching_columns = [
        col for col in df.columns
        if str(col).strip().lower()
        in {
            "state",
            "state_territory",
            "state / territory",
            "state/territory",
        }
    ]

    if not matching_columns:
        continue

    for state_column in matching_columns:

        state_values = (
            df[state_column]
            .dropna()
            .astype(str)
            .str.strip()
        )

        unique_values = sorted(
            state_values.drop_duplicates().tolist()
        )

        actual_states = set(unique_values) & EXPECTED_STATES
        missing_states = EXPECTED_STATES - actual_states
        non_standard_values = (
            set(unique_values) - EXPECTED_STATES
        )

        # Detect dimensions that coexist with State
        lower_columns = {
            str(col).strip().lower(): str(col)
            for col in df.columns
        }

        dimension_flags = {
            "Has_Industry": any(
                key in lower_columns
                for key in ["industry", "sector"]
            ),
            "Has_Organisation": any(
                key in lower_columns
                for key in [
                    "organisation",
                    "organization",
                    "name",
                ]
            ),
            "Has_Employment": any(
                "employment" in str(col).lower()
                or "employee" in str(col).lower()
                for col in df.columns
            ),
            "Has_Turnover_Revenue": any(
                "turnover" in str(col).lower()
                or "revenue" in str(col).lower()
                for col in df.columns
            ),
            "Has_Assets": any(
                "asset" in str(col).lower()
                for col in df.columns
            ),
            "Has_Membership": any(
                "member" in str(col).lower()
                for col in df.columns
            ),
            "Has_Rank": any(
                str(col).strip().lower() == "rank"
                or str(col).strip().lower().endswith("_rank")
                for col in df.columns
            ),
        }

        evidence_rows.append({
            "Requirement_ID": "R02",
            "Requirement": "State / Territory",
            "Dataset_File": file_path.name,
            "Relative_Path": file_path.as_posix(),
            "State_Field": state_column,
            "Dataset_Rows": len(df),
            "Non_Null_State_Values": len(state_values),
            "Unique_State_Value_Count": len(unique_values),
            "Actual_State_Territory_Count": len(actual_states),
            "Actual_States_Territories": (
                " | ".join(sorted(actual_states))
            ),
            "Missing_States_Territories": (
                " | ".join(sorted(missing_states))
                if missing_states
                else "NONE"
            ),
            "Non_Standard_State_Values": (
                " | ".join(sorted(non_standard_values))
                if non_standard_values
                else "NONE"
            ),
            **dimension_flags,
        })

        for state in sorted(EXPECTED_STATES):
            coverage_rows.append({
                "Dataset_File": file_path.name,
                "State_Territory": state,
                "Present": (
                    "Yes" if state in actual_states else "No"
                ),
                "Row_Count": int(
                    (state_values == state).sum()
                ),
            })

        print("-" * 90)
        print(f"FILE: {file_path.as_posix()}")
        print(f"STATE FIELD: {state_column}")
        print(f"ROWS: {len(df)}")
        print()

        print(
            "ACTUAL STATES/TERRITORIES "
            f"({len(actual_states)}/8):"
        )

        for state in sorted(actual_states):
            count = int((state_values == state).sum())
            print(f"  {state}: {count} row(s)")

        print()

        if missing_states:
            print(
                "MISSING FROM THIS DATASET: "
                + ", ".join(sorted(missing_states))
            )
        else:
            print(
                "MISSING FROM THIS DATASET: NONE "
                "(all 8 represented)"
            )

        if non_standard_values:
            print(
                "NON-STANDARD VALUES: "
                + ", ".join(sorted(non_standard_values))
            )
        else:
            print("NON-STANDARD VALUES: NONE")

        print()
        print("COEXISTING DIMENSIONS:")

        for key, value in dimension_flags.items():
            print(f"  {key}: {'YES' if value else 'NO'}")

        print()


evidence_df = pd.DataFrame(evidence_rows)
coverage_df = pd.DataFrame(coverage_rows)

if evidence_df.empty:
    raise ValueError(
        "No State / Territory fields were found."
    )

evidence_df.to_csv(
    EVIDENCE_FILE,
    index=False,
    encoding="utf-8-sig",
)

coverage_df.to_csv(
    COVERAGE_FILE,
    index=False,
    encoding="utf-8-sig",
)


# ---------------------------------------------------------
# Cross-dataset coverage summary
# ---------------------------------------------------------

all_actual_states = set()

for values in evidence_df["Actual_States_Territories"]:
    if pd.notna(values) and values:
        all_actual_states.update(
            value.strip()
            for value in values.split("|")
        )

all_actual_states = {
    value for value in all_actual_states
    if value in EXPECTED_STATES
}

overall_missing = EXPECTED_STATES - all_actual_states


print("=" * 90)
print("CROSS-DATASET STATE / TERRITORY SUMMARY")
print("=" * 90)

print(
    "Overall Australian State/Territory coverage: "
    f"{len(all_actual_states)}/8"
)

print(
    "States/Territories represented somewhere in NME data:"
)

for state in sorted(all_actual_states):
    dataset_count = int(
        coverage_df[
            (coverage_df["State_Territory"] == state)
            & (coverage_df["Present"] == "Yes")
        ]["Dataset_File"].nunique()
    )

    print(
        f"  {state}: appears in "
        f"{dataset_count} dataset(s)"
    )

print()

if overall_missing:
    print(
        "States/Territories absent from ALL inspected datasets:"
    )
    for state in sorted(overall_missing):
        print(f"  {state}")
else:
    print(
        "States/Territories absent from ALL inspected datasets: NONE"
    )

print()

print("=" * 90)
print("R02 INSPECTION COMPLETE")
print("=" * 90)

print(
    f"Datasets containing State/Territory: "
    f"{evidence_df['Dataset_File'].nunique()}"
)

print(
    f"Overall geographic coverage: "
    f"{len(all_actual_states)}/8"
)

print()

print("Evidence saved to:")
print(EVIDENCE_FILE)

print()

print("Coverage matrix saved to:")
print(COVERAGE_FILE)

print()

print("IMPORTANT:")
print(
    "- State/Territory presence and coverage have been "
    "checked from actual structured NME data."
)
print(
    "- Coexisting Industry, Organisation, Employment, "
    "Turnover, Assets and Membership dimensions were inspected."
)
print(
    "- A dataset does NOT need all 8 States/Territories "
    "to be useful; dataset scope must be considered."
)
print(
    "- No final R02 feasibility judgement has been "
    "assigned automatically."
)
print(
    "- Send this terminal output back for manual review "
    "and R02 classification."
)
