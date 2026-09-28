from collections import Counter, defaultdict
from pathlib import Path
from urllib.request import Request, urlopen
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
source_dir = external / "raw_official_gapfill"
source_dir.mkdir(parents=True, exist_ok=True)

team_path = (
    external / "raw_classmate_provided"
    / "Persona3_Workforce_Gap_Closing_Dataset.xlsx"
)

states = {
    "NSW": (1, "New South Wales"),
    "VIC": (2, "Victoria"),
    "QLD": (3, "Queensland"),
    "SA": (4, "South Australia"),
    "WA": (5, "Western Australia"),
    "TAS": (6, "Tasmania"),
    "NT": (7, "Northern Territory"),
    "ACT": (8, "Australian Capital Territory"),
}

def official_file(number):
    url = (
        "https://www.abs.gov.au/census/find-census-data/"
        f"community-profiles/2021/{number}/download/WPP_{number}.xlsx"
    )
    path = source_dir / f"WPP_{number}.xlsx"

    if not path.exists():
        temporary = path.with_suffix(".part")
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urlopen(request, timeout=90) as response, temporary.open("wb") as target:
                while chunk := response.read(1024 * 1024):
                    target.write(chunk)
            with temporary.open("rb") as source:
                if source.read(4) != b"PK\x03\x04":
                    raise ValueError(f"Not an XLSX file: {url}")
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)

    with path.open("rb") as source:
        if source.read(4) != b"PK\x03\x04":
            raise ValueError(f"Invalid XLSX signature: {path}")

    return path, url

team_book = load_workbook(team_path, read_only=True, data_only=True)
try:
    team_sheet = team_book["WPP Raw"]
    header = next(team_sheet.iter_rows(min_row=4, max_row=4, values_only=True))
    col = {name: index for index, name in enumerate(header) if name}

    required = (
        "State", "ANZSIC_Division", "Major_Group_Code",
        "Employment_Count_2021", "Employment_8_Major_Groups_2021",
        "Major_Group_Share_Excluding_Not_Stated",
        "Industry_Total_Employment_2021",
        "Inadequately_Described_or_Not_Stated_2021",
    )
    missing = [name for name in required if name not in col]
    if missing:
        raise ValueError(f"Missing team columns: {missing}")

    team_rows = defaultdict(list)
    for row in team_sheet.iter_rows(min_row=5, values_only=True):
        state = row[col["State"]]
        if state in states:
            team_rows[state].append(row)

    all_issues = []
    compared = 0

    for state, (number, state_name) in states.items():
        path, url = official_file(number)
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            if "W12" not in book.sheetnames:
                raise ValueError(f"W12 sheet missing: {path.name}")

            sheet = book["W12"]
            identity = str(sheet["A2"].value or "")
            if state_name.lower() not in identity.lower():
                raise ValueError(
                    f"Unexpected geographic label in {path.name}: {identity}"
                )

            official = {}
            for values in sheet.iter_rows(
                min_row=11, max_row=sheet.max_row,
                min_col=1, max_col=11, values_only=True
            ):
                industry = values[0]
                if isinstance(industry, str) and isinstance(
                    values[10], (int, float)
                ):
                    official[industry.strip()] = {
                        "groups": {
                            str(code): values[code]
                            for code in range(1, 9)
                        },
                        "not_stated": values[9],
                        "total": values[10],
                    }

            grouped = defaultdict(list)
            for row in team_rows[state]:
                industry = str(row[col["ANZSIC_Division"]]).strip()
                grouped[industry].append(row)

            issues = []
            group_cells = 0
            maximum_total_difference = 0

            for industry, rows in grouped.items():
                if industry not in official:
                    issues.append(f"{industry}: no matching official industry")
                    continue

                reference = official[industry]
                codes = [
                    str(row[col["Major_Group_Code"]]).strip()
                    for row in rows
                ]
                if Counter(codes) != Counter(str(i) for i in range(1, 9)):
                    issues.append(f"{industry}: incomplete or duplicate group codes")

                eight_group_sum = sum(
                    row[col["Employment_Count_2021"]]
                    for row in rows
                    if isinstance(
                        row[col["Employment_Count_2021"]], (int, float)
                    )
                )
                difference = abs(
                    reference["total"]
                    - reference["not_stated"]
                    - eight_group_sum
                )
                maximum_total_difference = max(
                    maximum_total_difference, difference
                )

                for row in rows:
                    code = str(row[col["Major_Group_Code"]]).strip()
                    if code not in reference["groups"]:
                        continue

                    group_cells += 1
                    team_value = row[col["Employment_Count_2021"]]
                    official_value = reference["groups"][code]
                    if team_value != official_value:
                        issues.append(
                            f"{industry}, group {code}: "
                            f"team={team_value}, ABS={official_value}"
                        )

                    if row[col["Industry_Total_Employment_2021"]] != reference["total"]:
                        issues.append(
                            f"{industry}, group {code}: total differs"
                        )
                    if (
                        row[
                            col[
                                "Inadequately_Described_or_Not_Stated_2021"
                            ]
                        ]
                        != reference["not_stated"]
                    ):
                        issues.append(
                            f"{industry}, group {code}: not-stated differs"
                        )
                    if (
                        row[col["Employment_8_Major_Groups_2021"]]
                        != eight_group_sum
                    ):
                        issues.append(
                            f"{industry}, group {code}: denominator differs"
                        )
                    team_share = row[
                        col["Major_Group_Share_Excluding_Not_Stated"]
                    ]
                    if (
                        eight_group_sum
                        and abs(
                            team_share - team_value / eight_group_sum
                        ) > 1e-8
                    ):
                        issues.append(
                            f"{industry}, group {code}: share differs"
                        )

            if len(grouped) != 4 or group_cells != 32:
                issues.append(
                    f"Expected 4 industries and 32 group cells; "
                    f"found {len(grouped)} and {group_cells}"
                )

            compared += group_cells
            all_issues.extend(f"{state}: {issue}" for issue in issues)

            print(
                f"{state}: file={path.name}, bytes={path.stat().st_size:,}, "
                f"industries={len(grouped)}, group_cells={group_cells}, "
                f"issues={len(issues)}, "
                f"max_total_minus_components_gap={maximum_total_difference}"
            )
            print(f"  SOURCE: {url}")
        finally:
            book.close()

    print(f"\nTOTAL GROUP CELLS COMPARED: {compared}")
    print(f"TOTAL ISSUES: {len(all_issues)}")
    for issue in all_issues[:30]:
        print(f"  {issue}")
    if len(all_issues) > 30:
        print(f"  ... {len(all_issues) - 30} further issues")
finally:
    team_book.close()
