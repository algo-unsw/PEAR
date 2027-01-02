"""log log log x in exponents (proposed 2 January 2027, for Serge's review; bounds §2 and §5):
estimated through 1 <= log log log x <= log log x for x >= 16."""

from __future__ import annotations

import pytest

from pear.bounds import Relation, build_context, compare, parse_bound

SYMS = {"n", "m", "p", "k"}
CTX = build_context(SYMS, [r"k \le m", r"m \le n(n-1)/2", r"p \le n(n-1)/2"])


def P(s: str):
    return parse_bound(s, SYMS)


def t(x: str, triple: bool = True) -> str:
    tail = rf" \log\log\log({x})" if triple else ""
    return rf"2^{{O(({x})(\log\log({x}))^{{2}}/(\sqrt{{\log({x})}}{tail}))}}"


@pytest.mark.parametrize("a, b, rel", [
    (t("n"), r"O^*(1.5^n)", Relation.BETTER),
    (t("n"), t("n", triple=False), Relation.BETTER),
    (t("n"), r"2^{O(n \log\log n/\sqrt{\log n})}", Relation.WORSE),
    (t("n"), r"2^{O(n (\log\log n)^{2}/(\log n)^{1/4})}", Relation.BETTER),
    # composite arguments (§5 item 10)
    (t("n + m"), t("n + m"), Relation.EQUAL),
    (t("n + m"), t("m + n"), Relation.EQUAL),
    (t("n + m"), r"O^*(1.1^{n + m})", Relation.BETTER),
    (t("n + m"), t("n + m + p"), Relation.BETTER),
    (t("n"), t("n + m"), Relation.BETTER),
    # m can be quadratic in n, and n can be much larger than m
    (t("n + m"), r"O^*(2^n)", Relation.INCOMPARABLE),
    (t("n + m"), r"O^*(2^m)", Relation.INCOMPARABLE),
    (t("n + m"), r"O^*(1.84^k)", Relation.INCOMPARABLE),
])
def test_triple_logarithm(a, b, rel):
    assert compare(P(a), P(b), CTX) == rel


def test_what_the_estimate_loses_is_not_decided_wrongly():
    # (log log n)^{3/2} is smaller than (log log n)^2 / log log log n, but the estimate
    # log log log n <= log log n cannot show it
    rel = compare(P(t("n")), P(r"2^{O(n (\log\log n)^{3/2}/\sqrt{\log n})}"), CTX)
    assert rel in (Relation.UNDECIDED, Relation.WORSE)


def test_negative_powers_swap_the_estimates():
    a = r"2^{O(n (\log\log n)^{2} \log^{-1}\log\log n/\sqrt{\log n})}"
    assert compare(P(a), P(t("n", triple=False)), CTX) == Relation.BETTER
    assert compare(P(t("n", triple=False)), P(a), CTX) == Relation.WORSE
