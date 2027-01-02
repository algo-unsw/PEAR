"""Internal normal form of bounds (docs/specs/bounds.md §3). Never displayed.

A term t is represented by its growth exponent G = log2 t, a sum of monomials

    coef · Π_x x^α (log x)^β (log log x)^γ

The coefficient is exact (a real number, possibly minus or plus an infinitesimal,
as in log2(2 - ε) = 1 - ε'), or one of three unknowns:
  big     the unknown positive constant of an inner O(·)
  small   the unknown positive infinitesimal of an inner o(·) (one algorithm)
  family  the δ of "for every δ > 0" (a family of algorithms)

Each term gets two growth exponents: `hi` (an upper bound on log2 t, used when the
term is the one that must be small) and `lo` (a lower bound, used when it must be
large). They differ only where the language forces an estimate, e.g. log(n + m).
"""

from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field
from fractions import Fraction

from .expr import (
    Add,
    Asym,
    Bell,
    Binom,
    Bound,
    Const,
    Div,
    Fact,
    Func,
    Log,
    LogStar,
    Mul,
    Node,
    Num,
    Poly,
    Pow,
    Sqrt,
    Var,
    constants,
    variables,
)

EPS = 1e-12


class UnsupportedBound(ValueError):
    """The expression is valid but outside what the comparator can reason about."""


Shape = tuple[Fraction, Fraction, Fraction]  # (α, β, γ)
Key = tuple[tuple[str, Shape], ...]  # sorted by variable; () is the constant monomial


@dataclass(frozen=True)
class Coef:
    kind: str  # exact | big | small | family | huge (little ω) | sym:<name> (a named constant such as ω)
    value: float  # exact: the real value; sym: the multiplier; otherwise the sign, +1 or -1
    shift: int = 0  # exact only: sign of an infinitesimal added to value

    @property
    def sign(self) -> int:
        if self.kind != "exact":
            return 1 if self.value > 0 else -1
        if abs(self.value) > EPS:
            return 1 if self.value > 0 else -1
        return self.shift

    @property
    def infinitesimal(self) -> bool:
        return self.kind in ("small", "family") or (self.kind == "exact" and abs(self.value) <= EPS)

    def neg(self) -> Coef:
        return Coef(self.kind, -self.value, -self.shift)


def exact(v: float | Fraction, shift: int = 0) -> Coef:
    return Coef("exact", float(v), shift)


def _sgn(x: float) -> int:
    return 0 if abs(x) <= EPS else (1 if x > 0 else -1)


def coef_mul(a: Coef, b: Coef) -> Coef:
    if a.kind == "exact" and b.kind == "exact":
        shift = _sgn(a.value * b.shift + b.value * a.shift)
        if shift == 0 and a.shift and b.shift:
            shift = a.shift * b.shift
        return Coef("exact", a.value * b.value, shift)
    if a.kind != "exact":
        a, b = b, a
    if a.kind == "exact":  # exact · unknown
        if a.sign == 0:
            return exact(0)
        if b.kind.startswith("sym:"):
            if a.infinitesimal:
                return Coef("small", a.sign * b.sign)  # ε · ω
            return Coef(b.kind, a.value * b.value)
        kind = b.kind
        if b.kind == "huge" and a.infinitesimal:
            raise UnsupportedBound("ε · ω(·)")
        if b.kind == "big" and a.infinitesimal:
            kind = "small"  # ε · O(1)
        return Coef(kind, a.sign * b.sign)
    if a.kind == b.kind and a.kind in ("big", "small"):
        return Coef(a.kind, a.sign * b.sign)
    if a.kind.startswith("sym:") != b.kind.startswith("sym:"):
        other = b if a.kind.startswith("sym:") else a
        if other.kind in ("big", "small"):
            return Coef(other.kind, a.sign * b.sign)  # ω · O(1)
    raise UnsupportedBound(f"cannot multiply {a.kind} and {b.kind} constants")


@dataclass
class Growth:
    """A sum of monomials, each with one or more coefficients of different kinds."""

    terms: dict[Key, list[Coef]] = field(default_factory=dict)

    def copy(self) -> Growth:
        return Growth({k: list(v) for k, v in self.terms.items()})

    def add_term(self, key: Key, c: Coef) -> None:
        bucket = self.terms.setdefault(key, [])
        if c.kind == "exact" or c.kind.startswith("sym:"):  # these add up symbolically
            for i, old in enumerate(bucket):
                if old.kind == c.kind:
                    v = old.value + c.value
                    s = _sgn(old.shift + c.shift) if (old.shift or c.shift) else 0
                    bucket[i] = Coef(c.kind, v, s)
                    break
            else:
                bucket.append(c)
        else:
            bucket.append(c)
        bucket[:] = [
            b for b in bucket
            if not ((b.kind == "exact" or b.kind.startswith("sym:")) and abs(b.value) <= EPS and b.shift == 0)
        ]
        if not bucket:
            del self.terms[key]

    def __add__(self, other: Growth) -> Growth:
        out = self.copy()
        for k, cs in other.terms.items():
            for c in cs:
                out.add_term(k, c)
        return out

    def __neg__(self) -> Growth:
        return Growth({k: [c.neg() for c in cs] for k, cs in self.terms.items()})

    def __sub__(self, other: Growth) -> Growth:
        return self + (-other)

    def scale(self, c: Coef) -> Growth:
        out = Growth()
        for k, cs in self.terms.items():
            for old in cs:
                out.add_term(k, coef_mul(old, c))
        return out

    def __mul__(self, other: Growth) -> Growth:
        out = Growth()
        for k1, cs1 in self.terms.items():
            for k2, cs2 in other.terms.items():
                key = key_mul(k1, k2)
                for a in cs1:
                    for b in cs2:
                        out.add_term(key, coef_mul(a, b))
        return out

    def variables(self) -> set[str]:
        return {v for key in self.terms for v, _ in key}

    def all_nonnegative(self) -> bool:
        return all(c.sign >= 0 for k, cs in self.terms.items() if k for c in cs)

    def single(self) -> tuple[Key, Coef] | None:
        if len(self.terms) == 1:
            (k, cs), = self.terms.items()
            if len(cs) == 1:
                return k, cs[0]
        return None


def key_mul(a: Key, b: Key) -> Key:
    shapes: dict[str, Shape] = dict(a)
    for v, s in b:
        if v in shapes:
            t = shapes[v]
            shapes[v] = (t[0] + s[0], t[1] + s[1], t[2] + s[2])
        else:
            shapes[v] = s
    return tuple(sorted((v, s) for v, s in shapes.items() if any(s)))


def const(c: Coef) -> Growth:
    g = Growth()
    g.add_term((), c)
    return g


def mono(var: str, shape: Shape, c: Coef | None = None) -> Growth:
    g = Growth()
    g.add_term(((var, shape),), c or exact(1))
    return g


ONE = Fraction(1)
ZERO = Fraction(0)


# --- exponents: the value of an expression as a Growth -----------------------


# A power inside an exponent whose own exponent is a number plus or minus an infinitesimal,
# (log n)^{1/2 - δ} for every δ > 0 or x^{1 + o(1)} (13 December 2026, Serge: "yes" to δ in a
# power of log n). For a growing base B, B^{c + o(1)} lies between B^c and B^{c + η} for every
# fixed η > 0 (for large inputs), so the upper estimate uses c + η and the lower one c (and
# symmetrically for c - o(1)). For "for every δ > 0" this is exact as a class: a function below
# B^{c + δ} for every δ is below B^{c + o(1)}. Only proofs that need the gap to be at least η
# are lost; nothing unsound is proved, since each side is a safe estimate.
INFINITESIMAL_POWER = Fraction(1, 1000)


def _split_infinitesimal(node: Node) -> tuple[Node, int] | None:
    """c ± o(1) or c ± δ as (c, ±1); None if node has no such term."""
    def small(t: Node) -> bool:
        return (isinstance(t, Asym) and t.kind == "o" and not variables(t.arg)) or (
            isinstance(t, Const) and t.name == "delta")
    if small(node):
        return Num(Fraction(0), "0"), 1
    if not isinstance(node, Add):
        return None
    hits = [(s, t) for s, t in node.terms if small(t)]
    if not hits:
        return None
    if len(hits) > 1:
        raise UnsupportedBound("two infinitesimals in one power")
    rest = tuple((s, t) for s, t in node.terms if not small(t))
    return (rest[0][1] if len(rest) == 1 and rest[0][0] > 0 else Add(rest)), hits[0][0]


def value_growth(node: Node, upper: bool | None = None) -> Growth:
    """Write the *value* of an exponent expression as a sum of monomials. `upper` picks the
    side of estimates where one is needed (a power c ± o(1), above); None: no estimate."""
    if isinstance(node, Num):
        return const(exact(node.value))
    if isinstance(node, Var):
        return mono(node.name, (ONE, ZERO, ZERO))
    if isinstance(node, Const):
        if node.name == "varepsilon":
            return const(exact(0, +1))  # bounds §2: a positive infinitesimal
        if node.name == "delta":
            return const(Coef("family", 1))
        return const(Coef(f"sym:{node.name}", 1))  # resolved by the comparator (data/constants)
    flip = None if upper is None else not upper
    if isinstance(node, Add):
        out = Growth()
        for sign, t in node.terms:
            g = value_growth(t, upper if sign > 0 else flip)
            out = out + (g if sign > 0 else -g)
        return out
    if isinstance(node, Mul):
        out = const(exact(1))
        for f in node.factors:
            out = out * value_growth(f, upper)
        return out
    if isinstance(node, Div):
        return value_growth(node.num, upper) * _invert(value_growth(node.den, flip))
    if isinstance(node, Sqrt):
        return _power(value_growth(node.arg, upper), Fraction(1, 2))
    if isinstance(node, Pow):
        split = _split_infinitesimal(node.exp)
        if split is not None:
            if upper is None:
                raise UnsupportedBound("a power c ± o(1) needs a side for its estimate")
            rest, sign = split
            c = value_growth(rest).single()
            base = value_growth(node.base, upper)
            if c is None or c[0] != () or c[1].kind != "exact" or c[1].shift:
                raise UnsupportedBound("a power c ± o(1) needs a number c")
            b = base.single()
            if b is None or not b[0] or b[1].kind != "exact" or b[1].value <= 0 or any(
                    sh < (ZERO, ZERO, ZERO) for _, sh in b[0]):
                raise UnsupportedBound("a power c ± o(1) needs a single growing monomial as its base")
            r = Fraction(c[1].value).limit_denominator(10**6)
            if (sign > 0) == upper:
                r += sign * INFINITESIMAL_POWER
            return _power(base, r)
        e = value_growth(node.exp)
        s = e.single()
        if s is None or s[0] != () or s[1].kind != "exact" or s[1].shift:
            return _tower_value(node, e)
        return _power(value_growth(node.base), Fraction(s[1].value).limit_denominator(10**6))
    if isinstance(node, Log):  # the value log_b(arg)^p
        x = triple_log_of(node)
        if x is not None:
            # log log log x, as in 2^{O(x (log log x)^2/(sqrt(log x) log log log x))} (approved by Serge,
            # 2 January 2027; bounds §2): 1 <= log log log x <= log log x for x >= 16, so only
            # its order below log log x is lost. Smaller x change a bound by a constant factor.
            if upper is None:
                raise UnsupportedBound("\\log\\log\\log needs a side for its estimate")
            p = _log_power(node)
            return _power(mono(x, (ZERO, ZERO, ONE)), p) if upper == (p > 0) else const(exact(1))
        g = log_growth(node.arg, True).scale(exact(_log_base_scale(node)))
        return _power(g, _log_power(node))
    if isinstance(node, LogStar):
        # the iterated logarithm (17 December 2026; bounds §2): estimated on each side, as
        # 1 <= log^* x <= 2 + log log x for x >= 2, so only its order below log log x is lost.
        # Proof by the tower t_0 = 1, t_j = 2^{t_{j-1}} (1, 2, 4, 16, 65536, ...): log^* x = j
        # exactly for t_{j-1} < x <= t_j. If j <= 2, log^* x <= 2 <= 2 + log log x (x >= 2).
        # If j >= 3, log log x > log log t_{j-1} = t_{j-3} >= j - 2, using i <= t_{i-1} for
        # i >= 1 (induction: i + 1 <= 2^i). Tight as x -> 16 from above (4 against 4).
        if upper is None:
            raise UnsupportedBound("\\log^* needs a side for its estimate")
        if not isinstance(node.arg, Var):
            raise UnsupportedBound("\\log^* only of a variable")
        if not upper:
            return const(exact(1))
        return mono(node.arg.name, (ZERO, ZERO, ONE)) + const(exact(2))
    if isinstance(node, Asym):
        inner = value_growth(node.arg, upper)
        if not inner.all_nonnegative():
            raise UnsupportedBound(f"{node.kind}(·) of an expression with negative parts")
        # O: an unknown constant; o: an unknown o(1). Ω and Θ, which the parser allows only with
        # a minus sign in front (expr._check_asymptotics) or, for Θ, also with a plus sign:
        # -Ω(φ) is -εφ for an unknown ε > 0, as in (2 - ε)^n; Θ is O when added and Ω when
        # subtracted, as O(·) with a minus sign is dropped (compare.sided). Little ω: -ω(φ) is
        # at most -Kφ + C_K for every K, an unknown constant that the other side's O(·)
        # constant plays the part of ("huge", compare.sided) (9 December 2026).
        kinds = {"O": ["big"], "o": ["small"], "Theta": ["big", "eps"], "Omega": ["eps"], "omega": ["huge"]}[node.kind]
        out = Growth()
        for k, cs in inner.terms.items():
            if node.kind in ("o", "omega") and k == ():
                continue  # o(1) inside an exponent is a constant factor; ω(φ + 1) is ω(φ)
            for kind in kinds:
                out.add_term(k, exact(0, +1) if kind == "eps" else Coef(kind, 1))
        return out
    raise UnsupportedBound(f"{type(node).__name__} is not supported inside an exponent")


# --- double exponentials (1 December 2026) -------------------------------------------------
#
# A power with a growing exponent inside an exponent, such as 2^{O(k)} in 2^{2^{O(k)}}, k 3^{k}
# in 3^{k 3^{k}} or diam^{O(tw)}, is written as a constant times an atom E = 2^{H}: H is a
# growth (the inner exponent, in the class above) with a positive coefficient on every
# monomial and no constant part, so H >= 0 and E >= 1 on every input. An atom is a
# pseudo-variable of the normal form: a key entry (name, (α, 0, 0)) stands for E^α = 2^{α H}.
# The comparator knows nothing about E except what the inner exponent tells it (decide.py,
# disprove.py): it is otherwise an unrelated variable, at least 1, which is sound (a proof for
# a free variable holds for every value of it). Inner exponents with an unknown (an O(·)
# constant) are a different function in each bound, so their names carry the occurrence, and
# comparisons tag them with the side they come from (compare.sided).

TOWER = "\u21d1"  # ⇑, the first character of an atom's name
TOWERS: dict[str, Growth] = {}  # atom name (without a side tag) -> inner exponent H


def is_tower(name: str) -> bool:
    return name.startswith(TOWER)


def tower_inner(name: str) -> Growth:
    """H of an atom, from its name with or without a side tag ('@A', '@B')."""
    return TOWERS[name.split("@", 1)[0]]


def tower_unknown(name: str) -> bool:
    """Does the inner exponent hold an unknown (an O(·) constant)?"""
    return any(c.kind != "exact" for cs in tower_inner(name).terms.values() for c in cs)


def tower_side(name: str) -> str | None:
    return name.split("@", 1)[1] if "@" in name else None


def _gkey(g: Growth) -> tuple:
    return tuple(sorted((k, tuple(sorted((c.kind, round(c.value, 12), c.shift) for c in cs))) for k, cs in g.terms.items()))


def _tower_value(node: Pow, e: Growth) -> Growth:
    """The value of base^exp for a growing exponent, as c · 2^{H} (see above)."""
    base = _constant_base(node.base) if not isinstance(node.base, Var) else None
    if isinstance(node.base, Var):
        h = e * mono(node.base.name, (ZERO, ONE, ZERO))  # x^e = 2^{e log x}
    elif base is None and _exact_log(node.base) is not None:
        h = e * _exact_log(node.base)  # (n k)^e = 2^{e (log n + log k)}
    elif base is not None and _is_constant(base):
        (c,) = base.terms.get((), [exact(0)])
        if c.kind != "exact" or c.value <= EPS:
            raise UnsupportedBound("a tower over a base at most 1 or with named constants")
        h = e.scale(c)
    else:
        raise UnsupportedBound("a power with a growing exponent over a base other than a number or a variable")
    outer = exact(1)
    inner = Growth()
    for key, cs in h.terms.items():
        for c in cs:
            if not key:
                if c.kind == "exact" and not c.shift:
                    outer = exact(2 ** c.value)
                elif c.kind == "big":
                    outer = Coef("big", 1)
                else:
                    raise UnsupportedBound("an unknown constant part in a growing exponent")
                continue
            if any(is_tower(v) for v, _ in key):
                raise UnsupportedBound("a tower of three or more exponentials")
            if any(min(shape) < 0 for _, shape in key):
                raise UnsupportedBound("a growing exponent with a negative power")
            if not ((c.kind == "exact" and c.value > EPS and not c.shift) or (c.kind == "big" and c.value > 0)):
                raise UnsupportedBound("a growing exponent needs positive exact or O(·) coefficients")
            inner.add_term(key, c)
    if not inner.terms:
        raise UnsupportedBound("a growing exponent without a growing part")
    unknown = any(c.kind != "exact" for cs in inner.terms.values() for c in cs)
    tag = repr(node) if unknown else repr(_gkey(inner))
    name = TOWER + hashlib.sha256(tag.encode()).hexdigest()[:12]
    TOWERS[name] = inner
    g = Growth()
    g.add_term(((name, (ONE, ZERO, ZERO)),), outer)
    return g


# --- polynomial atoms, for witnesses only (3 December 2026) -----------------------------------
#
# A witness (disprove.py) needs a lower estimate of the bound that must be large and an upper
# estimate of the other, but only along a slice, where every variable is a polynomial in t.
# There a polynomial in the variables, such as k - 2, n^2/4 - k or m - k, is itself an exact
# polynomial in t, so no estimate is needed. `witness_form` replaces each sum that is a
# polynomial in the variables (with exact coefficients) by an atom, a pseudo-variable whose
# value along a slice is that polynomial: (k - 2)^{k}, \log(m - k) and o(n(n - 1)/2 - m) then
# need no estimate of a difference. Atoms never enter proofs (they are not free variables:
# k - 2 may be 0), only witnesses, which reject a slice along which an atom's polynomial does
# not tend to +∞ or stay a constant at least 2.

POLYATOM = "\u2296"  # ⊖, the first character of an atom's name
POLYATOMS: dict[str, Growth] = {}  # atom name -> its polynomial in the variables


def is_polyatom(name: str) -> bool:
    return name.startswith(POLYATOM)


def polyatom_poly(name: str) -> Growth:
    return POLYATOMS[name]


def _polynomial_value(node: Node) -> Growth | None:
    """The value of a sum as a polynomial in the variables with exact coefficients, if it is
    one with at least two monomials (a single monomial needs no atom)."""
    try:
        g = value_growth(node)
    except (UnsupportedBound, ZeroDivisionError, ValueError):
        return None
    if len(g.terms) < 2 or not any(g.terms):
        return None
    for key, cs in g.terms.items():
        if len(cs) != 1 or cs[0].kind != "exact" or cs[0].shift:
            return None
        for v, (a, b, d) in key:
            if is_tower(v) or is_polyatom(v) or b or d or a < 0 or a.denominator != 1:
                return None
    return g


def _atomize(node: Node) -> Node:
    if isinstance(node, Add):
        g = _polynomial_value(node)
        if g is not None:
            name = POLYATOM + hashlib.sha256(repr(_gkey(g)).encode()).hexdigest()[:12]
            POLYATOMS[name] = g
            return Var(name)
        return Add(tuple((s, _atomize(t)) for s, t in node.terms))
    if isinstance(node, Mul):
        return Mul(tuple(_atomize(f) for f in node.factors))
    if isinstance(node, Div):
        return Div(_atomize(node.num), _atomize(node.den))
    if isinstance(node, Pow):
        return Pow(_atomize(node.base), _atomize(node.exp))
    if isinstance(node, Log):
        return Log(_atomize(node.arg), node.power, node.base)
    if isinstance(node, (Sqrt, LogStar, Fact, Bell)):
        return type(node)(_atomize(node.arg))
    if isinstance(node, Asym):
        return Asym(node.kind, _atomize(node.arg))
    if isinstance(node, Binom):
        return Binom(_atomize(node.top), _atomize(node.bot))
    return node


def witness_form(b: Bound) -> Bound:
    """b with its polynomial sums replaced by atoms (above); the top-level sum of terms stays."""
    e = b.expr
    if isinstance(e, Add):
        e = Add(tuple((s, _atomize(t)) for s, t in e.terms))
    else:
        e = _atomize(e)
    return Bound(b.notation, e, b.family)


def _exact_log(node: Node) -> Growth | None:
    """log2 of a product of variables and positive numbers, which needs no estimate."""
    factors = node.factors if isinstance(node, Mul) else (node,)
    if not all(isinstance(f, Var) or (isinstance(f, Num) and f.value > 0) for f in factors):
        return None
    return log_growth(node, True)


def _invert(g: Growth) -> Growth:
    s = g.single()
    if s is None or s[1].kind != "exact" or abs(s[1].value) <= EPS:
        raise UnsupportedBound("division only by a single monomial")
    key, c = s
    inv_key = tuple((v, (-a, -b, -d)) for v, (a, b, d) in key)
    return Growth({inv_key: [exact(1 / c.value)]}) if inv_key else const(exact(1 / c.value))


def _power(g: Growth, r: Fraction) -> Growth:
    if r == 1:
        return g
    s = g.single()
    if s is None or s[1].kind != "exact" or s[1].value <= 0:
        raise UnsupportedBound("powers only of a single positive monomial inside exponents")
    key, c = s
    new_key = tuple((v, (a * r, b * r, d * r)) for v, (a, b, d) in key)
    return Growth({new_key: [exact(c.value ** float(r))]}) if new_key else const(exact(c.value ** float(r)))


def _log_power(node: Log) -> Fraction:
    if node.power is None:
        return ONE
    p = value_growth(node.power).single()
    if p is None or p[0] != () or p[1].kind != "exact" or p[1].shift:
        raise UnsupportedBound("log powers must be constants")
    return Fraction(p[1].value).limit_denominator(10**6)


def triple_log_of(node: Node) -> str | None:
    """x when node is (log log log x)^p for a variable x, all logarithms in base 2."""
    if not (isinstance(node, Log) and node.base is None):
        return None
    for _ in range(2):
        arg = node.arg
        if not (isinstance(arg, Log) and arg.base is None and arg.power is None):
            return None
        node = arg
    if not isinstance(node.arg, Var):
        return None
    return node.arg.name


def _log_of(g: Growth) -> Growth:
    """log2 of a single monomial: log2(c · Π x^α (log x)^β) = log2 c + Σ α log x + β loglog x."""
    s = g.single()
    if s is None or s[1].sign <= 0:
        raise UnsupportedBound("logarithm only of a single positive monomial")
    key, c = s
    if any(is_tower(v) for v, _ in key):
        raise UnsupportedBound("the logarithm of a double exponential")
    out = const(exact(math.log2(c.value))) if c.kind == "exact" and c.value > EPS else Growth()
    for v, (a, b, d) in key:
        if d != 0:
            raise UnsupportedBound("log of log log is not supported")
        if a:
            out = out + mono(v, (ZERO, ONE, ZERO), exact(a))
        if b:
            out = out + mono(v, (ZERO, ZERO, ONE), exact(b))
    return out


def _log_of_shifted(g: Growth, upper: bool) -> Growth:
    """log2 of a single monomial, or of a monomial M = a · Π x^α (log x)^β plus a positive
    constant c, such as log2(2n) = log n + 1 in Augustino and Chakrabarti's (log(2n))^{2n}
    (17 December 2026): log2 M <= log2(M + c) <= log2 M + log2(1 + c/a), as M >= a once every
    variable is at least 2. The unknown order of the gap is kept on the safe side."""
    try:
        return _log_of(g)
    except UnsupportedBound:
        if len(g.terms) != 2 or () not in g.terms:
            raise
        cs = g.terms[()]
        (key, ms), = ((k, v) for k, v in g.terms.items() if k != ())
        if (len(cs) != 1 or len(ms) != 1 or cs[0].kind != "exact" or ms[0].kind != "exact"
                or cs[0].value <= EPS or ms[0].value <= EPS
                or any(a < 0 or b < 0 or d != 0 for _, (a, b, d) in key)):
            raise
        out = _log_of(Growth({key: ms}))
        return out + const(exact(math.log2(1 + cs[0].value / ms[0].value))) if upper else out


def _log_base_scale(node: Log) -> float:
    if node.base is None:
        return 1.0
    if isinstance(node.base, Const) and node.base.name == "e":
        return 1 / math.log2(math.e)
    if isinstance(node.base, Num) and node.base.value > 1:
        return 1 / math.log2(float(node.base.value))
    raise UnsupportedBound("log base must be a number")


# --- factors: log2 of a factor's value ----------------------------------------


def _contains_func(node: Node) -> bool:
    from .expr import children

    return isinstance(node, Func) or any(_contains_func(c) for c in children(node))


class Unspecified(Exception):
    def __init__(self, var_names: set[str]):
        self.var_names = var_names


def log_growth(node: Node, upper: bool) -> Growth:
    """log2 of the value of a factor; `upper` picks the safe side of estimates."""
    if isinstance(node, Num):
        if node.value <= 0:
            raise UnsupportedBound("factors must be positive")
        return const(exact(math.log2(float(node.value))))
    if isinstance(node, Var):
        return mono(node.name, (ZERO, ONE, ZERO))
    if isinstance(node, Const):
        return Growth()  # a positive constant factor
    if isinstance(node, Mul):
        out = Growth()
        for f in node.factors:
            out = out + log_growth(f, upper)
        return out
    if isinstance(node, Div):
        return log_growth(node.num, upper) - log_growth(node.den, not upper)
    if isinstance(node, Sqrt):
        return log_growth(node.arg, upper).scale(exact(Fraction(1, 2)))
    if isinstance(node, Pow):
        if isinstance(node.base, Var) and _contains_func(node.exp):
            # N^{f(k)}: unspecified like f(k), in k and the base's variable (bounds B3,
            # extended 22 December 2026 for Lenstra's N^{f(n)})
            raise Unspecified(variables(node))
        e = value_growth(node.exp, upper)
        base = _base_log(node.base, upper if e.all_nonnegative() else not upper)
        if not e.all_nonnegative() and not _is_constant(base):
            # an exponent with subtracted parts, such as n^{n - k}: exact when the base's
            # logarithm is the same from above and below (a variable or a product of
            # variables), since then e · log(base) needs no estimate (21 November 2026)
            if _base_log(node.base, not upper) != base or any(
                    c.kind != "exact" for cs in base.terms.values() for c in cs):
                raise UnsupportedBound("a growing base with a decreasing exponent")
        return e * base
    if isinstance(node, LogStar):
        raise UnsupportedBound("\\log^* as a factor")
    if isinstance(node, Log):  # log2 of log_b(arg)^p = p · log2(log2 arg) + constant
        return _log_of_shifted(log_growth(node.arg, upper), upper).scale(exact(_log_power(node)))
    if isinstance(node, Asym):
        if node.kind in ("Omega", "omega"):
            raise UnsupportedBound("Ω(·) and ω(·) as a factor")
        if node.kind in ("O", "Theta") or upper:
            return log_growth(node.arg, upper)  # constants are hidden by O
        raise UnsupportedBound("o(·) as a factor has no lower bound")
    if isinstance(node, Poly):
        return Growth({k: [Coef("big", 1)] for k in log_growth(node.arg, True).terms if k})
    if isinstance(node, Func):
        raise Unspecified(variables(node.arg))
    if isinstance(node, Add):
        return _base_log(node, upper)
    if isinstance(node, Fact):
        # Robbins (1955): √(2π) x^{x+1/2} e^{-x} ≤ x! ≤ e x^{x+1/2} e^{-x} for x ≥ 1, so
        # x! is √x (x/e)^x up to a constant factor (20 November 2026)
        x = node.arg
        return log_growth(Mul((Sqrt(x), Pow(Div(x, E_NUM), x))), upper)
    if isinstance(node, Bell):
        x = node.arg
        try:
            return _bell_log(x, upper)
        except UnsupportedBound:
            pass
        if upper:
            # B_x ≤ x^x: send each element to the least element of its block
            return log_growth(Pow(x, x), True)
        # B_x ≥ (x/8)^{x/4} for x ≥ 8: the partitions into pairs (and one singleton) of
        # 2m ≥ x - 1 elements number (2m - 1)!! = (m+1)(m+2)...(2m)/2^m ≥ (m/2)^m
        return log_growth(Pow(Div(x, Num(Fraction(8), "8")), Div(x, Num(Fraction(4), "4"))), False)
    if isinstance(node, Binom):
        return _binom_log(node, upper)
    raise UnsupportedBound(f"unsupported factor {type(node).__name__}")


def _bell_log(x: Node, upper: bool) -> Growth:
    """log2 B_x within O(x) (1 December 2026; bounds §5, item 10):
    upper  B_x < (0.792 x / ln(x + 1))^x for every x ≥ 1 (Berend and Tassa, Probab. Math.
           Statist. 30(2), 2010, Theorem 2.1), so log2 B_x ≤ x log x - x log log x + 0.1925 x;
    lower  log2 B_x ≥ x log x - x log log x - 0.914 x - 2 log x - 1 for x ≥ 8, from the
           partitions into m = ⌊x / ln x⌋ blocks (proof in bounds §5, item 10)."""
    X = value_growth(x)
    lg_hi, lg_lo = log_growth(x, True), log_growth(x, False)
    if upper:
        return X * lg_hi - X * _log_of(lg_lo) + X.scale(exact(0.1925))
    return X * lg_lo - X * _log_of(lg_hi) - X.scale(exact(0.914)) - lg_hi.scale(exact(2)) - const(exact(1))


def binom_ratio(node: Binom) -> float | None:
    """r if the bottom is r times the top for a constant 0 < r < 1 (\\binom{n}{n/4}), else None."""
    try:
        top, bot = value_growth(node.top).single(), value_growth(node.bot).single()
    except UnsupportedBound:
        return None
    if top is None or bot is None or top[0] != bot[0] or not top[0]:
        return None
    if top[1].kind != "exact" or bot[1].kind != "exact" or top[1].shift or bot[1].shift or top[1].value <= 0:
        return None
    r = bot[1].value / top[1].value
    return r if 0 < r < 1 else None


def entropy(r: float) -> float:
    return -r * math.log2(r) - (1 - r) * math.log2(1 - r)


BINOMIAL_THEOREM: list[float | None] = [None]  # the a of the binomial-theorem estimate, when set


def has_binomial(node: Node) -> bool:
    from .expr import children

    return isinstance(node, Binom) or any(has_binomial(c) for c in children(node))


def _binom_log(node: Binom, upper: bool) -> Growth:
    """log2 of \\binom{x}{y} (1 December 2026), from Stirling's approximation.

    y = r x for a constant 0 < r < 1: 2^{H(r) x} / (x + 1) <= \\binom{x}{y} <= 2^{H(r) x}, with H the
    binary entropy; rounding y to an integer costs at most a constant factor for large x.
    Otherwise, for 1 <= y <= x: (x/y)^y <= \\binom{x}{y} <= (e x / y)^y."""
    r = binom_ratio(node)
    if r is not None:
        g = value_growth(node.top).scale(exact(entropy(r)))
        if upper:
            return g
        slack = 2 + math.log2(2 / min(r, 1 - r))  # x + 1 <= 2x, and the rounding of y
        return g - log_growth(node.top, True) - const(exact(slack))
    y = value_growth(node.bot)
    if not y.all_nonnegative():
        raise UnsupportedBound("a binomial coefficient with a subtracted lower index")
    if upper and BINOMIAL_THEOREM[0] is not None:
        # \binom{x}{y} a^y <= (1 + a)^x for every a > 0 (one term of the binomial theorem):
        # log2 \binom{x}{y} <= x log2(1 + a) - y log2 a; a = 1 gives \binom{x}{y} <= 2^x
        # (1 December 2026; compare.le tries a few values of a)
        a = BINOMIAL_THEOREM[0]
        x = value_growth(node.top)
        return x.scale(exact(math.log2(1 + a))) - y.scale(exact(math.log2(a)))
    ratio = log_growth(node.top, upper) - log_growth(node.bot, not upper)
    if upper:
        ratio = ratio + const(exact(math.log2(math.e)))
    return y * ratio


E_NUM = Num(Fraction(math.e), "e")  # just below e, so x/e is overestimated, which is safe above


def _is_constant(g: Growth) -> bool:
    return all(k == () for k in g.terms)


# Constant bases with named constants, such as 1 + 3 \\cdot 2^{\\omega - 1}: log2 of the base is
# the coefficient "sym:expr#<id>", which the comparator bounds from the constants' ranges.
CONST_EXPRS: dict[str, Node] = {}


def _constant_base(node: Node) -> Growth | None:
    """log2 of a base without variables: exact if it has no named constants (2 + (1+√5)/2),
    else a symbolic coefficient resolved from data/constants (18 November 2026)."""
    from .numeric import value  # local import: numeric is a leaf module

    if variables(node) or _has_unknowns(node):
        return None
    v = value(node, {})
    if v is not None:
        if v <= 0:
            raise UnsupportedBound("bases must be positive")
        near = _near_power_of_two(node)
        if near is not None:
            return const(near)
        return const(exact(math.log2(v)))
    # a stable name (1 December 2026): hash() of strings changes between runs, which broke the
    # comparator cache across runs and made certificates differ from run to run
    key = "expr#" + hashlib.sha256(repr(node).encode()).hexdigest()[:16]
    CONST_EXPRS[key] = node
    return const(Coef(f"sym:{key}", 1))


def _exact_value(node: Node) -> Fraction | None:
    """The exact rational value of a constant built from numbers by +, -, ·, / and integer
    powers, or None."""
    if isinstance(node, Num):
        return node.value
    if isinstance(node, Add):
        parts = [_exact_value(t) for _, t in node.terms]
        return None if None in parts else sum((s * v for (s, _), v in zip(node.terms, parts)), Fraction(0))
    if isinstance(node, Mul):
        out = Fraction(1)
        for f in node.factors:
            v = _exact_value(f)
            if v is None:
                return None
            out *= v
        return out
    if isinstance(node, Div):
        a, b = _exact_value(node.num), _exact_value(node.den)
        return None if a is None or not b else a / b
    if isinstance(node, Pow):
        a, e = _exact_value(node.base), _exact_value(node.exp)
        if a is None or e is None or e.denominator != 1 or abs(e) > 10_000 or (a == 0 and e <= 0):
            return None
        return a ** int(e)
    return None


def _near_power_of_two(node: Node) -> Coef | None:
    """log2 of a rational base B within a relative 10^{-9} of 2^j but not equal to it, such as
    Curticapean's 2 - 10^{-40}: j with an infinitesimal shift of the sign of B - 2^j. Floating
    point would read it as exactly j, losing that B^n is below (or above) 2^{jn}. Reading the
    gap as an infinitesimal keeps its sign and order against every other exact coefficient,
    which differs from j by more than the comparator's tolerance (17 December 2026)."""
    b = _exact_value(node)
    if b is None or b <= 0:
        return None
    j = round(math.log2(b))
    p = Fraction(2) ** j
    if b == p or abs(b - p) > p / 10**9:
        return None
    return exact(j, 1 if b > p else -1)


def _has_unknowns(node: Node) -> bool:
    """ε, δ, O(·), o(·), f(·), poly(·): not a fixed number."""
    if isinstance(node, Const):
        return node.name in ("varepsilon", "delta") or bool(node.deps)
    if isinstance(node, (Asym, Func, Poly)):
        return True
    if isinstance(node, Add):
        return any(_has_unknowns(t) for _, t in node.terms)
    if isinstance(node, Mul):
        return any(_has_unknowns(f) for f in node.factors)
    if isinstance(node, Div):
        return _has_unknowns(node.num) or _has_unknowns(node.den)
    if isinstance(node, Pow):
        return _has_unknowns(node.base) or _has_unknowns(node.exp)
    if isinstance(node, (Sqrt, Log, LogStar, Fact, Bell)):
        return _has_unknowns(node.arg)
    if isinstance(node, Binom):
        return _has_unknowns(node.top) or _has_unknowns(node.bot)
    return False


def _c_plus_delta(terms) -> float | None:  # noqa: ANN001
    """c if the terms are c + δ (in either order) for a number c > 0, else None."""
    if len(terms) != 2 or any(s < 0 for s, _ in terms):
        return None
    from .numeric import value  # local import: numeric is a leaf module, kept free of growth

    deltas = [t for _, t in terms if isinstance(t, Const) and t.name == "delta" and not t.deps]
    others = [t for _, t in terms if not (isinstance(t, Const) and t.name == "delta")]
    if len(deltas) != 1 or len(others) != 1 or variables(others[0]) or constants(others[0]):
        return None
    # a number, or a constant expression such as 3/2 or (1 + \sqrt{5})/2 (review of 24 December 2026)
    c = float(others[0].value) if isinstance(others[0], Num) else value(others[0], {})
    return c if c is not None and c > 0 else None


def _x_plus_delta(terms) -> Node | None:  # noqa: ANN001
    """x if the terms are x + δ for a product x of a positive number and variables."""
    if len(terms) != 2 or any(s < 0 for s, _ in terms):
        return None
    deltas = [t for _, t in terms if isinstance(t, Const) and t.name == "delta" and not t.deps]
    others = [t for _, t in terms if not (isinstance(t, Const) and t.name == "delta")]
    if len(deltas) != 1 or len(others) != 1:
        return None
    x = others[0]
    factors = x.factors if isinstance(x, Mul) else (x,)
    if not variables(x) or not all(isinstance(f, Var) or (isinstance(f, Num) and f.value > 0) for f in factors):
        return None
    return x


def _base_log(node: Node, upper: bool) -> Growth:
    """log2 of a power's base. Handles constants, c - ε and sums of positive terms."""
    if isinstance(node, (Add, Mul, Div, Pow, Sqrt, Fact, Bell, Binom)):
        known = _constant_base(node)
        if known is not None:
            return known
    if isinstance(node, Add):
        nums = [(s, t) for s, t in node.terms]
        if len(nums) == 2 and isinstance(nums[0][1], Num) and nums[1][0] == -1 and isinstance(nums[1][1], Const) and nums[1][1].name == "varepsilon" and nums[0][0] > 0:
            return const(exact(math.log2(float(nums[0][1].value)), -1))  # log2(c - ε)
        c_delta = _c_plus_delta(nums)
        if c_delta is not None:
            # log2(c + δ) = log2 c + log2(1 + δ/c), and log2(1 + δ/c) is itself an arbitrarily
            # small positive constant: "(c + δ)^k for every δ > 0" is the usual way to write a
            # family, the same family as c^k 2^{δk} (18 November 2026)
            return const(exact(math.log2(c_delta))) + const(Coef("family", 1))
        x_delta = _x_plus_delta(nums)
        if x_delta is not None:
            # (x + δ)^n for every δ > 0, x a positive multiple of variables (so at least a
            # positive constant): log2(x + δ) ≤ log2 x + δ log2(e) / x, the same family as
            # x^n 2^{δ n} (Angelsmark's (0.4518 d + ε)^n; 1 December 2026)
            return _base_log(x_delta, upper) + const(Coef("family", 1))
        if all(s > 0 for s, _ in nums):
            logs = [log_growth(t, upper) for _, t in nums]
            if upper:  # a1 + ... + ar ≤ r · a1 · ... · ar for ai ≥ 1
                out = const(exact(math.log2(len(logs))))
                for g in logs:
                    out = out + g
                return out
            return logs[0]  # any one term is a lower bound
        positive = [t for s, t in nums if s > 0]
        if upper and positive:
            # every subtracted term is nonnegative (variables and positive numbers), so
            # dropping it gives an upper bound: n - k <= n
            return _base_log(positive[0] if len(positive) == 1 else Add(tuple((1, t) for t in positive)), True)
        raise UnsupportedBound("a lower bound for a base with subtraction, other than c - ε")
    return log_growth(node, upper)


# --- whole bounds --------------------------------------------------------------


@dataclass(frozen=True)
class Term:
    hi: Growth
    lo: Growth | None  # None: no safe lower estimate, so the term never dominates another
    hidden: Growth = field(default_factory=Growth)  # factors hidden by O* or Õ, unknown
    unspecified: frozenset[str] | None = None  # variables of an f(k) factor
    vars: frozenset[str] = frozenset()


def bound_terms(b: Bound) -> list[Term]:
    expr = b.expr
    pieces = [expr] if not isinstance(expr, Add) else []
    if isinstance(expr, Add):
        for sign, t in expr.terms:
            if sign < 0:
                raise UnsupportedBound("a bound cannot subtract a term")
            pieces.append(t)
    all_vars = variables(expr)
    out = []
    for p in pieces:
        try:
            hi = log_growth(p, True)
            try:
                lo: Growth | None = log_growth(p, False)
            except UnsupportedBound:
                lo = None  # e.g. a factor n - k: bounded above by n, but not below
            unspec = None
        except Unspecified as u:
            hi, lo, unspec = Growth(), Growth(), frozenset(u.var_names)
        hidden = Growth()
        if b.notation == "O*":
            hidden = mono("N", (ZERO, ONE, ZERO), Coef("big", 1))
        elif b.notation == "Õ":
            # a factor polylogarithmic in the bound itself (bounds §2): log(2^n) = n gives
            # n^{O(1)}, but log(n + t) gives (log n)^{O(1)} (log t)^{O(1)} (20 November 2026)
            for v, power in _polylog_of(hi, all_vars):
                hidden = hidden + mono(v, power, Coef("big", 1))
        out.append(Term(hi, lo, hidden, unspec, frozenset(variables(p))))
    return out


def _polylog_of(g: Growth, all_vars: set[str]) -> list[tuple[str, tuple]]:
    """The monomials of log(bound)^{O(1)} for a bound with log-growth g: v^{O(1)} for a
    variable in an exponent, (log v)^{O(1)} for a variable only in polynomial or log factors."""
    out: dict[str, tuple] = {}
    for key in g.terms:
        if any(is_tower(v) for v, _ in key):
            raise UnsupportedBound("Õ of a double exponential")
        for v, (a, b, c) in key:
            power = (ZERO, ONE, ZERO) if a > 0 else (ZERO, ZERO, ONE)
            if v not in out or power > out[v]:
                out[v] = power
    if not out:  # a constant bound: nothing to hide but a constant
        return []
    return sorted(out.items())


def _monotone_surrogate(node: Node) -> Node:
    """Replace x! and B_x by x^x: nondecreasing in x like them, so a product or sum of
    nondecreasing factors stays nondecreasing (Stirling's x! has a negative x log e term)."""
    if isinstance(node, (Fact, Bell)):
        x = _monotone_surrogate(node.arg)
        return Pow(x, x)
    if isinstance(node, Binom):
        # \\binom{x}{r x} is nondecreasing in x, like 2^{H(r) x}; \\binom{x}{c} for a number c is
        # nondecreasing in x, like x^c; otherwise it is not monotone in the lower index
        top = _monotone_surrogate(node.top)
        r = binom_ratio(node)
        if r is not None:
            return Pow(Num(Fraction(2), "2"), Mul((Num(Fraction(entropy(r)), f"{entropy(r):.6f}"), top)))
        if not variables(node.bot):
            return Pow(top, node.bot)
        return Div(top, node.bot)  # a negative power of the lower index: not monotone
    if isinstance(node, Add):
        return Add(tuple((s, _monotone_surrogate(t)) for s, t in node.terms))
    if isinstance(node, Mul):
        return Mul(tuple(_monotone_surrogate(f) for f in node.factors))
    if isinstance(node, Div):
        return Div(_monotone_surrogate(node.num), _monotone_surrogate(node.den))
    if isinstance(node, Pow):
        return Pow(_monotone_surrogate(node.base), _monotone_surrogate(node.exp))
    if isinstance(node, Sqrt):
        return Sqrt(_monotone_surrogate(node.arg))
    if isinstance(node, Asym):
        return Asym(node.kind, _monotone_surrogate(node.arg))
    return node


def _dominated(key: tuple, g: Growth) -> bool:
    """A subtracted monomial c·v^a (log v)^b (log log v)^d in one variable v is dominated
    by a positive monomial of g in v alone with a positive power of v and a larger exponent
    vector (lexicographically): their difference is eventually increasing in v, whatever
    c > 0 is (rulebook A2, eventually nondecreasing bounds, Serge, 13 December 2026). So
    n - Ω(√(n/log n)) in an exponent passes, n - k and n - n/2 do not."""
    if len(key) != 1:
        return False
    v, power = key[0]
    for other, cs in g.terms.items():
        if len(other) != 1 or other[0][0] != v:
            continue
        p = other[0][1]
        if p[0] > 0 and p > power and cs and all(c.sign > 0 and not c.infinitesimal for c in cs):
            return True
    return False


def is_monotone(b: Bound) -> bool:
    """Bounds A2: every term eventually nondecreasing in every variable (sufficient check).
    A subtracted monomial is allowed only when a positive monomial in the same single
    variable dominates it (`_dominated`)."""
    b = Bound(b.notation, _monotone_surrogate(b.expr), b.family)
    try:
        terms = bound_terms(b)
    except UnsupportedBound:
        return False
    for t in terms:
        if t.unspecified is not None:
            continue
        for g in (t.hi, t.lo) if t.lo is not None else (t.hi,):
            for key, cs in g.terms.items():
                if not key:
                    continue
                if any(c.sign < 0 for c in cs):
                    if all(c.sign < 0 for c in cs) and _dominated(key, g):
                        continue
                    return False
                if any(a < 0 or (a == 0 and (b < 0 or (b == 0 and d < 0))) for _, (a, b, d) in key):
                    return False
    return True
