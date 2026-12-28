"""Winning-index analysis of a 12-position system."""
import itertools
from collections import defaultdict
from datetime import datetime


class LottoWinningIndex:
    def __init__(self, pattern):
        """pattern: list of 6-length lists/tuples of positions (1-12)."""
        self.pattern = pattern
        self.tickets = [set(row) for row in pattern]
        self._combination_cache = {}

    def get_all_combinations(self, k):
        if k not in self._combination_cache:
            self._combination_cache[k] = list(itertools.combinations(range(1, 13), k))
        return self._combination_cache[k]

    def analyze_scenario(self, num_drawn):
        """Analyze a scenario where exactly 'num_drawn' pool positions are winning."""
        all_combinations = self.get_all_combinations(num_drawn)
        total_cases = len(all_combinations)

        prize_distribution = {'Cat I': 0, 'Cat II': 0, 'Cat III': 0, 'Cat IV': 0, 'No prize': 0}
        detailed_prizes = defaultdict(int)
        no_prize_configs = []

        for combo in all_combinations:
            drawn_set = set(combo)
            ticket_matches = [len(drawn_set & t) for t in self.tickets if len(drawn_set & t) >= 3]

            prize_counts = {'Cat I': 0, 'Cat II': 0, 'Cat III': 0, 'Cat IV': 0}
            for m in ticket_matches:
                if m == 6:
                    prize_counts['Cat I'] += 1
                elif m == 5:
                    prize_counts['Cat II'] += 1
                elif m == 4:
                    prize_counts['Cat III'] += 1
                elif m == 3:
                    prize_counts['Cat IV'] += 1

            if prize_counts['Cat I'] > 0:
                prize_distribution['Cat I'] += 1
            elif prize_counts['Cat II'] > 0:
                prize_distribution['Cat II'] += 1
            elif prize_counts['Cat III'] > 0:
                prize_distribution['Cat III'] += 1
            elif prize_counts['Cat IV'] > 0:
                prize_distribution['Cat IV'] += 1
            else:
                prize_distribution['No prize'] += 1
                no_prize_configs.append(combo)

            key = (prize_counts['Cat I'], prize_counts['Cat II'],
                   prize_counts['Cat III'], prize_counts['Cat IV'])
            detailed_prizes[key] += 1

        return {
            'total_cases': total_cases,
            'prize_distribution': prize_distribution,
            'detailed_prizes': detailed_prizes,
            'no_prize_configs': no_prize_configs,
        }

    def build_report(self, attempt=None, guarantee=None):
        """Build the full human-readable report text.
        Returns (text, lone_winner_pct, no_win_3_pct, cat1_pct)."""
        scenarios = {nd: self.analyze_scenario(nd) for nd in [6, 5, 4, 3]}

        # At num_drawn=4 (the guarantee level), the only possible winning
        # categories are Cat III (m=4) or Cat IV (m=3) -- a "lone winner"
        # case is one where exactly one ticket wins, via EITHER category.
        s4 = scenarios[4]
        lone_winner_count = (s4['detailed_prizes'].get((0, 0, 1, 0), 0)
                              + s4['detailed_prizes'].get((0, 0, 0, 1), 0))
        lone_winner_total = s4['total_cases']
        lone_winner_pct = lone_winner_count / lone_winner_total * 100

        # At num_drawn=3 (below the guarantee level), a "no win" case is
        # one where zero tickets match 3+ -- this is no longer guaranteed
        # impossible, so it's worth minimizing directly.
        s3 = scenarios[3]
        no_win_3_count = s3['prize_distribution']['No prize']
        no_win_3_total = s3['total_cases']
        no_win_3_pct = no_win_3_count / no_win_3_total * 100

        cat1_count = scenarios[6]['prize_distribution']['Cat I']
        cat1_total = scenarios[6]['total_cases']
        cat1_pct = cat1_count / cat1_total * 100

        lines = []
        lines.append("=" * 100)
        lines.append(f"SYSTEM: {len(self.tickets)} TICKETS FROM 12 NUMBERS"
                     + (f" ({guarantee} guarantee)" if guarantee else ""))
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        if attempt is not None:
            lines.append(f"Attempt #: {attempt}")
        lines.append("=" * 100)
        lines.append("")
        lines.append(f"Total tickets: {len(self.tickets)}")
        lines.append("Total possible combinations: C(12,6) = 924")
        lines.append("")
        lines.append("PATTERN:")
        lines.append("-" * 60)
        for i, row in enumerate(self.pattern, 1):
            lines.append(f"Row {i:>2}: {list(row)}")
        lines.append("")

        lines.append("=" * 100)
        lines.append("WINNING INDEX TABLE")
        lines.append("=" * 100)
        lines.append(f"{'Numbers from':<15} {'Number of winning tickets in category':<50} {'Cases':<12} {'%':<8}")
        lines.append(f"{'system drawn':<15} {'I':<8} {'II':<8} {'III':<8} {'IV':<8} {'':<12} {'':<12} {'':<8}")
        lines.append("-" * 100)

        for num_drawn in [6, 5, 4, 3]:
            scenario = scenarios[num_drawn]
            total = scenario['total_cases']
            detailed = scenario['detailed_prizes']
            no_prize = scenario['prize_distribution']['No prize']
            no_prize_pct = no_prize / total * 100
            sorted_details = sorted(detailed.items(),
                                     key=lambda x: (-x[0][0], -x[0][1], -x[0][2], -x[0][3]))

            first_row = True
            for (i_c, ii_c, iii_c, iv_c), count in sorted_details:
                if i_c == 0 and ii_c == 0 and iii_c == 0 and iv_c == 0:
                    continue
                pct = count / total * 100
                label = f"{num_drawn:<15}" if first_row else f"{'':<15} {'or':<4}"
                first_row = False
                lines.append(f"{label} {i_c:>5}   {ii_c:>5}   {iii_c:>5}   {iv_c:>5}       {count:>8}   {pct:>7.2f}")

            if no_prize > 0:
                lines.append(f"{'':<15} {'or':<4} {'0':>3}   {'0':>3}   {'0':>3}   {'0':>3}       {no_prize:>8}   {no_prize_pct:>7.2f}")
            lines.append("-" * 100)

        lines.append("")
        lines.append("=" * 100)
        lines.append("OPTIMIZATION METRICS")
        lines.append("=" * 100)
        lines.append(f"Ticket count: {len(self.tickets)}")
        lines.append("")
        lines.append("MINIMIZE (3-if-4) - chance of exactly ONE ticket winning (Cat III or")
        lines.append("Cat IV) when exactly 4 of your 12 pool numbers are among the 6 drawn")
        lines.append("(lower is better: it means more 4-hit cases pay out through 2+ tickets")
        lines.append("instead of just 1):")
        lines.append(f"  {lone_winner_count} / {lone_winner_total} cases = {lone_winner_pct:.4f}%")
        lines.append("")
        lines.append("MINIMIZE (3-if-3) - chance of ZERO tickets winning when exactly 3 of")
        lines.append("your 12 pool numbers are among the 6 drawn (below the guarantee level,")
        lines.append("so this is no longer impossible -- lower is better):")
        lines.append(f"  {no_win_3_count} / {no_win_3_total} cases = {no_win_3_pct:.4f}%")
        lines.append("")
        lines.append("MAXIMIZE - chance of a Category I (6-match) prize when all 6 winning")
        lines.append("numbers happen to fall inside your 12-number pool:")
        lines.append(f"  {cat1_count} / {cat1_total} cases = {cat1_pct:.4f}%")
        lines.append("  (This equals ticket_count/924, so it rises slightly with more tickets.)")
        lines.append("")

        lines.append("=" * 100)
        lines.append("NO-PRIZE CONFIGURATIONS (cases where 0 tickets match 3+ numbers)")
        lines.append("=" * 100)
        for num_drawn in [6, 5, 4, 3]:
            scenario = scenarios[num_drawn]
            total = scenario['total_cases']
            no_prize = scenario['prize_distribution']['No prize']
            no_prize_configs = scenario['no_prize_configs']
            if no_prize == 0:
                lines.append(f"\n{num_drawn} numbers drawn: ALL {total} cases have at least one prize! [OK]")
                continue
            pct = no_prize / total * 100
            lines.append(f"\n{num_drawn} numbers drawn:")
            lines.append(f"  Total cases: {total}")
            lines.append(f"  No-prize cases: {no_prize} ({pct:.2f}%)")
            sample_size = min(20, len(no_prize_configs))
            lines.append("  Sample of no-prize configurations (showing first 20):")
            for i, config in enumerate(no_prize_configs[:sample_size], 1):
                config_str = ' '.join(f'{n:2d}' for n in sorted(config))
                lines.append(f"    {i:>3}. {config_str}")
            if len(no_prize_configs) > sample_size:
                lines.append(f"    ... and {len(no_prize_configs) - sample_size} more configurations")
            lines.append("-" * 100)

        return "\n".join(lines), lone_winner_pct, no_win_3_pct, cat1_pct
