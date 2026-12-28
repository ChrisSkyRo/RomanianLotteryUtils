#!/usr/bin/env python3
"""Append draws newer than (or missing from) the latest date in the CSV."""
import csv
import os
from collections import Counter

import requests

from loto49_source import ARCHIVE_URL, USER_AGENT, parse_draws

CSV_FILE = "historical_data.csv"
HEADER = ["Date", "Num1", "Num2", "Num3", "Num4", "Num5", "Num6"]


def key(date, numbers):
    return date, tuple(sorted(int(n) for n in numbers))


def find_new_draws(existing, scraped):
    """Draws on or after the latest stored date that are not stored yet.
    Counts copies, so several draws on the same date are handled."""
    latest = max((date for date, _ in existing), default="")
    have = Counter(key(*d) for d in existing)
    new = []
    for date, numbers in sorted(scraped, key=lambda d: d[0]):
        if date < latest:
            continue
        if have[key(date, numbers)]:
            have[key(date, numbers)] -= 1
        else:
            new.append((date, numbers))
    return new


def main():
    existing = []
    if os.path.exists(CSV_FILE):
        with open(CSV_FILE, newline="", encoding="utf-8-sig") as f:
            existing = [(r["Date"], [r[c] for c in HEADER[1:]]) for r in csv.DictReader(f)]

    try:
        response = requests.get(ARCHIVE_URL, headers={"User-Agent": USER_AGENT}, timeout=15)
        response.raise_for_status()
    except requests.RequestException as e:
        raise SystemExit(f"Error fetching page: {e}")

    scraped = parse_draws(response.text)
    if not scraped:
        raise SystemExit("No draws found - has the page layout changed?")

    new = find_new_draws(existing, scraped)
    if not new:
        print("No new draws.")
        return

    needs_newline = False
    if os.path.exists(CSV_FILE) and os.path.getsize(CSV_FILE):
        with open(CSV_FILE, "rb") as f:
            f.seek(-1, os.SEEK_END)
            needs_newline = f.read() != b"\n"

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        if needs_newline:
            f.write("\n")
        writer = csv.writer(f, lineterminator="\n")
        if f.tell() == 0:
            writer.writerow(HEADER)
        for date, numbers in new:
            writer.writerow([date, *numbers])
            print(f"Added {date}: {numbers}")


if __name__ == "__main__":
    main()
