/* The polished Rules and Notes screens, on all 198 rules. All 198 scenes are drawn.
   Notes live in this browser (localStorage). Every change re-reads the stored state and touches only its own note,
   so two open tabs never overwrite each other. */
(function () {
  const RULES_OK = !!window.RULES_SRC && typeof window.RULES_SRC === "object";
  const R = RULES_OK ? window.RULES_SRC : {}, S = window.SCENES || {}, COUNTS = window.GROUP_COUNTS || {}, TOTAL = window.RULE_TOTAL || (RULES_OK ? Object.keys(R).length : "");
  const NOTLOADED = "rules not loaded";
  const plural = (n, w) => `${n} ${w}${n === 1 ? "" : "s"}`;
  const safe = (s) => String(s).replace(/^(\s*#{1,6}\s)/gm, "  $1"); // a note's own line "## ..." can never pass for a note block
  const GROUPS = ["Layout choice", "Component layout", "Hierarchy", "Layout", "Spacing", "Typography", "Colour", "Depth", "Grouping", "Density", "Actions", "Forms", "Tables and lists",
    "Data and money", "Navigation", "Dialogs", "Feedback and motion", "Errors and undo", "Empty states", "Copy", "Assistant", "Diagrams", "Sites", "Accessibility", "Languages", "Consistency", "Craft", "Speed", "Review method"].filter((g) => Object.values(R).some((r) => r.group === g));
  const num = (id) => +id.split("-")[1];
  const ALL = GROUPS.flatMap((g) => Object.values(R).filter((r) => r.group === g).sort((a, b) => num(a.id) - num(b.id)).map((r) => r.id));
  const KEY = "design-rules.state", VERSION = window.RULES_VERSION || "unknown", PAGE = document.body.dataset.page;
  const svg = (d) => `<svg class="i" viewBox="0 0 16 16">${d}</svg>`;
  const I = { check: svg('<path d="M3 8.5l3.2 3L13 4.5"/>'), x: svg('<path d="M4 4l8 8M12 4l-8 8"/>'), play: svg('<path d="M5.5 3.5l7 4.5-7 4.5z"/>'), search: svg('<circle cx="7" cy="7" r="4.2"/><path d="M10.2 10.2L13.5 13.5"/>'),
    note: svg('<path d="M3 3.5h10v7H7.5L4.5 13v-2.5H3z"/>'), copy: svg('<rect x="5.5" y="5.5" width="7.5" height="7.5" rx="1.5"/><path d="M3 10.5v-6A1.5 1.5 0 014.5 3h6"/>'), next: svg('<path d="M6 3.5L10.5 8 6 12.5"/>') };
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const clean = (s) => String(s).replace(/\s*`\[derived[^\]]*\]`/g, "").replace(/[`*]/g, "");
  const first = (s) => { const t = clean(s), m = t.match(/^(.{20,320}?[^.]{2}\.)(\s|$)/); if (m) return m[1]; if (t.length <= 240) return t; const cut = t.slice(0, 240); return cut.slice(0, cut.lastIndexOf(" ")) + " …"; };
  const sentence = (id) => (S[id] ? S[id].sentence : first(R[id].rule));
  const $ = (q, el) => (el || document).querySelector(q), $$ = (q, el) => Array.from((el || document).querySelectorAll(q));
  let st = { notes: [], seen: [], seq: 0, last: "" }, storageOk = true;
  const norm = (o) => { const x = Object.assign({ notes: [], seen: [], seq: 0, last: "" }, o || {}); if (!Array.isArray(x.notes)) x.notes = []; if (!Array.isArray(x.seen)) x.seen = []; x.seq = Math.max(+x.seq || 0, ...x.notes.map((n) => +n.n || 0)); return x; };
  const readStored = () => { try { return norm(JSON.parse(localStorage.getItem(KEY))); } catch (e) { return null; } };
  try { st = norm(JSON.parse(localStorage.getItem(KEY))); localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { storageOk = false; }
  const save = () => { if (typeof trial !== "undefined" && trial) return true; try { localStorage.setItem(KEY, JSON.stringify(st)); return true; } catch (e) { storageOk = false; return false; } };
  // Every change: take the stored state as it is now, apply the one change to it, write it back.
  // After a failed save the notes held on screen are merged back (by note number) into each re-read, until a save succeeds.
  let pend = null;
  const merged = (f) => { if (!pend) return f; const by = new Map(f.notes.map((n) => [n.n, n])); st.notes.forEach((n) => by.set(n.n, n)); pend.removed.forEach((k) => by.delete(k));
    f.notes = Array.from(by.values()).sort((a, b) => a.n - b.n); f.seen = Array.from(new Set(f.seen.concat(st.seen))); f.seq = Math.max(f.seq, st.seq); return f; };
  const mutate = (fn) => { if (!(typeof trial !== "undefined" && trial)) { const f = readStored(); if (f) st = merged(f); } fn(st); const ok = save(); if (ok) pend = null; else if (!pend) pend = { removed: new Set() }; return ok; };
  const known = (id) => !!R[id];
  const drafts = {}, edits = {}; // a note being typed (by rule) and notes being edited (by note number): kept until added, saved or cancelled
  const qs = (v) => CSS.escape(v);
  const H = new URLSearchParams(location.hash.slice(1));
  let open = H.get("open") || "", query = H.get("q") || "", filter = H.get("filter") || "all", firstPaint = true;
  const state = H.get("state") || (RULES_OK ? "" : "error");
  if (state === "empty") st = { notes: [], seen: [], seq: 0, last: "" };
  if (H.get("demo")) st = Object.assign({}, st, { seq: 3, notes: [
    { n: 1, rule: "COLOR-3", kind: "Comment", text: "Say the number of late days on the line.", neu: "" },
    { n: 2, rule: "SPACE-4", kind: "Update", text: "Shorter.", neu: "Space inside a group is smaller than space between groups." },
    { n: 3, rule: "AFFORD-10", kind: "Challenge", text: "Two primary actions are fine on a comparison screen.", neu: "" }] });
  const trial = state === "empty" || !!H.get("demo");
  const kind = {}; if (open && H.get("kind")) kind[open] = H.get("kind");
  const fullOpen = new Set();
  const kindOf = (id) => kind[id] || "Comment";
  const count = (id) => st.notes.filter((n) => !id || n.rule === id).length;
  function toast(t, act, ms) { const el = $(".toast"); el.textContent = t; el.classList.toggle("act", !!act);
    if (act) { const b = document.createElement("button"); b.textContent = act.label; b.addEventListener("click", () => { el.classList.remove("on"); act.fn(); }); el.appendChild(b); }
    el.classList.add("on"); clearTimeout(el._h); el._h = setTimeout(() => { el.classList.remove("on"); }, ms || 1800); }
  function copyText() {
    const pos = (id) => (ALL.indexOf(id) < 0 ? ALL.length : ALL.indexOf(id));
    return [`Design rules: my notes. ${plural(st.notes.length, "note")} on ${plural(new Set(st.notes.map((n) => n.rule)).size, "rule")}. Rules version ${VERSION}.`].concat(st.notes.slice().sort((a, b) => pos(a.rule) - pos(b.rule) || a.n - b.n).map((n) =>
      [`## ${n.rule} ${known(n.rule) ? R[n.rule].title : RULES_OK ? "(no longer in the library)" : "(rules not loaded)"}`, `Kind: ${n.kind}`].concat(n.neu ? (known(n.rule) ? [`Old words: ${R[n.rule].rule}`] : []).concat([`New words: ${safe(n.neu)}`]) : []).concat(n.text ? [`${n.kind === "Comment" ? "Comment" : "Reason"}: ${safe(n.text)}`] : []).join("\n"))).join("\n\n");
  }
  function doCopy(btn) {
    if (!st.notes.length) { toast("No note to copy yet"); return; } const text = copyText(); window.LAST_COPY = text;
    (navigator.clipboard ? navigator.clipboard.writeText(text) : Promise.reject()).then(() => { const old = btn.innerHTML; btn.classList.add("done"); btn.innerHTML = `${I.check} Copied ${st.notes.length}`; setTimeout(() => { btn.classList.remove("done"); btn.innerHTML = old; }, 1800); },
      () => toast("Copy failed in this browser: select the text on the Notes screen"));
  }
  function stage(id) {
    if (!S[id]) return "";
    return `<div class="stage is-right" data-stage="${id}" style="--period:${S[id].period}ms"><div class="stage-bar"><span class="verdict"><span class="v-w">${I.x} Wrong</span><span class="v-r">${I.check} Right</span></span>
      <span class="seg" role="group" aria-label="State shown"><button data-set="wrong" aria-pressed="false">Wrong</button><button data-set="right" aria-pressed="true">Right</button><button data-set="play" aria-pressed="false" aria-label="Play">${I.play}</button></span></div>
      <div class="scene" data-fill="${id}"></div><div class="clock"><i></i></div></div>`;
  }
  function side(cur) {
    return `<nav class="side"><div class="brand">Design rules<i>${TOTAL}</i></div><div class="seenline">${RULES_OK ? `Seen ${st.seen.filter(known).length} of ${TOTAL}` : "Rules not loaded"}</div><div class="navlist">
      ${GROUPS.map((x) => `<button class="nav" data-group="${x}" aria-current="${x === cur}">${x}<span class="n">${COUNTS[x] ?? ""}</span>${st.notes.some((n) => known(n.rule) && R[n.rule].group === x) ? '<span class="dot" title="Has notes"></span>' : ""}</button>`).join("")}</div></nav>`;
  }
  function noteBox(id) {
    const k = kindOf(id), d = drafts[id] || {}, tv = esc(d.txt || ""), nv = esc(d.neu != null ? d.neu : R[id].rule);
    const fields = k === "Update"
      ? `<div class="pair"><div><label>Rule today</label><div class="old">${esc(R[id].rule)}</div></div><div><label for="new-${id}">Your wording</label><textarea id="new-${id}" data-new>${nv}</textarea></div></div>
         <label for="txt-${id}">Reason</label><textarea id="txt-${id}" data-txt style="min-height:2.5rem">${tv}</textarea>`
      : `<label for="txt-${id}">${k === "Challenge" ? "Reason" : "Comment"}</label><textarea id="txt-${id}" data-txt>${tv}</textarea>`;
    return `<div class="notebox wide" data-box="${id}"><div class="kinds" role="group" aria-label="Kind of note">${["Comment", "Challenge", "Update"].map((x) => `<button data-kind="${x}" aria-pressed="${x === k}">${x}</button>`).join("")}</div>
      <div class="note-form">${fields}<div class="row"><span class="mark">${esc(id)}</span><button class="btn quiet" data-compose="${id}">Cancel</button><button class="btn pri" data-add="${id}" style="margin-left:0">Add note</button></div></div></div>`;
  }
  const shown = () => { const q = query.toLowerCase(); return ALL.filter((id) => (!q || (id + " " + R[id].title + " " + sentence(id) + " " + R[id].group).toLowerCase().includes(q))
    && (filter === "all" || (filter === "noted" ? count(id) > 0 : !st.seen.includes(id)))); };
  // the parts of the design that a rule binds: the way from a rule to the atoms, components and templates
  const USE = window.RULE_USE || {}; const usedBy = (id) => (USE[id] ? `<p class="binds"><span>Binds</span>${USE[id].slice(0, 8).map(([n, h]) => `<a href="design.html#/${h}">${esc(n)}</a>`).join("")}${USE[id].length > 8 ? `<em>and ${USE[id].length - 8} more</em>` : ""}</p>` : "");
  function item(x, i) {
    return `<article class="item${S[x] ? "" : " words"}" data-item="${x}" style="--i:${Math.min(i, 7)}">${stage(x)}<div><span class="id">${x}</span>${R[x].new ? '<span class="newtag">New, proof not built yet</span>' : ""}<span class="mark seen" data-seen="${x}">${st.seen.includes(x) ? I.check + " Seen" : ""}</span>
      <h3>${esc(clean(R[x].title))}</h3><p>${esc(sentence(x))}</p><dl class="ex"><dt>Wrong</dt><dd>${esc(first(R[x].wrong))}</dd><dt>Right</dt><dd>${esc(first(R[x].right))}</dd></dl>${usedBy(x)}
      <div class="acts"><button class="btn" data-compose="${x}">${I.note} Note${count(x) ? ` <span class="n">${count(x)}</span>` : ""}</button></div>
      <details class="full" data-full="${x}" ${fullOpen.has(x) ? "open" : ""}><summary>${I.next} Full text</summary><pre>${fullOpen.has(x) ? esc(R[x].full) : ""}</pre></details></div>
      ${open === x ? `<div class="compose">${noteBox(x)}</div>` : ""}</article>`;
  }
  function listHtml(list) {
    if (state === "loading") return Array.from({ length: 4 }, () => `<div class="skel"><b></b><div><i></i><i></i><i></i><i></i></div></div>`).join("");
    if (state === "error") return `<div class="err"><h2>The rules could not be loaded</h2><p>The page looked for the file data/rules.js and did not find it. Your notes are safe in this browser.</p><button class="btn pri" data-reload>Try again</button></div>`;
    if (!list.length) return `<p class="none">No rule matches. <button class="btn" data-clear>Show all rules</button></p>`;
    let html = "", g = "", i = 0; const per = {}; list.forEach((id) => { per[R[id].group] = (per[R[id].group] || 0) + 1; });
    for (const id of list) { if (R[id].group !== g) { g = R[id].group; const seen = st.seen.filter((s) => known(s) && R[s].group === g).length;
      html += `<h2 class="gh" data-gh="${g}">${g}<span>${per[g] === COUNTS[g] ? COUNTS[g] : per[g] + " of " + COUNTS[g]} rules${seen ? " · " + seen + " seen" : ""}</span></h2>`; } html += item(id, i++); }
    return html;
  }
  function rules() {
    const list = shown(), cur = st.last && known(st.last) ? R[st.last].group : GROUPS[0];
    return `<div class="app vc">${side(cur)}<div class="main"><header class="top"><span class="crumbs"><b>Rules</b> / ${list.length === TOTAL ? TOTAL : list.length + " of " + TOTAL}</span>
      <span class="seg" role="group" aria-label="Filter">${[["all", "All"], ["noted", "With a note"], ["unseen", "Not seen"]].map(([v, t]) => `<button data-filter="${v}" aria-pressed="${filter === v}">${t}</button>`).join("")}</span>
      <label class="search">${I.search}<input id="q" type="search" placeholder="Search ${TOTAL} rules" value="${esc(query)}" aria-label="Search"></label><a class="btn notes-l" href="notes.html">Notes</a></header>
      <div class="cols"><div class="list ${firstPaint ? "first" : ""}">${listHtml(list)}</div>
      <aside class="rail"><div class="head">Notes <span class="mark">${count()}</span><a class="btn" href="notes.html">Review</a><button class="btn${count() ? " pri" : ""}" data-copy>${I.copy} Copy all</button></div>
        <div class="body">${storageOk ? "" : '<p class="warn">This browser could not keep the latest notes after the page closes (storage blocked or full). Copy all still works.</p>'}${count() ? `<div class="notes">${st.notes.map((n) => `<div class="note"><div class="k"><b>${n.kind}</b><span>${esc(n.rule)}</span><button data-del="${n.n}" aria-label="Remove note">${I.x}</button></div>${n.neu ? `<p>${esc(first(n.neu))}</p>` : ""}${n.text ? `<p>${esc(n.text)}</p>` : ""}</div>`).join("")}</div>` : '<p class="empty">No note yet. A note on a rule appears here.</p>'}</div></aside></div></div></div>`;
  }
  function notes() {
    const ids = ALL.filter((id) => count(id)), gone = Array.from(new Set(st.notes.filter((n) => !known(n.rule)).map((n) => n.rule)));
    const one = (n) => { const e = edits[n.n];
      return e
      ? `<div class="note" data-edit="${n.n}"><div class="k"><b>${n.kind}</b></div>${n.neu || e.neu ? `<label for="enew-${n.n}">Your wording</label><textarea id="enew-${n.n}" data-new>${esc(e.neu || "")}</textarea>` : ""}<label for="etx-${n.n}">${n.kind === "Comment" ? "Comment" : "Reason"}</label><textarea id="etx-${n.n}" data-txt>${esc(e.txt || "")}</textarea>
          <div class="k"><span class="sp"></span><button class="btn quiet" data-cancel="${n.n}">Cancel</button><button class="btn pri" data-save="${n.n}">Save</button></div></div>`
      : `<div class="note"><div class="k"><b>${n.kind}</b><span class="sp"></span><button class="btn quiet" data-editn="${n.n}">Edit</button><button class="btn quiet" data-del="${n.n}">Remove</button></div>
          ${n.neu ? `<div class="words">${known(n.rule) ? `<div><label>Rule today</label>${esc(R[n.rule].rule)}</div>` : ""}<div class="new"><label>Your wording</label>${esc(n.neu)}</div></div>` : ""}${n.text ? `<p>${esc(n.text)}</p>` : ""}</div>`; };
    const list = (id) => `<div class="notes" style="margin-top:0">${st.notes.filter((n) => n.rule === id).map(one).join("")}</div></section>`;
    const body = ids.map((id) => `<section class="grp"><div class="gh"><span class="id">${id} · ${R[id].group}</span><a href="index.html#open=${encodeURIComponent(id)}">Open the rule</a></div><h3>${esc(clean(R[id].title))}</h3>${list(id)}`).join("")
      + (gone.length ? `<h2 class="orph">${RULES_OK ? "Rules no longer in the library" : "The rules could not be loaded"}</h2>` + gone.map((id) => `<section class="grp"><div class="gh"><span class="id">${esc(id)}</span></div>${list(id)}`).join("") : "");
    return `<div class="app vc">${side("")}<div class="main"><header class="top"><span class="crumbs"><a href="index.html">Rules</a> / <b>Notes</b> / ${count()} on ${ids.length + gone.length} rules</span></header>
      <div class="np"><div class="l">${body || `<p class="none">No note yet. <a class="btn pri" href="index.html">Go to the rules</a></p>`}</div>
      <aside class="r"><div class="head">Text to copy<button class="btn${count() ? " pri" : ""}" data-copy>${I.copy} Copy all</button></div><pre>${count() ? esc(copyText()) : "Your notes appear here as one text, a block per note."}</pre></aside></div></div></div>`;
  }
  function render(keep) {
    const sc = $(".list, .np > .l"), y = sc && keep ? sc.scrollTop : 0, t0 = performance.now();
    const ae = document.activeElement, was = ae && ae.id && /^(TEXTAREA|INPUT)$/.test(ae.tagName) ? { id: ae.id, a: ae.selectionStart, b: ae.selectionEnd } : null;
    $("#root").innerHTML = PAGE === "notes" ? notes() : rules();
    $$("textarea[data-new]").forEach(grow);
    if (was) { const el = document.getElementById(was.id); if (el) { el.focus(); try { el.setSelectionRange(was.a, was.b); } catch (e) {} } }
    const sc2 = $(".list, .np > .l"); if (sc2) { sc2.scrollTop = y; if (PAGE !== "notes") sc2.addEventListener("scroll", spy, { passive: true }); }
    window.LAST_RENDER_MS = Math.round(performance.now() - t0); firstPaint = false;
    fillScenes(sc2);
  }
  function grow(ta) { ta.style.height = "auto"; ta.style.height = ta.scrollHeight + 2 + "px"; }
  // A scene's drawing is written only when its rule comes near the screen, so the list stays fast with 198 scenes.
  let filler = null;
  const fillOne = (el) => { const id = el.dataset.fill; if (!id || !S[id]) return; el.innerHTML = S[id].html; el.removeAttribute("data-fill"); if (filler) filler.unobserve(el); };
  function fillScenes(root) {
    if (filler) filler.disconnect();
    const todo = $$("[data-fill]");
    if (!("IntersectionObserver" in window)) { todo.forEach(fillOne); return; }
    filler = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) fillOne(e.target); }), { root: root || null, rootMargin: "800px 0px" });
    todo.forEach((el) => filler.observe(el));
    if (open) { const o = $(`[data-stage="${qs(open)}"] [data-fill]`); if (o) fillOne(o); }
  }
  let spyQueued = false;
  function spy() { if (spyQueued) return; spyQueued = true; requestAnimationFrame(() => { spyQueued = false; const list = $(".list"); if (!list) return; const top = list.getBoundingClientRect().top + 4; let cur = "";
    for (const h of $$(".gh", list)) { if (h.getBoundingClientRect().top <= top) cur = h.dataset.gh; else break; } if (cur) $$(".nav").forEach((b) => b.setAttribute("aria-current", b.dataset.group === cur)); }); }
  function setState(el, s, playing) {
    el.classList.toggle("is-wrong", s === "wrong"); el.classList.toggle("is-right", s === "right"); el.classList.toggle("playing", !!playing);
    $$(".seg button", el).forEach((b) => b.setAttribute("aria-pressed", playing ? b.dataset.set === "play" : b.dataset.set === s));
    const c = $(".clock i", el); if (c) { c.style.animation = "none"; void c.offsetWidth; c.style.animation = ""; } el._t = 0;
  }
  function seen(id) { if (st.seen.includes(id)) return; mutate((s) => { if (!s.seen.includes(id)) s.seen.push(id); s.last = id; }); const m = $(`[data-seen="${qs(id)}"]`); if (m) m.innerHTML = I.check + " Seen"; const l = $(".seenline"); if (l && RULES_OK) l.textContent = `Seen ${st.seen.filter(known).length} of ${TOTAL}`; }
  function goGroup(g) { const h = $(`[data-gh="${qs(g)}"]`), list = $(".list"); if (h && list) list.scrollTo({ top: h.offsetTop, behavior: "smooth" }); }
  setInterval(() => { if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    $$(".stage.playing").forEach((el) => { el._t = (el._t || 0) + 200; if (el._t >= S[el.dataset.stage].period) { setState(el, el.classList.contains("is-wrong") ? "right" : "wrong", true); seen(el.dataset.stage); } }); }, 200);
  document.addEventListener("click", (e) => {
    const t = e.target.closest("button"); if (!t) return; const d = t.dataset;
    if (d.set) { const el = t.closest(".stage"); el._held = d.set !== "play"; d.set === "play" ? setState(el, "wrong", true) : setState(el, d.set, false); seen(el.dataset.stage); }
    else if (d.kind) { kind[t.closest("[data-box]").dataset.box] = d.kind; render(true); }
    else if (d.compose) { if (t.classList.contains("quiet")) delete drafts[d.compose]; open = open === d.compose ? "" : d.compose; mutate((s) => { s.last = d.compose; }); render(true); const b = $("[data-box] textarea[data-txt]"); if (b) b.focus(); }
    else if (d.add) { const box = t.closest("[data-box]"), txt = ($("[data-txt]", box) || {}).value || "", neu = ($("[data-new]", box) || {}).value || "", changed = neu && neu.trim() !== R[d.add].rule.trim();
      if (!txt.trim() && !changed) { toast("Write the note first"); return; }
      const k = kindOf(d.add), ok = mutate((s) => { s.notes.push({ n: ++s.seq, rule: d.add, kind: k, text: txt.trim(), neu: changed ? neu.trim() : "" }); if (!s.seen.includes(d.add)) s.seen.push(d.add); });
      open = ""; delete drafts[d.add]; render(true); toast(ok ? "Note added" : "Note NOT kept: storage is full. Copy all now."); }
    else if (d.del) { let gone = null, at = 0; const ok = mutate((s) => { at = s.notes.findIndex((n) => n.n === +d.del); if (at >= 0) gone = s.notes.splice(at, 1)[0]; }); delete edits[+d.del]; render(true);
      if (!ok && pend && gone) pend.removed.add(gone.n);
      toast(ok ? "Note removed" : "Note removed here, but NOT in this browser's storage", gone && { label: "Undo", fn: () => { if (pend) pend.removed.delete(gone.n); mutate((s) => { if (!s.notes.some((n) => n.n === gone.n)) s.notes.splice(Math.min(at, s.notes.length), 0, gone); s.seq = Math.max(s.seq, gone.n); }); render(true); toast("Note restored"); } }, 8000); }
    else if (d.editn) { const n = st.notes.find((x) => x.n === +d.editn); if (n) edits[n.n] = { txt: n.text, neu: n.neu }; render(true); }
    else if (d.cancel !== undefined) { delete edits[+d.cancel]; render(true); }
    else if (d.save) { const box = t.closest("[data-edit]"), id = +d.save, txt = $("[data-txt]", box).value.trim(), nb = $("[data-new]", box), neu = nb ? nb.value.trim() : null, cur = st.notes.find((x) => x.n === id) || {};
      const changed = neu && (!known(cur.rule) || neu !== R[cur.rule].rule.trim());
      if (!txt && !changed) { toast("Write the note first"); return; }
      const ok = mutate((s) => { const n = s.notes.find((x) => x.n === id); if (n) { n.text = txt; if (neu !== null) n.neu = neu; } }); delete edits[id]; render(true); toast(ok ? "Note saved" : "Note NOT kept: storage is full. Copy all now."); }
    else if (d.copy !== undefined) doCopy(t);
    else if (d.filter) { filter = d.filter; render(); }
    else if (d.clear !== undefined) { query = ""; filter = "all"; render(); }
    else if (d.reload !== undefined) { location.hash = ""; location.reload(); }
    else if (d.group) { if (PAGE === "notes") { location.href = "index.html#group=" + encodeURIComponent(d.group); return; } if (!$(`[data-gh="${qs(d.group)}"]`)) { query = ""; filter = "all"; render(); } goGroup(d.group); }
  });
  document.addEventListener("toggle", (e) => { const d = e.target; if (!d.matches || !d.matches("details.full")) return; const pre = $("pre", d);
    if (d.open) { fullOpen.add(d.dataset.full); if (!pre.textContent) pre.textContent = R[d.dataset.full].full; seen(d.dataset.full); } else fullOpen.delete(d.dataset.full); }, true);
  document.addEventListener("input", (e) => { const ta = e.target;
    if (ta.tagName === "TEXTAREA") { if (ta.hasAttribute("data-new")) grow(ta); const f = ta.hasAttribute("data-new") ? "neu" : "txt", box = ta.closest("[data-box]"), ed = ta.closest("[data-edit]");
      if (box) (drafts[box.dataset.box] = drafts[box.dataset.box] || {})[f] = ta.value; else if (ed) (edits[ed.dataset.edit] = edits[ed.dataset.edit] || {})[f] = ta.value; return; }
    if (e.target.type === "search") { query = e.target.value; const at = e.target.selectionStart; render(); const s = $(".search input"); s.focus(); s.setSelectionRange(at, at); } });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && open) { open = ""; render(true); } if (e.key === "Enter" && (e.metaKey || e.ctrlKey) && e.target.closest("[data-box]")) { e.preventDefault(); $("[data-add]", e.target.closest("[data-box]")).click(); } });
  document.addEventListener("mouseover", (e) => { if (PAGE === "notes") return; const it = e.target.closest(".item");
    $$(".item .stage[data-stage]").forEach((el) => { const on = it && it.contains(el); if (on && !el.classList.contains("playing") && !el._held) setState(el, "wrong", true); if (!on && el.classList.contains("playing")) setState(el, "right", false); if (!on) el._held = false; }); });
  // Another tab changed the notes: take its state, keep every draft typed here.
  window.addEventListener("storage", (e) => { if (trial || (e.key && e.key !== KEY)) return; const f = readStored(); if (f) st = merged(f); render(true); });
  render();
  const g = H.get("group"), list0 = $(".list");
  if (g) { const h = $(`[data-gh="${qs(g)}"]`); if (h && list0) list0.scrollTop = h.offsetTop; }
  else if (open) { const it = $(`[data-item="${qs(open)}"]`); if (it && list0) list0.scrollTop = it.offsetTop - 44; }
  else if (st.last && PAGE !== "notes" && !query && filter === "all") { const it = $(`[data-item="${qs(st.last)}"]`); if (it && list0) list0.scrollTop = it.offsetTop - 44; }
})();
