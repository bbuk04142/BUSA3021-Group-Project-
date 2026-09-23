from pathlib import Path
import pandas as pd

print("=" * 104)
print("WCM PHASE 5 - STEP 05")
print("CONSISTENT OVERALL FEASIBILITY CLASSIFICATION")
print("=" * 104)

# ---------------------------------------------------------------------
# 1. Define classification rules
# ---------------------------------------------------------------------

print("\n[1] OVERALL CLASSIFICATION RULES")

rules = {
    "AVAILABLE": (
        "WCM directly supports the core requirements needed to perform "
        "the question's intended analysis."
    ),
    "PARTIAL": (
        "WCM cannot perform the full analysis, but directly supports at "
        "least one core analytical requirement needed to construct the "
        "question's result."
    ),
    "MISSING": (
        "WCM does not directly support the core analytical requirements "
        "needed to construct the question's result. Context-only fields "
        "do not raise the overall classification to PARTIAL."
    ),
    "NOT COMPARABLE": (
        "A related measure exists, but its population, scope, unit or "
        "meaning prevents it from being used as the required measure."
    ),
    "DEFINITION MISMATCH": (
        "A similar field exists, but its definition does not match the "
        "concept required by the question."
    ),
}

for classification, definition in rules.items():
    print(f"\n{classification}")
    print(f"  {definition}")

# ---------------------------------------------------------------------
# 2. Define question-level core requirements
# ---------------------------------------------------------------------

print("\n[2] CORE REQUIREMENTS BY PERSONA 3 QUESTION")

questions = {
    "Q1": {
        "question": (
            "Which Australian CME sectors and states face the greatest "
            "combined workforce pressure, considering occupation shortages, "
            "projected employment growth and the number and economic "
            "significance of CMEs operating in each sector?"
        ),
        "requirements": [
            ("Australian CME sector", "PARTIAL", True),
            ("Australian state/territory", "MISSING", True),
            ("Occupation shortages", "MISSING", True),
            ("Projected employment growth", "MISSING", True),
            ("Number of CMEs operating in each sector", "NOT COMPARABLE", True),
            ("Economic significance of CMEs", "PARTIAL", True),
        ],
    },

    "Q2": {
        "question": (
            "Which occupations create the most widespread workforce risk "
            "across multiple CME sectors, and are these shortages primarily "
            "associated with training, suitability or employee-retention gaps?"
        ),
        "requirements": [
            ("Occupation identity", "MISSING", True),
            ("CME sector / economic activity", "PARTIAL", False),
            ("Occupation shortage / workforce risk", "MISSING", True),
            ("Cross-sector occurrence of occupation risk", "MISSING", True),
            ("Training gap", "MISSING", True),
            ("Suitability gap", "MISSING", True),
            ("Employee-retention gap", "MISSING", True),
        ],
    },

    "Q3": {
        "question": (
            "Where should BCCM prioritise cross-CME workforce initiatives, "
            "based on shortage severity, geographic overlap, projected demand "
            "and the number of potentially affected organisations?"
        ),
        "requirements": [
            ("Shortage severity", "MISSING", True),
            ("Geographic overlap", "PARTIAL", True),
            ("Projected workforce demand", "MISSING", True),
            ("Number of potentially affected organisations", "NOT COMPARABLE", True),
            ("Cross-CME sector context", "PARTIAL", False),
        ],
    },
}

for qid, info in questions.items():

    print(f"\n{qid}")
    print(info["question"])

    for requirement, classification, core in info["requirements"]:
        role = "CORE" if core else "CONTEXT"
        print(
            f"  {role:<7} | "
            f"{classification:<15} | "
            f"{requirement}"
        )

# ---------------------------------------------------------------------
# 3. Apply the same overall rule to all questions
# ---------------------------------------------------------------------

print("\n[3] APPLY CONSISTENT OVERALL RULE")

def overall_classification(requirements):

    core = [
        (name, classification)
        for name, classification, is_core in requirements
        if is_core
    ]

    classifications = [
        classification
        for _, classification in core
    ]

    if core and all(
        classification == "AVAILABLE"
        for classification in classifications
    ):
        return "AVAILABLE"

    if any(
        classification in {"AVAILABLE", "PARTIAL"}
        for classification in classifications
    ):
        return "PARTIAL"

    return "MISSING"


results = []

for qid, info in questions.items():

    overall = overall_classification(
        info["requirements"]
    )

    core_requirements = [
        item
        for item in info["requirements"]
        if item[2]
    ]

    directly_supported_core = [
        item
        for item in core_requirements
        if item[1] in {"AVAILABLE", "PARTIAL"}
    ]

    print(f"\n{qid}")
    print(f"  Core requirements: {len(core_requirements)}")
    print(
        "  Core requirements with direct WCM support: "
        f"{len(directly_supported_core)}"
    )
    print(f"  Overall classification: {overall}")

    results.append(
        {
            "question": qid,
            "core_requirements": len(core_requirements),
            "core_with_direct_wcm_support": len(directly_supported_core),
            "overall_wcm_feasibility": overall,
        }
    )

# ---------------------------------------------------------------------
# 4. Show final question-level results
# ---------------------------------------------------------------------

print("\n[4] QUESTION-LEVEL WCM FEASIBILITY")

result_df = pd.DataFrame(results)

print(result_df.to_string(index=False))

# ---------------------------------------------------------------------
# 5. Explain question-level interpretation
# ---------------------------------------------------------------------

print("\n[5] INTERPRETATION")

print(
    "\nQ1: PARTIAL\n"
    "WCM directly contributes some core CME-side evidence, especially "
    "economic activity and limited economic-significance evidence. "
    "However, state geography, occupation shortages and projected "
    "employment growth are absent, while Top 300 organisation counts "
    "are not comparable with Australian CME population counts."
)

print(
    "\nQ2: MISSING\n"
    "WCM contains broad sector context, but sector context alone is not "
    "a core workforce-risk measure for Q2. WCM lacks occupation identity, "
    "occupation shortages, cross-sector occupation-risk linkage and all "
    "three requested shortage-driver categories. Therefore its Q2 role "
    "is contextual rather than direct analytical support."
)

print(
    "\nQ3: PARTIAL\n"
    "WCM provides country-level geography that partially supports the "
    "geographic requirement, plus contextual organisation/sector evidence. "
    "However, it lacks Australian subnational geography, shortage severity "
    "and projected demand, and its organisation coverage cannot represent "
    "the number of potentially affected Australian CMEs."
)

# ---------------------------------------------------------------------
# 6. Important scope statement
# ---------------------------------------------------------------------

print("\n[6] SCOPE STATEMENT")

print(
    "These classifications measure WCM's contribution to each Persona 3 "
    "question. They are NOT final feasibility classifications for the "
    "entire Persona 3 project. NME and external workforce datasets may "
    "supply requirements that WCM cannot provide."
)

print(
    "\nQ3 check: economic significance is not included as a Q3 requirement."
)

print("\n" + "=" * 104)
print("STEP 05 CONSISTENT OVERALL CLASSIFICATION COMPLETE")
print("=" * 104)

print("\nRead-only methodology step:")
print("- No raw dataset was modified.")
print("- No cleaned dataset was modified.")
print("- No external data was inserted.")
print("- The same overall classification rule was applied to Q1, Q2 and Q3.")
