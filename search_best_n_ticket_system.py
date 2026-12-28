#!/usr/bin/env python3
"""
6/49 "3-if-4" Wheeling System Search & Optimizer
=================================================
Guarantee: if at least 4 of your 12 pool numbers are among the 6 drawn,
at least one of your tickets will match 3 or more of them (a Category
III or Category IV prize).

This is NOT the same as a full (12,6,4) covering design (which would
require every 4-subset to be fully CONTAINED in some ticket -- that
needs a proven-optimal 41 tickets [Krug, "The covering number C(12,6,4)
is 41", arXiv:2607.23766, July 2026]). The guarantee here only needs a
ticket to OVERLAP each 4-subset in 3+ points, which is a much weaker,
much cheaper condition -- this is standard lotto-wheel terminology,
often written "3 if 4".

How small can a 3-if-4 wheel for a 12-number pool get? There's no
off-the-shelf table for this exact case, so it was solved directly here:
  - A single 6-number ticket overlaps 135 of the 495 possible 4-subsets
    in 3+ points, so an arithmetic floor is ceil(495/135) = 4 tickets.
  - A dedicated local search over thousands of restarts never found a
    valid 5-ticket wheel (best attempts always left ~34 of the 495
    4-subsets uncovered), while 6-ticket wheels were found reliably and
    verified by brute force.
  - So 6 is used here as the practical target minimum. This is strong
    empirical evidence, not a formal proof, that 5 is infeasible.

Because the wheel is now tiny (around 6-7 tickets, not 15 or 41), you're
asked at startup for a target ticket count n (n must be at least the
practical minimum found for this guarantee, 6 -- see below). Records are
then tracked for exactly that ticket count. Three metrics are tracked:
    - lone   (minimize): chance of exactly ONE ticket winning (Cat III or
      Cat IV) when exactly 4 of the 12 pool numbers are drawn.
    - nowin3 (minimize): chance of ZERO tickets winning when exactly 3 of
      the 12 pool numbers are drawn (below the guarantee level, so this
      is no longer impossible, unlike at 4/5/6 drawn).
    - cat1   (maximize): chance of a Category I (6-match) prize when all
      6 winning numbers happen to land inside the pool. This equals
      ticket_count/924, so larger n always raises the ceiling on this.

This gives three report files, named using whatever n you enter, e.g.
for n=9:
    9_tickets_minimum_3_if_4_system_report.txt
    9_tickets_minimum_3_if_3_system_report.txt
    9_tickets_maximum_system_report.txt

No file is written per attempt -- only when a record is actually broken
on one of these three.

For n above the practical minimum, the base search still looks for the
smallest valid wheel it can find, then PADS it up to exactly n tickets
by greedily adding whichever remaining ticket eliminates the most
currently-lone-covered 4-subsets (i.e. padding is chosen to directly
help the "lone" metric, not just filler). If a particular run's base
solution can't be shrunk down to n tickets at all, that attempt is
skipped rather than forced.

Sequential, reproducible seeding (seed_start, seed_start+1, ...) is used
instead of OS randomness -- see the discussion in earlier versions of
this script for why a literal exhaustive enumeration and a purely
deterministic local search were both tried and rejected as impractical.
Duplicate wheels are still skipped via an exact-match guard.

Usage:
    python3 search_best_n_ticket_system.py
    python3 search_best_n_ticket_system.py --restarts 40 --iterations 400
    python3 search_best_n_ticket_system.py --max-attempts 500
    python3 search_best_n_ticket_system.py --seed-start 1000

You'll be prompted for n (the target ticket count) right after startup.

Press Ctrl+C at any time to stop; the best results found so far are
already saved on disk in the three report files named for your n.
"""

import argparse
import itertools
import random
import signal
import time
import os
from collections import defaultdict

from analysis import LottoWinningIndex
from wheeling import coverage, search

# ---------------------------------------------------------------------------
# Wheel generation: "3-if-4" guarantee
# ---------------------------------------------------------------------------
# A ticket (6-subset) "hits" a 4-subset Q of the pool if it overlaps Q in
# 3 or more points. We need every one of the C(12,4)=495 4-subsets hit by
# at least one ticket -- NOT full containment, just 3+ overlap.
POSITIONS = list(range(1, 13))
K = 6   # numbers per ticket (6/49 game)
Q = 4   # size of the pool-subset the guarantee is stated over
QUORUM = 3   # required overlap for a "hit" (this is the "3" in "3-if-4")

ALL_QUADS = list(itertools.combinations(POSITIONS, Q))
ALL_TICKETS = list(itertools.combinations(POSITIONS, K))
TICKET_HITS = {
    tk: frozenset(q for q in ALL_QUADS if len(set(tk) & set(q)) >= QUORUM)
    for tk in ALL_TICKETS
}
FULL = frozenset(ALL_QUADS)

PRACTICAL_MIN_TARGET = 6  # practical target; see module docstring


def pad_to_size(wheel, target_n, rnd):
    """Grow a valid wheel to exactly target_n tickets by greedily adding
    tickets that most reduce the number of 4-subsets currently covered by
    only ONE ticket (i.e. tickets chosen to directly help the lone-winner
    metric, not just random padding)."""
    wheel = wheel[:]
    while len(wheel) < target_n:
        cover_count = defaultdict(int)
        for tk in wheel:
            for q in TICKET_HITS[tk]:
                cover_count[q] += 1
        lone_quads = {q for q, c in cover_count.items() if c == 1}
        in_wheel = set(wheel)
        candidates = [tk for tk in ALL_TICKETS if tk not in in_wheel]
        best_gain, best_list = -1, []
        for tk in candidates:
            g = len(TICKET_HITS[tk] & lone_quads)
            if g > best_gain:
                best_gain, best_list = g, [tk]
            elif g == best_gain:
                best_list.append(tk)
        wheel.append(rnd.choice(best_list))
    return wheel


def find_wheel(target_n, restarts, iterations, rnd):
    """Search for a valid 3-if-4 wheel with exactly target_n tickets.
    Returns a sorted list of sorted ticket tuples, or None if target_n is
    smaller than the smallest valid wheel this search could find (i.e.
    target_n is likely infeasible)."""
    best = search(rnd, TICKET_HITS, FULL, restarts, iterations)

    if len(best) > target_n:
        return None  # this base solution can't be shrunk down to target_n
    if len(best) < target_n:
        best = pad_to_size(best, target_n, rnd)
    return sorted(tuple(sorted(tk)) for tk in best)


def verify_wheel(wheel):
    """Brute-force check that the guarantee actually holds (belt and braces)."""
    return len(coverage(wheel, TICKET_HITS)) == len(FULL)


# ---------------------------------------------------------------------------
# Search loop
# ---------------------------------------------------------------------------
STOP = False


def _handle_sigint(signum, frame):
    global STOP
    if STOP:
        raise SystemExit(1)
    STOP = True
    print("\n\n[!] Stop requested - finishing current attempt, then exiting "
          "(press Ctrl+C again to force-quit)...\n")


def prompt_for_n(natural_min=6):
    """Ask the user for the target ticket count, validating against the
    empirically-found practical minimum."""
    while True:
        raw = input(f"Enter target number of tickets (n, minimum {natural_min}): ").strip()
        try:
            n = int(raw)
        except ValueError:
            print("  Please enter a whole number.")
            continue
        if n < natural_min:
            print(f"  n={n} is below the practical minimum of {natural_min} tickets found for this "
                  f"3-if-4 guarantee (see script docstring) -- it's very unlikely to be feasible. "
                  f"Please enter {natural_min} or higher.")
            continue
        return n


def main():
    signal.signal(signal.SIGINT, _handle_sigint)

    parser = argparse.ArgumentParser(
        description="Search for the best n-ticket 3-if-4 wheeling system for a 12-number pool."
    )
    parser.add_argument("--restarts", type=int, default=25,
                         help="Greedy restarts per wheel generation (default: 25)")
    parser.add_argument("--iterations", type=int, default=300,
                         help="Local-search iterations per wheel generation (default: 300)")
    parser.add_argument("--max-attempts", type=int, default=0,
                         help="Stop after N attempts (0 = unlimited, run until Ctrl+C)")
    parser.add_argument("--seed-start", type=int, default=0,
                         help="First seed in the sequential seed counter (default: 0)")
    args = parser.parse_args()

    n = prompt_for_n(natural_min=PRACTICAL_MIN_TARGET)

    # Create the directory structure: best_n_systems/n/
    output_dir = os.path.join("best_n_systems", str(n))
    os.makedirs(output_dir, exist_ok=True)

    # Tracked records for this ticket count: three metrics, each with its
    # own file and its own better-than direction.
    TRACKED = {
        'lone':   (os.path.join(output_dir, f"{n}_tickets_minimum_3_if_4_system_report.txt"), "min"),
        'nowin3': (os.path.join(output_dir, f"{n}_tickets_minimum_3_if_3_system_report.txt"), "min"),
        'cat1':   (os.path.join(output_dir, f"{n}_tickets_maximum_system_report.txt"), "max"),
    }
    best = {'lone': None, 'nowin3': None, 'cat1': None}

    seen_wheels = set()
    attempt = 0
    skipped_infeasible = 0

    print("=" * 100)
    print(f"6/49 \"3-IF-4\" WHEELING SYSTEM SEARCH -- n = {n} tickets")
    print("=" * 100)
    print("Guarantee (built into every generated wheel): if at least 4 of your 12 pool")
    print("numbers are among the 6 drawn, at least one ticket matches 3+ numbers.")
    print(f"Wheels below n={n} tickets are padded up (greedily, targeting the lone-winner")
    print("metric) to exactly n tickets; wheels that can't be shrunk down to n are skipped.")
    print(f"Reports will be saved to: {output_dir}/")
    print("Tracking records for this ticket count:")
    for key, (fname, direction) in TRACKED.items():
        print(f"  {os.path.basename(fname)}  ({direction})")
    print("Deterministic, reproducible sequential seeds -- no OS randomness.")
    print("Press Ctrl+C at any time to stop.\n")

    start_time = time.time()

    while not STOP:
        if args.max_attempts and attempt >= args.max_attempts:
            print(f"\nReached max attempts ({args.max_attempts}). Stopping.")
            break

        attempt += 1
        seed = args.seed_start + attempt - 1
        rnd = random.Random(seed)
        wheel = find_wheel(n, args.restarts, args.iterations, rnd)

        if wheel is None:
            skipped_infeasible += 1
            print(f"[{attempt:>6}] seed={seed:>8}  skipped (base solution needed more than n={n} tickets)")
            continue

        if not verify_wheel(wheel):
            print(f"[{attempt:>6}] seed={seed:>8}  INVALID WHEEL PRODUCED - skipping (this is a bug if it ever prints)")
            continue

        key = tuple(tuple(tk) for tk in wheel)
        if key in seen_wheels:
            continue
        seen_wheels.add(key)

        analyzer = LottoWinningIndex(wheel)
        report_text, lone_pct, nowin3_pct, cat1_pct = analyzer.build_report(attempt=attempt, guarantee="3-if-4")
        values = {'lone': lone_pct, 'nowin3': nowin3_pct, 'cat1': cat1_pct}

        markers = []
        for metric_key, val in values.items():
            fname, direction = TRACKED[metric_key]
            cur = best[metric_key]
            is_better = cur is None or (val < cur if direction == "min" else val > cur)
            if is_better:
                best[metric_key] = val
                with open(fname, "w") as f:
                    f.write(report_text)
                markers.append(f"NEW {metric_key}")

        marker_str = f"  <-- {', '.join(markers)}" if markers else ""
        print(f"[{attempt:>6}] seed={seed:>8}  tickets={len(wheel):>3}  unique={len(seen_wheels):>6}  "
              f"lone@4={lone_pct:7.4f}%  nowin@3={nowin3_pct:7.4f}%  Cat-I={cat1_pct:6.4f}%{marker_str}")

    elapsed = time.time() - start_time
    print("\n" + "=" * 100)
    print("SEARCH FINISHED")
    print("=" * 100)
    print(f"Attempts: {attempt}   Unique wheels evaluated: {len(seen_wheels)}   "
          f"Skipped as infeasible: {skipped_infeasible}   Elapsed: {elapsed:.1f}s")
    print(f"Reports saved in: {output_dir}/")
    any_found = False
    for metric_key, (fname, direction) in TRACKED.items():
        val = best[metric_key]
        if val is not None:
            any_found = True
            print(f"  {os.path.basename(fname)}: {val:.4f}%")
    if not any_found:
        print(f"No valid {n}-ticket wheel was evaluated.")


if __name__ == "__main__":
    main()
    