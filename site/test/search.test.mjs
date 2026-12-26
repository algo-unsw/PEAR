// Search ranking (assets/search-core.js) on the real index: run after `python -m pear site`
// with `npm test` in site/.
import { test } from "node:test";
import assert from "node:assert/strict";
import { rank, stem } from "../src/assets/search-core.js";
import searchIndex from "../src/_data/searchIndex.js";

const index = searchIndex();
const top = (q, k = 1) => rank(index, q, k).map((r) => r.entry.id);

test("words are cut the same way in queries and definitions", () => {
  assert.equal(stem("vertices"), stem("vertex"));
  assert.equal(stem("edges"), stem("edge"));
  assert.equal(stem("covering"), stem("cover"));
  assert.equal(stem("colouring"), stem("coloring"));
  assert.equal(stem("domination"), stem("dominating"));
  assert.equal(stem("fewest"), stem("minimum"));
});

test("names, aliases and shorthand", () => {
  assert.deepEqual(top("Vertex Cover"), ["vertex-cover"]);
  assert.deepEqual(top("vc k"), ["vertex-cover"]);
  assert.deepEqual(top("tsp"), ["travelling-salesperson"]);
  assert.deepEqual(top("feedback vertex set k"), ["feedback-vertex-set"]);
  assert.deepEqual(top("hamil"), ["hamiltonian-cycle"]);
});

test("descriptions find the problem (Serge, 26 December 2026)", () => {
  assert.deepEqual(top("cover edges by vertices"), ["vertex-cover"]);
  assert.deepEqual(top("fewest vertices touching every edge"), ["vertex-cover"]);
  assert.ok(top("colour a graph with three colours", 3).includes("3-coloring"));
  assert.deepEqual(top("pack disjoint triangles"), ["triangle-packing"]);
});

test("nothing matches nonsense", () => {
  assert.deepEqual(top("zzzz qqqq"), []);
});
