import pandas as pd
import re
import unicodedata
from pathlib import Path

print("=" * 80)
print("PHASE 4 - STEP 05F")
print("FINAL CONTROLLED ORGANISATION MATCHING VALIDATION")
print("=" * 80)

turnover_path = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)

gdp_path = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv"
)

turnover = pd.read_csv(turnover_path)
gdp = pd.read_csv(gdp_path)

print("\n[1] INPUT DATA")
print(f"Turnover rows: {len(turnover)}")
print(f"GDP rows:      {len(gdp)}")


# ---------------------------------------------------------------------
# Basic formatting normalisation
# ---------------------------------------------------------------------

def basic_key(name):
    s = unicodedata.normalize("NFKC", str(name))
    s = s.casefold().strip()

    # Collapse repeated whitespace
    s = re.sub(r"\s+", " ", s)

    # Standardise spacing around hyphens and slashes
    s = re.sub(r"\s*-\s*", "-", s)
    s = re.sub(r"\s*/\s*", "/", s)

    return s


turnover["basic_key"] = turnover["organisation"].map(basic_key)
gdp["basic_key"] = gdp["organisation"].map(basic_key)


# ---------------------------------------------------------------------
# Exact source-supported controlled aliases
# ---------------------------------------------------------------------

alias_groups = {
    "alias_gesco": {
        "turnover": "Gesco",
        "gdp": "GESCO SOCIETA' COOPERATIVA AGRICOLA IN BREVE GESCO S.C.A.",
    },

    "alias_sacmi": {
        "turnover": "SACMI",
        "gdp": (
            "SACMI COOPERATIVA MECCANICI IMOLA SOCIETA' "
            "COOPERATIVA IN BREVE SACMI IMOLA S.C."
        ),
    },

    "alias_kokumin": {
        "turnover": "Kokumin Kyosai Co-op - Zenrosai",
        "gdp": "Kokumin Kyosai Co-op (Zenrosai)",
    },

    "alias_sok": {
        "turnover": "SOK (S- Group)",
        "gdp": "SOK (S- Group)*",
    },
}


print("\n[2] EXACT ALIAS MEMBER VALIDATION")

alias_members_ok = True

for alias_key, pair in alias_groups.items():

    turnover_count = (
        turnover["organisation"] == pair["turnover"]
    ).sum()

    gdp_count = (
        gdp["organisation"] == pair["gdp"]
    ).sum()

    status = (
        "PASS"
        if turnover_count == 1 and gdp_count == 1
        else "FAIL"
    )

    if status == "FAIL":
        alias_members_ok = False

    print(
        f"{alias_key}: "
        f"turnover={turnover_count}, "
        f"gdp={gdp_count} -> {status}"
    )


# ---------------------------------------------------------------------
# Controlled match key
# ---------------------------------------------------------------------

turnover_alias_map = {}
gdp_alias_map = {}

for alias_key, pair in alias_groups.items():

    turnover_alias_map[
        basic_key(pair["turnover"])
    ] = alias_key

    gdp_alias_map[
        basic_key(pair["gdp"])
    ] = alias_key


def controlled_turnover_key(name):
    key = basic_key(name)
    return turnover_alias_map.get(key, key)


def controlled_gdp_key(name):
    key = basic_key(name)
    return gdp_alias_map.get(key, key)


turnover["controlled_key"] = (
    turnover["organisation"].map(controlled_turnover_key)
)

gdp["controlled_key"] = (
    gdp["organisation"].map(controlled_gdp_key)
)


# ---------------------------------------------------------------------
# Collision checks
# ---------------------------------------------------------------------

turnover_collisions = (
    turnover.groupby("controlled_key")
    .size()
    .loc[lambda x: x > 1]
)

gdp_collisions = (
    gdp.groupby("controlled_key")
    .size()
    .loc[lambda x: x > 1]
)

print("\n[3] COLLISION CHECK")
print(f"Turnover collisions: {len(turnover_collisions)}")
print(f"GDP collisions:      {len(gdp_collisions)}")


# ---------------------------------------------------------------------
# Overlap calculations
# ---------------------------------------------------------------------

raw_overlap = len(
    set(turnover["organisation"])
    & set(gdp["organisation"])
)

basic_overlap = len(
    set(turnover["basic_key"])
    & set(gdp["basic_key"])
)

controlled_overlap = len(
    set(turnover["controlled_key"])
    & set(gdp["controlled_key"])
)

print("\n[4] OVERLAP RESULTS")
print(f"Raw exact overlap:        {raw_overlap}")
print(f"Basic formatting overlap: {basic_overlap}")
print(f"Controlled overlap:       {controlled_overlap}")
print(
    "Added by controlled aliases: "
    f"{controlled_overlap - basic_overlap}"
)


# ---------------------------------------------------------------------
# Validate attributes for the four controlled aliases
# ---------------------------------------------------------------------

print("\n[5] CONTROLLED ALIAS ATTRIBUTE CHECK")

attribute_checks_ok = True

for alias_key, pair in alias_groups.items():

    t = turnover.loc[
        turnover["organisation"] == pair["turnover"]
    ]

    g = gdp.loc[
        gdp["organisation"] == pair["gdp"]
    ]

    if len(t) != 1 or len(g) != 1:
        print(f"\n{alias_key}: SKIPPED - alias member missing")
        attribute_checks_ok = False
        continue

    t = t.iloc[0]
    g = g.iloc[0]

    country_match = t["country"] == g["country"]
    activity_match = (
        t["economic_activity"] == g["economic_activity"]
    )
    type_match = t["type"] == g["type"]

    pair_ok = (
        country_match
        and activity_match
        and type_match
    )

    if not pair_ok:
        attribute_checks_ok = False

    print(f"\n{alias_key}")
    print(f"  Turnover name: {pair['turnover']}")
    print(f"  GDP name:      {pair['gdp']}")
    print(f"  Country match:  {country_match}")
    print(f"  Activity match: {activity_match}")
    print(f"  Type match:     {type_match}")
    print(f"  Pair status:    {'PASS' if pair_ok else 'FAIL'}")


# ---------------------------------------------------------------------
# Remaining unmatched organisations
# ---------------------------------------------------------------------

turnover_keys = set(turnover["controlled_key"])
gdp_keys = set(gdp["controlled_key"])

turnover_only = turnover_keys - gdp_keys
gdp_only = gdp_keys - turnover_keys

print("\n[6] REMAINING UNMATCHED")
print(f"Turnover only: {len(turnover_only)}")
print(f"GDP only:      {len(gdp_only)}")


# ---------------------------------------------------------------------
# Final validation
# ---------------------------------------------------------------------

expected = {
    "turnover_rows": 300,
    "gdp_rows": 300,
    "raw_overlap": 252,
    "basic_overlap": 257,
    "controlled_overlap": 261,
    "controlled_added": 4,
    "turnover_collisions": 0,
    "gdp_collisions": 0,
    "turnover_only": 39,
    "gdp_only": 39,
}

checks = {
    "turnover_rows": len(turnover) == expected["turnover_rows"],
    "gdp_rows": len(gdp) == expected["gdp_rows"],
    "raw_overlap": raw_overlap == expected["raw_overlap"],
    "basic_overlap": basic_overlap == expected["basic_overlap"],
    "controlled_overlap": controlled_overlap == expected["controlled_overlap"],
    "controlled_added": (
        controlled_overlap - basic_overlap
        == expected["controlled_added"]
    ),
    "turnover_collisions": (
        len(turnover_collisions)
        == expected["turnover_collisions"]
    ),
    "gdp_collisions": (
        len(gdp_collisions)
        == expected["gdp_collisions"]
    ),
    "turnover_only": (
        len(turnover_only)
        == expected["turnover_only"]
    ),
    "gdp_only": (
        len(gdp_only)
        == expected["gdp_only"]
    ),
    "alias_members": alias_members_ok,
    "alias_attributes": attribute_checks_ok,
}

print("\n[7] FINAL CHECKS")

for name, passed in checks.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")


final_pass = all(checks.values())

print("\n" + "=" * 80)

if final_pass:
    print("FINAL ORGANISATION MATCHING: PASS")
else:
    print("FINAL ORGANISATION MATCHING: REVIEW REQUIRED")

print("=" * 80)

print("\nNo raw value was modified.")
print("No fuzzy match was automatically accepted.")
print("No cleaned dataset was created.")
