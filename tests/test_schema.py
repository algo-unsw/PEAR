"""Validator tests: the fictional fixture set passes, and each rule catches its case."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any, Callable

import pytest

from pear.__main__ import main
from pear.validate import read_data_dir, validate_dir, validate_raw

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).parent / "fixtures" / "valid"

PA = ("problems", "problem-a")
PB = ("problems", "problem-b")
PAPER = ("papers", "author-example-2000")
ALG = ("algorithms", "problem-a--k--author-example-2000")
RED = ("reductions", "problem-b--to--problem-a")
HYP_H = ("hypotheses", "hypothesis-h")
HYP_G = ("hypotheses", "hypothesis-g")
LB = ("lower-bounds", "problem-a--n--author-example-2000")
PARAM = ("parameters", "example-width")
CONST = ("constants", "omega")
IMPL = ("implementations", "example-solver")


@pytest.fixture(scope="module")
def fixture_raw() -> tuple[dict[str, dict[str, Any]], Any]:
    raw, redirects, issues = read_data_dir(FIXTURES)
    assert issues == []
    return raw, redirects


def issues_after(fixture_raw, target: tuple[str, str], change: Callable[[dict], None], redirects=None):
    raw, base_redirects = fixture_raw
    raw = copy.deepcopy(raw)
    change(raw[target[0]][target[1]])
    _, issues = validate_raw(raw, base_redirects if redirects is None else redirects)
    return [str(i) for i in issues]


def test_fixtures_are_valid():
    data, issues = validate_dir(FIXTURES)
    assert [str(i) for i in issues] == []
    assert len(data.problems) == 2


def test_repository_data_is_valid():
    _, issues = validate_dir(ROOT / "data")
    assert [str(i) for i in issues] == []


def test_cli_exit_codes(tmp_path, capsys):
    assert main(["validate", str(FIXTURES)]) == 0
    (tmp_path / "stray.yaml").write_text("x: 1\n")
    assert main(["validate", str(tmp_path)]) == 1
    assert "unexpected file" in capsys.readouterr().out


def _set(path: str, value: Any) -> Callable[[dict], None]:
    *head, last = path.split(".")

    def change(entry: dict) -> None:
        node = entry
        for key in head:
            node = node[int(key)] if isinstance(node, list) else node[key]
        if value is _DELETE:
            del node[last]
        else:
            node[last] = value

    return change


_DELETE = object()

CASES = [
    # per-file schema
    ("unknown field", PA, _set("colour", "red"), "Extra inputs are not permitted"),
    ("missing field", PA, _set("category", _DELETE), "category: Field required"),
    ("category off list", PA, _set("category", "music"), "category"),
    ("subcategory off list", PA, _set("subcategory", "music"), "subcategory"),
    ("subcategory outside graphs", PA,
     lambda e: (_set("category", "sets")(e), _set("subcategory", "morphisms")(e)), "only for graph problems"),
    ("bad id pattern", PA, _set("id", "Problem_A"), "id: String should match pattern"),
    ("id differs from file", PB, _set("id", "problem-c"), "does not match the file name"),
    ("parameter redefines n", PB, _set("parameters.n", {"meaning": "x"}), "must not redefine"),
    ("unknown default version", PA, _set("default_version", "counting"), "default_version 'counting'"),
    ("decision without question", PB, _set("versions.decision.question", _DELETE), "has a question and no goal"),
    ("optimisation with question", PA, _set("versions.optimisation.question", "Q?"), "has a goal and no question"),
    ("shared_bounds unknown version", PA, _set("shared_bounds.0.versions", ["decision", "nope"]), "unknown version 'nope'"),
    (
        "overlapping shared_bounds",
        PA,
        _set("shared_bounds", [{"versions": ["decision", "search"], "because": "x"}, {"versions": ["search", "optimisation"], "because": "y"}]),
        "more than one shared_bounds group",
    ),
    ("constraint without relation", PA, _set("constraints.0.constraint", "k n"), "constraints.0.constraint"),
    ("constraint without justification", PA, _set("constraints.0.because", _DELETE), "because: Field required"),
    ("poly_bounded not boolean", PB, _set("parameters.t.poly_bounded", "sometimes"), "poly_bounded"),
    ("generalises cycle", PA, _set("versions.optimisation.generalises", ["weighted"]), "cycle"),
    (
        "generalises cycle through a map",
        PA,
        _set("versions.optimisation.generalises", [{"version": "weighted", "parameter_map": {"k": "w"}}]),
        "cycle",
    ),
    (
        "generalises maps an unknown parameter",
        PA,
        _set("versions.weighted.generalises", [{"version": "optimisation", "parameter_map": {"z": "k"}}]),
        "unknown parameter 'z'",
    ),
    (
        "generalises with an empty map",
        PA,
        _set("versions.weighted.generalises", [{"version": "optimisation", "parameter_map": {}}]),
        "parameter_map",
    ),
    # weights are positive integers unless the version says otherwise (26 November 2026)
    (
        "weight 0 without a declaration",
        PA,
        _set("versions.weighted.input", r"A graph $G$ with vertex weights $w \colon V \to \mathbb{Z}_{\ge 0}$."),
        "allows positive-integers (the default)",
    ),
    (
        "declared weights differ from the input",
        PA,
        _set("versions.weighted", {"kind": "optimisation", "input": r"A graph $G$ with vertex weights $w \colon V \to \mathbb{Z}_{\ge 1}$.",
                                   "goal": "Find the minimum weight of property A in $G$.", "weights": "nonnegative-integers"}),
        "allows nonnegative-integers",
    ),
    ("weights declared without a weight function", PA, _set("versions.weighted.weights", "integers"), "no weight function"),
    ("unknown weight kind", PA, _set("versions.weighted.weights", "reals"), "weights"),
    ("review without date", PB, _set("review", {"approved_by": "Serge Gaspers"}), "both approved_by and date"),
    ("review by someone else", PB, _set("review", {"approved_by": "Someone Else", "date": "2026-11-07"}), "review.approved_by"),
    ("reduction type not agreed", RED, _set("type", "parameterized"), "type: Input should be"),
    ("call_sizes with one call", RED, _set("call_sizes", "all of size n"), "call_sizes only applies"),
    ("formal proof without link", RED, _set("formal", {"status": "proved"}), "needs a prover and a link"),
    ("fmm without algebraic", ALG, _set("properties.fast_matrix_multiplication", True), "sub-tag of algebraic"),
    ("galactic without a reason", ALG, _set("properties.galactic", True), "impractical_constants"),
    ("missing property", ALG, _set("properties.algebraic", _DELETE), "algebraic: Field required"),
    ("unknown notation", ALG, _set("bound.notation", "Theta"), "bound.notation"),
    ("unknown randomized error", ALG, _set("properties.randomized", {"error": "sometimes"}), "randomized"),
    ("open access without link", PAPER, _set("versions.arxiv-v1.arxiv", _DELETE), "needs a url, arxiv id or doi"),
    ("claimed refuted without source", HYP_G, _set("status_sources", []), "needs at least one status source"),
    # across files
    ("unknown shared parameter", PA, _set("parameters.w", {"shared": "nope"}), "unknown shared parameter 'nope'"),
    ("shared parameter symbol mismatch", PARAM, _set("symbol", "z"), "uses the symbol 'z'"),
    ("unknown related problem", PA, _set("related.0.problem", "nope"), "unknown problem 'nope'"),
    ("related both ways the same", PB, _set("related", [{"problem": "problem-a", "relation": "generalisation"}]), "not special-case"),
    ("related to itself", PB, _set("related", [{"problem": "problem-b", "relation": "variant"}]), "related to itself"),
    ("unknown problem", ALG, _set("problem", "nope"), "unknown problem 'nope'"),
    ("unknown proved_for version", ALG, _set("proved_for", "counting"), "has no version 'counting'"),
    ("bound uses undefined parameter", ALG, _set("bound.parameters", ["k", "tw"]), "parameter 'tw' is not defined"),
    ("unknown hypothesis", ALG, _set("conditional_on", ["eth"]), "unknown hypothesis 'eth'"),
    ("unknown paper", ALG, _set("source.paper", "nope"), "unknown paper 'nope'"),
    ("unknown paper version", ALG, _set("source.statements.journal", {"statement": "Theorem 1"}), "has no version 'journal'"),
    ("folklore reference to unknown version", RED, _set("source.reference.version", "journal"), "has no version 'journal'"),
    ("unknown reduction target version", RED, _set("to.version", "weighted-search"), "has no version 'weighted-search'"),
    ("parameter map sets unknown parameter", RED, _set("parameter_map.tw", "k"), "parameter 'tw' is not defined by problem 'problem-a'"),
    ("variant map sets unknown parameter", RED, _set("variants.0.parameter_map.tw", "k"), "variants.0.parameter_map"),
    ("variant map does not parse", RED, _set("variants.0.parameter_map.w", "k +"), "variants.0.parameter_map.w"),
    ("variant time does not parse", RED, _set("variants.0.time", "O(q)"), "variants.0.time"),
    ("variant source paper unknown", RED, _set("variants.0.source.paper", "nope"), "unknown paper 'nope'"),
    ("variant without note", RED, _set("variants.0.note", _DELETE), "note: Field required"),
    ("variant to unknown problem", RED, _set("variants.0.to", {"problem": "nope", "version": "decision"}), "unknown problem 'nope'"),
    ("variant map checked against its own target", RED, _set("variants.0.to", {"problem": "problem-b", "version": "decision"}), "parameter 'w' is not defined by problem 'problem-b'"),
    (
        "duplicate variant ids",
        RED,
        _set("variants", [{"id": "v", "note": "x", "parameter_map": {"k": "k"}}, {"id": "v", "note": "y", "parameter_map": {"k": "k"}}]),
        "variant ids must be unique",
    ),
    # bound strings (bounds §1)
    ("bound with unknown variable", ALG, _set("bound.as_stated", "O(2^{x})"), "unknown variable"),
    ("bound that does not parse", ALG, _set("bound.as_stated", "O(1.5^{k}"), "unbalanced"),
    ("parameters differ from as_stated", ALG, _set("bound.parameters", ["k"]), "but as_stated uses ['k', 'n']"),
    ("notation differs from as_stated", ALG, _set("bound.notation", "O*"), "does not match the notation"),
    ("lower bound that does not parse", LB, _set("bound.as_stated", "2^{o(q)}"), "unknown variable"),
    ("reduction time that does not parse", RED, _set("time", "O(n + q)"), "time"),
    ("parameter map that does not parse", RED, _set("parameter_map.k", "k +"), "parameter_map.k"),
    ("parameter map using target-only variable", RED, _set("parameter_map.k", "w"), "unknown variable"),
    ("constraint with unknown variable", PA, _set("constraints.0.constraint", "k \\le zz"), "constraints"),
    # named constants (bounds §2)
    ("constant with unknown symbol", CONST, _set("symbol", "\\theta"), "not a named constant"),
    ("constant value not a number", CONST, _set("bounds.0.value", "n"), "is not a number"),
    ("constant without upper bound", CONST, _set("bounds.0.status", "refuted"), "needs at least one upper bound"),
    ("constant bounds cross", CONST, _set("bounds.1.value", "3"), "exceeds upper bound"),
    ("constant source paper unknown", CONST, _set("bounds.0.sources.0.paper", "nope"), "unknown paper 'nope'"),
    ("hypothesis implies itself", HYP_H, _set("implies", ["hypothesis-h"]), "cannot imply itself"),
    ("hypothesis implies unknown", HYP_H, _set("implies", ["nope"]), "unknown hypothesis 'nope'"),
    ("lower bound unknown version", LB, _set("version", "search-x"), "has no version 'search-x'"),
    # implementations (schema §12)
    ("ranking unknown implementation", PA, _set("implementations.ranked", ["example-solver", "nope"]), "unknown implementation 'nope'"),
    ("ranking lists twice", PA, _set("implementations.ranked", ["example-solver", "example-solver"]), "ranked twice"),
    ("ranking empty", PA, _set("implementations.ranked", []), "implementations.ranked"),
    ("ranking without date", PA, _set("implementations.as_of", _DELETE), "implementations.as_of"),
    ("ranking lists a heuristic", IMPL, _set("solves.0.exact", False), "is not marked exact for 'problem-a'"),
    ("ranking needs exactness stated", IMPL, _set("solves.0.exact", _DELETE), "is not marked exact for 'problem-a'"),
    ("implementation solves unknown problem", IMPL, _set("solves.1.problem", "nope"), "unknown problem 'nope'"),
    ("implementation solves unknown version", IMPL, _set("solves.0.versions", ["counting"]), "has no version 'counting'"),
    ("implementation solves nothing", IMPL, _set("solves", []), "solves"),
    ("implementation fact without source", IMPL, _set("facts.0.source", _DELETE), "facts.0.source"),
]


@pytest.mark.parametrize(
    ("target", "change", "expected"),
    [pytest.param(t, c, e, id=name) for name, t, c, e in CASES],
)
def test_rule(fixture_raw, target, change, expected):
    issues = issues_after(fixture_raw, target, change)
    assert any(expected in i for i in issues), issues


def test_m_is_only_defined_when_problem_has_relations(fixture_raw):
    def drop_m(problem: dict) -> None:
        del problem["objects"]["m"]

    raw, redirects = fixture_raw
    raw = copy.deepcopy(raw)
    drop_m(raw["problems"]["problem-a"])
    raw["algorithms"]["problem-a--k--author-example-2000"]["bound"]["parameters"] = ["k", "m"]
    _, issues = validate_raw(raw, redirects)
    assert any("parameter 'm' is not defined" in str(i) for i in issues)


@pytest.mark.parametrize(
    ("redirects", "expected"),
    [
        ({"problems": {"old-problem-a": "nope"}}, "redirect target 'nope' does not exist"),
        ({"problems": {"problem-b": "problem-a"}}, "shadows an existing entry"),
        ({"widgets": {}}, "unknown folder 'widgets'"),
    ],
)
def test_redirects(fixture_raw, redirects, expected):
    issues = issues_after(fixture_raw, PB, lambda e: None, redirects=redirects)
    assert any(expected in i for i in issues), issues


def test_no_follow_on_errors_for_invalid_entries(fixture_raw):
    issues = issues_after(fixture_raw, PB, _set("category", "music"))
    assert any("problem-b.yaml: category" in i for i in issues)
    assert not any("unknown problem 'problem-b'" in i for i in issues), issues


def test_wrong_extension_and_location(tmp_path):
    (tmp_path / "problems").mkdir()
    (tmp_path / "problems" / "x.yml").write_text("id: x\n")
    (tmp_path / "widgets").mkdir()
    (tmp_path / "widgets" / "y.yaml").write_text("id: y\n")
    _, issues = validate_dir(tmp_path)
    text = [str(i) for i in issues]
    assert any("use the .yaml extension" in t for t in text)
    assert any("unexpected location" in t for t in text)


def test_bound_using_a_constant_needs_its_entry(fixture_raw):
    raw, redirects = fixture_raw
    raw = copy.deepcopy(raw)
    raw["algorithms"]["problem-a--k--author-example-2000"]["bound"]["as_stated"] = "O(1.5^{k} + k n^{\\omega})"
    _, issues = validate_raw(raw, redirects)
    assert [str(i) for i in issues] == []
    del raw["constants"]["omega"]
    _, issues = validate_raw(raw, redirects)
    assert any("data/constants/omega.yaml does not exist" in str(i) for i in issues)


def test_problem_context_uses_data(fixture_raw):
    from pear.validate import problem_context

    raw, redirects = fixture_raw
    data, _ = validate_raw(copy.deepcopy(raw), redirects)
    ctx = problem_context(data, data.problems["problem-b"])
    assert not ctx.poly_bounded("t") and ctx.poly_bounded("k")
    # ω takes its best upper bound as its value (decided 18 November 2026): published, claimed,
    # or anywhere between the two when keeping results
    assert ctx.constants == {"omega": (2.5, 2.5)}
    assert problem_context(data, data.problems["problem-b"], "claimed").constants == {"omega": (2.5, 2.5)}
    assert problem_context(data, data.problems["problem-b"], "published").constants == {}  # only a claim
    assert problem_context(data, data.problems["problem-a"]).relation("k", "n") == 1


# --- closed classic papers: attested by independent web sources (CLAUDE.md rule 2) ----------------

CLOSED = {
    "id": "closed-1970",
    "title": "A fictional closed paper",
    "authors": ["C. Closed"],
    "versions": {"journal": {"kind": "journal", "venue": "Fixture Journal", "year": 1970, "open_access": False}},
}


def with_source(fixture_raw, src, paper=CLOSED):
    raw, redirects = fixture_raw
    raw = copy.deepcopy(raw)
    raw["papers"][paper["id"]] = copy.deepcopy(paper)
    raw["algorithms"]["problem-a--k--author-example-2000"]["source"] = src
    _, issues = validate_raw(raw, redirects)
    return [str(i) for i in issues]


URLS = ["https://one.example/a", "https://two.example/b", "https://www.three.example/c"]


def test_closed_paper_with_three_attestations_passes(fixture_raw):
    assert with_source(fixture_raw, {"paper": "closed-1970", "attested_by": URLS}) == []


@pytest.mark.parametrize(
    "urls",
    [URLS[:2], [URLS[0], URLS[0].replace("/a", "/z"), URLS[1]], [URLS[0], "https://www.one.example/q", URLS[1]]],
    ids=["two sources", "same page twice", "same host"],
)
def test_closed_paper_needs_three_independent_sources(fixture_raw, urls):
    issues = with_source(fixture_raw, {"paper": "closed-1970", "attested_by": urls})
    assert any("at least 3 independent web sources" in i for i in issues), issues


def test_attestations_do_not_replace_an_open_version(fixture_raw):
    issues = with_source(fixture_raw, {"paper": "author-example-2000", "attested_by": URLS})
    assert any("no statement for an open-access version" in i for i in issues), issues


def test_paper_source_needs_statements_or_attestations(fixture_raw):
    issues = with_source(fixture_raw, {"paper": "closed-1970"})
    assert any("needs statements, attested_by or confirmed_by" in i for i in issues), issues


def test_statement_in_a_closed_version_passes(fixture_raw):
    # 21 November 2026: a closed version we could read counts, also when an open one exists
    assert with_source(fixture_raw, {"paper": "closed-1970", "statements": {"journal": {"statement": "Theorem 2"}}}) == []
    assert with_source(fixture_raw, {"paper": "author-example-2000", "statements": {"conference": {"statement": "Theorem 2"}}}) == []


def test_serge_can_confirm_a_closed_source_result(fixture_raw):
    src = {"paper": "closed-1970", "confirmed_by": {"by": "Serge Gaspers", "date": "2026-11-21"}}
    assert with_source(fixture_raw, src) == []
    bad = {"paper": "closed-1970", "confirmed_by": {"by": "Someone Else", "date": "2026-11-21"}}
    assert with_source(fixture_raw, bad) != []


def test_shared_parameter_may_say_which_graph(fixture_raw):
    raw, redirects = fixture_raw
    raw = copy.deepcopy(raw)
    raw["problems"]["problem-a"]["parameters"]["w"] = {"shared": "example-width", "of": "the primal graph"}
    _, issues = validate_raw(raw, redirects)
    assert [str(i) for i in issues] == []


def test_ranked_implementation_must_solve_the_problem(fixture_raw):
    def drop_problem_a(impl: dict) -> None:
        impl["solves"] = [s for s in impl["solves"] if s["problem"] != "problem-a"]

    issues = issues_after(fixture_raw, IMPL, drop_problem_a)
    assert any("does not solve 'problem-a'" in i for i in issues), issues


def test_statement_checked_needs_a_proof():
    from pear.schema import Formal

    Formal(status="proved", prover="lean", link="x", statement_checked="checked")
    with pytest.raises(ValueError):
        Formal(status="statement", prover="lean", link="x", statement_checked="checked")


def test_formal_model_needs_a_formal_status():
    from pear.schema import Formal

    Formal(status="proved", prover="lean", link="x", model="non-uniform straight-line programs")
    with pytest.raises(ValueError):
        Formal(status="informal", model="non-uniform straight-line programs")


def test_uses_must_resolve_and_be_acyclic():
    from pear.validate import validate_raw
    from test_derive import alg, paper, problem

    raw = {
        "problems": {"a": problem("a")},
        "papers": {"p": paper("p", 2020)},
        "algorithms": {
            "x": alg("x", "a", r"O^*(1.1^{k})", paper="p") | {"uses": ["y"]},
            "y": alg("y", "a", r"O^*(1.2^{k})", paper="p") | {"uses": ["x"]},
            "z": alg("z", "a", r"O^*(1.3^{k})", paper="p") | {"uses": ["missing"]},
        },
    }
    _, issues = validate_raw(raw)
    text = " ".join(str(i) for i in issues)
    assert "cycle" in text and "missing" in text


@pytest.mark.parametrize(("weights", "domain"), [
    (None, r"\mathbb{Z}_{\ge 1}"),
    ("nonnegative-integers", r"\mathbb{Z}_{\ge 0}"),
    ("integers", r"\mathbb{Z}"),
])
def test_declared_weights_match_the_input(weights, domain):
    from pear.schema import Version

    v = Version(kind="optimisation", input=rf"A graph and weights $w \colon V \to {domain}$.", goal="Optimise.",
                weights=weights)
    assert v.weights == weights
