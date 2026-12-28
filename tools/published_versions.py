"""Find published versions of papers that PEAR records as preprints only (approved by Serge,
26 December 2026, after the review of 24 December found about 30 such papers).

For every paper in data/papers/ with no peer-reviewed version, the script searches OpenAlex
for its title and lists the works whose title matches (similarity 0.9 or more), that have a
DOI PEAR does not record yet, and that OpenAlex places in a journal or conference proceedings
(not a repository such as arXiv). A match is a lead, not data: check each one (title, authors,
and that the bounds are the same) before adding the version.

    python tools/published_versions.py [--out report.md]

Run monthly by .github/workflows/published-versions.yml, which posts the report as an issue.
Uses only the standard library and the public OpenAlex API (no key, no contact address).
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REVIEWED_KINDS = {"journal", "conference", "workshop", "book", "thesis"}
API = "https://api.openalex.org/works"
HEADERS = {"User-Agent": "pear-published-versions/1.0"}
# Matches checked by hand that are other papers: paper id -> DOIs to skip.
NOT_THIS_PAPER = {
    "bazgan-et-al-2015-upper-domination": {"10.1016/j.tcs.2021.03.038"},  # upper *edge* domination
}


def norm(title: str) -> str:
    title = re.sub(r"\\[A-Za-z]+|<[^>]+>", " ", title)  # TeX commands, HTML or MathML tags
    return re.sub(r"[^a-z0-9]+", " ", title.lower()).strip()


def preprint_only(papers_dir: Path):
    for path in sorted(papers_dir.glob("*.yaml")):
        paper = yaml.safe_load(path.read_text(encoding="utf-8"))
        versions = paper.get("versions", {}).values()
        if not any(v.get("kind") in REVIEWED_KINDS for v in versions):
            dois = {str(v["doi"]).lower() for v in versions if v.get("doi")}
            yield paper["id"], paper["title"], dois, min((v["year"] for v in versions), default=0)


def search(title: str) -> list[dict]:
    query = urllib.parse.urlencode({"search": norm(title), "per-page": "10",
                                    "select": "doi,title,publication_year,type,primary_location,locations"})
    error: Exception | None = None
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{API}?{query}", headers=HEADERS), timeout=30) as r:
                return json.load(r).get("results", [])
        except Exception as e:  # rate limit or network: back off and retry
            error = e
            time.sleep(5 * (attempt + 1))
    # Fail the run: an empty answer would read as "nothing new" and close the open issue.
    raise SystemExit(f"OpenAlex search failed four times for {title!r}: {error}")


def published(work: dict) -> list[tuple[str, int | None, str]]:
    """(doi, year, source name) for the work's locations in journals or proceedings."""
    out = []
    for loc in [work.get("primary_location") or {}] + (work.get("locations") or []):
        source = loc.get("source") or {}
        if source.get("type") in ("journal", "conference", "book series", "ebook platform") and work.get("doi"):
            out.append((work["doi"].removeprefix("https://doi.org/").lower(), work.get("publication_year"),
                        source.get("display_name") or ""))
    return out[:1]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", type=Path, help="write the Markdown report here (default: stdout)")
    ap.add_argument("--data", type=Path, default=ROOT / "data")
    args = ap.parse_args(argv)
    rows = []
    for pid, title, known, first in preprint_only(args.data / "papers"):
        for work in search(title):
            if difflib.SequenceMatcher(None, norm(title), norm(work.get("title") or "")).ratio() < 0.9:
                continue
            for doi, year, source in published(work):
                if (doi in known | NOT_THIS_PAPER.get(pid, set()) or doi.startswith("10.48550/")  # 10.48550: arXiv's own DOIs
                        or "report" in source.lower() or (year or first) < first - 3):
                    continue  # a report series, or another paper with the same title years earlier
                rows.append((pid, source, year, doi))
        time.sleep(0.2)
    rows = sorted(set(rows))
    lines = []
    if rows:
        lines = ["Papers that PEAR records as preprints only and that OpenAlex lists in a journal or "
                 "proceedings. Check each match before adding the version (title, authors, and that the "
                 "bounds agree with the version PEAR cites).", "",
                 "| Paper id | Published in | Year | DOI |", "| --- | --- | --- | --- |"]
        lines += [f"| `{pid}` | {source} | {year or ''} | https://doi.org/{doi} |" for pid, source, year, doi in rows]
    text = "\n".join(lines) + ("\n" if lines else "")
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    print(f"{len(rows)} possible published versions", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
