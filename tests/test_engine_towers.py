"""Comparator extensions of 1 December 2026 (docs/specs/bounds.md §5, "Double exponentials,
numbers in binary, binomials"): double exponentials, slices for variables that are not
polynomially bounded and for logarithmic parameter values, o(·) of A in witnesses, the
binomial theorem as an upper estimate, and numbers below a sum of variables.

Every bound here is arithmetic only, not a research claim.
"""

from __future__ import annotations

import pytest

from pear.bounds import build_context, compare, parse_bound
from pear.bounds.compare import analyse, le, refuted, witness
from pear.bounds.growth import TOWERS, is_tower

SYMS = {"n", "m", "N", "k", "t", "tw", "vc", "d", "x"}
CTX = build_context(SYMS, [r"k \le n", r"m \le n(n - 1)/2", r"tw \le vc", r"vc \le n"], not_poly_bounded=["t"])


def P(s: str):
    return parse_bound(s, SYMS)


def rel(a: str, b: str, ctx=CTX) -> str:  # noqa: ANN001
    return compare(P(a), P(b), ctx).value


# --- the normal form ----------------------------------------------------------------------------


@pytest.mark.parametrize("src", [
    r"O^*(2^{2^{O(k)}})", r"O^*(2^{k \cdot 2^{k - 1} + 3 k})", r"O^*(3^{k \cdot 3^{k}})", r"O(n^{2^{O(tw)}})",
    r"O^*(2^{d^{O(tw)}})", r"O^*(2^{d^{O(d)}})", r"O^*(2^{O(2^{vc} vc^{2})})", r"O^*(2^{(n k)^{O(n k)}})",
    r"O^*((2 \mathrm{e})^{k \cdot 2^{k} + o(k \cdot 2^{k})})",
])
def test_double_exponentials_are_in_the_class(src):
    a = analyse(P(src))
    assert a.terms is not None
    atoms = {v for t in a.terms for k in t.hi.terms for v, _ in k if is_tower(v)}
    assert atoms
    for v in atoms:  # the inner exponent: positive coefficients, no constant part
        inner = TOWERS[v]
        assert () not in inner.terms
        assert all(c.kind in ("exact", "big") and c.value > 0 for cs in inner.terms.values() for c in cs)


def test_constant_part_of_inner_exponent_becomes_a_factor():
    # 2^{k 2^{k-1}} = 2^{(1/2) k 2^k}: the atom is 2^k
    (term,) = analyse(P(r"O^*(2^{k \cdot 2^{k - 1}})")).terms
    ((key, cs),) = term.hi.terms.items()
    assert [c.value for c in cs] == [0.5]
    assert any(is_tower(v) for v, _ in key)


@pytest.mark.parametrize("src", [r"O^*(2^{2^{2^{k}}})", r"O^*(2^{2^{k - n}})", r"\tilde{O}(2^{2^{k}})"])
def test_outside_the_class_stays_unsupported(src):
    assert analyse(P(src)).terms is None


# --- proofs ------------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (r"O^*(2^{O(k^{2})})", r"O^*(2^{2^{O(k)}})", "<"),  # k^2 = o(2^{ck}) for every c > 0
        (r"O^*(2^{k \cdot 2^{k - 1} + 3 k})", r"O^*(3^{k \cdot 3^{k}})", "<"),  # 2^k = o(3^k)
        (r"O^*(2^{2^{k}})", r"O^*(2^{2^{k + 1}})", "<"),  # the same atom, twice as much
        (r"O^*(2^{2^{k}})", r"O^*(2^{2^{n}})", "<"),  # k <= n: a weak edge, 2^k <= 2^n
        (r"O^*(2^{2^{O(k)}})", r"O^*(2^{2^{O(n)}})", "<"),
        (r"O^*(2^{k 2^{k}})", r"O^*(2^{n 2^{n}})", "<"),
        # identical up to precision: A's (2e)^{o(...)} may be large, B's -k is exact
        (r"O^*((2 \mathrm{e})^{k \cdot 2^{k} - k})", r"O^*((2 \mathrm{e})^{k \cdot 2^{k} + o(k \cdot 2^{k})})", "<"),
        # each O(·) in an inner exponent is its own unknown, and B chooses after A
        (r"O^*(2^{2^{O(k)}})", r"O^*(2^{2^{O(k)}} k)", "="),
        (r"O^*(1.5^{n})", r"O^*(2^{(n k)^{O(n k)}})", "<"),
    ],
)
def test_double_exponentials_compare(a, b, expected):
    assert rel(a, b) == expected


# --- witnesses -------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("a", "b"),
    [
        (r"O^*(2^{2^{O(k)}})", r"O^*(3^{n})"),  # k = t against k = 4
        (r"O(n^{2^{O(tw)}})", r"O^*(2^{O(vc^{2})})"),
        (r"O^*(2^{2^{O(tw)}})", r"O^*(2^{O(vc \log vc)})"),
        (r"O^*(2^{vc^{O(tw)}})", r"O^*(2^{n})"),  # tw = vc = 4 against tw = vc = t
        (r"O^*(2^{O(2^{tw})})", r"O^*(2^{vc} \cdot 2^{2^{vc}})"),  # tw = vc = t: A's O(·) may be 2
    ],
)
def test_double_exponentials_are_incomparable(a, b):
    assert rel(a, b) == "?"


def test_an_atom_is_never_a_free_variable_of_a_slice():
    # with the atom 2^{2^k} as a variable of its own, a slice could set it to t while 2^{2^n}
    # stays 2, and "refute" a true comparison (found while writing this extension)
    a, b = analyse(P(r"O^*(2^{2^{k}})")), analyse(P(r"O^*(2^{2^{n}})"))
    assert le(a, b, CTX, "ostar")
    assert refuted(a, b, CTX, "ostar") is None
    w = witness(b, a, CTX)
    assert w is not None and "⇑" not in w


def test_atoms_with_the_same_leading_term_are_not_ordered_by_guesswork():
    # 2^{2^{O(tw)}} against 2^{2^{O(vc)}} with tw = vc = t: both inner coefficients unknown
    a, b = analyse(P(r"O^*(2^{2^{O(tw)}})")), analyse(P(r"O^*(2^{2^{O(vc)}})"))
    assert le(a, b, CTX, "ostar")  # tw <= vc and B's constant is chosen after A's
    assert refuted(a, b, CTX, "ostar") is None


@pytest.mark.parametrize(
    ("a", "b"),
    [
        # Subset Sum's target t is a number: t = 2^t on the slice (input size stays polynomial)
        (r"O^*(2^{n/2})", r"\tilde{O}(n^{2} t)"),
        (r"O^*(2^{n/2})", r"\tilde{O}(n^{3} t \log t)"),
    ],
)
def test_numbers_in_binary_get_witnesses(a, b):
    assert rel(a, b) == "?"
    w = witness(P(b), P(a), CTX)  # B is not at most A only where t is exponential in n
    assert w is not None and "t = 2^t" in w and "n = t," in w


def test_a_number_in_binary_against_an_exponential_in_it():
    assert rel(r"O^*(1.347^{t})", r"O^*(1.2377^{n})") == "?"


def test_exponential_values_only_for_numbers_in_binary():
    # x is polynomially bounded: x = 2^t is not a slice, and n^2 x is absorbed by O*'s
    # polynomial factor
    assert rel(r"\tilde{O}(n^{2} x)", r"O^*(2^{n/2})") == "<"
    assert witness(P(r"\tilde{O}(n^{2} x)"), P(r"O^*(2^{n/2})"), CTX) is None
    assert rel(r"\tilde{O}(n^{2} t)", r"O^*(2^{n/2})") == "?"  # t is not: t = 2^t


def test_logarithmic_parameter_values():
    # n^k against 2^{O(k^2)}: n^k is larger for k = √(log n)
    w = witness(P(r"O^*(n^{k})"), P(r"O^*(2^{O(k^{2})})"), CTX)
    assert w is not None and "k = sqrt log t" in w
    assert rel(r"O^*(2^{O(k^{2})})", r"O^*(n^{k})") == "?"


def test_o_of_a_is_a_witness_on_an_exactly_cancelled_level():
    # A's o(n) may be n / log log log n, so 2^{n - k + o(n)} is not at most 2^n (k = 2)
    assert rel(r"O^*(2^{n - k + o(n)})", r"O^*(2^{n})") == "?"
    # but B's o(n) is B's choice: 2^n is at most 2^{n + o(n)}
    assert rel(r"O^*(2^{n})", r"O^*(2^{n + o(n)})") == "<"


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        # O(·) and o(·) in exponents are two-sided (definition item 4): a minus sign in front
        # does not change their range, so A's -o(n) may be +n / log log log n, and B's may be
        # chosen as 0 or positive
        (r"O^*(2^{n - o(n)})", r"O^*(2^{n})", ">"),
        (r"O^*(2^{n})", r"O^*(2^{n - o(n)})", "<"),
        (r"O^*(2^{n - o(n)})", r"O^*(2^{n + o(n)})", "="),
        (r"O^*(2^{n - O(k)})", r"O^*(2^{n + k})", ">"),
    ],
)
def test_unknowns_in_exponents_are_two_sided(a, b, expected):
    assert rel(a, b) == expected


# --- binomials and numbers below sums -----------------------------------------------------------


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (r"O^*(\binom{n}{k})", r"O^*(2^{n})", "<"),  # a = 1
        (r"O^*(\binom{n}{k} 2^{n - k})", r"O^*(3^{n})", "<"),  # a = 1/2
        (r"O^*(\binom{n}{k} 2^{k})", r"O^*(3^{n})", "<"),  # a = 2
        (r"O^*(\binom{n}{k})", r"O^*(n^{k})", "<"),
        (r"O^*(\binom{n}{n/4})", r"O^*(2^{n})", "<"),
    ],
)
def test_binomial_theorem_estimates(a, b, expected):
    assert rel(a, b) == expected


def test_binomial_theorem_never_proves_a_false_bound():
    # \binom{n}{n/2} is 2^n / Θ(√n): not at most 1.9^n, nor \binom{n}{k} 2^{n-k} at most 2.9^n
    assert not le(analyse(P(r"O^*(\binom{n}{k})")), analyse(P(r"O^*(1.9^{n})")), CTX, "ostar")
    assert not le(analyse(P(r"O^*(\binom{n}{k} 2^{n - k})")), analyse(P(r"O^*(2.9^{n})")), CTX, "ostar")


def test_a_number_below_a_sum_of_variables():
    # every variable is at least 2, so d + 2 >= 4 > 3.0645
    assert rel(r"O^*(3.0645^{k})", r"O^*((d + 2)^{k})") == "<"
    assert rel(r"O^*(9^{k})", r"O^*((d + 2)^{k})") == "?"  # d = 2 against d = t
