#!/usr/bin/env python3
"""
Best-Position Finder for a Wheeling System
===========================================
You give it:
  - a SYSTEM file (default: test_system.txt): a wheel/pattern expressed as
    POSITIONS (1..12), e.g.
        [[1,2,3,4,5,6], [1,2,3,7,8,9], ...]
    (the same position-based format used elsewhere in this project, and
    the same file the wheel-search scripts in this project write to), and
  - a POOL: your actual 12 real lottery numbers.

It tries assigning your real numbers to the system's 12 position slots in
every genuinely distinct way, and reports the assignments whose resulting
real-number tickets trigger the FEWEST "bad" numerological patterns:

    1. All six consecutive numbers
    2. Five consecutive numbers
    3. Four consecutive numbers
    4. Arithmetic sequence, fixed gap >= 2 (gap=1 is already patterns 1-3)
    5. All numbers in the same decade (1-9, 10-19, 20-29, 30-39, 40-49)
    6. All single-digit (1-9) OR all >= 40
    7. All multiples of 7
    8. All even OR all odd
    9. All numbers share a common factor of 3, 4, 5, or 6
    10. Symmetric (mirrors around 25, i.e. {50-n} == the ticket) or
        evenly spread across most of the 1-49 range
    11. Extreme sum (<=70 or >=230)

A ticket can trigger more than one pattern at once (e.g. 2-4-6-8-10-12 is
both "arithmetic gap 2" and "all even") -- each is counted separately, so
a system's total "badness" score is the sum of pattern-hits across all 6
tickets. Lower is better. Note: patterns 5, 6, 7, 10, 11 assume the
standard 1-49 lottery range; adjust the constants near the top of
check_patterns() if your pool comes from a different range.

WHY THIS IS TRACTABLE
----------------------
Naively, there are 12! (~479 million) ways to assign 12 numbers to 12
position slots -- too slow to brute-force in Python. But two positions
that always appear together in EXACTLY the same tickets (identical
"ticket-membership signature") are interchangeable: swapping the numbers
between them can never change any actual ticket's contents. This script
detects those equivalence classes automatically from the SYSTEM you give
it, and only enumerates one representative per class of otherwise-
identical outcomes -- so it tries every truly distinct result, just
without wasting time re-deriving the same one twice. For a system with
real structural symmetry (like the example above, which reduces to
369,600 distinct outcomes instead of 479 million), this makes exhaustive
search fast. For a system with little or no symmetry, the reduced count
can still be large; if it exceeds --max-exhaustive, the script falls
back to random sampling (clearly labeled as non-exhaustive in the output).

Per-candidate evaluation is also cheap: pattern results are precomputed
ONCE for every one of the C(12,6)=924 possible 6-number subsets of your
pool, so scoring a candidate assignment is just 6 dictionary lookups.

Each candidate's output also shows the FILLING ORDER used: which pool
number was placed into which position (1 through 12) to produce that
candidate's tickets -- not just the resulting tickets themselves.

Usage:
    python3 get_optimal_tickets_for_system.py
    python3 get_optimal_tickets_for_system.py --pool "3,7,12,15,19,22,26,31,35,38,44,47"
    python3 get_optimal_tickets_for_system.py --system-file my_system.txt
    python3 get_optimal_tickets_for_system.py --top 10 --max-exhaustive 2000000
"""

import argparse
import itertools
import random
from collections import defaultdict
from math import factorial

from system_io import load_system


# ---------------------------------------------------------------------------
# Pattern detection
# ---------------------------------------------------------------------------
def decade_bucket(n):
    """Standard 1-49 lottery decade buckets: 1-9, 10-19, 20-29, 30-39, 40-49."""
    return 0 if n <= 9 else n // 10


def check_patterns(ticket):
    """ticket: iterable of 6 distinct ints. Returns a list of matched pattern
    names (a ticket can match more than one)."""
    t = sorted(ticket)
    matched = []

    if t[5] - t[0] == 5:
        matched.append("Six consecutive")

    for combo in itertools.combinations(t, 5):
        if combo[4] - combo[0] == 4:
            matched.append("Five consecutive")
            break

    for combo in itertools.combinations(t, 4):
        if combo[3] - combo[0] == 3:
            matched.append("Four consecutive")
            break

    diffs = [t[i + 1] - t[i] for i in range(5)]
    if len(set(diffs)) == 1 and diffs[0] >= 2:
        matched.append(f"Arithmetic sequence (gap {diffs[0]})")

    buckets = {decade_bucket(n) for n in t}
    if len(buckets) == 1:
        matched.append("Same decade")

    if all(n <= 9 for n in t) or all(n >= 40 for n in t):
        matched.append("All single-digit or all >=40")

    if all(n % 7 == 0 for n in t):
        matched.append("All multiples of 7")

    if all(n % 2 == 0 for n in t) or all(n % 2 == 1 for n in t):
        matched.append("All even or all odd")

    for d in (3, 4, 5, 6):
        if all(n % d == 0 for n in t):
            matched.append(f"Common factor {d}")

    mirrored = {50 - n for n in t}
    if mirrored == set(t):
        matched.append("Symmetric (mirrors around 25)")
    else:
        avg_gap = (t[5] - t[0]) / 5 if t[5] != t[0] else 0
        if t[5] - t[0] >= 40 and all(abs(g - avg_gap) <= 2 for g in diffs):
            matched.append("Evenly spread across range")

    s = sum(t)
    if s <= 70 or s >= 230:
        matched.append(f"Extreme sum ({s})")

    return matched


# ---------------------------------------------------------------------------
# Position equivalence classes
# ---------------------------------------------------------------------------
def position_groups(system):
    """Group the system's positions by identical ticket-membership signature.
    Positions in the same group can have their assigned numbers swapped
    without changing any actual ticket -- so we only need to choose WHICH
    SET of numbers goes to each group, not which specific position within
    it gets which number."""
    n_positions = max(p for t in system for p in t)
    membership = {
        p: frozenset(i for i, t in enumerate(system) if p in t)
        for p in range(1, n_positions + 1)
    }
    groups = defaultdict(list)
    for p, sig in membership.items():
        groups[sig].append(p)
    return list(groups.values())


def multinomial_count(sizes, total=12):
    m = factorial(total)
    for s in sizes:
        m //= factorial(s)
    return m


# ---------------------------------------------------------------------------
# Enumeration
# ---------------------------------------------------------------------------
def enumerate_assignments(pool, group_sizes):
    """Yield lists of tuples: one tuple of assigned numbers per equivalence
    group, covering every way to partition pool into groups of the given
    sizes (order within a group doesn't matter -- see position_groups)."""
    def rec(remaining, idx):
        if idx == len(group_sizes):
            yield []
            return
        for combo in itertools.combinations(remaining, group_sizes[idx]):
            rest = [x for x in remaining if x not in combo]
            for tail in rec(rest, idx + 1):
                yield [combo] + tail
    yield from rec(list(pool), 0)


def sample_assignments(pool, group_sizes, n_samples, rnd):
    """Randomly sample partitions of pool into groups of the given sizes."""
    for _ in range(n_samples):
        shuffled = pool[:]
        rnd.shuffle(shuffled)
        groups = []
        idx = 0
        for s in group_sizes:
            groups.append(tuple(sorted(shuffled[idx:idx + s])))
            idx += s
        yield groups


def build_pattern_lookup(pool):
    """Precompute pattern results for every 6-number subset of pool."""
    lookup = {}
    for combo in itertools.combinations(pool, 6):
        matched = check_patterns(combo)
        lookup[frozenset(combo)] = (len(matched), matched)
    return lookup


def evaluate_assignment(system, groups, group_assignment, lookup):
    """groups: list of position-lists (equivalence classes, same order as
    group_assignment). Returns (total_score, ticket_results, pos_to_num)
    where pos_to_num maps each position (1..n) to the pool number placed
    there -- this is the "filling order" for this candidate.

    Each entry in ticket_results is (display_numbers, matched), where
    display_numbers preserves the POSITION ORDER as listed in that ticket's
    row of the system (e.g. system row [1,2,3,4,10,11] displays as
    [value_at_1, value_at_2, value_at_3, value_at_4, value_at_10, value_at_11])
    -- NOT sorted ascending. Pattern matching itself is still done on the
    sorted/set form internally, since the patterns are order-independent."""
    pos_to_num = {}
    for positions, numbers in zip(groups, group_assignment):
        for p, num in zip(positions, numbers):
            pos_to_num[p] = num

    total_score = 0
    ticket_results = []
    for ticket_positions in system:
        display_numbers = tuple(pos_to_num[p] for p in ticket_positions)
        lookup_key = frozenset(display_numbers)
        score, matched = lookup[lookup_key]
        total_score += score
        ticket_results.append((display_numbers, matched))
    return total_score, ticket_results, pos_to_num


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def prompt_for_pool():
    while True:
        raw = input("Enter your 12 pool numbers (comma or space separated): ").strip()
        parts = raw.replace(",", " ").split()
        try:
            nums = [int(x) for x in parts]
        except ValueError:
            print("  Please enter whole numbers only.")
            continue
        if len(nums) != 12:
            print(f"  Got {len(nums)} numbers, need exactly 12.")
            continue
        if len(set(nums)) != 12:
            print("  Numbers must be distinct.")
            continue
        return sorted(nums)


def format_fill_order(pos_to_num):
    """Position 1..n filling order, as an ordered list matching position index."""
    n = max(pos_to_num)
    return [pos_to_num[p] for p in range(1, n + 1)]


def format_report(system, top_candidates, pool, groups, search_info):
    lines = []
    lines.append("=" * 100)
    lines.append("BEST-POSITION FINDER REPORT")
    lines.append("=" * 100)
    lines.append(f"Pool: {pool}")
    lines.append(f"System ({len(system)} tickets, position-based):")
    for i, t in enumerate(system, 1):
        lines.append(f"  Row {i}: {t}")
    lines.append("")
    lines.append(f"Position equivalence classes detected: {groups}")
    lines.append(search_info)
    lines.append("")

    for rank, (score, ticket_results, pos_to_num) in enumerate(top_candidates, 1):
        lines.append("-" * 100)
        lines.append(f"CANDIDATE #{rank}  -- total badness score: {score}")
        lines.append("-" * 100)
        lines.append(f"  Filling order (position 1-12 -> number): {format_fill_order(pos_to_num)}")
        for i, (numbers, matched) in enumerate(ticket_results, 1):
            tag = f"  <-- {', '.join(matched)}" if matched else ""
            lines.append(f"  Ticket {i}: {list(numbers)}{tag}")
        lines.append("")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Fill a given system with a given 12-number pool; find the position "
                    "assignments that trigger the fewest numerological patterns."
    )
    parser.add_argument("--pool", type=str, default=None,
                         help="Comma or space separated 12 numbers. If omitted, you'll be prompted.")
    parser.add_argument("--system-file", type=str, default="test_system.txt",
                         help="Path to the position-based system file (default: test_system.txt)")
    parser.add_argument("--top", type=int, default=5, help="How many top candidates to report (default: 5)")
    parser.add_argument("--max-exhaustive", type=int, default=5_000_000,
                         help="Above this many distinct assignments, fall back to random sampling (default: 5,000,000)")
    parser.add_argument("--samples", type=int, default=300_000,
                         help="Number of random samples to use in the fallback mode (default: 300,000)")
    parser.add_argument("--seed", type=int, default=0, help="RNG seed for the sampling fallback (default: 0)")
    args = parser.parse_args()

    if args.pool:
        parts = args.pool.replace(",", " ").split()
        pool = sorted(int(x) for x in parts)
        if len(pool) != 12 or len(set(pool)) != 12:
            raise SystemExit(f"--pool must contain exactly 12 distinct numbers, got: {pool}")
    else:
        pool = prompt_for_pool()

    system = None
    try:
        system = load_system(args.system_file)
    except FileNotFoundError:
        raise SystemExit(f"System file not found: {args.system_file}")
    except (ValueError, SyntaxError) as e:
        raise SystemExit(f"Could not parse {args.system_file} as a list of ticket-lists: {e}")

    print(f"\nPool: {pool}")
    print(f"System file: {args.system_file}")
    print(f"System: {len(system)} tickets\n")

    groups = position_groups(system)
    group_sizes = [len(g) for g in groups]
    total_count = multinomial_count(group_sizes)
    print(f"Position equivalence classes: {groups}")
    print(f"-> {total_count:,} genuinely distinct position assignments to evaluate.\n")

    print("Precomputing pattern results for all 924 possible 6-number tickets from your pool...")
    lookup = build_pattern_lookup(pool)
    print("Done.\n")

    best = []  # list of (score, ticket_results, pos_to_num), sorted ascending, capped at args.top
    evaluated = 0

    if total_count <= args.max_exhaustive:
        search_info = f"Exhaustive search: all {total_count:,} distinct assignments evaluated."
        print(search_info)
        for assignment in enumerate_assignments(pool, group_sizes):
            score, ticket_results, pos_to_num = evaluate_assignment(system, groups, assignment, lookup)
            evaluated += 1
            best.append((score, ticket_results, pos_to_num))
            best.sort(key=lambda x: x[0])
            if len(best) > args.top:
                best.pop()
            if evaluated % 50_000 == 0:
                print(f"  ...{evaluated:,} / {total_count:,} evaluated, best so far: {best[0][0]}")
    else:
        search_info = (f"Search space ({total_count:,}) exceeds --max-exhaustive "
                        f"({args.max_exhaustive:,}) -- using {args.samples:,} random samples instead "
                        f"(NOT exhaustive).")
        print(search_info)
        rnd = random.Random(args.seed)
        for assignment in sample_assignments(pool, group_sizes, args.samples, rnd):
            score, ticket_results, pos_to_num = evaluate_assignment(system, groups, assignment, lookup)
            evaluated += 1
            best.append((score, ticket_results, pos_to_num))
            best.sort(key=lambda x: x[0])
            if len(best) > args.top:
                best.pop()
            if evaluated % 50_000 == 0:
                print(f"  ...{evaluated:,} / {args.samples:,} sampled, best so far: {best[0][0]}")

    print(f"\nEvaluated {evaluated:,} candidates.\n")
    print("=" * 100)
    print(f"TOP {len(best)} CANDIDATES (lowest total badness score)")
    print("=" * 100)
    for rank, (score, ticket_results, pos_to_num) in enumerate(best, 1):
        print(f"\nCandidate #{rank}  -- score: {score}")
        print(f"  Filling order (position 1-12 -> number): {format_fill_order(pos_to_num)}")
        for i, (numbers, matched) in enumerate(ticket_results, 1):
            tag = f"  <-- {', '.join(matched)}" if matched else ""
            print(f"  Ticket {i}: {list(numbers)}{tag}")

    report_text = format_report(system, best, pool, groups, search_info)
    with open("best_positions_report.txt", "w") as f:
        f.write(report_text)
    print("\nFull report written to best_positions_report.txt")


if __name__ == "__main__":
    main()
    