"""Text for the public site (Serge, 26 December 2026): the data keeps who decided what and
the working notes; the pages leave them out.

`public_text` removes from a note
- attributions of decisions to Serge ("(Serge Gaspers, 21 November 2026: …)", "approved by
  Serge on …", "at Serge's request"), and sentences that are only such an attribution;
- open work marked TODO(verify), which belongs in `editor_note` fields (left out whole);
- sentences saying that a parameter is not mapped by a reduction.

Mentions of Serge Gaspers as an author, or of his web page, stay.
"""

from __future__ import annotations

import re
from typing import Any

MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE = rf"\d{{1,2}} (?:{MONTHS}) \d{{4}}"
SERGE = r"Serge(?: Gaspers)?(?:['’]s?)?"
TODO = "TODO\u2060VERIFY"  # TODO(verify) without its parentheses while the text is processed

# words that make a mention of Serge a decision (not an authorship or his web page)
DECISION_WORDS = re.compile(
    rf"{DATE}|request|approved|decided|chosen|confirmed|suggested|accepted|agreed|asked|suspected|\brule\b|same day"
    r"|\bto (?:confirm|choose|approve|say|decide)\b",
    re.I)

# sentences that are only an attribution
ATTRIBUTION = [
    re.compile(r"^(?:Added|Entered|Confirmed|Guess accepted|Definition agreed|Form decided|Decided)\b.*\bSerge\b"),
    re.compile(rf"^Serge(?: Gaspers)?(?:,? {DATE}|:| to )"),
]
NOT_MAPPED = re.compile(r"\b(?:is|are) not mapped\b")

# attributions outside parentheses
CLAUSES = [
    (re.compile(rf" by Serge Gaspers, a co-author, on {DATE}"), " by a co-author"),
    (re.compile(rf"^{SERGE} confirmed on {DATE} that "), "It was confirmed that "),
    (re.compile(rf"^Flag approved by {SERGE} on {DATE}: (\w)"), lambda m: m.group(1).upper()),
    (re.compile(rf"^[^;]*? confirmed by {SERGE} \({DATE}\); (\w)"), lambda m: m.group(1).upper()),
    (re.compile(rf",? (?:and |as )?(?:approved|decided|chosen|confirmed|suggested|accepted|agreed)(?: for entry)?"
                rf" by {SERGE}(?:,? (?:on )?{DATE}| \({DATE}\)| the same day)?(?=[.,;:)]|$)"), ""),
    (re.compile(rf",? (?:added |entered |written )?at {SERGE} request(?:,? {DATE}| \({DATE}(?:: [^)]*)?\))?"), ""),
    (re.compile(rf" by {SERGE}(?:,? (?:on )?{DATE}| \({DATE}\)| the same day)?"), ""),
]

# a full stop after these does not end a sentence
ABBREVIATIONS = re.compile(
    r"(?:\b[A-Z]|\bal|e\.g|i\.e|\bcf|\bvs|\bresp|\bComput|\bSci|\bMath|\bSyst|\bTheor|\bInf|\bProc|\bLett|\bAppl"
    r"|\bAlg|\bDisc|\bMeth|\bStruct|\bOptim|\bRes|\bOper|\bNo|\bVol|\bpp|\bSect?|\bThm|\bEq|\bFig)\.$")


def _split_outside_math(text: str, sep: str) -> list[str]:
    """Split on sep where it is not inside $…$."""
    parts, buf, in_math, i = [], "", False, 0
    while i < len(text):
        if text[i] == "$":
            in_math = not in_math
        if not in_math and text.startswith(sep, i):
            parts.append(buf)
            buf, i = "", i + len(sep)
            continue
        buf += text[i]
        i += 1
    parts.append(buf)
    return parts


def _sentences(text: str) -> list[str]:
    """Sentences: split after a full stop followed by a space and a capital letter (or arXiv),
    outside $…$ and parentheses, and not after an abbreviation or an initial."""
    out, start, depth, in_math = [], 0, 0, False
    for m in re.finditer(r"\$|\(|\)|(?:(?<=[.!?])|(?<=[.!?][\"”]))\s+(?=[A-Z\"“]|arXiv)", text):
        tok = m.group(0)
        if tok == "$":
            in_math = not in_math
        elif tok == "(" and not in_math:
            depth += 1
        elif tok == ")" and not in_math:
            depth = max(0, depth - 1)
        elif not in_math and depth == 0 and tok.isspace() and not ABBREVIATIONS.search(text[start:m.start()]):
            out.append(text[start:m.start()])
            start = m.end()
    out.append(text[start:])
    return out


def _is_decision(s: str) -> bool:
    if "Serge" not in s or re.search(r"Serge Gaspers['’]s? page", s):
        return False
    return bool(DECISION_WORDS.search(s)) or s.strip() in ("Serge", "Serge Gaspers") or s.lstrip().startswith("Serge:")


def _without_todo(s: str) -> str:
    """s up to its TODO(verify), without the punctuation before it."""
    return re.sub(rf"[\s,;:(]*{TODO}.*$", "", s, flags=re.S) if TODO in s else s


def _parenthetical(inner: str) -> str:
    """The content of a parenthetical without its attributions and open work ('' if nothing is left)."""
    segments = []
    for seg in _split_outside_math(inner, "; "):
        seg = _without_todo(seg)
        if not seg.strip():
            continue
        if not _is_decision(seg):
            segments.append(seg)
            continue
        if re.match(rf"\s*{SERGE}(?:[,:]|\s*$| rule)", seg):
            continue  # "Serge Gaspers, 21 November 2026: …", "Serge", "Serge: …"
        clauses = []
        for c in _split_outside_math(seg, ", "):
            if _is_decision(c):
                continue
            if re.match(rf"\s*{DATE}:", c):
                break  # Serge's words after the date of a decision: "decided by Serge, 21 November 2026: …"
            if not re.fullmatch(rf"\s*(?:(?:added|entered|checked)(?: on)? )?{DATE}\s*", c):
                clauses.append(c)
        if clauses:
            segments.append(", ".join(clauses))
    return "; ".join(segments)


def _parentheticals(text: str) -> str:
    out, i = [], 0
    while i < len(text):
        if text[i] == "(":
            depth, j = 0, i
            while j < len(text):
                depth += {"(": 1, ")": -1}.get(text[j], 0)
                if depth == 0:
                    break
                j += 1
            inner = text[i + 1:j]
            if j < len(text) and ("Serge" in inner or TODO in inner) and "(" not in inner:
                kept = _parenthetical(inner)
                if kept:
                    out.append("(" + kept + ")")
                elif out and out[-1] == " ":
                    out.pop()
                i = j + 1
                continue
        out.append(text[i])
        i += 1
    return "".join(out)


def public_text(text: str) -> str:
    if "Serge" not in text and "TODO(verify)" not in text and "not mapped" not in text:
        return text
    kept = []
    for s in _sentences(text.replace("TODO(verify)", TODO)):
        if s.lstrip().startswith(TODO) or NOT_MAPPED.search(s) or (
                any(p.search(s) for p in ATTRIBUTION) and _is_decision(s)):
            continue
        s = _parentheticals(s)
        if TODO in s:
            end = re.search(r"[.!?]\s*$", s)
            s = _without_todo(s)
            if end and not re.search(r"[.!?][\"”]?$", s):
                s += end.group(0).strip()
        for pat, repl in CLAUSES:
            s = pat.sub(repl, s)
        kept.append(s)
    return " ".join(k.strip() for k in kept if k.strip()).replace(TODO, "TODO(verify)")


def public(obj: Any, skip: frozenset[str] = frozenset({"authors"})) -> Any:
    """public_text applied to every string in a JSON-like object, except under the keys in skip;
    editor notes are left out."""
    if isinstance(obj, str):
        return public_text(obj)
    if isinstance(obj, list):
        return [public(x, skip) for x in obj]
    if isinstance(obj, dict):
        return {k: v if k in skip else public(v, skip) for k, v in obj.items() if k != "editor_note"}
    return obj
