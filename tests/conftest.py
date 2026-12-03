"""The comparator cache (src/pear/bounds/cache.py) for the test suite (3 December 2026).

Tests read the cache that `python -m pear derive --cache build/cache` keeps (as CI runs it
before pytest), so the full-data tests reuse what derive computed. Every cached answer is a
pure function of its key and the file is tied to a hash of the comparator code, so this
changes no outcome. Tests never write the file: a test that tampers with an answer (as
test_decide does with a certificate) must not leave it for later runs. PEAR_CACHE=off runs the
suite without the cache; PEAR_CACHE=DIR reads DIR.
"""

from __future__ import annotations

import os
from pathlib import Path

from pear.bounds import cache

ROOT = Path(__file__).resolve().parents[1]


def _cache_dir() -> Path | None:
    setting = os.environ.get("PEAR_CACHE", "")
    if setting.lower() in ("off", "0", "no", "false"):
        return None
    return Path(setting) if setting else ROOT / "build" / "cache"


def pytest_sessionstart(session) -> None:  # noqa: ANN001
    d = _cache_dir()
    if d is not None:
        cache.load(d)

