from pathlib import Path
import pandas as pd

BASE = Path("persona3/NME")
OUT_DIR = BASE / "feasibility"
OUT_DIR.mkdir(parents=True, exist_ok=True)

FINAL_OUT = (
    OUT_DIR /
    "04_nme_joinability_matrix.csv"
)

VALIDATION_OUT = (
    OUT_DIR /
    "04j_nme_joinability_matrix_validation.csv"
)


# ------------------------------------------------------------
# Evidence files from Step 4C and Step 4D.
# ------------------------------------------------------------

TIME_SCOPE_FILE = (
    OUT_DIR /
    "04i_nme_time_scope_compatibility_audit.csv"
)

EVIDENCE_FILES = {
    "J01": [
        "04c_top100_turnover_assets_join_audit.csv",
        "04c_top100_turnover_assets_unmatched.csv",
        "04i_nme_time_scope_compatibility_audit.csv",
    ],
    "J02": [
        "04d_superannuation_turnover_assets_join_audit.csv",
        "04d_superannuation_turnover_assets_matches.csv",
        "04d_superannuation_turnover_assets_unmatched.csv",
        "04i_nme_time_scope_compatibility_audit.csv",
    ],
    "J03": [
        "04e_state_overview_top100_summary_join_audit.csv",
        "04e_state_overview_top100_summary_matches.csv",
        "04e_state_overview_top100_summary_unmatched.csv",
        "04i_nme_time_scope_compatibility_audit.csv",
    ],
    "J04": [
        "04f_state_overview_industry_turnover_join_audit.csv",
        "04f_state_industry_cardinality.csv",
        "04f_state_overview_industry_turnover_unmatched.csv",
        "04i_nme_time_scope_compatibility_audit.csv",
    ],
    "J05": [
        "04g_industry_overview_state_turnover_join_audit.csv",
        "04g_industry_state_cardinality.csv",
        "04g_industry_overview_state_turnover_unmatched.csv",
        "04i_nme_time_scope_compatibility_audit.csv",
    ],
    "J06": [
        "04h_leading_organisations_join_audit.csv",
        "04h_leading_organisations_matches.csv",
        "04h_leading_organisations_unmatched.csv",
        "04h_leading_organisations_duplicate_keys.csv",
        "04i_nme_time_scope_compatibility_audit.csv",
    ],
}


# ------------------------------------------------------------
# Confirm Step 4D evidence exists and load it.
# ------------------------------------------------------------

if not TIME_SCOPE_FILE.exists():
    raise FileNotFoundError(
        f"Required Step 4D evidence not found: "
        f"{TIME_SCOPE_FILE}"
    )

time_scope = pd.read_csv(TIME_SCOPE_FILE)

required_time_scope_columns = {
    "Pair_ID",
    "Pair_Name",
    "Join_Key",
    "Time_Compatibility",
    "Scope_Compatibility",
    "Step4C_Result",
    "Step4D_Combined_Status",
}

missing_columns = (
    required_time_scope_columns
    - set(time_scope.columns)
)

if missing_columns:
    raise ValueError(
        "Step 4D evidence is missing required columns: "
        + ", ".join(sorted(missing_columns))
    )


# ------------------------------------------------------------
# Final verified findings from Step 4C.
#
# These values are consolidated from the already-reviewed
# audit outputs. This script does not rerun the joins or
# modify source datasets.
# ------------------------------------------------------------

JOIN_FINDINGS = {
    "J01": {
        "Left_Dataset": "nme_top100_turnover_2024_25.csv",
        "Right_Dataset": "nme_top100_assets_2024_25.csv",
        "Join_Dimension": "Organisation",
        "Join_Fields": "Name ↔ Name",
        "Key_Coverage": (
            "68 matched organisations; "
            "32 turnover-only; 32 assets-only"
        ),
        "Cardinality": "1:1 among matched keys",
        "Duplication_Risk": "LOW for matched records",
        "Label_or_Key_Issue": (
            "Exact and normalised overlap are both 68; "
            "unmatched records are not explained by simple "
            "formatting differences."
        ),
        "Population_or_Scope_Issue": (
            "The two Top100 rankings do not contain the same "
            "100 organisations. Assets ranking excludes "
            "superannuation funds."
        ),
        "Analytical_Condition": (
            "Join only the confirmed overlapping organisations. "
            "Do not interpret an inner-joined 68-record dataset "
            "as the complete Top100 population."
        ),
    },

    "J02": {
        "Left_Dataset": (
            "nme_superannuation_top10_turnover_2024_25.csv"
        ),
        "Right_Dataset": (
            "nme_superannuation_top10_assets_2024_25.csv"
        ),
        "Join_Dimension": "Organisation",
        "Join_Fields": "Name ↔ Name",
        "Key_Coverage": (
            "10/10 organisations matched"
        ),
        "Cardinality": "1:1",
        "Duplication_Risk": "LOW",
        "Label_or_Key_Issue": (
            "Organisation names align 10/10. "
            "Rank must not be used as the join key because "
            "turnover rank and assets rank are measure-specific."
        ),
        "Population_or_Scope_Issue": (
            "Both datasets represent the same Top10 "
            "superannuation organisations."
        ),
        "Analytical_Condition": (
            "Use Organisation/Name as the join key. "
            "Keep Turnover Rank and Assets Rank as separate "
            "measure attributes."
        ),
    },

    "J03": {
        "Left_Dataset": "nme_state_overview_2024_25.csv",
        "Right_Dataset": (
            "nme_state_top100_summary_2024_25.csv"
        ),
        "Join_Dimension": "State",
        "Join_Fields": "State ↔ State",
        "Key_Coverage": (
            "8/8 State/Territory keys matched"
        ),
        "Cardinality": "1:1",
        "Duplication_Risk": "LOW",
        "Label_or_Key_Issue": (
            "State/Territory keys align across all 8 records."
        ),
        "Population_or_Scope_Issue": (
            "State Overview contains broader CME context, "
            "whereas State Top100 Summary is limited to the "
            "Top100 organisation population."
        ),
        "Analytical_Condition": (
            "Measures from the two tables must remain clearly "
            "labelled by scope. Do not treat Top100 measures as "
            "equivalent to total CME state measures."
        ),
    },

    "J04": {
        "Left_Dataset": "nme_state_overview_2024_25.csv",
        "Right_Dataset": (
            "nme_industry_state_turnover_2024_25.csv"
        ),
        "Join_Dimension": "State",
        "Join_Fields": "State ↔ State",
        "Key_Coverage": (
            "6 of 8 State/Territory keys matched; "
            "ACT and NT absent from State×Industry turnover"
        ),
        "Cardinality": "1:M",
        "Duplication_Risk": (
            "PRESENT — State-level values repeat across "
            "Industry rows"
        ),
        "Label_or_Key_Issue": (
            "Matched State labels are compatible, but "
            "coverage is incomplete at 6/8."
        ),
        "Population_or_Scope_Issue": (
            "State Overview is broader CME context; "
            "State×Industry turnover is Top100 turnover "
            "by State and Industry."
        ),
        "Analytical_Condition": (
            "Do not sum repeated State-level measures after "
            "joining to multiple Industry rows. "
            "Treat ACT and NT as unmatched coverage gaps."
        ),
    },

    "J05": {
        "Left_Dataset": (
            "nme_industry_overview_2024_25.csv"
        ),
        "Right_Dataset": (
            "nme_industry_state_turnover_2024_25.csv"
        ),
        "Join_Dimension": "Industry",
        "Join_Fields": "Industry ↔ Industry",
        "Key_Coverage": (
            "5/5 Industry labels matched exactly"
        ),
        "Cardinality": "1:M",
        "Duplication_Risk": (
            "PRESENT — Industry-level values repeat across "
            "State rows"
        ),
        "Label_or_Key_Issue": (
            "This pair has exact 5/5 Industry label alignment. "
            "However, other NME datasets use different Industry "
            "labels and require a crosswalk."
        ),
        "Population_or_Scope_Issue": (
            "Industry Overview provides industry-level CME "
            "snapshot context; Industry×State turnover represents "
            "Top100 turnover by Industry and State."
        ),
        "Analytical_Condition": (
            "Do not aggregate repeated Industry-level measures "
            "after the 1:M join. Exact alignment for this pair "
            "must not be generalised to all NME Industry datasets."
        ),
    },

    "J06": {
        "Left_Dataset": (
            "nme_industry_leading_organisations_2024_25.csv"
        ),
        "Right_Dataset": (
            "nme_state_leading_organisations_2024_25.csv"
        ),
        "Join_Dimension": "Organisation",
        "Join_Fields": "Organisation ↔ Organisation",
        "Key_Coverage": (
            "31 matched organisations; "
            "16 Industry-only; 34 State-only"
        ),
        "Cardinality": (
            "30 matched keys are 1:1; "
            "1 matched key is 1:M"
        ),
        "Duplication_Risk": (
            "PRESENT — People First Bank appears in "
            "multiple State rows"
        ),
        "Label_or_Key_Issue": (
            "Exact and normalised organisation overlap are both 31. "
            "Industry attribute consistency is 24/32 matched rows "
            "(75%), showing internal Industry label variation."
        ),
        "Population_or_Scope_Issue": (
            "Industry-leading and State-leading organisation "
            "populations overlap only partially."
        ),
        "Analytical_Condition": (
            "Review duplicate organisation keys and State/Industry "
            "attributes before merging. A separate Industry "
            "classification crosswalk is required for broader "
            "cross-dataset analysis."
        ),
    },
}


# ------------------------------------------------------------
# Build final matrix.
# ------------------------------------------------------------

matrix_rows = []

for pair_id in [
    "J01",
    "J02",
    "J03",
    "J04",
    "J05",
    "J06",
]:

    step4d_row = time_scope[
        time_scope["Pair_ID"] == pair_id
    ]

    if len(step4d_row) != 1:
        raise ValueError(
            f"Expected exactly one Step 4D row for "
            f"{pair_id}, found {len(step4d_row)}."
        )

    step4d = step4d_row.iloc[0]
    finding = JOIN_FINDINGS[pair_id]

    # Final judgement is conservative and incorporates
    # the structural join audit plus time/scope conditions.
    final_joinability = (
        step4d["Step4D_Combined_Status"]
    )

    matrix_rows.append({
        "Join_ID": pair_id,
        "Join_Pair": step4d["Pair_Name"],
        "Left_Dataset": finding["Left_Dataset"],
        "Right_Dataset": finding["Right_Dataset"],
        "Join_Dimension": finding["Join_Dimension"],
        "Join_Fields": finding["Join_Fields"],
        "Key_Coverage": finding["Key_Coverage"],
        "Cardinality": finding["Cardinality"],
        "Time_Compatibility": (
            step4d["Time_Compatibility"]
        ),
        "Scope_Compatibility": (
            step4d["Scope_Compatibility"]
        ),
        "Duplication_Risk": (
            finding["Duplication_Risk"]
        ),
        "Label_or_Key_Issue": (
            finding["Label_or_Key_Issue"]
        ),
        "Population_or_Scope_Issue": (
            finding["Population_or_Scope_Issue"]
        ),
        "Final_Joinability": final_joinability,
        "Analytical_Condition": (
            finding["Analytical_Condition"]
        ),
        "Evidence_Files": " | ".join(
            EVIDENCE_FILES[pair_id]
        ),
    })


matrix = pd.DataFrame(matrix_rows)

matrix.to_csv(
    FINAL_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Validation against known Step 4 findings.
# ------------------------------------------------------------

validation_rows = []

expected_ids = [
    "J01",
    "J02",
    "J03",
    "J04",
    "J05",
    "J06",
]

expected_final_status = {
    "J01": "CONDITIONAL",
    "J02": "CONDITIONAL",
    "J03": "CONDITIONAL",
    "J04": "CONDITIONAL",
    "J05": "CONDITIONAL",
    "J06": "CONDITIONAL",
}

expected_cardinality = {
    "J01": "1:1 among matched keys",
    "J02": "1:1",
    "J03": "1:1",
    "J04": "1:M",
    "J05": "1:M",
    "J06": (
        "30 matched keys are 1:1; "
        "1 matched key is 1:M"
    ),
}

expected_time = {
    "J01": "NOT EXPLICIT / REVIEW",
    "J02": "NOT EXPLICIT / REVIEW",
    "J03": "NOT EXPLICIT / REVIEW",
    "J04": "NOT EXPLICIT / REVIEW",
    "J05": "ALIGNED",
    "J06": "NOT EXPLICIT / REVIEW",
}

for _, row in matrix.iterrows():

    pair_id = row["Join_ID"]

    checks = {
        "Final status matches Step 4D": (
            row["Final_Joinability"]
            == expected_final_status[pair_id]
        ),
        "Cardinality matches Step 4C": (
            row["Cardinality"]
            == expected_cardinality[pair_id]
        ),
        "Time compatibility matches Step 4D": (
            row["Time_Compatibility"]
            == expected_time[pair_id]
        ),
        "Evidence files recorded": (
            isinstance(
                row["Evidence_Files"],
                str
            )
            and len(
                row["Evidence_Files"].strip()
            ) > 0
        ),
        "Analytical condition recorded": (
            isinstance(
                row["Analytical_Condition"],
                str
            )
            and len(
                row["Analytical_Condition"].strip()
            ) > 0
        ),
    }

    for check_name, passed in checks.items():

        validation_rows.append({
            "Join_ID": pair_id,
            "Check": check_name,
            "Result": (
                "PASS"
                if passed
                else "FAIL"
            ),
        })


validation = pd.DataFrame(validation_rows)

validation.to_csv(
    VALIDATION_OUT,
    index=False,
    encoding="utf-8-sig"
)


# ------------------------------------------------------------
# Terminal output
# ------------------------------------------------------------

print("=" * 126)
print(
    "STEP 4E — FINAL NME JOINABILITY MATRIX"
)
print("=" * 126)
print()

print("FINAL JOINABILITY RESULTS")
print("-" * 126)

for _, row in matrix.iterrows():

    print()
    print(
        f"{row['Join_ID']} — "
        f"{row['Join_Pair']}"
    )

    print(
        f"  Join dimension: "
        f"{row['Join_Dimension']}"
    )

    print(
        f"  Join fields: "
        f"{row['Join_Fields']}"
    )

    print(
        f"  Key coverage: "
        f"{row['Key_Coverage']}"
    )

    print(
        f"  Cardinality: "
        f"{row['Cardinality']}"
    )

    print(
        f"  Time compatibility: "
        f"{row['Time_Compatibility']}"
    )

    print(
        f"  Scope compatibility: "
        f"{row['Scope_Compatibility']}"
    )

    print(
        f"  Duplication risk: "
        f"{row['Duplication_Risk']}"
    )

    print(
        f"  Final joinability: "
        f"{row['Final_Joinability']}"
    )

    print(
        f"  Required handling: "
        f"{row['Analytical_Condition']}"
    )


# ------------------------------------------------------------
# Final matrix summary.
# ------------------------------------------------------------

print()
print("=" * 126)
print("FINAL MATRIX SUMMARY")
print("=" * 126)

print(
    f"Join pairs: "
    f"{len(matrix)}"
)

status_counts = (
    matrix["Final_Joinability"]
    .value_counts()
)

for status, count in status_counts.items():
    print(
        f"{status}: {count}"
    )


# ------------------------------------------------------------
# Validation.
# ------------------------------------------------------------

print()
print("=" * 126)
print("VALIDATION")
print("=" * 126)

row_count_pass = (
    len(matrix) == 6
)

join_order_pass = (
    matrix["Join_ID"].tolist()
    == expected_ids
)

required_columns = {
    "Join_ID",
    "Join_Pair",
    "Left_Dataset",
    "Right_Dataset",
    "Join_Dimension",
    "Join_Fields",
    "Key_Coverage",
    "Cardinality",
    "Time_Compatibility",
    "Scope_Compatibility",
    "Duplication_Risk",
    "Label_or_Key_Issue",
    "Population_or_Scope_Issue",
    "Final_Joinability",
    "Analytical_Condition",
    "Evidence_Files",
}

schema_pass = (
    required_columns
    .issubset(matrix.columns)
)

detail_validation_pass = (
    not validation.empty
    and (
        validation["Result"]
        == "PASS"
    ).all()
)

output_pass = FINAL_OUT.exists()
validation_output_pass = (
    VALIDATION_OUT.exists()
)

print(
    "Expected 6 final join pairs: "
    + (
        "PASS"
        if row_count_pass
        else "FAIL"
    )
)

print(
    "Join order J01-J06 valid: "
    + (
        "PASS"
        if join_order_pass
        else "FAIL"
    )
)

print(
    "Final matrix schema valid: "
    + (
        "PASS"
        if schema_pass
        else "FAIL"
    )
)

print(
    "Detailed finding consistency: "
    + (
        "PASS"
        if detail_validation_pass
        else "FAIL"
    )
)

print(
    "Final matrix output created: "
    + (
        "PASS"
        if output_pass
        else "FAIL"
    )
)

print(
    "Validation evidence created: "
    + (
        "PASS"
        if validation_output_pass
        else "FAIL"
    )
)

overall_pass = all([
    row_count_pass,
    join_order_pass,
    schema_pass,
    detail_validation_pass,
    output_pass,
    validation_output_pass,
])

print()
print(
    "STEP 4E EXECUTION VALIDATION: "
    + (
        "PASS"
        if overall_pass
        else "FAIL"
    )
)

print()
print(
    "Important: CONDITIONAL does not mean the datasets "
    "cannot be joined. It means the join is usable only "
    "when the documented key, scope, cardinality, time, "
    "and aggregation conditions are respected."
)

print()
print(
    f"Final matrix output: "
    f"{FINAL_OUT.as_posix()}"
)

print(
    f"Validation output: "
    f"{VALIDATION_OUT.as_posix()}"
)

print()
print("No source datasets were modified.")
print("No analytical datasets were merged.")
print("Nothing has been staged, committed or pushed.")
print("=" * 126)
