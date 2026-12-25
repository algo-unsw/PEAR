// Search index (written to /assets/search.json by search-index.njk and fetched when the search
// field is first used): names, aliases, parameter symbols and definition words per problem.
// Ties are broken by each problem's place in its category's list.
import pear from "./pear.js";
import { indexEntry } from "../assets/search-core.js";

export default function () {
  const site = pear();
  const place = {};
  for (const c of site.categories) c.problems.forEach((p, i) => (place[p.id] = i));
  return Object.values(site.pages).map((p) => indexEntry(p, place[p.id] ?? 999));
}
