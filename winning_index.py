#!/usr/bin/env python3
"""Print and save the winning-index table for a system file."""
import os
import sys
from datetime import datetime

from analysis import LottoWinningIndex
from system_io import load_system


def main():
    filename = sys.argv[1] if len(sys.argv) > 1 else "test_system.txt"
    try:
        system = load_system(filename)
    except (OSError, ValueError) as e:
        sys.exit(f"Could not load {filename}: {e}")

    report = LottoWinningIndex(system).build_report()[0]
    print(report)

    os.makedirs("reports", exist_ok=True)
    path = os.path.join("reports", f"winning_index_{datetime.now():%Y%m%d_%H%M%S}.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(report)
    print(f"\nSaved to {path}")


if __name__ == "__main__":
    main()
