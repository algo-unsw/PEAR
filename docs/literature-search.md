# Rolling literature search

Every problem in PEAR gets a thorough literature search once in 30 days (Serge, 29 December 2026), as part of the daily run at 1 PM Sydney time (6 AM until 1 January 2027). The same run checks the site for contradictions and implausible things, and reads the pages of the problems searched (`docs/sanity-checks.md`).

## Which problems, on which day

A problem's value is the SHA-256 hash of its id (the file name in `data/problems/`), read as a big-endian integer, mod 30. A date's value is the number of days since 29 December 2026 (Sydney dates), mod 30. A problem is searched on the days with its value: 0 on 29 December 2026, 1 on 30 December, …, 29 on 27 January 2027, 0 again on 28 January. New problems join automatically.

`python tools/literature_rota.py` lists the problems due today; `--date YYYY-MM-DD` lists another day's and `--all` lists every value.

## What to search for

For each problem due, in every version PEAR has:

1. **Parameters**: parameters studied in the literature that PEAR lacks for the problem.
2. **Running times**: faster or incomparable algorithms for each parameter, in exponential and parameterized time, including new preprints and new versions of papers already recorded.
3. **Reductions** to and from other problems in PEAR, with their parameter maps.

Search the web, arXiv and the papers citing the current best results. Before reading a find, check whether it is already in `data/`, `docs/TODO.md` (including "found, not entered"), `docs/reading-list.md` or an open pull request.

## What to do with a find

`CLAUDE.md` applies in full: read the source, record the exact statement, never enter a fact from memory or from a search snippet. For a new paper, read its AI statement or Hexagon labels and record `ai_generated` where it applies (schema §3). Finds go into one data pull request per day. It says which best bounds change; those, new parameters that need a definition, new problems and new reduction types wait for Serge. Something that can't be read or needs a decision first goes to `docs/TODO.md`.

## New papers and venues (Serge, 1 January 2027)

The same daily run also screens new work, so that results reach PEAR before their problem's turn comes up:

1. **arXiv cs.DS, every day**: the new submissions and cross-lists announced since the previous run (https://arxiv.org/list/cs.DS/new, or the arXiv API for a longer gap), including replacements of papers PEAR cites (a bound can change between versions).
2. **More arXiv categories, on Mondays**: the past week's listings in cs.CC, cs.DM, cs.CG, cs.LO, cs.AI and cs.GT, by title and abstract (Serge, 1 January 2027: these only, not all of cs).
3. **Hexagon, every day**: new deposits on https://hexagonmath.org in the relevant subjects (cs.DS, cs.CC, cs.DM, cs.CG, math.CO and others that fit). Its home page says that "Hexagon does not perform peer review", so a result from a deposit is entered like any preprint, marked not peer reviewed; a deposit's page says whether it is AI-generated.
4. **Conferences, on Saturdays**: accepted-paper lists (usually out shortly after notification) and proceedings (usually out around the start of the conference) of the conferences PEAR's references come from, found through public lists such as https://tcs-conf.github.io/. Use them both to find new results and to update references: add the conference version of a recorded preprint, with its statement numbers. Which conferences: `python tools/venues.py --conferences` (most frequent first). When a conference's proceedings come out at an unusual time, note it in `docs/venue-calendar.md`.
5. **Journals, on Sundays**: the latest issues (and articles in press) of the about 50 journals that appear most often in PEAR's references and still publish: `python tools/venues.py --journals`, leaving out those that have stopped (`docs/venue-calendar.md` lists them). Same two uses: new results, and the journal version of a recorded paper.
6. **New versions, on Tuesdays** (Serge, 2 January 2027): new versions of the arXiv, Hexagon and ECCC papers PEAR relies on: `python tools/new_versions.py` lists every recorded arXiv or Hexagon version that has a newer one, and the ECCC reports to check by hand. Read each new version and process it: add it to the paper's versions, update statement numbers and notes that cite it, and check whether a bound, a condition or the authors changed (a changed bound goes to Serge). A paper recorded at an older version on purpose (a result dated by that version) keeps it, with the newer one added.

What counts as relevant: an exact or parameterized algorithm, a lower bound under a hypothesis, or a reduction, for a problem in PEAR, or for an NP-hard problem PEAR could add. Everything found goes through "What to do with a find" below; a new problem is a lead for Serge in `docs/TODO.md`. The weekday is the Sydney weekday of the run. Each run records, in the source log below, how far it read, so the next run continues from there; a missed day is caught up.

## Log

One line per day, newest first: the date, the problems searched, and what was entered or "nothing new". The line goes into the day's pull request, which is opened even when there is nothing else to enter. A day that is neither here nor in an open pull request was not searched; the next run does it as well.

| Date (Sydney) | Value | Problems searched | Outcome |
|---|---|---|---|
| 2 January 2027 | 4 | Achromatic Number, b-Coloring, Clique-Width, CSP, Long Directed Cycle, Path Cover, Numerical 3-Dimensional Matching, Point Line Cover, #Linear Extensions, Shortest Vector Problem, Split Vertex Deletion, 2-Disjoint Connected Subgraphs | One algorithm (Long Directed Cycle by $k$, deterministic); nothing new entered for the other eleven. First screen of new papers: arXiv cs.DS announcements of 29 December 2026 to 1 January 2027, Hexagon deposits of 30 December 2026 to 2 January 2027, and (Saturday) the IPEC, ISAAC and FSTTCS 2026 proceedings; leads in `docs/TODO.md` |
| 1 January 2027 | 3 | Co-Path Set, Connected Feedback Vertex Set, Graph Burning, $k$-Center, Makespan on Uniform Machines, Minimum Bisection, Planar Vertex Deletion, Unique Label Cover, Weighted Completion Time on Identical Machines | One algorithm (Connected Feedback Vertex Set by clique-width); nothing new entered for the other eight; leads in `docs/TODO.md` |
| 31 December 2026 | 2 | Betweenness, Book Embedding, Capacitated Vehicle Routing, Defective Coloring, Domatic Number, Hamiltonian Path, Hitting Set, Interval Completion, Kemeny Rank Aggregation, Rural Postman, #Perfect Matching, Tanglegram Layout, Treedepth, Tutte Polynomial | Nothing entered; two-page Book Embedding needs a fixed-$k$ version and Betweenness above guarantee needs a parameter; leads in `docs/TODO.md` |
| 30 December 2026 | 1 | Directed Optimal Linear Arrangement, Longest Common Subsequence, Paired Domination, Perfect Matching Cut, Precoloring Extension, Proper Interval Edge Deletion, Test Cover | One algorithm (Longest Common Subsequence by the number of deletions, with two new parameters); nothing new entered for the other six; leads in `docs/TODO.md` |
| 29 December 2026 | 0 | Cactus Vertex Deletion, Channel Assignment, Chordal Vertex Deletion, Directed Multiway Cut, Maximum Common Subgraph, Min-Ones SAT, Survivable Network Design, Target Set Selection, Tree Contraction, Upper Domination, Upward Planarity | Eleven algorithms (Cactus Vertex Deletion 2, Channel Assignment 2, Min-Ones SAT 3, Target Set Selection 2, Upper Domination 2), one reduction (Chromatic Number to Channel Assignment), monotone local search for Cactus and Chordal Vertex Deletion; nothing new entered for the other five; leads in `docs/TODO.md` |


### Source log

One line per run, newest first: what was read (arXiv announcement dates, Hexagon deposits up to a date, and the Saturday or Sunday venues) and what was found.

| Date (Sydney) | arXiv | Hexagon | Venues | Found |
|---|---|---|---|---|
