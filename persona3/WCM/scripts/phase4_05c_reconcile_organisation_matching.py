from pathlib import Path
from collections import defaultdict
from difflib import SequenceMatcher
import csv
import re
import unicodedata


# ============================================================
# WCM PHASE 4 - STEP 05C
# Reconcile Organisation Matching
#
# Purpose:
#   1. Apply ONLY source-supported aliases confirmed in Step 05B.
#   2. Recalculate Turnover <-> GDP overlap.
#   3. Check for collisions.
#   4. Investigate the remaining difference between the current
#      overlap and the Phase 3 source-supported overlap of 261.
#
# IMPORTANT:
#   Similarity scoring below is DISCOVERY ONLY.
#   It does NOT create matches or aliases automatically.
#
#   Raw CSV files are read only.
#   No cleaned dataset is created.
# ============================================================


TURNOVER_CSV = Path(
    "persona3/WCM/extracted_data/"
    "wcm_top300_turnover_raw.csv"
)

GDP_CSV = Path(
    "persona3/WCM/extracted_data/"
    "wcm_top300_turnover_gdp_per_capita_raw.csv"
)


def load_csv(path):

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


# ============================================================
# BASIC MATCH KEY
# ============================================================

def basic_match_key(name):

    text = unicodedata.normalize(
        "NFKC",
        name
    )

    text = text.casefold()

    text = (
        text
        .replace("’", "'")
        .replace("‘", "'")
        .replace("–", "-")
        .replace("—", "-")
    )

    # Remove spacing around slash and hyphen.
    text = re.sub(
        r"\s*/\s*",
        "/",
        text
    )

    text = re.sub(
        r"\s*-\s*",
        "-",
        text
    )

    # Collapse whitespace.
    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    return text


# ============================================================
# SOURCE-VALIDATED ALIASES
#
# These exact relationships were supported by Step 05B.
# No guessed aliases are included.
# ============================================================

SOURCE_VALIDATED_ALIAS_GROUPS = {

    "gesco": [
        "Gesco",
        "GESCO SOCIETA' COOPERATIVA AGRICOLA IN BREVE GESCO S.C.A.",
    ],

    "sacmi": [
        "SACMI",
        "SACMI COOPERATIVA MECCANICI IMOLA SOCIETA' COOPERATIVA IN BREVE SACMI IMOLA S.C.",
    ],

    "kokumin_kyosai": [
        "Kokumin Kyosai Co-op - Zenrosai",
        "Kokumin Kyosai Co-op (Zenrosai)",
    ],
}


def build_alias_lookup():

    lookup = {}

    for canonical_key, aliases in (
        SOURCE_VALIDATED_ALIAS_GROUPS.items()
    ):

        for alias in aliases:

            basic_key = basic_match_key(
                alias
            )

            if (
                basic_key in lookup
                and lookup[basic_key]
                != canonical_key
            ):

                raise ValueError(
                    "Alias definition collision: "
                    f"{alias}"
                )

            lookup[
                basic_key
            ] = canonical_key

    return lookup


ALIAS_LOOKUP = build_alias_lookup()


def controlled_match_key(name):

    basic_key = basic_match_key(
        name
    )

    if basic_key in ALIAS_LOOKUP:

        return (
            "alias::"
            + ALIAS_LOOKUP[
                basic_key
            ]
        )

    return (
        "basic::"
        + basic_key
    )


turnover = load_csv(
    TURNOVER_CSV
)

gdp = load_csv(
    GDP_CSV
)


print("=" * 120)
print(
    "WCM PHASE 4 - STEP 05C - "
    "RECONCILE ORGANISATION MATCHING"
)
print("=" * 120)

print(
    f"\nTurnover rows: {len(turnover)}"
)

print(
    f"GDP rows:      {len(gdp)}"
)


# ============================================================
# PART A - REBUILD BASIC OVERLAP
# ============================================================

print("\n" + "=" * 120)
print("PART A - BASIC MATCHING BASELINE")
print("=" * 120)


turnover_basic = defaultdict(list)
gdp_basic = defaultdict(list)


for row in turnover:

    turnover_basic[
        basic_match_key(
            row["organisation"]
        )
    ].append(row)


for row in gdp:

    gdp_basic[
        basic_match_key(
            row["organisation"]
        )
    ].append(row)


basic_overlap = (
    set(turnover_basic)
    & set(gdp_basic)
)


print(
    f"\nBasic formatting overlap: "
    f"{len(basic_overlap)}"
)


# ============================================================
# PART B - VERIFY ALIAS MEMBERS EXIST
# ============================================================

print("\n" + "=" * 120)
print("PART B - VERIFY SOURCE-VALIDATED ALIAS MEMBERS")
print("=" * 120)


for alias_group, aliases in (
    SOURCE_VALIDATED_ALIAS_GROUPS.items()
):

    print(
        f"\nALIAS GROUP: {alias_group}"
    )

    for alias in aliases:

        alias_key = basic_match_key(
            alias
        )

        turnover_hits = (
            turnover_basic.get(
                alias_key,
                []
            )
        )

        gdp_hits = (
            gdp_basic.get(
                alias_key,
                []
            )
        )

        print(
            f"\n  {alias}"
        )

        print(
            f"    Turnover hits: "
            f"{len(turnover_hits)}"
        )

        for row in turnover_hits:

            print(
                f"      rank={row['rank_2023']} | "
                f"{row['organisation']} | "
                f"{row['country']} | "
                f"{row['economic_activity']} | "
                f"{row['type']}"
            )

        print(
            f"    GDP hits: "
            f"{len(gdp_hits)}"
        )

        for row in gdp_hits:

            print(
                f"      rank={row['rank_2023']} | "
                f"{row['organisation']} | "
                f"{row['country']} | "
                f"{row['economic_activity']} | "
                f"{row['type']}"
            )


# ============================================================
# PART C - APPLY CONTROLLED ALIASES
# ============================================================

print("\n" + "=" * 120)
print("PART C - CONTROLLED ALIAS OVERLAP")
print("=" * 120)


turnover_controlled = defaultdict(list)
gdp_controlled = defaultdict(list)


for row in turnover:

    key = controlled_match_key(
        row["organisation"]
    )

    turnover_controlled[
        key
    ].append(row)


for row in gdp:

    key = controlled_match_key(
        row["organisation"]
    )

    gdp_controlled[
        key
    ].append(row)


controlled_overlap = (
    set(turnover_controlled)
    & set(gdp_controlled)
)


additional_alias_matches = (
    len(controlled_overlap)
    - len(basic_overlap)
)


print(
    f"\nBasic overlap:                 "
    f"{len(basic_overlap)}"
)

print(
    f"Controlled overlap:            "
    f"{len(controlled_overlap)}"
)

print(
    f"Additional alias matches:      "
    f"{additional_alias_matches}"
)


# ============================================================
# PART D - SHOW THE ALIAS-RECOVERED MATCHES
# ============================================================

print("\n" + "=" * 120)
print("PART D - ALIAS-RECOVERED MATCHES")
print("=" * 120)


alias_overlap_keys = sorted(
    key
    for key in controlled_overlap
    if key.startswith(
        "alias::"
    )
)


print(
    f"\nAlias-supported overlap keys: "
    f"{len(alias_overlap_keys)}"
)


for key in alias_overlap_keys:

    print(
        f"\n{key}"
    )

    print(
        "  TURNOVER:"
    )

    for row in turnover_controlled[
        key
    ]:

        print(
            f"    rank={row['rank_2023']} | "
            f"{row['organisation']} | "
            f"{row['country']} | "
            f"{row['economic_activity']} | "
            f"{row['type']}"
        )

    print(
        "  GDP:"
    )

    for row in gdp_controlled[
        key
    ]:

        print(
            f"    rank={row['rank_2023']} | "
            f"{row['organisation']} | "
            f"{row['country']} | "
            f"{row['economic_activity']} | "
            f"{row['type']}"
        )


# ============================================================
# PART E - COLLISION CHECK
# ============================================================

print("\n" + "=" * 120)
print("PART E - CONTROLLED KEY COLLISION CHECK")
print("=" * 120)


turnover_collisions = {
    key: rows
    for key, rows
    in turnover_controlled.items()
    if len(rows) > 1
}

gdp_collisions = {
    key: rows
    for key, rows
    in gdp_controlled.items()
    if len(rows) > 1
}


print(
    f"\nTurnover collisions: "
    f"{len(turnover_collisions)}"
)

print(
    f"GDP collisions:      "
    f"{len(gdp_collisions)}"
)


if turnover_collisions:

    print(
        "\nTURNOVER COLLISIONS:"
    )

    for key, rows in (
        turnover_collisions.items()
    ):

        print(
            f"\n{key}"
        )

        for row in rows:

            print(
                f"  rank={row['rank_2023']} | "
                f"{row['organisation']}"
            )


if gdp_collisions:

    print(
        "\nGDP COLLISIONS:"
    )

    for key, rows in (
        gdp_collisions.items()
    ):

        print(
            f"\n{key}"
        )

        for row in rows:

            print(
                f"  rank={row['rank_2023']} | "
                f"{row['organisation']}"
            )


# ============================================================
# PART F - REMAINING UNMATCHED SETS
# ============================================================

print("\n" + "=" * 120)
print("PART F - REMAINING UNMATCHED SETS")
print("=" * 120)


turnover_only_keys = (
    set(turnover_controlled)
    - set(gdp_controlled)
)

gdp_only_keys = (
    set(gdp_controlled)
    - set(turnover_controlled)
)


turnover_only_rows = [
    row
    for key in turnover_only_keys
    for row in turnover_controlled[
        key
    ]
]

gdp_only_rows = [
    row
    for key in gdp_only_keys
    for row in gdp_controlled[
        key
    ]
]


print(
    f"\nTurnover-only organisations: "
    f"{len(turnover_only_rows)}"
)

print(
    f"GDP-only organisations:      "
    f"{len(gdp_only_rows)}"
)


# ============================================================
# PART G - DISCOVERY-ONLY CANDIDATE SEARCH
#
# Similarity is used ONLY to identify rows worth inspecting.
# It does NOT establish that two organisations are the same.
#
# To reduce false positives, candidates must share:
#   - country
#   - type
#
# Economic activity is displayed but not required because
# Phase 3 already identified some source-level activity
# differences between the two rankings.
# ============================================================

print("\n" + "=" * 120)
print("PART G - DISCOVERY-ONLY CANDIDATES")
print("=" * 120)


candidate_pairs = []


for t_row in turnover_only_rows:

    t_name = basic_match_key(
        t_row["organisation"]
    )

    t_country = (
        t_row["country"]
        .strip()
        .casefold()
    )

    t_type = (
        t_row["type"]
        .strip()
        .casefold()
    )

    for g_row in gdp_only_rows:

        g_country = (
            g_row["country"]
            .strip()
            .casefold()
        )

        g_type = (
            g_row["type"]
            .strip()
            .casefold()
        )

        if t_country != g_country:
            continue

        if t_type != g_type:
            continue

        g_name = basic_match_key(
            g_row["organisation"]
        )

        similarity = (
            SequenceMatcher(
                None,
                t_name,
                g_name
            ).ratio()
        )

        candidate_pairs.append(
            (
                similarity,
                t_row,
                g_row,
            )
        )


candidate_pairs.sort(
    key=lambda item: item[0],
    reverse=True
)


print(
    f"\nCandidate pairs sharing "
    f"country + type: "
    f"{len(candidate_pairs)}"
)

print(
    "\nTop 20 candidates by name similarity:"
)


for (
    similarity,
    t_row,
    g_row,
) in candidate_pairs[:20]:

    print(
        "\n"
        f"SIMILARITY={similarity:.3f}"
    )

    print(
        f"  TURNOVER | "
        f"rank={t_row['rank_2023']} | "
        f"{t_row['organisation']} | "
        f"{t_row['country']} | "
        f"{t_row['economic_activity']} | "
        f"{t_row['type']}"
    )

    print(
        f"  GDP      | "
        f"rank={g_row['rank_2023']} | "
        f"{g_row['organisation']} | "
        f"{g_row['country']} | "
        f"{g_row['economic_activity']} | "
        f"{g_row['type']}"
    )


# ============================================================
# PART H - STRONG DISCOVERY CANDIDATES
#
# Threshold is for investigation only.
# No automatic match is created.
# ============================================================

print("\n" + "=" * 120)
print("PART H - STRONG DISCOVERY CANDIDATES")
print("=" * 120)


strong_candidates = [
    item
    for item in candidate_pairs
    if item[0] >= 0.60
]


print(
    f"\nSimilarity >= 0.60 "
    f"with same country + type: "
    f"{len(strong_candidates)}"
)


for (
    similarity,
    t_row,
    g_row,
) in strong_candidates:

    print(
        "\n"
        f"SIMILARITY={similarity:.3f}"
    )

    print(
        f"  T: {t_row['organisation']}"
    )

    print(
        f"     rank={t_row['rank_2023']} | "
        f"country={t_row['country']} | "
        f"activity={t_row['economic_activity']} | "
        f"type={t_row['type']} | "
        f"page={t_row['source_pdf_page']}"
    )

    print(
        f"  G: {g_row['organisation']}"
    )

    print(
        f"     rank={g_row['rank_2023']} | "
        f"country={g_row['country']} | "
        f"activity={g_row['economic_activity']} | "
        f"type={g_row['type']} | "
        f"page={g_row['source_pdf_page']}"
    )


# ============================================================
# PART I - RECONCILIATION STATUS
# ============================================================

print("\n" + "=" * 120)
print("PART I - RECONCILIATION STATUS")
print("=" * 120)


PHASE3_RECORDED_EFFECTIVE_OVERLAP = 261


difference = (
    PHASE3_RECORDED_EFFECTIVE_OVERLAP
    - len(controlled_overlap)
)


collision_count = (
    len(turnover_collisions)
    + len(gdp_collisions)
)


print(
    f"\nPhase 3 recorded effective overlap: "
    f"{PHASE3_RECORDED_EFFECTIVE_OVERLAP}"
)

print(
    f"Current controlled overlap:         "
    f"{len(controlled_overlap)}"
)

print(
    f"Difference still to reconcile:      "
    f"{difference}"
)

print(
    f"Controlled-key collisions:          "
    f"{collision_count}"
)


if (
    difference == 0
    and collision_count == 0
):

    print(
        "\nORGANISATION MATCH RECONCILIATION: "
        "COMPLETE"
    )

elif (
    difference > 0
    and collision_count == 0
):

    print(
        "\nORGANISATION MATCH RECONCILIATION: "
        "SOURCE REVIEW STILL REQUIRED"
    )

    print(
        "Candidate similarity output is for "
        "investigation only."
    )

else:

    print(
        "\nORGANISATION MATCH RECONCILIATION: "
        "UNEXPECTED RESULT"
    )

    print(
        "Do not finalise matching rules."
    )


# ============================================================
# SUMMARY
# ============================================================

print("\n" + "=" * 120)
print("PHASE 4 - STEP 05C SUMMARY")
print("=" * 120)


print(
    f"BASIC_OVERLAP:               "
    f"{len(basic_overlap)}"
)

print(
    f"CONTROLLED_OVERLAP:          "
    f"{len(controlled_overlap)}"
)

print(
    f"ADDITIONAL_ALIAS_MATCHES:    "
    f"{additional_alias_matches}"
)

print(
    f"CONTROLLED_KEY_COLLISIONS:   "
    f"{collision_count}"
)

print(
    f"PHASE3_RECORDED_OVERLAP:     "
    f"{PHASE3_RECORDED_EFFECTIVE_OVERLAP}"
)

print(
    f"DIFFERENCE_TO_RECONCILE:     "
    f"{difference}"
)

print(
    f"STRONG_DISCOVERY_CANDIDATES: "
    f"{len(strong_candidates)}"
)


print(
    "\nNo fuzzy match was automatically accepted."
)

print(
    "No new alias was automatically created."
)

print(
    "No raw organisation name was modified."
)

print(
    "No cleaned dataset was created."
)

print(
    "STEP 05C RESULT: "
    "CONTROLLED MATCH RECONCILIATION CHECK COMPLETE"
)
