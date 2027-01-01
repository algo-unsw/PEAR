"""Venues PEAR's references appear in, most frequent first (Serge, 1 January 2027).

The weekly checks of the daily run use this list: on Saturdays the conferences (accepted papers and
proceedings), on Sundays the journals still publishing (latest issues). See docs/literature-search.md.

    python tools/venues.py [--journals | --conferences] [--top N]
"""

from __future__ import annotations

import argparse
import re
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]

# conference series: acronym -> patterns in the venue text (the acronym in parentheses is enough)
ALIASES = {"IWPEC": "IPEC", "STOC": "STOC", "FOCS": "FOCS"}
SERIES_WORDS = {
    "Symposium on Discrete Algorithms": "SODA",
    "Symposium on Theory of Computing": "STOC",
    "Foundations of Computer Science": "FOCS",
    "European Symposium on Algorithms": "ESA",
    "Algorithms – ESA": "ESA",
    "Automata, Languages": "ICALP",
    "Theoretical Aspects of Computer Science": "STACS",
    "Mathematical Foundations of Computer Science": "MFCS",
    "Parameterized and Exact Computation": "IPEC",
    "Graph-Theoretic Concepts": "WG",
    "SWAT": "SWAT",
    "Computing and Combinatorics": "COCOON",
    "Computer Science – Theory and Applications": "CSR",
    "AAAI": "AAAI",
}


def journal_name(venue: str) -> str:
    """'Algorithmica 81(3), pp. 917–966' -> 'Algorithmica'."""
    name = re.split(r"\s+\d|,", venue, maxsplit=1)[0].strip()
    return name


def conference_series(venue: str) -> str:
    """The series acronym: the last parenthesised acronym, a known series name, or the first word."""
    for words in ("AAAI",):
        if words in venue:
            return words
    with_year = re.findall(r"\(([A-Z][A-Za-z]*)[- ]?\d{4}", venue)
    if with_year:
        return ALIASES.get(with_year[-1], with_year[-1])
    m = re.findall(r"\(([A-Z][A-Za-z-]*)(?:\s+\d{4})?\)?", venue)
    for acro in reversed(m):
        if acro.isupper() or acro in ALIASES:
            return ALIASES.get(acro, acro)
    for words, acro in SERIES_WORDS.items():
        if words in venue:
            return acro
    first = re.match(r"[A-Z][A-Za-z-]+", venue)
    return ALIASES.get(first.group(0), first.group(0)) if first else venue


def counts() -> tuple[Counter[str], Counter[str]]:
    journals: Counter[str] = Counter()
    conferences: Counter[str] = Counter()
    for path in sorted((ROOT / "data" / "papers").glob("*.yaml")):
        paper = yaml.safe_load(path.read_text())
        for version in (paper.get("versions") or {}).values():
            venue = (version.get("venue") or "").strip()
            if not venue:
                continue
            if version.get("kind") == "journal":
                journals[journal_name(venue)] += 1
            elif version.get("kind") in ("conference", "workshop"):
                conferences[conference_series(venue)] += 1
    return journals, conferences


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--journals", action="store_true")
    parser.add_argument("--conferences", action="store_true")
    parser.add_argument("--top", type=int, default=50)
    args = parser.parse_args()
    journals, conferences = counts()
    both = not (args.journals or args.conferences)
    if args.journals or both:
        print("Journals:")
        for name, n in journals.most_common(args.top):
            print(f"{n:4d}  {name}")
    if args.conferences or both:
        print("Conferences:")
        for name, n in conferences.most_common(args.top):
            print(f"{n:4d}  {name}")


if __name__ == "__main__":
    main()
