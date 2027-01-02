"""Pydantic models for PEAR data files, as agreed in docs/specs/schema.md.

Each model checks one file on its own. Checks across files (references,
open-access statements, parameters used by bounds) live in validate.py.
Bound strings are stored as text; parsing them is the bound language's job
(docs/specs/bounds.md, step 4).
"""

from __future__ import annotations

import datetime as dt
import re
from typing import Annotated, Any, Literal, Union

from pydantic import (
    BaseModel,
    ConfigDict,
    Discriminator,
    Field,
    StringConstraints,
    Tag,
    model_validator,
)

Id = Annotated[str, StringConstraints(pattern=r"^[a-z0-9]+(?:-{1,2}[a-z0-9]+)*$")]
Symbol = Annotated[str, StringConstraints(pattern=r"^[A-Za-z][A-Za-z0-9_]*$")]
Text = Annotated[str, StringConstraints(min_length=1, strip_whitespace=True)]
# Internal notes for the editors (open work marked TODO(verify), questions for Serge). The site
# never shows them; the public fields beside them hold no TODO(verify) (a test checks this).
EditorNote = Text | None

APPROVER = "Serge Gaspers"  # Q7: sole sign-off on pilot data
SIZE_SYMBOLS = ("n", "m", "N")


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, populate_by_name=True)


# --- shared blocks -----------------------------------------------------------


class Review(Model):
    approved_by: Literal["Serge Gaspers"] | None = None
    date: dt.date | None = None

    @model_validator(mode="after")
    def _both_or_neither(self) -> Review:
        if (self.approved_by is None) != (self.date is None):
            raise ValueError("review needs both approved_by and date, or neither")
        return self


class Statement(Model):
    statement: Text  # the label only, e.g. "Theorem 3.2" (Q4: no statement text)
    page: int | Text | None = None


ATTESTATIONS = 3  # independent web sources needed for a closed paper (CLAUDE.md rule 2)


class Confirmation(Model):
    """Serge confirms a result from a closed source that we could not read (21 November 2026)."""

    by: Literal["Serge Gaspers"]
    date: dt.date


class PaperSource(Model):
    paper: Id
    # keyed by paper version; a closed version we could read counts like an open one
    # (21 November 2026)
    statements: dict[Id, Statement] = {}
    # For a classic result whose paper we cannot read: independent web sources (found by a
    # web search) that confirm the paper proved it. They replace the statement.
    attested_by: list[Text] = []
    confirmed_by: Confirmation | None = None
    note: Text | None = None
    editor_note: EditorNote = None

    @model_validator(mode="after")
    def _statement_or_attestation(self) -> PaperSource:
        if not self.statements and not self.attested_by and self.confirmed_by is None:
            raise ValueError("a paper source needs statements, attested_by or confirmed_by")
        return self


class Reference(Model):
    paper: Id
    version: Id
    statement: Text


class FolkloreSource(Model):
    folklore: Literal[True]
    note: Text
    reference: Reference | None = None
    editor_note: EditorNote = None


def _source_tag(value: Any) -> str:
    if isinstance(value, dict):
        return "folklore" if "folklore" in value else "paper"
    return "folklore" if isinstance(value, FolkloreSource) else "paper"


Source = Annotated[
    Union[Annotated[PaperSource, Tag("paper")], Annotated[FolkloreSource, Tag("folklore")]],
    Discriminator(_source_tag),
]


class Formal(Model):
    status: Literal["informal", "statement", "proved"] = "informal"
    prover: Text | None = None  # e.g. lean, isabelle
    link: Text | None = None
    # who checked the formal statement against the canonical definition and the parameter
    # mapping, and when; a proved, checked result counts as verified even if its paper is
    # marked unverified (decided 12 November 2026)
    statement_checked: Text | None = None
    # the cost model of the formal running-time bound when it is not a Turing machine or RAM,
    # e.g. non-uniform straight-line programs counting ring operations; such a proof still
    # counts as proved (Serge, 24 December 2026)
    model: Text | None = None

    @model_validator(mode="after")
    def _link_when_formal(self) -> Formal:
        if self.status != "informal" and (self.prover is None or self.link is None):
            raise ValueError(f"formal status '{self.status}' needs a prover and a link")
        if self.statement_checked is not None and self.status != "proved":
            raise ValueError("statement_checked needs formal status 'proved'")
        if self.model is not None and self.status == "informal":
            raise ValueError("model needs formal status 'statement' or 'proved'")
        return self


class Bound(Model):
    as_stated: Text  # exactly as the paper states it
    notation: Literal["O", "O*", "Õ"]
    parameters: list[Symbol] = Field(min_length=1)


class RandomError(Model):
    error: Literal["las-vegas", "one-sided", "two-sided"]  # Q6: display only


class Space(Model):
    """Space usage (time–space frontiers, decided 23 November 2026). `bound` is a bound in
    the bound language, in the same parameters as the running time, and only for exponential
    space; without it, exponential space counts as equal to the time bound (an algorithm never
    uses more space than time). `note` says where the space usage is stated, or why it was
    guessed."""

    class_: Literal["polynomial", "exponential"] = Field(alias="class")
    bound: Text | None = None
    note: Text | None = None
    editor_note: EditorNote = None

    @model_validator(mode="after")
    def _bound_is_exponential(self) -> Space:
        if self.bound is not None and self.class_ != "exponential":
            raise ValueError("a space bound is given only for exponential space")
        return self


ResultStatus = Literal["valid", "flagged", "fixed", "easily-fixable", "unrepaired", "broken"]


class VersionRef(Model):
    problem: Id
    version: Id


# --- problem -----------------------------------------------------------------

# graph, satisfiability, sets and numbers were agreed first; scheduling, strings, geometry,
# social-choice, games and other were approved by Serge on 20 November 2026
# The twelve categories of Garey and Johnson's appendix (A1-A12), in their order, lightly reworded
# (Serge, 21 November 2026): GT, ND, SP, SR, SS, MP, AN, GP, LO, AL, PO, MS.
Category = Literal["graphs", "networks", "sets", "storage", "scheduling", "mathematical-programming", "algebra",
                   "games", "logic", "automata", "programs", "miscellaneous"]
# Second level for graph problems, shown only on the graph category page (Serge, 25 December
# 2026): the five sections of Garey and Johnson's appendix A1 (GT).
GraphSubcategory = Literal["covering-and-partitioning", "subgraphs-and-supergraphs", "vertex-ordering", "morphisms",
                           "miscellaneous"]
VersionKind = Literal["decision", "optimisation", "search", "counting", "enumeration"]
Relation = Literal[
    "complement",
    "dual",
    "variant",
    "generalisation",
    "special-case",
    "counting",
    "decision",  # of a counting problem: the problem whose solutions it counts
    "enumeration",
    "weighted",
    "directed",
    "undirected",
]


class Complexity(Model):
    class_: Text = Field(alias="class")  # e.g. NP-complete, #P-complete
    source: Source


class Objects(Model):
    """What n, m and N count for this problem (rule 4)."""

    n: Text
    m: Text | None = None
    N: Text


class LocalParameter(Model):
    meaning: Text
    poly_bounded: bool = True  # bounds B4: O* absorbs polynomial factors in it


class SharedParameterRef(Model):
    shared: Id
    of: Text | None = None  # which graph or object it is measured on, e.g. "the primal graph"


def _parameter_tag(value: Any) -> str:
    if isinstance(value, dict):
        return "shared" if "shared" in value else "local"
    return "shared" if isinstance(value, SharedParameterRef) else "local"


ParameterEntry = Annotated[
    Union[Annotated[LocalParameter, Tag("local")], Annotated[SharedParameterRef, Tag("shared")]],
    Discriminator(_parameter_tag),
]


class Specialisation(Model):
    """A special case with a parameter map (rulebook §6, 25 November 2026): on every instance
    of the special version, each parameter of the general version (a key) is at most its
    expression in the special version's parameters, e.g. k_w ↦ k for unit weights."""

    version: Id
    parameter_map: dict[Symbol, Text] = Field(min_length=1)


# The weights a version allows (Serge, 26 November 2026): positive integers unless the version
# says otherwise, for example where a reduction needs weight 0. Each kind's domain as written in
# the input, `$w \colon X \to <domain>$`.
WeightKind = Literal["positive-integers", "nonnegative-integers", "integers"]
WEIGHT_DOMAINS: dict[str, str] = {
    "positive-integers": r"\mathbb{Z}_{\ge 1}",
    "nonnegative-integers": r"\mathbb{Z}_{\ge 0}",
    "integers": r"\mathbb{Z}",
}
_WEIGHT_FUNCTION = re.compile(r"\$w \\colon [^$]*?\\to (\\mathbb\{Z\}(?:_\{\\ge [01]\})?)\$")


class Constraint(Model):
    """A relation between a problem's variables (bounds B5), e.g. k \\le n."""

    constraint: Annotated[str, StringConstraints(pattern=r"^.+\\(le|ge)\b.+$|^[^=]+=[^=]+$")]
    because: Text


class Version(Model):
    kind: VersionKind
    input: Text
    question: Text | None = None  # decision versions
    goal: Text | None = None  # all other versions
    generalises: list[Id | Specialisation] = []
    weights: WeightKind | None = None  # None: positive integers, if the version has weights
    # relations that hold on this version's instances beyond the problem's constraints, such as
    # n \le 3m when every set has size 3 (review of 24 December 2026); the comparator uses them
    # for results on a node all of whose versions state them
    constraints: list[Constraint] = []
    # the complexity of this version when it is known on its own, such as NP-completeness of a
    # bounded-degree version (Serge, 1 January 2027); None: only the problem's complexity is known
    complexity: Complexity | None = None
    # the site leaves the version and its results out; the data keeps them (Serge, 2 January 2027,
    # for planar Treewidth, which a preprint claims to be polynomial)
    hidden: bool = False

    def specials(self) -> list[tuple[str, dict[str, str]]]:
        """The special cases, each with its parameter map (empty: parameters unchanged)."""
        return [(g, {}) if isinstance(g, str) else (g.version, dict(g.parameter_map)) for g in self.generalises]

    @model_validator(mode="after")
    def _question_or_goal(self) -> Version:
        if self.kind == "decision":
            if self.question is None or self.goal is not None:
                raise ValueError("a decision version has a question and no goal")
        elif self.goal is None or self.question is not None:
            raise ValueError(f"a {self.kind} version has a goal and no question")
        return self

    @model_validator(mode="after")
    def _weights_match_the_input(self) -> Version:
        """The weight function in the input has the domain of the declared kind."""
        domains = _WEIGHT_FUNCTION.findall(self.input)
        if self.weights is not None and not domains:
            raise ValueError(f"weights: '{self.weights}' declared, but the input has no weight function $w \\colon X \\to D$")
        expected = WEIGHT_DOMAINS[self.weights or "positive-integers"]
        for d in domains:
            if d != expected:
                kind = self.weights or "positive-integers (the default)"
                raise ValueError(f"the weights are written {d}, but the version allows {kind}: {expected}")
        return self


class SharedBounds(Model):
    versions: list[Id] = Field(min_length=2)
    because: Text
    editor_note: EditorNote = None


class Related(Model):
    problem: Id
    relation: Relation


class Lean(Model):
    status: Literal["none", "statement", "proved"] = "none"
    link: Text | None = None
    library: Text | None = None
    library_version: Text | None = None

    @model_validator(mode="after")
    def _link_when_formalised(self) -> Lean:
        if self.status != "none" and self.link is None:
            raise ValueError(f"lean status '{self.status}' needs a link")
        return self


class Ranking(Model):
    """Publicly available implementations for a problem, best performing first. Editorial,
    but informed by data: competition results, benchmarks, citations and use."""

    as_of: dt.date
    ranked: list[Id] = Field(min_length=1)
    note: Text | None = None


class Problem(Model):
    id: Id
    name: Text
    aliases: list[Text] = []
    category: Category
    subcategory: GraphSubcategory | None = None  # graph problems only
    complexity: Complexity
    objects: Objects
    parameters: dict[Symbol, ParameterEntry] = {}
    versions: dict[Id, Version] = Field(min_length=1)
    default_version: Id
    constraints: list[Constraint] = []
    shared_bounds: list[SharedBounds] = []
    related: list[Related] = []
    implementations: Ranking | None = None
    lean: Lean = Lean()
    review: Review = Review()

    @model_validator(mode="after")
    def _versions_consistent(self) -> Problem:
        if self.subcategory is not None and self.category != "graphs":
            raise ValueError("subcategory is only for graph problems")
        clash = set(self.parameters) & set(SIZE_SYMBOLS)
        if clash:
            raise ValueError(f"parameters must not redefine {sorted(clash)}; use objects")
        if self.default_version not in self.versions:
            raise ValueError(f"default_version '{self.default_version}' is not a version")
        if self.versions[self.default_version].hidden:
            raise ValueError("the default version cannot be hidden")
        seen: set[str] = set()
        for group in self.shared_bounds:
            for v in group.versions:
                if v not in self.versions:
                    raise ValueError(f"shared_bounds names unknown version '{v}'")
                if v in seen:
                    raise ValueError(f"version '{v}' is in more than one shared_bounds group")
                seen.add(v)
        for key, version in self.versions.items():
            for target, pmap in version.specials():
                if target not in self.versions:
                    raise ValueError(f"version '{key}' generalises unknown version '{target}'")
                for p in pmap:
                    if p not in self.symbols():
                        raise ValueError(f"version '{key}' maps unknown parameter '{p}' for '{target}'")
        if _has_cycle({k: [t for t, _ in v.specials()] for k, v in self.versions.items()}):
            raise ValueError("generalises forms a cycle")
        return self

    def symbols(self) -> set[str]:
        """Every variable a bound for this problem may use."""
        base = {"n", "N"} | ({"m"} if self.objects.m is not None else set())
        return base | set(self.parameters)

    def reading_order(self) -> list[str]:
        """Symbols in the order the site lists them: the problem's own parameters, then
        n, m, N, then shared parameters."""
        local = [s for s, e in self.parameters.items() if not isinstance(e, SharedParameterRef)]
        shared = [s for s, e in self.parameters.items() if isinstance(e, SharedParameterRef)]
        sizes = ["n"] + (["m"] if self.objects.m is not None else []) + ["N"]
        return local + sizes + shared


def _has_cycle(edges: dict[str, list[str]]) -> bool:
    state: dict[str, int] = {}  # 1 = on the stack, 2 = done

    def visit(node: str) -> bool:
        state[node] = 1
        for nxt in edges.get(node, []):
            if state.get(nxt) == 1 or (nxt not in state and visit(nxt)):
                return True
        state[node] = 2
        return False

    return any(node not in state and visit(node) for node in edges)


# --- other entities ----------------------------------------------------------


class SharedParameter(Model):
    id: Id
    name: Text
    symbol: Symbol
    aliases: list[Text] = []
    definition: Text
    poly_bounded: bool = True
    review: Review = Review()


class PaperVersion(Model):
    kind: Literal[
        "preprint", "technical-report", "workshop", "conference", "journal", "book", "thesis"
    ]
    # This version's title, only when it differs from the paper's title (journal versions are
    # often retitled); a reference that names this version shows this title.
    title: Text | None = None
    # This version's authors, only when they differ from the paper's: a journal version that
    # merges two papers (Fomin, Gaspers, Saurabh and Stepanov 2009); approved 18 November 2026.
    authors: list[Text] | None = None
    venue: Text | None = None
    year: int = Field(ge=1800, le=2100)
    doi: Text | None = None
    arxiv: Text | None = None
    url: Text | None = None
    open_access: bool
    editor_note: EditorNote = None

    @model_validator(mode="after")
    def _open_needs_link(self) -> PaperVersion:
        if self.open_access and not (self.url or self.arxiv or self.doi):
            raise ValueError("an open-access version needs a url, arxiv id or doi")
        return self


class Identifiers(Model):
    dblp: Text | None = None
    openalex: Text | None = None


class AiGenerated(Model):
    """A paper whose proofs or text are, by its own account or its publisher's, generated by AI
    in whole or in part (not one that only discloses AI help, schema.md §3)."""

    human_check: Literal["none", "partial", "full"]  # as stated; none: no check is stated either
    formalized: bool = False  # the main result has a machine-checked proof, cited results as hypotheses allowed
    source: Text  # where this is stated, in words or quoted
    url: Text
    as_of: dt.date


class Paper(Model):
    id: Id
    title: Text
    authors: list[Text] = Field(min_length=1)
    identifiers: Identifiers = Identifiers()
    versions: dict[Id, PaperVersion] = Field(min_length=1)
    # Not peer reviewed or otherwise verified (e.g. an unrefereed technical report): its
    # results, and bounds derived from them, appear in Details but never in the Overview.
    unverified: bool = False
    ai_generated: AiGenerated | None = None
    review: Review = Review()


class Properties(Model):
    randomized: bool | RandomError
    space: Space
    algebraic: bool  # curator-assigned
    fast_matrix_multiplication: bool
    constructive: bool
    impractical_constants: Text | None = None
    # no better than brute force on any instance of practical size (Serge, 22 December 2026);
    # inherited through `uses` and derivations, so only the first result of a line needs it
    galactic: bool = False
    quantum: bool

    @model_validator(mode="after")
    def _fmm_is_algebraic(self) -> Properties:
        if self.fast_matrix_multiplication and not self.algebraic:
            raise ValueError("fast_matrix_multiplication is a sub-tag of algebraic")
        return self

    @model_validator(mode="after")
    def _galactic_says_why(self) -> Properties:
        if self.galactic and self.impractical_constants is None:
            raise ValueError("galactic: true needs the reason in impractical_constants")
        return self


class Condition(Model):
    """A restriction of the instances a result holds for (1 December 2026), such as
    'd \\ge 4' for binary CSP or 'd = (\\log n)^{o(1)}' for k-Means. Written in the problem's
    variables; a relation the constraint parser reads is used by the comparator, any other is
    shown only."""

    condition: Text
    note: Text | None = None


class Algorithm(Model):
    id: Id
    problem: Id
    proved_for: Id
    bound: Bound
    properties: Properties
    conditional_on: list[Id] = []
    # results this one relies on as black boxes, e.g. a theorem proved under an algorithmic
    # assumption that another result establishes (decided 13 November 2026): verified only if
    # they all are, out of derivation if one of them is
    uses: list[Id] = []
    # What the input comes with beyond the problem's definition, e.g. a tree decomposition
    # of width at most tw (definitions §4); shown as a note, carried along derivations.
    # structures given with the input (21 November 2026: extended beyond tree decompositions)
    given: list[Literal["tree-decomposition", "path-decomposition", "clique-width-expression",
                        "linear-arrangement", "interval-ordering", "deletion-set"]] = []
    # the result holds only for instances that satisfy these (rulebook §1c, 1 December 2026)
    conditions: list[Condition] = []
    source: Source
    formal: Formal = Formal()
    status: ResultStatus = "valid"
    # why the result is not valid (Phase 1; Phase 2 moves flags to data/flags/)
    status_note: Text | None = None
    # The cited statement is in no peer-reviewed version of its paper (e.g. dropped from the
    # journal version): treated like a result from an unverified paper (18 November 2026).
    unverified: bool = False
    review: Review = Review()


class Variant(Model):
    """A slight modification of the reduction: a paper focused on one parameter but a variant
    also works for another, a known step (such as a kernelization) has to be added first, or
    the same construction works between other problems or versions (weighted vs unweighted,
    Red-Blue Dominating Set vs Set Cover). The reduction type stays the same."""

    id: Id
    note: Text  # what is modified
    from_: VersionRef | None = Field(None, alias="from")  # defaults to the reduction's
    to: VersionRef | None = None  # defaults to the reduction's
    parameter_map: dict[Symbol, Text] = Field(min_length=1)
    time: Text | None = None  # defaults to the reduction's
    calls: Annotated[int, Field(ge=1, strict=True)] | Text | None = None  # defaults to the reduction's
    source: Source | None = None  # None: written by the site, used only once approved (rule 6)
    formal: Formal = Formal()
    review: Review = Review()


class ReductionProperties(Model):
    """Tags beyond randomness (which the type carries); the rulebook decides their use."""

    space: Space | None = None
    constructive: bool | None = None


class Reduction(Model):
    id: Id
    from_: VersionRef = Field(alias="from")
    to: VersionRef
    # polytime-counting: between counting versions, added 21 November 2026 (rulebook §2a)
    type: Literal["polytime-deterministic", "polytime-randomized", "serf", "polytime-counting"]
    calls: Annotated[int, Field(ge=1, strict=True)] | Text = 1
    call_sizes: Text | None = None
    time: Text
    parameter_map: dict[Symbol, Text] = Field(min_length=1)
    variants: list[Variant] = []
    properties: ReductionProperties | None = None
    formal: Formal = Formal()
    source: Source
    status: ResultStatus = "valid"
    review: Review = Review()

    @model_validator(mode="after")
    def _call_sizes_for_turing(self) -> Reduction:
        if self.call_sizes is not None and self.calls == 1:
            raise ValueError("call_sizes only applies to reductions with several calls")
        ids = [v.id for v in self.variants]
        if len(ids) != len(set(ids)):
            raise ValueError("variant ids must be unique within a reduction")
        return self


class StatusSource(Model):
    paper: Id | None = None
    version: Id | None = None
    statement: Text | None = None
    url: Text | None = None
    date: dt.date

    @model_validator(mode="after")
    def _where(self) -> StatusSource:
        if self.paper is None and self.url is None:
            raise ValueError("a status source needs a paper or a url")
        if self.version is not None and self.paper is None:
            raise ValueError("version given without paper")
        return self


class Hypothesis(Model):
    id: Id
    name: Text
    short: Text | None = None
    statement: Text
    status: Literal["open", "claimed-refuted", "refuted"] = "open"
    status_sources: list[StatusSource] = []
    implies: list[Id] = []
    review: Review = Review()

    @model_validator(mode="after")
    def _sourced_status(self) -> Hypothesis:
        if self.status != "open" and not self.status_sources:
            raise ValueError(f"status '{self.status}' needs at least one status source")
        return self


class ConstantBound(Model):
    """One bound on a named constant, e.g. ω ≤ 9/4."""

    relation: Literal["le", "ge"]
    value: Text  # a number in the bound language, e.g. "9/4" or "2.371339"
    status: Literal["established", "claimed", "refuted"] = "established"
    sources: list[Source] = Field(min_length=1)


class PracticalValue(Model):
    """The best value of a constant reached by algorithms that are not galactic, such as an
    explicit fast matrix multiplication scheme applied recursively."""

    value: Text  # a number in the bound language, e.g. "2.7743"
    sources: list[Source] = Field(min_length=1)


class NamedConstant(Model):
    """A constant such as ω that bounds may use symbolically (bounds §2)."""

    id: Id
    name: Text
    symbol: Text  # the TeX command, e.g. "\\omega"
    definition: Text
    definition_source: Source | None = None
    bounds: list[ConstantBound] = Field(min_length=1)
    # the value that non-galactic algorithms reach (Serge, 22 December 2026): used in Details
    # when the reader ticks "non-galactic"
    practical: PracticalValue | None = None
    review: Review = Review()


class Solves(Model):
    problem: Id
    versions: list[Id] = []  # empty: the problem's default version
    exact: bool | None = None  # None: not stated (e.g. a mix of exact and heuristic solvers)
    note: Text | None = None  # e.g. "via the complement (minimum vertex cover)"


class Fact(Model):
    """A positive, sourced fact: a competition won, a citation count, notable use."""

    fact: Text
    source: Text  # a URL that states it
    as_of: dt.date | None = None  # for facts that change, such as citation counts


class Implementation(Model):
    id: Id
    name: Text
    url: Text  # code or download page
    language: Text | None = None
    licence: Text | None = None
    solves: list[Solves] = Field(min_length=1)
    facts: list[Fact] = []
    review: Review = Review()


class LowerBound(Model):
    id: Id
    problem: Id
    version: Id
    bound: Bound
    conditional_on: list[Id] = []
    source: Source
    status: ResultStatus = "valid"
    review: Review = Review()


TechniqueCheck = Literal["subset-problem", "extension", "single-exponential", "error", "classical"]
# The prerequisites the engine checks for every input of a technique (rulebook §9a, approved
# 18 November 2026 on condition that a technique is applied only when all of them are met).
# A technique must list each one with where its paper states it; one the engine cannot check
# cannot be listed, so it cannot be applied unchecked.
TECHNIQUE_CHECKS: tuple[str, ...] = ("subset-problem", "extension", "single-exponential", "error", "classical")
InputKind = Literal["deterministic", "one-sided", "two-sided"]


class TechniquePrerequisite(Model):
    check: TechniqueCheck
    statement: Text  # where the technique's paper states it, e.g. "Theorems 1 and 2"
    text: Text  # the condition in words


class TechniqueRule(Model):
    """One theorem of a technique: how the input bound c^k becomes an output bound."""

    id: Id  # e.g. "randomized", "deterministic"
    statement: Text  # e.g. "Theorem 1"
    # the input algorithms the theorem covers: deterministic, or randomized with one-sided or
    # two-sided error; Las Vegas inputs and randomized ones with no recorded error are not used
    accepts: list[InputKind] = Field(min_length=1)
    accepts_statement: Text | None = None  # where the paper says so, if not in `statement`
    output_deterministic: bool  # deterministic output if the input is (False: randomized)
    keeps_polynomial_space: bool = True  # polynomial space if the input has it
    # the exponent is n + o(n): the base is rounded up strictly, which absorbs 2^{o(n)}
    subexponential_factor: bool = False


class TechniqueReason(Model):
    statement: Text  # where the technique's paper establishes it
    because: Text


class TechniqueProblem(Model):
    """A problem the technique applies to, with the reasons its prerequisites hold."""

    problem: Id
    version: Id  # inputs must be for this version's class (not, e.g., a weighted version)
    universe: Symbol  # the problem's symbol for the universe size: the output is in it
    budget: Symbol  # the problem's parameter that is the extension budget: the input is c^budget
    setting: TechniqueReason  # why the problem is the technique's kind of problem
    extension: TechniqueReason  # why every algorithm for this version solves the extension version


class Technique(Model):
    """A generic method that turns any algorithm of one form into a faster algorithm of
    another, such as Monotone Local Search: c^k N^{O(1)} for the extension version gives
    (2 - 1/c)^n N^{O(1)} (approved 18 November 2026). The engine combines it with every
    result that meets all its prerequisites, so it improves whenever they do."""

    id: Id
    name: Text
    source: PaperSource
    input_parameter: Symbol  # the theorem's symbol for the budget, e.g. k
    output_parameter: Symbol  # the theorem's symbol for the universe size, e.g. n
    base: Text  # the output base as an expression in c, e.g. "2 - 1/c"
    prerequisites: list[TechniquePrerequisite] = Field(min_length=1)
    rules: list[TechniqueRule] = Field(min_length=1)
    applies_to: list[TechniqueProblem] = Field(min_length=1)
    status: ResultStatus = "valid"
    review: Review = Review()  # applied only once approved (rule 6)

    @model_validator(mode="after")
    def _every_check_listed_once(self) -> Technique:
        listed = [p.check for p in self.prerequisites]
        missing = [c for c in TECHNIQUE_CHECKS if c not in listed]
        doubled = sorted({c for c in listed if listed.count(c) > 1})
        if missing:
            raise ValueError(f"prerequisites must state every check the engine makes; missing: {', '.join(missing)}")
        if doubled:
            raise ValueError(f"prerequisite listed twice: {', '.join(doubled)}")
        return self


ENTITY_TYPES: dict[str, type[Model]] = {
    "problems": Problem,
    "parameters": SharedParameter,
    "papers": Paper,
    "algorithms": Algorithm,
    "reductions": Reduction,
    "hypotheses": Hypothesis,
    "lower-bounds": LowerBound,
    "constants": NamedConstant,
    "implementations": Implementation,
    "techniques": Technique,
}
