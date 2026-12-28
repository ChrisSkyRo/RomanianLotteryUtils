# Romanian Lottery Utils

**English** | [Română](README.ro.md)

A Python toolkit for analyzing the Romanian 6/49 lottery and building budget-conscious wheeling systems. It covers the whole workflow:

- **Data collection:** gathers and cross-checks 2000+ historical draws from multiple sources (HTML, PDF and web scraping)
- **Statistics:** number frequencies, position gaps, odd/even balance and pattern analysis
- **Wheeling systems:** designs reduced systems with verified guarantees and fills them with your chosen numbers
- **Winning index:** calculates exactly how a system performs for 3 to 6 matching pool numbers

> **Before you play:** I don't encourage playing the lottery. If you can't stop, or a loved one is struggling, this is not a magic solution. It is only meant to lower the financial strain by helping you play in a controlled way, with a fixed budget. Draws are random, and on average you still lose money.

## Setup

```bash
pip install -r requirements.txt
```

Run every script from the project folder; file paths are relative.

## Data

| File | Role |
|---|---|
| `historical_loto_data/source1.html`, `source2.pdf` | original sources |
| `historical_loto_numbers.txt` | the two originals merged (`DD.MM.YYYY: n n n n n n`) |
| `historical_data.csv` | main dataset, first built from loto49.ro (`Date,Num1..Num6`) |
| `missing_draws.txt` | gaps found and filled in by hand |

| Script | Does |
|---|---|
| `get_historical_data.py` | parses the HTML and PDF into the TXT (PDF used only for dates before the HTML starts) |
| `loto_scraper.py` | builds the CSV from loto49.ro; rebuilds it, backing up the old file first |
| `compare_sources.py` | reports differences between CSV and TXT |
| `add_latest_draws.py` | **routine update:** appends new draws to the CSV |

Both rebuild scripts overwrite their output, so manual edits are not carried over. `loto_scraper.py` saves a timestamped copy of the old CSV (`historical_data_backup_*.csv`); `get_historical_data.py` makes no backup of the TXT.

## Analysis

| Script | Does |
|---|---|
| `get_loto_statistics.py` | writes `loto_statistics.txt`, then opens an interactive query menu |
| `check_historical_data_patterns.py [csv]` | how often "rare-looking" patterns occurred |

## Wheeling systems

A system is written in **positions 1-12**, not lottery numbers, and is read from `test_system.txt`:

```
[[1, 2, 3, 4, 5, 6],
 [1, 2, 3, 7, 8, 9]]
```

| Script | Does |
|---|---|
| `reduced_system.py` | generates a "3 if 3" wheel (15 tickets, the known minimum); copy the output into `test_system.txt` |
| `search_best_n_ticket_system.py` | searches "3 if 4" wheels with n ≥ 6 tickets; reports go to `best_n_systems/n/`. Stop with Ctrl+C |
| `winning_index.py [file]` | winning table for a system, saved in `reports/` |
| `fill_system.py` | replaces positions with your 12 numbers |
| `get_optimal_tickets_for_system.py` | finds the number placement with the fewest patterns (`--pool`, `--top`) |

"3 if 4" means: if at least 4 of your 12 numbers are drawn, at least one ticket matches at least 3.

Typical flow: put a system in `test_system.txt` → check it with `winning_index.py` → place your numbers with `get_optimal_tickets_for_system.py`.

## Shared modules

`wheeling.py` (search), `analysis.py` (winning tables), `system_io.py` (system files), `loto49_source.py` (website parsing).

## Known limitations

- In the wheel search, the "maximum" (Category I) report is uninformative: for a fixed n it is always n/924.
- The website parser depends on loto49.ro's current HTML layout.

## Conclusion

Based on my research, the best way to play with a pool of 12 numbers is a **6-ticket "3 if 4" system**. It was the smallest system I found that keeps this guarantee, so it limits the cost while retaining a generous pool.

The guarantee applies only when at least 4 of your 12 numbers are drawn, which happens in about 1 of every 39 draws (2.6%), and the prize may not cover the cost of the 6 tickets.
