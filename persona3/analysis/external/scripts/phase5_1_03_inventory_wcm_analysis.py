import csv
from pathlib import Path

external = Path(__file__).resolve().parents[1]
persona = external.parents[1]

patterns = [
    "*WCM*Persona3*Analysis*Master*.csv",
    "*WCM*Persona3*Team*Brief*.md",
    "*WCM*Analysis*Master*.csv",
    "*WCM*Team*Brief*.md",
]

found = {}
for pattern in patterns:
    for path in persona.rglob(pattern):
        if path.is_file():
            found[str(path.resolve())] = path

print(f"PERSONA ROOT: {persona}")
print(f"MATCHING WCM FILES: {len(found)}")

for path in sorted(found.values(), key=lambda p: str(p).lower()):
    print(f"\nFILE: {path.relative_to(persona)}")
    print(f"BYTES: {path.stat().st_size:,}")

    if path.suffix.lower() == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            headers = reader.fieldnames or []
            rows = list(reader)
        print(f"ROWS: {len(rows)}")
        print("COLUMNS: " + " | ".join(headers))
        print("FIRST TWO ROWS:")
        for row in rows[:2]:
            print("  " + " | ".join(f"{key}={str(value)[:90]!r}" for key, value in list(row.items())[:12]))
    else:
        text = path.read_text(encoding="utf-8-sig")
        headings = [
            line.strip()
            for line in text.splitlines()
            if line.lstrip().startswith("#")
        ]
        print(f"LINES: {len(text.splitlines())}")
        print("HEADINGS:")
        for heading in headings[:30]:
            print("  " + heading[:180])

if not found:
    raise FileNotFoundError("No WCM analysis master or team brief found under persona3")
