"""The comparator cache beyond `decide` and `unordered` (3 December 2026)."""

from __future__ import annotations

import pytest

from pear.bounds import cache
from pear.bounds.compare import Analysed, analyse, build_context, explain, le, refuted, witness
from pear.bounds.display import display, ostar
from pear.bounds.expr import parse_bound
from pear.bounds.numeric import samples

SYMS = {"n", "m", "k"}
CTX = build_context(SYMS, ["k \\le n", "m \\le n^{2}"])


def P(text: str):  # noqa: ANN201
    return parse_bound(text, SYMS)


@pytest.fixture
def fresh(monkeypatch, tmp_path):  # noqa: ANN001, ANN201
    monkeypatch.setattr(cache, "STORE", {name: {} for name in cache.TABLES})
    monkeypatch.setattr(cache, "ENABLED", [False])
    cache.load(tmp_path)
    return tmp_path


def _answers():  # noqa: ANN202
    a, b = analyse(P(r"O^*(2^{k})")), analyse(P(r"O^*(1.9^{n})"))
    c = analyse(P(r"O(1.5^{n} n^{2})"))
    return (
        le(a, b, CTX, "ostar"), le(c, b, CTX, "ostar"),
        refuted(a, b, CTX, "ostar"), witness(b, a, CTX),
        explain(c, b, CTX), ostar(P(r"O(1.5^{n} n^{2} + 2^{k} m)"), CTX),
        display(P(r"O(1.2^{2 k} n)"), CTX, derived=True),
        samples(["n", "m", "k"], ["k \\le n", "m \\le n^{2}"], {}, count=20),
    )


def test_every_table_is_filled_and_survives_a_round_trip(fresh):
    before = _answers()
    for name in ("le", "refuted", "explain", "ostar", "display", "samples"):
        assert cache.STORE[name], name
    cache.save(fresh)
    for table in cache.STORE.values():
        table.clear()
    assert cache.load(fresh) > 0
    hits = {name: dict(t) for name, t in cache.STORE.items()}
    assert _answers() == before
    assert {name: dict(t) for name, t in cache.STORE.items()} == hits  # answered from the cache


def test_cached_answers_equal_fresh_ones(fresh, monkeypatch):
    cached = _answers()
    monkeypatch.setattr(cache, "ENABLED", [False])
    assert _answers() == cached


def test_returned_values_are_copies(fresh):
    a, b = analyse(P(r"O(1.5^{n} n^{2})")), analyse(P(r"O^*(1.9^{n})"))
    first = explain(a, b, CTX)
    first["rule"] = "changed"
    assert explain(a, b, CTX)["rule"] != "changed"
    pts = samples(["n", "k"], ["k \\le n"], {}, count=5)
    pts[0]["n"] = -1.0
    assert samples(["n", "k"], ["k \\le n"], {}, count=5)[0]["n"] != -1.0


def test_only_analysed_bounds_as_analyse_returns_them_are_cached(fresh):
    a, b = analyse(P(r"O^*(1.5^{k})")), analyse(P(r"O^*(1.9^{n})"))
    other = Analysed(a.bound, None, a.fixed)  # same bound, other terms: never a cache hit
    assert le(a, b, CTX, "ostar")
    assert not le(other, b, CTX, "exact")
    assert (a.bound, b.bound, cache.fingerprint(CTX), "ostar", (False, None)) in cache.STORE["le"]
    assert (a.bound, b.bound, cache.fingerprint(CTX), "exact", (False, None)) not in cache.STORE["le"]


def test_keys_carry_the_comparator_modes(fresh):
    import sys

    compare = sys.modules["pear.bounds.compare"]

    a, b = analyse(P(r"O^*(2^{k})")), analyse(P(r"O^*(1.9^{n})"))
    le(a, b, CTX, "ostar")
    compare._IN_OSTAR[0] = True
    try:
        le(a, b, CTX, "ostar")
    finally:
        compare._IN_OSTAR[0] = False
    modes = {key[-1] for key in cache.STORE["le"] if key[:2] == (a.bound, b.bound)}
    assert modes == {(False, None), (True, None)}
