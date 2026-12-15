"""Reads and writes one sentence of one rule in the Lean source (DesignRules/Lib/*.lean).

The Lean files are the source. This module is a convenience for a person or a session that edits them:
it shows a sentence as a line of words with marks, and writes such a line back as Lean pieces.

The marks, inside a line of words:
  {{ref SPACE-4}}                          a reference to another rule
  {{val spaceGroupRatio 0 | ≥⟨0⟩:⟨1⟩}}      the citation of a value: its id, the form, then the signs and words
                                           around the numbers; ⟨i⟩ is the slot of the i-th number of that form
  {{num example | 20px/20px}}              a number that is no value: example, source, marker or rung
  {{source | *(source: a book, p.71)*}}    a note that names where a sentence comes from
Every other character is plain words.

An address names one sentence of a rule: `<kind>.head` (the words after the label) or `<kind>.<n>` (line n under
the label, from 0). Kinds: rule, grounding, test, wrong, right, crop, score, weight, other. A second section of
one kind is `<kind>#2`.
"""
import io, os, re, glob

LIB = os.path.join('DesignRules', 'Lib')
STR = r'"(?:[^"\\]|\\.)*"'
PIECE = re.compile(r'\s*(?:\.text (%s)|\.ref \.([A-Z0-9_]+)|\.val \.(\w+) (\d+) \[((?:\s*(?:\.sep %s|\.num \d+)\s*,?)*)\]|\.num \.(\w+) (%s)|\.source (%s))\s*,?' % (STR, STR, STR, STR))
PART = re.compile(r'\.sep (%s)|\.num (\d+)' % STR)
MARK = re.compile(r'\{\{(ref|val|num|source)\b(.*?)\}\}', re.S)
KINDS = ('rule', 'grounding', 'test', 'wrong', 'right', 'crop', 'score', 'weight', 'other')
NUMKINDS = ('example', 'source', 'marker', 'rung')


def lit(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"').replace('\t', '\\t').replace('\r', '\\r') + '"'


def unlit(s):
    out = []; i = 1
    while i < len(s) - 1:
        c = s[i]
        if c == '\\':
            n = s[i + 1]; out.append({'t': '\t', 'r': '\r', 'n': '\n'}.get(n, n)); i += 2
        else:
            out.append(c); i += 1
    return ''.join(out)


def close_of(text, start):
    """index just after the `]` that closes the `[` at `start`; strings are skipped"""
    depth = 0; i = start
    while i < len(text):
        c = text[i]
        if c == '"':
            m = re.compile(STR).match(text, i)
            if not m: raise ValueError('open string at %d' % i)
            i = m.end(); continue
        if c == '[': depth += 1
        elif c == ']':
            depth -= 1
            if depth == 0: return i + 1
        i += 1
    raise ValueError('no closing bracket')


def parse_pieces(src):
    """the inside of a Lean list of pieces -> list of tuples"""
    out = []; pos = 0
    while pos < len(src) and src[pos:].strip():
        m = PIECE.match(src, pos)
        if not m: raise ValueError('cannot read a piece at: %r' % src[pos:pos + 80])
        if m.group(1) is not None: out.append(('text', unlit(m.group(1))))
        elif m.group(2) is not None: out.append(('ref', m.group(2)))
        elif m.group(3) is not None:
            parts = [('sep', unlit(a)) if a else ('num', int(b)) for a, b in PART.findall(m.group(5))]
            out.append(('val', m.group(3), int(m.group(4)), parts))
        elif m.group(6) is not None: out.append(('num', m.group(6), unlit(m.group(7))))
        else: out.append(('source', unlit(m.group(8))))
        pos = m.end()
    return out


def to_marks(pieces):
    out = []
    for p in pieces:
        if p[0] == 'text': out.append(p[1])
        elif p[0] == 'ref': out.append('{{ref %s}}' % p[1].replace('_', '-'))
        elif p[0] == 'val': out.append('{{val %s %d | %s}}' % (p[1], p[2], ''.join(x[1] if x[0] == 'sep' else '⟨%d⟩' % x[1] for x in p[3])))
        elif p[0] == 'num': out.append('{{num %s | %s}}' % (p[1], p[2]))
        else: out.append('{{source | %s}}' % p[1])
    return ''.join(out)


def from_marks(s):
    out = []; pos = 0
    def words(w):
        if w:
            if '{{' in w or '}}' in w: raise ValueError('a mark that does not close, near: %r' % w[:60])
            out.append(('text', w))
    for m in MARK.finditer(s):
        words(s[pos:m.start()]); k, body = m.group(1), m.group(2)
        if k == 'ref': out.append(('ref', body.strip().replace('-', '_')))
        elif k == 'val':
            head, _, shown = body.partition('|'); h = head.split()
            if len(h) != 2 or not h[1].isdigit(): raise ValueError('a value citation reads {{val <id> <form> | <words>}}: %r' % m.group(0))
            shown = shown[1:] if shown.startswith(' ') else shown
            parts = []; p = 0
            for sm in re.finditer(r'⟨(\d+)⟩', shown):
                if shown[p:sm.start()]: parts.append(('sep', shown[p:sm.start()]))
                parts.append(('num', int(sm.group(1)))); p = sm.end()
            if shown[p:]: parts.append(('sep', shown[p:]))
            out.append(('val', h[0], int(h[1]), parts))
        elif k == 'num':
            head, _, shown = body.partition('|')
            if head.strip() not in NUMKINDS: raise ValueError('a typed number is one of %s: %r' % (NUMKINDS, m.group(0)))
            out.append(('num', head.strip(), shown[1:] if shown.startswith(' ') else shown))
        else:
            _, _, note = body.partition('|'); out.append(('source', note[1:] if note.startswith(' ') else note))
        pos = m.end()
    words(s[pos:])
    return out


def to_lean(pieces):
    out = []
    for p in pieces:
        if p[0] == 'text': out.append('.text ' + lit(p[1]))
        elif p[0] == 'ref': out.append('.ref .' + p[1])
        elif p[0] == 'val': out.append('.val .%s %d [%s]' % (p[1], p[2], ', '.join('.sep ' + lit(x[1]) if x[0] == 'sep' else '.num %d' % x[1] for x in p[3])))
        elif p[0] == 'num': out.append('.num .%s %s' % (p[1], lit(p[2])))
        else: out.append('.source ' + lit(p[1]))
    return '[' + ', '.join(out) + ']'


def find_rule(rule_id, texts=None):
    """-> (path, whole text, start, end) of `def RULE_ID : Rule := { ... }`.
    `texts` maps a path to its text when a run has edits of that file that are not written yet."""
    name = rule_id.replace('-', '_'); hits = []
    for p in sorted(glob.glob(os.path.join(LIB, '*.lean'))):
        t = (texts or {}).get(p) or io.open(p, encoding='utf-8').read()
        m = re.search(r'(?m)^def %s : Rule := \{\n' % re.escape(name), t)
        if m:
            e = t.index('\n}\n', m.end()) + 3
            hits.append((p, t, m.start(), e))
    if len(hits) != 1: raise ValueError('rule %s is defined %d times' % (rule_id, len(hits)))
    return hits[0]


def sentences(rule_id, texts=None):
    """-> (path, text, [ {addr, kind, what, lean_start, lean_end, pieces, prefix} ]): every sentence of the rule, in order"""
    p, t, a, e = find_rule(rule_id, texts); out = []; seen = {}
    for sm in re.finditer(r'\{ kind := \.(\w+), label := (%s)' % STR, t[a:e]):
        k = sm.group(1); seen[k] = seen.get(k, 0) + 1; tag = k if seen[k] == 1 else '%s#%d' % (k, seen[k])
        s0 = a + sm.end(); nxt = re.compile(r'\{ kind := \.\w+, label := ').search(t, s0, e); s1 = nxt.start() if nxt else e
        body = t[s0:s1]; n = 0
        for lm in re.finditer(r'(?m)^      (head := |\.bullet |\.plain |\.rung (true|false) (\d+) (%s) )\[' % STR, body):
            b0 = s0 + lm.end() - 1; b1 = close_of(t, b0)
            head = lm.group(1).startswith('head')
            out.append({'addr': '%s.%s' % (tag, 'head' if head else n), 'kind': k, 'label': unlit(sm.group(2)), 'prefix': lm.group(1), 'start': b0, 'end': b1,
                        'pieces': parse_pieces(t[b0 + 1:b1 - 1])})
            if not head: n += 1
    return p, t, out


def values_defined():
    t = io.open(os.path.join('DesignRules', 'Values.lean'), encoding='utf-8').read()
    out = {}
    for m in re.finditer(r'(?m)^  \| \.(\w+) => \{ q := \.(\w+), scope := \.(\w+), rel := \.(\w+), forms := (\[.*?\]\]|\[\]), unit := (%s), what := (%s)(.*) \}$' % (STR, STR), t):
        rest = m.group(8); rf = re.search(r'refines := some \.(\w+)', rest)
        out[m.group(1)] = {'id': m.group(1), 'quantity': m.group(2), 'scope': m.group(3), 'rel': m.group(4), 'forms': eval(m.group(5)), 'unit': unlit(m.group(6)), 'what': unlit(m.group(7)),
                           'role': 'target' if 'role := .target' in rest else 'norm', 'refines': rf.group(1) if rf else None}
    return out


def check_pieces(pieces, kind, values, rule_ids):
    """the faults of a sentence, as text; empty when it is sound"""
    f = []
    for p in pieces:
        if p[0] == 'ref' and p[1] not in rule_ids: f.append('reference to a rule that does not exist: %s' % p[1])
        if p[0] == 'val':
            v = values.get(p[1])
            if not v: f.append('citation of a value that does not exist: %s' % p[1]); continue
            if p[2] >= len(v['forms']): f.append('%s has no form %d' % (p[1], p[2])); continue
            if [x[1] for x in p[3] if x[0] == 'num'] != list(range(len(v['forms'][p[2]]))): f.append('%s form %d holds %d numbers; the slots must be ⟨0⟩ to ⟨%d⟩ in order' % (p[1], p[2], len(v['forms'][p[2]]), len(v['forms'][p[2]]) - 1))
            # a leading zero of a number (the 0 of `.05`) stands in the words, as the converter wrote them; any other digit is a number outside a slot
            if any(x[0] == 'sep' and re.search(r'[1-9]', x[1]) for x in p[3]): f.append('a digit stands outside a slot in the citation of %s' % p[1])
        if p[0] == 'text' and kind in ('rule', 'test', 'score') and re.search(r'\d', p[1]):
            f.append('a loose number in plain words: %r' % re.search(r'.{0,30}\d+.{0,20}', p[1]).group(0))
    return f


def rule_ids():
    t = io.open(os.path.join('DesignRules', 'Ids.lean'), encoding='utf-8').read()
    return set(re.findall(r'\| \.([A-Z0-9_]+) => "', t))
