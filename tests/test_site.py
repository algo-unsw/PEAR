"""Site data (src/pear/site.py): what the pages are built from."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from pear.bounds import parse_expr
from pear.derive import derive
from pear.site import build, history, main_parameters, merged_entries, merged_lines, paper_version_label, parameter_info, review_tags, single_base, strongest, uses_symbol
from pear.validate import validate_dir

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).parent / "fixtures" / "valid"


@pytest.fixture(scope="module")
def real(tmp_path_factory):
    data, issues = validate_dir(ROOT / "data")
    assert issues == []
    out = tmp_path_factory.mktemp("site")
    return data, build(data, derive(data), out), out


@pytest.mark.parametrize(
    ("expr", "base"),
    [("1.2738^{k}", 1.2738), ("2^{n/4}", 2 ** 0.25), ("2^{tw}", 2.0), ("1.5^{2 n}", 2.25),
     ("(2 + (1 + \\sqrt{5})/2)^{k}", 2 + (1 + 5 ** 0.5) / 2)],
)
def test_single_base(expr, base):
    assert single_base(parse_expr(expr, {"k", "n", "tw"})) == pytest.approx(base)


@pytest.mark.parametrize("expr", ["1.2^{n - k}", "k^{k}", "2^{n^{2}}", "n^{3}", "2^{\\sqrt{n}}"])
def test_single_base_only_for_simple_exponentials(expr):
    assert single_base(parse_expr(expr, {"k", "n"})) is None


def _row(rid, year, params=("k",), flags=(), quantum=False, deterministic=True, poly=True):
    return {"id": rid, "year": year, "parameters": list(params), "flags": list(flags), "shown": rid,
            "refs": [], "origin": "direct",
            "properties": {"quantum": quantum, "deterministic": deterministic, "polynomial_space": poly}}


def test_history_keeps_only_improvements_in_year_order():
    rows = [_row("a", 2006), _row("b", 2023), _row("c", 2010), _row("d", 2025), _row("u", 2001, flags=["unverified"])]
    bases = {"a": 1.2738, "b": 1.25284, "c": 1.28, "d": 1.25281, "u": 1.2}
    steps = history(rows, bases)["k"]
    assert [s["row"] for s in steps] == ["a", "b", "d"]


def test_randomized_results_are_records_only_if_faster_than_every_earlier_result():
    # decided 18 November 2026: a deterministic algorithm is also a randomized one, so a
    # randomized result is a record only if it beats the fastest deterministic one (and every
    # earlier randomized one); deterministic results are records against deterministic ones
    rows = [_row("d1", 2000), _row("r1", 2005, deterministic=False), _row("d2", 2010),
            _row("r2", 2012, deterministic=False), _row("r3", 2015, deterministic=False), _row("d3", 2020)]
    bases = {"d1": 2.0, "r1": 1.5, "d2": 1.8, "r2": 1.6, "r3": 1.4, "d3": 1.4}
    steps = history(rows, bases)["k"]
    assert [(s["row"], s["deterministic"]) for s in steps] == [
        ("d1", True), ("r1", False), ("d2", True), ("r3", False), ("d3", True)]
    # a randomized result that only matches a deterministic one of the same year is no record
    rows = [_row("d", 2010), _row("r", 2010, deterministic=False)]
    assert [s["row"] for s in history(rows, {"d": 1.5, "r": 1.5})["k"]] == ["d"]


def test_exponential_space_results_are_records_only_if_faster_than_polynomial_space_ones():
    # decided 18 November 2026: polynomial space beats exponential space, as deterministic beats
    # randomized; a result is a record if it beats every earlier result at least as strong
    rows = [_row("p1", 2000), _row("e1", 2005, poly=False), _row("p2", 2010),
            _row("e2", 2012, poly=False), _row("r1", 2014, deterministic=False),
            _row("re", 2016, deterministic=False, poly=False)]
    bases = {"p1": 2.0, "e1": 1.5, "p2": 1.8, "e2": 1.6, "r1": 1.7, "re": 1.45}
    steps = history(rows, bases)["k"]
    assert [s["row"] for s in steps] == ["p1", "e1", "p2", "r1", "re"]
    assert [(s["deterministic"], s["polynomial_space"]) for s in steps][-1] == (False, False)


def test_history_skips_quantum_and_multi_parameter_bounds():
    rows = [_row("q", 2020, quantum=True), _row("m", 2021, params=("k", "n"))]
    assert history(rows, {"q": 1.1, "m": 1.1}) == {}


def test_paper_version_labels(real):
    data, _, _ = real
    hn = data.papers["harris-narayanaswamy-2022"]
    assert paper_version_label(hn, "arxiv-v4") == "arXiv v4"
    assert paper_version_label(hn, "stacs") == "STACS 2024"
    assert paper_version_label(data.papers["cygan-fomin-kowalik-2016"], "book-pdf") == "book"


def test_parameter_headings(real):
    data, _, _ = real
    short = {p["symbol"]: p["short"] for p in parameter_info(data, data.problems["vertex-cover"])}
    assert short == {"k": "solution size", "n": "number of vertices", "m": "number of edges",
                     "N": "input size", "tw": "treewidth", "k_w": "solution weight"}


def test_vertex_cover_page(real):
    _, site, _ = real
    page = site["pages"]["vertex-cover"]
    node = page["nodes"]["decision+optimisation+search"]
    headings = [g["heading"] for g in node["overview"]]
    # main parameters first (26 December 2026): n, then k
    assert headings[:2] == ["By $n$, number of vertices", "By $k$, solution size"]
    assert headings[-1] == r"By $\mathit{tw}$, treewidth"
    # parameters the definition leaves undefined are stated below it (1 December 2026)
    versions = {v["id"]: v for v in page["versions"]}
    below = {vid: [q["tex"] for q in versions[vid]["undefined_parameters"]] for vid in ("decision", "optimisation")}
    assert below["decision"] == ["n", "m", r"\mathit{tw}"]
    assert below["optimisation"] == ["k", "n", "m", r"\mathit{tw}"]
    assert versions["decision"]["undefined_parameters"][0]["meaning"] == "the number of vertices"
    # Overview: no unverified result; Details: every kept result
    shown = [e["cite"][0]["id"] for g in node["overview"] for e in g["entries"] if _visible(e, "default")]
    assert not any("robson" in s or "kundu" in s for s in shown)
    assert any("kundu" in r["id"] for r in node["rows"])
    # every cited paper has a reference, numbered from 1 without gaps
    assert [r["n"] for r in page["references"]] == list(range(1, len(page["references"]) + 1))
    cited = {n for r in node["rows"] for n in r["refs"]}
    assert cited <= {r["n"] for r in page["references"]}
    # derived bounds carry their chain, from the source algorithm to this problem
    derived = next(r for r in node["rows"] if r["origin"] == "derived" and "xiao" in r["id"])
    kinds = [i["kind"] for i in derived["chain_items"]]
    assert kinds == ["start", "reduction", "end"]
    assert derived["chain_items"][0]["problem"] == "Independent Set"
    assert page["implementations"]["items"][0]["id"] == "wegotyoucovered"


def test_projection_names_only_the_constraint_used(tmp_path):
    from test_derive import alg, dataset, problem

    data = dataset(
        problem("a", params=("k", "tw"), constraints=[r"k \le n", r"tw \le n", r"m \le n^{2}"]),
        alg("a-tw", "a", r"O^*(2^{tw})", params=("tw",)),
    )
    site = build(data, derive(data), tmp_path)
    rows = site["pages"]["a"]["nodes"]["decision"]["rows"]
    proj = [i for r in rows for i in r["chain_items"] if i["kind"] == "projection"]
    assert proj and proj[0]["constraints"] == ["tw \\le n"]


def test_technique_steps_say_how_the_input_was_used(tmp_path):
    from test_derive import alg, dataset, paper, problem, technique

    data = dataset(
        problem("a", params=("k",)), problem("b", params=("k",)), paper("p-mls", 2015), technique(problems=("a", "b")),
        alg("a-sub", "a", r"O^*(2^{k / \log k})"),
        alg("b-lv", "b", r"O^*(4^{k})", randomized={"error": "las-vegas"}),
    )
    site = build(data, derive(data), tmp_path)
    steps = {r["id"]: r["chain_items"][1] for p in ("a", "b") for r in site["pages"][p]["nodes"]["decision"]["rows"]
             if "technique:" in r["id"]}
    sub = steps["a-sub|technique:mls:deterministic"]
    assert sub["kind"] == "technique" and sub["statement"] == "Theorem 2"
    assert "input runs in time $(1 + \\delta)^{k} N^{O(1)}$ for every $\\delta > 0$" in sub["text"]
    lv = steps["b-lv|technique:mls:randomized"]
    assert "here $c = 4$" in lv["text"] and "Las Vegas algorithm, stopped at twice its expected running time" in lv["text"]
    assert "b-lv|technique:mls:deterministic" not in steps
    # stopped at twice its expected time, the Las Vegas input has one-sided error, and so has
    # the result (Remark 1)
    rows = {r["id"]: r for p in ("a", "b") for r in site["pages"][p]["nodes"]["decision"]["rows"]}
    assert "randomized (one-sided error)" in rows["b-lv|technique:mls:randomized"]["props"]["words"]
    assert "randomized (Las Vegas)" in rows["b-lv"]["props"]["words"]
    assert sub["because"] == "Fixture. Fixture."


def test_entries_written_as_json(real):
    _, _, out = real
    vc = json.loads((out / "entries" / "problems" / "vertex-cover.json").read_text())
    assert vc["id"] == "vertex-cover" and "results" in vc
    assert (out / "entries" / "papers" / "karp-1972.json").exists()


def test_index_lists_all_pilot_problems(real):
    _, site, _ = real
    names = {e["name"] for e in site["index"]}
    pilot = {"Vertex Cover", "Independent Set", "Clique", "Set Cover", "Hitting Set", "SAT", "#3-SAT",
             "3-Coloring", "Hamiltonian Cycle", "Dominating Set", "Connected Dominating Set", "Subset Sum"}
    assert pilot <= names  # in prominence order now (21 November 2026)
    assert all(e["id"] for e in site["index"])


def test_fixture_data_builds(tmp_path):
    data, issues = validate_dir(FIXTURES)
    assert issues == []
    site = build(data, derive(data), tmp_path)
    assert set(site["pages"]) == set(data.problems)


def test_beaten_direct_result_only_in_history(real):
    # rulebook version 3: Chen–Kanj–Xia 2006 is beaten in every filter by Harris–Narayanaswamy
    _, site, _ = real
    node = site["pages"]["vertex-cover"]["nodes"]["decision+optimisation+search"]
    assert not any("chen-kanj-xia" in r["id"] for r in node["rows"])
    # preprints count in the history only with the switch on (decided 18 November 2026)
    assert [s["year"] for s in node["history"]["k"]["steps"]] == [1999, 2005, 2006, 2023]
    assert [s["year"] for s in node["history_all"]["k"]["steps"]] == [1999, 2005, 2006, 2023, 2025]


def test_unverified_results_can_be_switched_into_the_overview(real):
    # decided 12 November 2026: unverified results are off by default, each can be included
    _, site, _ = real
    groups = site["pages"]["3-coloring"]["nodes"]["decision+search"]["overview"]
    entries = [e for g in groups for e in g["entries"]]
    optional = {e["cite"][0]["id"] for e in entries if e.get("optional")}
    kundu = "3-coloring--n--kundu-panolan-saurabh-xue-zehavi-2026"
    assert kundu in optional
    beigel = next(e for e in entries if "3-coloring--n--beigel-eppstein-2000" in e["members"])
    assert kundu in beigel["beaten_by"]


def test_lean_proved_checked_results_count_as_verified(real):
    # decided 12 November 2026: a Lean-proved result whose statement was checked against our
    # definition counts as verified even though its paper is marked unverified
    _, site, _ = real
    groups = site["pages"]["sharp-3-sat"]["nodes"]["counting"]["overview"]
    entries = [e for g in groups for e in g["entries"]]
    shown = {e["cite"][0]["id"] for e in entries if not e.get("optional")}
    assert {"sharp-3-sat--n--anthropic-2026", "sharp-3-sat--m--anthropic-2026"} <= shown
    assert not any(e.get("optional") for e in entries)


def test_flawed_result_is_listed_but_not_used(real):
    # Fomin–Gaspers–Saurabh 2006, Theorem 2: marked flawed by Serge (11 November 2026)
    _, site, _ = real
    node = site["pages"]["independent-set"]["nodes"]["weighted"]
    assert not any("fomin-gaspers-saurabh" in r["id"] for r in node["rows"])
    flagged = {f["id"]: f for f in node["flagged"]}
    assert flagged["independent-set--n--fomin-gaspers-saurabh-2006"]["status"] == "unrepaired"


def test_results_list_what_they_use(real):
    # decided 13 November 2026: `uses`, shown in the Source column
    _, site, _ = real
    node = site["pages"]["vertex-cover"]["nodes"]["decision+optimisation+search"]
    row = next(r for r in node["rows"] if r["id"] == "vertex-cover--k--kundu-panolan-saurabh-xue-zehavi-2026")
    assert [u["id"] for u in row["uses"]] == ["sharp-3-sat--n--anthropic-2026"]
    assert row["uses"][0]["problem"] == "#3-SAT" and not row["uses"][0]["same"]


def test_references_name_the_journal_version_and_the_cited_statement(real):
    # decided 17 November 2026: a reference names the journal version, else the conference
    # version, else a technical report or preprint; the cited statement is shown with the
    # version it is in, and the other versions follow.
    _, site, _ = real
    refs = {r["id"]: r for r in site["pages"]["feedback-vertex-set"]["references"]}
    kp = refs["kociumaka-pilipczuk-2014"]
    assert kp["primary"] == "Information Processing Letters 114(10), pp. 556–560, 2014"
    # Theorem 1 (3.592^k, unverified) is cited too: a record in the history with the switch on
    assert kp["cited"] == ["Theorem 2 of arXiv v1", "Theorem 1 of arXiv v1"]
    assert kp["others"] == ["arXiv:1306.3566v1, 2013"]
    assert kp["links"][0]["url"] == "https://doi.org/10.1016/j.ipl.2014.05.001"
    # journal over conference; a retitled journal version brings its own title
    refs = {r["id"]: r for r in site["pages"]["vertex-cover"]["references"]}
    ckx = refs["chen-kanj-xia-2006"]
    assert ckx["primary"].startswith("Theoretical Computer Science 411")
    assert ckx["title"] == "Improved upper bounds for vertex cover"
    # other versions show their own title (and authors) where they differ from the named one's
    assert ckx["others"][0].startswith("Improved Parameterized Upper Bounds for Vertex Cover. Mathematical Foundations")
    # conference over preprint
    hn = refs["harris-narayanaswamy-2022"]
    assert "STACS 2024" in hn["primary"]
    assert any(c.endswith("arXiv v7") or "arXiv v" in c for c in hn["cited"])


def test_primary_version_order():
    from pear.schema import Paper
    from pear.site import primary_version

    def paper(**kinds):
        return Paper.model_validate({"id": "p", "title": "T", "authors": ["A"], "versions": {
            vid: {"kind": kind, "year": year, "open_access": False} for vid, (kind, year) in kinds.items()}})

    assert primary_version(paper(a=("preprint", 2020), b=("conference", 2021), c=("journal", 2023))) == "c"
    assert primary_version(paper(a=("preprint", 2020), b=("technical-report", 2019))) == "b"
    assert primary_version(paper(a=("preprint", 2020), b=("workshop", 2019), c=("conference", 2018))) == "c"
    assert primary_version(paper(a=("preprint", 2020), b=("preprint", 2022))) == "b"


def test_merged_journal_version_brings_its_authors(real):
    # decided 18 November 2026: Fomin, Gaspers and Saurabh (ISAAC 2006) was merged with
    # another paper into Fomin, Gaspers, Saurabh and Stepanov (Algorithmica 2009), which
    # counts as its journal version; the reference names that version, with its authors.
    _, site, _ = real
    refs = {r["id"]: r for r in site["pages"]["independent-set"]["references"]}
    fgs = refs["fomin-gaspers-saurabh-2006"]
    assert fgs["authors"] == "Fedor V. Fomin, Serge Gaspers, Saket Saurabh and Alexey A. Stepanov"
    assert fgs["title"] == "On Two Techniques of Combining Branching and Treewidth"
    assert fgs["primary"] == "Algorithmica 54(2), pp. 181–207, 2009"
    assert fgs["cited"] == ["Theorem 2 of ISAAC 2006"]


def test_corrected_deterministic_fvs_uses_kociumaka_pilipczuk(real):
    # decided 18 November 2026: Theorem 2 of Fomin et al. with the journal bound (2 + phi)^k
    # 21 November 2026: beaten by Gaspers–Lee's deterministic O(1.7117^n) (ICALP 2017), so it is
    # in the bound history, no longer in Details
    data, _, _ = real
    alg = data.entries["algorithms"]["feedback-vertex-set--n--fomin-gaspers-lokshtanov-saurabh-2015-deterministic"]
    assert alg.bound.as_stated == "1.7237^{n} n^{O(1)}"
    assert list(alg.uses) == ["feedback-vertex-set--k--kociumaka-pilipczuk-2014"]
    d = derive(data)
    beaten = {r.id: ids for r, ids in d.superseded.get(("feedback-vertex-set", "decision+optimisation+search"), [])}
    assert "feedback-vertex-set--n--gaspers-lee-2017" in beaten[alg.id]


def test_preliminary_version_by_fewer_authors(real):
    # decided 18 November 2026: STACS 2012 (Narayanaswamy, Raman, Ramanujan, Saurabh) is the
    # conference version of Lokshtanov et al. (TALG 2014), as its authors say
    _, site, _ = real
    refs = {r["id"]: r for r in site["pages"]["odd-cycle-transversal"]["references"]}
    lp = refs["lokshtanov-narayanaswamy-raman-ramanujan-saurabh-2012"]
    assert lp["primary"].startswith("ACM Transactions on Algorithms 11(2)")
    assert lp["authors"].startswith("Daniel Lokshtanov, ")
    assert ("N. S. Narayanaswamy, Venkatesh Raman, M. S. Ramanujan and Saket Saurabh. "
            "LP can be a cure for Parameterized Problems. 29th International Symposium") in lp["others"][1]


def test_preprints_are_optional_in_the_overview_and_on_the_front_page(real):
    # decided 18 November 2026: results from preprints (no peer-reviewed version) are left out of
    # the Overview by default, like unverified ones; one browser-stored switch includes them all,
    # in the Overview and on the front page
    _, site, _ = real
    node = site["pages"]["vertex-cover"]["nodes"]["decision+optimisation+search"]
    assert node["has_optional"]
    entries = [e for g in node["overview"] for e in g["entries"]]
    clinch = next(e for e in entries if e["cite"][0]["id"] == "vertex-cover--k--clinch-gaspers-he-2025")
    assert clinch.get("optional") and "preprint" in clinch["cite"][0]["flags"]
    shown = [e["cite"][0]["id"] for e in entries if not e.get("optional")]
    assert "vertex-cover--k--harris-narayanaswamy-2022" in shown
    # Details keeps every result; the history counts preprints only with the switch on
    assert any(r["id"] == "vertex-cover--k--clinch-gaspers-he-2025" for r in node["rows"])
    # preprints count in the history only with the switch on (decided 18 November 2026)
    assert [s["year"] for s in node["history"]["k"]["steps"]] == [1999, 2005, 2006, 2023]
    assert [s["year"] for s in node["history_all"]["k"]["steps"]] == [1999, 2005, 2006, 2023, 2025]
    front = {e["id"]: e for e in site["index"] if e["id"]}
    vc = front["vertex-cover"]["bounds"]
    assert any(b["optional"] and b["id"] == "vertex-cover--k--clinch-gaspers-he-2025" for b in vc)
    assert any(not b["optional"] and b["id"] == "vertex-cover--k--harris-narayanaswamy-2022" for b in vc)
    # every problem on the front page lists its bounds, not only the pilot problems
    assert front["feedback-vertex-set"]["bounds"]


def test_reference_names_every_conference_paper_a_paper_is_based_on(real):
    # decided 18 November 2026: ESA 2009 and MFCS 2010 are conference versions of van Rooij et al.
    # (arXiv 2018); with no journal version, the reference names both, earliest first, and the
    # paper is no longer a preprint, so its result is in the default Overview
    _, site, _ = real
    page = site["pages"]["dominating-set"]
    ref = {r["id"]: r for r in page["references"]}["van-rooij-et-al-2018"]
    assert ref["authors"] == "Johan M. M. van Rooij, Hans L. Bodlaender and Peter Rossmanith"
    assert ref["primary"].startswith("Algorithms (ESA 2009), LNCS 5757, pp. 566–577; and Hans L. Bodlaender, ")
    assert ref["others"][0].endswith("Fast Dynamic Programming on Graph Decompositions. arXiv:1806.01667, 2018")
    node = page["nodes"]["decision+optimisation+search"]
    shown = [e["cite"][0]["id"] for g in node["overview"] for e in g["entries"] if not e.get("optional")]
    assert "dominating-set--tw--van-rooij-et-al-2018" in shown


def test_vertex_cover_by_m_uses_n_at_most_m(real):
    # decided 18 November 2026: preprocessing (degree 0 and 1) gives n <= m without loss of
    # generality, so an algorithm in n is one in m and the trivial 2^m is no record. Since
    # 25 November 2026 Max 2-CSP's 2^{9m/50 + o(m)} (Gaspers–Sorkin, through Weighted
    # Independent Set) was one: better than 1.1996^n when m < (50/9) log2(1.1996) n ≈ 1.46 n.
    # Since 23 December 2026 Beigel's 2^{0.114 m} (SODA 1999) beats it.
    _, site, _ = real
    for pid in ("vertex-cover", "independent-set"):
        node = site["pages"][pid]["nodes"]["decision+optimisation+search"]
        (by_m,) = [g for g in node["overview"] if g["parameters"] == ["m"] and not g["only_optional"]]
        shown = [c["shown"] for e in by_m["entries"] for c in e["cite"]]
        assert "O^*(2^{0.114 m})" in shown and "O^*(2^{m})" not in shown


# --- one statement per bound (20 November 2026) ---------------------------------------------------


def _visible(e, mode):
    """Mirrors site.js: the steps of the slider (2 January 2027), "default" for peer-reviewed
    only (also the no-JavaScript view), "no_ai" for everything but AI drafts, and "all" (the
    JavaScript default); and "each", every unverified result included one by one at step one."""
    if mode == "all":
        return bool(e.get("in_all"))
    if mode == "no_ai":
        return bool(e.get("in_no_ai"))
    if mode == "each":
        return not e.get("only_all") and not e.get("beaten_by")
    return not e.get("optional") and not e.get("only_all")


@pytest.mark.parametrize("mode", ["default", "no_ai", "all", "each"])
def test_no_bound_is_stated_twice(real, mode):
    _, site, _ = real
    for entry in site["index"]:
        shown = [b["shown"] for b in entry["bounds"] if _visible(b, mode)]
        assert len(shown) == len(set(shown)), (entry["name"], shown)
    for pid, page in site["pages"].items():
        for node, data in page["nodes"].items():
            shown = [x for g in data["overview"] for e in g["entries"] if _visible(e, mode)
                     for x in {ln["row"]["shown"] for ln in e["lines"]}]
            assert len(shown) == len(set(shown)), (pid, node, shown)


def test_max_cut_brute_force_and_composite_parameter(real):
    _, site, _ = real
    node = site["pages"]["max-cut"]["nodes"]["decision+optimisation+search"]
    by_n = [r for r in node["rows"] if r["parameters"] == ["n"]]
    # nothing slower than brute force, and brute force instead of equal derived bounds;
    # 1.994^n (Ameli, Mohrin and Nederlof, a preprint) is the polynomial-space row
    assert {r["shown"] for r in by_n} == {r"O^*(2^{\omega n/3})", r"O^*(2^{n})", r"O^*(1.994^{n})"}
    assert next(r for r in by_n if r["shown"] == r"O^*(2^{n})")["algorithm"] == "max-cut--n--folklore"
    # 1.977^{m-k} (Edge Bipartization) is listed by m - k, not by k and m
    pw = next(r for r in node["rows"] if r["shown"] == r"O^*(1.977^{m - k})")
    assert pw["parameters"] == ["m - k"] and pw["param_tex"] == "m - k"
    group = next(g for g in node["overview"] if g["parameters"] == ["m - k"])
    assert group["heading"] == "By $m - k$" and group["symbols_tex"] == ["m - k"]


def _r(rid, det=True, poly=True, shown="X", sentence="s", refs=(1,)):
    return {"id": rid, "shown": shown, "origin": "direct", "flags": [], "from_problem": None, "proved_for": "decision",
            "refs": list(refs), "props": {"sentence": sentence},
            "properties": {"deterministic": det, "polynomial_space": poly, "constructive": True}}


def test_same_bound_results_share_a_line():
    a, b, c = _r("a", refs=(3,)), _r("b", refs=(1,)), _r("c", det=False, sentence="t", refs=(2,))
    lines = merged_lines([a, b, c])
    assert [ln["refs"] for ln in lines] == [[1, 3], [2]]
    assert [r["id"] for r in strongest([a, c])] == ["a"]  # the randomized twin is dropped
    e1 = {"cite": [a], "members": ["a"], "beaten_by": ["u", "v"], "year": 2000, "in_all": True}
    e2 = {"cite": [c], "members": ["c"], "beaten_by": ["u"], "year": 1990, "in_all": True}
    (m,) = merged_entries([e1, e2])
    assert m["members"] == ["a", "c"] and m["beaten_by"] == ["u"] and m["year"] == 1990


def test_details_show_one_entry_per_bound():
    from pear.site import grouped_rows

    def row(rid, origin, papers, shown="O^*(2^{n})", det=True, poly=False):
        props = {"deterministic": det, "polynomial_space": poly, "constructive": True, "lean_verified": False, "algebraic": False,
                 "galactic": False}
        return {"id": rid, "origin": origin, "papers": papers, "parameters": ["n"], "shown": shown, "properties": props}

    rows = [row("d", "direct", ["p"]), row("x", "derived", ["p"]), row("y", "derived", ["q"]),
            row("z", "derived", ["p"], poly=True), row("v", "derived", ["p"], det=False),
            row("w", "direct", ["r"], shown="O^*(3^{n})")]
    out = grouped_rows(rows)
    # x and v repeat d (same paper, nothing stronger) and go; y (another paper) and z
    # (polynomial space) stay
    assert [r["id"] for r in out] == ["d", "y", "z", "w"]
    assert [r["group_first"] for r in out] == [True, False, False, True]


def test_bounded_degree_versions_use_the_degree_menu(real):
    # 21 November 2026: bounded-degree versions get no tab of their own; the "Maximum degree"
    # menu picks them next to the tab of their general version
    _, site, _ = real
    page = site["pages"]["vertex-cover"]
    tabs = [v["id"] for v in page["versions"] if not v["degree"]]
    assert tabs == ["decision", "optimisation", "search", "weighted"]
    assert page["degrees"] == [3, 4, 5, 6]
    v3 = next(v for v in page["versions"] if v["id"] == "optimisation-max-degree-3")
    assert (v3["base"], v3["degree"], v3["tab_label"]) == ("optimisation", 3, "Optimisation")
    node = page["nodes"][v3["node"]]
    assert node["note"].startswith("On graphs of maximum degree at most $3$, the decision, optimisation and search")


def test_special_case_step_shows_its_parameter_map(tmp_path):
    from test_derive import alg, dataset, weighted_problem

    data = dataset(
        weighted_problem({"k_w": "k"}),
        alg("a-alg", "a", r"O^*(2^{k_w})", params=("k_w",), version="weighted"),
    )
    site = build(data, derive(data), tmp_path)
    (row,) = site["pages"]["a"]["nodes"]["optimisation"]["rows"]
    step = row["chain_items"][1]
    assert step["kind"] == "special-case" and step["map"] == "k_{w} \\mapsto k"


def test_uses_symbol():
    assert uses_symbol("O^*(N + m^{k})", "N") and uses_symbol("O^*(N + m^{k})", "k")
    assert not uses_symbol(r"O^*(2^{\mathit{tw}} \log n)", "g")
    assert not uses_symbol(r"O^*(2^{\mathit{tw}})", "t") and uses_symbol(r"O^*(2^{\mathit{tw}})", r"\mathit{tw}")
    assert not uses_symbol("O^*(2^{k_{w}})", "k")
    assert uses_symbol(r"x_1, \dots, x_n", "n")


def test_set_cover_defines_n_m_and_input_size(real):
    _, site, _ = real
    (decision,) = [v for v in site["pages"]["set-cover"]["versions"] if v["id"] == "decision"]
    assert [q["tex"] for q in decision["undefined_parameters"]] == ["n", "m", "N"]


def test_omega_at_its_claimed_value_with_preprints_included(real):
    # Serge, 8 December 2026: with preprints included, ω is replaced by its best claimed value
    _, site, _ = real
    node = site["pages"]["max-cut"]["nodes"]["decision+optimisation+search"]
    rows = {r["shown"]: r for r in node["rows"]}
    row = rows["O^*(2^{\\omega n/3})"]
    assert row["shown_all"] == "O^*(2^{0.75 n})"
    assert row["hover_all"] == "O^*(1.6818^{n})"
    assert all("shown_all" not in r for r in node["rows"] if "\\omega" not in r["shown"])


def test_omega_at_its_claimed_value_in_chains_witnesses_and_certificates(real):
    # review of PR 55: every place a result's bound is shown switches with the reader's switch
    _, site, _ = real
    pages = site["pages"]
    rows = [r for p in pages.values() for n in p["nodes"].values() for r in n["rows"]]
    chain = [i for r in rows for i in r["chain_items"] if "\\omega" in i.get("shown", "")]
    assert chain and all(i["shown_all"] and "\\omega" not in i["shown_all"] for i in chain)
    certs = [c for r in rows for c in r["certificates"] if "\\omega" in c["by_shown"]]
    assert certs and all(c["by_shown_all"] and "\\omega" not in c["by_shown_all"] for c in certs)
    wits = [w for p in pages.values() for n in p["nodes"].values() for w in n["witnesses"] if "\\omega" in w["a"]]
    assert wits and all(w["a_all"] and "\\omega" not in w["a_all"] for w in wits)


def test_no_result_is_beaten_by_one_shown_the_same(real):
    # Serge, 29 December 2026: on Independent Set by n and by n - k, one of several equal
    # subexponential bounds had a "Why beaten", for a polynomial factor that O* hides
    _, site, _ = real
    for pid, page in site["pages"].items():
        for node in page["nodes"].values():
            for r in node["rows"]:
                assert all(c["by_shown"] != r["shown"] for c in r["certificates"]), (pid, r["id"])
            # and results shown the same are all beaten or none is (64 groups differed)
            beaten: dict[tuple, bool] = {}
            for r in node["rows"]:
                key = (r["shown"], *r["parameters"])
                assert beaten.setdefault(key, bool(r["certificates"])) == bool(r["certificates"]), (pid, r["id"])


def test_galactic_results_are_marked_in_details_with_the_best_others_kept(real):
    # Serge, 22 December 2026: the "non-galactic" filter in Details
    _, site, _ = real
    rows = site["pages"]["sharp-3-sat"]["nodes"]["counting"]["rows"]
    galactic = {r["algorithm"]: r["properties"]["galactic"] for r in rows}
    assert galactic["sharp-3-sat--n--anthropic-2026"] and not galactic["sharp-3-sat--n--kutzkov-2026"]
    assert all(("galactic" in r["props"]["short"]) == r["properties"]["galactic"] for r in rows)


def test_omega_at_its_practical_value_with_non_galactic_ticked(real):
    # Serge, 22 December 2026: with "non-galactic" ticked, ω takes the value non-galactic
    # algorithms reach (Pan's algorithm, log_44 36133 < 2.7734), rounded up to four places
    _, site, _ = real
    node = site["pages"]["max-cut"]["nodes"]["decision+optimisation+search"]
    row = {r["shown"]: r for r in node["rows"]}["O^*(2^{\\omega n/3})"]
    assert row["shown_practical"] == "O^*(2^{0.9245 n})"
    assert not row["properties"]["galactic"]


# --- galactic bounds and review tags in the Overview (Serge, 26 December 2026) ---------------------


def test_galactic_bounds_are_followed_by_the_best_non_galactic_bound(real):
    _, site, _ = real
    groups = site["pages"]["3-sat"]["nodes"]["decision+search"]["overview"]
    by_n = next(g for g in groups if g["parameters"] == ["n"])["entries"]
    galactic = [i for i, e in enumerate(by_n) if e["cite"][0]["properties"]["galactic"]]
    nongal = [i for i, e in enumerate(by_n) if e.get("nongalactic")]
    assert galactic and nongal and min(nongal) == max(galactic) + 1  # on the line below
    # with the switch off, Hertli's PPSZ bound (FOCS 2011); with it on, the best non-galactic bound
    # of a preprint
    off = [e for e in by_n if e.get("nongalactic") and _visible(e, "default")]
    on = [e for e in by_n if e.get("nongalactic") and _visible(e, "all")]
    assert [e["cite"][0]["algorithm"] for e in off] == ["3-sat--n--hertli-2011"]
    assert [e["cite"][0]["algorithm"] for e in on] == ["3-sat--n--jiang-cai-2026"]
    assert [t["text"] for t in on[0]["cite"][0]["review_tags"]] == ["not peer-reviewed"]


@pytest.mark.parametrize("mode", ["default", "all"])
def test_non_galactic_lines_only_for_parameters_with_galactic_bounds(real, mode):
    # a galactic bound shown in the group or, for a single main parameter, one hidden because a
    # bound in another parameter implies it (Serge, 27 December 2026)
    dataset, site, _ = real
    for pid, page in site["pages"].items():
        for node, data in page["nodes"].items():
            for g in data["overview"]:
                shown = [e for e in g["entries"] if _visible(e, mode)]
                extra = [e for e in shown if e.get("nongalactic")]
                assert not any(r["properties"]["galactic"] for e in extra for r in e["cite"]), (pid, node)
                if extra:
                    hidden = [r for r in data["rows"] if r["parameters"] == g["parameters"]
                              and g["parameters"][0] in main_parameters(dataset.problems[pid]) and len(g["parameters"]) == 1
                              and not r["properties"]["quantum"]
                              and (mode == "all" or not {"preprint", "unverified"} & set(r["flags"]))]
                    assert any(r["properties"]["galactic"] for r in hidden + [
                        r for e in shown if not e.get("nongalactic") for r in e["cite"]]), (pid, node, g["heading"])
    front = {e["id"]: e for e in site["index"]}
    assert any(b["nongalactic"] for b in front["3-sat"]["bounds"])
    assert any(b["galactic"] for b in front["3-sat"]["bounds"])


def test_best_non_galactic_bound_by_a_main_parameter_shows_when_the_galactic_one_is_hidden(real):
    # Serge, 27 December 2026: Independent Set's galactic bound by n is implied by the one by
    # n - k, so it is not shown, but the best non-galactic bound by n is, on both pages
    _, site, _ = real
    groups = site["pages"]["independent-set"]["nodes"]["decision+optimisation+search"]["overview"]
    by_n = next(g for g in groups if g["parameters"] == ["n"])["entries"]
    shown = [e for e in by_n if _visible(e, "all")]
    assert [e["cite"][0]["algorithm"] for e in shown] == ["independent-set--n--robson-2001"]
    assert shown[0]["nongalactic"]
    assert not any(e.get("nongalactic") for e in by_n if _visible(e, "default"))
    front = next(e for e in site["index"] if e["id"] == "independent-set")["bounds"]
    assert [(b["shown"], b["nongalactic"]) for b in front if b["in_all"] and b["params"] == ["n"]] == [("O^*(2^{n/4})", True)]


def test_one_derivation_disclosure_per_overview_bound(real):
    # Serge, 27 December 2026: some bounds had two "Where this bound comes from" entries
    _, site, _ = real
    for pid, page in site["pages"].items():
        for node, data in page["nodes"].items():
            for e in (e for g in data["overview"] for e in g["entries"]):
                derived = [r for ln in e["lines"] for r in ln["rows"] if r["chain_items"]]
                assert bool(e["chains"]) == bool(derived), (pid, node)
                # nothing is lost: every chain is one of the derivations, with its start
                for r in derived:
                    assert any(r["chain_items"][0] in c["starts"] and r["chain_items"][1:] == c["steps"]
                               and r["props"]["sentence"] in c["sentences"] for c in e["chains"]), r["id"]
    # Clique Cover by n and by k and n: two papers on Chromatic Number, one derivation each
    overview = site["pages"]["clique-cover"]["nodes"]["decision+optimisation+search"]["overview"]
    for params, count in ((["n"], 2), (["k", "n"], 2)):
        entry = next(g for g in overview if g["parameters"] == params)["entries"][0]
        assert [len(c["starts"]) for c in entry["chains"]] == [count]


def test_headings_separate_the_parameters_from_their_names(real):
    _, site, _ = real
    overview = site["pages"]["clique-cover"]["nodes"]["decision+optimisation+search"]["overview"]
    g = next(g for g in overview if g["parameters"] == ["k", "n"])
    assert g["heading_params"] == "$k$ and $n$"
    assert g["heading"] == f"By {g['heading_params']}, {g['heading_names']}"


def test_one_tag_for_results_not_peer_reviewed(real):
    _, site, _ = real
    rows = {r["algorithm"]: r for r in site["pages"]["vertex-cover"]["nodes"]["decision+optimisation+search"]["rows"]}
    # a site-written composition marked unverified one by one; the Lean-checked result it uses counts as verified
    assert [t["text"] for t in rows["vertex-cover--n--anthropic-2026-theorem-1"]["review_tags"]] == ["not peer-reviewed"]
    assert "in no peer-reviewed paper" in rows["vertex-cover--n--anthropic-2026-theorem-1"]["review_tags"][0]["title"]
    assert [t["text"] for t in rows["vertex-cover--k--clinch-gaspers-he-2025"]["review_tags"]] == ["not peer-reviewed"]
    for page in site["pages"].values():
        for node in page["nodes"].values():
            for r in node["rows"]:
                texts = [t["text"] for t in r["review_tags"]]
                ai = "AI-draft" in texts
                assert ai == ("ai-unchecked" in r["flags"]), r["id"]
                assert len(texts) == (1 if {"preprint", "unverified", "ai-unchecked"} & set(r["flags"]) else 0), r["id"]
                assert ai or set(texts) <= {"not peer-reviewed"}, r["id"]
                assert all(t["title"] for t in r["review_tags"])


def test_the_ai_tag_keeps_the_reason_of_a_result_marked_unverified(real):
    data, _, _ = real
    alg = data.entries["algorithms"]["vertex-cover--n--anthropic-2026-theorem-1"]
    (tag,) = review_tags(data, alg, ["ai-unchecked", "preprint", "unverified"])
    assert tag["text"] == "AI-draft"
    assert "generated by AI" in tag["title"] and "in no peer-reviewed paper" in tag["title"]


def test_ai_generated_papers_not_fully_checked_are_tagged(real):
    # Serge, 2 January 2027: AI-generated, no or only partial human checks, no formalization
    _, site, _ = real
    tags = {}
    for page in site["pages"].values():
        for node in page["nodes"].values():
            for r in node["rows"]:
                tags[r["algorithm"]] = tags.get(r["algorithm"], set()) | {t["text"] for t in r["review_tags"]}
    ai = "AI-draft"
    assert ai in tags["chordal-vertex-deletion--k--koana-kumabe-2026"]  # no human check
    assert ai in tags["integer-linear-programming--n--letwin-reis-rothvoss-2026"]  # partial check
    assert ai not in tags["edge-coloring--m--zamir-2026"]  # checked in full
    assert ai not in tags["pseudoforest-deletion--k--gaspers-2026-pseudoforest"]  # formalized
    refs = {r["id"]: r["review_tag"] for p in site["pages"].values() for r in p["references"]}
    assert refs["koana-kumabe-2026-chordal"]["text"] == ai
    assert refs["zamir-2026-edge-coloring"]["text"] == "not peer-reviewed"
    # integer programming in 2^{O(n)}: another cited paper gives the bound too, so no AI tag in front
    front = {e["id"]: e["bounds"] for e in site["index"]}["integer-linear-programming"]
    for mode in ("no_ai", "all"):
        assert [t["text"] for b in front if _visible(b, mode) for t in b["review_tags"]] == ["not peer-reviewed"]


def test_slider_steps(real):
    # Serge, 2 January 2027: peer-reviewed, not peer-reviewed, AI-draft; each step adds results
    _, site, _ = real
    for pid, page in site["pages"].items():
        for data in page["nodes"].values():
            for g in data["overview"]:
                for e in g["entries"]:
                    flags = {f for r in e["cite"] for f in r["flags"]}
                    assert not (_visible(e, "no_ai") and "ai-unchecked" in flags), pid
                    assert not (_visible(e, "default") and flags & {"ai-unchecked", "preprint", "unverified"}), pid

    def by_n(pid, mode):
        node = next(iter(site["pages"][pid]["nodes"].values()))
        return {e["cite"][0]["shown"] for g in node["overview"] if g["parameters"] == ["n"]
                for e in g["entries"] if _visible(e, mode)}
    assert by_n("subset-sum", "default") == {"O^*(2^{n/2})"}
    assert by_n("subset-sum", "no_ai") == {"O^*(2^{(1/2 - 1/450000) n})"}
    assert by_n("subset-sum", "all") == {"O^*(2^{0.48238 n})"}


def test_front_page_legend_explains_every_tag_of_its_tables(real):
    _, site, _ = real
    bounds = [b for e in site["index"] for b in e["bounds"]]
    shown = {t["text"] for b in bounds for t in b["review_tags"]}
    shown |= {"randomized"} if any(not b["deterministic"] for b in bounds) else set()
    shown |= {"galactic"} if any(b["galactic"] for b in bounds) else set()
    assert shown <= {t["text"] for t in site["tag_legend"]}


def test_pages_leave_out_decisions_and_open_work(real):
    # Serge, 26 December 2026: no decisions of his, TODO(verify) notes or "not mapped" sentences
    # on the site; the data keeps them
    import re

    _, site, _ = real
    text = json.dumps(site, ensure_ascii=False)
    assert "TODO(verify)" not in text and " not mapped" not in text
    decisions = re.findall(r"[^\"]{0,40}\bSerge(?: Gaspers)?(?:'s)?,? (?:on )?\d{1,2} [A-Z][a-z]+ 20\d\d", text)
    decisions += re.findall(r"[^\"]{0,40}\b(?:by|at) Serge(?: Gaspers)?(?:'s|’s)?(?! Gaspers)(?: request)?\b(?! and)", text)
    assert decisions == []


def test_main_parameters_first_and_the_rest_folded(real):
    """Serge, 26 December 2026: "2-3 main parameters first (typically n and k), fold the rest":
    n, the problem's first listed parameter and m, single ones before combinations."""
    _, site, _ = real
    ds = site["pages"]["dominating-set"]["nodes"]["decision+optimisation+search"]
    assert [(g["parameters"], g["main"]) for g in ds["overview"]] == [
        (["n"], True), (["k", "n"], True), (["kd"], False), (["tw"], False)]
    assert ds["folded_label"] == "$\\mathit{kd}$, $\\mathit{tw}$"
    sat = site["pages"]["sat"]["nodes"]["decision+search"]["overview"]
    main = [g["parameters"] for g in sat if g["main"]]
    assert main == [["L"], ["m"], ["m", "n"]]
    assert sat[: len(main)] == [g for g in sat if g["main"]]  # the folded groups come after
    assert not any(g["main"] for g in sat if g["parameters"][0].startswith(("sb_", "db_", "tw_")))
    # the front page and category tables show the main groups, and link to the rest
    entry = next(e for e in site["index"] if e["id"] == "sat")
    assert entry["more_params"] == len(sat) - len(main)
    knapsack = site["pages"]["knapsack"]["nodes"]
    for node in knapsack.values():
        if node["overview"]:
            assert node["overview"][0]["parameters"] == ["n"]


def test_version_complexity(real):
    # a version may record its own complexity (1 January 2027)
    _, site, _ = real
    versions = {v["id"]: v for v in site["pages"]["connected-feedback-vertex-set"]["versions"]}
    c = versions["decision-max-degree-3"]["complexity"]
    assert c["class"] == "NP-complete" and c["refs"]
    assert versions["decision"]["complexity"] is None
