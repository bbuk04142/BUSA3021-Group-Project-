from pathlib import Path
from collections import defaultdict
import csv
import re
import unicodedata


# ============================================================
# WCM PHASE 4 - STEP 05
# Validate Organisation Matching Rules
#
# Purpose:
#   Build and test conservative organisation matching rules
#   between the Turnover and GDP datasets.
#
# Principles:
#   1. Raw organisation names are never overwritten.
#   2. Safe formatting differences may be normalised.
#   3. Short/long-name aliases require Phase 3 source evidence.
#   4. No fuzzy matching is used.
#   5. Matching keys must not create unsafe collisions.
#
# IMPORTANT:
#   - Raw CSV files are read only.
#   - No cleaned CSV is created.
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
# CONSERVATIVE FORMATTING NORMALISATION
# ============================================================

def basic_match_key(name):

    text = unicodedata.normalize(
        "NFKC",
        name
    )

    text = text.casefold()

    # Standardise common apostrophe variants.
    text = (
        text
        .replace("’", "'")
        .replace("‘", "'")
    )

    # Standardise dash variants.
    text = (
        text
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

    # Collapse repeated whitespace.
    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    return text


# ============================================================
# SOURCE-VALIDATED ALIASES FROM PHASE 3
#
# These are NOT discovered by fuzzy matching.
# They are explicit controlled rules based on the
# source validation already completed in Phase 3.
# ============================================================

SOURCE_VALIDATED_ALIAS_GROUPS = {

    # Short / long source-validated organisation names.
    "gesco": [
        "Gesco",
        "Gesco Cooperativo S.C.L.",
    ],

    "sacmi": [
        "SACMI",
        "SACMI IMOLA S.C.",
    ],
}


def build_alias_lookup():

    lookup = {}

    for canonical_key, aliases in (
        SOURCE_VALIDATED_ALIAS_GROUPS.items()
    ):

        for alias in aliases:

            key = basic_match_key(alias)

            if (
                key in lookup
                and lookup[key] != canonical_key
            ):

                raise ValueError(
                    "Alias definition collision: "
                    f"{alias}"
                )

            lookup[key] = canonical_key

    return lookup


ALIAS_LOOKUP = build_alias_lookup()


def controlled_match_key(name):

    basic_key = basic_match_key(name)

    if basic_key in ALIAS_LOOKUP:

        return (
            "alias::"
            + ALIAS_LOOKUP[basic_key]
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
    "WCM PHASE 4 - STEP 05 - "
    "VALIDATE ORGANISATION MATCHING RULES"
)
print("=" * 120)

print(
    f"\nTurnover rows: {len(turnover)}"
)

print(
    f"GDP rows:      {len(gdp)}"
)


# ============================================================
# PART A - RAW EXACT MATCHES
# ============================================================

print("\n" + "=" * 120)
print("PART A - RAW EXACT NAME OVERLAP")
print("=" * 120)


turnover_raw_names = {
    row["organisation"].strip()
    for row in turnover
}

gdp_raw_names = {
    row["organisation"].strip()
    for row in gdp
}


raw_overlap = (
    turnover_raw_names
    & gdp_raw_names
)


print(
    f"\nUnique turnover names: "
    f"{len(turnover_raw_names)}"
)

print(
    f"Unique GDP names:      "
    f"{len(gdp_raw_names)}"
)

print(
    f"Raw exact overlap:     "
    f"{len(raw_overlap)}"
)


# ============================================================
# PART B - BASIC FORMATTING MATCH
# ============================================================

print("\n" + "=" * 120)
print("PART B - BASIC FORMATTING MATCH")
print("=" * 120)


turnover_basic = defaultdict(list)
gdp_basic = defaultdict(list)


for row in turnover:

    key = basic_match_key(
        row["organisation"]
    )

    turnover_basic[key].append(
        row
    )


for row in gdp:

    key = basic_match_key(
        row["organisation"]
    )

    gdp_basic[key].append(
        row
    )


basic_overlap = (
    set(turnover_basic)
    & set(gdp_basic)
)


print(
    f"\nBasic formatting-key overlap: "
    f"{len(basic_overlap)}"
)


formatting_only_matches = []


for key in sorted(basic_overlap):

    turnover_names = {
        row["organisation"]
        for row in turnover_basic[key]
    }

    gdp_names = {
        row["organisation"]
        for row in gdp_basic[key]
    }

    if turnover_names != gdp_names:

        formatting_only_matches.append(
            (
                key,
                turnover_names,
                gdp_names,
            )
        )


print(
    f"Matches recovered through formatting "
    f"normalisation: "
    f"{len(formatting_only_matches)}"
)


for key, turnover_names, gdp_names in (
    formatting_only_matches
):

    print(
        "\nMATCH KEY:",
        key
    )

    print(
        "  TURNOVER:",
        " | ".join(
            sorted(turnover_names)
        )
    )

    print(
        "  GDP:     ",
        " | ".join(
            sorted(gdp_names)
        )
    )


# ============================================================
# PART C - BASIC KEY COLLISION CHECK
# ============================================================

print("\n" + "=" * 120)
print("PART C - BASIC KEY COLLISION CHECK")
print("=" * 120)


turnover_basic_collisions = {
    key: rows
    for key, rows in turnover_basic.items()
    if len(rows) > 1
}

gdp_basic_collisions = {
    key: rows
    for key, rows in gdp_basic.items()
    if len(rows) > 1
}


print(
    f"\nTurnover basic-key collisions: "
    f"{len(turnover_basic_collisions)}"
)

print(
    f"GDP basic-key collisions:      "
    f"{len(gdp_basic_collisions)}"
)


if turnover_basic_collisions:

    print(
        "\nTURNOVER COLLISIONS:"
    )

    for key, rows in (
        turnover_basic_collisions.items()
    ):

        print(
            f"\n{key}"
        )

        for row in rows:

            print(
                f"  rank={row['rank_2023']} | "
                f"{row['organisation']}"
            )


if gdp_basic_collisions:

    print(
        "\nGDP COLLISIONS:"
    )

    for key, rows in (
        gdp_basic_collisions.items()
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
# PART D - SOURCE-VALIDATED ALIAS CHECK
# ============================================================

print("\n" + "=" * 120)
print("PART D - SOURCE-VALIDATED ALIAS CHECK")
print("=" * 120)


for canonical_key, aliases in (
    SOURCE_VALIDATED_ALIAS_GROUPS.items()
):

    print(
        f"\nAlias group: {canonical_key}"
    )

    for alias in aliases:

        turnover_hits = [
            row
            for row in turnover
            if basic_match_key(
                row["organisation"]
            )
            == basic_match_key(alias)
        ]

        gdp_hits = [
            row
            for row in gdp
            if basic_match_key(
                row["organisation"]
            )
            == basic_match_key(alias)
        ]

        print(
            f"  {alias}"
        )

        print(
            f"    turnover hits: "
            f"{len(turnover_hits)}"
        )

        for row in turnover_hits:

            print(
                f"      rank={row['rank_2023']} | "
                f"{row['organisation']}"
            )

        print(
            f"    GDP hits: "
            f"{len(gdp_hits)}"
        )

        for row in gdp_hits:

            print(
                f"      rank={row['rank_2023']} | "
                f"{row['organisation']}"
            )


# ============================================================
# PART E - CONTROLLED MATCH KEYS
# ============================================================

print("\n" + "=" * 120)
print("PART E - CONTROLLED MATCH KEY OVERLAP")
print("=" * 120)


turnover_controlled = defaultdict(list)
gdp_controlled = defaultdict(list)


for row in turnover:

    key = controlled_match_key(
        row["organisation"]
    )

    turnover_controlled[key].append(
        row
    )


for row in gdp:

    key = controlled_match_key(
        row["organisation"]
    )

    gdp_controlled[key].append(
        row
    )


controlled_overlap = (
    set(turnover_controlled)
    & set(gdp_controlled)
)


print(
    f"\nControlled-key overlap: "
    f"{len(controlled_overlap)}"
)


additional_alias_matches = (
    len(controlled_overlap)
    - len(basic_overlap)
)


print(
    f"Additional overlap from "
    f"source-validated aliases: "
    f"{additional_alias_matches}"
)


# ============================================================
# PART F - CONTROLLED KEY COLLISION CHECK
# ============================================================

print("\n" + "=" * 120)
print("PART F - CONTROLLED KEY COLLISION CHECK")
print("=" * 120)


turnover_controlled_collisions = {
    key: rows
    for key, rows in turnover_controlled.items()
    if len(rows) > 1
}

gdp_controlled_collisions = {
    key: rows
    for key, rows in gdp_controlled.items()
    if len(rows) > 1
}


print(
    f"\nTurnover controlled-key collisions: "
    f"{len(turnover_controlled_collisions)}"
)

print(
    f"GDP controlled-key collisions:      "
    f"{len(gdp_controlled_collisions)}"
)


# ============================================================
# PART G - UNMATCHED ORGANISATIONS
# ============================================================

print("\n" + "=" * 120)
print("PART G - REMAINING UNMATCHED ORGANISATIONS")
print("=" * 120)


turnover_only_keys = (
    set(turnover_controlled)
    - set(gdp_controlled)
)

gdp_only_keys = (
    set(gdp_controlled)
    - set(turnover_controlled)
)


print(
    f"\nTurnover-only controlled keys: "
    f"{len(turnover_only_keys)}"
)

print(
    f"GDP-only controlled keys:      "
    f"{len(gdp_only_keys)}"
)


print(
    "\nFirst 15 turnover-only organisations:"
)


for key in sorted(
    turnover_only_keys
)[:15]:

    for row in turnover_controlled[key]:

        print(
            f"  rank={row['rank_2023']} | "
            f"{row['organisation']}"
        )


print(
    "\nFirst 15 GDP-only organisations:"
)


for key in sorted(
    gdp_only_keys
)[:15]:

    for row in gdp_controlled[key]:

        print(
            f"  rank={row['rank_2023']} | "
            f"{row['organisation']}"
        )


# ============================================================
# PART H - VALIDATION DECISION
# ============================================================

print("\n" + "=" * 120)
print("PART H - VALIDATION DECISION")
print("=" * 120)


collision_count = (
    len(turnover_controlled_collisions)
    + len(gdp_controlled_collisions)
)


print(
    f"\nRaw exact overlap:          "
    f"{len(raw_overlap)}"
)

print(
    f"Basic formatting overlap:   "
    f"{len(basic_overlap)}"
)

print(
    f"Controlled alias overlap:   "
    f"{len(controlled_overlap)}"
)

print(
    f"Controlled-key collisions:  "
    f"{collision_count}"
)


if collision_count == 0:

    print(
        "\nMATCHING RULE COLLISION CHECK: PASS"
    )

else:

    print(
        "\nMATCHING RULE COLLISION CHECK: "
        "NOT YET PASS"
    )

    print(
        "Do not implement these keys until "
        "the collisions are investigated."
    )


print(
    "\nIMPORTANT:"
)

print(
    "Remaining unmatched organisations are "
    "NOT automatically errors."
)

print(
    "The two rankings do not necessarily "
    "contain identical organisation sets."
)

print(
    "No fuzzy matching has been used."
)


# ============================================================
# SUMMARY
# ============================================================

print("\n" + "=" * 120)
print("PHASE 4 - STEP 05 SUMMARY")
print("=" * 120)


print(
    f"RAW_EXACT_OVERLAP:          "
    f"{len(raw_overlap)}"
)

print(
    f"BASIC_FORMATTING_OVERLAP:   "
    f"{len(basic_overlap)}"
)

print(
    f"CONTROLLED_ALIAS_OVERLAP:   "
    f"{len(controlled_overlap)}"
)

print(
    f"ADDITIONAL_ALIAS_MATCHES:   "
    f"{additional_alias_matches}"
)

print(
    f"CONTROLLED_KEY_COLLISIONS:  "
    f"{collision_count}"
)


if collision_count == 0:

    print(
        "\nSTEP 05 VALIDATION: PASS"
    )

else:

    print(
        "\nSTEP 05 VALIDATION: "
        "INVESTIGATION REQUIRED"
    )


print(
    "\nNo raw organisation name was modified."
)

print(
    "No cleaned dataset was created."
)
