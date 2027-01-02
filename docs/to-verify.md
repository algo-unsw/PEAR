# What still needs reading or checking

Generated from `data/` by `python -m pear verify-list`; do not edit by hand (a test checks that this file matches the data). Kept at Serge's request of 22 November 2026: results entered from abstracts or titles are approved, but their papers still have to be read.

Papers we tried and failed to read, and that have no record yet, are listed in the research notes (`unreachable/` ledger), not here.


## 1. Entered from an abstract or title only (9)

Read the paper; record the theorem; check the bound, the problem version, randomness and space; drop the `TODO(verify)` markers.

| Record | Based on | Paper | Approval |
| --- | --- | --- | --- |
| `directed-feedback-vertex-set--n--razgon-2007` | title | Computing Minimum Directed Feedback Vertex Set in O*(1.9977^n) ([Theoretical Computer Science, 10th Italian Conference (ICTCS 2007), World Scientific, pp. 70–81](https://doi.org/10.1142/9789812770998_0010)) | approved 2026-11-22 |
| `hamiltonian-cycle--n--bax-1993` | abstract | Inclusion and exclusion algorithm for the Hamiltonian path problem ([Information Processing Letters 47(4), pp. 203–207](https://doi.org/10.1016/0020-0190(93)90033-6)) | not yet approved |
| `integer-linear-programming--n--kannan-1987` | abstract | Minkowski's Convex Body Theorem and Integer Programming ([Mathematics of Operations Research 12(3), pp. 415–440](https://doi.org/10.1287/moor.12.3.415)) | not yet approved |
| `l21-labelling--n--junosza-szaniawski-rzazewski-2011-wg` | abstract | Determining L(2,1)-Span in Polynomial Space ([arXiv:1104.4506v1](https://arxiv.org/abs/1104.4506v1); [Graph-Theoretic Concepts in Computer Science (WG 2012), LNCS 7551, pp. 126–137](https://doi.org/10.1007/978-3-642-34611-8_15); [Discrete Applied Mathematics 161(13–14), pp. 2052–2061](https://doi.org/10.1016/j.dam.2013.03.027)) | approved 2027-01-01 |
| `maximum-agreement-forest--k--chen-fan-wang-2015-rspr` | abstract | Faster exact computation of rSPR distance ([Journal of Combinatorial Optimization 29(3), pp. 605–635](https://doi.org/10.1007/s10878-013-9695-8)) | not yet approved |
| `shortest-vector-problem--n--gao-feng-hu-2026-bdgl` | abstract | Discrete Gaussian Sampling Meets BDGL Decoding: Solving the Shortest Vector Problem in 2^{0.5596n+o(n)} Time ([Cryptology ePrint Archive, Paper 2026/1844](https://eprint.iacr.org/2026/1844)) | not yet approved |
| `shortest-vector-problem--n--gao-feng-hu-2026-superlattices` | abstract | Solving the Shortest Vector Problem in 2^{0.7314n+o(n)} Time via Discrete Gaussian Sampling on Superlattices ([Cryptology ePrint Archive, Paper 2026/1587](https://eprint.iacr.org/2026/1587)) | not yet approved |
| `convex-recoloring` (complexity.source) | abstract | Quadratic Kernelization for Convex Recoloring of Trees ([13th Annual International Computing and Combinatorics Conference (COCOON 2007), LNCS, pp. 86–96](https://doi.org/10.1007/978-3-540-73545-8_11); [Algorithmica 61(2), pp. 362–388](https://doi.org/10.1007/s00453-010-9404-2)) | not yet approved |
| `permutation-pattern-matching` (complexity.source) | abstract | Faster Exponential Algorithm for Permutation Pattern Matching ([arXiv:2108.11475v1](https://arxiv.org/abs/2108.11475v1); [Symposium on Simplicity in Algorithms (SOSA 2022), pp. 279–284](https://doi.org/10.1137/1.9781611977066.21)) | not yet approved |

## 2. Entered on Serge's confirmation, paper not read (0)

None.

## 3. Marked unverified (36)

Shown in Details only, never in the Overview.

- algorithm `clique--n--anthropic-2026-theorem-1`
- algorithm `directed-feedback-vertex-set--k--chen-liu-lu-osullivan-razgon-2008-dagstuhl`
- algorithm `dominating-set--n--anthropic-2026-theorem-1`
- algorithm `feedback-vertex-set--k--kociumaka-pilipczuk-2014-arxiv`
- algorithm `independent-set--n--anthropic-2026-theorem-1`
- algorithm `sharp-3-coloring--n--anthropic-2026-theorem-1`
- algorithm `sharp-4-coloring--n--anthropic-2026-theorem-1`
- algorithm `sharp-dominating-set--n--anthropic-2026-theorem-1`
- algorithm `sharp-independent-set--n--anthropic-2026-theorem-1`
- algorithm `vertex-cover--n--anthropic-2026-theorem-1`
- paper `anthropic-2026-eth`: A $2^{o(n)}$ Time Algorithm for 3-SAT
- paper `bhattacharjee-2026`: Subexponential Weighted Counting and Exact Optimisation
- paper `claude-2026-clique-counting`: Counting Cliques Faster than One Matrix Product, if $\omega > 2$
- paper `gajjala-2026`: Bounds on the exponent of exact planar k-means
- paper `gao-hu-2026-cvp`: Breaking the $2^n$ Barrier for the Closest Vector Problem
- paper `gaspers-2026-pathwidth`: Path Decompositions of Sparse Graphs via Gaussian Sweeps and Faster Exponential Algorithms
- paper `gaspers-2026`: Monotone Local Search with Sample-Dependent Running Times
- paper `kloks-2012`: A Note on Triangle Partitions
- paper `koana-kumabe-2026-chordal`: A Single-Exponential Algorithm for Chordal Vertex Deletion
- paper `koana-kumabe-2026-multicut`: A single-exponential algorithm for Edge Multicut
- paper `kundu-panolan-saurabh-xue-zehavi-2026`: Reverse Reductions: From Faster SAT to Subexponential Algorithms
- paper `liu-2026-subset-sum-counting`: Exact Subset Sum Counting
- paper `liu-tian-xiao-2026-copath-tw`: Deterministic Single Exponential Time Algorithms for Co-Path Packing and Co-Path Set Parameterized by Treewidth
- paper `majdoddin-2026`: Lowered crossover points of Anthropic's subexponential 3-SAT algorithm
- paper `meijer-2023`: 3-coloring in Time $O^*(1.3217^n)$
- paper `mundhra-2026`: Subexponential Parameterized Algorithms and Polynomial Kernels for Graph Deletion Problems
- paper `openai-2026-eth`: The Exponential Time Hypothesis is False
- paper `pratt-2026`: Breaking the 2^n barrier for graph k-coloring
- paper `robson-2001`: Finding a maximum independent set in time $O(2^{n/4})$
- paper `scheffler-1994`: A Practical Linear Time Algorithm for Disjoint Paths in Graphs with Bounded Tree-width
- paper `song-zhang-2026-ilp`: Faster Integer Linear Programming
- paper `sukruth-2026`: Subexponential parameterized algorithms from the claimed refutation of ETH
- paper `tsur-2026-copath`: Subexponential parameterized algorithms for graph modification problems
- paper `wu-wang-2026`: Counting Feedback Vertex Sets of All Sizes in Subexponential Time, Conditionally
- paper `yamano-shibuya-2026`: Faster Exact Algorithms for 3- and 4-Coloring: Deterministic Improvements and Further Randomized Speedups
- paper `zamir-2026`: k-Coloring is Faster than Computing the Chromatic Number

## 4. `TODO(verify)` markers (129)

| Record | Field | Text |
| --- | --- | --- |
| `3-hitting-set--n--fomin-gaspers-lokshtanov-saurabh-2015-weighted` | `source.editor_note` | TODO(verify): the J. ACM version of the table. |
| `b-coloring--n--panolan-philip-saurabh-2015-decision` | `source.editor_note` | TODO(verify): store the stated form once the bound language has binomial coefficients. |
| `balanced-biclique--k--folklore` | `source.editor_note` | TODO(verify): Serge to approve this XP baseline. |
| `balanced-biclique--n--binkele-raible-fernau-gaspers-2010` | `source.editor_note` | Statement and page numbers from the authors' preprint (submitted to Elsevier, 25 October 2010) at the URL; TODO(verify) that they match the published version. |
| `bicluster-editing--k--tsur-2019-bicluster` | `source.editor_note` | TODO(verify): the IPL 2021 version (reported elsewhere as $O^*(2.636^k)$) and Tsur's later $O^*(2.22^k)$ (Theoretical Computer Science 953, 2023, doi 10.1016/j.tcs.2023.113796) were not read. |
| `capacitated-dominating-set--tcw--ganian-kim-szeider-2015` | `source.editor_note` | …e of width at most twice the optimum, removes this condition, but its running time is not included in the stated bound (TODO(verify)). |
| `clique-width--tw--espelage-gurski-wanke-2001` | `source.editor_note` | Linear time is meant for a fixed tree-width bound; the paper gives no explicit function $f$ (TODO(verify) that the algorithm is uniform in the tree-width, as $f(tw) \cdot n$ claims). |
| `closest-vector-problem--n--reis-rothvoss-2023-linf` | `source.editor_note` | TODO(verify): Theorem 5 asks for a separation oracle; for irrational $p$-th roots the oracle is approximate, and the paper does not discuss weak oracles. |
| `closest-vector-problem--n--reis-rothvoss-2023` | `source.editor_note` | TODO(verify): Theorem 5 asks for a separation oracle; for irrational $p$-th roots the oracle is approximate, and the paper does not discuss weak oracles. |
| `cluster-deletion--nd--italiano-konstantinidis-papadopoulos-2025` | `properties.space.editor_note` | TODO(verify) |
| `cluster-vertex-deletion--n--tsur-2019-cvd` | `source.editor_note` | TODO(verify): Serge to say whether this monotone-local-search application should instead come from the technique (add Cluster Vertex Deletion to its applies_to), and whether to read it as deterministic or randomized. |
| `cluster-vertex-deletion--tw--sau-souza-2020` | `source.editor_note` | TODO(verify): the hidden constant in $O(tw)$ is not explicit. |
| `correlation-clustering--n--folklore-inclusion-exclusion` | `source.editor_note` | TODO(verify): Serge to check this site-written argument. |
| `correlation-clustering--n--folklore-subset-dp` | `source.editor_note` | TODO(verify): Serge to check this site-written argument. |
| `crossing-number--k--lokshtanov-panolan-saurabh-2025` | `source.editor_note` | TODO(verify): deterministic. |
| `densest-k-subgraph--nd--hanaka-2022` | `properties.space.editor_note` | TODO(verify): the space of the IQP algorithm. |
| `directed-feedback-vertex-set--n--fernau-raible-2007-max-degree-3` | `source.editor_note` | TODO(verify): the WALCOM 2008 version (closed) was not opened; check whether it states Corollary 3 too (Zotero). |
| `directed-feedback-vertex-set--n--fernau-raible-2007-planar` | `source.editor_note` | TODO(verify): the WALCOM 2008 version (closed) was not opened; check whether it states Corollary 3 too (Zotero). |
| `domatic-number--n--nederlof-van-rooij-van-dijk-2014-polyspace` | `source.editor_note` | TODO(verify): first published at CIAC 2010 (van Rooij, LNCS 6078); that version was not read. |
| `edge-dominating-set--pw--van-rooij-2011` | `source.editor_note` | TODO(verify): proved_for. |
| `feedback-arc-set--m--fernau-raible-2007-max-degree-3` | `source.editor_note` | TODO(verify): the WALCOM 2008 version (closed) was not opened; check whether it states Theorem 4 too (Zotero). |
| `firefighter--nb--cygan-fomin-van-leeuwen-2011` | `source.editor_note` | The JCSS author copy states it for budget $b$ as $O((2^{b+1} - 1)^{k+b-1} n)$ (Corollary 3.6), which is $O(3^k n)$ for $b = 1$; exponent read from a PDF-to-text extraction (TODO(verify) the exact typeset form). |
| `graph-genus--g--kawarabayashi-mohar-reed-2008` | `properties.space.editor_note` | TODO(verify). |
| `graph-homomorphism--n-tw-h--fomin-heggernes-kratsch-2005` | `source.editor_note` | TODO(verify): compare with the FCT 2005 version. |
| `graph-motif--vc--bonnet-sikora-2015` | `source.editor_note` | TODO(verify): whether the DAM 2017 version, or Das, Enduri, Misra and Reddy (CALDAM 2017), improves the bound. |
| `group-steiner-tree--g--misra-philip-raman-saurabh-sikdar-2009` | `source.editor_note` | Stated for pairwise vertex-disjoint groups; the reduction does not use disjointness (TODO(verify)). |
| `group-steiner-tree--n-g--hajiaghayi-mittal-2026` | `source.editor_note` | TODO(verify): Serge to check the remark that the bound holds for every $g$. |
| `hamiltonian-cycle--n--cygan-kratsch-nederlof-2013-max-degree-3` | `source.editor_note` | TODO(verify): the numbering in the STOC 2013 and JACM 2018 versions. |
| `hamiltonian-cycle--n--xiao-nagamochi-2016-max-degree-3` | `source.editor_note` | TODO(verify): the theorem number in the Algorithmica 2016 version. |
| `independent-dominating-set--n--bourgeois-escoffier-paschos-2009` | `source.editor_note` | TODO(verify): the statement in the journal version (DAM 2013), not opened. |
| `independent-set--n--xiao-nagamochi-2013-max-degree-3` | `source.editor_note` | Read in Kyoto University Technical Report 2012-002 (8 May 2012), 27 November 2026; the TCS 2013 version was not read (TODO(verify): its theorem number and constant; a later paper, arXiv 2205.08022, cites the journal bound as $O^*(1.083506^n… |
| `independent-set--n--xiao-nagamochi-2017-max-degree-4` | `source.editor_note` | … Report 2013-002 (8 April 2013), 27 November 2026; the Journal of Combinatorial Optimization 2017 version was not read (TODO(verify): its theorem number and constant; arXiv 2205.08022 cites the journal bound as $O^*(1.137595^n)$). |
| `integer-linear-programming--n--reis-rothvoss-2023` | `properties.space.editor_note` | TODO(verify) by Serge. |
| `k-cut--n--lokshtanov-saurabh-surianarayanan-2023` | `properties.space.editor_note` | TODO(verify). |
| `k-cut--n--lokshtanov-saurabh-surianarayanan-2023` | `source.editor_note` | The paper does not say explicitly whether the whole algorithm is deterministic; TODO(verify). |
| `k-cut--n-w--lokshtanov-saurabh-surianarayanan-2023` | `properties.space.editor_note` | TODO(verify). |
| `k-cut--s--cygan-komosa-lokshtanov-2018` | `source.editor_note` | Improves $2^{O(k^2 \log k)}$ of Chitnis et al. Determinism: the Minimum Bisection algorithm of the same paper is derandomized (Section 4); TODO(verify) the same for Steiner Cut. |
| `k-cut--s-k--lokshtanov-saurabh-surianarayanan-2020` | `source.editor_note` | Theorem 1.2 is not stated as randomized, unlike the approximation scheme of Theorem 1.1; TODO(verify). |
| `k-path-vertex-cover--k--cerveny-suchy-2021-d-3` | `source.editor_note` | TODO(verify): the WG 2023 version was not opened (paywalled); its numbers may differ. |
| `k-path-vertex-cover--k--cerveny-suchy-2021-d-4` | `source.editor_note` | TODO(verify): the WG 2023 version was not opened (paywalled); its numbers may differ. |
| `k-path-vertex-cover--k--cerveny-suchy-2021-d-5` | `source.editor_note` | TODO(verify): the WG 2023 version was not opened (paywalled); its numbers may differ. |
| `k-path-vertex-cover--k--cerveny-suchy-2021-d-6` | `source.editor_note` | TODO(verify): the WG 2023 version was not opened (paywalled); its numbers may differ. |
| `k-path-vertex-cover--k--cerveny-suchy-2021-d-7` | `source.editor_note` | TODO(verify): the WG 2023 version was not opened (paywalled); its numbers may differ. |
| `k-path-vertex-cover--k--cerveny-suchy-2021-d-8` | `source.editor_note` | TODO(verify): the WG 2023 version was not opened (paywalled); its numbers may differ. |
| `l21-labelling--n--junosza-szaniawski-rzazewski-2011-wg` | `source.editor_note` | TODO(verify): theorem number and that the algorithm is deterministic (the abstract does not mention randomization), in the WG 2012 or the Discrete Applied Mathematics 2013 version. |
| `matching-cut--k--aravind-saxena-2021` | `source.editor_note` | …s et al.) is stated as a construction with a running time and no error probability, so it is recorded as deterministic (TODO(verify)). |
| `matching-cut--n--komusiewicz-kratsch-le-2018-2` | `properties.space.editor_note` | TODO(verify) the space of Liu's algorithm. |
| `matching-cut--nd--aravind-kalyanasundaram-kare-2017` | `properties.space.editor_note` | TODO(verify). |
| `max-internal-spanning-tree--k--fernau-gaspers-raible-2008-max-degree-3` | `source.editor_note` | The Algorithmica version improves the analysis (author copy: $O(1.8612^n)$, Theorem 6, as recorded by serge-02; not re-read here: TODO(verify) its statement before adding a `journal-author-copy` statement). |
| `max-internal-spanning-tree--n--fernau-gaspers-raible-2008-max-degree-3` | `source.editor_note` | The Algorithmica version improves the analysis (author copy: $O(1.8612^n)$, Theorem 6, as recorded by serge-02; not re-read here: TODO(verify) its statement before adding a `journal-author-copy` statement). |
| `maximum-coverage--n--folklore` | `source.editor_note` | Written by the site from the standard argument; TODO(verify) by Serge. |
| `maximum-planar-subgraph--s--lokshtanov-panolan-saurabh-2025` | `source.editor_note` | TODO(verify): the result is attributed to Jansen, Lokshtanov and Saurabh (SODA 2014), whose statement for edge deletion was not checked here (the author copy URL redirects to another host); cite JLS directly once checked. |
| `metric-dimension--k--folklore` | `source.editor_note` | TODO(verify): Serge to approve this XP baseline. |
| `minimum-bisection--tw--eiben-lokshtanov-mouawad-2019` | `source.editor_note` | Uses the deterministic $O((nD)^{1.864})$ bounded monotone (min,+)-convolution of Chan and Lewenstein (Theorem 3.1); TODO(verify) whether that subroutine should be tagged algebraic. |
| `minimum-fill-in--n--fomin-villanger-2008` | `source.editor_note` | TODO(verify): no separate proof is given. |
| `minimum-linear-arrangement--p--gutin-rafiey-szeider-2005` | `source.editor_note` | A corrigendum appeared in Theory of Computing Systems 53(4), 2013; it was not read (TODO(verify) whether it affects Theorem 3.7). |
| `minimum-path-cover--tw--foucaud-majumder-momke-2025-det` | `source.editor_note` | TODO(verify): whether this is in the CALDAM 2025 version. |
| `minimum-path-cover--tw--foucaud-majumder-momke-2025` | `source.editor_note` | TODO(verify): whether this result is in the CALDAM 2025 version, whose title mentions only Path Cover. |
| `nae-sat--n--liu-2018` | `properties.space.editor_note` | TODO(verify): whether the covering code is enumerated block by block or stored. |
| `paired-domination--n--andreev-bliznets-kundu-saurabh-tripathi-verma-2024` | `properties.space.editor_note` | TODO(verify): that the enumeration it calls uses polynomial space. |
| `planar-vertex-deletion--k--jansen-lokshtanov-saurabh-2014` | `source.editor_note` | TODO(verify): Serge to confirm the theorem number and that the result is deterministic. |
| `planar-vertex-deletion--tw--jansen-lokshtanov-saurabh-2014` | `source.editor_note` | TODO(verify): Serge to confirm the theorem number and that the algorithm returns a solution (it is used as a subroutine of the construction algorithm of Theorem 4). |
| `point-line-cover--n--fomin-peng-saurabh-2026-rational` | `source.editor_note` | TODO(verify): the rectangular bound is cited, not read. |
| `power-dominating-set--k--folklore` | `source.editor_note` | TODO(verify): Serge to approve this XP baseline. |
| `proportional-approval-voting--k--folklore` | `source.editor_note` | TODO(verify): Serge to approve this XP baseline. |
| `red-blue-dominating-set--n--van-rooij-2011-exp` | `source.editor_note` | TODO(verify): proved_for, as for red-blue-dominating-set--n--van-rooij-2011. |
| `red-blue-dominating-set--n--van-rooij-2011` | `source.editor_note` | TODO(verify): proved_for; the thesis says "solves Red-Blue Dominating Set". |
| `s-club--ce--hartung-komusiewicz-nichterlein-2012` | `source.editor_note` | TODO(verify): whether a minimum cluster editing set must be given or computed (the kernel of Theorem 2 is computed in $O(n + m)$ time). |
| `s-club--k--schafer-komusiewicz-moser-2012` | `source.editor_note` | …xt extracted from the theorem statement reads "$O((k-2)^k \cdot k! \cdot kn + nm)$", which may have lost a superscript (TODO(verify): the polynomial factor in Theorem 4). |
| `s-club--vc--hartung-komusiewicz-nichterlein-2012` | `properties.space.editor_note` | TODO(verify): read the proof of Theorem 5. |
| `sat--db-qhorn--ramanujan-saurabh-2013` | `source.editor_note` | Read in the LaTeX source of the current arXiv version of 1304.7505; the numbers Theorem 6 and Corollary 1 come from the rendered PDF as reported by a fetch, TODO(verify). |
| `sat--sb-forest--gaspers-szeider-2012-treewidth` | `source.editor_note` | TODO(verify): that the function of $k$ is computable (needed for the meaning of $f$ in PEAR). |
| `set-packing--k--zehavi-2015` | `properties.space.editor_note` | TODO(verify) by Serge. |
| `sharp-3-coloring--n--furer-kasiviswanathan-2005` | `properties.space.editor_note` | TODO(verify) by Serge. |
| `sharp-3-sat--sb-forest--gaspers-szeider-2012-treewidth` | `source.editor_note` | TODO(verify): that the function of $k$ is computable. |
| `sharp-independent-set--n--junosza-szaniawski-tuczynski-2015-max-degree-3` | `source.editor_note` | TODO(verify): whether it has been published. |
| `sparsest-cut--tw--javadi-nikabadi-2019` | `source.editor_note` | TODO(verify): the join-node recurrence as printed in arXiv v2 reads $A_j$ twice where one would expect the tables of both children. |
| `subgraph-isomorphism--k-tw--fomin-lokshtanov-raman-2009` | `source.editor_note` | TODO(verify): read Theorem 1 in the PDF (only read through a text extraction). |
| `subset-feedback-vertex-set--n--fomin-heggernes-kratsch-papadopoulos-villanger-2012` | `properties.space.editor_note` | TODO(verify) by Serge. |
| `subset-feedback-vertex-set--tw--jacob-et-al-2021` | `source.editor_note` | TODO(verify): whether a decomposition must be given; it is recorded as given. |
| `subset-sum--t--jin-vyas-williams-2021-deterministic` | `source.editor_note` | TODO(verify): the theorem number in the SODA 2021 version. |
| `subset-sum--t--jin-vyas-williams-2021` | `source.editor_note` | TODO(verify): the theorem number in the SODA 2021 version. |
| `total-dominating-set--n--van-rooij-2011` | `source.editor_note` | TODO(verify): proved_for; the thesis says "solves Total Dominating Set". |
| `tournament-fixing--s--liu-peng-xiao-2026` | `properties.space.editor_note` | Not stated; TODO(verify): the proof was not read, polynomial space is a guess. |
| `treewidth--n--van-der-zanden-2026` | `source.editor_note` | Constructive in that the Bouchitté–Todinca dynamic programme yields a decomposition (TODO(verify)). |
| `pulleyblank-1981` | `versions.report.editor_note` | Report, Institut für Ökonometrie und Operations Research, Universität Bonn (TODO(verify): report number) |
| `bicluster-editing` | `complexity.source.editor_note` | TODO(verify): the cited hardness papers not read. |
| `book-embedding` | `complexity.source.editor_note` | TODO(verify): Serge to choose whether to cite Chung–Leighton–Rosenberg directly (no open copy checked; it would need three attestations); Wikipedia's choice of source was not checked. |
| `chordal-vertex-deletion` | `complexity.source.editor_note` | TODO(verify): Serge to choose whether to cite Krishnamoorthy–Deo or Lewis–Yannakakis directly (no open copy checked; Wikipedia's choice not checked). |
| `cluster-deletion` | `complexity.source.editor_note` | TODO(verify): no open copy of Shamir–Sharan–Tsur was found. |
| `cluster-editing` | `complexity.source.editor_note` | TODO(verify): no open copy of Shamir–Sharan–Tsur was found (academia.edu copies need a login). |
| `cluster-vertex-deletion` | `complexity.source.editor_note` | TODO(verify): Serge to choose between this folklore reduction and a citation of Lewis–Yannakakis (no open copy found; only two attesting sites checked). |
| `cograph-deletion` | `complexity.source.editor_note` | TODO(verify): those papers not read. |
| `cograph-editing` | `complexity.source.editor_note` | TODO(verify): those papers not read. |
| `connected-feedback-vertex-set` | `complexity.source.editor_note` | TODO(verify): Wikipedia has no page on the problem; no classic source was checked. |
| `defective-coloring` | `complexity.source.editor_note` | TODO(verify) which source to cite. |
| `directed-feedback-vertex-set` | `complexity.source.editor_note` | TODO(verify): the Wikipedia page and the IIT Guwahati note were returned by a web search on 20 November 2026 (and the note is cited for Feedback Node Set in feedback-vertex-set.yaml) but could not be opened in this session. |
| `directed-multiway-cut` | `complexity.source.editor_note` | TODO(verify): whether the original states it for vertex or edge deletion. |
| `edge-bipartization` | `complexity.source.editor_note` | TODO(verify): Serge to choose a classic citation (no Wikipedia article on this problem was found). |
| `feedback-arc-set-in-tournaments` | `complexity.source.editor_note` | …t al. (arXiv:0907.2165v2, Section 1) also attribute the result to Alon (SIAM J. Discrete Math. 2006) and Charbit et al. TODO(verify): Wikipedia's choice of source (Alon 2006, Charbit et al. 2007, or both) could not be checked (page fetches … |
| `feedback-arc-set` | `complexity.source.editor_note` | TODO(verify): the Wikipedia and MathWorld pages were returned by a web search for Karp's 21 problems and feedback arc set on 20 November 2026 but could not be opened (page fetches were blocked); the third source (Bessy et al., arXiv:0907.21… |
| `graph-burning` | `complexity.source.editor_note` | No Wikipedia article on the problem was found (TODO(verify)). |
| `graph-homomorphism` | `complexity.source.editor_note` | TODO(verify): which source to cite. |
| `graph-motif` | `complexity.source.editor_note` | TODO(verify): Serge to say whether Lacroix et al. (not opened) should be cited instead. |
| `grundy-coloring` | `complexity.source.editor_note` | The journal paper was not opened: Unpaywall reports an open copy, but no URL for it was found by search, so it is in the unreachable ledger (TODO(verify): read it and replace the attestations by its statement). |
| `induced-biclique` | `complexity.source.editor_note` | TODO(verify): add a paper file yannakakis-1978 with three attestations (Wikipedia could not be fetched). |
| `integer-linear-programming` | `shared_bounds[0].editor_note` | The decision version asks whether the maximum is at least $v$ (or unbounded); conversely, binary search on $v$ finds a finite maximum, whose encoding length is polynomial in the input (Papadimitriou, J. ACM 1981; not read, TODO(verify)). |
| `interval-vertex-deletion` | `complexity.source.editor_note` | TODO(verify): Lewis and Yannakakis (J. Comput. Syst. Sci. 20(2), 1980) not read. |
| `line-distortion` | `complexity.source.editor_note` | TODO(verify): NP-hardness of the unweighted version (Bădoiu et al.) not read. |
| `max-bisection` | `complexity.source.editor_note` | TODO(verify): Wikipedia's choice of source could not be checked (the page could not be fetched). |
| `maximum-common-subgraph` | `complexity.source.editor_note` | TODO(verify): switch to garey-johnson-1979 with three attestations. |
| `minimum-bisection` | `complexity.source.editor_note` | TODO(verify): Wikipedia's choice of source could not be checked (the page could not be fetched). |
| `minimum-equivalent-digraph` | `complexity.source.editor_note` | TODO(verify): no open copy of Aho–Garey–Ullman was found. |
| `minimum-path-cover` | `complexity.source.editor_note` | TODO(verify): no paper file for Hamiltonian Path's NP-completeness (Garey and Johnson GT39) is linked here. |
| `multicut` | `complexity.source.editor_note` | TODO(verify): Wikipedia's choice of source could not be checked. |
| `multiway-cut` | `complexity.source.editor_note` | TODO(verify): Wikipedia's choice of source could not be checked. |
| `nae-sat` | `complexity.source.editor_note` | TODO(verify): which source it is. |
| `odd-cycle-transversal` | `complexity.source.editor_note` | TODO(verify): Serge to confirm the citation choice. |
| `paired-domination` | `complexity.source.editor_note` | TODO(verify): Wikipedia's choice of source (Wikipedia was not fetched). |
| `partition-into-triangles` | `complexity.source.editor_note` | TODO(verify): Wikipedia's choice of source (Wikipedia was not fetched). |
| `planar-vertex-deletion` | `complexity.source.editor_note` | TODO(verify): Serge to choose whether to cite Lewis–Yannakakis directly (no open copy checked here; it would need three attestations) or this paper; no Wikipedia article on the problem was checked for its choice of source. |
| `proper-interval-completion` | `complexity.source.editor_note` | TODO(verify): Yannakakis's paper not read for this problem. |
| `qbf` | `complexity.source.editor_note` | TODO(verify): whether to cite the original or the textbook. |
| `sharp-directed-hamiltonian-cycle` | `complexity.source.editor_note` | TODO(verify): a source for #P-completeness. |
| `sharp-independent-set` | `complexity.source.editor_note` | TODO(verify): add a paper file provan-ball-1983 with three attestations that cite it, or cite valiant-1979 as Wikipedia does (Wikipedia was not checked). |
| `subgraph-isomorphism` | `complexity.source.editor_note` | TODO(verify): switch to cook-1971 with a third independent attestation. |
| `target-set-selection` | `complexity.source.editor_note` | TODO(verify): Serge to choose the source to cite (Chen, SIAM J. Discrete Math. 2009, or Centeno et al., Theoret. Comput. Sci. 2011; neither opened here); no Wikipedia article on the problem was found. |
| `treedepth` | `complexity.source.editor_note` | Wikipedia and Kobayashi and Tamaki give the report number as CS-88-13, Trimble as CS 88-16 (TODO(verify)). |
| `trivially-perfect-completion` | `complexity.source.editor_note` | TODO(verify): Yannakakis's paper not read. |

## 5. Classic results accepted from attestations (100)

Rule 2 accepts these without reading the paper (at least three independent sources each). Listed for completeness.

- `dominating-set--n--iwata-2011-exp`: 3 attestations; A Faster Algorithm for Dominating Set Analyzed by the Potential Method ([Parameterized and Exact Computation (IPEC 2011), LNCS 7112, pp. 41–54](https://doi.org/10.1007/978-3-642-28050-4_4))
- `dominating-set--n--iwata-2011`: 3 attestations; A Faster Algorithm for Dominating Set Analyzed by the Potential Method ([Parameterized and Exact Computation (IPEC 2011), LNCS 7112, pp. 41–54](https://doi.org/10.1007/978-3-642-28050-4_4))
- `hamiltonian-cycle--n--bellman-1962`: 3 attestations; Dynamic Programming Treatment of the Travelling Salesman Problem ([Journal of the ACM 9(1), pp. 61–63](https://doi.org/10.1145/321105.321111))
- `hamiltonian-cycle--n--held-karp-1962`: 3 attestations; A Dynamic Programming Approach to Sequencing Problems ([Journal of the Society for Industrial and Applied Mathematics 10(1), pp. 196–210](https://doi.org/10.1137/0110015))
- `hamiltonian-cycle--n--karp-1982`: 3 attestations; Dynamic programming meets the principle of inclusion and exclusion ([Operations Research Letters 1(2), pp. 49–51](https://doi.org/10.1016/0167-6377(82)90044-X))
- `independent-set--n--robson-1986`: 3 attestations; Algorithms for Maximum Independent Sets ([Journal of Algorithms 7(3), pp. 425–440](https://doi.org/10.1016/0196-6774(86)90032-5))
- `independent-set--n--tarjan-trojanowski-1977`: 3 attestations; Finding a Maximum Independent Set (Stanford University, Computer Science Department, Technical Report STAN-CS-76-550 (June 1976); [SIAM Journal on Computing 6(3), pp. 537–546](https://doi.org/10.1137/0206038))
- `permanent--n--ryser-1963`: 4 attestations; Combinatorial Mathematics (Carus Mathematical Monographs 14, Mathematical Association of America)
- `steiner-tree--t--dreyfus-wagner-1971`: 4 attestations; The Steiner problem in graphs ([Networks 1(3), pp. 195–207](https://doi.org/10.1002/net.3230010302))
- `subset-sum--n--horowitz-sahni-1974`: 3 attestations; Computing Partitions with Applications to the Knapsack Problem ([Journal of the ACM 21(2), pp. 277–292](https://doi.org/10.1145/321812.321823))
- `subset-sum--n--schroeppel-shamir-1981`: 4 attestations; A T = O(2^{n/2}), S = O(2^{n/4}) Algorithm for Certain NP-Complete Problems ([SIAM Journal on Computing 10(3), pp. 456–464](https://doi.org/10.1137/0210033))
- `travelling-salesperson--n--held-karp-1962`: 3 attestations; A Dynamic Programming Approach to Sequencing Problems ([Journal of the Society for Industrial and Applied Mathematics 10(1), pp. 196–210](https://doi.org/10.1137/0110015))
- `vertex-cover--k--chen-kanj-xia-2006`: 3 attestations; Improved Parameterized Upper Bounds for Vertex Cover ([Mathematical Foundations of Computer Science 2006 (MFCS 2006), LNCS 4162, pp. 238–249](https://doi.org/10.1007/11821069_21); [Theoretical Computer Science 411(40–42), pp. 3736–3756](https://doi.org/10.1016/j.tcs.2010.06.026))
- `vertex-disjoint-paths--tw--scheffler-1994`: 3 attestations; A Practical Linear Time Algorithm for Disjoint Paths in Graphs with Bounded Tree-width ([Technical Report 396/1994, Fachbereich 3 Mathematik, Technische Universität Berlin](https://page.math.tu-berlin.de/~combi/coga-old/publications/techreports/1994/Report-396-1994.html))
- `3-coloring` (complexity.source): 3 attestations; Some Simplified NP-Complete Problems ([Proceedings of the Sixth Annual ACM Symposium on Theory of Computing (STOC 1974), pp. 47–63](https://doi.org/10.1145/800119.803884); [Theoretical Computer Science 1(3), pp. 237–267](https://doi.org/10.1016/0304-3975(76)90059-1))
- `3-dimensional-matching` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `3-sat` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `4-coloring` (complexity.source): 3 attestations; Some Simplified NP-Complete Problems ([Proceedings of the Sixth Annual ACM Symposium on Theory of Computing (STOC 1974), pp. 47–63](https://doi.org/10.1145/800119.803884); [Theoretical Computer Science 1(3), pp. 237–267](https://doi.org/10.1016/0304-3975(76)90059-1))
- `achromatic-number` (complexity.source): 3 attestations; Edge Dominating Sets in Graphs ([SIAM Journal on Applied Mathematics 38(3), pp. 364–372](https://doi.org/10.1137/0138030))
- `balanced-biclique` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `bandwidth` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `bin-packing` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `bipartite-dimension` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `boxicity` (complexity.source): 3 attestations; Higher and multi-dimensional analogues of interval graphs (PhD thesis, Rutgers University)
- `chromatic-number` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `clique-cover` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `clique` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `cluster-deletion` (complexity.source): 3 attestations; Cluster Graph Modification Problems ([28th International Workshop on Graph-Theoretic Concepts in Computer Science (WG 2002), LNCS 2573, pp. 379–390](https://doi.org/10.1007/3-540-36379-3_33); [Discrete Applied Mathematics 144(1–2), pp. 173–182](https://doi.org/10.1016/j.dam.2004.01.007))
- `cluster-editing` (complexity.source): 3 attestations; Cluster Graph Modification Problems ([28th International Workshop on Graph-Theoretic Concepts in Computer Science (WG 2002), LNCS 2573, pp. 379–390](https://doi.org/10.1007/3-540-36379-3_33); [Discrete Applied Mathematics 144(1–2), pp. 173–182](https://doi.org/10.1016/j.dam.2004.01.007))
- `connected-dominating-set` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `connected-vertex-cover` (complexity.source): 3 attestations; The Rectilinear Steiner Tree Problem is NP-Complete (SIAM Journal on Applied Mathematics 32(4), pp. 826–834)
- `crossing-number` (complexity.source): 3 attestations; Crossing Number is NP-Complete ([SIAM Journal on Algebraic and Discrete Methods 4(3), pp. 312–316](https://doi.org/10.1137/0604033))
- `cutwidth` (complexity.source): 3 attestations; Min Cut is NP-Complete for Edge Weighted Trees ([Theoretical Computer Science 58(1–3), pp. 209–229](https://doi.org/10.1016/0304-3975(88)90028-X))
- `directed-feedback-vertex-set` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `directed-hamiltonian-cycle` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `directed-multiway-cut` (complexity.source): 3 attestations; Multiway Cuts in Node Weighted Graphs ([ICALP 1994, LNCS 820, pp. 487–498](https://doi.org/10.1007/3-540-58201-0_92); [Journal of Algorithms 50(1), pp. 49–61](https://doi.org/10.1016/S0196-6774(03)00111-1))
- `domatic-number` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `dominating-set` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `edge-clique-cover` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `edge-coloring` (complexity.source): 4 attestations; The NP-Completeness of Edge-Coloring ([SIAM Journal on Computing 10(4), pp. 718–720](https://doi.org/10.1137/0210055))
- `edge-disjoint-paths` (complexity.source): 3 attestations; On the Computational Complexity of Combinatorial Problems ([Networks 5(1), pp. 45–68](https://doi.org/10.1002/net.1975.5.1.45))
- `edge-dominating-set` (complexity.source): 3 attestations; Edge Dominating Sets in Graphs ([SIAM Journal on Applied Mathematics 38(3), pp. 364–372](https://doi.org/10.1137/0138030))
- `exact-cover` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `exact-satisfiability` (complexity.source): 3 attestations; The Complexity of Satisfiability Problems ([Proceedings of the 10th Annual ACM Symposium on Theory of Computing (STOC 1978), pp. 216–226](https://doi.org/10.1145/800133.804350))
- `feedback-arc-set` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `feedback-vertex-set-in-tournaments` (complexity.source): 3 attestations; On Feedback Problems in Digraphs ([Graph-Theoretic Concepts in Computer Science (WG '89), LNCS 411, pp. 218–231](https://doi.org/10.1007/3-540-52292-1_16))
- `feedback-vertex-set` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `firefighter` (complexity.source): 3 attestations; The firefighter problem for graphs of maximum degree three ([Discrete Mathematics 307(16), pp. 2094–2105](https://doi.org/10.1016/j.disc.2005.12.053))
- `grundy-coloring` (complexity.source): 3 attestations; Results on the Grundy chromatic number of graphs ([Discrete Mathematics 306(23)](https://doi.org/10.1016/j.disc.2005.06.044))
- `hamiltonian-cycle` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `hitting-set` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `identifying-code` (complexity.source): 3 attestations; Minimizing the size of an identifying or locating-dominating code in a graph is NP-hard ([Theoretical Computer Science 290(3), pp. 2109–2120](https://doi.org/10.1016/S0304-3975(02)00536-4))
- `independent-dominating-set` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `independent-set` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `induced-matching` (complexity.source): 3 attestations; NP-Completeness of Some Generalizations of the Maximum Matching Problem ([Information Processing Letters 15(1), pp. 14–19](https://doi.org/10.1016/0020-0190(82)90077-1))
- `integer-linear-programming` (complexity.source): 4 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `jump-number` (complexity.source): 4 attestations; On Minimizing Setups in Precedence Constrained Scheduling (Report, Institut für Ökonometrie und Operations Research, Universität Bonn)
- `k-cut` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `knapsack` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `locating-dominating-set` (complexity.source): 3 attestations; Minimizing the size of an identifying or locating-dominating code in a graph is NP-hard ([Theoretical Computer Science 290(3), pp. 2109–2120](https://doi.org/10.1016/S0304-3975(02)00536-4))
- `longest-induced-path` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `matching-cut` (complexity.source): 3 attestations; Recognizing decomposable graphs ([Journal of Graph Theory 8(1), pp. 51–53](https://doi.org/10.1002/jgt.3190080106))
- `max-2-sat` (complexity.source): 3 attestations; Some Simplified NP-Complete Problems ([Proceedings of the Sixth Annual ACM Symposium on Theory of Computing (STOC 1974), pp. 47–63](https://doi.org/10.1145/800119.803884); [Theoretical Computer Science 1(3), pp. 237–267](https://doi.org/10.1016/0304-3975(76)90059-1))
- `max-cut` (complexity.source): 3 attestations; Some Simplified NP-Complete Problems ([Proceedings of the Sixth Annual ACM Symposium on Theory of Computing (STOC 1974), pp. 47–63](https://doi.org/10.1145/800119.803884); [Theoretical Computer Science 1(3), pp. 237–267](https://doi.org/10.1016/0304-3975(76)90059-1))
- `max-leaf-spanning-tree` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `metric-dimension` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `minimum-bisection` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `minimum-broadcast-time` (complexity.source): 3 attestations; Information Dissemination in Trees ([SIAM Journal on Computing 10(4), pp. 692–701](https://doi.org/10.1137/0210052))
- `minimum-equivalent-digraph` (complexity.source): 4 attestations; The Transitive Reduction of a Directed Graph ([SIAM Journal on Computing 1(2), pp. 131–137](https://doi.org/10.1137/0201008))
- `minimum-fill-in` (complexity.source): 3 attestations; Computing the Minimum Fill-In is NP-Complete ([SIAM Journal on Algebraic and Discrete Methods 2(1), pp. 77–79](https://doi.org/10.1137/0602010))
- `minimum-linear-arrangement` (complexity.source): 3 attestations; Some Simplified NP-Complete Problems ([Proceedings of the Sixth Annual ACM Symposium on Theory of Computing (STOC 1974), pp. 47–63](https://doi.org/10.1145/800119.803884); [Theoretical Computer Science 1(3), pp. 237–267](https://doi.org/10.1016/0304-3975(76)90059-1))
- `multiway-cut` (complexity.source): 3 attestations; The Complexity of Multiterminal Cuts ([24th Annual ACM Symposium on Theory of Computing (STOC 1992), pp. 241–251](https://doi.org/10.1145/129712.129736); [SIAM Journal on Computing 23(4), pp. 864–894](https://doi.org/10.1137/S0097539792225297))
- `nae-sat` (complexity.source): 3 attestations; The Complexity of Satisfiability Problems ([Proceedings of the 10th Annual ACM Symposium on Theory of Computing (STOC 1978), pp. 216–226](https://doi.org/10.1145/800133.804350))
- `odd-cycle-transversal` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `one-sided-crossing-minimization` (complexity.source): 3 attestations; Edge Crossings in Drawings of Bipartite Graphs ([Algorithmica 11(4), pp. 379–403](https://doi.org/10.1007/BF01187020))
- `paired-domination` (complexity.source): 3 attestations; Paired-Domination in Graphs ([Networks 32(3), pp. 199–206](https://dc.etsu.edu/etsu-works/12183))
- `partition` (complexity.source): 4 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `pathwidth` (complexity.source): 3 attestations; Complexity of Finding Embeddings in a k-Tree ([SIAM Journal on Algebraic and Discrete Methods 8(2), pp. 277–284](https://doi.org/10.1137/0608024))
- `power-dominating-set` (complexity.source): 3 attestations; Domination in Graphs Applied to Electric Power Networks ([SIAM Journal on Discrete Mathematics 15(4), pp. 519–529](https://doi.org/10.1137/S0895480100375831))
- `qbf` (complexity.source): 3 attestations; Word Problems Requiring Exponential Time: Preliminary Report ([Proceedings of the 5th Annual ACM Symposium on Theory of Computing (STOC 1973), pp. 1–9](https://doi.org/10.1145/800125.804029))
- `roman-domination` (complexity.source): 3 attestations; Roman domination in graphs ([Discrete Mathematics 278(1–3), pp. 11–22](https://doi.org/10.1016/j.disc.2003.06.004))
- `sat` (complexity.source): 3 attestations; The Complexity of Theorem-Proving Procedures ([Proceedings of the Third Annual ACM Symposium on Theory of Computing (STOC 1971), pp. 151–158](https://doi.org/10.1145/800157.805047))
- `set-cover` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `set-packing` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `set-splitting` (complexity.source): 4 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `sharp-2-sat` (complexity.source): 5 attestations; The Complexity of Enumeration and Reliability Problems ([SIAM Journal on Computing 8(3), pp. 410–421](https://doi.org/10.1137/0208032))
- `sharp-3-coloring` (complexity.source): 3 attestations; On the Computational Complexity of the Jones and Tutte Polynomials ([Mathematical Proceedings of the Cambridge Philosophical Society 108(1), pp. 35–53](https://doi.org/10.1017/S0305004100068936))
- `sharp-3-sat` (complexity.source): 3 attestations; The Complexity of Enumeration and Reliability Problems ([SIAM Journal on Computing 8(3), pp. 410–421](https://doi.org/10.1137/0208032))
- `sharp-4-coloring` (complexity.source): 3 attestations; On the Computational Complexity of the Jones and Tutte Polynomials ([Mathematical Proceedings of the Cambridge Philosophical Society 108(1), pp. 35–53](https://doi.org/10.1017/S0305004100068936))
- `sharp-directed-hamiltonian-cycle` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `sharp-linear-extensions` (complexity.source): 4 attestations; Counting Linear Extensions ([Order 8(3), pp. 225–242](https://doi.org/10.1007/BF00383444))
- `sharp-perfect-matching` (complexity.source): 4 attestations; The Complexity of Computing the Permanent ([Theoretical Computer Science 8(2), pp. 189–201](https://doi.org/10.1016/0304-3975(79)90044-6))
- `steiner-tree` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `subset-sum` (complexity.source): 3 attestations; Computers and Intractability: A Guide to the Theory of NP-Completeness (W. H. Freeman and Company, New York)
- `tanglegram-layout` (complexity.source): 3 attestations; Comparing Trees Via Crossing Minimization ([FSTTCS 2005: Foundations of Software Technology and Theoretical Computer Science, LNCS 3821, pp. 457–469](https://doi.org/10.1007/11590156_37); [Journal of Computer and System Sciences 76(7), pp. 593–608](https://doi.org/10.1016/j.jcss.2009.10.014))
- `total-dominating-set` (complexity.source): 3 attestations; NP-completeness of Total and Connected Domination and Irredundance for Bipartite Graphs (Technical Report 428, Department of Mathematical Sciences, Clemson University)
- `treedepth` (complexity.source): 3 attestations; The Complexity of Optimal Elimination Trees (Technical Report CS-88-13, Department of Computer Science, Pennsylvania State University)
- `treewidth` (complexity.source): 3 attestations; Complexity of Finding Embeddings in a k-Tree ([SIAM Journal on Algebraic and Discrete Methods 8(2), pp. 277–284](https://doi.org/10.1137/0608024))
- `vertex-cover` (complexity.source): 3 attestations; Reducibility among Combinatorial Problems ([Complexity of Computer Computations (R. E. Miller, J. W. Thatcher, J. D. Bohlinger, eds.), Plenum Press, pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9))
- `vertex-disjoint-paths` (complexity.source): 3 attestations; On the Computational Complexity of Combinatorial Problems ([Networks 5(1), pp. 45–68](https://doi.org/10.1002/net.1975.5.1.45))
