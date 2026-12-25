"""Text for the public site (src/pear/public.py; Serge, 26 December 2026)."""

from __future__ import annotations

import pytest

from pear.public import public, public_text


@pytest.mark.parametrize(("text", "shown"), [
    # Serge's examples
    ("The reduction maps $(G, k) \\mapsto (\\overline{G}, k)$. The number of edges of $\\overline{G}$, $n(n-1)/2 - m$, "
     "is not mapped (Serge, 25 November 2026): Clique has no parameter for it, and Independent Set is listed as a "
     "related problem.", "The reduction maps $(G, k) \\mapsto (\\overline{G}, k)$."),
    ("Extension written by the site (Serge Gaspers, 21 November 2026: the paper is correct for its definition of a "
     "biclique, not PEAR's).", "Extension written by the site."),
    # decisions in parentheses, clauses and whole sentences
    ("Theoretical Computer Science 1976 (chosen by Serge Gaspers, 18 November 2026). The three sources agree.",
     "Theoretical Computer Science 1976. The three sources agree."),
    ("A counting algorithm answers the decision version (rulebook §2b, approved by Serge on 27 November 2026): the "
     "graph is 3-colourable.", "A counting algorithm answers the decision version (rulebook §2b): the graph is 3-colourable."),
    ("is a forest (brute force; added at Serge Gaspers's request, 20 November 2026).", "is a forest (brute force)."),
    ("Only the Algorithmica version is cited (decided by Serge Gaspers, 21 November 2026: enter what is in the "
     "Algorithmica paper, not the ISAAC 2006 paper). Beaten by van Rooij.",
     "Only the Algorithmica version is cited. Beaten by van Rooij."),
    ("Written by the site (approved by Serge Gaspers, 3 December 2026, as a version with polynomially bounded scores).",
     "Written by the site (as a version with polynomially bounded scores)."),
    ("Site-written composition, written at Serge Gaspers's request (7 December 2026). Unverified (claimed refutation "
     "of ETH).", "Site-written composition. Unverified (claimed refutation of ETH)."),
    ("Flagged on 17 November 2026, approved by Serge Gaspers.", "Flagged on 17 November 2026."),
    ("Marked as flawed by Serge Gaspers, a co-author, on 11 November 2026.", "Marked as flawed by a co-author."),
    ("Extended to the bounded-degree versions by Serge Gaspers, 21 November 2026.", "Extended to the bounded-degree versions."),
    ("No memoization found. Confirmed by Serge, 17 December 2026.", "No memoization found."),
    ("Read in arXiv v2. Serge Gaspers, 27 November 2026: no error flag for now. arXiv v2, 13 October 2016; "
     "Algorithmica 2023.", "Read in arXiv v2. arXiv v2, 13 October 2016; Algorithmica 2023."),
    ("one of Karp's 21 NP-complete problems. Serge to confirm the citation and the attestations.",
     "one of Karp's 21 NP-complete problems."),
    # open work
    ("Read in arXiv v1. TODO(verify): the J. ACM version of the table. Deterministic.", "Read in arXiv v1. Deterministic."),
    ("Report, Universität Bonn (TODO(verify): report number)", "Report, Universität Bonn"),
    ("the TCS 2013 version was not read (TODO(verify): its constant; arXiv 2205.08022 cites $O^*(1.0835^n)$). "
     "Deterministic.", "the TCS 2013 version was not read. Deterministic."),
    ("it is recorded as deterministic (TODO(verify)).", "it is recorded as deterministic."),
    ("is derandomized (Section 4); TODO(verify) the same for Steiner Cut.", "is derandomized (Section 4)."),
])
def test_decisions_and_open_work_are_left_out(text, shown):
    assert public_text(text) == shown


@pytest.mark.parametrize("text", [
    "Serge Gaspers and Stefan Szeider. Strong Backdoors to Bounded Treewidth SAT.",
    "Katie Clinch, Serge Gaspers, Zixu He, Simon Mackenzie and Tiankuang Zhang",
    "the MFCS version (author copy on Serge Gaspers's page) states $O(1.6181^n)$.",
    "Read in the author copy on Serge Gaspers's homepage.",
])
def test_authors_and_copies_stay(text):
    assert public_text(text) == text


def test_public_skips_authors():
    obj = {"authors": "Serge Gaspers, 21 November 2026", "note": ["Confirmed by Serge, 17 December 2026."]}
    assert public(obj) == {"authors": "Serge Gaspers, 21 November 2026", "note": [""]}


def test_public_leaves_out_editor_notes():
    assert public({"note": "Read in v2.", "editor_note": "TODO(verify): the journal version."}) == {"note": "Read in v2."}
