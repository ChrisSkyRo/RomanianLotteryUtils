"""
6/49 Lottery Pattern Analyzer
------------------------------
Reads a CSV of historical draws (columns: Date,Num1,Num2,Num3,Num4,Num5,Num6)
and checks each draw against 15 "rare-looking" patterns, then reports
the count and percentage of draws matching each one.

Usage:
    python check_historical_data_patterns.py historical_data.csv
"""

import csv
import sys
from collections import OrderedDict


# ---------- Helpers ----------

def decade_of(n):
    """Group numbers into decades: 1-9, 10-19, 20-29, 30-39, 40-49."""
    if 1 <= n <= 9:
        return 0
    return n // 10


def is_consecutive_run(nums):
    s = sorted(nums)
    return all(s[i + 1] - s[i] == 1 for i in range(len(s) - 1))


def has_consecutive_run_of_length(nums, run_length):
    """Check if there's a consecutive run of at least run_length numbers."""
    s = sorted(nums)
    current_run = 1
    max_run = 1
    
    for i in range(1, len(s)):
        if s[i] - s[i-1] == 1:
            current_run += 1
            max_run = max(max_run, current_run)
        else:
            current_run = 1
            
    return max_run >= run_length


def is_arithmetic_sequence(nums, min_step=2):
    """True if sorted numbers form an arithmetic sequence with a constant
    step >= min_step (step of 1 is just 'consecutive', handled separately)."""
    s = sorted(nums)
    step = s[1] - s[0]
    if step < min_step:
        return False
    return all(s[i + 1] - s[i] == step for i in range(len(s) - 1))


def all_same_decade(nums):
    decades = {decade_of(n) for n in nums}
    return len(decades) == 1


def all_single_digit(nums):
    return all(1 <= n <= 9 for n in nums)


def all_ge_40(nums):
    return all(n >= 40 for n in nums)


def is_multiples_of_7(nums):
    # The classic "7-14-21-28-35-42" style set: all numbers divisible by 7
    return all(n % 7 == 0 for n in nums)


def all_even(nums):
    return all(n % 2 == 0 for n in nums)


def all_odd(nums):
    return all(n % 2 == 1 for n in nums)


def forms_grid_line(nums, cols=7):
    """Very rough proxy for 'straight line on the play slip'.
    Classic 6/49 slips are arranged in a 7-column grid (1-7, 8-14, ...).
    Checks: all numbers in the same column (straight vertical line),
    or a perfect diagonal step of (cols - 1) or (cols + 1)."""
    s = sorted(nums)
    # Same column (n mod cols all equal)
    cols_mod = {((n - 1) % cols) for n in s}
    if len(cols_mod) == 1:
        return True
    # Diagonal: constant step of cols-1 or cols+1
    step = s[1] - s[0]
    if step in (cols - 1, cols + 1):
        if all(s[i + 1] - s[i] == step for i in range(len(s) - 1)):
            return True
    return False


def all_le_31(nums):
    return all(n <= 31 for n in nums)


def common_factor_multiples(nums, factors=(3, 4, 5, 6)):
    """All six numbers share a common multiple factor (other than 7,
    which is handled separately, and other than 1/2 which are their
    own categories)."""
    for f in factors:
        if all(n % f == 0 for n in nums):
            return True
    return False


def is_symmetric_spread(nums, tolerance=1):
    """Checks whether the sorted numbers are close to an evenly spaced
    spread across 1-49, e.g. 1,10,20,30,40,49 (gaps within `tolerance`
    of each other)."""
    s = sorted(nums)
    gaps = [s[i + 1] - s[i] for i in range(len(s) - 1)]
    return (max(gaps) - min(gaps)) <= tolerance


def extreme_sum(nums, low_thresh=70, high_thresh=230):
    """Flags sums in the extreme tails of the distribution.
    Min possible sum = 1+2+3+4+5+6 = 21, max = 44+45+46+47+48+49 = 279.
    Thresholds chosen well outside the typical ~100-200 'normal' range."""
    total = sum(nums)
    return total <= low_thresh or total >= high_thresh


# ---------- Pattern registry ----------
# Each pattern is (label, function(nums) -> bool)
# Pattern 12 (repeat position across draws) needs draw history, handled separately.

PATTERNS = OrderedDict([
    ("1. All six consecutive numbers", is_consecutive_run),
    ("2. Five consecutive numbers", lambda n: has_consecutive_run_of_length(n, 5) and not is_consecutive_run(n)),
    ("3. Four consecutive numbers", lambda n: has_consecutive_run_of_length(n, 4) and not has_consecutive_run_of_length(n, 5)),
    ("4. Three consecutive numbers", lambda n: has_consecutive_run_of_length(n, 3) and not has_consecutive_run_of_length(n, 4)),
    ("5. Arithmetic sequence (fixed gap >= 2)", is_arithmetic_sequence),
    ("6. All numbers in the same decade (e.g. 40-49)", all_same_decade),
    ("7. All single-digit (1-9) or all >= 40", lambda n: all_single_digit(n) or all_ge_40(n)),
    ("8. Multiples of 7 (e.g. 7-14-21-28-35-42)", is_multiples_of_7),
    ("9. All even OR all odd", lambda n: all_even(n) or all_odd(n)),
    ("10. Straight line / column on play slip (approx.)", forms_grid_line),
    ("11. All numbers <= 31 (birthday range)", all_le_31),
    ("12. Repeat position vs. previous draw", None),  # handled separately (needs history)
    ("13. All numbers share a common factor (3/4/5/6)", common_factor_multiples),
    ("14. Symmetric / evenly spaced spread across 1-49", is_symmetric_spread),
    ("15. Extreme sum (<=70 or >=230)", extreme_sum),
])


def load_draws(csv_path):
    draws = []
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        num_cols = [c for c in reader.fieldnames if c.lower().startswith("num")]
        for row in reader:
            try:
                nums = [int(row[c]) for c in num_cols]
            except (ValueError, KeyError):
                continue  # skip malformed rows
            if len(nums) != 6:
                continue
            draws.append({"date": row.get("Date", ""), "nums": nums})
    return draws


def check_repeat_position(draws):
    """Pattern 12: same number in the same position (Num1..Num6 column)
    as the immediately preceding draw."""
    count = 0
    for i in range(1, len(draws)):
        prev = draws[i - 1]["nums"]
        curr = draws[i]["nums"]
        if any(prev[j] == curr[j] for j in range(6)):
            count += 1
    return count


def analyze(draws):
    total = len(draws)
    results = OrderedDict()

    for label, func in PATTERNS.items():
        if func is None:
            continue  # pattern 12 handled separately
        matches = [d for d in draws if func(d["nums"])]
        results[label] = matches

    return results, total


def main():
    if len(sys.argv) < 2:
        csv_path = "historical_data.csv"
    else:
        csv_path = sys.argv[1]
    draws = load_draws(csv_path)
    total = len(draws)

    if total == 0:
        print("No valid draws found in the file.")
        sys.exit(1)

    print(f"Loaded {total} draws from {csv_path}\n")
    print(f"{'Pattern':<55}{'Count':>8}{'Percent':>12}")
    print("-" * 75)

    results, total = analyze(draws)

    # Regular patterns
    for label, matches in results.items():
        count = len(matches)
        pct = 100 * count / total
        print(f"{label:<55}{count:>8}{pct:>11.3f}%")

    # Pattern 12 (needs consecutive-draw comparison)
    rep_count = check_repeat_position(draws)
    rep_total = total - 1 if total > 1 else 1
    rep_pct = 100 * rep_count / rep_total
    print(f"{'12. Repeat position vs. previous draw':<55}{rep_count:>8}{rep_pct:>11.3f}%")

    print("-" * 75)
    print("\nNote: percentages are out of total draws (pattern 12 is out of")
    print("consecutive draw-pairs, since it compares each draw to the one before it).")

    # Optional: show a few example matches for context
    print("\nExample matches (first found for each non-empty pattern):")
    for label, matches in results.items():
        if matches:
            d = matches[0]
            print(f"  {label}: {d['date']} -> {sorted(d['nums'])}")


if __name__ == "__main__":
    main()
    