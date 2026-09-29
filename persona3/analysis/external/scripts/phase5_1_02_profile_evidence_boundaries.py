import csv
from collections import Counter
from pathlib import Path

prepared = Path(__file__).resolve().parents[1] / "outputs" / "prepared"

specs = [
    (
        "Q1 sector-state",
        "phase4_4_q1_sector_state_context.csv",
        [
            "Team_Q1_Context_Mapping_Confidence",
            "Team_Q1_Context_Sector_State_CME_Organisation_Count_Status",
            "Sector_State_CME_Count_Use",
            "Top100_Turnover_Use",
            "Team_Shortage_Share_Use",
            "State_CME_Total_Use",
            "National_Sector_Total_Use",
            "IVI_Integration_Status",
        ],
    ),
    (
        "Q1 occupation detail",
        "phase4_4_q1_sector_occupation_state_detail.csv",
        [
            "Official_Top10_Code_Match",
            "CME_Employment_Link_Status",
            "Sector_Share_Use",
            "Q2_IVI_Match_Status",
            "IVI_Interpretation",
            "CME_Sector_State_Organisation_Count_Status",
        ],
    ),
    (
        "Q2 occupation-state",
        "phase4_2_q2_occupation_state_ivi.csv",
        [
            "National_In_Shortage",
            "State_In_Shortage",
            "Driver_Status",
            "Crosswalk_Type_Classmate",
            "Crosswalk_Confidence_Classmate",
            "IVI_Match_Status",
            "Evidence_Status",
        ],
    ),
    (
        "Sector-occupation links",
        "phase4_3_sector_occupation_link_review.csv",
        [
            "Official_Top10_Code_Match",
            "CME_Employment_Link_Status",
            "Sector_Share_Use",
            "JSA_Source_Division",
        ],
    ),
    (
        "Q3 candidate-state",
        "phase4_5_q3_candidate_state_ivi.csv",
        [
            "Candidate_Tier",
            "State_In_Shortage",
            "Driver_Status",
            "Reported_Candidate_Sectors_with_Top100_Turnover",
            "IVI_IVI_Match_Status",
            "Evidence_Status",
        ],
    ),
]

for label, filename, fields in specs:
    path = prepared / filename
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError(f"Empty input: {filename}")

    print(f"\nINPUT: {label} | ROWS: {len(rows)}")
    for field in fields:
        if field not in rows[0]:
            raise ValueError(f"Missing field in {filename}: {field}")
        counts = Counter(
            str(row[field]).strip() if row[field] is not None and str(row[field]).strip() else "<BLANK>"
            for row in rows
        )
        print(f"  {field} | distinct={len(counts)}")
        for value, count in counts.most_common():
            shown = value if len(value) <= 150 else value[:147] + "..."
            print(f"    {count} | {shown}")
