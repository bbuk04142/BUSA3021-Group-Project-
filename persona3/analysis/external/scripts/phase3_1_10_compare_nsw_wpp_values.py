from collections import defaultdict
from pathlib import Path
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
official_path = external / "raw_official_gapfill" / "WPP_1.xlsx"
team_path = (
    external / "raw_classmate_provided"
    / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
)

official_book = load_workbook(official_path, read_only=True, data_only=True)
team_book = load_workbook(team_path, read_only=True, data_only=True)

try:
    official_sheet = official_book["W12"]
    team_sheet = team_book["WPP Raw"]

    official = {}
    for row in official_sheet.iter_rows(
        min_row=11, max_row=29, min_col=1, max_col=11, values_only=True
    ):
        industry = row[0]
        if not isinstance(industry, str) or row[10] is None:
            continue
        official[industry.strip()] = {
            "groups": {str(code): row[code] for code in range(1, 9)},
            "not_stated": row[9],
            "total": row[10],
        }

    headers = next(
        team_sheet.iter_rows(min_row=4, max_row=4, values_only=True)
    )
    column = {name: index for index, name in enumerate(headers) if name}

    required = (
        "State", "ANZSIC_Division", "Major_Group_Code",
        "Employment_Count_2021", "Employment_8_Major_Groups_2021",
        "Major_Group_Share_Excluding_Not_Stated",
        "Industry_Total_Employment_2021",
        "Inadequately_Described_or_Not_Stated_2021",
    )
    missing = [name for name in required if name not in column]
    if missing:
        raise ValueError(f"Missing team columns: {missing}")

    by_industry = defaultdict(list)
    for row in team_sheet.iter_rows(min_row=5, values_only=True):
        if row[column["State"]] == "NSW":
            name = str(row[column["ANZSIC_Division"]]).strip()
            by_industry[name].append(row)

    print(f"NSW INDUSTRIES IN TEAM FILE: {len(by_industry)}")
    print(f"NSW DATA ROWS: {sum(map(len, by_industry.values()))}")

    total_compared = 0
    issues = []

    for industry, rows in sorted(by_industry.items()):
        source = official.get(industry)
        if source is None:
            issues.append(f"{industry}: industry not found in official W12")
            continue

        codes = []
        counts = []
        for row in rows:
            code = str(row[column["Major_Group_Code"]]).strip()
            codes.append(code)
            if code not in source["groups"]:
                issues.append(f"{industry}: unexpected occupation group {code}")
                continue

            team_count = row[column["Employment_Count_2021"]]
            source_count = source["groups"][code]
            if team_count != source_count:
                issues.append(
                    f"{industry}, group {code}: team={team_count}, "
                    f"official={source_count}"
                )
            total_compared += 1
            counts.append(team_count)

            team_total = row[column["Industry_Total_Employment_2021"]]
            team_not_stated = row[
                column["Inadequately_Described_or_Not_Stated_2021"]
            ]
            if team_total != source["total"]:
                issues.append(
                    f"{industry}, group {code}: industry total "
                    f"team={team_total}, official={source['total']}"
                )
            if team_not_stated != source["not_stated"]:
                issues.append(
                    f"{industry}, group {code}: not stated "
                    f"team={team_not_stated}, official={source['not_stated']}"
                )

        denominator = sum(counts)
        if sorted(codes) != [str(code) for code in range(1, 9)]:
            issues.append(f"{industry}: group codes are {codes}")

        for row in rows:
            stored_denominator = row[
                column["Employment_8_Major_Groups_2021"]
            ]
            stored_share = row[
                column["Major_Group_Share_Excluding_Not_Stated"]
            ]
            count = row[column["Employment_Count_2021"]]
            code = row[column["Major_Group_Code"]]

            if stored_denominator != denominator:
                issues.append(
                    f"{industry}, group {code}: denominator "
                    f"team={stored_denominator}, sum={denominator}"
                )
            if denominator and abs(stored_share - count / denominator) > 1e-8:
                issues.append(
                    f"{industry}, group {code}: share "
                    f"team={stored_share}, calculated={count / denominator}"
                )

        print(
            f"{industry}: rows={len(rows)}, eight_group_sum={denominator}, "
            f"official_total={source['total']}, "
            f"official_not_stated={source['not_stated']}, "
            f"total_minus_not_stated="
            f"{source['total'] - source['not_stated']}"
        )

    print(f"GROUP COUNTS COMPARED: {total_compared}")
    print(f"ISSUES: {len(issues)}")
    for issue in issues[:25]:
        print(f"  {issue}")
    if len(issues) > 25:
        print(f"  ... {len(issues) - 25} more issues")
finally:
    official_book.close()
    team_book.close()
