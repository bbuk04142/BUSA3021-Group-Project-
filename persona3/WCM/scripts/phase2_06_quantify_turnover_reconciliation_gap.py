from decimal import Decimal

published_total = Decimal("2788.66")
reconstructed_total = Decimal("2787.05")
record_count = 300

display_precision = Decimal("0.01")
max_rounding_error_per_record = display_precision / Decimal("2")
max_total_rounding_error = (
    max_rounding_error_per_record * record_count
)

difference = published_total - reconstructed_total
absolute_difference = abs(difference)

print("=" * 88)
print("WCM PHASE 2 - STEP 06 - QUANTIFY TURNOVER RECONCILIATION GAP")
print("=" * 88)

print("\n[1] OBSERVED VALUES")
print(f"Published Top 300 total (USD bn): {published_total}")
print(f"Reconstructed displayed-value total (USD bn): {reconstructed_total}")
print(f"Number of records: {record_count}")

print("\n[2] RECONCILIATION GAP")
print(f"Difference (USD bn): {difference}")
print(f"Absolute difference (USD bn): {absolute_difference}")

print("\n[3] TWO-DECIMAL ROUNDING BOUND")
print(f"Display precision (USD bn): {display_precision}")
print(
    "Maximum rounding error per record under ordinary "
    f"nearest rounding (USD bn): {max_rounding_error_per_record}"
)
print(
    "Maximum theoretical cumulative rounding error "
    f"for {record_count} records (USD bn): {max_total_rounding_error}"
)

print("\n[4] DIAGNOSTIC RESULT")

if absolute_difference <= max_total_rounding_error:
    print("RESULT: WITHIN SIMPLE ROUNDING BOUND")
    print(
        "The observed gap could be explained by ordinary "
        "two-decimal rounding alone."
    )
else:
    excess = absolute_difference - max_total_rounding_error

    print("RESULT: EXCEEDS SIMPLE ROUNDING BOUND")
    print(
        "The observed gap is larger than the maximum simple "
        "two-decimal rounding bound."
    )
    print(f"Amount above bound (USD bn): {excess}")
    print(
        "Do not classify the discrepancy as a rounding-only "
        "effect without further source investigation."
    )

print("\n" + "=" * 88)
print("PHASE 2 - STEP 06 DIAGNOSTIC COMPLETE")
print("=" * 88)
print("No PDF, extraction data, or CSV was modified.")
