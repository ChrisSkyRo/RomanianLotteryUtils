"""
6/49 Wheeling System Generator (position-based, interactive)
--------------------------------------------------------------
Guarantees: if at least 3 of your 12 chosen pool numbers are among the
6 winning numbers drawn, at least one of your tickets will match 3+ numbers.

This is a (12, 6, 3) covering design: every possible group of 3 positions
in your 12-number pool appears together in at least one ticket.

Output format: each ticket lists POSITIONS (1-12) within your pool, not
actual lottery numbers. Position 1 = the 1st number in your pool, position
2 = the 2nd, etc. Map the positions back to your own 12 numbers afterward.

Mathematical note: it has been formally proven (Gordon, Patashnik & Petro,
"Minimum (12,6,3) Covers") that the smallest possible number of tickets
for this guarantee is 15. No wheel with fewer than 15 tickets can achieve
full 3-if-3 coverage for a 12-number pool - 15 is optimal, not just "good".

Usage:
    Run the script. It generates a 15-ticket position-based wheel, prints
    and verifies it, then asks if you want to generate another one (a
    different valid 15-ticket wheel, using a new random search) - keep
    saying Y to see alternatives, or n to stop.
"""

import itertools
import random

from wheeling import coverage, search

POSITIONS = list(range(1, 13))
K = 6   # numbers per ticket (6/49 game)
T = 3   # guarantee level: any 3 pool positions must share a ticket

ALL_TRIPLES = list(itertools.combinations(POSITIONS, T))
ALL_TICKETS = list(itertools.combinations(POSITIONS, K))
ticket_triples = {tk: frozenset(itertools.combinations(tk, T)) for tk in ALL_TICKETS}
FULL = frozenset(ALL_TRIPLES)


def find_wheel(restarts=300, iterations=4000, seed=None):
    return search(random.Random(seed), ticket_triples, FULL, restarts, iterations)


def print_wheel():
    wheel = find_wheel()
    wheel_sorted = sorted(sorted(tk) for tk in wheel)

    print(f"\nTickets needed: {len(wheel_sorted)}\n")
    print("[")
    for tk in wheel_sorted:
        print(f"    {tk},")
    print("]")

    ok = len(coverage(wheel, ticket_triples)) == len(FULL)
    print(f"\nVerification: all {len(FULL)} triplets covered -> {ok}")


if __name__ == "__main__":
    while True:
        print_wheel()
        answer = input("\nGenerate another wheel? (Y/n): ").strip().lower()
        if answer == "n":
            break
        