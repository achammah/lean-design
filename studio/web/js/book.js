/* The rules, read once and kept for the session; `fresh` after a save. */
import { api } from './ui.js';
let book = null, subjects = [], wait = null;
export async function ruleBook(fresh) { if (book && !fresh) return book; if (!wait || fresh) wait = api('/rules').then((d) => { subjects = d.subjects || []; book = new Map(d.rules.map((r) => [r.id, { ...r, title: String(r.title || r.id).replace(/\s*\[derived\]\s*/gi, ' ').trim() }])); return book; }).finally(() => { wait = null; }); return wait; }
export const ruleSubjects = () => subjects;
