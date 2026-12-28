"""Shared randomized search for covering wheels.

`hits` maps each candidate ticket to the frozenset of pool subsets it covers;
`full` is the set of all subsets that must be covered.
"""
import random


def coverage(tickets, hits):
    covered = set()
    for tk in tickets:
        covered |= hits[tk]
    return covered


def greedy_fill(chosen, rnd, hits, full):
    """Greedily add the ticket covering the most still-uncovered subsets."""
    remaining = set(full) - coverage(chosen, hits)
    chosen = chosen[:]
    while remaining:
        best_gain, best_list = -1, []
        for tk in hits:
            gain = len(hits[tk] & remaining)
            if gain > best_gain:
                best_gain, best_list = gain, [tk]
            elif gain == best_gain:
                best_list.append(tk)
        pick = rnd.choice(best_list)
        chosen.append(pick)
        remaining -= hits[pick]
    return chosen


def shrink(tickets, rnd, hits, full):
    """Drop redundant tickets."""
    tickets = tickets[:]
    improved = True
    while improved:
        improved = False
        order = list(range(len(tickets)))
        rnd.shuffle(order)
        for i in order:
            trial = tickets[:i] + tickets[i + 1:]
            if len(coverage(trial, hits)) == len(full):
                tickets = trial
                improved = True
                break
    return tickets


def search(rnd, hits, full, restarts, iterations):
    """Greedy restarts, then destroy-and-repair local search."""
    best = None
    for _ in range(restarts):
        r2 = random.Random(rnd.randrange(1_000_000))
        sol = shrink(greedy_fill([], r2, hits, full), r2, hits, full)
        if best is None or len(sol) < len(best):
            best = sol

    no_improve = it = 0
    while no_improve < iterations and it < iterations * 5:
        it += 1
        remove_n = rnd.choice([1, 2, 3])
        tickets = best[:]
        rnd.shuffle(tickets)
        kept = tickets[:-remove_n] if remove_n < len(tickets) else []
        candidate = shrink(greedy_fill(kept, rnd, hits, full), rnd, hits, full)
        if len(candidate) < len(best):
            best, no_improve = candidate, 0
        else:
            no_improve += 1
    return best
