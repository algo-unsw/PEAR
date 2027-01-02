"""Newer versions of the preprints PEAR relies on (Serge, 2 January 2027: a Tuesday check of the daily run).

Lists every arXiv, Hexagon and ECCC version recorded in data/papers/ whose source now has a newer
version. arXiv and Hexagon are queried through their APIs; ECCC reports are listed with the revision
PEAR recorded, to be checked by hand (the ECCC site may not be reachable from every machine).

    python tools/new_versions.py [--only arxiv|hexagon|eccc]

A newer version can change a bound, a statement number or the authors: read it, and update the
paper's versions and the statements that cite it (docs/literature-search.md, "New versions").
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ATOM = {"a": "http://www.w3.org/2005/Atom"}
HEADERS = {"User-Agent": "pear-new-versions/1.0"}


def recorded() -> tuple[dict[str, list[tuple[str, int]]], dict[str, list[tuple[str, int]]], list[tuple[str, str]]]:
    """arXiv id -> [(paper id, version)], Hexagon id -> [(paper id, version)], [(paper id, ECCC text)]."""
    arxiv: dict[str, list[tuple[str, int]]] = {}
    hexagon: dict[str, list[tuple[str, int]]] = {}
    eccc: list[tuple[str, str]] = []
    for path in sorted((ROOT / "data" / "papers").glob("*.yaml")):
        paper = yaml.safe_load(path.read_text())
        for version in (paper.get("versions") or {}).values():
            if version.get("arxiv"):
                m = re.fullmatch(r"(.+?)v(\d+)", str(version["arxiv"]))
                if m:
                    arxiv.setdefault(m.group(1), []).append((paper["id"], int(m.group(2))))
            url = str(version.get("url") or "")
            m = re.search(r"hexagonmath\.org/(?:pdf/)?(\d{4}\.\d{4,5})v(\d+)", url)
            if m:
                hexagon.setdefault(m.group(1), []).append((paper["id"], int(m.group(2))))
            if "eccc" in url.lower() or "ECCC" in str(version.get("venue") or "") or "Computational Complexity, TR" in str(version.get("venue") or ""):
                eccc.append((paper["id"], f"{version.get('venue') or ''} {url}".strip()))
    return arxiv, hexagon, eccc


def latest_arxiv(ids: list[str]) -> dict[str, int]:
    out: dict[str, int] = {}
    for i in range(0, len(ids), 100):
        batch = ids[i : i + 100]
        url = "https://export.arxiv.org/api/query?max_results=100&id_list=" + ",".join(batch)
        for attempt in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=90) as r:
                    root = ET.fromstring(r.read())
                break
            except Exception:  # rate limits: wait and retry
                time.sleep(10 * (attempt + 1))
        else:
            raise SystemExit(f"arXiv API unreachable for {batch[0]}..")
        for entry in root.findall("a:entry", ATOM):
            m = re.search(r"abs/(.+?)v(\d+)$", entry.find("a:id", ATOM).text)
            if m:
                out[m.group(1)] = int(m.group(2))
        time.sleep(3)
    return out


def latest_hexagon(ident: str) -> int | None:
    url = f"https://hexagonmath.org/api/v1/works?identifier={ident}&limit=5"
    # Hexagon refuses Python's default client; curl works
    raw = subprocess.run(["curl", "-s", url], capture_output=True, text=True, timeout=60).stdout
    try:
        works = json.loads(raw).get("works", [])
    except json.JSONDecodeError:
        return None
    return max((w.get("versionNumber") or 0 for w in works if w.get("identifier") == ident), default=None)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--only", choices=["arxiv", "hexagon", "eccc"])
    args = parser.parse_args()
    arxiv, hexagon, eccc = recorded()
    if args.only in (None, "arxiv"):
        latest = latest_arxiv(sorted(arxiv))
        print(f"arXiv: {len(arxiv)} preprints checked")
        for aid, uses in sorted(arxiv.items()):
            newest = latest.get(aid)
            for pid, v in uses:
                if newest and newest > max(u for p, u in uses if p == pid):
                    print(f"  {pid}: arXiv {aid} v{v} recorded, v{newest} exists")
                    break
    if args.only in (None, "hexagon"):
        print(f"Hexagon: {len(hexagon)} deposits checked")
        for hid, uses in sorted(hexagon.items()):
            newest = latest_hexagon(hid)
            if newest is None:
                print(f"  {hid}: not found")
            elif newest > max(v for _, v in uses):
                print(f"  {', '.join(sorted({p for p, _ in uses}))}: Hexagon {hid} v{max(v for _, v in uses)} recorded, v{newest} exists")
    if args.only in (None, "eccc"):
        print(f"ECCC: {len(eccc)} reports, check their revisions by hand")
        for pid, text in eccc:
            print(f"  {pid}: {text}")


if __name__ == "__main__":
    main()
