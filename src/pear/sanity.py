"""Sanity checks of what the site shows (Serge, 29 December 2026): `python -m pear sanity`.

They look at the finished page data the way a sceptical reader would, and do not reuse the
comparator: bounds of the form c^x are compared as plain numbers. An `error` contradicts
something else on the site; a `suspicious` finding may be right but deserves a look. Findings
looked at and explained are listed, each with its reason, in docs/sanity-reviewed.yaml and are not reported
again. How to use the checks in the daily run: docs/sanity-checks.md.
"""

from __future__ import annotations

import datetime
import math
import re
from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

EPS = 1e-9
STRENGTHS = ("deterministic", "polynomial_space", "constructive")


@dataclass(frozen=True)
class Finding:
    severity: str  # "error" or "suspicious"
    check: str
    where: str  # problem, node and results: with `check`, the key in the reviewed list
    text: str

    @property
    def key(self) -> str:
        return f"{self.check}: {self.where}"


def error(check: str, where: str, text: str) -> Finding:
    return Finding("error", check, where, text)


def suspicious(check: str, where: str, text: str) -> Finding:
    return Finding("suspicious", check, where, text)


def nodes_of(site: dict[str, Any]) -> Iterator[tuple[str, str, dict[str, Any]]]:
    for pid, page in site["pages"].items():
        for nid, node in page["nodes"].items():
            yield pid, nid, node


def at_least_as_strong(a: dict[str, Any], b: dict[str, Any]) -> bool:
    """a's algorithm has every good property b's has (and is not quantum unless b's is)."""
    p, q = a["properties"], b["properties"]
    return all(p[s] or not q[s] for s in STRENGTHS) and (q["quantum"] or not p["quantum"])


def plain(entry: dict[str, Any]) -> bool:
    """An Overview entry of the default view (no preprints, no extra non-galactic line)."""
    return not (entry.get("optional") or entry.get("only_all") or entry.get("nongalactic"))


# ---- contradictions within a page

def beaten_notes(site: dict[str, Any]) -> Iterator[Finding]:
    """"Why beaten" must agree with what is shown (Independent Set, 29 December 2026)."""
    for pid, nid, node in nodes_of(site):
        shown: dict[tuple, dict[bool, list[str]]] = defaultdict(lambda: defaultdict(list))
        for r in node["rows"]:
            for c in r["certificates"]:
                if c["by_shown"] == r["shown"]:
                    yield error("beaten-by-same", f"{pid} {nid} {r['id']}",
                                f"\"Why beaten\" names a bound shown the same, {r['shown']}")
            shown[(r["shown"], *r["parameters"], *map(str, r["conditions"]))][bool(r["certificates"])].append(r["id"])
        for key, sides in shown.items():
            if len(sides) == 2:
                yield error("beaten-unevenly", f"{pid} {nid} {key[0]}",
                            f"shown the same, but beaten: {', '.join(sides[True])}; not beaten: {', '.join(sides[False])}")


def beaten_cycles(site: dict[str, Any]) -> Iterator[Finding]:
    for pid, nid, node in nodes_of(site):
        by = {r["id"]: set(r["beaten_by"]) for r in node["rows"]}
        for a, others in by.items():
            for b in others:
                if a < b and a in by.get(b, ()):
                    yield error("beaten-both-ways", f"{pid} {nid} {a} {b}", "each is said to beat the other")


def beaten_numbers(site: dict[str, Any], bases: dict[tuple[str, str], dict[str, float]]) -> Iterator[Finding]:
    """Verdicts between c^x bounds in one parameter, checked as numbers."""
    for pid, nid, node in nodes_of(site):
        base = bases.get((pid, nid), {})
        rows = {r["id"]: r for r in node["rows"]}
        for r in node["rows"]:
            for sid in r["beaten_by"]:
                s = rows.get(sid)
                if s and s["parameters"] == r["parameters"] and {sid, r["id"]} <= base.keys() and base[sid] > base[r["id"]] + EPS:
                    yield error("beaten-by-slower", f"{pid} {nid} {r['id']} {sid}",
                                f"{r['shown']} is said to be beaten by {s['shown']}")


def overview_numbers(site: dict[str, Any], bases: dict[tuple[str, str], dict[str, float]]) -> Iterator[Finding]:
    """No default Overview bound may be worse than another by an algorithm at least as good,
    and no peer-reviewed result in Details may be better than the Overview's best."""
    for pid, nid, node in nodes_of(site):
        base = bases.get((pid, nid), {})
        for g in node["overview"]:
            cites = [(e, r) for e in g["entries"] if plain(e) for r in e["cite"]]
            for e, r in cites:
                for f, s in cites:
                    if e is not f and {r["id"], s["id"]} <= base.keys() and at_least_as_strong(s, r) \
                            and base[s["id"]] < base[r["id"]] - EPS:
                        yield error("overview-worse", f"{pid} {nid} {r['id']} {s['id']}",
                                    f"the Overview shows {r['shown']} next to {s['shown']}")
        # Details against the Overview
        for g in node["overview"]:
            best = [base[r["id"]] for e in g["entries"] if plain(e) for r in e["cite"] if r["id"] in base]
            if len(g["parameters"]) != 1 or not best:
                continue
            for r in node["rows"]:
                if r["parameters"] == g["parameters"] and r["id"] in base and not r["flags"] and not r["conditions"] \
                        and not r["properties"]["quantum"] and base[r["id"]] < min(best) - EPS:
                    yield error("overview-misses", f"{pid} {nid} {r['id']}",
                                f"Details have {r['shown']}, better than every bound by {g['parameters'][0]} in the Overview")


def rounding(site: dict[str, Any], bases: dict[tuple[str, str], dict[str, float]]) -> Iterator[Finding]:
    """The number shown must be at least the exact base (rounded up) and close to it."""
    for pid, nid, node in nodes_of(site):
        base = bases.get((pid, nid), {})
        for r in node["rows"]:
            m = re.fullmatch(r"O\^\*\((\d+(?:\.\d+)?)\^\{\\?[a-z]+(?:\{\w+\})?\}\)", r["shown"])
            if m and r["id"] in base and not -EPS <= float(m[1]) - base[r["id"]] <= 0.001:
                yield error("rounding", f"{pid} {nid} {r['id']}", f"shows {m[1]} for {base[r['id']]:.6f}")


def twice_in_overview(site: dict[str, Any]) -> Iterator[Finding]:
    for pid, nid, node in nodes_of(site):
        for g in node["overview"]:
            seen: set[tuple] = set()
            for e in g["entries"]:
                if plain(e):
                    for line in {(r["shown"], *map(str, r["conditions"])) for r in e["cite"]}:
                        if line in seen:
                            yield error("shown-twice", f"{pid} {nid} {line[0]}", "two Overview entries show the same bound")
                        seen.add(line)
        for w in node["witnesses"]:
            if w["a"] == w["b"] and (w["a_all"] or w["a"]) == (w["b_all"] or w["b"]):
                yield error("kept-same", f"{pid} {nid} {w['a']}", "\"Why these bounds are all kept\" compares a bound with itself")


# ---- implausible results

def polynomial_for_hard(site: dict[str, Any]) -> Iterator[Finding]:
    """A polynomial bound in the input size alone for a problem marked NP-hard."""
    for pid, nid, node in nodes_of(site):
        page = site["pages"][pid]
        if not re.search(r"NP|PSPACE|#P|\\Sigma|Sigma", str(page["complexity"]["class"])):
            continue
        for r in node["rows"]:
            if re.fullmatch(r"O\^\*\(1\)|n\^\{O\(1\)\}|N\^\{O\(1\)\}|O\([nmN](\^\{?[\d.]+\}?)?\)", r["shown"]) and not r["conditions"]:
                yield suspicious("polynomial", f"{pid} {nid} {r['id']}",
                                 f"{r['shown']} for a problem marked {page['complexity']['class']}")


def early_subexponential(site: dict[str, Any]) -> Iterator[Finding]:
    """A subexponential bound in the number of objects or relations from before 2026, outside
    planar and geometric versions, would have refuted ETH for many problems."""
    for pid, nid, node in nodes_of(site):
        for r in node["rows"]:
            if set(r["parameters"]) <= {"n", "m", "N"} and r["year"] and r["year"] < 2026 and not r["conditions"] \
                    and re.search(r"\^\{(o\([nmN]\)|O\(\\sqrt\{[nmN]\})|\\sqrt\{[nmN]\}|/ ?\\?\(?\\log", re.sub(r"\\cdot \d\^\{o\(\w\)\}", "", r["shown"])) and not re.search("planar|plane", nid):
                yield suspicious("early-subexponential", f"{pid} {nid} {r['id']}", f"{r['shown']} dated {r['year']}")


def quantum(site: dict[str, Any], bases: dict[tuple[str, str], dict[str, float]]) -> Iterator[Finding]:
    """Quantum algorithms slower than classical ones, or more than quadratically faster."""
    for pid, nid, node in nodes_of(site):
        base = bases.get((pid, nid), {})
        classical: dict[str, float] = {}
        for r in node["rows"]:
            if len(r["parameters"]) == 1 and r["id"] in base and not r["properties"]["quantum"] and not r["conditions"]:
                p = r["parameters"][0]
                classical[p] = min(classical.get(p, math.inf), base[r["id"]])
        for r in node["rows"]:
            if r["properties"]["quantum"] and len(r["parameters"]) == 1 and r["id"] in base and r["parameters"][0] in classical:
                q, c = base[r["id"]], classical[r["parameters"][0]]
                if q < math.sqrt(c) - 1e-4:
                    yield suspicious("quantum-speedup", f"{pid} {nid} {r['id']}",
                                     f"quantum {r['shown']} is more than quadratically faster than the classical {c:.4f}")


def split_version(vid: str) -> tuple[str, str]:
    kind, _, rest = vid.partition("-")
    return kind, rest


def easier_versions(site: dict[str, Any], bases: dict[tuple[str, str], dict[str, float]]) -> Iterator[Finding]:
    """An easier version must not have a worse best bound than a harder one: decision against
    optimisation, search, weighted and counting; a smaller maximum degree or clause size
    against a larger one or none."""
    for pid, page in site["pages"].items():
        node_of = {v["id"]: v["node"] for v in page["versions"]}
        best: dict[tuple[str, str, bool], tuple[float, str]] = {}
        other: set[tuple[str, str]] = set()  # bounds of another form, possibly better
        for nid, node in page["nodes"].items():
            base = bases.get((pid, nid), {})
            for r in node["rows"]:
                if len(r["parameters"]) != 1 or r["properties"]["quantum"] or r["conditions"]:
                    continue
                if r["id"] not in base:
                    other.add((nid, r["parameters"][0]))
                    continue
                for det in (True, False):
                    if r["properties"]["deterministic"] or not det:
                        k = (nid, r["parameters"][0], det)
                        best[k] = min(best.get(k, (math.inf, "")), (base[r["id"]], r["id"]))
        pairs = set()
        for a in node_of:
            for b in node_of:
                (ka, ra), (kb, rb) = split_version(a), split_version(b)
                bound = re.compile(r"(max-(?:degree|clause-size|set-size|width|arity|outdegree)-)(\d+)")
                ma, mb = bound.fullmatch(ra), bound.fullmatch(rb)
                harder = ka == "decision" and ra == rb and kb in ("optimisation", "search", "weighted", "counting")
                wider = ka == kb and ma and (rb == "" or (mb and mb[1] == ma[1] and int(mb[2]) > int(ma[2])))
                if (harder or wider) and node_of[a] != node_of[b]:
                    pairs.add((node_of[a], node_of[b]))
        for easy, hard in sorted(pairs):
            for (nid, p, det), (x, rid) in sorted(best.items()):
                y = best.get((easy, p, det), (math.inf, ""))[0]
                if nid == hard and x < y - EPS and (easy, p) not in other and any(k[:2] == (easy, p) for k in best):
                    yield suspicious("easier-is-slower", f"{pid} {easy} {hard} {p} {rid}",
                                     f"{x:.4f}^{p} for {hard}, but {f'{y:.4f}^{p}' if y < math.inf else 'nothing'} for the easier {easy}"
                                     + (" (deterministic)" if det else ""))


def big_jumps(site: dict[str, Any]) -> Iterator[Finding]:
    """A record that more than halves the exponent of the one before it (bound history). Only
    the problem's own results: beaten derived bounds are not carried over, so derived histories
    skip records."""
    for pid, nid, node in nodes_of(site):
        for p, h in node["history_all"].items():
            steps = h["steps"]
            for i, st in enumerate(steps):
                before = [s for s in steps[:i] if (s["deterministic"], s["polynomial_space"]) == (st["deterministic"], st["polynomial_space"])]
                if before and not st["derived"] and math.log(st["base"]) < 0.5 * math.log(min(s["base"] for s in before)):
                    yield suspicious("big-jump", f"{pid} {nid} {st['row']}",
                                     f"by {p}: {min(s['base'] for s in before):.4f} to {st['base']:.4f} in {st['year']}")


def chains(site: dict[str, Any]) -> Iterator[Finding]:
    """A chain of reductions that visits a problem version twice."""
    for pid, nid, node in nodes_of(site):
        for r in node["rows"]:
            steps = [s for s in r["chain"] if s["kind"] == "reduction"]
            # the chain starts at the algorithm's problem and ends at this one
            stops = [s["to"] for s in steps[:1]] + [s["from"] for s in steps]
            if len(stops) != len(set(stops)):
                yield error("chain-loops", f"{pid} {nid} {r['id']}", " → ".join(stops))


def empty(site: dict[str, Any]) -> Iterator[Finding]:
    for pid, page in site["pages"].items():
        for v in page["versions"]:
            node = page["nodes"].get(v["node"])
            if not node or not node["rows"]:
                yield suspicious("no-results", f"{pid} {v['id']}", "the version has no result at all")
            elif not any(plain(e) for g in node["overview"] for e in g["entries"]) \
                    and (r := next((r for r in node["rows"] if not r["flags"] and not r["properties"]["quantum"]), None)):
                yield error("empty-overview", f"{pid} {v['id']}", f"the default Overview shows no bound, although Details have {r['shown']} ({r['id']})")


# ---- text

BAD_TEXT = [
    (r"TODO|FIXME|XXX", "open work"),
    (r"\bundefined\b(?! (?:constant|behaviou?r))|\bNaN\b|\bNone\b(?= *[,.;)]|$)|\[object", "a program's empty value"),
    (r"(?<![-\w])(the|of|is|a|to|in|and|by|for|with) \1\b", "a doubled word"),
    (r"[ω]", "a plain ω (rule 10)"),
    (r"\\Omega\s*[/<=]|n\^\{?\\Omega\}?(?!\()", "Ω for the matrix multiplication exponent (rule 10)"),
    (r"(?<!\w)O\*\(", "O*( outside maths"),
]


def strings(x: Any, path: str = "") -> Iterator[tuple[str, str]]:
    if isinstance(x, str):
        yield path, x
    elif isinstance(x, dict):
        for k, v in x.items():
            yield from strings(v, f"{path}.{k}")
    elif isinstance(x, list):
        for v in x:
            yield from strings(v, path)


def texts(site: dict[str, Any]) -> Iterator[Finding]:
    seen: set[tuple[str, str, str]] = set()
    for pid, page in site["pages"].items():
        for path, s in strings(page):
            leaf = path.rsplit(".", 1)[-1]
            # titles are quoted as published
            if leaf in ("id", "algorithm", "row", "url", "node", "review", "title", "others", "versions") or ".review." in path:
                continue
            problems = [what for pat, what in BAD_TEXT if re.search(pat, re.sub(r'"[^"]*"', "", s))]  # not in quotations
            if re.sub(r"\\\$", "", s).count("$") % 2:
                problems.append("an unmatched $")
            for what in problems:
                if (pid, what, s) not in seen:
                    seen.add((pid, what, s))
                    yield suspicious("text", f"{pid} {leaf} {what}: {s[:60]}", f"{what} in: {s[:160]}")


# ---- data behind the page

def numbers_in_statement(data: Any) -> Iterator[Finding]:
    """A decimal in the stored bound that neither the statement nor the note contains, although
    the statement quotes others: a typing error, or a conversion the note should explain."""
    for aid, a in data.entries["algorithms"].items():
        src = a.source
        said = " ".join(str(s) for s in (getattr(src, "statements", None) or {}).values())
        numbers = re.sub(r"\b(Theorem|Theorems|Lemma|Corollary|Proposition|Section|Sections|Table|Algorithm|Remark|and|,) \d+(\.\d+)+", "", said)
        if not re.search(r"\d\.\d{2,}", numbers):
            continue
        for x in re.findall(r"\d+\.\d{2,}", a.bound.as_stated):
            if x.rstrip("0") not in said + (getattr(src, "note", None) or ""):
                yield suspicious("number-not-in-source", aid, f"{x} in {a.bound.as_stated} is in neither statement nor note")


def space_notes(data: Any) -> Iterator[Finding]:
    """Polynomial space next to a note that names an exponential-space technique."""
    pat = r"dynamic program|memoi[sz]|inclusion.exclusion table|subset convolution|exponential space|tree decomposition"
    for aid, a in data.entries["algorithms"].items():
        space = a.properties.space
        if str(getattr(space, "class_", "")) != "polynomial":
            continue
        for sentence in re.split(r"(?<=[.;:])\s", getattr(space, "note", None) or ""):
            m = re.search(pat, sentence, re.I)
            if not m or re.search(r"\b(no|not|nor|none|without|never|avoid\w*|instead|replac\w*|neither|unlike|polynomial.space)\b", sentence, re.I):
                continue
            yield suspicious("space-note", aid, f"polynomial space, but the note mentions \"{m[0]}\"")


def paper_dates(data: Any, today: datetime.date) -> Iterator[Finding]:
    titles: dict[str, list[str]] = defaultdict(list)
    ids: dict[str, set[str]] = defaultdict(set)
    for pid, p in data.papers.items():
        titles[re.sub(r"\W+", "", p.title.lower())].append(pid)
        for vid, v in p.versions.items():
            arxiv, year = getattr(v, "arxiv", None), v.year
            for ref in (arxiv and "arXiv:" + re.sub(r"v\d+$", "", str(arxiv)), v.doi):
                if ref:
                    ids[ref.lower()].add(pid)
            if year and not 1930 <= year <= today.year + 1:
                yield error("paper-year", f"{pid} {vid}", f"year {year}")
            m = re.match(r"(\d\d)(\d\d)\.\d{4,5}(v\d+)?$", str(arxiv or ""))
            if m and year:
                first = 2000 + int(m[1])
                if year < first or (m[3] == "v1" and year != first):
                    yield error("arxiv-year", f"{pid} {vid}", f"arXiv:{arxiv} dated {year}")
    for t, ps in titles.items():
        if len(ps) > 1 and not any(set(ps) <= who for who in ids.values()):
            yield suspicious("same-title", " ".join(sorted(ps)), "two papers with one title")
    for ref, who in ids.items():
        if len(who) > 1:
            yield error("same-paper", " ".join(sorted(who)), f"two papers with {ref}")


def repeated_results(data: Any) -> Iterator[Finding]:
    """Two algorithms with the same problem, version, bound, paper and properties."""
    seen: dict[tuple, str] = {}
    for aid, a in data.entries["algorithms"].items():
        key = (a.problem, a.proved_for, a.bound.as_stated, getattr(a.source, "paper", None), str(a.properties), str(getattr(a, "conditions", "")))
        if key[3] and key in seen:
            yield suspicious("repeated-result", f"{seen[key]} {aid}", f"both {a.bound.as_stated} from {key[3]}")
        seen.setdefault(key, aid)


def bases_of(data: Any, d: Any) -> dict[tuple[str, str], dict[str, float]]:
    """c for every result of the form c^x, by page node (constants at their published values)."""
    from .bounds import ostar
    from .site import single_base

    out: dict[tuple[str, str], dict[str, float]] = {}
    for (pid, node), results in d.results.items():
        vals = {r.id: single_base(ostar(r.bound, d.contexts[pid]).expr) for r in results}
        out[pid, node] = {k: v for k, v in vals.items() if v is not None}
    return out


def check_site(site: dict[str, Any], bases: dict[tuple[str, str], dict[str, float]]) -> list[Finding]:
    found: Iterable[Finding] = [
        *beaten_notes(site), *beaten_cycles(site), *beaten_numbers(site, bases), *overview_numbers(site, bases),
        *rounding(site, bases), *twice_in_overview(site), *polynomial_for_hard(site), *early_subexponential(site),
        *quantum(site, bases), *easier_versions(site, bases), *big_jumps(site), *chains(site), *empty(site), *texts(site),
    ]
    return list({f.key: f for f in reversed(list(found))}.values())[::-1]


def check_data(data: Any, today: datetime.date | None = None) -> list[Finding]:
    return [*numbers_in_statement(data), *space_notes(data),
            *paper_dates(data, today or datetime.date.today()), *repeated_results(data)]


def split_reviewed(found: list[Finding], reviewed_path: Path) -> tuple[list[Finding], list[str]]:
    """The findings not yet looked at, and the reviewed keys that no longer occur."""
    entries = (yaml.safe_load(reviewed_path.read_text(encoding="utf-8")) or []) if reviewed_path.exists() else []
    reviewed = {e["key"]: e["reason"] for e in entries}
    keys = {f.key for f in found}
    return [f for f in found if f.key not in reviewed], sorted(set(reviewed) - keys)
