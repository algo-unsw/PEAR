"""Witnesses that a comparison fails (docs/specs/bounds.md §5).

A witness is a **slice** of the domain: every variable set to a polynomial in one variable t
with rational coefficients (t, t/2, 2t, t - 3, 4, 3, 2, √t, t^2/4, t(t-1)/2, t^2) such that
every constraint of the problem holds for all large t (checked exactly). Along a slice a
growth g = log2 B - log2 A becomes a function of t:

- monomials that are polynomials in the variables, with exact coefficients, are expanded
  exactly (so n(n-1)/2 - m is exactly 0 for m = t(t-1)/2, n = t);
- every other monomial is replaced by its leading term c t^a (log t)^b (log log t)^g, and the
  comparison does not look below the leading growth of such a term (its corrections are
  unknown).

g tends to -∞ when its leading term is certainly negative: an O(·) constant of A that nothing
of B matches, a negative coefficient, or an o(·) of A on a level where everything else
cancels exactly (A's o(·) may be any function of lower order, such as n / log log log n).
Then A ⪯ B fails along the slice. Anything in doubt (a cancellation of approximate terms, a
coefficient within 10^-9 of 0) is no witness, so the comparison stays undecided.

Extensions of 1 December 2026:

- **Double exponentials.** An atom E = 2^{H} (growth.py) is never a free variable of a slice:
  along the slice, H is evaluated like any growth. If H stays bounded, E is a constant (an
  unknown one if H holds an O(·) constant); if H outgrows log t, a term with E^α grows like
  2^{α c t^a (log t)^b (log log t)^g} for H's leading term c t^a (log t)^b (log log t)^g, above
  every term without such a factor. Growths are therefore 4-tuples (T, a, b, g), T = () for
  an ordinary term and T = (a', b', g', αc) for a term with a growing factor 2^{αH}. Two
  different atoms whose inner exponents have the same leading growth and coefficient (or an
  unknown coefficient) cannot be ordered from their leading terms: no witness.
- **More slices** (tried only when the slices above find nothing): a variable may be
  log t or √(log t) (an XP bound n^k against 2^{O(k^2)} differs only for k well below log n),
  and a variable that is not polynomially bounded (a number given in binary, such as Subset
  Sum's target t) may be 2^t: its input size stays polynomial in t, so O* still hides only
  factors polynomial in t. Constraints involving such variables are checked from their
  leading terms (a gap that tends to +∞, or is exactly 0); anything else rejects the slice.
"""

from __future__ import annotations

import functools
import itertools
import math
from dataclasses import dataclass
from fractions import Fraction

from .growth import Coef, Growth, is_polyatom, is_tower, polyatom_poly, tower_inner

Growth3 = tuple[Fraction, Fraction, Fraction]  # t^a (log t)^b (log log t)^g
UPoly = dict[Fraction, Fraction]  # Σ coef t^exponent

F = Fraction
MENU: dict[str, UPoly] = {
    "t": {F(1): F(1)},
    "t/2": {F(1): F(1, 2)},
    "2t": {F(1): F(2)},
    "t-3": {F(1): F(1), F(0): F(-3)},
    "4": {F(0): F(4)},  # for parameters at least 4 (Clique-Width, binary CSP with d >= 4; 1 December 2026)
    "3": {F(0): F(3)},
    "2": {F(0): F(2)},
    "sqrt t": {F(1, 2): F(1)},
    "t^2/4": {F(2): F(1, 4)},
    "t(t-1)/2": {F(2): F(1, 2), F(1): F(-1, 2)},
    "t^2": {F(2): F(1)},
}
# labels beyond MENU (1 December 2026), tried in a second round: x = (log2 t)^e, and x = 2^t for
# variables that are not polynomially bounded
LOG_LABELS: dict[str, Fraction] = {"log t": F(1), "sqrt log t": F(1, 2)}
EXP_LABEL = "2^t"
TOL = 1e-9
ZERO3 = ((), F(0), F(0), F(0))  # growths are (T, a, b, g); T = () for ordinary terms
POLY3 = ((), F(0), F(1), F(0))  # log t: a polynomial factor in log space
# Labels of polynomial atoms along a slice (growth.py, witness forms; 3 December 2026): an atom
# such as k - 2 is evaluated to an exact polynomial in t, named by its coefficients.
POLY_LABELS: dict[str, UPoly] = {}


def _poly(label: str) -> UPoly | None:
    return MENU.get(label) or POLY_LABELS.get(label)


def _atom_label(name: str, assign: dict[str, str]) -> str | None:
    """The label of a polynomial atom along the slice: its polynomial in t, if that tends to
    +∞ or is a constant at least 2 (like every variable); otherwise None (no witness)."""
    p = _upoly(polyatom_poly(name), assign)
    if not p or p[max(p)] <= 0 or (max(p) == 0 and p[F(0)] < 2):
        return None
    for lab, q in MENU.items():
        if q == p:
            return lab
    return poly_label(p)


def poly_label(p: UPoly) -> str:
    """A label for a polynomial in t, readable as TeX (witnesses are shown on the site):
    {2: 1/4, 0: -2} is 't^2/4 - 2'."""
    for lab, q in MENU.items():
        if q == p:
            return lab
    parts = []
    for e, w in sorted(p.items(), reverse=True):
        mono = "" if e == 0 else "t" if e == 1 else f"t^{{{e}}}" if e.denominator == 1 else f"t^{{{e.numerator}/{e.denominator}}}"
        a = abs(w)
        if not mono:
            text = str(a)
        elif a.denominator == 1:
            text = mono if a == 1 else f"{a.numerator}{mono}"
        else:
            text = (mono if a.numerator == 1 else f"{a.numerator}{mono}") + f"/{a.denominator}"
        parts.append(("- " if w < 0 else "+ " if parts else "") + text)
    lab = " ".join(parts)
    POLY_LABELS[lab] = p
    return lab


@dataclass(frozen=True)
class Slice:
    assign: tuple[tuple[str, str], ...]  # variable -> menu label

    def label(self) -> str:
        return ", ".join(f"{v} = {lab}" for v, lab in self.assign)


# --- one variable ----------------------------------------------------------------------------


@functools.lru_cache(maxsize=65536)
def _leading_var(label: str, shape: tuple[Fraction, Fraction, Fraction]) -> tuple[Growth3, float] | None:
    """Leading term of x^α (log2 x)^β (log2 log2 x)^γ for x the slice polynomial."""
    poly = _poly(label)
    e = max(poly)
    a, b, g = shape
    if e == 0:  # a constant
        x = float(poly[F(0)])
        if x < 2:
            return None  # every variable is at least 2 (bounds §2)
        lx = math.log2(x)
        if (b and lx == 0) or (g and lx <= 1):
            return (F(0), F(0), F(0)), 0.0  # the factor is 0 (or undefined)
        val = x ** float(a) * (lx ** float(b) if b else 1.0) * (math.log2(lx) ** float(g) if g else 1.0)
        return (F(0), F(0), F(0)), val
    c = poly[e]
    # x ~ c t^e, log2 x ~ e log2 t, log2 log2 x ~ log2 log2 t
    return (e * a, b, g), float(c) ** float(a) * float(e) ** float(b)


@functools.lru_cache(maxsize=65536)
def _label_growth(label: str, shape: tuple[Fraction, Fraction, Fraction]):  # noqa: ANN202
    """(T, (a, b, g), coefficient) of x^α (log2 x)^β (log2 log2 x)^γ for x the label's function
    of t; T = ((1, 0, 0), α) for x = 2^t with α > 0 (a growing factor 2^{α t}). None if the
    leading term is outside the scale (log log log t, a decaying 2^{-t})."""
    a, b, g = shape
    if _poly(label) is not None:
        got = _leading_var(label, shape)
        return None if got is None else ((), got[0], got[1])
    if label in LOG_LABELS:  # x = (log t)^e: log x = e log log t
        e = LOG_LABELS[label]
        if g:
            return None
        return (), (F(0), e * a, b), float(e) ** float(b)
    if label == EXP_LABEL:  # x = 2^t: log x = t, log log x = log t
        if a < 0:
            return None
        return (((F(1), F(0), F(0)), a) if a else ()), (b, g, F(0)), 1.0
    return None


def _fold_fixed(key, assign: dict[str, str]):  # noqa: ANN001, ANN202
    """The monomial with every variable fixed to a constant c on the slice, as a plain power
    v^a with a whole a ≥ 0, folded into the factor c^a: k log n on k = 2 is 2 log n, so it
    merges with log n, and multiples of a named constant then cancel exactly (ω k/3 - 2ω/3
    is 0 at k = 2; review of 24 December 2026)."""
    factor = 1.0
    rest = []
    for v, (a, b, d) in key:
        p = None if is_tower(v) or is_polyatom(v) else _poly(assign.get(v, ""))
        if p is not None and set(p) <= {F(0)} and not b and not d and a >= 0 and a.denominator == 1:
            factor *= float(p.get(F(0), F(0))) ** int(a)
        else:
            rest.append((v, (a, b, d)))
    return (tuple(rest), factor) if factor != 1 else (key, 1.0)


def _merge_key(key, assign: dict[str, str]):  # noqa: ANN001, ANN202
    """The monomial along the slice, as (label, shape) pairs: variables set to the same
    polynomial are the same function, so their factors combine exactly. A double-exponential
    atom keeps its own name as its label (it is evaluated from its inner exponent)."""
    shapes: dict[str, tuple[Fraction, Fraction, Fraction]] = {}
    for v, (a, b, d) in key:
        lab = v if is_tower(v) else _atom_label(v, assign) if is_polyatom(v) else assign.get(v)
        if lab is None:
            return None
        o = shapes.get(lab)
        shapes[lab] = (a, b, d) if o is None else (o[0] + a, o[1] + b, o[2] + d)
    return tuple(sorted((lab, sh) for lab, sh in shapes.items() if any(sh)))


@functools.lru_cache(maxsize=262144)
def _slice_monomial(skey) -> tuple[tuple, float] | None:  # noqa: ANN001
    """Leading growth (T, a, b, g) and coefficient of a monomial without atoms. At most one
    growing factor 2^{...} (from variables set to 2^t, which multiply into one 2^{α t})."""
    growth = [F(0), F(0), F(0)]
    coef = 1.0
    tower = None
    for lab, shape in skey:
        got = _label_growth(lab, shape)
        if got is None:
            return None
        t, (a, b, gg), c = got
        growth = [growth[0] + a, growth[1] + b, growth[2] + gg]
        coef *= c
        if t:
            tower = t if tower is None else (t[0], tower[1] + t[1])
    head = () if tower is None else (*tower[0], tower[1])
    return (head, growth[0], growth[1], growth[2]), coef


@functools.lru_cache(maxsize=262144)
def _slice_poly(skey) -> tuple | None:  # noqa: ANN001
    """The monomial along the slice as an exact polynomial in t, if it is one."""
    out: UPoly = {F(0): F(1)}
    for lab, (a, b, d) in skey:
        if _poly(lab) is None or b or d or a < 0 or a.denominator != 1:
            return None
        for _ in range(int(a)):
            out = _pmul(out, _poly(lab))
    return tuple(out.items())


def _pmul(p: UPoly, q: UPoly) -> UPoly:
    out: UPoly = {}
    for a, x in p.items():
        for b, y in q.items():
            out[a + b] = out.get(a + b, F(0)) + x * y
    return {k: w for k, w in out.items() if w}


# --- a growth along a slice ---------------------------------------------------------------


def _sum_exact(cs: list[Coef]) -> list[Coef]:
    """Add the exact coefficients of merged monomials; keep the others. Shifts of both signs
    stay apart: two unknown infinitesimals, such as A's and B's ε, do not cancel
    (9 December 2026)."""
    v = sum(c.value for c in cs if c.kind == "exact")
    shifts = {c.shift for c in cs if c.kind == "exact" and c.shift}
    out = [c for c in cs if c.kind != "exact"]
    if len(shifts) == 2:
        if v:
            out.append(Coef("exact", v))
        out += [Coef("exact", 0.0, +1), Coef("exact", 0.0, -1)]
    elif v or shifts:
        out.append(Coef("exact", v, shifts.pop() if shifts else 0))
    return out


Term = tuple  # (growth, kind, value); kinds: exact, approx, shift, big, small, family


def leading_terms(g: Growth, sl: Slice, values: dict, ranges: dict | None = None) -> list[Term] | None:
    """The terms of g along the slice. `values`: named constants; `ranges`: (lo, hi) of
    log2 of constant bases with named constants (expr#), taken at the end that makes g
    larger, so that a witness holds for every value in the range."""
    assign = dict(sl.assign)
    merged: dict[tuple, list[Coef]] = {}
    for key, cs in g.terms.items():
        key, factor = _fold_fixed(key, assign)
        skey = _merge_key(key, assign)
        if skey is None:
            return None
        if factor != 1:
            # exact and named-constant multipliers scale; the others are signs of unknowns
            cs = [Coef(c.kind, c.value * factor, c.shift) if c.kind == "exact" or c.kind.startswith("sym:") else c
                  for c in cs]
        merged.setdefault(skey, []).extend(cs)
    out: list[Term] = []
    exact_poly: UPoly = {}
    towers: dict[str, tuple | None] = {}
    heads: dict[tuple, set] = {}  # growing head -> identities of its factors 2^{H}
    for skey, raw in merged.items():
        known: list[Fraction] = []  # exact coefficients (named constants resolved)
        rest: list[Coef] = []
        # monomials merged into one slice monomial are the same function of t, so multiples of
        # one named constant cancel exactly whatever its value: ω(n log n - k log n) is 0 on
        # k = n (1 December 2026)
        sym_total: dict[str, float] = {}
        for c in raw:
            if c.kind.startswith("sym:"):
                sym_total[c.kind] = sym_total.get(c.kind, 0.0) + c.value
        raw = [c for c in raw if not (c.kind.startswith("sym:") and abs(sym_total[c.kind]) <= 1e-15)]
        for c in _sum_exact(raw):
            if c.kind == "exact":
                if c.value:
                    known.append(F(c.value))
                if c.shift:
                    rest.append(Coef("exact", 0.0, c.shift))
            elif c.kind.startswith("sym:"):
                name = c.kind[4:]
                if name in values:
                    known.append(F(c.value) * F(values[name]))
                elif ranges and name in ranges:
                    lo, hi = ranges[name]
                    known.append(F(c.value) * F(hi if c.value > 0 else lo))
                else:
                    return None
            else:
                rest.append(c)
        poly = _slice_poly(skey)
        if poly is not None and known:
            total = sum(known, F(0))
            for e, w in poly:
                exact_poly[e] = exact_poly.get(e, F(0)) + total * w
            known = []
        plain = tuple(e for e in skey if not is_tower(e[0]))
        got = _slice_monomial(plain)
        if got is None:
            return None
        growth, coef = got
        unknown_factor = False  # a constant 2^{H} with an O(·) constant in H
        ident = "label" if growth[0] else None
        for name, (a, b, d) in (e for e in skey if is_tower(e[0])):
            if name not in towers:
                towers[name] = _tower_along(name, sl, values, ranges)
            info = towers[name]
            if info is None or b or d:
                return None
            if info[0] == "const":
                if info[1] is None:
                    unknown_factor = True
                else:
                    coef *= 2.0 ** (float(a) * info[1])
                continue
            _, g3, ch, _exact = info
            if growth[0]:
                return None  # two growing factors in one monomial: not ordered here
            head = (*g3, (1.0 if ch is None else ch) * float(a))
            growth = (head, *growth[1:])
            ident = name
        if coef == 0:
            continue
        if growth[0]:
            heads.setdefault(growth[0][:3], set()).add(ident)
        if unknown_factor:
            # an unknown positive constant: like an O(·) constant of the side the term is on
            sign = 1 if coef > 0 else -1
            for v in known:
                if v:
                    out.append((growth, "big", sign * (1 if v > 0 else -1)))
            for c in rest:
                kind = "shift" if c.kind == "exact" else c.kind
                out.append((growth, kind, (c.shift if c.kind == "exact" else c.sign) * sign))
            continue
        for v in known:
            out.append((growth, "approx", float(v) * coef))
        for c in rest:
            if c.kind == "exact":
                out.append((growth, "shift", c.shift * coef))
            else:
                out.append((growth, c.kind, c.sign * (1 if coef > 0 else -1)))
    if not _heads_ordered(heads, towers):
        return None
    for e, w in exact_poly.items():
        if w:
            out.append((((), e, F(0), F(0)), "exact", w))
    return out


def _tower_along(name: str, sl: Slice, values: dict, ranges: dict | None):  # noqa: ANN202
    """An atom E = 2^{H} along the slice: ("const", log2 E) if H stays bounded (None for an
    unknown constant), ("grow", (a, b, g), c, exact) if H's leading term is c t^a (log t)^b
    (log log t)^g above log t (c None if unknown; `exact` the terms of H if they are exact
    polynomials, else None), and None otherwise (2^{H} would be about a polynomial)."""
    terms = leading_terms(tower_inner(name), sl, values, ranges)
    if terms is None:
        return None
    if not terms:
        return ("const", 0.0)
    top = max(gr for gr, _, _ in terms)
    if top[0]:
        return None
    parts = [(k, v) for gr, k, v in terms if gr == top]
    if any(k not in ("exact", "approx", "big") or (k != "big" and float(v) <= 0) for k, v in parts):
        return None  # H has positive coefficients only (growth.py)
    unknown = any(k == "big" for k, _ in parts)
    total = None if unknown else float(sum(float(v) for _, v in parts))
    if top == ZERO3:
        return ("const", total)
    if top <= POLY3:
        return None
    exact = tuple(sorted((str(gr), str(v)) for gr, k, v in terms)) if all(k == "exact" for _, k, _ in terms) else None
    return ("grow", top[1:], total, exact)


def _heads_ordered(heads: dict[tuple, set], towers: dict) -> bool:
    """Factors 2^{H} of different atoms whose leading terms have the same growth are ordered
    only by clearly different exact coefficients, or are the same function (identical exact
    inner exponents along the slice)."""
    for idents in heads.values():
        if len(idents) < 2:
            continue
        infos = []
        for i in idents:
            if i == "label":
                infos.append(("label", None, None))
            else:
                info = towers[i]
                infos.append((i, info[2], info[3]))
        for (i, c1, e1), (j, c2, e2) in itertools.combinations(infos, 2):
            if i == "label" or j == "label":
                return False
            if e1 is not None and e1 == e2:
                continue
            if c1 is None or c2 is None or abs(c1 - c2) <= TOL * max(1.0, abs(c1), abs(c2)):
                return False
    return True


def tends_to_minus_infinity(terms: list[Term], above: tuple) -> bool:
    """Is the sum certainly -∞ along the slice, with a leading growth above `above`?
    B's unknowns (positive big/small/family) at the top win; A's big wins against numbers;
    an exactly cancelled level is passed only if no approximate term reaches it."""
    by_growth: dict[tuple, list[tuple[str, object]]] = {}
    approx_top = None
    for growth, kind, val in terms:
        by_growth.setdefault(growth, []).append((kind, val))
        if kind in ("approx", "shift") and (approx_top is None or growth > approx_top):
            approx_top = growth
    for growth in sorted(by_growth, reverse=True):
        if growth <= above:
            return False
        if approx_top is not None and growth < approx_top:
            return False  # below an approximate term's leading growth: its corrections are unknown
        parts = by_growth[growth]
        # an O(·) constant of B is as large as needed, one of A as large as A likes (B chooses
        # after A); an o(·) or a family's δ is of lower order than a nonzero number here
        if any(k == "big" and v > 0 for k, v in parts):
            return False
        if any(k == "big" and v < 0 for k, v in parts):
            return True
        exact = sum((v for k, v in parts if k == "exact"), F(0))
        approx = [v for k, v in parts if k == "approx"]
        total = float(exact) + sum(approx)
        scale = max([abs(float(exact))] + [abs(v) for v in approx])
        if total < -TOL * max(1.0, scale):
            return True
        if total > TOL * max(1.0, scale):
            return False
        if any(k in ("small", "family") and v > 0 for k, v in parts):
            return False
        if approx:
            return False  # approximately 0: no evidence
        if any(k == "family" and v < 0 for k, v in parts) and not any(k == "shift" for k, _ in parts):
            # A's δ on a level where everything else cancels exactly: every member of A's
            # family exceeds B by δ times this level, for its own fixed δ > 0, which outgrows
            # every lower level, as for (2 + δ)^t against 2^t W (3 December 2026)
            return True
        shifts = {v for k, v in parts if k == "shift"}
        if shifts and all(v < 0 for v in shifts) and not any(k == "family" for k, _ in parts):
            # only a negative infinitesimal left on this level, such as B's ε in
            # 2^{t - Ω(\sqrt{t})}: a fixed ε > 0 times this level outgrows every lower level
            # (9 December 2026)
            return True
        if any(k in ("family", "shift") for k, _ in parts):
            return False  # an infinitesimal: no evidence
        if any(k == "small" and v < 0 for k, v in parts):
            # A's o(·) on a level where everything else cancels exactly: A's statement allows
            # any function of lower order, such as t / log log log t on the level t, which
            # outgrows every lower level (1 December 2026)
            return True
        # exactly 0 at this level: the next level decides
    return False


# --- slices of a problem's domain ------------------------------------------------------------


def _upoly(g: Growth, assign: dict[str, str]) -> UPoly | None:
    """g along the slice as an exact polynomial in t, if g is a polynomial in the variables."""
    out: UPoly = {}
    for key, cs in g.terms.items():
        if len(cs) != 1 or cs[0].kind != "exact" or cs[0].shift:
            return None
        poly: UPoly = {F(0): F(cs[0].value)}
        for v, (a, b, d) in key:
            lab = assign.get(v)
            if b or d or a < 0 or a.denominator != 1 or lab is None or _poly(lab) is None:
                return None
            for _ in range(int(a)):
                poly = _pmul(poly, _poly(lab))
        for k, w in poly.items():
            out[k] = out.get(k, F(0)) + w
    return {k: w for k, w in out.items() if w}


def _eventually_nonneg(p: UPoly) -> bool:
    return not p or p[max(p)] > 0


_SLICES: dict[tuple, tuple[Slice, ...]] = {}


def _tends_to_plus(terms: list[Term]) -> bool:
    neg = [(gr, k, -v) for gr, k, v in terms]
    return tends_to_minus_infinity(neg, ZERO3)


def _slices_for(domain, symbols: tuple[str, ...], nonpoly: tuple[str, ...] = (),  # noqa: ANN001
                extended: bool = False) -> tuple[Slice, ...]:
    """Bases: all variables t; or the variables never bounded by others (n, N, ...) larger
    (2t, t^2). From each valid base, one or two variables changed. `extended`: the second
    round, with the labels log t and √(log t) for every variable and 2^t for the variables in
    `nonpoly` (only slices that use one of them)."""
    from .decide import growth_key

    key = (tuple((growth_key(a), growth_key(b)) for a, b in domain), symbols, nonpoly, extended)
    if key in _SLICES:
        return _SLICES[key]
    small_side = {v for a, _ in domain for k in a.terms for v, _ in k}
    bound_vars = sorted({v for a, b in domain for gg in (a, b) for k in gg.terms for v, _ in k} & set(symbols))
    sinks = [v for v in symbols if v not in small_side]
    plain = list(MENU)

    def labels(v: str) -> list[str]:
        if not extended:
            return plain
        return plain + list(LOG_LABELS) + ([EXP_LABEL] if v in nonpoly else [])

    new_labels = set(LOG_LABELS) | {EXP_LABEL}
    bases = [{v: "t" for v in symbols}]
    for big in ("2t", "t^2"):
        bases.append({v: (big if v in sinks else "t") for v in symbols})
    out: list[Slice] = []
    seen = set()

    # each constraint depends only on the labels of its own variables: memoize per constraint
    # and per assignment of those (1 December 2026; this was most of the derivation's time)
    gaps = [large - small for small, large in domain]
    gap_vars = [tuple(sorted({v for k in g.terms for v, _ in k})) for g in gaps]
    memo: list[dict[tuple, bool]] = [{} for _ in gaps]

    def valid(c: dict[str, str]) -> bool:
        for i, g in enumerate(gaps):
            if any(v not in c for v in gap_vars[i]):
                return False
            k = tuple(c[v] for v in gap_vars[i])
            ok = memo[i].get(k)
            if ok is None:
                if all(c[v] in MENU for v in gap_vars[i]):
                    p = _upoly(g, c)
                    ok = p is not None and _eventually_nonneg(p)
                else:
                    # labels beyond polynomials: the gap must vanish exactly or tend to +∞
                    terms = leading_terms(g, Slice(tuple(sorted((v, c[v]) for v in gap_vars[i]))), {})
                    ok = terms is not None and (not terms or _tends_to_plus(terms))
                memo[i][k] = ok
            if not ok:
                return False
        return True

    def grows(x: str) -> bool:
        return x not in MENU or max(MENU[x]) > 0

    for base in bases:
        cands = [base]
        for v in symbols:
            for lab in labels(v):
                cands.append({**base, v: lab})
        for v, w in itertools.combinations(bound_vars, 2):
            for a in labels(v):
                for b in labels(w):
                    cands.append({**base, v: a, w: b})
        for c in cands:
            skey = tuple(sorted(c.items()))
            if skey in seen or not any(grows(x) for x in c.values()):
                continue
            if extended and not new_labels & set(c.values()):
                continue  # tried in the first round
            seen.add(skey)
            if valid(c):
                out.append(Slice(skey))
    _SLICES[key] = tuple(out)
    return _SLICES[key]


def slice_names(gs) -> set[str]:  # noqa: ANN001
    """The variables of growths, with each double-exponential atom replaced by the variables
    of its inner exponent: an atom is never a variable of a slice."""
    out: set[str] = set()
    for g in gs:
        for key in g.terms:
            for v, _ in key:
                if is_tower(v):
                    out |= slice_names([tower_inner(v)])
                elif is_polyatom(v):
                    out |= polyatom_poly(v).variables()
                else:
                    out.add(v)
    return out


def slices(ctx, symbols, extended: bool = False) -> tuple[Slice, ...]:  # noqa: ANN001
    """Slices along which every constraint holds for all large t (checked exactly, or from
    leading terms for labels beyond polynomials)."""
    if not ctx.exact_domain:
        return ()
    syms = tuple(sorted(v for v in symbols if not is_tower(v)))
    nonpoly = tuple(v for v in syms if not ctx.poly_bounded(v))
    return _slices_for(ctx.domain, syms, nonpoly, extended)


def unbounded_below(g: Growth, ctx, values: dict, above: tuple = ZERO3) -> Slice | None:  # noqa: ANN001
    """A slice along which g -> -∞ (faster than `above`), if one is found."""
    names = slice_names([g])
    if not names:
        return None
    for extended in (False, True):
        for sl in slices(ctx, set(ctx.symbols) | names, extended):
            terms = leading_terms(g, sl, values)
            if terms is not None and tends_to_minus_infinity(terms, above):
                return sl
    return None


def atom_slices(ctx, symbols, atoms) -> tuple[Slice, ...]:  # noqa: ANN001
    """Slices along which a polynomial atom (growth.py, witness forms) stays the constant 2
    (3 December 2026). A difference such as n^2/4 - k or n(n - 1)/2 - m separates two bounds
    only where it is small while its parts grow (k = n^2/4 - 2), which no label of MENU gives.
    For each atom P and each variable v that P contains only linearly, P = c v + R, v is set
    to (2 - R)/c, the other variables as in the first round's bases (with one of them
    changed); the slice is kept if v tends to +∞ and every constraint holds for all large t
    (checked exactly)."""
    if not ctx.exact_domain:
        return ()
    syms = tuple(sorted(v for v in symbols if not is_tower(v) and not is_polyatom(v)))
    gaps = [large - small for small, large in ctx.domain]
    small_side = {v for a, _ in ctx.domain for k in a.terms for v, _ in k}
    sinks = [v for v in syms if v not in small_side]
    bases = [{v: "t" for v in syms}]
    for big in ("2t", "t^2"):
        bases.append({v: (big if v in sinks else "t") for v in syms})
    out: list[Slice] = []
    seen: set = set()
    for name in sorted(atoms):
        p = polyatom_poly(name)
        for v in sorted(p.variables()):
            lin = ((v, (F(1), F(0), F(0))),)
            if any(v in {w for w, _ in key} and key != lin for key in p.terms) or lin not in p.terms:
                continue
            (cv,) = p.terms[lin]
            c = F(cv.value)
            rest = Growth({k: list(cs) for k, cs in p.terms.items() if k != lin})
            cands = []
            for base in bases:
                cands.append(base)
                for w in syms:
                    if w != v:
                        cands += [{**base, w: lab} for lab in MENU]
            for cand in cands:
                cand = {w: lab for w, lab in cand.items() if w != v}
                r = _upoly(rest, cand) if rest.terms else {}
                if r is None:
                    continue
                vp = {e: -w / c for e, w in r.items()}
                vp[F(0)] = vp.get(F(0), F(0)) + F(2) / c
                vp = {e: w for e, w in vp.items() if w}
                if not vp or max(vp) == 0 or vp[max(vp)] <= 0:
                    continue
                lab = poly_label(vp)
                assign = {**cand, v: lab}
                key = tuple(sorted(assign.items()))
                if key in seen:
                    continue
                seen.add(key)
                ok = True
                for g in gaps:
                    q = _upoly(g, assign)
                    if q is None or not _eventually_nonneg(q):
                        ok = False
                        break
                if ok:
                    out.append(Slice(key))
    return tuple(out)
