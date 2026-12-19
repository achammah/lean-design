/* The tree of a layout and its typed line. The line is what the engine draws; a person handles the tree, and this file turns one into the other. */
let uid = 0;
export const isC = (t) => t === 'r' || t === 'c' || t === 'z' || t === 'box' || /^g\d+$/.test(t);
const NAMES = { r: 'Row', c: 'Column', z: 'Stack', box: 'Box' };
export const kindName = (t) => (/^g\d+$/.test(t) ? 'Grid' : NAMES[t] || '');
export const node = (t, o = {}) => ({ id: ++uid, t, ...(isC(t) ? { k: [] } : {}), ...o });
const MARKS = { strong: '!', right: '>', mid: '^' };
export const ser = (n) => (isC(n.t) ? `${n.t}(${n.k.map(ser).join(', ')})` : n.t) + Object.entries(MARKS).map(([k, c]) => (n[k] ? c : '')).join('') + (n.at ? '@' + n.at : '') + (n.n > 1 ? '*' + n.n : '');
/* the line a person reads and types: the pieces of the top, side by side */
export const typed = (roots) => roots.map(ser).join(', ');
/* the line the engine draws and the system keeps: one root, so several pieces at the top stand in one column */
export const whole = (roots) => (roots.length > 1 ? `c(${typed(roots)})` : typed(roots));

const TOK = /\s*(?:(g\d+|c|r|z|box|card)\(|(\))|(,)|([a-z][a-z0-9-]*)|(!|>|\^)|@(tl|tm|tr|ml|mm|mr|bl|bm|br)|(\*)(\d*))/y;
export class Say extends Error {}
/* the roots of a typed line, or a Say with one plain sentence */
export function read(s) {
  const toks = []; let pos = 0; s = String(s || '');
  while (pos < s.trimEnd().length) { TOK.lastIndex = pos; const m = TOK.exec(s); if (!m) throw new Say(`Something is not right near "${s.slice(pos).trim().slice(0, 14)}"`); toks.push(m); pos = TOK.lastIndex; }
  let i = 0;
  const marks = (n) => { while (i < toks.length && (toks[i][5] || toks[i][6] || toks[i][7])) { const q = toks[i++]; if (q[5]) n[{ '!': 'strong', '>': 'right', '^': 'mid' }[q[5]]] = true; else if (q[6]) n.at = q[6]; else n.n = q[8] ? +q[8] : 2; } return n; };
  const item = (where) => {
    const m = toks[i];
    if (!m || m[2] || m[3]) throw new Say(`A piece is missing ${where}`);
    if (m[5] || m[6] || m[7]) throw new Say(`A mark stands with no piece ${where}`);
    i++;
    if (m[4]) return marks(node(m[4]));
    const t = m[1] === 'card' ? 'box' : m[1], n = node(t), nm = kindName(t);
    if (toks[i] && toks[i][2]) { i++; return marks(n); }
    for (;;) {
      n.k.push(item(n.k.length ? 'after the comma' : `inside ${nm}`));
      if (!toks[i]) throw new Say(`A bracket is still open after ${nm}`);
      if (toks[i][2]) { i++; break; }
      if (toks[i][3]) { i++; continue; }
      throw new Say(`A comma is missing before "${toks[i][0].trim()}"`);
    }
    return marks(n);
  };
  const roots = [];
  if (!toks.length) return roots;
  for (;;) {
    roots.push(item(roots.length ? 'after the comma' : 'at the start'));
    if (i >= toks.length) break;
    if (toks[i][3]) { i++; continue; }
    throw new Say(toks[i][2] ? 'A bracket is closed that was never opened' : `A comma is missing before "${toks[i][0].trim()}"`);
  }
  return roots;
}
