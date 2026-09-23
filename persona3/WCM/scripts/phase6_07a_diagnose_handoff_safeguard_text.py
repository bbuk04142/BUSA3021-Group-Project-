from pathlib import Path

path = Path(
    "persona3/WCM/analysis_package/"
    "WCM_Team_Analysis_Handoff_Log.md"
)

text = path.read_text(encoding="utf-8")

print("=" * 108)
print("WCM PHASE 6 - STEP 07A")
print("HANDOFF SAFEGUARD TEXT DIAGNOSIS")
print("=" * 108)

print("\n[1] LINES CONTAINING '339'")

lines_339 = [
    line
    for line in text.splitlines()
    if "339" in line
]

for line in lines_339:
    print(repr(line))

print(f"\nLines found: {len(lines_339)}")

print("\n[2] TOP 339 SEARCH VARIANTS")

variants = [
    'not be interpreted as a WCM “Top 339” ranking',
    'not be interpreted as a WCM "Top 339" ranking',
    'Top 339',
    'Top 339 ranking',
]

for phrase in variants:
    print(f"{repr(phrase)} -> {phrase in text}")

print("\n[3] CHARACTER INSPECTION")

for line in lines_339:
    if "Top 339" in line:
        print("Actual line:")
        print(line)

        print("\nrepr:")
        print(repr(line))

        print("\nUnicode code points:")
        for char in line:
            if char in ['"', "'", "“", "”", "‘", "’"]:
                print(
                    f"{repr(char)} -> U+{ord(char):04X}"
                )

print("\n" + "=" * 108)
print("PHASE 6 STEP 07A DIAGNOSIS COMPLETE")
print("=" * 108)

print("\nRead-only:")
print("- Handoff guide was not modified.")
print("- Master CSV was not modified.")
print("- PROCESS_LOG.md was not modified.")
