from pathlib import Path
import re

print("=" * 108)
print("WCM PHASE 6 - STEP 09A")
print("PRIOR-PHASE HEADING DIAGNOSIS")
print("=" * 108)

log_path = Path(
    "persona3/WCM/logs/PROCESS_LOG.md"
)

text = log_path.read_text(encoding="utf-8")

print("\n[1] MARKDOWN HEADINGS CONTAINING 'PHASE'")

phase_headings = [
    line
    for line in text.splitlines()
    if line.lstrip().startswith("#")
    and "phase" in line.lower()
]

for line in phase_headings:
    print(repr(line))

print(f"\nPhase-related Markdown headings found: {len(phase_headings)}")

print("\n[2] EXACT STRING SEARCH")

variants = [
    "PHASE 1",
    "Phase 1",
    "PHASE 2",
    "Phase 2",
    "PHASE 3",
    "Phase 3",
    "PHASE 4",
    "Phase 4",
    "PHASE 5",
    "Phase 5",
]

for item in variants:
    print(f"{item!r}: {item in text}")

print("\n[3] CASE-INSENSITIVE PHASE NUMBER SEARCH")

for number in range(1, 7):
    pattern = rf"\bphase\s+{number}\b"
    matches = re.findall(
        pattern,
        text,
        flags=re.IGNORECASE
    )

    print(
        f"Phase {number}: "
        f"{len(matches)} case-insensitive occurrence(s)"
    )

print("\n[4] FIRST PHASE-RELATED LINES FOR EACH NUMBER")

lines = text.splitlines()

for number in range(1, 7):
    pattern = re.compile(
        rf"\bphase\s+{number}\b",
        flags=re.IGNORECASE
    )

    matches = [
        line
        for line in lines
        if pattern.search(line)
    ]

    print(f"\n--- Phase {number} ---")

    if not matches:
        print("NO MATCH")
    else:
        for line in matches[:10]:
            print(repr(line))

print("\n" + "=" * 108)
print("PHASE 6 STEP 09A PRIOR-PHASE DIAGNOSIS COMPLETE")
print("=" * 108)

print("\nRead-only:")
print("- PROCESS_LOG.md was not modified.")
print("- Analysis package was not modified.")
print("- No Git operation was performed.")
