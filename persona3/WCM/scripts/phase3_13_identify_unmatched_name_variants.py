from pathlib import Path
from difflib import SequenceMatcher
import csv
import re
import unicodedata

# ============================================================
# WCM PHASE 3 - STEP 13
# Identify Name Variants Among Unmatched Organisations
#
# Purpose:
#   Investigate the 47 turnover-only and 47 GDP-only
#   organisations left unmatched in Step 11.
#
# Method:
#   1. Reproduce the conservative Step 11 exact matching.
#   2. Apply a SECOND, diagnostic-only name normalization
#      to the unmatched records.
#   3. Identify exact matches after that normalization.
#   4. Generate high-similarity candidate pairs for the
#      records still unmatched.
#
# IMPORTANT:
#   - Diagnostic only.
#   - Similarity is NOT proof that two records are the same
#     organisation.
#   - No CSV is modified.
#   - No organisation is automatically merged.
# ============================================================

TURNOVER_CSV = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_raw.csv"
)

GDP_CSV = Path(
    "persona3/WCM/extracted_data/wcm_top300_turnover_gdp_per_capita_raw.csv"
)


def load_csv(path):
    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as csv_file:
        return list(csv.DictReader(csv_file))


def conservative_name(value):
    """
    Same basic logic as Step 11:
    lowercase + whitespace normalization only.
    """
    value = value.lower()
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def diagnostic_name(value):
    """
    Stronger normalization used ONLY for candidate discovery.

    Operations:
    - Unicode normalization
    - lowercase
    - remove asterisk
    - normalize hyphen spacing
    - normalize slash spacing
    - remove punctuation
    - collapse whitespace

    Words are NOT intentionally removed.
    """
    value = unicodedata.normalize(
        "NFKC",
        value
    )

    value = value.lower()

    value = value.replace("*", "")

    value = re.sub(
        r"\s*-\s*",
        "-",
        value
    )

    value = re.sub(
        r"\s*/\s*",
        "/",
        value
    )

    value = re.sub(
        r"[^\w\s]",
        "",
        value,
        flags=re.UNICODE,
    )

    value = re.sub(
        r"\s+",
        " ",
        value
    )

    return value.strip()


print("=" * 112)
print("WCM PHASE 3 - STEP 13 - UNMATCHED ORGANISATION NAME VARIANT DIAGNOSTIC")
print("=" * 112)

print(
    f"\nTurnover CSV exists: {TURNOVER_CSV.exists()}"
)

print(
    f"GDP CSV exists:      {GDP_CSV.exists()}"
)

if not TURNOVER_CSV.exists():
    raise SystemExit(
        "SOURCE CHECK: FAIL - TURNOVER CSV NOT FOUND"
    )

if not GDP_CSV.exists():
    raise SystemExit(
        "SOURCE CHECK: FAIL - GDP CSV NOT FOUND"
    )


turnover_records = load_csv(
    TURNOVER_CSV
)

gdp_records = load_csv(
    GDP_CSV
)

print(
    f"\nTurnover rows: {len(turnover_records)}"
)

print(
    f"GDP rows:      {len(gdp_records)}"
)

if len(turnover_records) != 300:
    raise SystemExit(
        "ROW COUNT CHECK: FAIL - TURNOVER != 300"
    )

if len(gdp_records) != 300:
    raise SystemExit(
        "ROW COUNT CHECK: FAIL - GDP != 300"
    )


# ------------------------------------------------------------
# PART A
# Reproduce Step 11 conservative overlap.
# ------------------------------------------------------------

turnover_index = {
    conservative_name(record["organisation"]): record
    for record in turnover_records
}

gdp_index = {
    conservative_name(record["organisation"]): record
    for record in gdp_records
}

shared_keys = (
    set(turnover_index)
    & set(gdp_index)
)

turnover_only_keys = (
    set(turnover_index)
    - set(gdp_index)
)

gdp_only_keys = (
    set(gdp_index)
    - set(turnover_index)
)

turnover_only = [
    turnover_index[key]
    for key in turnover_only_keys
]

gdp_only = [
    gdp_index[key]
    for key in gdp_only_keys
]


print("\n" + "=" * 112)
print("PART A - STEP 11 BASELINE")
print("=" * 112)

print(
    f"Conservative matches: {len(shared_keys)}"
)

print(
    f"Turnover-only:        {len(turnover_only)}"
)

print(
    f"GDP-only:             {len(gdp_only)}"
)


# ------------------------------------------------------------
# PART B
# Stronger normalization on unmatched records.
#
# This catches punctuation/spacing-only differences.
# ------------------------------------------------------------

turnover_diag_index = {}

for record in turnover_only:

    key = diagnostic_name(
        record["organisation"]
    )

    turnover_diag_index.setdefault(
        key,
        []
    ).append(record)


gdp_diag_index = {}

for record in gdp_only:

    key = diagnostic_name(
        record["organisation"]
    )

    gdp_diag_index.setdefault(
        key,
        []
    ).append(record)


diagnostic_shared_keys = sorted(
    set(turnover_diag_index)
    & set(gdp_diag_index)
)


print("\n" + "=" * 112)
print("PART B - EXACT MATCHES AFTER DIAGNOSTIC NORMALIZATION")
print("=" * 112)

print(
    "Exact diagnostic-normalized shared keys: "
    f"{len(diagnostic_shared_keys)}"
)


diagnostic_pairs = []

for key in diagnostic_shared_keys:

    turnover_matches = (
        turnover_diag_index[key]
    )

    gdp_matches = (
        gdp_diag_index[key]
    )

    print("\n" + "-" * 112)

    print(
        f"NORMALIZED KEY: {key}"
    )

    print("\nTURNOVER:")

    for record in turnover_matches:

        print(
            f"  Rank {record['rank_2023']} | "
            f"{record['organisation']} | "
            f"{record['economic_activity']} | "
            f"{record['type']}"
        )

    print("\nGDP:")

    for record in gdp_matches:

        print(
            f"  Rank {record['rank_2023']} | "
            f"{record['organisation']} | "
            f"{record['economic_activity']} | "
            f"{record['type']}"
        )

    if (
        len(turnover_matches) == 1
        and len(gdp_matches) == 1
    ):
        diagnostic_pairs.append(
            (
                turnover_matches[0],
                gdp_matches[0],
            )
        )


# ------------------------------------------------------------
# PART C
# Classification comparison for unambiguous diagnostic
# normalization matches.
# ------------------------------------------------------------

print("\n" + "=" * 112)
print("PART C - CLASSIFICATION CHECK FOR DIAGNOSTIC EXACT PAIRS")
print("=" * 112)

print(
    f"Unambiguous pairs: {len(diagnostic_pairs)}"
)

diagnostic_classification_mismatches = []

for turnover_record, gdp_record in diagnostic_pairs:

    activity_same = (
        turnover_record["economic_activity"].strip()
        ==
        gdp_record["economic_activity"].strip()
    )

    type_same = (
        turnover_record["type"].strip()
        ==
        gdp_record["type"].strip()
    )

    print("\n" + "-" * 112)

    print(
        f"TURNOVER: "
        f"{turnover_record['organisation']}"
    )

    print(
        f"GDP:      "
        f"{gdp_record['organisation']}"
    )

    print(
        f"Activity same: {activity_same}"
    )

    print(
        f"Type same:     {type_same}"
    )

    print(
        "Turnover classification: "
        f"{turnover_record['economic_activity']} | "
        f"{turnover_record['type']}"
    )

    print(
        "GDP classification:      "
        f"{gdp_record['economic_activity']} | "
        f"{gdp_record['type']}"
    )

    if not activity_same or not type_same:

        diagnostic_classification_mismatches.append(
            (
                turnover_record,
                gdp_record,
            )
        )


# ------------------------------------------------------------
# PART D
# Remove records already paired in Part B.
# ------------------------------------------------------------

paired_turnover_ids = {
    id(turnover_record)
    for turnover_record, _ in diagnostic_pairs
}

paired_gdp_ids = {
    id(gdp_record)
    for _, gdp_record in diagnostic_pairs
}

remaining_turnover = [
    record
    for record in turnover_only
    if id(record) not in paired_turnover_ids
]

remaining_gdp = [
    record
    for record in gdp_only
    if id(record) not in paired_gdp_ids
]


print("\n" + "=" * 112)
print("PART D - REMAINING UNMATCHED AFTER DIAGNOSTIC EXACT MATCHING")
print("=" * 112)

print(
    f"Remaining turnover-only: "
    f"{len(remaining_turnover)}"
)

print(
    f"Remaining GDP-only: "
    f"{len(remaining_gdp)}"
)


# ------------------------------------------------------------
# PART E
# Similarity candidate generation.
#
# For every remaining turnover record:
#   - compare against all remaining GDP names
#   - keep best match
#   - print only if similarity >= 0.70
#
# This is candidate generation ONLY.
# ------------------------------------------------------------

SIMILARITY_THRESHOLD = 0.70

similarity_candidates = []


for turnover_record in remaining_turnover:

    turnover_name = diagnostic_name(
        turnover_record["organisation"]
    )

    best_record = None
    best_score = 0.0

    for gdp_record in remaining_gdp:

        gdp_name = diagnostic_name(
            gdp_record["organisation"]
        )

        score = SequenceMatcher(
            None,
            turnover_name,
            gdp_name,
        ).ratio()

        if score > best_score:

            best_score = score
            best_record = gdp_record

    if (
        best_record is not None
        and best_score >= SIMILARITY_THRESHOLD
    ):

        similarity_candidates.append(
            (
                best_score,
                turnover_record,
                best_record,
            )
        )


similarity_candidates.sort(
    key=lambda item: -item[0]
)


print("\n" + "=" * 112)
print("PART E - HIGH-SIMILARITY CANDIDATE PAIRS")
print("=" * 112)

print(
    f"Similarity threshold: "
    f"{SIMILARITY_THRESHOLD:.2f}"
)

print(
    f"Candidate pairs found: "
    f"{len(similarity_candidates)}"
)


for (
    score,
    turnover_record,
    gdp_record,
) in similarity_candidates:

    print("\n" + "-" * 112)

    print(
        f"Similarity: {score:.4f}"
    )

    print(
        f"TURNOVER rank "
        f"{turnover_record['rank_2023']}: "
        f"{turnover_record['organisation']}"
    )

    print(
        "  "
        f"{turnover_record['economic_activity']} | "
        f"{turnover_record['type']}"
    )

    print(
        f"GDP rank "
        f"{gdp_record['rank_2023']}: "
        f"{gdp_record['organisation']}"
    )

    print(
        "  "
        f"{gdp_record['economic_activity']} | "
        f"{gdp_record['type']}"
    )


# ------------------------------------------------------------
# PART F
# Print all records still unmatched.
#
# Important for transparency:
# similarity below threshold does NOT mean the organisations
# are definitely different.
# ------------------------------------------------------------

candidate_turnover_ids = {
    id(turnover_record)
    for _, turnover_record, _ in similarity_candidates
}

candidate_gdp_ids = {
    id(gdp_record)
    for _, _, gdp_record in similarity_candidates
}


print("\n" + "=" * 112)
print("PART F - TURNOVER RECORDS WITH NO >= 0.70 BEST-MATCH CANDIDATE")
print("=" * 112)

for record in remaining_turnover:

    if id(record) in candidate_turnover_ids:
        continue

    print(
        f"Rank {record['rank_2023']:>3} | "
        f"{record['organisation']} | "
        f"{record['economic_activity']} | "
        f"{record['type']}"
    )


print("\n" + "=" * 112)
print("PART G - GDP RECORDS NOT USED BY A >= 0.70 CANDIDATE")
print("=" * 112)

for record in remaining_gdp:

    if id(record) in candidate_gdp_ids:
        continue

    print(
        f"Rank {record['rank_2023']:>3} | "
        f"{record['organisation']} | "
        f"{record['economic_activity']} | "
        f"{record['type']}"
    )


# ------------------------------------------------------------
# Final diagnostic summary
# ------------------------------------------------------------

print("\n" + "=" * 112)
print("PHASE 3 - STEP 13 DIAGNOSTIC SUMMARY")
print("=" * 112)

print(
    f"Step 11 conservative matches: "
    f"{len(shared_keys)}"
)

print(
    f"Additional exact matches after diagnostic "
    f"normalization: {len(diagnostic_pairs)}"
)

print(
    f"Classification mismatches among those "
    f"additional exact pairs: "
    f"{len(diagnostic_classification_mismatches)}"
)

print(
    f"Remaining turnover-only before similarity: "
    f"{len(remaining_turnover)}"
)

print(
    f"Remaining GDP-only before similarity: "
    f"{len(remaining_gdp)}"
)

print(
    f"High-similarity candidate pairs >= "
    f"{SIMILARITY_THRESHOLD:.2f}: "
    f"{len(similarity_candidates)}"
)

print(
    "\nIMPORTANT:"
)

print(
    "Diagnostic normalization and similarity matching "
    "are candidate-generation methods only."
)

print(
    "Similarity does not prove that two records represent "
    "the same organisation."
)

print(
    "No unmatched organisation was automatically merged."
)

print(
    "No organisation was reclassified."
)

print(
    "No raw or extracted data was modified."
)
