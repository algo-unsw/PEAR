"""The sanity checks (docs/sanity-checks.md), on small pages with planted mistakes."""

import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

from pear import sanity as s

ROOT = Path(__file__).parent.parent


def row(rid, shown, params=("n",), beaten_by=(), certificates=(), quantum=False, year=2020, flags=(), det=True, **more):
    return {"id": rid, "shown": shown, "parameters": list(params), "beaten_by": list(beaten_by), "conditions": [],
            "certificates": [{"by_shown": c} for c in certificates], "year": year, "flags": list(flags), "chain": [],
            "properties": {"deterministic": det, "polynomial_space": True, "constructive": True, "quantum": quantum}} | more


def site(rows, overview=(), versions=("decision",), cls="NP-complete", witnesses=(), steps=()):
    by_id = {r["id"]: r for r in rows}
    node = {"rows": rows, "witnesses": list(witnesses),
            "overview": [{"parameters": ["n"], "entries": [{"cite": [by_id[i]]} for i in overview]}],
            "history_all": {"n": {"steps": list(steps)}} if steps else {}}
    return {"pages": {"p": {"complexity": {"class": cls}, "nodes": {"decision": node},
                            "versions": [{"id": v, "node": v} for v in versions]}}}


def checks(page, bases=None):
    return {f.check for f in s.check_site(page, {("p", "decision"): bases or {}})}


def test_a_clean_page_has_no_findings():
    page = site([row("a", "O^*(1.2^{n})"), row("b", "O^*(2^{n})", beaten_by=["a"], certificates=["O^*(1.2^{n})"])], ["a"])
    assert checks(page, {"a": 1.2, "b": 2.0}) == set()


def test_independent_set_of_29_december_2026():
    # one of several bounds shown the same had a "Why beaten", naming a bound shown the same
    page = site([row("a", "O^*(2^{n})"), row("b", "O^*(2^{n})", beaten_by=["a"], certificates=["O^*(2^{n})"])], ["a"])
    assert checks(page) == {"beaten-by-same", "beaten-unevenly"}


@pytest.mark.parametrize(("rows", "overview", "bases", "check"), [
    ([row("a", "O^*(2^{n})", beaten_by=["b"]), row("b", "O^*(3^{n})", beaten_by=["a"])], ["a"], {}, "beaten-both-ways"),
    ([row("a", "O^*(2^{n})", beaten_by=["b"]), row("b", "O^*(3^{n})")], ["b"], {"a": 2.0, "b": 3.0}, "beaten-by-slower"),
    ([row("a", "O^*(2^{n})"), row("b", "O^*(3^{n})")], ["a", "b"], {"a": 2.0, "b": 3.0}, "overview-worse"),
    ([row("a", "O^*(2^{n})"), row("b", "O^*(3^{n})")], ["b"], {"a": 2.0, "b": 3.0}, "overview-misses"),
    ([row("a", "O^*(1.2^{n})")], ["a"], {"a": 1.2345}, "rounding"),
    ([row("a", "O^*(2^{n})"), row("b", "O^*(2^{n})", det=False)], ["a", "b"], {}, "shown-twice"),
    ([row("a", "O^*(1)")], ["a"], {}, "polynomial"),
    ([row("a", "O^*(2^{O(\\sqrt{n})})", year=2012)], ["a"], {}, "early-subexponential"),
    ([row("a", "O^*(2^{n})"), row("q", "O^*(1.2^{n})", quantum=True)], ["a"], {"a": 2.0, "q": 1.2}, "quantum-speedup"),
    ([row("a", "O^*(2^{n})")], [], {}, "empty-overview"),
    ([row("a", "O^*(2^{n})", source_note="TODO(verify): the page")], ["a"], {}, "text"),
    ([row("a", "O^*(2^{n})", source_note="By $n")], ["a"], {}, "text"),
    ([row("a", "O^*(2^{n})", chain=[{"kind": "reduction", "to": "q", "from": "r"}, {"kind": "reduction", "to": "r", "from": "q"}])],
     ["a"], {}, "chain-loops"),
])
def test_planted_mistakes_are_found(rows, overview, bases, check):
    assert check in checks(site(rows, overview), bases)


def test_overview_may_keep_a_slower_but_stronger_algorithm():
    page = site([row("a", "O^*(2^{n})", det=False), row("b", "O^*(3^{n})")], ["a", "b"])
    assert checks(page, {"a": 2.0, "b": 3.0}) == set()


def test_witness_between_bounds_shown_the_same():
    w = {"a": "O^*(f(k))", "b": "O^*(f(k))", "a_all": None, "b_all": None}
    assert checks(site([row("a", "O^*(2^{n})")], ["a"], witnesses=[w])) == {"kept-same"}


def test_big_jump_in_the_history():
    step = {"row": "a", "deterministic": True, "polynomial_space": True, "derived": False}
    steps = [{**step, "year": 2000, "base": 2.0}, {**step, "year": 2010, "base": 1.1}]
    assert checks(site([row("a", "O^*(1.1^{n})")], ["a"], steps=steps)) == {"big-jump"}


def test_easier_version_with_a_worse_bound():
    page = site([row("a", "O^*(5^{n})")], ["a"], versions=("decision", "optimisation"))
    page["pages"]["p"]["nodes"]["optimisation"] = site([row("b", "O^*(2^{n})")], ["b"])["pages"]["p"]["nodes"]["decision"]
    bases = {("p", "decision"): {"a": 5.0}, ("p", "optimisation"): {"b": 2.0}}
    assert [f.check for f in s.check_site(page, bases)] == ["easier-is-slower"]


def test_paper_dates_and_duplicates():
    def paper(title, year, arxiv=None, doi=None):
        return SimpleNamespace(title=title, versions={"v": SimpleNamespace(year=year, arxiv=arxiv, doi=doi)})

    data = SimpleNamespace(papers={"a": paper("A", 2012, "1211.0391v1"), "b": paper("B", 2016, "1211.0391v3"),
                                   "c": paper("C", 2011, "1211.0392v1"), "d": paper("D", 2020), "e": paper("d", 2021)})
    found = [(f.check, f.where) for f in s.paper_dates(data, datetime.date(2026, 12, 29))]
    assert found == [("arxiv-year", "c v"), ("same-title", "d e"), ("same-paper", "a b")]


def test_reviewed_findings_are_not_reported_again(tmp_path):
    f, g = s.suspicious("text", "p a", "x"), s.error("rounding", "p b", "y")
    path = tmp_path / "reviewed.yaml"
    path.write_text('- {key: "text: p a", reason: "right"}\n- {key: "text: gone", reason: "right"}\n')
    assert s.split_reviewed([f, g], path) == ([g], ["text: gone"])


def test_reviewed_list_gives_a_reason_for_every_key():
    import yaml

    entries = yaml.safe_load((ROOT / "docs/sanity-reviewed.yaml").read_text(encoding="utf-8"))
    assert all(set(e) == {"key", "reason"} and e["reason"].strip() for e in entries)
    assert len({e["key"] for e in entries}) == len(entries)
