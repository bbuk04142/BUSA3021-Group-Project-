import csv
import re
from collections import Counter
from pathlib import Path

repo = Path(__file__).resolve().parents[4]
external = Path(__file__).resolve().parents[1]
delivery = repo / "persona3/analysis/integrated/final_delivery"

expected = {
    "Persona3_Q1_Sector_State_Context.csv": 40,
    "Persona3_Q1_Sector_Occupation_State_Detail.csv": 480,
    "Persona3_Q2_Occupation_Summary.csv": 39,
    "Persona3_Q2_Occupation_State_Evidence.csv": 312,
    "Persona3_Q3_Candidate_State_Evidence.csv": 88,
    "Persona3_WCM_Organisation_Context.csv": 13,
}

url_pattern = re.compile(r'https?://[^\s<>"`]+')
all_urls = set()
issues = []

def extract_urls(text):
    return {
        match.rstrip(".,;)]}")
        for match in url_pattern.findall(str(text))
    }

def resolve_repo_path(value):
    text = value.strip()
    if not text or text.startswith(("http://", "https://")):
        return None
    path = Path(text)
    return path if path.is_absolute() else repo / path

for filename, expected_rows in expected.items():
    path = delivery / filename
    print(f"\nDELIVERY FILE: {filename}")
    if not path.is_file():
        issues.append(f"Missing delivery file: {filename}")
        print("  MISSING")
        continue

    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        rows = list(reader)
        columns = reader.fieldnames or []

    print(f"  ROWS: {len(rows)} | COLUMNS: {len(columns)}")
    if len(rows) != expected_rows:
        issues.append(f"Unexpected row count: {filename}")

    reference_columns = [
        column for column in columns
        if any(term in column.lower() for term in (
            "source", "record_id", "page"
        ))
    ]
    for column in reference_columns:
        values = Counter(
            row.get(column, "").strip()
            for row in rows
            if row.get(column, "").strip()
        )
        print(
            f"  REFERENCE COLUMN: {column} | "
            f"populated_rows={sum(values.values())} | distinct={len(values)}"
        )

        if "url" in column.lower():
            urls = set()
            for value in values:
                urls.update(extract_urls(value))
            all_urls.update(urls)
            for url in sorted(urls):
                print(f"    URL: {url}")

        elif (
            column.startswith("Delivery_") and "Source" in column
        ) or column == "NME_Source_Master":
            for value in sorted(values):
                resolved = resolve_repo_path(value)
                exists = resolved is not None and resolved.is_file()
                print(f"    PATH: {value} | exists={exists}")
                if not exists:
                    issues.append(f"Unresolved delivery source: {filename}, {value}")

        elif column in (
            "Source_Master", "Economic_Data_Source", "Source_Dataset"
        ):
            for value in sorted(values):
                print(f"    VALUE: {value}")
                all_urls.update(extract_urls(value))

print("\nEXTERNAL LOG REFERENCES")
for path in sorted((external / "logs").glob("*.md")):
    text = path.read_text(encoding="utf-8-sig")
    urls = extract_urls(text)
    if urls:
        print(f"  LOG: {path.name}")
        for url in sorted(urls):
            print(f"    URL: {url}")
        all_urls.update(urls)

print("\nINTERNAL DELIVERY REFERENCE FILES")
for folder_name in ("NME_internal", "WCM_internal"):
    folder = repo / "persona3/analysis" / folder_name / "final_delivery"
    print(f"  FOLDER: {folder.relative_to(repo).as_posix()}")
    if not folder.is_dir():
        issues.append(f"Missing internal delivery folder: {folder}")
        continue
    for path in sorted(folder.iterdir()):
        if path.is_file() and path.suffix.lower() in {".md", ".csv", ".txt"}:
            print(f"    FILE: {path.name}")
            if path.suffix.lower() in {".md", ".txt"}:
                urls = extract_urls(path.read_text(encoding="utf-8-sig"))
                for url in sorted(urls):
                    print(f"      URL: {url}")
                all_urls.update(urls)

print("\nUNIQUE REFERENCE URLS")
for url in sorted(all_urls):
    print(f"  {url}")

print(
    "\nBOUNDARY: URLs are extracted from existing evidence files and logs. "
    "Their presence does not establish that every linked page or measure "
    "has been independently validated. Internal paths are checked locally; "
    "this step does not perform web requests."
)
print(f"ISSUES: {len(issues)}")
for issue in issues[:30]:
    print(f"  {issue}")

if issues:
    raise ValueError("Delivery reference profile requires review")

print("PACKAGE STATUS: IN_PREPARATION")
