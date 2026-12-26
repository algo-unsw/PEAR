# PEAR reduction rulebook

> **Status: agreed with Serge on 7 November 2026** (HANDOFF step 4; decisions R1–R7 at the end). Expands `docs/PLAN.md` → Rules for chaining reductions. The SERF definition in §5 was checked against the original paper on 7 November 2026.
>
> **Rulebook version: 13** (version 1: 7 November 2026; version 2, the same day: long chains are followed while they improve results, and polynomial factors transfer in O\* form; version 3, 10 November 2026: beaten direct results leave the Details list and stay in the bound history; version 4, 21 November 2026: a bound projected through constraints is not transferred, see §7; version 5, 21 November 2026, approved by Serge: counting reductions, §2a, and easily fixable results count with their site-written fix, A3; version 6, 25 November 2026, approved by Serge: `generalises` with a parameter map, §6; version 7, approved by Serge on 23 November 2026 and numbered after version 6 when the two pull requests were merged: time–space frontiers, §8 and §9b; version 8, approved by Serge on 27 November 2026: answers read off a count, §2b; version 9, approved by Serge on 27 November 2026: constants below the domain, A1b; version 10, approved by Serge on 1 December 2026: results with conditions, A4; version 11, approved by Serge on 13 December 2026: eventually nondecreasing bounds, A2; version 12, approved by Serge on 22 December 2026: galactic results, §8 and §9; version 13, approved by Serge on 26 December 2026: XP and pseudo-polynomial bounds compete exactly, §9 and the Overview). Every derived bound records the rulebook version it was computed under. Changing an agreed rule is high risk (CLAUDE.md rule 6) and bumps the version, which recomputes all derived bounds.

The rulebook decides when an algorithm for a problem B, together with a reduction from A to B, gives a **derived bound** for A. Bounds use the language in `bounds.md`; reductions use the fields in `schema.md` §6.

## 1. Standing assumptions

- **A1. Parameter maps are upper bounds.** `parameter_map: { k: "2k" }` on a reduction from A to B means every produced instance of B has $k_B \le 2k_A$. Equalities are a special case.
- **A1b. Constants below the domain** (version 9, approved by Serge on 27 November 2026). A parameter map that sets a variable to a constant below its domain minimum (bounds §2: 2, or a lower bound the target problem declares, such as $h \ge 3$) substitutes the minimum instead. The bound of B is only claimed on its domain, and the minimum is still an upper bound on the produced value (A1). Without this, `chromatic-number--to--defective-coloring` ($d = 0$) turned $(kd)^{O(tw)}$ into $0^{O(tw)}$. The same applies to the parameter maps of special cases (§7).
- **A2. Bounds are monotone.** A stated bound is nondecreasing in each of its variables (for the large values that asymptotic statements are about). A1 and A2 together make substitution sound. The comparator refuses to substitute into a bound it cannot show to be monotone, such as one with a variable in a denominator. The check reads the bound's growth estimate, which ignores a subtracted term that a larger one dominates ($n(n-1)/2 - m$ grows like $n^2$), so before substituting the engine drops subtracted terms that contain variables, outside denominators: an upper bound that is nondecreasing, checked by the comparator (20 November 2026). Otherwise an upper bound substituted into a decreasing term gives a lower bound, such as 0 edges after $m \mapsto n(n-1)/2$ and the complement $m \mapsto n(n-1)/2 - m$. **Eventually nondecreasing** (version 11, Serge, 13 December 2026: "yes, allow eventually non-decreasing bounds"): nondecreasing for large values suffices, since below a threshold the bound is at most a constant, which the $O(\cdot)$ absorbs. The check accepts a subtracted monomial in one variable $v$ (in the bound's logarithm, so in practice in an exponent) when a positive monomial in $v$ alone, with a positive power of $v$, has a larger exponent vector: $n - \Omega(\sqrt{n/\log n})$ and $n \log n - n$ pass, $n - k$, $n - o(n)$ and $n - \Omega(n \log n)$ do not. Such subtracted terms are kept when substituting, so Björklund's $2^{n - \Omega(\sqrt{n/\log n})}$ transfers as stated, not as $2^n$.
- **A4. Results with conditions** (version 10, 1 December 2026). A result may hold only for some instances: `conditions` in the algorithm's file, each a relation in the problem's variables, such as $d \ge 4$ for Beigel and Eppstein's binary CSP algorithm, or $d = (\log n)^{o(1)}$ for Tan's $k$-Means algorithm (a condition on a family of instances). A result with conditions competes only where it holds: another result beats it if that one's conditions are among its own and it is at least as good, compared on the instances that satisfy its conditions (those the constraint parser reads are added to the problem's constraints; others, such as an asymptotic condition, are shown only, and the comparison is made on the whole domain, which is sound for proofs). A result with conditions never beats one without. It is not transferred along reductions, special cases, techniques or projections (a parameter map bounds a parameter from above, so a lower-bound condition such as $d \ge 4$ need not hold on the produced instance), it sets no record in the bound history and is left out of time–space frontiers. The site shows the condition next to the bound ("when $d \ge 4$").
- **A3. Only valid inputs count.** Results whose `status` is not `valid`, `fixed` or `easily-fixable`, or whose hypothesis is `refuted`, are excluded from derivation. An `easily-fixable` result counts with its site-written fix, approved by a human (PLAN, error grades), and every bound that uses it carries the flag `site-written-fix` (version 5). A result relying on a hypothesis that is `claimed-refuted` is still derived but carries that status (rule 7 of CLAUDE.md).

## 2. Polynomial-time many-one reductions (`calls: 1`)

For a reduction $R$ from A to B with own time $T_R$ and parameter map $\varphi$, and an algorithm for B with bound $f_B$:

$$T_A \;=\; T_R + f_B(\varphi(x_A)).$$

Under O* (the default display) $T_R$ disappears. The stored derived bound keeps the exact form, so it can still be compared on exact forms later (`bounds.md` §5.4). Example from the plan: $f_B = O^*(1.2^{k})$ and $k \mapsto 2k$ give $O^*(1.2^{2k}) = O^*(1.44^{k})$.

**Transfer condition** (from the plan): every variable of $f_B$ must be expressible through $\varphi$. If $f_B$ uses a parameter of B that the map does not cover, nothing transfers, with one exception (version 2): if the uncovered variables only occur in factors polynomial in N (e.g. the $n^3$ in $1.2^k n^3$), the O\* form of $f_B$ ($1.2^k$) transfers. This is sound because a polynomial-time reduction produces instances of polynomial size.

## 2a. Counting reductions (`polytime-counting`, version 5)

Approved by Serge on 21 November 2026. A counting reduction from A to B runs between **counting versions** (the validator rejects other kinds): a deterministic polynomial-time map from instances of A to instances of B such that A's counts (for example the number of solutions of each size) are computed in polynomial time from B's counts on the produced instance. A parsimonious reduction, with equal counts, is the special case; a size- or weight-preserving bijection between solutions is the usual proof. With `calls` > 1 it is a counting Turing reduction (interpolation, for instance), and §3 applies.

Bounds transfer exactly as in §2 and §3: $T_A = T_R + \text{calls} \cdot f_B(\varphi(x_A))$, with A1 and A2. A decision or optimisation reduction does not transfer counting bounds, and a counting reduction transfers nothing to decision versions (they are other nodes).

## 2b. Answers read off a count (approved 27 November 2026)

Approved by Serge on 27 November 2026 ("a rule that turns a counting algorithm into an optimisation bound"). An ordinary reduction (`polytime-deterministic`, one call) may go from a decision or optimisation version A to a **counting** version B when A's answer is read off B's output on the same instance in polynomial time: the minimum size is the smallest size with a nonzero count, a minimum-weight counting version outputs the minimum weight itself, and a decision instance is a yes-instance exactly when the relevant count is nonzero. Bounds then transfer as in §2. Such a reduction is folklore and says in its note what is read off; search versions are not reached this way (a solution needs self-reduction, which is stated per result). Entered for Dominating Set, Set Cover, 3-Coloring and 4-Coloring.

## 3. Polynomial-time Turing reductions (`calls` > 1)

$$T_A \;=\; T_R + \text{calls}(x_A) \cdot f_B(\varphi(x_A)).$$

- `calls` is an expression in A's variables (it may be polynomial; see R2 for more).
- **Call sizes.** If the paper's analysis exploits different call sizes (e.g. a recurrence), the reduction's `call_sizes` records it and that analysis is used instead. Otherwise every call is assumed to have the largest size, and the derived bound carries an *adaptive-sizes* flag: different sizes might give an improvement. These flags are listed on a page of open questions.

## 4. Randomness

- One randomized step (a `polytime-randomized` reduction or a randomized algorithm) makes the derived bound randomized.
- Error probabilities are handled by amplification: with $q$ calls, each randomized call is repeated $O(\log q)$ times, so the total error stays below a constant. This costs a factor polynomial in N, hidden in O*. The exact form records the factor as `\log(\text{calls})`.
- The optional error detail (Las Vegas / one-sided / two-sided) is not propagated. A derived bound shows only *randomized*.

## 5. SERF (subexponential reduction families)

**Definition** (Impagliazzo, Paturi, Zane, *Which problems have strongly exponential complexity?*, J. Comput. Syst. Sci. 63 (2001) 512–530, doi:[10.1006/jcss.2001.1774](https://doi.org/10.1006/jcss.2001.1774), §1.1.4, p. 515; [open copy](https://khoury.northeastern.edu/~viola/classes/papers/ImpagliazzoPaturiZane01Which.pdf)). A SERF from $(A, p)$ to $(B, q)$ is a family $\{R_\delta\}_{\delta > 0}$ of **Turing** reductions from A to B such that, for each $\delta > 0$:

- $R_\delta(x)$ runs in time $\mathrm{poly}(|x|)\, 2^{\delta p(x)}$;
- every query $x'$ to B has $q(x') = O(p(x))$ and $|x'| = |x|^{O(1)}$.

Our paraphrase, not the paper's wording. The paper writes $\varepsilon$; we write $\delta$, because $\varepsilon$ is reserved for non-explicit constants (`bounds.md` §2). The definition does not mention $\delta$ in the $O(\cdot)$. Its proof of Lemma 8 fixes one constant per member of the family, so we read the constant as possibly depending on $\delta$, written $C_\delta$ below. The measures $p$ and $q$ are *complexity parameters*: polynomial-time computable and polynomially bounded in $|x|$ (§1.1.2).

The paper's class SE contains the problems solvable in time $\mathrm{poly}(|x|)\, 2^{\delta m(x)}$ for every fixed $\delta > 0$ (§1.1.2). That is exactly the family form `O(2^{\delta m}) \text{ for every } \delta > 0` of `bounds.md` §2. SERFs compose (Lemma 8, p. 523), and SE is closed under them: if A SERF-reduces to B and B is in SE, then A is in SE (Lemma 9, p. 523). The transfer rule below is Lemma 9.

**Transfer (R3):** a SERF transfers only **subexponential** statements:

- if B has `O(2^{\delta q}) for every δ > 0`, then A has `O(2^{\delta p}) for every δ > 0`;
- concrete bases ($c^q \Rightarrow c'^p$) do **not** transfer, since $C_\delta$ is unknown and may grow as $\delta \to 0$;
- a SERF chain counts one step per SERF; composition is sound by Lemma 8.

For a SERF, `parameter_map` records only *which* measure maps to which ($q \mapsto p$, linearly); `time` and `calls` are implied by the definition.

## 6. Versions of one problem

- **Shared groups** (`shared_bounds`, schema Q2): a bound proved for one version in the group holds for all of them. This is not a chain step; the badge "proved for the … version" says where it comes from.
- **`generalises`** (e.g. weighted → unweighted): a bound for the general version transfers to the special case unchanged. A parameter that only exists in the general version (e.g. a maximum weight $W$) is set to its value in the special case ($W = 1$). This *is* a step, shown in the chain as "special case" (R5).
- **Parameter maps on `generalises`** (version 6, Serge, 25 November 2026): an entry may carry a `parameter_map` from parameters of the general version to expressions in the special version's parameters, read as in A1 (an upper bound on every instance of the special version). The map is substituted as for a reduction (A1, A2: only into a bound shown to be nondecreasing, after dropping subtracted terms), and only the mapped parameters the bound uses are recorded on the step. Example: the minimum weight $k_w$ of Weighted Vertex Cover is the minimum size $k$ with unit weights, so `weighted` lists `{ version: optimisation, parameter_map: { k_w: "k" } }`, and $1.3803^{k_w}$ gives $1.3803^{k}$. Weights and sizes are separate parameters, since some results bound both (a minimum-weight solution of size at most $k$), and constraints such as $k \le n$ hold for sizes only.

## 7. Composite parameters and projection

Substitution produces bounds in A's own variables, sometimes in combinations. For example, a map $k_B \mapsto n_A - k_A$ turns $1.5^{k_B}$ into $1.5^{\,n - k}$ for A.

- The derived bound is stored in that form and appears under the parameter combination it uses (here $n - k$). **General rule (Serge, 20 November 2026):** a bound, direct or derived, whose O\* form depends on its variables only through one sum or difference of variables is listed under that expression: $1.977^{m-k}$ for Max Cut is a bound by $m - k$, not by $k$ and $m$; $1.2273^{n+m}$ is by $n + m$. The expression is found syntactically, with constant factors and additive constants stripped ($2^{(m-k)/4}$ is by $m - k$) and terms put in the problem's reading order ($m + n$ and $n + m$ are one parameter). Any other bound is listed under its variables: products ($1.4423^{dk}$ by $d$ and $k$), other coefficients ($2^{m - 3n/5}$ by $m$ and $n$), higher degrees ($2^{n(n-1)/2 - m}$ by $m$ and $n$), and bounds that use their variables otherwise ($n^{\omega(n-k)/3}$, $k^n$). Listing does not change competition: D1 compares variables, so $2^k$ may drop $3^{m+kn}$, and a bound by $m - k$ is dropped only by one it is not better than in $k$ and $m$.
- It is also **projected** onto single parameters using the problem's constraints (`bounds.md` B5) and A2: from $0 \le k \le n$, $1.5^{\,n-k} \le 1.5^n$. The projection competes in "by $n$" and is kept only if it is best or incomparable there (R4).
- **Every bound is projected** (version 2), direct or derived and in one parameter or several: $1.2^k$ with $k \le n$ gives $1.2^n$, and $1.1^m$ with $m \le n(n-1)/2$ gives $1.1^{n^2/2}$ (constraints keep their coefficient). A projection is a derived bound.
- **Projections happen at the destination** (version 4, Serge, 20 November 2026): a bound projected through a problem's constraints is never transferred along a reduction; the original bound is transferred and projected with the destination's constraints. Projecting in the middle of a chain gave weaker bounds ($2n$, $m!$, $4^n$, $(n_G n_H)^{\omega n_G n_H/3}$). Two projections use no constraint, only that variables are nonnegative, and may transfer: dropping subtracted terms ($1.5^{n-k} \le 1.5^n$), and the **composite projection**: a bound whose O\* form depends on its variables only through one difference (§7, first item) and is nondecreasing in it is at most its value with the subtracted variables set to 0, $f(n-k) \le f(n)$. The engine proves it rather than asking the comparator, which cannot follow $n - k$ inside $\log$ in a denominator ($2^{O((n-k)\log\log(n-k)/\sqrt{\log(n-k)})}$ for Independent Set, from Vertex Cover by $k$).
- **Given structures after projection** (Serge, 20 and 21 November 2026; narrowed 26 December 2026 after the review of 24 December): a bound projected to $n$, $m$ or $N$ loses every `given` flag, since the trivial structure of that size is computable (one bag, one label per vertex, any order, all vertices). A bound projected to $\mathit{vc}$ loses a given tree or path decomposition when $1.2738^{\mathit{vc}}$ is at most the projected bound: a minimum vertex cover $S$ is found in $O(1.2738^{\mathit{vc}} + \mathit{vc}\, n)$ time (Chen, Kanj and Xia) and the bags $S \cup \{v\}$ form both decompositions, of width $\mathit{vc}$. Every other projection keeps its flags: $\mathit{tw} \le \mathit{pw}$, $\mathit{tw} \le \mathit{ctw}$ or $\mathit{tw} \le \mathit{fvs} + 1$ gives no way to compute a decomposition of that width within the bound. (Before, every projection away from $\mathit{tw}$ dropped the flag, which gave 4-Coloring $O^*(4^{\mathit{pw}})$ with no decomposition given.)

## 8. Property inheritance

A derived bound is:

| Property | Rule |
| --- | --- |
| deterministic | only if every reduction and the final algorithm are deterministic |
| polynomial space | only if the algorithm is, every reduction runs in polynomial space, and calls are made one after another (their space is reused) |
| space bound (exponential space, version 7) | the algorithm's stated space bound, substituted along each polynomial-time reduction exactly like the running time (an upper bound: the reduction's own time, and calls made one after another, add at most what they add to the time) and projected with the substitution that projects the running time; it is kept only if the comparator shows it strictly below the derived running time in O\* form. A SERF, a technique, or a step the space bound cannot follow leaves it equal to the running time |
| constructive | only if every step is |
| algebraic / uses fast matrix multiplication | if the algorithm is |
| quantum | if the algorithm is (quantum bounds are filtered out of the start page anyway) |
| galactic (version 12) | if the algorithm is, or any result it `uses` is; a named constant counts at every value from its best claimed one to its practical one (schema §11) when results are kept |
| conditional on | all hypotheses along the chain, dropping any that another one in the set implies (via `implies`) |
| Lean status | the weakest status along the chain |

## 9. Chaining and keeping bounds

- Derivation is a fixpoint computation over (problem, version) nodes. Starting from direct results, repeatedly apply every reduction to every currently best bound of its target, and keep a new bound only if no existing bound for that node and filter set strictly beats it. Stop when nothing changes.
- Each derived bound stores its full chain: direct result → reduction → … → result, with each step's type and parameter map.
- Chains longer than three steps get a small label so readers check more closely. Chains of any length are followed as long as they improve results (version 2): a chain is only extended from a result that is kept, and it never revisits a node, so the computation ends.
- Worse bounds are dropped, direct or derived (version 3). Best and incomparable ones are kept, under every filter combination the site offers (so the fastest deterministic polynomial-space bound is kept even when a faster randomized one exists). A dropped direct result leaves the Details list but stays in the bound history; a derived bound never drops a direct one, because "include derived" can be unticked.
- **Overview tab** (the default view, decided 7 November 2026): shows the best non-quantum bounds obtained by any means, direct or derived, compared in O* form, except that two bounds are compared exactly (with only the constants their notations hide) when both are XP or pseudo-polynomial, the bounds the site shows exactly (against any other bound the O* forms decide, so $2^k n^{O(1)}$ still beats $n^{k+1}$) (bounds §4; version 13, 26 December 2026: in O* form He and Xu's $\tilde O(n^{3/2} W)$ beat Jin's $O(n + W^2 \log^4 W)$ for Knapsack, and Bellman's $O(nt)$ beat $\tilde O(n + t\sqrt{P})$, although both pairs are incomparable); the Details tab lists every kept result with filters. Bounds equal in O* form are equivalent; the earlier one is cited, by year, and all of them in case of a tie. A derived bound dates from its latest dated ingredient (the algorithm's paper and each reduction's paper). Undated (folklore) results, such as brute force, count as earliest (20 November 2026, with Max Cut's brute-force $O^*(2^n)$; until then they counted as latest): a folklore result drops a later result with the same bound that is no stronger, and is the one cited.

## 9a. Techniques (approved 18 November 2026)

A **technique** (`data/techniques/<id>.yaml`, schema §13) is a theorem that turns any algorithm of one form into an algorithm of another, such as Monotone Local Search (Fomin, Gaspers, Lokshtanov, Saurabh): an algorithm for the extension version in $c^k N^{O(1)}$ time gives $(2 - 1/c)^n N^{O(1)}$ randomized (Theorem 1) and $(2 - 1/c)^{n + o(n)} N^{O(1)}$ deterministic (Theorem 2).

Serge approved this on condition that a technique is applied **only when all its prerequisites are met**, for example that the input algorithm solves the extension version. So a technique lists every prerequisite, each with where its paper states it, and the engine checks each one for every input; validation rejects a technique that leaves one out or names one the engine cannot check. For Monotone Local Search (arXiv v1):

| Check | Prerequisite | What the engine checks |
|---|---|---|
| `subset-problem` | The problem is $\Phi$-Subset for an implicit set system with a universe of $n$ elements (Section 1). | The problem is in `applies_to`, with the reason (`setting`) and the symbols that are $n$ (`universe`) and $k$ (`budget`). |
| `extension` | The input algorithm solves $\Phi$-Extension with budget $k$ (Theorems 1 and 2). | The problem records why every algorithm for the listed version solves $\Phi$-Extension with the same $k$ (`extension`; for $\Pi$-Vertex Deletion: delete $X$, Section 1); the input is for that version's class (not a weighted version); it needs nothing beyond the instance (no `given` tree decomposition). |
| `single-exponential` | The input runs in time $c^k N^{O(1)}$ for a constant $c > 1$ (Theorems 1 and 2). | Its $O^*$ form is $c^{k + o(k)}$ with a constant $c \ge 1$ ($\omega$ at its published value): no factor in another parameter, none superpolynomial in $N$, nothing superexponential in $k$, no $2^{O(k)}$. |
| `error` | Theorem 1 covers deterministic inputs and randomized ones with one-sided or two-sided error (Remark 1, after Lemma 2.1); Theorem 2 needs a deterministic one. | Each rule lists the inputs it `accepts`. A Las Vegas input counts as one with one-sided error (below). A randomized input whose error is not recorded, or a result through a randomized reduction, is one of these kinds, so a rule that accepts both one-sided and two-sided error covers it (Serge, 18 November 2026). |
| `classical` | The theorems are about classical algorithms. | The input is not quantum. |

- **$c^{k + o(k)}$ and families** (Serge, 18 November 2026). An input in time $c^{k + o(k)} N^{O(1)}$ with $c \ge 1$ (a subexponential one has $c = 1$), or in time $(c + \delta)^k N^{O(1)}$ for every $\delta > 0$, runs in time $(c + \delta)^k N^{O(1)}$ for every $\delta > 0$; the theorem for each $c + \delta$ gives $(2 - 1/c + \delta)^n N^{O(1)}$ for every $\delta > 0$, written $O^*((b + \delta)^n)$ for every $\delta > 0$ with $b = 2 - 1/c$ rounded up (the family also absorbs Theorem 2's $2^{o(n)}$). For a subexponential input, $k \le n$ usually gives a better bound directly, which then beats the family.
- **Las Vegas inputs** (Serge, 18 November 2026). A Las Vegas algorithm stopped at twice its expected running time answers correctly with probability at least $1/2$ and otherwise says no (Markov's inequality), so it counts as a randomized algorithm with one-sided error. The chain says so, and the result is shown with one-sided error, as are results of Theorem 1 from deterministic or one-sided inputs (Remark 1); from two-sided inputs, two-sided.
- A technique is applied only once approved (`review`, rule 6), and at most once per chain.
- Each rule (theorem) gives one result: base $f(c)$ rounded up to four decimals (strictly, if the theorem has a $2^{o(n)}$ factor, which the rounding then absorbs). Its output is deterministic only if the rule says so and the input is; polynomial space is kept only if the rule says so (Theorem 2 needs an additional $2^{o(n)}$ space, Conclusion of arXiv v1).
- The result is derived: its chain ends with a technique step, it is dated by the later of the input and the technique's paper, and it inherits the input's flags (unverified, preprint, hypotheses). It is in the problem's `universe` symbol.
- A candidate (a kept result in the budget, for a listed problem) that fails a prerequisite is logged with the reason in `build/derived.json`.
- Results the paper states with the technique (e.g. Table 1 of Fomin et al.) stay as direct results.

## 9b. Time–space frontiers (version 7, 23 November 2026)

Approved by Serge on 23 November 2026, for problems where several algorithms trade time for exponential space (Bandwidth: $9.363^n$ in polynomial space, $5^n$ time with $2^n$ space, $4.83^n$ with $4^n$, $4.473^n$ time and space).

- **Space of a result.** Polynomial space is one class, with no finer detail. Exponential space has a bound in the bound language (schema §5, `properties.space.bound`); without one, it counts as equal to the running time, which always holds (an algorithm never uses more space than time). An unstated space usage is decided as before: exponential (space = time) if the algorithm or a subroutine uses an exponential-space technique such as memoization, dynamic programming over exponentially many states or inclusion–exclusion tables; otherwise polynomial, with a note why (CLAUDE.md).
- **Keeping (changes §9).** Among results in exponential space, a result drops another only if it is also at least as good in space, in O\* form. A slower algorithm that needs less space stays.
- **Frontier.** For each node and each parameter a bound is listed under (§7), among the results the Overview considers, the points that no other result beats in both time and space (up to O\*; polynomial space below every exponential bound; equal points grouped, the earliest cited). A frontier is shown only when it shows more than the polynomial-space filter: at least three points, or a point with a stated space bound below its time. It is exported as `frontier` in `build/derived.json`.
- **Continuous trade-offs.** A paper that states a family (for every $s$ in an interval, time $T(s)^n$ and space $S(s)^n$) is entered as up to four records, at space polynomial, $T^{1/4}$, $T^{1/2}$ and $T$: the value of $s$ is found numerically, both bases are rounded up at the stored precision (so each record remains an upper bound), a point is sampled only if the family reaches it, and coinciding points are entered once. Each record's note gives the family as stated (theorem, range of $s$) and how the point was sampled.

## 10. Not covered yet

- Transferring **lower bounds** (from A to B along a reduction from A to B). No lower bounds are entered in the pilot (schema Q5). Proposal: add this rule before the first lower bound is entered.
- **FPT-time parameterized reductions** and other reduction types: adding a type is high risk and needs Serge's approval (`polytime-counting` was approved on 21 November 2026, §2a).
- **Relations between parameters** (treewidth ≤ pathwidth, …) from HOPS: they will enter as constraints (§7) once agreed.

## Decisions (7 November 2026)

All seven were agreed as recommended:

- **R1** A1–A3 hold.
- **R2** `polytime-*` types need polynomial own time and polynomially many calls.
- **R3** A SERF transfers only subexponential statements.
- **R4** Composite parameters are kept and projected.
- **R5** Shared groups are free; "special case" is a counted step.
- **R6** Property inheritance as in §8.
- **R7** $T_R$ is kept in the stored exact form and simplified only for display.

Later the same day:

- **Overview tab**: shows the best non-quantum bound obtained by any means; equivalent bounds cite the earlier (by year), all on a tie (§9).
- **Long chains** (version 2): followed as long as they improve results; the ten-step limit is dropped (§9).
- **D2** (version 2): polynomial factors transfer in O\* form when the parameter map does not cover them (§2).
- **Projections** (version 2): every bound is projected through the constraints, not just composite derived ones (§7).
- **Beaten direct results** (version 3, 10 November 2026): dropped from the Details list like derived ones; they stay in the bound history (§9).
- **D1**: bounds compete within their parameters (implementation notes).

The questions as asked:

- **R1. Assumptions A1–A3.** Are parameter maps upper bounds, are stated bounds treated as monotone, and are results excluded or carried as in A3? *Recommend yes to all three.*
- **R2. Many calls.** Do `polytime-*` types require both polynomial own time **and** polynomially many calls? Reductions with exponentially many calls (branching into many instances of B) would then wait for a new, separately approved type. *Recommend yes (strict), adding an "exponential-time Turing" type when the first such reduction is needed.*
- **R3. SERF transfer.** Should a SERF transfer only subexponential statements, as in §5, never concrete bases? And can you confirm or correct the paraphrased SERF definition? *Recommend subexponential only.*
- **R4. Composite parameters.** Should derived bounds be kept in composite parameters (e.g. $n - k$), plus projected onto single parameters through the constraints? *Recommend yes.*
- **R5. Versions.** Shared groups are free (no chain step); "special case" via `generalises` is a step, shown in the chain and counted towards the three-step label. *Recommend this.*
- **R6. Property inheritance.** Is the table in §8 right? In particular: polynomial space through many sequential calls; and conditional hypotheses collected along the chain, dropping any implied by another. *Recommend the table as is.*
- **R7. Reduction time that dominates.** For the three agreed types this cannot happen under O*, since own time is polynomial. In the exact form, $T_R$ is kept as a term of the sum. Is that the treatment you want, or should the exact form drop $T_R$ when $f_B$'s exact form already dominates it? *Recommend keeping $T_R$ in the stored exact form and letting the comparator simplify for display.*

## Implementation notes (step 5b)

Code: `src/pear/derive.py`, run as `python -m pear derive` (writes `build/derived.json`: every kept result for the Details tab, and under `overview` what the Overview tab shows, per problem and node; CI runs it). Tests: `tests/test_derive.py`, one group per section above, on fictional data.

**Two choices agreed with Serge on 7 November 2026** (they change which bounds are derived or kept):

- **D1. Bounds compete within their parameters.** A derived bound is dropped only by a result whose parameters (the variables of its O* form) are a subset of its own. Composite parameters (§7, 20 November 2026) only change where a bound is listed; D1 still compares variables. This is how §7 ("the projection competes in 'by $n$'") and §9 fit together: without it, every projection would be dropped by the bound it was projected from. Since every bound is projected (§7), the bounds kept "by $n$" are the best bounds expressible in $n$. For example, with $k \le n$, $1.2^k$ gives $1.2^n$, which drops a derived $1.5^n$. The Overview still shows only $1.2^k$, which beats $1.2^n$. Each result's `beaten_by` list names every strictly better bound. **Decided 7 November 2026: yes.**
- **D2. Polynomial factors transfer in O\* form.** If the parameter map misses a variable of B's bound that only occurs in factors polynomial in N (e.g. the $n^3$ in $1.2^k n^3$), the O\* form ($1.2^k$) is transferred instead of nothing. This is sound because a polynomial-time reduction produces instances of polynomial size. A strict reading of §2 would transfer nothing. **Decided 7 November 2026: yes**; now part of §2.

**Choices that follow from the rules:**

- **Nodes** are version classes: the versions in a `shared_bounds` group form one node (§6). A result's chain never revisits a node, so cycles terminate.
- **Exact form** of a polynomial-time transfer: the terms of $T_R$, then $\text{calls} \cdot t$ for each term $t$ of $f_B(\varphi)$ (R7), under $O^*$ or $\tilde O$ if B's bound uses it, otherwise $O$.
- **Amplification** (§4): only calls to a randomized algorithm for B are amplified, by a factor $\log(\text{calls})$, and only when the number of calls is an expression, not a constant.
- **SERF** (§5): B's bound transfers when the comparator shows it is at least as good as $O^*(2^{\delta q})$ for every $\delta > 0$. This includes $2^{o(q)}$ and $2^{\sqrt q}$, not $1.01^q$. A derived SERF bound has polynomial space only if the reduction records polynomial space.
- **Keeping** (§9): the filters are those in DESIGN.md (deterministic, polynomial space, constructive, non-algebraic, Lean-verified, non-galactic, include derived) plus classical vs quantum and the set of hypotheses. A result, direct or derived (version 3), is dropped when another is at least as good in every filter, listed under the same parameters or fewer (D1), and either strictly better in O* form (comparing the O* forms, since polynomial factors do not count there; 21 November 2026; exactly when both bounds are XP or pseudo-polynomial, version 13), or equal in O* form, at least as good in exact form, and *earlier*. Equal in O* form and the same year counts as earlier only for the same algorithm by a shorter route, so different papers from the same year are all kept for citation. A derived result never drops a direct one. Dropped direct results are listed under `superseded` in `build/derived.json`, with the results that beat them, for the bound history (version 3, 10 November 2026; until then direct results were never dropped).
- **Projections** (§7) apply to every bound, direct or derived. They remove subtracted terms (all variables are nonnegative), then substitute every variable through the constraints onto any single parameter they reach. A projection is kept only if the comparator proves it is implied by the original. It is a chain step of kind `projection` that does not count towards the chain length. Projections are not projected again, because constraints are closed transitively.
- **Unverified papers and given inputs** (8 November 2026): a result whose chain cites a paper marked `unverified` is tagged and left out of the Overview, and it never drops a verified result (it counts as a filter dimension). The engine also lists, per problem and parameter, the unverified results that no Overview result beats, matches or ties with, together with the Overview results each one beats (`overview_optional` in derived.json); the site uses this list for the reader's toggle (12 November 2026). A Lean-proved result with a checked statement (`formal.statement_checked`) is not tagged unverified, even if its paper is (12 November 2026). A result that `uses` other results is tagged unverified if any of them is, inherits their hypotheses, and is not used if any of them is excluded under A3 (13 November 2026). A `given` input (a tree decomposition) is carried along the chain as a flag.
- **Lean-verified** means every step is `proved` with prover Lean. The `formal` status is the weakest along the chain. A proof whose running time holds in another cost model (non-uniform programs counting operations; `formal.model`) counts as `proved` (Serge, 24 December 2026).
- **Variants** (schema §6) are used as reductions of their own, between the variant's problems and versions, cited as `<reduction>~<variant>`, with the variant's note shown in the chain. A derived bound through a variant dates from the later of the reduction's and the variant's papers. Variants written by the site are used only once approved, and flagged.
- **Parameters of a general version** are substituted in the special case only through a `parameter_map` on `generalises` (§6, version 6); without one, a bound transfers unchanged.
