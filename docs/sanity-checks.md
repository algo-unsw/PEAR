# Sanity checks of the site

Part of the daily run at 1 PM Sydney time (6 AM until 1 January 2027) (Serge, 29 December 2026: "add sanity checks to the daily issues and literature search that would have caught this, and other things that look weird / not plausible / suspicious on the site"; "this" was a "Why beaten" on only one of several bounds shown the same, pull request 80). Two parts: a script over the whole site, and a reading of the day's pages.

## 1. The script, every day, whole site

`python -m pear sanity --cache build/cache` builds the page data and prints every finding not looked at before; the exit code is 1 if there are any. It is not part of CI. `src/pear/sanity.py` has the checks. They compare bounds of the form $c^x$ as plain numbers, without the comparator, so that a mistake in the comparator shows.

Contradictions (`error`):

- "Why beaten" names a bound shown the same, or marks only some of the bounds shown the same; two results beat each other; a result is "beaten" by a slower one.
- The Overview shows a bound worse than another by an algorithm at least as good, shows one bound twice, misses a better one listed in Details, or shows nothing although Details have a peer-reviewed bound. "Why these bounds are all kept" compares a bound with itself.
- A rounded number is below the exact base, or far from it.
- A chain of reductions visits a problem version twice.
- One paper is entered twice (same DOI or arXiv id), or an arXiv year does not fit the arXiv id.

Implausible (`suspicious`):

- A polynomial bound for an NP-hard problem; a subexponential bound in $n$, $m$ or $N$ dated before 2026 outside planar versions; a quantum bound more than quadratically faster than the best classical one.
- An easier version (decision, smaller maximum degree, …) with a worse best bound than a harder one: often a missing `shared_bounds` or `generalises`.
- A record in the bound history that more than halves the exponent of the previous one.
- A version with no result at all.
- A decimal in a stored bound that its quoted statement does not have; polynomial space next to a note about an exponential-space technique; two papers with one title; one result entered twice.
- Text with open work, a program's empty value, a doubled word, an unmatched `$`, or ω and `O*` outside maths.

## 2. Reading the pages of the problems due today

For the problems of the day's literature search (`docs/literature-search.md`), and for every page the day's pull request changes, build the site and look at the rendered page in a browser, as a reader who knows the area would: Overview, each version's tab, Details with every disclosure open, with preprints included and not. Ask of each page:

- Is each bound plausible next to the others, its year, its parameter and the trivial algorithm? Would an expert be surprised? If so, open the source again.
- Do two places on the page disagree (Overview and Details, a note and a tag, a chain and its result, a reference and its year)?
- Do the texts explain what they stand next to, and does every sentence make sense to someone who has not seen the data files?
- Is anything missing that one expects, such as the brute-force bound or a famous result?
- Does anything look broken: overflowing maths, empty headings, wrong order, repeated lines?

## What to do with a finding

1. Find the cause. If the site is wrong, fix it in the day's pull request, with a test when the cause is in the code. Changed best bounds and the other high-risk changes of `CLAUDE.md` rule 6 wait for Serge.
2. If it needs Serge or more work, add it to `docs/TODO.md` and name it in the day's reply. It keeps being reported until it is settled.
3. If it is right, add its key and the reason to `docs/sanity-reviewed.yaml`. The reason must say why the result is right, after checking, not that it was seen. Remove keys the script calls stale.
4. If a reader or Serge finds something the checks missed, add a check for that kind of mistake.
