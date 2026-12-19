// The numbers the tests expect, read from the proofs and the data, never typed.
//   PROVEN  = the number of rules in lean/proof-receipt.json (written by the Lean build);
//   WAITING = the rules in data/rules-new.js: written in the source, their proof not built yet (marked "new" in the app);
//   TOTAL   = PROVEN + WAITING, the number the Rules screen shows;
//   GROUPS  = the number of subjects among them (data/rules.js GROUP_COUNTS, plus the groups of the waiting rules).
// If the receipt and the data disagree, the data is stale: run `lake build`, `python3 -I scripts/rules_data.py app` and `python3 -I scripts/pending_rules.py`.
import { readFileSync } from 'fs';
const read = (rel) => readFileSync(new URL(rel, import.meta.url), 'utf8');
export const RECEIPT = JSON.parse(read('../../lean/proof-receipt.json'));
export const PROVEN = RECEIPT.rules;
const wait = read('../data/rules-new.js').match(/Object\.assign\(window\.RULES_SRC, (\{.*\})\); window\.RULE_TOTAL/s);
const waiting = wait ? JSON.parse(wait[1]) : {};
export const WAITING_IDS = Object.keys(waiting);
export const WAITING = WAITING_IDS.length;
export const TOTAL = PROVEN + WAITING;
const gc = read('../data/rules.js').match(/window\.GROUP_COUNTS = (\{.*?\});/);
export const GROUPS = gc ? new Set([...Object.keys(JSON.parse(gc[1])), ...Object.values(waiting).map((r) => r.group)]).size : NaN;
export const DATA_PROVEN = +(read('../data/rules.js').match(/window\.RULE_TOTAL = (\d+)/) || [])[1];
