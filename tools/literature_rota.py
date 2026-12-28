"""Which problems get their literature search today (Serge, 29 December 2026).

Every problem is searched once in 30 days. Its day is fixed by a hash of its id:

    value(problem) = SHA-256(problem id, UTF-8), read as a big-endian integer, mod 30
    value(date)    = (days from 29 December 2026 to the date) mod 30, dates in Sydney

A problem is due on the dates that have its value: value 0 on 29 December 2026, value 1 on
30 December, ..., value 29 on 27 January 2027, value 0 again on 28 January. A new problem
needs no registration. The id is the file name in data/problems/, which stays the same when
the displayed name is reworded. What the search covers: docs/literature-search.md.

    python tools/literature_rota.py                    # due today (Sydney)
    python tools/literature_rota.py --date 2027-01-05  # due on another day
    python tools/literature_rota.py --all              # every problem with its value

Uses only the standard library.
"""

from __future__ import annotations

import argparse
import hashlib
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
CYCLE = 30
DAY_ZERO = date(2026, 12, 29)


def problem_value(problem_id: str) -> int:
    return int.from_bytes(hashlib.sha256(problem_id.encode("utf-8")).digest(), "big") % CYCLE


def date_value(day: date) -> int:
    return (day - DAY_ZERO).days % CYCLE


def problem_ids(data_dir: Path) -> list[str]:
    return sorted(path.stem for path in (data_dir / "problems").glob("*.yaml"))


def due(day: date, data_dir: Path) -> list[str]:
    return [p for p in problem_ids(data_dir) if problem_value(p) == date_value(day)]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Problems due for a literature search.")
    parser.add_argument("--date", type=date.fromisoformat, default=None,
                        help="YYYY-MM-DD (default: today in Sydney)")
    parser.add_argument("--all", action="store_true", help="list every problem with its value")
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    args = parser.parse_args(argv)
    if args.all:
        for value, problem in sorted((problem_value(p), p) for p in problem_ids(args.data)):
            print(f"{value:2d} {problem}")
        return 0
    day = args.date or datetime.now(ZoneInfo("Australia/Sydney")).date()
    problems = due(day, args.data)
    print(f"{day.isoformat()}: value {date_value(day)}, {len(problems)} problem(s)")
    for problem in problems:
        print(problem)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
