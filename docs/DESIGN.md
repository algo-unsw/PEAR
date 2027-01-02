# PEAR design spec (Encyclopedia look)

The chosen design is the "Encyclopedia combined" mockup for Vertex Cover, desktop and phone. Open the static previews in `../design/preview/` in a browser; the interactive sources are in `../design/source/` (see "About the source files" below).

## Principles

- Experts come for bounds: **best bounds first**, right under the title. The definition follows, compact and collapsible.
- Two views of the same facts: **Overview** (default, prose-style) and **Details** (filters and tables). Details adds tools, not new facts, with two exceptions that appear only in Details: the Implementations section and the bound history.
- Every page stays the same length as the site grows; history, long reduction lists and details sit behind a click.
- No reduction-graph diagram. Each derived bound expands to its own chain instead.
- Lean status is a small label only.
- Sans-serif type everywhere, except mathematics, which is typeset properly (TeX-style).

## Tokens

| Token | Light | Dark | Use |
| --- | --- | --- | --- |
| bg | #FFFFFF | #111514 | page background |
| band | #F2F5F5 | #1A201F | header band, info box, insets, table headers |
| text | #1A1D21 | #E6ECEB | body text |
| muted | #4D5660 | #A3B0AE | secondary text |
| border | #D3DBDB | #2F3A39 | rules, table borders, tabs |
| accent | #0B6B66 | #6FD3CA | links, interactive text, chart line |
| boxHead | #0B6B66 | #0B6B66 | info-box header, selected Overview/Details, primary buttons (white text) |
| tagBg / tagText | #E3F1F0 / #064A46 | #123A37 / #A7EAE3 | "derived" tag, selected parameter chip |
| grid | #DCE3E3 | #2F3A39 | chart gridlines |
| switch track | #C9D6D5 | #0B6B66 | theme switch |

All text pairs meet WCAG AA (4.5:1) in both themes; keep it that way when adding colours.

## Typography

- Text: **Source Sans 3** (400, 600, 700; italic 400). Body 18px desktop / 17px phone, line height 1.6.
- H1 42px/700 (phone 30px). Section H2 28px/700 with a 1px bottom rule (phone 22px). H3 20px/600.
- Mathematics: render with **KaTeX or MathJax** on the real site (the mockup uses native MathML only because the design canvas blocks external scripts). Bounds in O* notation, e.g. `O^*(1.2738^k)`; non-stretchy parentheses inline.
- Parameter names (k, n, tw) are maths, not code.
- Greek letters, above all the matrix multiplication exponent $\omega$, are always rendered through KaTeX/MathJax (`\omega`), never as plain Unicode characters in page text: some fonts and pages show a plain lowercase omega as an uppercase Omega (decided 7 November 2026).

## Layout (desktop, max width 1180px)

1. **Header band**: "PEAR" wordmark + "Parameterized and Exact Algorithms and Reductions"; search field (placeholder: name, shorthand like "vc k", or describe the problem); nav (Browse, Recently improved, Hypotheses); **light/dark switch at the far right** (sliding switch, sun/moon on the knob, `role="switch"`). Dark is the default whatever the system setting (decided 11 November 2026); the reader's choice is remembered.
2. **Title row**: H1 problem name, "Also known as …"; page tools on the right: History, Watch, Report an error, Suggest a link or DOI, Cite.
3. **Tab row**: version tabs on the left (Decision default, Optimisation, Search, Weighted; encyclopedia-style tabs); **Overview / Details** segmented control on the right. Bounded-degree versions get no tabs: a **Maximum degree** menu (any, at most 3, …) left of the segmented control picks them for the selected tab; degrees the tab's version lacks are greyed out (21 November 2026, proposal).
4. **Two columns**: article (flexible) + info box (280–340px) on the right; the info box wraps below on narrow screens.
   - Info box: also known as, complexity, parameters, versions, Lean status, papers tracked (OpenAlex), last checked.
5. **Article sections, in order**: equivalence note (for decision/optimisation/search) → Fastest known algorithms → Definition → Reductions → Related problems → Implementations (Details only) → References → footer line (Data CC0 · code MIT · curated automatically · JSON).

### Fastest known algorithms

- **Page weight** (Serge, 26 December 2026, from the review of 24 December: the largest pages weighed 20 MB): one panel per result set, so versions that share their bounds share one copy; the page holds the default version's Overview, and the other result sets and every Details part are separate files (`/problems/<id>/n<i>.html`, `n<i>-details.html`) fetched when the reader opens them. Without JavaScript the page shows the default version's Overview. KaTeX writes MathML with its HTML, so screen readers read the maths.
- **Main parameters first** (Serge, 26 December 2026: "2-3 main parameters first (typically n and k), fold the rest"): the main parameters are $n$, the first parameter the problem lists ($k$ for most problems, $t$ for Steiner Tree, $L$ for SAT) and $m$. Their groups come first, single parameters in that order, then their combinations; the other groups follow behind a disclosure "More parameters: …", closed by default (if no group uses a main parameter, the first group shows). The front page and category tables show the main groups' bounds and link to the rest ("More parameters (N)").
- **Overview**: one H3 per parameter, symbols first ("By $k$, solution size", "By $k$ and $m$, solution size and number of sets in the family", decided 1 December 2026; a composite parameter has no name: "By $m - k$", placed after its last variable). The parameters and the running times below are in the accent colour, the running times slightly larger; "By" and the parameter names are muted (Serge, 27 December 2026). Below each version's definition, every parameter the page uses that the definition does not define is stated ("$n$ is the number of elements of the universe."). Under it: the O* bound, properties in words, footnote reference, "proved for the … version". No bound history in the Overview (decided 10 November 2026). Derived bounds get a disclosure "Where this bound comes from" that expands to the numbered chain (source problem and bound → reduction with type and parameter map → result), one disclosure per bound (Serge, 27 December 2026): papers giving the same bound through the same steps share one chain, and other derivations of the bound are listed one after the other; no "derived" tag in the Overview or on the front page, only in Details (Serge, 26 December 2026). A galactic bound gets a "galactic" tag, in the Overview and on the front page, and on the line below it "Best non-galactic: …", the best bound of a non-galactic result in that group, with ω at its practical value, at each step of the slider that shows a galactic bound in the group and not that result already (Serge, 26 December 2026). For a single main parameter the line also shows when the galactic bound is hidden because a bound in another parameter implies it, such as Independent Set by $n$, whose galactic bound follows from the one by $n - k$ (Serge, 27 December 2026).
- **Details**: a "Show only" filter row (deterministic, polynomial space, constructive, non-algebraic, Lean-verified, non-galactic, include derived; only the last is on by default; with non-galactic ticked, $\omega$ takes its practical value, schema §11, in the Bound column) and a bordered table: Param · Bound · Properties · Proved for · Source · Origin (direct / derived, n steps). Source notes and derivation chains open in a full-width row below their result. **One entry per bound** (Serge, 20 November 2026): results with the same parameters and bound sit together and show the bound once, each with its own properties, version, source and origin, so the filters still apply per result (the first visible result shows the bound); a derived result that repeats a direct result of the same paper, with no stronger properties, is left out.
- **Front page and category pages** (21 November 2026): categories are Garey and Johnson's twelve sections (PLAN.md, Starting page), credited in the front page's note. The front page shows each category (heading linking to its page) with its first 6 problems in the usual two-column table (problem, best known bounds) and, when it has more, a line "More graph problems (59 in all)". A category page `/categories/<id>/` has the same table for all its problems; the graph category page splits it into Garey and Johnson's five A1 sections, with a line of links to them at the top (25 December 2026; not shown on the front page). Problems are ordered by an internal prominence score (PLAN.md, Starting page), but **nothing about prominence appears on the site**: no score, no rank, no page about it, not even a statement that problems are ordered or scored (Serge, 21 November 2026). The slider for the results included ("Preprints, unverified results and AI drafts" below) is on all of these pages.
- **Tag legend** (2 January 2027): the front page explains, above the categories, every tag its tables can show (`TAG_LEGEND` in `src/pear/site.py`; a test checks that none is missing).
- **Suggestion box** (3 December 2026): the front page ends with "I think you should include": link or DOI (required), problem and running time (optional). It opens the "Suggest a result" issue form, prefilled; no backend.
- **One statement per bound** (20 November 2026): a bound is stated once per group, on the front page and in the Overview, in every view (each step of the slider, results included one by one). Results with the same bound and the same sentence share one line with all their references; results with the same bound but different properties share one line, "$O^*(2^n)$: deterministic, … [4]; randomized, … [5]."; unverified results with the same bound share one entry, shown when any of them is included, citing the strongest (a randomized twin of a deterministic result is not cited).
- **Preprints, unverified results and AI drafts**: results from preprints (papers with no peer-reviewed version) and unverified results are included in the Overview and on the front page by default (Serge, 7 December 2026; from 12 and 18 November 2026 until then they were left out by default). A slider, "Include", at the top of the Overview and on the front and category pages, has three steps (Serge, 2 January 2027; a checkbox until then): "peer-reviewed", "not peer-reviewed" and "AI-draft", each adding to the one before; the default is the last. Every step has its own best bounds: the middle one leaves out every result that relies on an AI draft, and a bound that rests on an AI draft and on another source too is shown with the other one. At the last two steps ω takes its best claimed value instead of its best published one, and every bound written with ω is shown with that value in its place, e.g. $O^*(2^{0.75 n})$ for $O^*(2^{\omega n/3})$ at ω = 2.25, in the Overview, Details, chains, witnesses, certificates, the bound history and the front page; quoted statements and the comparator's proof steps keep ω; Serge, 8 December 2026. The choice is stored in the reader's browser (localStorage) and holds across the site. At the first step, the Origin cell of each unverified result in Details has a checkbox "include in Overview", also stored in the browser; an included result appears in its Overview group and hides the results it beats. Preprints get no checkbox. Without JavaScript the pages show verified results only. Tags (Serge, 26 December 2026): one tag, "not peer-reviewed", with the reason on hover (a preprint, a paper marked unverified, or a result marked unverified one by one), on results, front-page bounds and references; results marked one by one had a tag of their own, "unverified", until 2 January 2027 (merged: readers could not tell the two apart). "AI-draft" takes the place of "not peer-reviewed" when a paper behind the result is AI-generated, with no or only partial human checks and no formal proof (`ai_generated`, schema §3; 2 January 2027). The bound history in Details follows the slider.
- **Time–space trade-offs** (23 November 2026; rulebook §9b): where a parameter's results trade time for space, the Overview has a disclosure "Time–space trade-offs (N)" under that parameter's bounds, and Details has a section of that name after the results table: one table per parameter, Time · Space · Source, slowest first; space reads "polynomial", an O\* bound, or "exp" (exponential space without a stated bound, compared as equal to the running time; Serge, 24 November 2026). Shown only when it says more than the polynomial-space filter.
- **Bound history** (Details only, decided 10 November 2026; one card per parameter, below the results table): a step chart of the best base over the years plus a reversed list of improvements (bound · authors · venues). Records (18 November 2026): a result is a record if it beats every earlier result that is at least as strong, where deterministic is stronger than randomized and polynomial space stronger than exponential space (a deterministic algorithm is also a randomized one, and a polynomial-space one is also an exponential-space one). The chart draws one solid line per kind of record present, each in its own colour (deterministic and polynomial space; deterministic; polynomial space; any), and randomized or exponential-space records are tagged in the list. In the Overview, a stronger result beats a weaker one with the same bound. Polynomial factors ignored in the chart. Flagged results stay in the list, marked.
- **Weighted tab**: its own bounds; note that weighted algorithms also give derived bounds for unweighted versions, never the reverse.

### Implementations (Details only; agreed 8 November 2026, revised 10 November 2026)

- H2 "Implementations", placed after Related problems and before References; not shown in Overview.
- Bulleted list in the order stored in the data, with no claim that it is a ranking (decided 10 November 2026): name (linked), language · licence, versions solved, a note when solved through a transformation (e.g. "via the complement"), then the facts as short bullets with their sources as footnotes. Dated facts show "as of".

### Definition

- Collapsible via a **filled triangle** (points right when closed, down when open), on the H2.
- Always visible, on **separate lines**: **Input:** … / **Question:** …
- Expanded: context sentence(s) and parameter definitions (n, m, N, k, tw — what each counts).

### Reductions

- Overview: short list grouped "From …" / "To …" with parameter maps.
- Details: table: Reduction · Type · Parameter map · Variants; a wide Reduction column and one line per parameter in the map. No formal status column for now; the data keeps it (Serge, 26 December 2026).

### References (decided 17 November 2026)

- Numbered list, in order of first citation on the page.
- Each reference names one version of the paper: the journal version, else a book, else the conference version, else a workshop version, else a thesis, else a technical report, else a preprint; all versions of that kind, earliest first (a paper can be based on several conference papers), but only the latest preprint or technical report. Its title and authors are that version's (a journal paper that merged two conference papers lists all its authors).
- After it: **Cited:** the statements the page relies on, each with the version it is in when that is not the named version ("Theorem 2 of arXiv v1"). Then, in small print, **Also:** the other versions, then links (the named version's DOI first, then arXiv and open-access copies).
- Example: Kociumaka and Pilipczuk. Faster deterministic Feedback Vertex Set. Information Processing Letters 114(10), pp. 556–560, 2014. Cited: Theorem 2 of arXiv v1. Also: arXiv:1306.3566v1, 2013.

## Phone (390px)

- Header: wordmark with small full name; search icon button; theme switch rightmost.
- Title, one-line facts (aka · NP-complete · Lean status).
- Version tabs (horizontally scrollable).
- **Fastest known algorithms first**, expanded: parameter, O* bound, one line of properties; "filters" opens a bottom-sheet panel with checkboxes and Done.
- Then collapsible sections with filled triangles, closed by default: Definition, Reductions, Related problems, References.
- Submission box: "Know a better result? Paste a link or DOI. At least one reference must be openly readable."
- Footer line: Data CC0 · code MIT · Cite · Report an error.

## Interaction and accessibility

- Real `<button>`, `<a href>`, `<input>` + `<label>`; `aria-expanded` on disclosures; `aria-label` on icon-only buttons; chart has `role="img"` with a text summary.
- Touch targets ≥ 44px on phone.
- Theme: follow `prefers-color-scheme` by default, remember the user's choice.
- Hover explanations for every tag (derived, constructive, algebraic, …).
- Public text (Serge, 26 December 2026): notes on the pages leave out who decided what ("Serge Gaspers, 21 November 2026: …", "at Serge's request"), TODO(verify) notes and sentences saying that a parameter is not mapped; the data keeps them (`src/pear/public.py`). Notes render inline Markdown: **bold**, `code`, [links](https://…).

## About the source files

`design/source/*.dc.html` are mockups in the design canvas's component format (not production code): markup with inline styles, `{{holes}}` filled by the `renderVals()` method at the bottom, and `<sc-if>` for conditional blocks. Use them for exact spacing, colours and states; reimplement in whatever stack the site uses. `design/preview/*.html` are static renders of specific states:

| File | State |
| --- | --- |
| desktop-overview-light.html | default page |
| desktop-overview-dark.html | dark theme |
| desktop-overview-expanded-light.html | definition open, chain open, k history open |
| desktop-details-light.html | Details view |
| phone-light.html | all sections open |
| phone-dark.html | dark theme, default |

## Mockup content warnings

- The k-history values and years (1.3247^k 1998, 1.2918^k 1999, 1.2852^k 2001, 1.2738^k 2006) are from memory; **verify against the papers** before using them as data.
- `[Thm X.Y]`, `[version]`, `[DATE]`, `[count from OpenAlex]` and the weighted bounds are placeholders.
- Do not reuse mockup content as site data without checking sources.
