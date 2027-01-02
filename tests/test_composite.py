"""Comparator rules from the review of 24 December 2026 (approved by Serge, 26 December):
composite arguments such as n - k (bounds §5 rule 10), x/O(g) read as Ω(x/g), constant
expressions in the base of a δ-family, and the numeric check reading O(g) as c·g."""

from __future__ import annotations

import pytest

from pear.bounds import Relation, build_context, compare, parse_bound, parse_expr
from pear.bounds.compare import compare_ostar
from pear.bounds.numeric import dominates

SYMS = {"n", "m", "k"}
CTX = build_context(SYMS, [r"k \le n", r"n \le m", r"m \le n^{2}"])
SUB = r"2^{O((n - k) \log \log(n - k)/\sqrt{\log(n - k)})}"


def P(s: str):
    return parse_bound(s, SYMS)


@pytest.mark.parametrize("a, b, rel", [
    # (a) both bounds use n and k only through n - k
    (r"O^*(1.25281^{n - k})", f"O^*({SUB})", Relation.WORSE),
    # (b) f(n - k) <= f(n) for f nondecreasing, as k >= 0
    (f"O^*({SUB})", r"O^*(2^{O(n \log \log n/\sqrt{\log n})})", Relation.BETTER),
    (r"O^*(2^{n/4})", f"O^*({SUB})", Relation.WORSE),
    (r"O^*(2^{0.114 m})", f"O^*({SUB})", Relation.WORSE),
    # (c) f(n) <= f(n + m) for f nondecreasing
    (r"O^*(2^{O((m + n) \log \log(m + n)/\sqrt{\log(m + n)})})", r"O^*(2^{O(n \log \log n/\sqrt{\log n})})", Relation.WORSE),
    (r"O^*(1.2252^{m + n})", r"O^*(2^{O((n + m) (\log \log(n + m))^{2}/\sqrt{\log(n + m)})})", Relation.WORSE),
])
def test_composite_arguments(a, b, rel):
    assert compare_ostar(P(a), P(b), CTX) == rel


def test_composite_rule_does_not_order_what_k_can_reverse():
    # 1.1^{n - k} is not at most 1.05^n: take k = 0
    assert compare_ostar(P(r"O^*(1.1^{n - k})"), P(r"O^*(1.05^{n})"), CTX) not in (Relation.BETTER, Relation.EQUAL)
    # and 1.05^n is not at most 1.1^{n - k}: take k = n
    assert compare_ostar(P(r"O^*(1.05^{n})"), P(r"O^*(1.1^{n - k})"), CTX) not in (Relation.BETTER, Relation.EQUAL)


def test_reciprocal_of_big_o_in_an_exponent():
    s = r"O^*(2^{n - n/O(\log^{2} n \cdot (\log \log n)^{2})})"
    assert compare_ostar(P(s), P(r"O^*(2^{n})"), CTX) == Relation.BETTER
    assert compare_ostar(P(r"O^*(2^{0.99 n})"), P(s), CTX) == Relation.BETTER


@pytest.mark.parametrize("base", [r"(1 + \sqrt{5})/2", "3/2", "1.618034"])
def test_constant_expression_plus_delta_in_a_base(base):
    fam = P(rf"O^*(({base} + \delta)^{{k}}) \text{{ for every }} \delta > 0")
    assert compare(fam, P(r"O^*(1.7743^{k})"), CTX) == Relation.BETTER


def test_numeric_check_reads_big_o_as_a_range_of_constants():
    pts = [{"n": 10.0 ** e} for e in (2, 4, 6, 9)]
    sub, full = parse_expr(r"2^{O(n/\sqrt{\log n})}", SYMS), parse_expr("2^{n}", SYMS)
    # c = 1000 makes the first larger at these sizes, c = 0.001 the second: no order either way
    assert dominates(sub, full, pts) is False and dominates(full, sub, pts) is False
    assert dominates(parse_expr(r"2^{(1 - \varepsilon) n}", SYMS), full, pts) is True


def test_a_sum_is_at_most_a_termwise_larger_sum():
    # (d) f(n + m) <= f(n + k m) for f nondecreasing, as k >= 1, though n and m are in both sums
    f = r"O^*(2^{O((X) (\log \log(X))^{2}/\sqrt{\log(X)})})"
    small, large = P(f.replace("X", "n + m")), P(f.replace("X", "n + k m"))
    assert compare_ostar(small, large, CTX) == Relation.BETTER
    from pear.bounds.compare import analyse, le
    assert le(analyse(small), analyse(large), CTX, "ostar")
    assert not le(analyse(large), analyse(small), CTX, "ostar")
    # no term of n + m may pay for two terms: n + k is not termwise at most m + k^2
    from pear.bounds.compare import _at_most_termwise
    e = lambda s: parse_expr(s, SYMS)  # noqa: E731
    assert _at_most_termwise(e("n + m"), e("n + k m"))
    assert not _at_most_termwise(e("n + m"), e("n m + k"))
    assert not _at_most_termwise(e("n + k m"), e("n + m"))
