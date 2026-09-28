from pathlib import Path
from urllib.request import Request, urlopen
from openpyxl import load_workbook

external = Path(__file__).resolve().parents[1]
destination = external / "raw_official_gapfill"
destination.mkdir(parents=True, exist_ok=True)

path = destination / "WPP_1.xlsx"
url = "https://www.abs.gov.au/census/find-census-data/community-profiles/2021/1/download/WPP_1.xlsx"

if not path.exists():
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=90) as response, path.open("wb") as output:
        while chunk := response.read(1024 * 1024):
            output.write(chunk)

with path.open("rb") as source:
    signature = source.read(4)
if signature != b"PK\x03\x04":
    raise ValueError(f"Downloaded file does not have an XLSX ZIP signature: {path}")

print(f"SOURCE URL: {url}")
print(f"LOCAL FILE: {path}")
print(f"FILE SIZE: {path.stat().st_size:,} bytes")

workbook = load_workbook(path, read_only=True, data_only=True)
try:
    print("SHEETS: " + " | ".join(workbook.sheetnames))
    matches = [name for name in workbook.sheetnames if "W12" in name.upper()]
    print(f"W12 SHEET MATCHES: {matches}")

    if not matches:
        raise ValueError("No W12 sheet was found; inspect the sheet names before continuing.")

    for name in matches:
        sheet = workbook[name]
        print(f"\nSHEET: {name} | reported rows={sheet.max_row} | columns={sheet.max_column}")
        shown = 0
        for row_number, row in enumerate(
            sheet.iter_rows(min_row=1, max_row=25, max_col=10, values_only=True),
            start=1,
        ):
            cells = [
                f"C{column}={str(value)[:95]!r}"
                for column, value in enumerate(row, start=1)
                if value is not None
            ]
            if cells:
                print(f"  R{row_number}: " + " | ".join(cells))
                shown += 1
            if shown >= 12:
                break
finally:
    workbook.close()
