// One entry per result set (node) of every problem page, for the fragments the page fetches
// when the reader opens another version or Details (Serge, 26 December 2026).
import pear from "./pear.js";

export default function () {
  const out = [];
  for (const p of Object.values(pear().pages)) {
    p.node_order.forEach((key, i) => out.push({ p, key, nid: "n" + i }));
  }
  return out;
}
