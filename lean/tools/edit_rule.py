#!/usr/bin/env python3
"""Shows and edits the sentences of the rules in the Lean source, and the values they cite.
Run from the project folder. The marks of a sentence are explained in tools/ruletext.py.

  edit_rule.py show <RULE-ID> [address]        prints each sentence of the rule with its address
  edit_rule.py apply <edits.json> [--check]    applies a list of edits, in order; --check writes nothing

One edit is one JSON object. Every edit names where it comes from in "origin".
  {"op": "replace", "rule": "COLOR-3", "addr": "rule.head", "find": "<exact words with marks>", "with": "<new words>", "origin": "..."}
        `find` must stand exactly once in the sentence at that address.
  {"op": "append", "rule": "COLOR-3", "addr": "rule.head", "text": "<words added at the end>", "origin": "..."}
  {"op": "add-line", "rule": "HIER-2", "after": "score.4", "line": "bullet" | "plain" | "rung", "level": 5, "mark": "5 — THRESHOLD:", "quoted": false, "text": "...", "origin": "..."}
  {"op": "value", "id": "typoLetterSpacingCaps", "quantity": "letterSpacingOfCapitals", "scope": "any", "rel": "between", "forms": [[0, 5, 0, 10]], "unit": "em", "what": "...", "role": "norm", "refines": null, "origin": "..."}
        a new value. A new quantity is added by itself.
  {"op": "set-value", "id": "hierFontWeightsPairTarget", "forms": [[400, 500, 600]], "rel": "oneOf", "refines": "typoFontWeightsApp", "origin": "..."}
        changes fields of a value that exists (any of: quantity, scope, rel, forms, unit, what, role, refines).

  {"op": "add-file", "file": "AccessibilityAndSemantics", "md": "accessibility-and-semantics.md", "title": "Accessibility and Semantics", "pillars": "1, 4", "origin": "..."}
        a new rule file DesignRules/Lib/<file>.lean (title and pillars line as the other files), listed last in All.lean with its md name, and imported there.
  {"op": "add-rule", "file": "TypographySystems", "after": "TYPE-8", "id": "TYPE-9", "title": "...", "origin": "...",
   "sections": [{"kind": "rule", "head": "<words with marks>"}, {"kind": "grounding", "head": "...", "lines": ["<bullet>", {"line": "plain", "text": "..."}]}, {"kind": "test", "head": "..."},
                {"kind": "wrong", "head": "..."}, {"kind": "right", "head": "..."}, {"kind": "crop", "head": "..."},
                {"kind": "score", "lines": [[0, "0 — ✗:", "<words>"], [5, "5 — THRESHOLD:", "<words>"], [10, "10 — ✓", "<words>"]]}, {"kind": "weight", "head": "..."}]}
        a new rule, written after the rule `after` of that file (`after` may be null only when the file holds no rule yet). The id goes into Ids.lean (constructor, name, RuleId.all),
        into Facts.valuesDone, into the blocks of the file's doc and into Origins. Needed: rule, grounding, test, wrong, right, score, weight, each once; a missing crop becomes " none.".
        Kinds are those of ruletext.KINDS; `other` needs a "label"; any section may carry "label" to override the usual one. A head or a line is words with marks.
        A line is a string (bullet), ["bullet"|"plain", words], [level, mark, words] (rung), {"line": "bullet"|"plain", "text": ...} or {"line": "rung", "quoted": bool, "level": n, "mark": ..., "text": ...}.
        The score rungs must rise from 0 to 10 and hold 5. Refused: an id that exists, an unknown `after`, a kind outside KINDS, a loose digit outside a mark.
        After a write, the tool prints the numbers that Checks.lean (rule_count, reference_count) must hold; it never edits Checks.lean.
  {"op": "add-section", "rule": "CRAFT-11", "after": "test", "kind": "other", "label": "Style settings.", "head": "<words, may be empty>", "lines": [["plain", "<words>"], ["bullet", "<words>"]], "origin": "..."}
        a new section of an existing rule, written after the first section of kind `after`; the generator prints it with its label (the usual label of the kind when "label" is left out).
        Refused: an unknown rule, an `after` the rule holds no section of, a kind outside KINDS, a second section of a kind that Checks.lean allows once. A section of kind `other`
        moves the list of Checks.lean unknown_label: the tool prints the list it must hold.

After `apply`: tools/facts_sync.py --write, then the build under the memory guard, then the generator and tools/compare.py.
"""
import io, os, re, sys, json, glob, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ruletext as R

VALUES_PATH = os.path.join('DesignRules', 'Values.lean')
ORIGINS_PATH = os.path.join('DesignRules', 'Origins.lean')
REL = ('atLeast', 'atMost', 'between', 'exactly', 'about', 'under', 'oneOf', 'never')
SCOPE = ('any', 'appScreen', 'page', 'phone')


def value_line(v):
    t = '  | .%s => { q := .%s, scope := .%s, rel := .%s, forms := %s, unit := %s, what := %s' % (v['id'], v['quantity'], v['scope'], v['rel'], json.dumps(v['forms']), R.lit(v.get('unit', '')), R.lit(v['what']))
    if v.get('role') == 'target': t += ', role := .target'
    if v.get('refines'): t += ', refines := some .%s' % v['refines']
    return t + ' }'


def add_ctor(text, head, name):
    """adds `name` to the last line of constructors of the inductive that starts with `head`"""
    a = text.index(head); e = text.index('  deriving DecidableEq', a)
    block = text[a:e]
    if re.search(r'[| ]%s\b' % re.escape(name), block.split('\n', 1)[1]): return text
    lines = block.rstrip('\n').split('\n'); last = lines[-1]
    if len(last) > 150: lines.append('  | ' + name)
    else: lines[-1] = last + ' | ' + name
    return text[:a] + '\n'.join(lines) + '\n' + text[e:]


def edit_values(text, e, values):
    if e['op'] == 'value':
        v = dict(e); v.setdefault('role', 'norm'); v.setdefault('unit', '')
        if v['id'] in values: raise ValueError('value %s exists already' % v['id'])
        if v['rel'] not in REL or v['scope'] not in SCOPE: raise ValueError('rel or scope of %s is not one of the allowed words' % v['id'])
        if not re.match(r'^[a-z][A-Za-z0-9]*$', v['id']) or not re.match(r'^[a-z][A-Za-z0-9]*$', v['quantity']): raise ValueError('id and quantity are lowerCamel: %s' % v['id'])
        if v.get('refines') and v['refines'] not in values: raise ValueError('%s refines %s, which does not exist' % (v['id'], v['refines']))
        text = add_ctor(text, 'inductive Quantity where', v['quantity'])
        text = add_ctor(text, 'inductive ValueId where', v['id'])
        a = text.index('\ndef ValueId.all : List ValueId := [')
        text = text[:a].rstrip('\n') + '\n' + value_line(v) + '\n' + text[a:]
        a = text.index('def ValueId.all : List ValueId := ['); z = text.index('\n]', a)
        text = text[:z] + ',\n  .' + v['id'] + text[z:]
        values[v['id']] = {k: v.get(k) for k in ('id', 'quantity', 'scope', 'rel', 'forms', 'unit', 'what', 'role', 'refines')}
    else:
        if e['id'] not in values: raise ValueError('value %s does not exist' % e['id'])
        v = dict(values[e['id']])
        for k in ('quantity', 'scope', 'rel', 'forms', 'unit', 'what', 'role', 'refines'):
            if k in e: v[k] = e[k]
        if v['rel'] not in REL or v['scope'] not in SCOPE: raise ValueError('rel or scope of %s is not one of the allowed words' % v['id'])
        if v.get('refines') and v['refines'] not in values: raise ValueError('%s refines %s, which does not exist' % (v['id'], v['refines']))
        m = re.search(r'(?m)^  \| \.%s => \{.*\}$' % re.escape(e['id']), text)
        text = text[:m.start()] + value_line(v) + text[m.end():]
        text = add_ctor(text, 'inductive Quantity where', v['quantity'])
        values[e['id']] = v
    return text


LIBDIR = os.path.join('DesignRules', 'Lib')
ALL_PATH = os.path.join('DesignRules', 'All.lean')
IDS_PATH = os.path.join('DesignRules', 'Ids.lean')
FACTS_PATH = os.path.join('DesignRules', 'Facts.lean')
LABELS = {'rule': 'Rule.', 'grounding': 'Grounding.', 'test': 'Objective test.', 'wrong': '✗ WRONG.', 'right': '✓ RIGHT.',
          'crop': 'Crop.', 'score': 'Score — grounded ladder (0→10).', 'weight': 'Weight.'}
NEEDED = ('rule', 'grounding', 'test', 'wrong', 'right', 'score', 'weight')
NOT_NEXT = r'(?![A-Za-z0-9_])'


def read(p, aux):
    return aux[p] if p in aux else io.open(p, encoding='utf-8').read()


def lib_path(name): return os.path.join(LIBDIR, name + '.lean')


def doc_order(aux):
    """the names of the Lib files in the order of `docs` in All.lean"""
    t = read(ALL_PATH, aux); a = t.index('def docs : List Doc := ['); z = t.index('\n]', a)
    return re.findall(r'Lib\.(\w+)\.doc', t[a:z])


def sec_words(text, kind, values, ids, what):
    if not isinstance(text, str): raise ValueError('%s must be a string of words' % what)
    pieces = R.from_marks(text)
    f = R.check_pieces(pieces, kind, values, ids)
    if f: raise ValueError('%s: %s' % (what, '; '.join(f)))
    return pieces


def lead(text): return text if text.startswith(' ') or not text else ' ' + text


def section_lean(sc, values, ids):
    k = sc['kind']; label = sc.get('label') or LABELS.get(k)
    if not label: raise ValueError('kind %s needs a "label"' % k)
    head = sc.get('head'); lines = sc.get('lines')
    if head == '' and lines: head = None
    if not head and not lines: raise ValueError('section %s holds neither a "head" nor "lines"' % k)
    parts = ['{ kind := .%s, label := %s' % (k, R.lit(label))]
    if head is not None:
        parts.append('head := ' + R.to_lean(sec_words(lead(head), k, values, ids, '%s head' % k)))
    rungs = []
    if lines:
        if not isinstance(lines, list): raise ValueError('%s "lines" must be a list' % k)
        ll = []
        for j, ln in enumerate(lines):
            w = '%s line %d' % (k, j)
            if isinstance(ln, str): kind, body, lv, mark, q = 'bullet', ln, None, None, False
            elif isinstance(ln, (list, tuple)) and len(ln) == 2 and ln[0] in ('bullet', 'plain'): kind, body, lv, mark, q = ln[0], ln[1], None, None, False
            elif isinstance(ln, (list, tuple)):
                if len(ln) != 3 or not isinstance(ln[0], int) or isinstance(ln[0], bool) or not isinstance(ln[1], str): raise ValueError('%s: a rung is [level, "mark", "words"]' % w)
                kind, lv, mark, body, q = 'rung', ln[0], ln[1], ln[2], False
            elif isinstance(ln, dict):
                kind = ln.get('line')
                if kind not in ('bullet', 'plain', 'rung'): raise ValueError('%s: "line" is bullet, plain or rung' % w)
                body = ln.get('text'); lv = ln.get('level'); mark = ln.get('mark'); q = bool(ln.get('quoted'))
                if kind == 'rung' and (not isinstance(lv, int) or isinstance(lv, bool) or not isinstance(mark, str)): raise ValueError('%s: a rung needs an integer "level" and a "mark"' % w)
            else: raise ValueError('%s: a line is a string, a [level, mark, words] list or an object' % w)
            if kind == 'rung':
                if not 0 <= lv <= 10: raise ValueError('%s: the level of a rung is 0 to 10' % w)
                rungs.append(lv); pieces = sec_words(lead(body) if isinstance(body, str) else body, k, values, ids, w)
                ll.append('.rung %s %d %s %s' % ('true' if q else 'false', lv, R.lit(mark), R.to_lean(pieces)))
            else:
                pieces = sec_words(body, k, values, ids, w)
                ll.append('.%s %s' % (kind, R.to_lean(pieces)))
        parts.append('lines := [\n      ' + ',\n      '.join(ll) + ']')
    if k == 'score' and rungs:
        if not (all(a < b for a, b in zip(rungs, rungs[1:])) and rungs[0] == 0 and rungs[-1] == 10 and 5 in rungs):
            raise ValueError('the rungs of the score must rise from 0 to 10 and hold 5: %s' % rungs)
    return ',\n      '.join(parts) + ' }'


def build_rule(e, values, ids):
    rid = e['id']; secs = e.get('sections')
    if not isinstance(secs, list) or not secs: raise ValueError('"sections" must be a non-empty list')
    kinds = []
    for i, sc in enumerate(secs):
        if not isinstance(sc, dict) or sc.get('kind') not in R.KINDS: raise ValueError('section %d: kind %r is not one of %s' % (i, sc.get('kind') if isinstance(sc, dict) else sc, R.KINDS))
        kinds.append(sc['kind'])
    for k in NEEDED:
        if kinds.count(k) != 1: raise ValueError('the sections must hold %s exactly once (found %d); the kernel checks of Checks.lean need it' % (k, kinds.count(k)))
    for k in set(kinds):
        if kinds.count(k) > 1: raise ValueError('section kind %s stands %d times; once is allowed' % (k, kinds.count(k)))
    if 'crop' not in kinds: secs = secs[:kinds.index('score')] + [{'kind': 'crop', 'head': ' none.'}] + secs[kinds.index('score'):]
    out = [section_lean(sc, values, ids) for sc in secs]
    if not isinstance(e.get('title'), str) or not e['title'].strip() or '\n' in e['title']: raise ValueError('"title" must be one line of words')
    return 'def %s : Rule := {\n  id := .%s\n  title := %s\n  sections := [\n    %s ]\n  gap := [""]\n}\n' % (rid.replace('-', '_'), rid.replace('-', '_'), R.lit(e['title']), ',\n    '.join(out))


def insert_after_token(text, head, tok, new, sep):
    """in the list that starts at `head`, puts `new` after `tok` (None: at the start of the list)"""
    a = text.index(head); z = text.index('\n]', a) if sep == ', ' and head.endswith('[') else text.index('  deriving DecidableEq', a)
    block = text[a:z]
    if tok is None:
        i = a + len(head); m = re.compile(r'\s*(\| )?').match(text, i)
        return text[:m.end()] + ((new + ' | ') if sep == ' | ' else ('.' + new + ', ')) + text[m.end():]
    pat = (r'\| ' + re.escape(tok) + NOT_NEXT) if sep == ' | ' else (r'\.' + re.escape(tok) + NOT_NEXT)
    ms = list(re.finditer(pat, block))
    if len(ms) != 1: raise ValueError('%s stands %d times in %s' % (tok, len(ms), head))
    m = ms[0]
    return text[:a + m.end()] + ((' | ' + new) if sep == ' | ' else (', .' + new)) + text[a + m.end():]


def add_rule_op(e, values, ids, files, aux):
    for k in ('file', 'id', 'title'):
        if not isinstance(e.get(k), str) or not e[k]: raise ValueError('add-rule needs "%s"' % k)
    rid = e['id']; name = rid.replace('-', '_'); fname = e['file']
    if not re.match(r'^[A-Z][A-Z0-9]*-[0-9]+$', rid): raise ValueError('id %r is not of the form WORD-NUMBER' % rid)
    if rid.replace('-', '_') in ids: raise ValueError('rule %s exists already' % rid)
    path = lib_path(fname)
    if path not in files and not os.path.exists(path): raise ValueError('no rule file %s' % path)
    if fname not in doc_order(aux): raise ValueError('rule file %s is not listed in All.lean' % fname)
    text = files.get(path) or io.open(path, encoding='utf-8').read()
    here = re.findall(r'(?m)^def ([A-Z0-9_]+) : Rule := \{$', text)
    after = e.get('after')
    if after:
        an = after.replace('-', '_')
        if an not in here: raise ValueError('"after" %s is no rule of %s' % (after, fname))
    elif here: raise ValueError('"after" is needed: %s holds rules' % fname)
    rule_text = build_rule(e, values, ids)
    if after:
        _, _, a0, a1 = R.find_rule(after, files)
        text = text[:a1] + '\n' + rule_text + text[a1:]
        text, n = re.subn(r'\.rule %s%s' % (re.escape(an), NOT_NEXT), '.rule %s, .rule %s' % (an, name), text, count=1)
        if n != 1: raise ValueError('the blocks of %s do not list %s' % (fname, after))
        anchor = an
    else:
        d = text.index('def doc : Doc', 0)
        text = text[:d] + rule_text + '\n' + text[d:]
        bm = re.search(r'blocks := \[(.*?)\] \}', text, re.S)
        if not bm: raise ValueError('cannot find the blocks of %s' % fname)
        text = text[:bm.end(1)] + ', .rule ' + name + text[bm.end(1):]
        anchor = None
        for d2 in doc_order(aux):
            if d2 == fname: break
            t2 = files.get(lib_path(d2)) or read(lib_path(d2), aux)
            rs = re.findall(r'\.rule ([A-Z0-9_]+)', t2.split('def doc : Doc', 1)[-1])
            if rs: anchor = rs[-1]
    files[path] = text
    ids_t = read(IDS_PATH, aux)
    ids_t = insert_after_token(ids_t, 'inductive RuleId where', anchor, name, ' | ')
    nm = '  | .%s => "%s"\n' % (name, rid)
    if anchor:
        m = re.search(r'(?m)^  \| \.%s => "[^"]*"\n' % re.escape(anchor), ids_t)
        ids_t = ids_t[:m.end()] + nm + ids_t[m.end():]
    else:
        h = 'def RuleId.name : RuleId → String\n'; i = ids_t.index(h) + len(h); ids_t = ids_t[:i] + nm + ids_t[i:]
    ids_t = insert_after_token(ids_t, 'def RuleId.all : List RuleId := [', anchor, name, ', ')
    aux[IDS_PATH] = ids_t
    aux[FACTS_PATH] = insert_after_token(read(FACTS_PATH, aux), 'def valuesDone : List RuleId := [', anchor, name, ', ')
    ids.add(name)
    return name, ('new rule after %s' % after) if after else 'new rule'


def add_file_op(e, aux, files):
    for k in ('file', 'md', 'title', 'pillars'):
        if not isinstance(e.get(k), str) or not e[k].strip(): raise ValueError('add-file needs "%s"' % k)
    f = e['file']
    if not re.match(r'^[A-Z][A-Za-z0-9]*$', f): raise ValueError('"file" %r must be UpperCamel words' % f)
    if not re.match(r'^[A-Za-z0-9][A-Za-z0-9._-]*\.md$', e['md']): raise ValueError('"md" %r must be a file name ending in .md' % e['md'])
    if '\n' in e['title'] or '\n' in e['pillars']: raise ValueError('"title" and "pillars" are one line')
    path = lib_path(f)
    if path in files or os.path.exists(path) or f in doc_order(aux): raise ValueError('rule file %s exists already' % f)
    for p in glob.glob(os.path.join(LIBDIR, '*.lean')) + list(files):
        if re.search(r'file := %s\n' % re.escape(R.lit(e['md'])), files.get(p) or io.open(p, encoding='utf-8').read()): raise ValueError('md name %s is used by %s' % (e['md'], p))
    pil = e['pillars'].strip()
    if not pil.lower().startswith('pillars'): pil = 'Pillars: ' + pil
    if not pil.endswith('.'): pil += '.'
    files[path] = ('import DesignRules.Basic\n\n/-! The rule file `%s` as source. -/\n\nnamespace DesignRules.Lib.%s\nopen DesignRules\n\n'
                   'def prose1 : Block := .prose [\n  [.text %s],\n  [],\n  [.text %s],\n  [],\n  [.text "---"],\n  []\n]\n\n'
                   'def doc : Doc := {\n  file := %s\n  blocks := [prose1] }\n\nend DesignRules.Lib.%s\n') % (e['md'], f, R.lit('# ' + e['title']), R.lit(pil), R.lit(e['md']), f)
    t = read(ALL_PATH, aux)
    imps = list(re.finditer(r'(?m)^import DesignRules\.Lib\.\w+\n', t)); i = imps[-1].end()
    t = t[:i] + 'import DesignRules.Lib.%s\n' % f + t[i:]
    a = t.index('def docs : List Doc := ['); z = t.index('\n]', a)
    t = t[:z] + ',\n  Lib.%s.doc' % f + t[z:]
    aux[ALL_PATH] = t


def add_section_op(e, values, ids, files):
    for k in ('rule', 'after', 'kind'):
        if not isinstance(e.get(k), str) or not e[k]: raise ValueError('add-section needs "%s"' % k)
    if e['kind'] not in R.KINDS: raise ValueError('kind %r is not one of %s' % (e['kind'], R.KINDS))
    if e['after'] not in R.KINDS: raise ValueError('"after" %r is not a section kind of %s' % (e['after'], R.KINDS))
    if e['rule'].replace('-', '_') not in ids: raise ValueError('rule %s does not exist' % e['rule'])
    path, t, a, z = R.find_rule(e['rule'], files)
    starts = [(a + m.start(), m.group(1)) for m in re.finditer(r'\n    \{ kind := \.(\w+), label := ', t[a:z])]
    kinds = [k for _, k in starts]
    if e['after'] not in kinds: raise ValueError('rule %s holds no section of kind %s to stand after' % (e['rule'], e['after']))
    if e['kind'] in NEEDED + ('crop',) and e['kind'] in kinds: raise ValueError('rule %s holds a section of kind %s already; once is allowed' % (e['rule'], e['kind']))
    new = section_lean(e, values, ids)
    i = kinds.index(e['after'])
    if i + 1 < len(starts): t = t[:starts[i + 1][0]] + '\n    ' + new + ',' + t[starts[i + 1][0]:]
    else:
        m = t.index(' } ]\n  gap', starts[i][0]); t = t[:m + 2] + ',\n    ' + new + t[m + 2:]
    files[path] = t
    return e['rule'].replace('-', '_'), 'new section after ' + e['after']


def checks_numbers(files, aux):
    """the numbers of Checks.lean that a change of the rules moves: the count of rules, the count of references"""
    ids_t = read(IDS_PATH, aux); a = ids_t.index('def RuleId.all'); n = len(re.findall(r'\.[A-Z0-9_]+', ids_t[a + 30:ids_t.index('\n]', a)]))
    refs = 0
    for p in glob.glob(os.path.join(LIBDIR, '*.lean')) + [q for q in files if not os.path.exists(q)]:
        t = files.get(p) or io.open(p, encoding='utf-8').read()
        for m in re.finditer(r'(?m)^def [A-Z0-9_]+ : Rule := \{\n', t):
            refs += len(re.findall(r'\.ref \.[A-Z0-9_]+', t[m.end():t.index('\n}\n', m.end())]))
    return n, refs


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == 'show':
        p, t, ss = R.sentences(sys.argv[2])
        print('%s in %s' % (sys.argv[2], p))
        for s in ss:
            if len(sys.argv) > 3 and s['addr'] != sys.argv[3]: continue
            print('\n[%s]%s\n%s' % (s['addr'], '' if s['addr'].endswith('.head') else ' ' + s['prefix'].strip(), R.to_marks(s['pieces'])))
        return 0
    if len(sys.argv) >= 3 and sys.argv[1] == 'apply':
        check = '--check' in sys.argv[3:]
        edits = json.load(io.open(sys.argv[2], encoding='utf-8'))
        values = R.values_defined(); ids = R.rule_ids(); aux = {}; added = []; sec_added = []
        pending = {}
        real_glob = glob.glob
        R.glob = types.SimpleNamespace(glob=lambda pat: sorted(set(real_glob(pat)) | set(q for q in pending if os.path.dirname(q) == os.path.dirname(pat))))
        vtext = io.open(VALUES_PATH, encoding='utf-8').read(); files = {}; faults = []; done = 0; o_rules = []; o_vals = []
        for n, e in enumerate(edits, 1):
            try:
                if not (e.get('origin') or '').strip(): raise ValueError('no origin')
                if e['op'] == 'add-file':
                    add_file_op(e, aux, files); pending[lib_path(e['file'])] = True; done += 1; continue
                if e['op'] == 'add-rule':
                    nm, addr = add_rule_op(e, values, ids, files, aux); pending.update({q: True for q in files if not os.path.exists(q)})
                    done += 1; o_rules.append((nm, addr, e['origin'])); added.append(nm); continue
                if e['op'] == 'add-section':
                    nm, addr = add_section_op(e, values, ids, files); done += 1; o_rules.append((nm, addr, e['origin'])); sec_added.append(e['rule']); continue
                if e['op'] in ('value', 'set-value'):
                    vtext = edit_values(vtext, e, values); done += 1; o_vals.append((e['id'], e['origin'])); continue
                rid = e['rule']; p, t, ss = R.sentences(rid, files)   # `files` holds the edits of this run that are not written yet
                by = {s['addr']: s for s in ss}
                if e['op'] in ('replace', 'append'):
                    s = by.get(e['addr'])
                    if not s: raise ValueError('no sentence at %s of %s' % (e['addr'], rid))
                    cur = R.to_marks(s['pieces'])
                    if e['op'] == 'replace':
                        if cur.count(e['find']) != 1: raise ValueError('`find` stands %d times at %s of %s' % (cur.count(e['find']), e['addr'], rid))
                        new = cur.replace(e['find'], e['with'])
                    else: new = cur + e['text']
                    pieces = R.from_marks(new); f = R.check_pieces(pieces, s['kind'], values, ids)
                    if f: raise ValueError('; '.join(f))
                    t = t[:s['start']] + R.to_lean(pieces) + t[s['end']:]
                elif e['op'] == 'add-line':
                    s = by.get(e['after'])
                    if not s or s['addr'].endswith('.head'): raise ValueError('add-line needs the address of a line to stand after: %s' % e['after'])
                    pieces = R.from_marks(e['text']); f = R.check_pieces(pieces, s['kind'], values, ids)
                    if f: raise ValueError('; '.join(f))
                    head = {'bullet': '.bullet ', 'plain': '.plain '}.get(e['line']) or '.rung %s %d %s ' % ('true' if e.get('quoted') else 'false', int(e['level']), R.lit(e['mark']))
                    t = t[:s['end']] + ',\n      ' + head + R.to_lean(pieces) + t[s['end']:]
                else: raise ValueError('unknown op %r' % e['op'])
                files[p] = t; done += 1; o_rules.append((rid.replace('-', '_'), e.get('addr') or ('after ' + e.get('after', '')), e['origin']))
            except Exception as x:
                faults.append('edit %d (%s %s): %s' % (n, e.get('op'), e.get('rule') or e.get('id'), x))
        for f in faults: print('FAULT: ' + f)
        if not faults and not check:
            for p, t in files.items(): io.open(p, 'w', encoding='utf-8').write(t)
            for p, t in aux.items(): io.open(p, 'w', encoding='utf-8').write(t)
            io.open(VALUES_PATH, 'w', encoding='utf-8').write(vtext)
            ot = io.open(ORIGINS_PATH, encoding='utf-8').read()
            def add(text, head, rows):
                if not rows: return text
                a = text.index(head); z = text.index('\n]', a); body = text[a + len(head):z].strip()
                new = ',\n'.join(([body] if body else []) + rows)
                return text[:a + len(head)] + '\n' + new + text[z:]
            ot = add(ot, 'def ruleOrigins : List (RuleId × String × String) := [', ['  (.%s, %s, %s)' % (r, R.lit(a), R.lit(o)) for r, a, o in o_rules])
            ot = add(ot, 'def valueOrigins : List (ValueId × String) := [', ['  (.%s, %s)' % (v, R.lit(o)) for v, o in o_vals])
            io.open(ORIGINS_PATH, 'w', encoding='utf-8').write(ot)
        if sec_added and not faults:
            oth = set(m for p in glob.glob(os.path.join(LIBDIR, '*.lean')) + [q for q in files if not os.path.exists(q)] for m in re.findall(r'(?m)^def ([A-Z0-9_]+) : Rule := \{\n(?:(?!\n\}\n)[\s\S])*?kind := \.other', files.get(p) or io.open(p, encoding='utf-8').read()))
            print('NOTE: the rules with a section of kind other (Checks.lean unknown_label must list them, in file order): %s' % ', '.join(sorted(oth)))
        if added or sec_added:
            n, refs = checks_numbers(files, aux)
            print('NOTE: after these edits Checks.lean must read rule_count = %d and reference_count = %d (the tool does not edit Checks.lean)' % (n, refs))
        print('RESULT: %s, %d of %d edits %s | files touched %d | faults %d' % ('FAIL' if faults else 'PASS', done, len(edits), 'checked' if check or faults else 'written', len(files) + len(aux) + (1 if any(e['op'] in ('value', 'set-value') for e in edits) else 0), len(faults)))
        return 1 if faults else 0
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main())
