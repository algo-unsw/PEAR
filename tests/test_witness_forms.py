"""Witnesses through polynomial atoms (3 December 2026, docs/specs/bounds.md §5): a sum that is
a polynomial in the variables, such as k - 2, m - k or n^2/4 - k, is evaluated exactly along
a slice, and slices may hold such a sum at the constant 2.

Every bound here is arithmetic only, not a research claim.
"""

from __future__ import annotations

from fractions import Fraction as F

import pytest

from pear.bounds import build_context, parse_bound
from pear.bounds.compare import Relation, analyse, compare_ostar, refuted
from pear.bounds.disprove import poly_label

SYMS = {"n", "m", "N", "k", "s", "tw", "pw", "fes"}
CTX = build_context(SYMS, [r"k \le n", r"s \le n", r"m \le n(n - 1)/2", r"tw \le pw", r"pw \le n", r"fes \le m"])


def P(s: str):
    return analyse(parse_bound(s, SYMS))


@pytest.mark.parametrize(
    ("a", "b"),
    [
        # a base with a subtracted constant: (k - 2)^k has no lower estimate in the normal form
        (r"O((k - 2)^{k} k! n + n m)", r"O^*(1.62^{n})"),
        (r"O((k - 2)^{k} k! n + n m)", r"O(11.1^{\mathit{fes}} + n^{2} m)"),
        # a logarithm of a difference, inside an O(·) in the exponent
        (r"2^{O((m - k) \log(m - k))} n^{O(1)}", r"O^*(2^{n})"),
        # an o(·) of a difference: small only where m is within a constant of n(n - 1)/2
        (r"O^*(k^{9 (n (n - 1)/2 - m)/50 + o(n (n - 1)/2 - m)})", r"O^*(2^{n})"),
        # a growing base with a subtracted exponent
        (r"O(n^{2} + ((s - 1) + 2)^{n - k})", r"O(n^{k} k^{2})"),
        # a sum's lower estimate was its first term: 2k + 2 is 10 at k = 4, more than 2k = 8
        (r"O^*((2 k)^{\mathit{pw}})", r"O^*((2 k + 2)^{\mathit{tw}})"),
    ],
)
def test_incomparable_with_a_witness_each_way(a, b):
    assert compare_ostar(P(a), P(b), CTX) == Relation.INCOMPARABLE
    assert compare_ostar(P(b), P(a), CTX) == Relation.INCOMPARABLE


def test_a_difference_held_at_a_constant():
    w = refuted(P(r"O^*(2^{n})"), P(r"O^*(k^{(n (n - 1)/2 - m) + o(n (n - 1)/2 - m)})"), CTX, "ostar")
    assert w is not None and "m = t^{2}/2 - t/2 - 2" in w


@pytest.mark.parametrize(
    ("a", "b"),
    [
        (r"O^*((k - 2)^{k})", r"O^*(k^{k})"),  # true: k - 2 <= k
        (r"O^*(2^{m - k})", r"O^*(2^{m})"),
        (r"O^*(2^{O((m - k) \log(m - k))})", r"O^*(2^{O(m \log m)})"),
        (r"O^*((k + 2)^{n - k})", r"O^*((k + 2)^{n})"),
    ],
)
def test_no_witness_against_a_true_inequality(a, b):
    assert refuted(P(a), P(b), CTX, "ostar") is None


def test_poly_labels_read_as_tex():
    assert poly_label({F(2): F(1, 4), F(0): F(-2)}) == "t^{2}/4 - 2"
    assert poly_label({F(2): F(1, 2), F(1): F(-1, 2), F(0): F(-2)}) == "t^{2}/2 - t/2 - 2"
    assert poly_label({F(1): F(3), F(0): F(1)}) == "3t + 1"
    assert poly_label({F(1): F(1), F(0): F(-3)}) == "t-3"  # a label of the menu keeps its name
