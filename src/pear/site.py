"""Page data for the static site (HANDOFF step 7, docs/DESIGN.md).

`python -m pear site` validates the data, runs the derivation engine and writes

- build/site/site.json: everything the Eleventy templates need, one page object per problem;
- build/site/entries/<folder>/<id>.json: every entry as JSON (the site's "JSON" links),
  problems with their kept results.

Text fields keep their inline TeX ($...$); the templates typeset it with KaTeX at build time.
Bounds are TeX strings without dollars. Nothing here decides what is best: that is the
derivation engine's job (rulebook); this module only arranges its output for reading.
"""

from __future__ import annotations

import datetime as dt
import json
import math
import re
from pathlib import Path
from typing import Any, get_args

from .bounds import display, ostar, parse_bound, parse_expr, render
from .bounds.expr import Add, Const, Div, Mul, Node, Num, Pow, Sqrt, Var, variables
from .bounds.display import at_constants
from .derive import Derivation, ai_unchecked, claimed_values, is_preprint, node_key, to_json
from .prominence import load_signals, scores
from .public import public
from .schema import (
    Category,
    GraphSubcategory,
    Algorithm,
    FolkloreSource,
    Implementation,
    Paper,
    PaperSource,
    Problem,
    Reduction,
    SharedParameter,
    SharedParameterRef,
)
from .validate import Dataset, constant_best

# Category headings and "More …" links, in the schema's order (Garey and Johnson's appendix).
CATEGORY_NAMES = {
    "graphs": ("Graph theory", "More graph problems"),
    "networks": ("Network design", "More network design problems"),
    "sets": ("Sets and partitions", "More problems on sets and partitions"),
    "storage": ("Storage and retrieval", "More storage and retrieval problems"),
    "scheduling": ("Sequencing and scheduling", "More scheduling problems"),
    "mathematical-programming": ("Mathematical programming", "More mathematical programming problems"),
    "algebra": ("Algebra and number theory", "More problems in algebra and number theory"),
    "games": ("Games and puzzles", "More games and puzzles"),
    "logic": ("Logic", "More logic problems"),
    "automata": ("Automata and formal languages", "More problems on automata and formal languages"),
    "programs": ("Program optimization", "More program optimization problems"),
    "miscellaneous": ("Miscellaneous", "More miscellaneous problems"),
}
# Subsections of the graph category page, in Garey and Johnson's order (appendix A1). The front
# page doesn't show them (Serge, 25 December 2026).
SUBCATEGORY_NAMES = {
    "covering-and-partitioning": "Covering and partitioning",
    "subgraphs-and-supergraphs": "Subgraphs and supergraphs",
    "vertex-ordering": "Vertex ordering",
    "morphisms": "Isomorphisms and other morphisms",
    "miscellaneous": "Miscellaneous",
}
FRONT_PAGE_TOP = 6  # problems per category on the front page

VERSION_LABELS = {"decision": "Decision", "optimisation": "Optimisation", "search": "Search", "weighted": "Weighted"}
REDUCTION_TYPES = {
    "polytime-deterministic": "deterministic polynomial time",
    "polytime-randomized": "randomized polynomial time",
    "serf": "subexponential reduction family (SERF)",
    "polytime-counting": "counting reduction (polynomial time; the counts of the source are computed from those of the target)",
}
NUMBER_WORDS = {1: "one call", 2: "two calls", 3: "three calls"}


def _subcategories(members: list[dict]) -> list[dict]:
    """The category page's sections, each in prominence order; empty ones left out, and
    problems with no subcategory last, under "Other problems". Empty when the category has none."""
    if not any(e["subcategory"] for e in members):
        return []
    groups = []
    for sub in [*get_args(GraphSubcategory), None]:
        rows = [e for e in members if e["subcategory"] == sub]
        if rows:
            groups.append({"id": sub or "other", "name": SUBCATEGORY_NAMES[sub] if sub else "Other problems",
                           "count": len(rows), "problems": rows})
    return groups


# --- small helpers -------------------------------------------------------------------------


def _join(words: list[str], last: str = "and") -> str:
    if len(words) <= 1:
        return "".join(words)
    return ", ".join(words[:-1]) + f" {last} " + words[-1]


def _sentence_fragment(text: str) -> str:
    """'Binary search on $k$ and self-reducibility.' -> 'binary search on $k$ and self-reducibility'"""
    text = text.strip().rstrip(".")
    return text[:1].lower() + text[1:] if text[:1].isupper() and not text[1:2].isupper() else text


def version_label(vid: str) -> str:
    """Restricted-input versions (21 November 2026; definitions.md §3) are labelled from their id:
    "Optimisation, max degree 3", "Decision, d = 3", "Decision, d ≥ 3", "Decision, arity 2, domain 3"."""
    m = re.fullmatch(r"(decision|optimisation|search|weighted|counting)-(.+)", vid)
    if m and m.group(2) not in VERSION_LABELS:
        parts = re.findall(r"((?:[a-z]+-)*?)(at-least-)?(\d+)(?:-|$)", m.group(2))
        if parts and "".join(w + a + d + "-" for w, a, d in parts).rstrip("-") == m.group(2):
            out = []
            for words, at_least, d in parts:
                name = words.rstrip("-").replace("-", " ")
                if len(name) == 1:  # an input integer: "d = 3", "s ≥ 2"
                    out.append(f"{name} {'≥' if at_least else '='} {d}")
                else:
                    out.append(f"{name} {'at least ' if at_least else ''}{d}")
            return f"{version_label(m.group(1))}, {', '.join(out)}"
    return VERSION_LABELS.get(vid, vid.replace("-", " ").capitalize())


def node_versions(node: str) -> list[str]:
    return node.split("+")


# --- papers and references ------------------------------------------------------------------


def paper_version_label(paper: Paper, vid: str) -> str:
    """How a cited paper version is named next to a statement: 'arXiv v4', 'STACS 2024', 'book'."""
    v = paper.versions[vid]
    if v.arxiv:
        m = re.search(r"v(\d+)$", v.arxiv)
        return f"arXiv v{m.group(1)}" if m else "arXiv"
    if v.venue:
        m = re.search(r"\(([A-Z][A-Za-z]*\s\d{4})\)", v.venue) or re.match(r"([A-Z][A-Z]+\s\d{4})\b", v.venue)
        if m:
            return m.group(1)
        if len(v.venue.split()) <= 3:  # a short venue names itself: 'ECCC TR04-032'
            return v.venue
    return {"technical-report": "technical report", "conference": "conference version",
            "journal": "journal version", "preprint": "preprint"}.get(v.kind, v.kind)


# Which version a reference names (decided 17 November 2026): the journal version, else the
# conference version, else a technical report, else a preprint; the cited statement is shown
# next to it with the version it is in ("Theorem 2 of arXiv v1").
VERSION_RANK = {"journal": 0, "book": 1, "conference": 2, "workshop": 3, "thesis": 4,
                "technical-report": 5, "preprint": 6}


def named_versions(paper: Paper) -> list[str]:
    """The ids of the versions a reference names: all versions of the best kind, earliest
    first, since a paper can be based on several conference papers (decided 18 November
    2026); of preprints and technical reports only the latest, as they are drafts of one text."""
    best = min(VERSION_RANK[v.kind] for v in paper.versions.values())
    ids = sorted((vid for vid, v in paper.versions.items() if VERSION_RANK[v.kind] == best),
                 key=lambda vid: (paper.versions[vid].year, vid))
    return ids[-1:] if paper.versions[ids[0]].kind in ("preprint", "technical-report") else ids


def primary_version(paper: Paper) -> str:
    """The version a reference names first (its authors, title and year lead the reference)."""
    return named_versions(paper)[0]


def _where(v) -> str:
    where = v.venue or ({"preprint": "Preprint"}.get(v.kind) or v.kind.replace("-", " ").capitalize())
    if v.arxiv and not v.venue:
        where = f"arXiv:{v.arxiv}"
    return f"{where}, {v.year}" if str(v.year) not in where else where


def paper_links(paper: Paper) -> list[dict[str, Any]]:
    links = []
    named = named_versions(paper)
    for vid, v in sorted(paper.versions.items(), key=lambda kv: (kv[0] not in named, kv[1].year)):
        if v.arxiv:
            links.append({"label": f"arXiv:{v.arxiv}", "url": f"https://arxiv.org/abs/{v.arxiv}", "open": True})
        if v.doi:
            links.append({"label": f"doi:{v.doi}", "url": f"https://doi.org/{v.doi}", "open": v.open_access and not v.url})
        if v.url:
            links.append({"label": "open access" if v.open_access else "publisher", "url": v.url, "open": v.open_access})
    seen, out = set(), []
    for link in links:
        if link["url"] not in seen:
            seen.add(link["url"])
            out.append(link)
    return out


def paper_reference(paper: Paper) -> dict[str, Any]:
    main = primary_version(paper)
    authors = _join(paper.versions[main].authors or paper.authors)
    title = paper.versions[main].title or paper.title

    def other(v) -> str:
        """Another version; its authors and title too where they differ from the named one's."""
        who = _join(v.authors or paper.authors)
        what = v.title or paper.title
        return (f"{who}. " if who != authors else "") + (f"{what}. " if what.casefold() != title.casefold() else "") + _where(v)

    named = named_versions(paper)
    # further versions of the best kind are named too: "…; and Authors. Title. Venue"
    primary = "; and ".join([_where(paper.versions[main])] + [
        f"{_join(paper.versions[vid].authors or paper.authors)}. {paper.versions[vid].title or paper.title}. "
        f"{_where(paper.versions[vid])}" for vid in named[1:]])
    others = [other(v) for vid, v in sorted(paper.versions.items(), key=lambda kv: kv[1].year) if vid not in named]
    versions = [_where(paper.versions[vid]) for vid in named] + others
    return {
        "id": paper.id,
        "authors": authors,
        "title": title,
        "primary": primary,
        "others": others,
        "versions": versions,
        "links": paper_links(paper),
        "unverified": paper.unverified,
        # one tag, with the reason on hover (Serge, 26 December 2026)
        "review_tag": ({"text": AI_TAG, "title": AI_TEXT["paper"]} if ai_unchecked(paper)
                       else {"text": "not peer-reviewed", "title": "A preprint: no peer-reviewed version yet."} if is_preprint(paper)
                       else {"text": "not peer-reviewed", "title": "Not peer reviewed, such as an unrefereed technical report."}
                       if paper.unverified else None),
        "year": min(v.year for v in paper.versions.values()),
    }


def short_citation(paper: Paper) -> str:
    """'Karp 1972', 'Chen and Kanj 2001', 'Chen et al. 2006': the version a reference names
    (journal first, decided 17 November 2026), so it matches the reference list."""
    v = paper.versions[primary_version(paper)]
    surnames = [a.split()[-1] for a in (v.authors or paper.authors)]
    who = surnames[0] if len(surnames) == 1 else " and ".join(surnames) if len(surnames) == 2 else f"{surnames[0]} et al."
    return f"{who} {v.year}"


class References:
    """Numbers papers in order of first citation on a page."""

    def __init__(self, data: Dataset):
        self.data = data
        self.order: list[str] = []
        self.cited: dict[str, list[str]] = {}  # the statements cited from each paper, in order

    def _pointer(self, paper_id: str, label: str) -> None:
        seen = self.cited.setdefault(paper_id, [])
        if label not in seen:
            seen.append(label)

    @staticmethod
    def _statement_in(paper: Paper, vid: str | None, statement: str) -> str:
        """'Theorem 2 of arXiv v1'; just 'Theorem 2' when the reference names that version."""
        if vid is None or vid in named_versions(paper):
            return statement
        return f"{statement} of {paper_version_label(paper, vid)}"

    def cite(self, paper_id: str) -> int:
        if paper_id not in self.order:
            self.order.append(paper_id)
        return self.order.index(paper_id) + 1

    def source(self, src: PaperSource | FolkloreSource | None) -> dict[str, Any]:
        """A citation: footnote number(s), statement labels and the source's note."""
        if src is None:
            return {"refs": [], "statements": [], "folklore": False, "note": None}
        if isinstance(src, FolkloreSource):
            refs, statements = [], []
            if src.reference is not None:
                refs.append(self.cite(src.reference.paper))
                paper = self.data.papers[src.reference.paper]
                statements.append(f"{src.reference.statement}, {paper_version_label(paper, src.reference.version)}")
                self._pointer(src.reference.paper, self._statement_in(paper, src.reference.version, src.reference.statement))
            return {"refs": refs, "statements": statements, "folklore": True, "note": src.note}
        paper = self.data.papers[src.paper]
        statements = []
        for vid, st in src.statements.items():
            page = f", p. {st.page}" if st.page is not None else ""
            statements.append(f"{st.statement}, {paper_version_label(paper, vid)}{page}")
            self._pointer(src.paper, self._statement_in(paper, vid, st.statement) + page)
        if not src.statements and getattr(src, "attested_by", None):
            self._pointer(src.paper, "attested by independent sources")
        return {"refs": [self.cite(src.paper)], "statements": statements, "folklore": False, "note": src.note}

    def listing(self) -> list[dict[str, Any]]:
        return [{"n": i + 1, **paper_reference(self.data.papers[pid]), "cited": self.cited.get(pid, [])}
                for i, pid in enumerate(self.order)]


# --- parameters -------------------------------------------------------------------------------


def parameter_info(data: Dataset, problem: Problem) -> list[dict[str, Any]]:
    """Every symbol a bound can use, in reading order: problem parameters, then n, m, N,
    then shared parameters; with a short name for headings ('solution size')."""
    shared: dict[str, SharedParameter] = data.entries["parameters"]  # type: ignore[assignment]
    local, common = [], []
    for symbol, entry in problem.parameters.items():
        if isinstance(entry, SharedParameterRef):
            p = shared[entry.shared]
            meaning = p.name.lower() + (f" of {entry.of}" if entry.of else "")
            common.append({"symbol": symbol, "short": meaning, "meaning": meaning, "definition": p.definition, "shared": p.id})
        else:
            short = entry.meaning.split(":")[0].strip()
            short = re.sub(r"^the ", "", short)
            local.append({"symbol": symbol, "short": short, "meaning": entry.meaning, "definition": None, "shared": None})
    sizes = [{"symbol": "n", "short": problem.objects.n, "meaning": problem.objects.n}]
    if problem.objects.m is not None:
        sizes.append({"symbol": "m", "short": problem.objects.m, "meaning": problem.objects.m})
    sizes.append({"symbol": "N", "short": "input size", "meaning": problem.objects.N})
    for s in sizes:
        s.update({"definition": None, "shared": None})
    out = local + sizes + common
    for p in out:
        p["tex"] = render(Var(p["symbol"]))
    return out


def main_parameters(problem: Problem) -> list[str]:
    """The parameters the Overview shows first, in this order (Serge, 26 December 2026: "2-3
    main parameters first (typically n and k), fold the rest"): n, the first parameter the
    problem lists (k for most problems; t for Steiner Tree), and m. Groups by other parameters
    are folded."""
    first = next((s for s in problem.parameters if s not in ("n", "m", "N")), None)
    main = ["n"] + ([first] if first else [])
    if problem.objects.m is not None:
        main.append("m")
    return main


def uses_symbol(tex: str, symbol_tex: str) -> bool:
    """Whether TeX source uses a parameter: 'k' in 'O^*(N + m^{k})' but not in '\\log' or
    '\\mathrm{tw}'."""
    return re.search(r"(?<![A-Za-z\\])" + re.escape(symbol_tex) + r"(?![A-Za-z_])", tex) is not None


def with_article(meaning: str) -> str:
    """'number of vertices' -> 'the number of vertices'; 'the solution size' unchanged."""
    return meaning if re.match(r"(the|a|an) ", meaning) else "the " + meaning


# --- properties in words ------------------------------------------------------------------------


def property_words(row: dict[str, Any], alg: Algorithm, chain_randomized: bool) -> dict[str, Any]:
    p = row["properties"]
    words, short = [], []
    if row.get("fixed"):
        # ε_k: the bound holds for every fixed value of these parameters (bounds §2)
        words.append("for every fixed " + ", ".join(row["fixed"]))
        short.append("fixed " + ", ".join(row["fixed"]))
    if p["deterministic"]:
        words.append("deterministic")
        short.append("det")
    else:
        err = alg.properties.randomized
        error = None if isinstance(err, bool) or chain_randomized else err.error
        if any(s["kind"] == "technique" for s in row["chain"]) and not chain_randomized:
            # Monotone Local Search (rulebook §9a): one-sided error from a deterministic or
            # one-sided input (Remark 1) and from a Las Vegas one stopped at twice its expected
            # time; two-sided from a two-sided one
            error = "two-sided" if error == "two-sided" else "one-sided" if err is False or error in ("one-sided", "las-vegas") else None
        if error is not None:
            kind = {"one-sided": "one-sided error", "two-sided": "two-sided error", "las-vegas": "Las Vegas"}[error]
            words.append(f"randomized ({kind})")
        else:
            words.append("randomized")
        short.append("rand")
    words.append("in polynomial space" if p["polynomial_space"] else "in exponential space")
    short.append("poly space" if p["polynomial_space"] else "exp space")
    if not p["constructive"]:
        words.append("non-constructive")
        short.append("non-constr")
    if p["fast_matrix_multiplication"]:
        words.append("using fast matrix multiplication")
        short.append("FMM")
    elif p["algebraic"]:
        words.append("algebraic")
        short.append("alg")
    if p["quantum"]:
        words.append("quantum")
        short.append("quantum")
    if p["lean_verified"]:
        short.append("Lean")
    if p["galactic"]:
        short.append("galactic")  # Details only, for its filter (22 December 2026)
    return {"words": words, "sentence": _join(words), "short": ", ".join(short)}


# AI-generated papers with no or only partial human checks and no formal proof (Serge, 2 January
# 2027); the tag takes the place of "not peer-reviewed", which it implies
AI_TAG = "AI-draft"
_AI_WHY = ("generated by AI, in whole or in part, that people have checked only in part or not at all, "
           "with no formal proof and no peer review.")
AI_TEXT = {"paper": f"A paper {_AI_WHY}", "result": f"Relies on a paper {_AI_WHY}"}

FLAG_TEXT = {
    "ai-unchecked": "relies on an AI-generated paper with no or only partial human checks and no formal proof",
    "unverified": "not peer reviewed; in the Overview only when the reader includes it",
    "preprint": "not peer reviewed (from a preprint); in the Overview only when the reader includes such results",
    "given-tree-decomposition": "a tree decomposition of width $tw$ is given with the input",
    "given-path-decomposition": "a path decomposition of width $pw$ is given with the input",
    "given-clique-width-expression": "a clique-width expression with the stated number of labels is given with the input",
    "given-linear-arrangement": "a linear arrangement (vertex ordering) of the stated width is given with the input",
    "given-interval-ordering": "an ordering witnessing the interval parameter is given with the input",
    "given-deletion-set": "a deletion set (modulator) of the stated size is given with the input",
    "long-chain": "long derivation chain",
    "adaptive-sizes": "Turing reduction: every call assumed to have the largest size",
    "claimed-refuted-hypothesis": "conditional on a hypothesis claimed to be refuted",
    "site-written-variant": "uses a reduction variant written by the site",
    "site-written-fix": "relies on a fix of the paper written by the site and approved by a human (see the result's status note)",
}


GALACTIC_TEXT = ("Galactic: no better than brute force on any instance of practical size, "
                 "or relies on such an algorithm.")

# The legend on the front page (Serge, 2 January 2027): every tag its tables can show
TAG_LEGEND = [
    {"text": "randomized", "warn": False, "meaning": "A randomized algorithm; bounds without this tag are deterministic."},
    {"text": "galactic", "warn": True,
     "meaning": GALACTIC_TEXT.removeprefix("Galactic: ").capitalize() + " The best non-galactic bound is then given too."},
    {"text": "not peer-reviewed", "warn": True,
     "meaning": "Relies on a preprint, or on another paper or statement that has not been peer reviewed."},
    {"text": AI_TAG, "warn": True, "meaning": AI_TEXT["result"]},
]


def _marked_unverified(data: Dataset, alg: Algorithm) -> bool:
    """The result itself, or a result it uses, is marked unverified (not only its paper)."""
    def marked(a: Algorithm) -> bool:
        return a.unverified and not (a.formal.status == "proved" and a.formal.statement_checked is not None)
    return marked(alg) or any(marked(u) for u in used_results(data, alg))


def review_tags(data: Dataset, alg: Algorithm, flags: list[str]) -> list[dict[str, str]]:
    """The tag on how far a result is checked, with the reason on hover: AI_TAG if it relies on an
    AI-generated paper that is not fully checked; else "not peer-reviewed" if it relies on a
    preprint, a paper marked unverified or a result marked unverified one by one. The last had a
    tag of its own, "unverified", from 26 December 2026 to 2 January 2027."""
    marked = "unverified" in flags and _marked_unverified(data, alg)
    ai = "ai-unchecked" in flags
    reasons = []
    if ai:
        reasons.append(AI_TEXT["result"])
    elif "preprint" in flags:
        reasons.append("Relies on a preprint: a paper with no peer-reviewed version yet.")
    elif "unverified" in flags and not marked:
        reasons.append("Relies on a paper that is not peer reviewed, such as an unrefereed technical report.")
    if marked:
        reasons.append("The statement of this result, or of a result it uses, is in no peer-reviewed paper; the source note says more.")
    return [{"text": AI_TAG if ai else "not peer-reviewed", "title": " ".join(reasons)}] if reasons else []


# --- history ------------------------------------------------------------------------------------


def _value(node: Node, x: float, consts: dict[str, float] | None = None) -> float | None:
    if isinstance(node, Num):
        return float(node.value)
    if isinstance(node, Var):
        return x
    if isinstance(node, Add):
        vals = [_value(t, x, consts) for _, t in node.terms]
        return None if None in vals else sum(s * v for (s, _), v in zip(node.terms, vals))  # type: ignore[misc]
    if isinstance(node, Mul):
        out = 1.0
        for f in node.factors:
            v = _value(f, x, consts)
            if v is None:
                return None
            out *= v
        return out
    if isinstance(node, Div):
        a, b = _value(node.num, x, consts), _value(node.den, x, consts)
        return None if a is None or not b else a / b
    if isinstance(node, Pow):
        a, b = _value(node.base, x, consts), _value(node.exp, x, consts)
        return None if a is None or b is None or a <= 0 else a**b
    if isinstance(node, Sqrt):
        a = _value(node.arg, x, consts)
        return None if a is None or a < 0 else math.sqrt(a)
    if isinstance(node, Const):
        return (CONSTANT_VALUES if consts is None else consts).get(node.name)
    return None


def single_base(expr: Node, consts: dict[str, float] | None = None) -> float | None:
    """c for an O* expression of the form c^{a x} in one variable x, else None."""
    if len(variables(expr)) != 1 or not isinstance(expr, Pow):
        return None
    v0, v1, v2 = (_value(expr, x, consts) for x in (0.0, 1.0, 2.0))
    if v0 is None or v1 is None or v2 is None or not math.isclose(v0, 1.0):
        return None
    if not math.isclose(v2, v1 * v1, rel_tol=1e-12):
        return None
    return v1


KINDS = [(True, True), (True, False), (False, True), (False, False)]  # (deterministic, polynomial space)

# Named constants in the bound history: their best published value, as in the default
# Overview, and their best claimed value for the history with preprints and unverified
# results included (decided 18 November 2026); set by build().
CONSTANT_VALUES: dict[str, float] = {}
CLAIMED_VALUES: dict[str, float] = {}


def history(rows: list[dict[str, Any]], bases: dict[str, float], include_all: bool = False,
            ai_drafts: bool = True) -> dict[str, list[dict[str, Any]]]:
    """Records of the best base over the years, per single parameter, from the results entered
    so far (non-quantum), deterministic and randomized. Polynomial factors ignored. Results
    from preprints and unverified papers count only with include_all, and those that rely on AI
    drafts only with ai_drafts too (the steps of the reader's slider, 2 January 2027)."""
    out: dict[str, list[dict[str, Any]]] = {}
    for param in sorted({r["parameters"][0] for r in rows if len(r["parameters"]) == 1}):
        cands = [
            r for r in rows
            if r["parameters"] == [param] and r["id"] in bases and r["year"] is not None
            and (include_all or not {"unverified", "preprint"} & set(r["flags"]))
            and (ai_drafts or not _ai_draft(r)) and not r["properties"]["quantum"]
            and not r.get("conditions")  # a result on some instances only sets no record (1 December 2026)
        ]
        # Records (decided 18 November 2026): a result is a record if it beats every earlier
        # result that is at least as strong, where deterministic beats randomized and polynomial
        # space beats exponential space (such an algorithm is also one of the weaker kind).
        def kind(r: dict[str, Any]) -> tuple[bool, bool]:
            return bool(r["properties"]["deterministic"]), bool(r["properties"]["polynomial_space"])

        cands.sort(key=lambda r: (r["year"], bases[r["id"]], tuple(not x for x in kind(r))))
        steps: list[dict[str, Any]] = []
        best = {c: math.inf for c in KINDS}  # best base among results at least as strong as c
        for r in cands:
            b, (det, poly) = bases[r["id"]], kind(r)
            if b < best[(det, poly)] - 1e-12:
                steps.append({"year": r["year"], "base": b, "row": r["id"],
                              # ω at its best claimed value with preprints included (8 December 2026)
                              "shown": r.get("shown_all", r["shown"]) if include_all else r["shown"],
                              "refs": r["refs"], "derived": r["origin"] == "derived",
                              "deterministic": det, "polynomial_space": poly})
            for c in KINDS:
                if (det or not c[0]) and (poly or not c[1]):
                    best[c] = min(best[c], b)
        if steps:
            out[param] = steps
    return out


def _ai_draft(r: dict[str, Any]) -> bool:
    """The result relies on an AI-generated paper that is not fully checked."""
    return "ai-unchecked" in r["flags"]


def _strength(r: dict[str, Any]) -> tuple[bool, bool, bool]:
    p = r["properties"]
    return bool(p["deterministic"]), bool(p["polynomial_space"]), bool(p["constructive"])


def strongest(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Rows with the same bound, without those another row is at least as strong as in every
    property and stronger in one (a randomized twin of a deterministic result)."""
    def weaker(a: dict[str, Any], b: dict[str, Any]) -> bool:
        sa, sb = _strength(a), _strength(b)
        return sa != sb and all(y >= x for x, y in zip(sa, sb))
    return [r for r in rows if not any(weaker(r, o) for o in rows if o is not r)]


def merged_entries(entries: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Overview entries of one group that show the same bound and appear under the same
    conditions become one entry, so the bound is stated once (20 November 2026). Such
    entries differ in their properties (e.g. randomized in polynomial space against
    deterministic in exponential space); each keeps its own sentence in the merged line.
    A merged entry is hidden by an included unverified result only if every part is."""
    out: list[dict[str, Any]] = []
    for e in entries:
        key = (e["cite"][0]["shown"], bool(e.get("optional")), bool(e.get("only_all")), bool(e.get("in_all")),
               bool(e.get("in_no_ai")))
        same = next((o for o in out if o["_key"] == key), None)
        if same is None:
            out.append({**e, "_key": key, "cite": list(e["cite"]), "members": list(e["members"]),
                        "beaten_by": list(e["beaten_by"])})
            continue
        same["cite"] += [r for r in e["cite"] if r not in same["cite"]]
        same["members"] += [m for m in e["members"] if m not in same["members"]]
        same["beaten_by"] = [b for b in same["beaten_by"] if b in e["beaten_by"]]
        years = [y for y in (same["year"], e["year"]) if y is not None]
        same["year"] = min(years) if years and same["year"] is not None and e["year"] is not None else None
    for o in out:
        del o["_key"]
    return out


def merged_lines(cited: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The Overview lines of one entry: cited results that would print the same sentence (same
    bound, properties, origin, tags and source problem) share one line with all their
    references, instead of repeating it (20 November 2026)."""
    lines: list[dict[str, Any]] = []
    for r in cited:
        key = (r["shown"], r["props"]["sentence"], r["origin"], tuple(r["flags"]), r["properties"]["constructive"],
               (r["from_problem"] or {}).get("id"), r["proved_for"] if r["origin"] == "direct" else None)
        line = next((ln for ln in lines if ln["key"] == key), None)
        if line is None:
            lines.append({"key": key, "row": r, "rows": [r], "refs": list(r["refs"])})
        else:
            line["rows"].append(r)
            line["refs"] += [n for n in r["refs"] if n not in line["refs"]]
    for ln in lines:
        ln["refs"].sort()
        del ln["key"]
    return lines


def merged_chains(lines: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The derivations behind one Overview entry, for its single "Where this bound comes from"
    (Serge, 27 December 2026: some entries had two). Chains that differ only in the result they
    start from (two papers with the same bound for the same problem) are one derivation with
    several starts; each keeps the properties of its results."""
    chains: list[dict[str, Any]] = []
    for r in (r for ln in lines for r in ln["rows"] if r["chain_items"]):
        start, *steps = r["chain_items"]
        key = (start["kind"], start.get("problem_id"), start.get("shown"), start.get("shown_all"), steps)
        chain = next((c for c in chains if c["key"] == key), None)
        if chain is None:
            chain = {"key": key, "starts": [], "steps": steps, "sentences": []}
            chains.append(chain)
        if start not in chain["starts"]:
            chain["starts"].append(start)
        if r["props"]["sentence"] not in chain["sentences"]:
            chain["sentences"].append(r["props"]["sentence"])
    for c in chains:
        del c["key"]
    return chains


# The steps of the reader's slider (2 January 2027): peer-reviewed results only; also results not
# peer reviewed, without AI drafts; everything. An Overview entry says which steps show it: the
# first unless optional or only_all, the second if in_no_ai, the third if in_all.
LEVELS = ("reviewed", "no_ai", "all")


def shown_at_level(e: dict[str, Any], level: str) -> bool:
    if level == "reviewed":
        return not e.get("optional") and not e.get("only_all")
    return bool(e.get("in_no_ai" if level == "no_ai" else "in_all"))


def _counts_at_level(r: dict[str, Any], level: str) -> bool:
    return level == "all" or (not _ai_draft(r) if level == "no_ai" else not {"preprint", "unverified"} & set(r["flags"]))


def nongalactic_entries(groups: dict[tuple[str, ...], list[dict[str, Any]]], views: dict[str, list[dict[str, Any]]],
                        rows: dict[str, dict[str, Any]], main: list[str]) -> list[dict[str, Any]]:
    """Overview entries for the best non-galactic bounds (Serge, 26 December 2026): for each step
    of the slider, the entries of its non-galactic Overview (views) that the step does not show
    already, in the parameter groups where it shows a galactic bound. For a single main
    parameter, a galactic result the step considers is enough, shown or not (Serge, 27 December
    2026): Independent Set's galactic bound by $n$ is hidden because the one by $n - k$ implies
    it, but no non-galactic bound shown implies $2^{n/4}$. An entry in several steps is one entry."""
    entries = [e for es in groups.values() for e in es]
    out: dict[tuple[str, ...], dict[str, Any]] = {}
    for level, view in views.items():
        shown = [e for e in entries if shown_at_level(e, level)]
        galactic = {tuple(e["cite"][0]["parameters"]) for e in shown if any(r["properties"]["galactic"] for r in e["cite"])}
        galactic |= {tuple(r["parameters"]) for r in rows.values()
                     if len(r["parameters"]) == 1 and r["parameters"][0] in main
                     and r["properties"]["galactic"] and not r["properties"]["quantum"] and _counts_at_level(r, level)}
        members = {m for e in shown for m in e["members"]}
        for g in view:
            if set(g["members"]) & members or tuple(rows[g["cite"][0]]["parameters"]) not in galactic:
                continue
            key = tuple(sorted(g["members"]))
            e = out.get(key)
            if e is None:
                e = out[key] = {"cite": [rows[rid] for rid in g["cite"]], "year": g["year"], "members": g["members"],
                                "beaten_by": [], "nongalactic": True, "in_no_ai": False, "in_all": False, "only_all": True}
            if level == "reviewed":
                e["only_all"] = False
            else:
                e["in_no_ai" if level == "no_ai" else "in_all"] = True
    return list(out.values())


def one_entry_per_bound(entries: list[dict[str, Any]]) -> None:
    """Where a bound rests on an AI draft and on another source too, the other one is shown: the
    AI draft's entry is left out at the last step, and when both are included one by one."""
    for e in entries:
        if not all(_ai_draft(r) for r in e["cite"]):
            continue
        for o in entries:
            if o is e or any(_ai_draft(r) for r in o["cite"]) or o["cite"][0]["shown"] != e["cite"][0]["shown"]:
                continue
            if o.get("in_all"):
                e["in_all"] = False
            if e.get("optional") and o.get("optional"):
                e["beaten_by"] = sorted({*e["beaten_by"], *o["members"]})


# --- one problem page ---------------------------------------------------------------------------


FILTER_PROPERTIES = ("deterministic", "polynomial_space", "constructive", "lean_verified")


def grouped_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Details: one entry per bound (Serge, 20 November 2026). Rows that show the same bound
    under the same parameters sit together and show the bound once, each with its own source,
    properties and origin, so the filters still apply per result. A derived row that repeats
    a direct result of the same paper, with no stronger properties, is left out."""
    groups: dict[tuple, list[dict[str, Any]]] = {}
    for r in rows:
        groups.setdefault((tuple(r["parameters"]), r["shown"]), []).append(r)
    out: list[dict[str, Any]] = []
    for i, members in enumerate(groups.values()):
        direct = [m for m in members if m["origin"] == "direct"]
        kept = [m for m in members if not (m["origin"] == "derived" and any(_repeats(m, d) for d in direct))]
        for j, m in enumerate(kept):
            m["group"] = i
            m["group_first"] = j == 0
        out.extend(kept)
    return out


def _repeats(m: dict[str, Any], d: dict[str, Any]) -> bool:
    """m (derived) repeats d (direct): from the same papers, and stronger in no filter."""
    if not m.get("papers") or not set(m["papers"]) <= set(d.get("papers") or []):
        return False
    p, q = m["properties"], d["properties"]
    stronger = any(p.get(k) and not q.get(k) for k in FILTER_PROPERTIES) or any(
        q.get(k) and not p.get(k) for k in ("algebraic", "galactic"))
    return not stronger


def chain_items(data: Dataset, d: Derivation, row: dict[str, Any], refs: References, problem: Problem) -> list[dict[str, Any]]:
    """The numbered chain under "Where this bound comes from"."""
    alg: Algorithm = data.entries["algorithms"][row["algorithm"]]  # type: ignore[assignment]
    src_problem = data.problems[alg.problem]
    ctx = d.contexts[alg.problem]
    start_bound = parse_bound(alg.bound.as_stated, src_problem.symbols())
    start = display(start_bound, ctx)
    start_all = at_constants(start_bound, claimed_values(d.claimed.get(alg.problem)))
    current = set(variables(ostar(parse_bound(alg.bound.as_stated, src_problem.symbols()), ctx).expr))
    items = [{
        "kind": "start",
        "problem": src_problem.name,
        "problem_id": src_problem.id,
        "shown": start.tex,
        # ω at its best claimed value with preprints included (8 December 2026)
        "shown_all": display(start_all, ctx).tex if start_all is not None else None,
        "proved_for": version_label(alg.proved_for).lower(),
        **refs.source(alg.source),
    }]
    for step in row["chain"]:
        if step["kind"] == "reduction":
            red: Reduction = data.entries["reductions"].get(step["id"].split("~")[0])  # type: ignore[assignment]
            frm = data.problems[step["from"].split(":")[0]]
            to = data.problems[step["to"].split(":")[0]]
            symbols = frm.symbols() | to.symbols()
            pmap = []
            stored = red.parameter_map if red is not None else {}
            keys = [k for k in stored if k in step["parameter_map"]] + [k for k in step["parameter_map"] if k not in stored]
            for k in keys:
                v = step["parameter_map"][k]
                try:
                    tex = render(parse_expr(v, symbols))
                except Exception:  # keep the stored text if it does not parse in this context
                    tex = v
                pmap.append(f"{render(Var(k))} \\mapsto {tex}")
            mapped: set[str] = set()
            for var in current:
                try:
                    mapped |= variables(parse_expr(step["parameter_map"].get(var, var), symbols))
                except Exception:
                    mapped.add(var)
            current = mapped
            calls = red.calls if red is not None else 1
            items.append({
                "kind": "reduction",
                "from": frm.name, "from_id": frm.id, "to": to.name, "to_id": to.id,
                "type": REDUCTION_TYPES.get(step["type"] or "", step["type"]),
                "calls": NUMBER_WORDS.get(calls, f"{calls} calls") if isinstance(calls, int) else calls,
                "map": ", \\; ".join(pmap),
                "note": step["note"],
                **(refs.source(red.source) if red is not None else refs.source(None)),
            })
        elif step["kind"] == "special-case":
            general, special = step["id"].rsplit(":", 1)[1].split(">")
            # The step's own problem: a chain may pass through special cases of other problems.
            step_problem = data.problems.get(step["id"].split(":")[1], problem)
            symbols = step_problem.symbols()
            pmap = [f"{render(Var(k))} \\mapsto {render(parse_expr(v, symbols))}" for k, v in step["parameter_map"].items()]
            current = set().union(*(
                variables(parse_expr(step["parameter_map"][var], symbols)) if var in step["parameter_map"] else {var}
                for var in current
            ))
            items.append({
                "kind": "special-case",
                "general": version_label(general).lower(),
                "special": version_label(special).lower(),
                "map": ", \\; ".join(pmap),
            })
        elif step["kind"] == "technique":
            _, tid, rule_id = step["id"].split(":")
            tech = data.entries["techniques"][tid]
            rule = next(x for x in tech.rules if x.id == rule_id)  # type: ignore[attr-defined]
            ap = next((a for a in tech.applies_to if a.problem == problem.id), None)  # type: ignore[attr-defined]
            src = refs.source(tech.source)  # type: ignore[attr-defined]
            out_var = render(Var(tech.output_parameter))  # type: ignore[attr-defined]
            in_var = render(Var(tech.input_parameter))  # type: ignore[attr-defined]
            exponent = f"{out_var} + o({out_var})" if rule.subexponential_factor else out_var
            kind = "deterministic" if rule.output_deterministic else "randomized"
            c_text, *extra = step["note"].split("; ")
            if "\\delta" in c_text:
                # the input is c^{k + o(k)} or a δ-family: (c + δ)^k for every δ > 0, so the
                # theorem gives the result for every δ > 0 (rulebook §9a)
                here = (f"here the input runs in time $({c_text})^{{{in_var}}} N^{{O(1)}}$ for every $\\delta > 0$, "
                        "so this holds for every $\\delta > 0$, with the base rounded up")
            else:
                here = f"here $c = {c_text}$, and the base is rounded up"
            if "las-vegas" in extra:
                here += ("; the input is a Las Vegas algorithm, stopped at twice its expected running time, "
                         "which gives one-sided error")
            items.append({
                "kind": "technique", "name": tech.name,  # type: ignore[attr-defined]
                "statement": rule.statement,
                "text": (f"an algorithm in time $c^{{{in_var}}} N^{{O(1)}}$ for the extension version gives a {kind} "
                         f"algorithm in time $({render(parse_expr(tech.base, ['c']))})^{{{exponent}}} N^{{O(1)}}$; "  # type: ignore[attr-defined]
                         + here),
                "because": f"{ap.setting.because} {ap.extension.because}" if ap else None,
                "refs": src["refs"],
            })
            current = {tech.output_parameter}  # type: ignore[attr-defined]
        elif step["kind"] == "projection":
            label = step["id"].split(":", 1)[1]
            if label == "drop-subtractions":
                items.append({"kind": "projection", "text": "Subtracted terms dropped (each is at most the term it is subtracted from)."})
            elif label == "composite":
                items.append({"kind": "projection", "text": (
                    "Subtracted parameters dropped: the bound depends only on a difference of parameters and grows "
                    "with it, and each subtracted parameter is nonnegative.")})
            else:
                mentions = lambda c, v: re.search(rf"(?<![A-Za-z]){re.escape(v)}(?![A-Za-z])", c) is not None  # noqa: E731
                used = [
                    c.constraint for c in problem.constraints
                    if mentions(c.constraint, label) and any(mentions(c.constraint, v) for v in current - {label})
                ]
                items.append({"kind": "projection", "onto": render(Var(label)), "constraints": used})
                current = {label}
    items.append({"kind": "end", "problem": problem.name, "shown": row["shown"], "shown_all": row.get("shown_all")})
    return items


STATUS_LABELS = {
    "relies-on-flagged": "relies on a result whose status keeps it out",
    "flagged": "flagged, under review",
    "unrepaired": "flawed: no fix known",
    "broken": "broken: the claim is false",
    "easily-fixable": "flawed: easily fixable",
}


def used_results(data: Dataset, alg: Algorithm) -> list[Algorithm]:
    """Every result alg relies on through `uses`, transitively."""
    algorithms = data.entries["algorithms"]
    seen: dict[str, Algorithm] = {}
    todo = list(alg.uses)
    while todo:
        u = todo.pop()
        if u not in seen and u in algorithms:
            seen[u] = algorithms[u]  # type: ignore[assignment]
            todo.extend(seen[u].uses)
    return [seen[k] for k in sorted(seen)]


def uses_items(data: Dataset, alg: Algorithm, refs: References) -> list[dict[str, Any]]:
    out = []
    for uid in alg.uses:
        u: Algorithm = data.entries["algorithms"][uid]  # type: ignore[assignment]
        src = refs.source(u.source)
        out.append({"id": uid, "problem_id": u.problem, "problem": data.problems[u.problem].name,
                    "refs": src["refs"], "statements": src["statements"]})
    return out


def flagged_rows(data: Dataset, d: Derivation, problem: Problem, node: str, refs: References) -> list[dict[str, Any]]:
    """Results whose status keeps them out of derivation (rulebook A3), or that use such a
    result; they stay visible."""
    out = []
    for aid, alg in sorted(data.entries["algorithms"].items()):
        assert isinstance(alg, Algorithm)
        if alg.problem != problem.id:
            continue
        status, note = alg.status, alg.status_note
        if status in ("valid", "fixed"):
            bad = [u.id for u in used_results(data, alg) if u.status not in ("valid", "fixed")]
            if not bad:
                continue
            status, note = "relies-on-flagged", "Uses " + ", ".join(bad) + "."
        if node_key(problem, alg.proved_for)[1] != node:
            continue
        shown = display(parse_bound(alg.bound.as_stated, problem.symbols()), d.contexts[problem.id])
        src = refs.source(alg.source)
        out.append({
            "id": aid,
            "shown": shown.tex,
            "status": status,
            "status_label": STATUS_LABELS.get(status, status),
            "status_note": note,
            "refs": src["refs"],
            "statements": src["statements"],
            "proved_for": version_label(alg.proved_for).lower(),
        })
    return out


def space_tex(space: str) -> str | None:
    """A row's space as shown in a time–space frontier: None for polynomial space (shown in
    words), the running time's O* form for exponential space without a stated bound."""
    return None if space in ("poly", "time") else space


def frontier_tables(entries: list[dict[str, Any]], rows: dict[str, dict[str, Any]],
                    by_symbol: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    """Time–space frontiers (decided 23 November 2026), one table per parameter, slowest
    first: each point's running time, its space and the cited results."""
    tables: dict[tuple[str, ...], dict[str, Any]] = {}
    for e in entries:
        key = tuple(e["parameters"])
        table = tables.setdefault(key, {
            "parameters": list(key),
            "param_tex": ", ".join(by_symbol[p]["tex"] if p in by_symbol else p for p in key),
            "points": [],
        })
        cited = [rows[i] for i in e["cite"] if i in rows]
        if not cited:
            continue
        first = cited[0]
        refs = []
        for r in cited:
            refs += [x for x in r["refs"] if x not in refs]
        table["points"].append({
            "row": first,
            "space": first["space"],
            "space_tex": space_tex(first["space"]),
            "refs": refs,
            "derived": any(r["origin"] == "derived" for r in cited),
        })
    return [tb for tb in tables.values() if len(tb["points"]) >= 2]


def _slice_text(w: str | None) -> str | None:
    """A witness for readers: 'witness: k = t, n = t' becomes '$k = t$, $n = t$ as $t \\to \\infty$'."""
    if not w:
        return None
    if not w.startswith("witness: "):
        return w
    parts = [p.strip() for p in w[len("witness: "):].split(",")]
    tex = ", ".join(f"${p.replace('sqrt t', '\\sqrt{t}')}$" for p in parts)
    return f"along {tex} as $t \\to \\infty$"


def problem_page(data: Dataset, d: Derivation, derived: dict[str, Any], pid: str) -> dict[str, Any]:
    problem = data.problems[pid]
    refs = References(data)
    params = parameter_info(data, problem)
    order: dict[str, float] = {p["symbol"]: i for i, p in enumerate(params)}
    by_symbol = {p["symbol"]: p for p in params}
    nodes_rows: dict[str, list[dict]] = derived["problems"].get(pid, {})
    # a composite parameter ("m - k") comes right after the last of its variables
    for rs in nodes_rows.values():
        for row in rs:
            if row.get("composite"):
                (key,) = row["parameters"]
                order[key] = max((order.get(v, 98) for v in row["parameter_variables"]), default=98) + 0.5
    overview: dict[str, list[dict]] = derived["overview"].get(pid, {})
    main = main_parameters(problem)
    variables_of = {row["parameters"][0]: row["parameter_variables"]
                    for rs in nodes_rows.values() for row in rs if row.get("composite")}
    shown_of = {row["id"]: row["shown"] for rs in nodes_rows.values() for row in rs}
    shown_all_of = {row["id"]: row["shown_all"] for rs in nodes_rows.values() for row in rs if row.get("shown_all")}

    def enrich(row: dict[str, Any]) -> dict[str, Any]:
        alg: Algorithm = data.entries["algorithms"][row["algorithm"]]  # type: ignore[assignment]
        chain_randomized = any(s["type"] in ("polytime-randomized",) for s in row["chain"])
        src = refs.source(alg.source)
        out = dict(row)
        out["refs"] = src["refs"]
        out["statements"] = src["statements"]
        out["source_note"] = src["note"]
        out["uses"] = [{**u, "same": u["problem_id"] == pid} for u in uses_items(data, alg, refs)]
        out["props"] = property_words(row, alg, chain_randomized)
        out["proved_for"] = version_label(alg.proved_for).lower()
        out["proved_for_problem"] = None if alg.problem == pid else data.problems[alg.problem].name
        out["from_problem"] = None if alg.problem == pid else {"id": alg.problem, "name": data.problems[alg.problem].name}
        out["flag_text"] = [FLAG_TEXT.get(f, f) for f in row["flags"]]
        out["review_tags"] = review_tags(data, alg, row["flags"])
        # a composite parameter is keyed by its TeX ("m - k"; rulebook §7)
        out["param_tex"] = ", ".join(by_symbol[p]["tex"] if p in by_symbol else p for p in row["parameters"])
        out["param_order"] = [order.get(p, 99) for p in row["parameters"]]
        out["chain_items"] = chain_items(data, d, row, refs, problem) if row["chain"] else []
        out["certificates"] = [
            {"by_shown": shown_of.get(c["by"], c["by"]), "by_shown_all": shown_all_of.get(c["by"]), "rule": c["proof"]["rule"],
             "raised": c["proof"].get("raised"), "steps": c["proof"].get("steps", [])}
            for c in derived.get("certificates", {}).get(row["id"], [])
        ]
        return out

    def sort_key(r: dict[str, Any]) -> tuple:
        # the problem's own results first, then direct before derived, newest first
        return (r["param_order"], r.get("from_problem") is not None, r["origin"] != "direct", -(r["year"] or 0))

    # Overview first, so its citations get the low numbers.
    nodes = {}
    for node in sorted(set(nodes_rows) | {node_key(problem, v)[1] for v in problem.versions}):
        rows = nodes_rows.get(node, [])
        enriched_by_id: dict[str, dict] = {}
        groups: dict[tuple[str, ...], list[dict]] = {}
        def entry_order(entry: dict) -> list[int]:
            first = next(r for r in rows if r["id"] == entry["cite"][0])
            return [order.get(x, 99) for x in first["parameters"]]

        for entry in sorted(overview.get(node, []), key=entry_order):
            cited = []
            for rid in entry["cite"]:
                row = next(r for r in rows if r["id"] == rid)
                enriched_by_id[rid] = enrich(row)
                cited.append(enriched_by_id[rid])
            params_key = tuple(cited[0]["parameters"])
            groups.setdefault(params_key, []).append({"cite": cited, "year": entry["year"], "members": entry["members"], "beaten_by": []})
        # unverified results a reader can switch into the Overview (browser-stored, per result)
        for opt in derived.get("overview_optional", {}).get(pid, {}).get(node, []):
            row = next((r for r in rows if r["id"] == opt["id"]), None)
            if row is None:
                continue
            enriched_by_id[row["id"]] = enrich(row)
            beats = set(opt["beats"])
            for entries in groups.values():
                for e in entries:
                    if beats & set(e["members"]):
                        e["beaten_by"].append(row["id"])
            # one line per bound: an unverified result showing the same bound as another joins
            # its entry, which shows when any of them is included (20 November 2026)
            entries = groups.setdefault(tuple(row["parameters"]), [])
            same = next((e for e in entries if e.get("optional") and e["cite"][0]["shown"] == row["shown"]
                         and _ai_draft(e["cite"][0]) == _ai_draft(row)), None)
            if same is None:
                entries.append({"cite": [enriched_by_id[row["id"]]], "year": row["year"], "members": [row["id"]],
                                "beaten_by": [], "optional": True})
            else:
                same["members"].append(row["id"])
                same["cite"] = strongest(same["cite"] + [enriched_by_id[row["id"]]])
                same["year"] = min((y for y in (same["year"], row["year"]) if y is not None), default=None)
        # the Overview at the slider's other steps, with ω at its best claimed value (18 November
        # 2026, 2 January 2027): which entries each shows, and the entries only they show
        for level, table in (("in_no_ai", "overview_no_ai"), ("in_all", "overview_all")):
            level_groups = derived.get(table, {}).get(pid, {}).get(node, [])
            level_members = {m for g in level_groups for m in g["members"]}
            entries_now = [e for entries in groups.values() for e in entries]
            for e in entries_now:
                e[level] = bool(set(e["members"]) & level_members)
            for g in level_groups:
                # an entry of this step that rests on an AI draft only does not stand for a bound
                # that another source gives too
                same = [e for e in entries_now if set(e["members"]) & set(g["members"])]
                if any(not _ai_draft(e["cite"][0]) for e in same):
                    for e in same:
                        e[level] = e[level] and not _ai_draft(e["cite"][0])
                if same:
                    continue
                cited = []
                for rid in g["cite"]:
                    row = next(r for r in rows if r["id"] == rid)
                    enriched_by_id[rid] = enrich(row)
                    cited.append(enriched_by_id[rid])
                groups.setdefault(tuple(cited[0]["parameters"]), []).append(
                    {"cite": cited, "year": g["year"], "members": g["members"], "beaten_by": [], "in_no_ai": False,
                     "in_all": False, level: True, "only_all": True})
        for row in rows:
            if row["id"] not in enriched_by_id:
                enriched_by_id[row["id"]] = enrich(row)
        for key in list(groups):
            one_entry_per_bound(groups[key])
            groups[key] = merged_entries(groups[key])
            for e in groups[key]:
                e["lines"] = merged_lines(e["cite"])
        # the best non-galactic bounds below galactic ones (Serge, 26 December 2026), in each
        # step of the slider that shows a galactic bound, unless that view shows them already
        nongalactic = nongalactic_entries(groups, {
            level: derived.get(table, {}).get(pid, {}).get(node, []) for level, table in zip(
                LEVELS, ("overview_nongalactic", "overview_nongalactic_no_ai", "overview_nongalactic_all"))
        }, enriched_by_id, main)
        for e in nongalactic:
            e["lines"] = merged_lines(e["cite"])
            # on the line below the group's last galactic bound, or last if the group has none
            entries = groups.setdefault(tuple(e["cite"][0]["parameters"]), [])
            last = max((i for i, x in enumerate(entries) if any(r["properties"]["galactic"] for r in x["cite"])),
                       default=len(entries) - 1)
            entries.insert(last + 1 + sum(1 for x in entries[last + 1:] if x.get("nongalactic")), e)
        for entries in groups.values():
            for e in entries:
                e["chains"] = merged_chains(e["lines"])
        detail_rows = grouped_rows(sorted(enriched_by_id.values(), key=sort_key))
        tradeoffs = frontier_tables(derived.get("frontier", {}).get(pid, {}).get(node, []), enriched_by_id, by_symbol)
        # main parameters first: single ones in main order, then their combinations; the other
        # groups after them, folded on the page (26 December 2026)
        def group_vars(key: tuple[str, ...]) -> list[str]:
            return [v for p in key for v in variables_of.get(p, [p])]

        def is_main(key: tuple[str, ...]) -> bool:
            return all(v in main for v in group_vars(key))

        def group_order(kv: tuple) -> tuple:
            key = kv[0]
            if is_main(key):
                vs = group_vars(key)
                return (0, len(vs) > 1, sorted(main.index(v) for v in vs), [order.get(p, 99) for p in key])
            return (1, False, [], [order.get(p, 99) for p in key])

        ordered_groups = sorted(groups.items(), key=group_order)
        if ordered_groups and not is_main(ordered_groups[0][0]):
            unfolded = {ordered_groups[0][0]}  # no group by a main parameter: the first one shows
        else:
            unfolded = {key for key, _ in ordered_groups if is_main(key)}
        overview_out = []
        for key, entries in ordered_groups:
            symbols_tex = [by_symbol[p]["tex"] if p in by_symbol else p for p in key]
            names = [by_symbol[p]["short"] for p in key if p in by_symbol]
            # "By $k$ and $m$, solution size and number of sets in the family" (1 December
            # 2026); a composite parameter ("By $m - k$") has no short name
            # the parameters stand out and their names are muted (Serge, 27 December 2026)
            heading_params = _join([f"${t}$" for t in symbols_tex])
            heading_names = _join(names) if names and len(names) == len(key) else ""
            overview_out.append({
                "only_optional": all(e.get("optional") or e.get("only_all") for e in entries),
                "parameters": list(key),
                "main": key in unfolded,
                "heading_params": heading_params,
                "heading_names": heading_names,
                "heading": f"By {heading_params}" + (f", {heading_names}" if heading_names else ""),
                "symbols_tex": symbols_tex,
                "entries": entries,
                "tradeoffs": next((tb for tb in tradeoffs if tuple(tb["parameters"]) == key), None),
            })
        # bases with ω at its best published value, and at its best claimed value for the
        # history with preprints and unverified results included (18 November 2026)
        bases, bases_all = {}, {}
        results = d.results.get((pid, node), []) + [res for res, _ in d.superseded.get((pid, node), [])]
        for res in results:
            expr = ostar(res.bound, d.contexts[pid]).expr
            b, b_all = single_base(expr), single_base(expr, CLAIMED_VALUES)
            if b is not None:
                bases[res.id] = b
            if b_all is not None:
                bases_all[res.id] = b_all
        # beaten direct results are not in Details (rulebook version 3) but belong to the history;
        # they are cited only if they are records in one of the two histories
        older = [row for row in derived.get("superseded", {}).get(pid, {}).get(node, [])
                 if not row["properties"]["quantum"]]
        for row in older:
            row["refs"] = []
        hist = history(detail_rows + older, bases)
        hist_all = history(detail_rows + older, bases_all, include_all=True)
        hist_no_ai = history(detail_rows + older, bases_all, include_all=True, ai_drafts=False)
        older_ids = {row["id"]: row for row in older}
        for steps in [*hist.values(), *hist_no_ai.values(), *hist_all.values()]:
            for st in steps:
                row = older_ids.get(st["row"])
                if row is not None and not row["refs"]:
                    alg_old: Algorithm = data.entries["algorithms"][row["algorithm"]]  # type: ignore[assignment]
                    row["refs"] = refs.source(alg_old.source)["refs"]
                if row is not None:
                    st["refs"] = row["refs"]
        members = node_versions(node)
        group = next((g for g in problem.shared_bounds if sorted(g.versions) == sorted(members)), None)
        note = None
        if group is not None:
            names = _join([version_label(v).lower() for v in problem.versions if v in members])
            degs = {re.fullmatch(r".+-max-degree-(\d+)", v) for v in members}
            if None not in degs and len({m.group(1) for m in degs}) == 1:
                # "On graphs of maximum degree at most 3, the decision, optimisation and search
                # versions are equivalent …" rather than repeating "max degree 3" per version
                deg = next(iter(degs)).group(1)
                names = _join([version_label(v.rsplit("-max-degree-", 1)[0]).lower()
                               for v in problem.versions if v in members])
                note = (f"On graphs of maximum degree at most ${deg}$, the {names} versions are equivalent "
                        f"up to polynomial factors ({_sentence_fragment(group.because)}) and share these "
                        "bounds; each result names the version its paper proved.")
            if note is None:
                note = (f"The {names} versions are equivalent up to polynomial factors "
                        f"({_sentence_fragment(group.because)}) and share these bounds; "
                        "each result names the version its paper proved.")
        else:
            specials = [w for v in members if v in problem.versions for w, _ in problem.versions[v].specials()]
            if specials:
                names = _join([version_label(w).lower() for w in specials])
                note = f"Bounds for this version also hold for its special case ({names}), never the reverse."
        flagged = flagged_rows(data, d, problem, node, refs)
        shown_tex = [t for r in detail_rows + older + flagged
                     for t in [r.get("shown"), r.get("hover"), r.get("param_tex"), *r.get("conditions", [])] if t]
        shown_tex += [tb["param_tex"] for tb in tradeoffs]
        nodes[node] = {
            "used": [p["symbol"] for p in params if any(uses_symbol(t, p["tex"]) for t in shown_tex)],
            "overview": overview_out,
            # the folded groups' parameters, for the disclosure's label
            "folded": [_join([f"${t}$" for t in g["symbols_tex"]]) for g in overview_out if not g["main"]],
            "folded_label": ("; " if any(len(g["symbols_tex"]) > 1 for g in overview_out if not g["main"]) else ", ").join(
                _join([f"${t}$" for t in g["symbols_tex"]]) for g in overview_out if not g["main"]),
            "has_optional": any(e.get("optional") or e.get("only_all") or not e.get("in_all") or not e.get("in_no_ai")
                                for g in overview_out for e in g["entries"]),
            "rows": detail_rows,
            "tradeoffs": sorted(tradeoffs, key=lambda tb: [order.get(p, 99) for p in tb["parameters"]]),
            "flagged": flagged,
            "witnesses": [
                {"a": shown_of.get(w["a"], w["a"]), "b": shown_of.get(w["b"], w["b"]),
                 "a_all": shown_all_of.get(w["a"]), "b_all": shown_all_of.get(w["b"]),
                 "ab": _slice_text(w["a_not_at_most_b"]), "ba": _slice_text(w["b_not_at_most_a"])}
                for w in derived.get("witnesses", {}).get(pid, {}).get(node, [])
                # two unspecified functions are shown alike, f(k), and explain nothing (29 December 2026)
                if any(shown.get(w["a"], shown_of.get(w["a"])) != shown.get(w["b"], shown_of.get(w["b"]))
                       for shown in (shown_of, shown_all_of))
            ],
            "note": note,
            "history": {
                p: {"param_tex": by_symbol[p]["tex"], "name": by_symbol[p]["short"], "steps": steps}
                for p, steps in hist.items() if p in by_symbol
            },
            # left out when it is the same as history_all
            "history_no_ai": None if hist_no_ai == hist_all else {
                p: {"param_tex": by_symbol[p]["tex"], "name": by_symbol[p]["short"], "steps": steps}
                for p, steps in hist_no_ai.items() if p in by_symbol
            },
            "history_all": {
                p: {"param_tex": by_symbol[p]["tex"], "name": by_symbol[p]["short"], "steps": steps}
                for p, steps in hist_all.items() if p in by_symbol
            },
        }

    versions = []
    for vid, v in problem.versions.items():
        # a bounded-degree version is chosen with the "Maximum degree" menu next to the tab of
        # its general version, not with a tab of its own (21 November 2026)
        m = re.fullmatch(r"(.+)-max-degree-(\d+)", vid)
        base, degree = (m.group(1), int(m.group(2))) if m and m.group(1) in problem.versions else (vid, None)
        defined = " ".join(re.findall(r"\$([^$]+)\$", " ".join(t for t in (v.input, v.question, v.goal) if t)))
        node_id = node_key(problem, vid)[1]
        versions.append({
            "id": vid,
            "base": base,
            "degree": degree,
            "label": version_label(vid),
            "tab_label": version_label(base),
            "kind": v.kind,
            "input": v.input,
            "question": v.question,
            "goal": v.goal,
            # the version's own complexity, when recorded (1 January 2027)
            "complexity": {"class": v.complexity.class_, **refs.source(v.complexity.source)} if v.complexity else None,
            "node": node_id,
            "default": vid == problem.default_version,
            # the parameters this version's results use that its definition does not define,
            # stated below the definition (1 December 2026)
            "undefined_parameters": [
                {"tex": by_symbol[sym]["tex"], "meaning": with_article(by_symbol[sym]["meaning"])}
                for sym in nodes.get(node_id, {}).get("used", []) if not uses_symbol(defined, by_symbol[sym]["tex"])
            ],
        })

    degrees = sorted({v["degree"] for v in versions if v["degree"] is not None})

    complexity_src = refs.source(problem.complexity.source)
    reductions = reduction_lists(data, problem, refs)
    related = [
        {"id": r.problem, "name": data.problems[r.problem].name, "relation": r.relation}
        for r in problem.related if r.problem in data.problems
    ]
    impls = implementations(data, problem)
    complexity_paper = (
        data.papers[problem.complexity.source.paper]
        if isinstance(problem.complexity.source, PaperSource) else None
    )
    return {
        "id": pid,
        "name": problem.name,
        "aliases": problem.aliases,
        "category": problem.category,
        "complexity": {
            "class": problem.complexity.class_,
            "short": short_citation(complexity_paper) if complexity_paper else None,
            **complexity_src,
        },
        "parameters": params,
        "constraints": [{"tex": c.constraint, "because": c.because} for c in problem.constraints],
        "versions": versions,
        "degrees": degrees,
        "default_version": problem.default_version,
        "nodes": nodes,
        "reductions": reductions,
        "related": related,
        "implementations": impls,
        "lean": problem.lean.model_dump(mode="json"),
        "references": refs.listing(),
        "review": problem.review.model_dump(mode="json"),
    }


def reduction_lists(data: Dataset, problem: Problem, refs: References) -> dict[str, list[dict[str, Any]]]:
    out: dict[str, list[dict[str, Any]]] = {"from": [], "to": []}
    for rid, red in sorted(data.entries["reductions"].items()):
        assert isinstance(red, Reduction)
        if problem.id not in (red.from_.problem, red.to.problem):
            continue
        frm, to = data.problems[red.from_.problem], data.problems[red.to.problem]
        symbols = frm.symbols() | to.symbols()
        pmap = []
        for k, v in red.parameter_map.items():
            try:
                tex = render(parse_expr(v, symbols))
            except Exception:
                tex = v
            pmap.append({"from": render(Var(k)), "to": tex, "identity": tex == render(Var(k))})
        entry = {
            "id": rid,
            "from": {"id": frm.id, "name": frm.name, "version": version_label(red.from_.version).lower()},
            "to": {"id": to.id, "name": to.name, "version": version_label(red.to.version).lower()},
            "type": REDUCTION_TYPES[red.type],
            "calls": red.calls,
            "time": red.time,
            "map": pmap,
            "map_tex": ", \\; ".join(f"{p['from']} \\mapsto {p['to']}" for p in pmap),
            "changed_tex": ", \\; ".join(f"{p['from']} \\mapsto {p['to']}" for p in pmap if not p["identity"]),
            "variants": [v.note for v in red.variants],
            "formal": red.formal.status,
            **refs.source(red.source),
        }
        # "From X": reductions into this problem from X; "To Y": from this problem to Y
        if red.to.problem == problem.id and red.from_.problem != problem.id:
            out["from"].append(entry)
        if red.from_.problem == problem.id:
            out["to"].append(entry)
    return out


def implementations(data: Dataset, problem: Problem) -> dict[str, Any] | None:
    if problem.implementations is None:
        return None
    items = []
    for iid in problem.implementations.ranked:
        impl: Implementation = data.entries["implementations"][iid]  # type: ignore[assignment]
        solves = next(s for s in impl.solves if s.problem == problem.id and s.exact)
        items.append({
            "id": impl.id,
            "name": impl.name,
            "url": impl.url,
            "language": impl.language,
            "licence": impl.licence,
            "versions": [version_label(v).lower() for v in solves.versions] or [version_label(problem.default_version).lower()],
            "versions_text": _join([version_label(v).lower() for v in solves.versions] or [version_label(problem.default_version).lower()]),
            "note": solves.note,
            "facts": [
                {"fact": f.fact, "source": f.source, "as_of": f.as_of.isoformat() if f.as_of else None,
                 "urls": re.findall(r"https?://[^\s;)]+", f.source),
                 "label": re.sub(r"https?://\S+\s*", "", f.source).strip(" ;").strip("()") or None}
                for f in impl.facts
            ],
        })
    return {"as_of": problem.implementations.as_of.isoformat(), "note": problem.implementations.note, "items": items}


# --- the whole site -------------------------------------------------------------------------------


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower().replace("#", "sharp-")).strip("-")


def build(data: Dataset, d: Derivation, out_dir: Path, signals_path: Path | None = None) -> dict[str, Any]:
    CONSTANT_VALUES.clear()
    CLAIMED_VALUES.clear()
    for cid, const in data.entries["constants"].items():
        v = constant_best(const, claimed=False)  # type: ignore[arg-type]
        if v is not None:
            CONSTANT_VALUES[cid] = v
        v = constant_best(const, claimed=True)  # type: ignore[arg-type]
        if v is not None:
            CLAIMED_VALUES[cid] = v
    derived = to_json(data, d)
    pages = {pid: problem_page(data, d, derived, pid) for pid in sorted(data.problems)}
    def front_bounds(pid: str) -> list[dict[str, Any]]:
        """The default version's Overview entries; those from preprints and unverified papers
        are marked optional, shown only when the reader includes them (decided 18 November 2026)."""
        page = pages[pid]
        default_node = node_key(data.problems[pid], data.problems[pid].default_version)[1]
        bounds = []
        for group in page["nodes"].get(default_node, {}).get("overview", []):
            if not group["main"]:
                continue  # folded on the problem page, left out here (26 December 2026)
            for entry in group["entries"]:
                r = entry["cite"][0]
                nongal = bool(entry.get("nongalactic"))
                # a bound that another cited paper also gives does not rest on the AI-generated one
                tagged = next((c for c in entry["cite"] if "ai-unchecked" not in c["flags"] and all(
                    c["properties"][k] == r["properties"][k] for k in ("deterministic", "galactic"))), r)
                bounds.append({"shown": r.get("shown_practical", r["shown"]) if nongal else r["shown"],
                               "shown_all": None if nongal else r.get("shown_all"), "params": group["symbols_tex"],
                               "derived": r["origin"] == "derived", "galactic": r["properties"]["galactic"],
                               "nongalactic": nongal, "review_tags": tagged["review_tags"],
                               "deterministic": r["properties"]["deterministic"], "year": entry["year"],
                               "optional": bool(entry.get("optional")),
                               "id": " ".join(entry["members"]) if entry.get("optional") else r["id"],
                               "beaten_by": entry["beaten_by"], "flags": r["flags"],
                               "in_no_ai": bool(entry.get("in_no_ai")), "in_all": bool(entry.get("in_all")),
                               "only_all": bool(entry.get("only_all"))})
        return bounds

    # Categories list their problems in prominence order (src/pear/prominence.py, 21 November
    # 2026). Nothing about prominence reaches the site: no scores, no ranks, no mention (Serge,
    # 21 November 2026); the order is the only trace. The index (search list) is alphabetical.
    signals = load_signals(signals_path) if signals_path else None
    prom = scores(data, signals)
    order = sorted(pages, key=lambda pid: (-prom[pid]["score"], data.problems[pid].name.lower()))
    def folded(pid: str) -> int:
        node = node_key(data.problems[pid], data.problems[pid].default_version)[1]
        return len(pages[pid]["nodes"].get(node, {}).get("folded", []))

    entry = {pid: {"name": data.problems[pid].name, "id": pid, "slug": pid, "category": data.problems[pid].category,
                   "subcategory": data.problems[pid].subcategory, "bounds": front_bounds(pid), "more_params": folded(pid)} for pid in order}
    index = sorted(entry.values(), key=lambda e: e["name"].lower())
    categories = []
    for cat in get_args(Category):
        members = [entry[pid] for pid in order if entry[pid]["category"] == cat]
        if members:
            plural, more = CATEGORY_NAMES[cat]
            categories.append({"id": cat, "plural": plural, "more": more, "count": len(members),
                               "top": members[:FRONT_PAGE_TOP], "problems": members,
                               "subcategories": _subcategories(members)})
    for c in categories:
        c["others"] = [{"id": o["id"], "plural": o["plural"], "count": o["count"]} for o in categories if o["id"] != c["id"]]
    site = {
        "generated": dt.date.today().isoformat(),
        "rulebook_version": derived["rulebook_version"],
        "index": index,
        "categories": categories,
        "front_page_top": FRONT_PAGE_TOP,
        "galactic_text": GALACTIC_TEXT,
        "tag_legend": TAG_LEGEND,
        "pages": pages,
        "problem_names": {pid: p.name for pid, p in data.problems.items()},
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    # the pages leave out who decided what and the working notes; the data keeps them (26 December 2026)
    site = public(site)
    (out_dir / "site.json").write_text(json.dumps(site, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    write_entries(data, derived, out_dir / "entries")
    return site


def write_entries(data: Dataset, derived: dict[str, Any], out: Path) -> None:
    """One JSON file per entry, as in the data (CC0), problems with their kept results."""
    for folder, entries in data.entries.items():
        for eid, entry in entries.items():
            obj = entry.model_dump(mode="json", by_alias=True, exclude_defaults=False)
            if folder == "problems":
                obj["results"] = derived["problems"].get(eid, {})
                obj["overview"] = derived["overview"].get(eid, {})
                obj["rulebook_version"] = derived["rulebook_version"]
            path = out / folder / f"{eid}.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


__all__ = ["build", "single_base", "history", "paper_version_label", "parameter_info"]
