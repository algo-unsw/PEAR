// PEAR page behaviour: theme switch, version tabs, Overview/Details, disclosures,
// bound history, Details filters, search. The page is complete without it (default
// version, Overview).
(function () {
  "use strict";
  const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } },
  };

  // Theme: dark by default; the reader's choice is remembered.
  const root = document.documentElement;
  const dark = () => root.dataset.theme !== "light";
  function syncSwitch() {
    $$("[data-theme-switch]").forEach((b) => b.setAttribute("aria-checked", String(dark())));
  }
  $$("[data-theme-switch]").forEach((b) =>
    b.addEventListener("click", () => {
      const next = dark() ? "light" : "dark";
      root.dataset.theme = next;
      store.set("pear-theme", next);
      syncSwitch();
    }));
  syncSwitch();

  // Disclosures (filled triangles): aria-controls points at the content.
  document.addEventListener("click", (ev) => {
    const btn = ev.target.closest("button[aria-controls]");
    if (btn && !btn.matches("[role=tab]")) {
      const target = document.getElementById(btn.getAttribute("aria-controls"));
      if (target) {
        const open = btn.getAttribute("aria-expanded") !== "true";
        btn.setAttribute("aria-expanded", String(open));
        target.hidden = !open;
        return;
      }
    }
    const toggle = ev.target.closest(".phone-toggle");
    if (toggle) toggle.setAttribute("aria-expanded", String(toggle.getAttribute("aria-expanded") !== "true"));
  });

  // Version tabs and views; the hash keeps the state (#weighted, #details, #weighted/details).
  // One panel per result set (node): versions that share their bounds share it. The default
  // version's Overview is in the page; other result sets and every Details part are fetched
  // when the reader opens them (Serge, 26 December 2026).
  const page = document.querySelector("main[data-default-version]");
  if (page) {
    const tabs = $$("[role=tab][data-version]");
    const panels = $$(".version-panel");
    const versions = panels.map((p) => p.dataset.version);
    const nodeOf = {};
    panels.forEach((p) => { nodeOf[p.dataset.version] = p.dataset.node; });
    // Bounded-degree versions (<base>-max-degree-<d>) are picked with the "Maximum degree"
    // menu next to the tab of their general version (21 November 2026).
    const degree = document.querySelector("select[data-degree]");
    const split = (v) => {
      const m = v.match(/^(.+)-max-degree-(\d+)$/);
      return m && versions.includes(m[1]) ? [m[1], m[2]] : [v, ""];
    };
    const join = (base, d) => (d ? base + "-max-degree-" + d : base);
    const state = { version: page.dataset.defaultVersion, view: "overview" };
    // fetch a fragment into its placeholder once; scripts never run from it
    const loads = new Map();
    function load(el) {
      const src = el && el.dataset.src;
      if (!src) return Promise.resolve();
      if (!loads.has(el)) {
        loads.set(el, fetch(src)
          .then((r) => { if (!r.ok) throw new Error(r.status); return r.text(); })
          .then((html) => { el.innerHTML = html; delete el.dataset.src; applyUnverified(); })
          .catch(() => {
            loads.delete(el);
            el.innerHTML = '<p class="muted loading">Could not load this part. Check your connection and choose the version again.</p>';
          }));
      }
      return loads.get(el);
    }
    function apply() {
      const [base, d] = split(state.version);
      tabs.forEach((t) => {
        const on = t.dataset.version === base;
        t.setAttribute("aria-selected", String(on));
        t.tabIndex = on ? 0 : -1;
      });
      if (degree) {
        degree.value = d;
        $$("option", degree).forEach((o) => { o.disabled = o.value !== "" && !versions.includes(join(base, o.value)); });
      }
      panels.forEach((p) => { p.hidden = p.dataset.version !== state.version; });
      const node = nodeOf[state.version];
      $$(".node-panel").forEach((p) => {
        p.hidden = p.dataset.node !== node;
        if (!p.hidden) {
          load(p.querySelector(".node-overview"));
          if (state.view === "details") load(p.querySelector(".details-only"));
        }
      });
      document.body.dataset.view = state.view;
      $$("[data-view-button]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.viewButton === state.view)));
    }
    function writeHash() {
      const parts = [];
      if (state.version !== page.dataset.defaultVersion) parts.push(state.version);
      if (state.view !== "overview") parts.push(state.view);
      history.replaceState(null, "", parts.length ? "#" + parts.join("/") : location.pathname + location.search);
    }
    function readHash() {
      const parts = location.hash.replace(/^#/, "").split("/");
      for (const part of parts) {
        if (versions.includes(part)) state.version = part;
        if (part === "details" || part === "overview") state.view = part;
      }
    }
    tabs.forEach((t) => {
      t.addEventListener("click", () => {
        // keep the chosen maximum degree when the new version has it
        const wanted = join(t.dataset.version, split(state.version)[1]);
        state.version = versions.includes(wanted) ? wanted : t.dataset.version;
        apply(); writeHash();
      });
      t.addEventListener("keydown", (ev) => {
        const i = tabs.indexOf(t);
        const j = ev.key === "ArrowRight" ? (i + 1) % tabs.length : ev.key === "ArrowLeft" ? (i - 1 + tabs.length) % tabs.length : -1;
        if (j >= 0) { tabs[j].focus(); tabs[j].click(); ev.preventDefault(); }
      });
    });
    $$("[data-view-button]").forEach((b) =>
      b.addEventListener("click", () => { state.view = b.dataset.viewButton; apply(); writeHash(); }));
    if (degree) {
      degree.addEventListener("change", () => {
        state.version = join(split(state.version)[0], degree.value);
        apply(); writeHash();
      });
    }
    readHash();
    // a citation link opens References when it is collapsed (phones)
    document.addEventListener("click", (ev) => {
      const a = ev.target.closest('a[href^="#ref-"]');
      const li = a && document.getElementById(a.getAttribute("href").slice(1));
      const section = li && li.closest("section.collapsible");
      const toggle = section && section.querySelector(".phone-toggle");
      if (toggle && toggle.getAttribute("aria-expanded") !== "true") toggle.setAttribute("aria-expanded", "true");
    });

    // Details filters ("Show only"), per result set.
    function filter(panel) {
      const on = {};
      $$("[data-filter]", panel).forEach((c) => { on[c.dataset.filter] = c.checked; });
      let shown = 0;
      $$("table.results tbody tr[data-row]", panel).forEach((tr) => {
        const ok =
          (!on.det || tr.dataset.det === "true") &&
          (!on.poly || tr.dataset.poly === "true") &&
          (!on.constr || tr.dataset.constr === "true") &&
          (!on.nonalg || tr.dataset.nonalg === "true") &&
          (!on.lean || tr.dataset.lean === "true") &&
          (!on.nongal || tr.dataset.nongal === "true") &&
          (on.derived || tr.dataset.derived !== "true");
        tr.hidden = !ok;
        tr.dataset.filteredOut = String(!ok);
        // non-galactic: named constants such as ω at their practical value (22 December 2026)
        $$("[data-practical]", tr).forEach((el) => { el.hidden = (el.dataset.practical === "1") !== !!on.nongal; });
        if (ok) shown++;
      });
      // one entry per bound: the first visible result of a group shows the bound
      const seen = new Set();
      $$("table.results tbody tr[data-row]", panel).forEach((tr) => {
        if (tr.hidden) return;
        tr.classList.toggle("cont", seen.has(tr.dataset.group));
        seen.add(tr.dataset.group);
      });
      $$("table.results tbody tr.extra", panel).forEach((tr) => {
        const parent = panel.querySelector(`tr[data-row="${CSS.escape(tr.dataset.parent)}"]`);
        tr.classList.toggle("filtered", !!(parent && parent.hidden));
      });
      const empty = panel.querySelector("[data-filter-empty]");
      if (empty) empty.hidden = shown > 0;
    }
    document.addEventListener("change", (ev) => {
      if (ev.target.matches("[data-filter]")) filter(ev.target.closest(".node-panel"));
    });
    // after applyUnverified exists
    setTimeout(apply, 0);
  }

  // Which results the bounds come from (Serge, 2 January 2027): a slider for the whole site, in
  // the Overview and on the front and category pages, with three steps: 0 peer-reviewed, 1 also
  // not peer-reviewed, 2 also AI drafts (the default). At step 0, results marked unverified can
  // still be included one by one in Details. Both choices are stored in this browser only.
  // Without JavaScript the pages show step 0. An included result shows in its group and hides
  // the entries it beats.
  const KEY = "pear-include-unverified";
  const LEVEL = "pear-include-level";
  const OLD = "pear-include-preprints-unverified"; // the switch before the slider: "0" was off
  const STEPS = ["peer-reviewed", "not peer-reviewed", "AI-draft"];
  let included = new Set();
  try { included = new Set(JSON.parse(localStorage.getItem(KEY) || "[]")); } catch (e) { /* none */ }
  let level = 2;
  try {
    const saved = localStorage.getItem(LEVEL);
    if (["0", "1", "2"].includes(saved)) level = Number(saved);
    else if (localStorage.getItem(OLD) === "0") level = 0;
  } catch (e) { /* none */ }
  // Steps 1 and 2 show the Overviews computed for them, with ω at its best claimed value
  // (data-levels); step 0 the peer-reviewed one (ω at its best published value), plus the
  // unverified results included one by one, which hide the entries they beat.
  function visible(el) {
    if (level) return el.dataset.levels.includes(String(level));
    const beaten = (el.dataset.beatenBy || "").split(" ").some((id) => id && included.has(id));
    // an entry may stand for several results with the same bound: shown if any is included
    if (el.dataset.optional) return !beaten && el.dataset.optional.split(" ").some((id) => included.has(id));
    return !el.hasAttribute("data-not-reviewed") && !beaten;
  }
  function applyUnverified() {
    $$("[data-level]").forEach((c) => {
      c.value = String(level);
      c.setAttribute("aria-valuetext", level ? STEPS.slice(0, level + 1).join(", ") : STEPS[0]);
      c.style.setProperty("--done", level * 50 + "%");
    });
    $$("[data-level-step]").forEach((el) => { el.classList.toggle("on", Number(el.dataset.levelStep) <= level); });
    $$("[data-include-unverified]").forEach((c) => { c.checked = included.has(c.dataset.includeUnverified); });
    $$(".ov-entry[data-levels]").forEach((el) => { el.hidden = !visible(el); });
    // the bound history follows the slider too (with ω at its best claimed value)
    $$("[data-history]").forEach((el) => { el.hidden = !el.dataset.history.split(" ").includes(String(level)); });
    // bounds with ω show it at its best claimed value, 2.25, from step 1 on (8 December 2026)
    $$("[data-claimed]").forEach((el) => { el.hidden = (el.dataset.claimed === "1") !== level > 0; });
    $$(".ov-group").forEach((g) => { g.hidden = !$$(".ov-entry", g).some((el) => !el.hidden); });
  }
  function setLevel(to) {
    if (to === level) return;
    level = to;
    try { localStorage.setItem(LEVEL, String(level)); } catch (e) { /* private mode */ }
    applyUnverified();
  }
  // delegated, so the parts fetched later work too
  document.addEventListener("input", (ev) => { if (ev.target.matches("[data-level]")) setLevel(Number(ev.target.value)); });
  document.addEventListener("click", (ev) => {
    const step = ev.target.closest("[data-level-step]");
    if (step) setLevel(Number(step.dataset.levelStep));
  });
  document.addEventListener("change", (ev) => {
    const c = ev.target;
    if (c.matches("[data-include-unverified]")) {
      if (c.checked) included.add(c.dataset.includeUnverified); else included.delete(c.dataset.includeUnverified);
      try { localStorage.setItem(KEY, JSON.stringify(Array.from(included))); } catch (e) { /* private mode */ }
      applyUnverified();
    }
  });
  applyUnverified();

  // Suggestion box: name the issue after the problem when one is given.
  document.querySelectorAll("[data-suggest]").forEach((f) => f.addEventListener("submit", () => {
    const problem = f.querySelector("[name=problem]");
    const title = f.querySelector("[name=title]");
    if (problem && title && problem.value.trim()) title.value = "Result for " + problem.value.trim();
  }));

  // Search (Serge, 26 December 2026): names, aliases and definition words, ranked as the reader
  // types (assets/search-core.js); "vc k" style shorthand picks the problem from the first words.
  // The index and the ranking code load when the search field is first used.
  const form = document.querySelector("[data-search]");
  if (form) {
    const base = form.getAttribute("action");
    const input = form.querySelector("input");
    const list = document.getElementById("search-results");
    let loading = null, core = null, index = null, results = [], active = -1;
    const load = () => loading || (loading = Promise.all([
      import(base + "assets/search-core.js"),
      fetch(base + "assets/search.json").then((r) => r.json()),
    ]).then(([m, data]) => { core = m; index = data; }));
    const go = (r) => { location.href = base + "problems/" + r.entry.id + "/"; };
    const close = () => { list.hidden = true; input.setAttribute("aria-expanded", "false"); input.removeAttribute("aria-activedescendant"); active = -1; };
    const highlight = (i) => {
      active = i;
      list.querySelectorAll("li[role=option]").forEach((li, j) => li.setAttribute("aria-selected", String(j === i)));
      if (i >= 0) input.setAttribute("aria-activedescendant", "search-result-" + i);
      else input.removeAttribute("aria-activedescendant");
    };
    const show = () => {
      if (!core) return;
      const q = input.value;
      results = core.rank(index, q, 8);
      list.replaceChildren();
      if (!q.trim()) return close();
      results.forEach((r, i) => {
        const li = document.createElement("li");
        li.id = "search-result-" + i;
        li.setAttribute("role", "option");
        li.textContent = r.entry.names[0];
        if (r.name !== r.entry.names[0]) {
          const aka = document.createElement("span");
          aka.className = "alias";
          aka.textContent = " (" + r.name + ")";
          li.append(aka);
        }
        li.addEventListener("mousedown", (e) => { e.preventDefault(); go(r); });
        list.append(li);
      });
      if (!results.length) {
        const li = document.createElement("li");
        li.className = "empty";
        li.textContent = "No problem matches yet.";
        list.append(li);
      }
      list.hidden = false;
      input.setAttribute("aria-expanded", "true");
      highlight(-1);
    };
    input.addEventListener("focus", () => load());
    input.addEventListener("input", () => { input.setCustomValidity(""); load().then(show); });
    input.addEventListener("blur", close);
    input.addEventListener("keydown", (e) => {
      if (list.hidden || !results.length) return;
      if (e.key === "ArrowDown") { e.preventDefault(); highlight((active + 1) % results.length); }
      else if (e.key === "ArrowUp") { e.preventDefault(); highlight(active <= 0 ? results.length - 1 : active - 1); }
      else if (e.key === "Escape") { close(); }
    });
    form.addEventListener("submit", (ev) => {
      ev.preventDefault();
      if (!input.value.trim()) return;
      load().then(() => {
        const r = active >= 0 ? results[active] : core.rank(index, input.value, 1)[0];
        if (r) go(r);
        else input.setCustomValidity("No problem matches yet."), form.reportValidity();
      });
    });
  }
})();
