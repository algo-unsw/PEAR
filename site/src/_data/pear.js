// The pipeline's output: python -m pear site (writes ../build/site/site.json).
// Parsed once per build; each page also gets its result sets (nodes) in version order, one
// version naming each, and the default version's node, for one panel per result set.
import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const here = path.dirname(fileURLToPath(import.meta.url));
const file = process.env.PEAR_SITE_JSON || path.join(here, "../../../build/site/site.json");
let cached = null;

export default function () {
  if (cached) return cached;
  cached = JSON.parse(readFileSync(file, "utf-8"));
  for (const p of Object.values(cached.pages)) {
    p.node_order = [...new Set(p.versions.map((v) => v.node))];
    p.node_version = {};
    for (const v of p.versions) if (!(v.node in p.node_version)) p.node_version[v.node] = v;
    p.default_node = (p.versions.find((v) => v.default) || p.versions[0]).node;
  }
  return cached;
}
