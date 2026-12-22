"""The iterated logarithm \\log^* in the bound language (17 December 2026, proposed;
docs/specs/bounds.md §1 and §5, Implementation notes).

Every bound here is arithmetic only, not a research claim.
"""

from __future__ import annotations

import pytest

from pear.bounds import build_context, compare, parse_bound, render_bound
from pear.bounds.compare import Relation
from pear.bounds.numeric import log_star, value

SYMS = {"n", "m", "k"}
CTX = build_context(SYMS, [r"k \le n", r"m \le n(n - 1)"])


def P(s: str):
    return parse_bound(s, SYMS)


@pytest.mark.parametrize("src", [r"2^{O(k (1 + \log^* k))} (n + m)", r"2^{k \log^{*} k + O(k)} (n + m)"])
def test_parse_and_render(src):
    shown = render_bound(P(src))
    assert r"\log^{*} k" in shown
    assert render_bound(P(shown)) == shown


def test_value():
    assert [log_star(x) for x in (1, 2, 3, 4, 5, 16, 17, 65536, 65537)] == [0, 1, 2, 2, 3, 3, 4, 4, 5]
    assert value(P(r"2^{\log^* k}").expr, {"k": 16.0}) == 8.0


def test_estimates_order_against_other_shapes():
    a = P(r"2^{O(k (1 + \log^* k))} (n + m)")
    assert compare(a, P(r"O(k! 2^{o(k)} (n + m))"), CTX) == Relation.BETTER
    assert compare(a, P(r"2^{O(k \log\log k)} (n + m)"), CTX) == Relation.BETTER
    assert compare(a, P(r"2^{O(k)} (n + m)"), CTX) == Relation.WORSE
    assert compare(a, P(r"O(1.9977^{n})"), CTX) == Relation.INCOMPARABLE


def test_shared_log_star_as_free_variable():
    # 2^{k log* k + O(k)} ⪯ 2^{O(k(1 + log* k))}, which the estimates alone cannot show
    assert compare(P(r"2^{k \log^* k + O(k)} (n + m)"), P(r"2^{O(k (1 + \log^* k))} (n + m)"), CTX) == Relation.BETTER


# Review of 17 December 2026: bounds stored exactly as stated.
NSYMS = {"n", "N"}
NCTX = build_context(NSYMS, [r"n \le N"])


def test_near_power_of_two_base():
    def cmp(a, b):
        return compare(parse_bound(a, NSYMS), parse_bound(b, NSYMS), NCTX)
    assert cmp(r"O^*((2 - 10^{-40})^{n})", r"O^*(2^{n})") == Relation.BETTER
    assert cmp(r"O^*((2 + 10^{-40})^{n})", r"O^*(2^{n})") == Relation.WORSE
    assert cmp(r"O^*((2 - 10^{-40})^{n})", r"O^*(2^{0.988737 n})") == Relation.WORSE


def test_log_of_monomial_plus_constant():
    def cmp(a, b):
        return compare(parse_bound(a, NSYMS), parse_bound(b, NSYMS), NCTX)
    assert cmp(r"2^{O(n)} (\log(2n))^{2n} N^{O(1)}", r"2^{O(n)} (\log n)^{2n} N^{O(1)}") == Relation.EQUAL
    assert cmp(r"2^{O(n)} (\log(2n))^{2n} N^{O(1)}", r"2^{O(n)} N^{O(1)}") == Relation.WORSE


def test_power_with_unspecified_exponent_b3():
    # bounds B3, extended 22 December 2026: N^{f(n)} is beaten by explicit bounds in n and N
    def cmp(a, b):
        return compare(parse_bound(a, NSYMS), parse_bound(b, NSYMS), NCTX)
    assert cmp(r"N^{f(n)}", r"(\log n)^{O(n)} N^{O(1)}") == Relation.WORSE
    assert cmp(r"n^{O(n)} N^{O(1)}", r"N^{f(n)}") == Relation.BETTER
