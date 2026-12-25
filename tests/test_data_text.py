"""Checks on the text in data/ (review of 24 December 2026, approved by Serge on 26 December).

Open work marked TODO(verify) belongs in `editor_note` fields, which the site never shows. Text
written through a shell or a double-quoted YAML string can lose `$n`, `$1` or `\\t`: such damage
shows as control characters, an odd number of `$`, or the shell's flags "hmBc" (from `$-`).
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

DATA = Path(__file__).resolve().parents[1] / "data"


def _strings(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from _strings(v, f"{path}.{k}" if path else str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _strings(v, f"{path}[{i}]")
    elif isinstance(node, str):
        yield path, node


STRINGS = [
    (p.relative_to(DATA).as_posix(), ypath, text)
    for p in sorted(DATA.rglob("*.yaml"))
    for ypath, text in _strings(yaml.safe_load(p.read_text(encoding="utf-8")))
]


def _fail(hits):
    if hits:
        pytest.fail("\n".join(f"{f}: {y}: {t[:120]!r}" for f, y, t in hits[:20]) + f"\n({len(hits)} in all)")


def test_open_work_is_in_editor_notes():
    _fail([(f, y, t) for f, y, t in STRINGS if "TODO" in t and not y.endswith("editor_note")])


def test_no_control_characters():
    _fail([(f, y, t) for f, y, t in STRINGS if re.search(r"[\x00-\x08\x0b-\x1f\x7f\x85\u2028\u2029]", t)])


def test_maths_delimiters_balanced():
    _fail([(f, y, t) for f, y, t in STRINGS if len(re.findall(r"(?<!\\)\$", t)) % 2])


def test_no_shell_expansion_artefacts():
    _fail([(f, y, t) for f, y, t in STRINGS if "hmBc" in t])
