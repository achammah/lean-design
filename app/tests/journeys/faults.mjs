// Planted faults: [text in the served copy of src/app.js, replacement]. Applied in the browser route only.
export const FAULTS = {
  'note-not-saved': ['st.notes.push({ n: ++st.seq,', 'void ({ n: ++st.seq,'],
  'group-dot-missing': ['${st.notes.some((n) => R[n.rule].group === x) ? \'<span class="dot" title="Has notes"></span>\' : ""}', ''],
  'group-click-dead': ['goGroup(d.group); }', '}'],
  'fulltext-empty': ['if (!pre.textContent) pre.textContent = R[d.dataset.full].full;', ''],
  'update-starts-empty': ['<textarea id="new-${id}" data-new>${esc(R[id].rule)}</textarea>', '<textarea id="new-${id}" data-new></textarea>'],
  'update-new-words-lost': ['neu: changed ? neu.trim() : "" })', 'neu: "" })'],
  'search-ignored': ['if (e.target.type === "search") { query = e.target.value;', 'if (e.target.type === "search") { query = "";'],
  'noted-filter-wrong': ['(filter === "noted" ? count(id) > 0 :', '(filter === "noted" ? count(id) === 0 :'],
  'unseen-filter-wrong': ['!st.seen.includes(id))', 'true)'],
  'copy-no-version': ['Rules version ${VERSION}.', ''],
  'edit-not-saved': ['n.text = $("[data-txt]", box).value.trim();', ''],
  'remove-dead': ['st.notes = st.notes.filter((n) => n.n !== +d.del);', ''],
  'open-rule-ignored': ['if (open) { const it', 'if (false) { const it'],
  'notes-lost-on-reload': ['try { st = Object.assign(st, JSON.parse(localStorage.getItem(KEY)) || {});', 'try { st = Object.assign(st, {});'],
};
