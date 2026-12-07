"""Comparator results kept across runs (Serge, 1 December 2026: "add caching across runs";
3 December 2026: "add more to the cache").

Every table holds a pure function of its key, so a stored answer is the answer a fresh run
would compute. Keys hold the bounds themselves, a fingerprint of the context and the
comparator's global modes (compare.modes()):

- `decide`: whether a growth is bounded below on a problem's domain, with its certificates
  (decide.bounded_below);
- `unordered`: incomparable or undecided, for pairs the comparator could not order
  (compare._unordered);
- `le`, `refuted`, `explain`: A ⪯ B proved, the witness that it fails, the proof for readers
  (compare.le, compare.refuted, compare.explain), for analysed bounds as `analyse` returns them;
- `ostar`, `display`: a bound's O* form and its rendering (display.ostar, display.display);
- `samples`: the sample points of a problem's domain (numeric.samples).

The file is tied to a hash of the comparator's source (`src/pear/bounds/*.py`): any change to
the comparator starts a new cache, so a cached verdict never outlives the code that made it.
Data changes need no invalidation, since keys contain everything the answer depends on.
"""

from __future__ import annotations

import hashlib
import pickle
from pathlib import Path
from typing import Any

_HERE = Path(__file__).parent
TABLES = ("decide", "unordered", "le", "refuted", "explain", "ostar", "display", "samples")
STORE: dict[str, dict[Any, Any]] = {name: {} for name in TABLES}
ENABLED = [False]
_FP: dict[int, tuple[object, str]] = {}


def code_hash() -> str:
    h = hashlib.sha256()
    for f in sorted(_HERE.glob("*.py")):
        h.update(f.name.encode())
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


def fingerprint(ctx) -> str:  # noqa: ANN001
    """A stable key for a comparison context: every field that answers depend on."""
    hit = _FP.get(id(ctx))
    if hit is not None and hit[0] is ctx:
        return hit[1]
    from .decide import growth_key

    parts = (
        tuple(sorted(ctx.not_poly_bounded)),
        tuple(sorted(ctx.le.items())),
        tuple(sorted(ctx.coef.items())),
        tuple(sorted(ctx.constants.items())),
        tuple(growth_key(g) for g in ctx.nonneg),
        tuple((growth_key(a), growth_key(b)) for a, b in ctx.domain),
        ctx.exact_domain,
        tuple(ctx.symbols),
        tuple(sorted(ctx.lower.items())),
        tuple(sorted(ctx.loose.items())),
    )
    fp = hashlib.sha256(repr(parts).encode()).hexdigest()[:24]
    _FP[id(ctx)] = (ctx, fp)
    return fp


_MISSING = object()


def memo(table: str, key: Any, compute):  # noqa: ANN001, ANN201
    """compute(), stored under `key` in `table` while the cache is on."""
    if not ENABLED[0]:
        return compute()
    t = STORE.setdefault(table, {})
    got = t.get(key, _MISSING)
    if got is _MISSING:
        got = t[key] = compute()
    return got


def path_for(cache_dir: Path) -> Path:
    return cache_dir / f"comparator-{code_hash()}.pickle"


def load(cache_dir: Path) -> int:
    """Turn the cache on and read what an earlier run of the same code stored."""
    ENABLED[0] = True
    p = path_for(cache_dir)
    if p.exists():
        try:
            got = pickle.loads(p.read_bytes())
            for name, table in got.items():
                STORE.setdefault(name, {}).update(table)
        except Exception:  # noqa: BLE001 - a damaged cache is ignored and rebuilt
            pass
    return sum(len(t) for t in STORE.values())


def save(cache_dir: Path) -> Path:
    cache_dir.mkdir(parents=True, exist_ok=True)
    for old in cache_dir.glob("comparator-*.pickle"):
        if old != path_for(cache_dir):
            old.unlink()  # made by other code: never valid again
    p = path_for(cache_dir)
    tmp = p.with_suffix(".tmp")
    tmp.write_bytes(pickle.dumps(STORE, protocol=pickle.HIGHEST_PROTOCOL))
    tmp.replace(p)
    return p
