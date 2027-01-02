"""Bound language and engine extensions of 1 December 2026: binomial coefficients, the Bell
estimates, the unspecified ε > 0, (x + δ) families, conditions on results, reader
certificates and the comparator cache (docs/specs/bounds.md, rulebook rule A4).

Every bound here is arithmetic only, not a research claim.
"""

from __future__ import annotations

import math

import pytest

from pear.bounds import build_context, compare, parse_bound, render_bound
from pear.bounds.numeric import log_value
from tests.test_derive import alg, dataset, problem, red

SYMS = {"n", "m", "N", "k", "t", "cvd"}
CTX = build_context(SYMS, [r"k \le n", r"m \le n^{2}", r"cvd \le n"], not_poly_bounded=["t"],
                    constants={"omega": (2.0, 2.25)})


def P(s: str):
    return parse_bound(s, SYMS)


# --- binomial coefficients (bounds §1, §4) -------------------------------------------------


@pytest.mark.parametrize("src", [r"O^*(\binom{n}{n/4})", r"O^*(\tbinom{n}{k})", r"O^*(\dbinom{n}{k} 2^{k})"])
def test_binomials_parse_and_render(src):
    shown = render_bound(P(src))
    assert r"\binom{n}{" in shown
    assert render_bound(P(shown)) == shown


def test_binomial_value():
    assert abs(log_value(P(r"\binom{n}{k}").expr, {"n": 50.0, "k": 10.0}) - math.log(math.comb(50, 10))) < 1e-9


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        # binom(n, n/4) = 2^{H(1/4) n} up to a polynomial, and 2^{H(1/4)} = 1.75478...
        (r"O^*(\binom{n}{n/4})", r"O^*(1.7548^{n})", "<"),
        (r"O^*(\binom{n}{n/4})", r"O^*(1.7547^{n})", ">"),
        (r"O^*(\binom{n}{n/2})", r"O^*(2^{n})", "="),  # 2^n / Θ(√n)
        (r"O^*(\binom{n}{n/3})", r"O^*(\binom{n}{n/4})", ">"),
    ],
)
def test_binomials_compare_by_entropy(a, b, expected):
    assert compare(P(a), P(b), CTX).value == expected


# --- Bell numbers, ε > 0 and (x + δ) families ----------------------------------------------------


def test_bell_estimates_leave_x_to_the_x_and_bell_incomparable():
    # cvd^cvd against B_n with cvd ≤ n: neither is at most the other on every slice
    assert compare(P(r"O^*(cvd^{cvd})"), P(r"O^*(B_{n})"), CTX).value == "?"


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (r"O^*(2^{(1 - \varepsilon) n})", r"O^*(2^{n})", "<"),
        # ε is some positive constant, perhaps tiny: any explicit base below 2 is better
        (r"O^*(2^{(1 - \varepsilon) n})", r"O^*(1.99^{n})", ">"),
    ],
)
def test_unspecified_epsilon(a, b, expected):
    assert compare(P(a), P(b), CTX).value == expected


@pytest.mark.parametrize(
    ("b", "expected"),
    [(r"O((0.46 k)^{n})", "<"), (r"O((0.45 k)^{n})", ">")],
)
def test_x_plus_delta_is_a_family(b, expected):
    a = r"O((0.4518 k + \delta)^{n}) \text{ for every } \delta > 0"
    assert compare(P(a), P(b), CTX).value == expected


# --- conditions on results (rulebook A4) ------------------------------------------------------------


def _conditional(aid, prob, bound, condition, params=("d",)):
    out = alg(aid, prob, bound, params=params)
    out["conditions"] = [{"condition": condition}]
    return out


def _overview_members(data, pid):
    from pear.derive import derive, to_json

    out = to_json(data, derive(data))
    return [e["members"] for e in out["overview"][pid]["decision"]], out


def test_a_conditional_result_never_beats_an_unconditional_one():
    data = dataset(
        problem("p", params=("d",), constraints=[r"d \ge 2"]),
        alg("brute", "p", r"O^*(d^{n})", params=("d",)),
        _conditional("fast", "p", r"O^*((0.5 d)^{n})", r"d \ge 4"),
    )
    groups, out = _overview_members(data, "p")
    assert sorted(m for g in groups for m in g) == ["brute", "fast"]
    fast = next(r for r in out["problems"]["p"]["decision"] if r["id"] == "fast")
    assert fast["conditions"] == [r"d \ge 4"]


def test_an_unconditional_result_beats_a_conditional_one():
    data = dataset(
        problem("p", params=("d",), constraints=[r"d \ge 2"]),
        alg("fast", "p", r"O^*((0.5 d)^{n})", params=("d",)),
        _conditional("slow", "p", r"O^*(d^{n})", r"d \ge 4"),
    )
    groups, _ = _overview_members(data, "p")
    assert groups == [["fast"]]


def test_conditional_results_are_not_transferred():
    data = dataset(
        problem("p", params=("d",)),
        problem("q", params=("d",)),
        _conditional("fast", "p", r"O^*((0.5 d)^{n})", r"d \ge 4"),
        red("r", "p", "q", {"n": "n", "m": "m", "d": "d"}),
    )
    from pear.derive import derive, to_json

    out = to_json(data, derive(data))
    assert out["problems"].get("q", {}).get("decision", []) == []


@pytest.mark.parametrize(("condition", "message"), [(r"d \ge 4 \le 5", "one relation"), (r"z \ge 4", "z"),
                                                  (r"3 \mid z", "z"), (r"x \mid d", "one relation")])
def test_conditions_are_validated(condition, message):
    from pear.schema import ENTITY_TYPES
    from pear.validate import validate_raw

    raw = {folder: {} for folder in ENTITY_TYPES}
    raw["problems"]["p"] = problem("p", params=("d",))
    raw["algorithms"]["a"] = _conditional("a", "p", r"O^*(d^{n})", condition)
    _, issues = validate_raw(raw)
    assert any("conditions.0" in str(i) and message in str(i) for i in issues), [str(i) for i in issues]


def test_a_divisibility_condition_is_valid_and_shown_only():
    # Serge, 30 December 2026: `a \mid e` with a positive integer a, shown only
    from pear.schema import ENTITY_TYPES
    from pear.validate import usable_condition, validate_raw

    raw = {folder: {} for folder in ENTITY_TYPES}
    raw["problems"]["p"] = problem("p", params=("d",))
    raw["algorithms"]["a"] = _conditional("a", "p", r"O^*(d^{n})", r"3 \mid d")
    data, issues = validate_raw(raw)
    assert not [i for i in issues if "conditions" in str(i)], [str(i) for i in issues]
    assert not usable_condition(data.entries["problems"]["p"], r"3 \mid d")


# --- certificates for readers ---------------------------------------------------------------------


def test_explain_gives_checked_steps_and_witness_gives_a_slice():
    from pear.bounds.compare import explain, witness

    proof = explain(P(r"O^*(1.5^{k} + 2^{n})"), P(r"O^*(1.5^{n} + 2^{n} n)"), CTX)
    assert proof is not None and proof["steps"]
    assert [u["times"] for s in proof["steps"] for c in s["certificates"] for u in c.get("constraints_used", [])] \
        == ["0.584963"]  # log2 1.5, in decimals
    raised = explain(P(r"O^*(1.5^{k} 2^{n})"), P(r"O^*(1.5^{n} 2^{n})"), CTX)
    assert raised["rule"].startswith("identical statements after raising")
    assert all(c["method"] in ("trivial", "lp") for s in proof["steps"] for c in s.get("certificates", []))
    assert explain(P(r"O^*(2^{n})"), P(r"O^*(1.5^{n})"), CTX) is None
    assert witness(P(r"O^*(2^{k})"), P(r"O^*(1.9^{n})"), CTX)  # k may be n
    assert witness(P(r"O^*(1.5^{n})"), P(r"O^*(2^{n})"), CTX) is None


def test_constants_in_certificates_are_tex():
    from pear.bounds.compare import explain

    proof = explain(P(r"O^*(2^{\omega n / 3})"), P(r"O^*(2^{n})"), CTX)
    shown = [c["tex"] for s in proof["steps"] for k in s.get("certificates", []) for c in k.get("constants", [])]
    assert all(not t.startswith("\\expr") and "#" not in t for t in shown)


# --- the comparator cache -------------------------------------------------------------------------


def test_cache_round_trip(tmp_path, monkeypatch):
    from pear.bounds import cache

    monkeypatch.setattr(cache, "STORE", {name: {} for name in cache.TABLES})
    monkeypatch.setattr(cache, "ENABLED", [False])
    cache.load(tmp_path)
    before = compare(P(r"O^*(2^{k})"), P(r"O^*(1.9^{n})"), CTX).value
    assert sum(len(t) for t in cache.STORE.values()) > 0
    saved = cache.save(tmp_path)
    assert saved.name == f"comparator-{cache.code_hash()}.pickle"
    (tmp_path / "comparator-stale.pickle").write_bytes(b"old")
    cache.save(tmp_path)
    assert not (tmp_path / "comparator-stale.pickle").exists()  # other code's caches are dropped
    monkeypatch.setattr(cache, "STORE", {name: {} for name in cache.TABLES})
    assert cache.load(tmp_path) > 0
    assert compare(P(r"O^*(2^{k})"), P(r"O^*(1.9^{n})"), CTX).value == before


def test_constant_base_names_are_stable():
    # hash() of strings changes between Python runs; cached keys must not
    import hashlib

    from pear.bounds.growth import CONST_EXPRS, log_growth

    node = parse_bound(r"O^*((1 + 3 \cdot 2^{\omega - 1})^{n})", SYMS).expr
    log_growth(node, True)
    names = [k for k, v in CONST_EXPRS.items() if repr(v) in repr(node)]
    assert names and all(k == "expr#" + hashlib.sha256(repr(CONST_EXPRS[k]).encode()).hexdigest()[:16] for k in names)


def test_a_factor_in_the_unit_interval_is_dropped():
    # 22 December 2026: Golovnev, Kulikov and Mihajlin's 2^{(1 - 1/(2r^2+1)) n} is at most 2^n
    syms = {"n", "r"}
    ctx = build_context(syms, [r"1 \le r"])
    a, b = parse_bound(r"O^*(2^{(1 - 1/(2 r^{2} + 1)) n})", syms), parse_bound(r"O^*(2^{n})", syms)
    assert compare(a, b, ctx).value == "<"
