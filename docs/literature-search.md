# Rolling literature search

Every problem in PEAR gets a thorough literature search once in 30 days (Serge, 29 December 2026), as part of the daily run at 6 AM Sydney time. The same run checks the site for contradictions and implausible things, and reads the pages of the problems searched (`docs/sanity-checks.md`).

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

`CLAUDE.md` applies in full: read the source, record the exact statement, never enter a fact from memory or from a search snippet. Finds go into one data pull request per day. It says which best bounds change; those, new parameters that need a definition, new problems and new reduction types wait for Serge. Something that can't be read or needs a decision first goes to `docs/TODO.md`.

## Log

One line per day, newest first: the date, the problems searched, and what was entered or "nothing new". The line goes into the day's pull request, which is opened even when there is nothing else to enter. A day that is neither here nor in an open pull request was not searched; the next run does it as well.

| Date (Sydney) | Value | Problems searched | Outcome |
|---|---|---|---|
| 1 January 2027 | 3 | Co-Path Set, Connected Feedback Vertex Set, Graph Burning, $k$-Center, Makespan on Uniform Machines, Minimum Bisection, Planar Vertex Deletion, Unique Label Cover, Weighted Completion Time on Identical Machines | One algorithm (Connected Feedback Vertex Set by clique-width); nothing new entered for the other eight; leads in `docs/TODO.md` |
| 31 December 2026 | 2 | Betweenness, Book Embedding, Capacitated Vehicle Routing, Defective Coloring, Domatic Number, Hamiltonian Path, Hitting Set, Interval Completion, Kemeny Rank Aggregation, Rural Postman, #Perfect Matching, Tanglegram Layout, Treedepth, Tutte Polynomial | Nothing entered; two-page Book Embedding needs a fixed-$k$ version and Betweenness above guarantee needs a parameter; leads in `docs/TODO.md` |
| 30 December 2026 | 1 | Directed Optimal Linear Arrangement, Longest Common Subsequence, Paired Domination, Perfect Matching Cut, Precoloring Extension, Proper Interval Edge Deletion, Test Cover | One algorithm (Longest Common Subsequence by the number of deletions, with two new parameters); nothing new entered for the other six; leads in `docs/TODO.md` |
| 29 December 2026 | 0 | Cactus Vertex Deletion, Channel Assignment, Chordal Vertex Deletion, Directed Multiway Cut, Maximum Common Subgraph, Min-Ones SAT, Survivable Network Design, Target Set Selection, Tree Contraction, Upper Domination, Upward Planarity | Eleven algorithms (Cactus Vertex Deletion 2, Channel Assignment 2, Min-Ones SAT 3, Target Set Selection 2, Upper Domination 2), one reduction (Chromatic Number to Channel Assignment), monotone local search for Cactus and Chordal Vertex Deletion; nothing new entered for the other five; leads in `docs/TODO.md` |
