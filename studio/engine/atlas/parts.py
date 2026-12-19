#!/usr/bin/env python3
"""The inside of each part."""
import re
from . import atomic as AT
KINDS = set(AT.COMPONENTS) | set(AT.OLDK)
PIECES = set(AT.ATOMS) | set(AT.OLD)
TOK = re.compile(r'\s*(?:(g\d+|c|r|z|box)\(|(\))|(,)|([a-z][a-z0-9-]*)|(!|>|\^)|@(tl|tm|tr|ml|mm|mr|bl|bm|br)|\*(\d+))')
class Bad(Exception): pass
def parse(s):
    pos = 0; toks = []
    while pos < len(s.rstrip()):
        m = TOK.match(s, pos)
        if not m: raise Bad('cannot read "%s"' % s[pos:pos + 18])
        toks.append(m); pos = m.end()
    i = 0
    def item():
        nonlocal i
        if i >= len(toks): raise Bad('the line ends too early')
        m = toks[i]
        if m.group(1):
            k = m.group(1); i += 1; kids = [item()]
            while i < len(toks) and toks[i].group(3): i += 1; kids.append(item())
            if i >= len(toks) or not toks[i].group(2): raise Bad('a bracket is open after %s(' % k)
            i += 1; n = {'t': k, 'k': kids}
        elif m.group(4):
            if m.group(4) not in PIECES: raise Bad('unknown piece "%s"' % m.group(4))
            n = {'t': AT.OLD.get(m.group(4), m.group(4))}; i += 1
        else: raise Bad('a piece is missing before "%s"' % s[m.start():m.start() + 10])
        while i < len(toks) and (toks[i].group(5) or toks[i].group(6) or toks[i].group(7)):
            q = toks[i]
            if q.group(5): n[{'!': 'strong', '>': 'right', '^': 'mid'}[q.group(5)]] = True
            elif q.group(6): n['at'] = q.group(6)
            else: n['n'] = int(q.group(7))
            i += 1
        return n
    n = item()
    if i != len(toks): raise Bad('something stands after the end: "%s"' % s[toks[i].start():][:18])
    return n
def walk(n, f, d=0):
    f(n, d)
    for k in n.get('k', []): walk(k, f, d + 1)
def leaves(n): o = []; walk(n, lambda x, d: o.append(x) if 'k' not in x else None); return o
def sig(n, marks=True):
    """the line without its numbers: the shape that is compared"""
    if 'k' in n: s = '%s(%s)' % (n['t'], ', '.join(sig(k, marks) for k in n['k']))
    else: s = n['t']
    if marks: s += ('!' if n.get('strong') else '') + ('>' if n.get('right') else '') + ('^' if n.get('mid') else '')
    return s + ('@' + n['at'] if n.get('at') else '') + ('*' if n.get('n', 1) > 1 else '')
