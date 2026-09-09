from pathlib import Path
import pandas as pd
import re

BASE = Path("persona3/NME")
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "feasibility"

OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIT_OUT = OUT_DIR / "03u_r20_partnership_intervention_feasibility_audit.csv"
EVIDENCE_OUT = OUT_DIR / "03u_r20_partnership_intervention_feasibility_evidence.csv"


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def normalise(text):
    return re.sub(
        r"[^a-z0-9]+",
        "_",
        str(text).lower()
    ).strip("_")


def find_columns(df, detector):
    return [
        col for col in df.columns
        if detector(normalise(col))
    ]


# ---------------------------------------------------------------------
# CME prioritisation-context dimensions
# ---------------------------------------------------------------------

def is_state_field(n):
    return n in {
        "state",
        "state_territory",
        "state_or_territory",
        "territory",
    }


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


def is_organisation_field(n):
    return n in {
        "organisation",
        "organization",
        "name",
        "organisation_name",
        "organization_name",
    }


def is_organisation_count_field(n):
    terms = [
        "total_organisations",
        "total_organizations",
        "organisation_count",
        "organization_count",
        "total_cme_count",
        "top100_count",
        "cme_count",
    ]

    return any(term in n for term in terms)


def is_employment_field(n):
    return (
        "employment" in n
        or n in {
            "employees",
            "employee_count",
            "workforce_count",
            "staff_count",
        }
    )


def is_membership_field(n):
    return (
        "membership" in n
        or n == "members"
        or n.endswith("_members")
    )


def is_turnover_revenue_field(n):
    return (
        "turnover" in n
        or "revenue" in n
    )


def is_assets_field(n):
    return (
        "asset" in n
        or "assets" in n
        or "aum" in n
    )


# ---------------------------------------------------------------------
# Direct partnership / intervention evidence
# ---------------------------------------------------------------------

def is_partnership_field(n):
    terms = [
        "partnership",
        "partnerships",
        "partner",
        "partners",
        "collaboration",
        "collaborations",
        "collaborative",
        "alliance",
        "alliances",
    ]

    return any(term in n for term in terms)


def is_training_provider_field(n):
    terms = [
        "training_provider",
        "training_providers",
        "education_provider",
        "education_providers",
        "vet_provider",
        "vet_providers",
        "tafe",
        "university_partner",
        "training_partner",
    ]

    return any(term in n for term in terms)


def is_capacity_readiness_field(n):
    terms = [
        "capacity",
        "readiness",
        "preparedness",
        "delivery_capacity",
        "implementation_capacity",
        "partner_capacity",
        "workforce_capacity",
        "available_capacity",
    ]

    return any(term in n for term in terms)


def is_cost_funding_field(n):
    terms = [
        "intervention_cost",
        "program_cost",
        "programme_cost",
        "training_cost",
        "implementation_cost",
        "funding_available",
        "available_funding",
        "funding_capacity",
        "budget_available",
        "budget_capacity",
    ]

    return any(term in n for term in terms)


def is_program_intervention_field(n):
    terms = [
        "workforce_program",
        "workforce_programme",
        "training_program",
        "training_programme",
        "intervention",
        "interventions",
        "workforce_initiative",
        "workforce_initiatives",
        "recruitment_program",
        "retention_program",
        "skills_program",
    ]

    return any(term in n for term in terms)


def is_feasibility_field(n):
    terms = [
        "feasibility",
        "feasible",
        "viability",
        "viable",
        "implementation_feasibility",
        "partnership_feasibility",
        "intervention_feasibility",
    ]

    return any(term in n for term in terms)


def is_period_field(n):
    return (
        n in {
            "year",
            "period",
            "financial_year",
            "fy",
            "reporting_period",
        }
        or "period" in n
    )


# ---------------------------------------------------------------------
# Inspect all structured NME CSV datasets
# ---------------------------------------------------------------------

audit_rows = []
evidence_rows = []

csv_files = sorted(DATA_DIR.rglob("*.csv"))

print("=" * 116)
print("R20 — PARTNERSHIP / INTERVENTION FEASIBILITY INSPECTION")
print("=" * 116)

for path in csv_files:

    try:
        df = pd.read_csv(path)

    except Exception as exc:
        print(f"\nFAILED TO READ: {path}")
        print(f"ERROR: {exc}")
        continue

    state_cols = find_columns(df, is_state_field)
    industry_cols = find_columns(df, is_industry_field)
    organisation_cols = find_columns(df, is_organisation_field)
    organisation_count_cols = find_columns(
        df,
        is_organisation_count_field,
    )
    employment_cols = find_columns(df, is_employment_field)
    membership_cols = find_columns(df, is_membership_field)
    turnover_cols = find_columns(df, is_turnover_revenue_field)
    assets_cols = find_columns(df, is_assets_field)

    partnership_cols = find_columns(df, is_partnership_field)
    provider_cols = find_columns(df, is_training_provider_field)
    capacity_cols = find_columns(df, is_capacity_readiness_field)
    cost_cols = find_columns(df, is_cost_funding_field)
    program_cols = find_columns(df, is_program_intervention_field)
    feasibility_cols = find_columns(df, is_feasibility_field)

    period_cols = find_columns(df, is_period_field)

    context_cols = list(dict.fromkeys(
        state_cols
        + industry_cols
        + organisation_cols
        + organisation_count_cols
        + employment_cols
        + membership_cols
        + turnover_cols
        + assets_cols
    ))

    direct_intervention_cols = list(dict.fromkeys(
        partnership_cols
        + provider_cols
        + capacity_cols
        + cost_cols
        + program_cols
        + feasibility_cols
    ))

    has_state = len(state_cols) > 0
    has_industry = len(industry_cols) > 0
    has_organisation = len(organisation_cols) > 0
    has_org_count = len(organisation_count_cols) > 0
    has_employment = len(employment_cols) > 0
    has_membership = len(membership_cols) > 0
    has_turnover = len(turnover_cols) > 0
    has_assets = len(assets_cols) > 0

    has_context = len(context_cols) > 0
    has_direct_intervention = len(direct_intervention_cols) > 0

    # Useful combinations for prioritising where partnerships could matter.
    has_state_scale = (
        has_state
        and (
            has_org_count
            or has_employment
            or has_membership
            or has_turnover
            or has_assets
        )
    )

    has_industry_scale = (
        has_industry
        and (
            has_org_count
            or has_employment
            or has_membership
            or has_turnover
            or has_assets
        )
    )

    has_org_scale = (
        has_organisation
        and (
            has_membership
            or has_turnover
            or has_assets
        )
    )

    audit_rows.append({
        "Dataset": path.name,
        "Relative_Path": path.relative_to(BASE).as_posix(),
        "Rows": len(df),
        "Columns": len(df.columns),

        "State_Field_Count": len(state_cols),
        "State_Fields": " | ".join(state_cols),

        "Industry_Field_Count": len(industry_cols),
        "Industry_Fields": " | ".join(industry_cols),

        "Organisation_Field_Count": len(organisation_cols),
        "Organisation_Fields": " | ".join(organisation_cols),

        "Organisation_Count_Field_Count":
            len(organisation_count_cols),
        "Organisation_Count_Fields":
            " | ".join(organisation_count_cols),

        "Employment_Field_Count": len(employment_cols),
        "Employment_Fields": " | ".join(employment_cols),

        "Membership_Field_Count": len(membership_cols),
        "Membership_Fields": " | ".join(membership_cols),

        "Turnover_Revenue_Field_Count": len(turnover_cols),
        "Turnover_Revenue_Fields": " | ".join(turnover_cols),

        "Assets_Field_Count": len(assets_cols),
        "Assets_Fields": " | ".join(assets_cols),

        "Partnership_Field_Count": len(partnership_cols),
        "Partnership_Fields": " | ".join(partnership_cols),

        "Training_Provider_Field_Count": len(provider_cols),
        "Training_Provider_Fields": " | ".join(provider_cols),

        "Capacity_Readiness_Field_Count": len(capacity_cols),
        "Capacity_Readiness_Fields": " | ".join(capacity_cols),

        "Cost_Funding_Field_Count": len(cost_cols),
        "Cost_Funding_Fields": " | ".join(cost_cols),

        "Program_Intervention_Field_Count": len(program_cols),
        "Program_Intervention_Fields": " | ".join(program_cols),

        "Feasibility_Field_Count": len(feasibility_cols),
        "Feasibility_Fields": " | ".join(feasibility_cols),

        "Direct_Intervention_Field_Count":
            len(direct_intervention_cols),
        "Direct_Intervention_Fields":
            " | ".join(direct_intervention_cols),

        "Has_CME_Prioritisation_Context": has_context,
        "Has_Direct_Intervention_Evidence": has_direct_intervention,
        "Has_State_Scale_Context": has_state_scale,
        "Has_Industry_Scale_Context": has_industry_scale,
        "Has_Organisation_Scale_Context": has_org_scale,
        "Has_Period": len(period_cols) > 0,
    })

    # Print datasets useful for either prioritisation context
    # or direct intervention feasibility.
    if has_context or has_direct_intervention:

        print("\n" + "-" * 116)
        print(f"FILE: {path.as_posix()}")

        print(
            "  STATE: "
            + (
                " | ".join(state_cols)
                if state_cols
                else "(none)"
            )
        )

        print(
            "  INDUSTRY: "
            + (
                " | ".join(industry_cols)
                if industry_cols
                else "(none)"
            )
        )

        print(
            "  ORGANISATION: "
            + (
                " | ".join(organisation_cols)
                if organisation_cols
                else "(none)"
            )
        )

        print(
            "  SCALE / COVERAGE FIELDS: "
            + (
                " | ".join(
                    list(dict.fromkeys(
                        organisation_count_cols
                        + employment_cols
                        + membership_cols
                        + turnover_cols
                        + assets_cols
                    ))
                )
                if (
                    organisation_count_cols
                    or employment_cols
                    or membership_cols
                    or turnover_cols
                    or assets_cols
                )
                else "(none)"
            )
        )

        print(
            "  DIRECT PARTNERSHIP / INTERVENTION FIELDS: "
            + (
                " | ".join(direct_intervention_cols)
                if direct_intervention_cols
                else "(none)"
            )
        )

        print(
            "  STATE × SCALE CONTEXT: "
            + ("YES" if has_state_scale else "NO")
        )

        print(
            "  INDUSTRY × SCALE CONTEXT: "
            + ("YES" if has_industry_scale else "NO")
        )

        print(
            "  DIRECT INTERVENTION FEASIBILITY: "
            + (
                "YES"
                if has_direct_intervention
                else "NO"
            )
        )

    evidence_groups = [
        ("State context", state_cols),
        ("Industry context", industry_cols),
        ("Organisation context", organisation_cols),
        ("Organisation count / scale", organisation_count_cols),
        ("Employment scale", employment_cols),
        ("Membership scale", membership_cols),
        ("Turnover / revenue scale", turnover_cols),
        ("Asset scale", assets_cols),

        ("Partnership evidence", partnership_cols),
        ("Training-provider evidence", provider_cols),
        ("Capacity/readiness evidence", capacity_cols),
        ("Cost/funding feasibility evidence", cost_cols),
        ("Program/intervention evidence", program_cols),
        ("Direct feasibility evidence", feasibility_cols),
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
                    " | ".join(unique_values[:15]),
                "Has_State_Scale_Context":
                    has_state_scale,
                "Has_Industry_Scale_Context":
                    has_industry_scale,
                "Has_Organisation_Scale_Context":
                    has_org_scale,
                "Has_Direct_Intervention_Evidence":
                    has_direct_intervention,
            })


# ---------------------------------------------------------------------
# Save outputs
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
    "Has_State_Scale_Context",
    "Has_Industry_Scale_Context",
    "Has_Organisation_Scale_Context",
    "Has_Direct_Intervention_Evidence",
]

evidence_df = pd.DataFrame(
    evidence_rows,
    columns=evidence_columns,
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
# Summary
# ---------------------------------------------------------------------

datasets_with_context = int(
    audit_df["Has_CME_Prioritisation_Context"].sum()
)

datasets_with_state_scale = int(
    audit_df["Has_State_Scale_Context"].sum()
)

datasets_with_industry_scale = int(
    audit_df["Has_Industry_Scale_Context"].sum()
)

datasets_with_org_scale = int(
    audit_df["Has_Organisation_Scale_Context"].sum()
)

datasets_with_direct_intervention = int(
    audit_df["Has_Direct_Intervention_Evidence"].sum()
)

partnership_fields_total = int(
    audit_df["Partnership_Field_Count"].sum()
)

provider_fields_total = int(
    audit_df["Training_Provider_Field_Count"].sum()
)

capacity_fields_total = int(
    audit_df["Capacity_Readiness_Field_Count"].sum()
)

cost_fields_total = int(
    audit_df["Cost_Funding_Field_Count"].sum()
)

program_fields_total = int(
    audit_df["Program_Intervention_Field_Count"].sum()
)

feasibility_fields_total = int(
    audit_df["Feasibility_Field_Count"].sum()
)

direct_fields_total = int(
    audit_df["Direct_Intervention_Field_Count"].sum()
)


# ---------------------------------------------------------------------
# Interpretive support checks
# ---------------------------------------------------------------------

prioritisation_context_exists = (
    datasets_with_state_scale > 0
    or datasets_with_industry_scale > 0
    or datasets_with_org_scale > 0
)

direct_feasibility_exists = (
    datasets_with_direct_intervention > 0
)


# ---------------------------------------------------------------------
# Terminal summary
# ---------------------------------------------------------------------

print("\n" + "=" * 116)
print("R20 PARTNERSHIP / INTERVENTION FEASIBILITY SEARCH SUMMARY")
print("=" * 116)

print(
    f"Structured CSV datasets searched: "
    f"{len(audit_df)}"
)

print(
    f"Datasets with CME prioritisation context: "
    f"{datasets_with_context}"
)

print(
    f"Datasets with State × scale context: "
    f"{datasets_with_state_scale}"
)

print(
    f"Datasets with Industry × scale context: "
    f"{datasets_with_industry_scale}"
)

print(
    f"Datasets with Organisation × scale context: "
    f"{datasets_with_org_scale}"
)

print()
print("DIRECT PARTNERSHIP / INTERVENTION EVIDENCE")
print(
    f"Partnership-related fields: "
    f"{partnership_fields_total}"
)

print(
    f"Training-provider fields: "
    f"{provider_fields_total}"
)

print(
    f"Capacity/readiness fields: "
    f"{capacity_fields_total}"
)

print(
    f"Cost/funding feasibility fields: "
    f"{cost_fields_total}"
)

print(
    f"Program/intervention fields: "
    f"{program_fields_total}"
)

print(
    f"Explicit feasibility fields: "
    f"{feasibility_fields_total}"
)

print(
    f"Total direct intervention-feasibility fields: "
    f"{direct_fields_total}"
)

print(
    f"Datasets with direct intervention-feasibility evidence: "
    f"{datasets_with_direct_intervention}"
)


print("\n" + "=" * 116)
print("R20 SUPPORT CHECK")
print("=" * 116)

print(
    "CME scale/coverage context for prioritisation exists: "
    + (
        "YES"
        if prioritisation_context_exists
        else "NO"
    )
)

print(
    "Direct partnership/intervention feasibility evidence exists: "
    + (
        "YES"
        if direct_feasibility_exists
        else "NO"
    )
)

print(
    "State-level prioritisation context exists: "
    + (
        "YES"
        if datasets_with_state_scale > 0
        else "NO"
    )
)

print(
    "Industry-level prioritisation context exists: "
    + (
        "YES"
        if datasets_with_industry_scale > 0
        else "NO"
    )
)

print(
    "Organisation-level prioritisation context exists: "
    + (
        "YES"
        if datasets_with_org_scale > 0
        else "NO"
    )
)


print("\n" + "=" * 116)
print("R20 INSPECTION COMPLETE")
print("=" * 116)

print()
print("Full search audit saved to:")
print(AUDIT_OUT)

print()
print("Candidate evidence saved to:")
print(EVIDENCE_OUT)

print()
print("IMPORTANT:")
print("- CME scale and geographic/industry coverage can support WHERE a partnership may have greater reach or impact.")
print("- Scale/coverage context does not by itself prove that a partnership or intervention is feasible.")
print("- Direct feasibility would require evidence such as partner availability, training-provider availability, delivery capacity, readiness, cost/funding or implementation constraints.")
print("- Financial turnover/assets can indicate organisational scale but are not direct measures of intervention feasibility.")
print("- Employment and membership can indicate workforce or member reach but are not direct measures of partnership readiness.")
print("- R20 may be PARTIAL if strong prioritisation context exists but direct feasibility evidence is absent.")
print("- No existing structured NME source dataset has been modified.")
print("- No final R20 feasibility judgement has been assigned automatically.")
print("- Send this output back for manual review and R20 classification.")
