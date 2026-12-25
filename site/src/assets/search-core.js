// Search over problem names, aliases and definitions (Serge, 26 December 2026: "cover edges by
// vertices" should suggest Vertex Cover). Shared by the build (site/src/_data/searchIndex.js
// writes /assets/search.json) and the browser (site.js imports this module when the search
// field is first used), so a query and the index are cut into words the same way.
// Lexical, no model: names count most, definitions count too, rarer words count more.

const IRREGULAR = {
  vertices: "vertex", vertexes: "vertex", nodes: "vertex", node: "vertex", matrices: "matrix",
  indices: "index", children: "child", colour: "color", colours: "color", colouring: "color",
  colourings: "color", coloured: "color", colourful: "colorful", neighbour: "neighbor",
  neighbours: "neighbor", neighbourhood: "neighborhood", salesman: "salesperson",
  traveling: "travel", travelling: "travel", optimise: "optimize", minimise: "minimize",
  maximise: "maximize", minimised: "minimize", maximised: "maximize",
  two: "2", three: "3", four: "4", five: "5",
};

// Words that mean the same thing in a description of a problem.
const SYNONYMS = {
  fewest: "min", smallest: "min", shortest: "min", cheapest: "min", longest: "max", minimum: "min", least: "min", min: "min", minim: "min", minimiz: "min",
  largest: "max", maximum: "max", biggest: "max", most: "max", max: "max", maxim: "max", maximiz: "max",
  touch: "incid", incid: "incid", incident: "incid", endpoint: "incid", meet: "incid", hit: "hit",
  tour: "cycl", circuit: "cycl", cycl: "cycl", hole: "cycl", acyclic: "cycl",
  arc: "edge", link: "edge",
  delet: "delet", remov: "delet", erase: "delet",
  partit: "partit", split: "split", divid: "partit",
  color: "color", label: "label",
};

const STOP = new Set(
  ("a an the of in on to by for with and or is are be there such that which its it this every each " +
    "some any all at as from into find report none exist exists whether does do one given input question " +
    "problem set graph").split(" "),
);
// "set" and "graph" are kept in names (Set Cover, Graph Motif) but carry no weight in definitions.
const NAME_STOP = new Set("a an the of in on to by for with and or problem".split(" "));

export function stem(word) {
  let w = word.toLowerCase();
  if (IRREGULAR[w]) w = IRREGULAR[w];
  if (w.length > 4 && w.endsWith("ies")) w = w.slice(0, -3) + "y";
  else if (w.endsWith("sses")) w = w.slice(0, -2);
  else if (/(ch|sh|x)es$/.test(w)) w = w.slice(0, -2);
  else if (w.length > 3 && w.endsWith("s") && !/(ss|us|is)$/.test(w)) w = w.slice(0, -1);
  // partitioning -> partition -> partit; domination -> dominat; cutting -> cut
  for (let again = true, steps = 0; again && steps < 3; steps++) {
    again = false;
    for (const [suffix, by] of [["ing", ""], ["ed", ""], ["ation", "at"], ["ion", ""], ["e", ""]]) {
      if (w.endsWith(suffix) && w.length - suffix.length + by.length >= 4) {
        w = w.slice(0, -suffix.length) + by;
        if (suffix !== "e" && /([^aeiouls])\1$/.test(w)) w = w.slice(0, -1);
        again = suffix !== "e";
        break;
      }
    }
  }
  if (IRREGULAR[w]) w = IRREGULAR[w];
  return SYNONYMS[w] || w;
}

// Words of a text, with inline maths ($...$) dropped.
export function words(text) {
  return String(text || "")
    .replace(/\$[^$]*\$/g, " ")
    .toLowerCase()
    .split(/[^a-z0-9#]+/)
    .filter(Boolean);
}

export const stems = (text, stop = STOP) => words(text).filter((w) => !stop.has(w)).map(stem);

// One entry per problem: what the browser needs to rank it.
export function indexEntry(page, rank) {
  const names = [page.name, ...page.aliases];
  const def = new Set();
  for (const v of page.versions) {
    for (const t of [v.input, v.question, v.goal]) {
      for (const s of stems(t)) def.add(s);
      if (/\$[^$]*G\s*(-|\\setminus)\s*[A-Z]/.test(t || "")) def.add("delet"); // G - S: S is deleted
    }
  }
  const nameStems = names.map((n) => [...new Set(stems(n, NAME_STOP))]);
  const all = new Set(nameStems.flat());
  return {
    id: page.id,
    names,
    params: page.parameters.map((q) => q.symbol.toLowerCase()),
    n: nameStems,
    d: [...def].filter((s) => !all.has(s)),
    r: rank,
  };
}

// Problems best matching the query, best first: [{entry, score, name}], name = the name or alias
// that matched best.
export function rank(index, query, limit = 8) {
  const q = query.trim().toLowerCase();
  if (!q) return [];
  const qWords = q.split(/\s+/);
  // A name or alias typed in full, possibly followed by parameter symbols ("vc k").
  for (let cut = qWords.length; cut > 0; cut--) {
    const head = qWords.slice(0, cut).join(" ");
    const tail = qWords.slice(cut);
    const exact = index.find((e) => e.names.some((n) => n.toLowerCase() === head) && tail.every((t) => e.params.includes(t)));
    if (exact) {
      const rest = rankWords(index, q, limit).filter((r) => r.entry !== exact);
      return [{ entry: exact, score: Infinity, name: exact.names.find((n) => n.toLowerCase() === head) }, ...rest].slice(0, limit);
    }
  }
  return rankWords(index, q, limit);
}

// In how many problems each word occurs (names or definitions), computed once per index.
const FREQUENCIES = new WeakMap();
function frequencies(index) {
  if (!FREQUENCIES.has(index)) {
    const df = new Map();
    for (const e of index) for (const s of new Set([...e.n.flat(), ...e.d])) df.set(s, (df.get(s) || 0) + 1);
    FREQUENCIES.set(index, df);
  }
  return FREQUENCIES.get(index);
}

function rankWords(index, q, limit) {
  const partial = !/\s$/.test(q); // the last word may still be being typed
  const raw = words(q);
  const terms = raw.map((w) => (STOP.has(w) && !NAME_STOP.has(w) ? [w, stem(w), true] : [w, stem(w), NAME_STOP.has(w)]));
  const df = frequencies(index);
  const idf = (s) => Math.log(1 + index.length / (df.get(s) || 0.5));
  const out = [];
  for (const e of index) {
    let score = 0;
    let best = { frac: 0, name: e.names[0] };
    const nameSet = new Set(e.n.flat());
    const matched = new Set();
    terms.forEach(([w, s, stop], i) => {
      if (stop && !nameSet.has(s)) return;
      const last = partial && i === terms.length - 1;
      if (nameSet.has(s)) { score += 3 * idf(s); matched.add(s); }
      else if (e.d.includes(s)) score += idf(s);
      else if (last && w.length >= 2) {
        const hit = [...nameSet].find((t) => t.startsWith(s) || t.startsWith(w));
        if (hit) { score += 2 * idf(hit); matched.add(hit); }
        else if (w.length >= 3 && e.d.some((t) => t.startsWith(w))) score += 0.5;
      }
    });
    if (!score) continue;
    e.n.forEach((ns, j) => {
      const frac = ns.length ? ns.filter((t) => matched.has(t)).length / ns.length : 0;
      if (frac > best.frac) best = { frac, name: e.names[j] };
    });
    score += 6 * best.frac;
    out.push({ entry: e, score, name: best.name });
  }
  out.sort((a, b) => b.score - a.score || a.entry.r - b.entry.r || a.entry.names[0].localeCompare(b.entry.names[0]));
  return out.slice(0, limit);
}
