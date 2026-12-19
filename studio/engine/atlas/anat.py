#!/usr/bin/env python3
"""Draws the inside of one part from its line: svg(line, width). Grey words, one dark strongest piece, blue pictures, orange main button."""
import re
from . import parts as P
from . import atomic as AT
BACK = {v: k for k, v in AT.OLD.items()}; BACK.update({'hint': 'label', 'icon-button': 'icon', 'tab': 'tabs', 'plot-radar': 'p-radar', 'plot-gauge': 'p-gauge', 'plot-candles': 'p-candles', 'qr': 'p-units', 'day-cell': 'count'})
INK, MID, PALE, LINE, SOFT, BLUE, BLUE2, BLUE3, ACT, GROUND = '#1f2430', '#8b919c', '#c3c8d0', '#dfe2e8', '#f1f3f6', '#4a7bf0', '#b9cbf5', '#dde7fc', '#f2530b', '#ffffff'
WORD = dict(over=(38, 5), title=(64, 8), scope=(44, 6), sub=(58, 5), name=(60, 7), label=(44, 5), value=(40, 10), unit=(14, 5), change=(26, 6), versus=(40, 5), note=(66, 5), time=(30, 5), count=(14, 6), price=(36, 9), old=(24, 5), place=(34, 5), help=(72, 4), error=(60, 4), total=(30, 6), link=(36, 5), head=(30, 4), key=(18, 10))
BIG = {'value': (64, 17), 'title': (92, 12), 'name': (74, 8), 'price': (60, 15), 'body': None, 'label': (50, 7), 'count': (22, 12), 'time': (48, 12), 'link': (44, 7), 'total': (52, 12), 'change': (34, 8), 'sub': (62, 6), 'place': (44, 7), 'note': (70, 6), 'over': (44, 6), 'scope': (50, 7), 'versus': (44, 6)}
PLOT = {'p-candles', 'p-line', 'p-area', 'p-bars', 'p-hbars', 'p-stack', 'p-heat', 'p-dots', 'p-funnel', 'p-time', 'p-flow', 'map', 'film', 'pic', 'drawing'}
FLEX = PLOT | {'bar', 'line', 'field', 'find', 'area', 'body', 'slider', 'axisx', 'tabs', 'pages', 'seg'}
def isflex(n): 
    if n['t'] in ('c', 'z', 'g', 'box') or n['t'][0] == 'g' and n['t'][1:].isdigit(): return any(isflex(k) for k in n['k'])
    if n['t'] == 'r': return any(k['t'] == 'gap' or isflex(k) for k in n['k'])
    return n['t'] in FLEX and not n.get('small')
class D:
    def __init__(s, hi=None): s.o = []; s.pos = []; s.hi = hi
    def r(s, x, y, w, h, f, rx=2, st=None): s.o.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"%s/>' % (x, y, max(w, .5), max(h, .5), min(rx, w / 2, h / 2), f, ' stroke="%s"' % st if st else ''))
    def c(s, x, y, r, f, st=None): s.o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"%s/>' % (x, y, r, f, ' stroke="%s" stroke-width="1.4"' % st if st else ''))
    def p(s, d, f='none', st=None, sw=1.6): s.o.append('<path d="%s" fill="%s"%s/>' % (d, f, ' stroke="%s" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round"' % (st, sw) if st else ''))
SZ = dict(icon=(12, 12), logo=(16, 16), face=(22, 22), faces=(44, 18), flag=(14, 10), dot=(6, 6), chip=(38, 14), chips=(104, 14), badge=(13, 13), check=(12, 12), radio=(12, 12), switch=(22, 12), stars=(50, 10), grip=(8, 12), chevron=(8, 10), close=(10, 10), more=(12, 4), line=(10, 1), act=(46, 18), act2=(42, 18), acts=(50, 14), tabs=(120, 14), seg=(84, 16), pick=(54, 16), find=(96, 18), field=(90, 20), area=(120, 46), slider=(90, 10), play=(20, 20), pages=(84, 12), legend=(90, 6), mark=(42, 13), bar=(70, 6), ring=(34, 34), axisx=(100, 6), axisy=(16, 60), axisr=(16, 60), gap=(6, 1), body=(110, 25))
BODY = [4]   # lines of a running text: 1 where the layout says one line, 2 in a set, else 4
def size(n):
    """smallest width and height"""
    m = n.get('n', 1); t = n['t']
    if 'k' in n:
        if t == 'r':
            S = [size(k) for k in n['k']]; w = sum(a for a, _ in S) + 7 * (len(S) - 1); h = max(b for _, b in S)
        elif t == 'c':
            S = [size(k) for k in n['k']]; w = max(a for a, _ in S); h = sum(b for _, b in S) + sum(gapof(a, b) for a, b in zip(n['k'], n['k'][1:]))
        elif t == 'z': S = [size(k) for k in n['k']]; w = max(a for a, _ in S); h = max([S[0][1]] + [b + 12 for _, b in S[1:]])
        elif t == 'box': a, b = size(n['k'][0]); w, h = a + 18, b + 18
        else:
            c = int(t[1:]); kids = expand(n['k']); S = [size(k) for k in kids]; w = c * max(a for a, _ in S) + 8 * (c - 1); rows = -(-len(kids) // c); h = rows * max(b for _, b in S) + 8 * (rows - 1)
        return w, h
    st = n.get('strong')
    if t in PLOT: w, h = (120, 74) if t != 'pic' else ((64, 48) if not n.get('small') else (30, 30))
    elif t in ('p-ring', 'p-radar'): w, h = (62, 62) if t == 'p-ring' else (84, 80)
    elif t == 'p-gauge': w, h = 78, 44
    elif t == 'p-units': w, h = 72, 72
    elif t == 'p-spark': w, h = 46, 18
    elif t in WORD: w, h = BIG.get(t) or WORD[t] if st else WORD[t]
    else: w, h = SZ.get(t, (20, 8))
    if t == 'body': h = BODY[0] * 8 - 3
    return w, h
def gapof(a, b): return 4 if a['t'] in ('name', 'title', 'label', 'over', 'value') and b['t'] in ('sub', 'name', 'title', 'value', 'label', 'change', 'versus', 'body', 'note', 'time', 'price') else 8
def expand(ks):
    o = []
    for k in ks: o += [dict(k, n=1) for _ in range(min(k.get('n', 1), 21))]
    return o
def prep(n, inrow=False):
    """repeats become copies; a picture inside a row of words is small"""
    if 'k' not in n: return dict(n, t=BACK.get(n['t'], n['t']), t0=n['t'])
    ks = []
    cap = {'c': 4, 'r': 6}.get(n['t'], 9)
    for k in n['k']:
        c = min(k.get('n', 1), cap) if n['t'][0] != 'g' or not n['t'][1:].isdigit() else min(k.get('n', 1), {'g2': 4, 'g3': 6, 'g4': 8, 'g7': 21}.get(n['t'], 10)); ks += [prep(dict(k, n=1), n['t'] == 'r') for _ in range(max(1, min(c, 21)))]
    if n['t'] == 'r':
        words = any(x['t'] == 'c' or x['t'] in WORD for x in ks)
        ks = [dict(k, small=True) if k['t'] == 'pic' and words and not k.get('strong') else k for k in ks]
    return dict(n, k=ks)
def table(n):
    """rows of one table share their columns: a head row and the lines under it"""
    ks = n['k']; i = next((i for i, k in enumerate(ks) if k['t'] == 'r' and any(x['t'] == 'head' for x in k['k'])), None)
    if i is None: return None
    rows = [k for k in ks[i + 1:] if k['t'] == 'r' and len([x for x in k['k'] if x['t'] != 'gap']) >= 2]; return i, rows
def draw(d, n, x, y, w, h):
    t = n['t']
    if 'k' in n:
        K = n['k']
        if t == 'r':
            S = [size(k) for k in K]; free = w - sum(a for a, _ in S) - 7 * (len(S) - 1); fx = [i for i, k in enumerate(K) if k['t'] == 'gap'] or [i for i, k in enumerate(K) if isflex(k)]
            g = [i for i, k in enumerate(K) if isflex(k) and k['t'] != 'gap']; gp = [i for i, k in enumerate(K) if k['t'] == 'gap']
            use = g if g and (not gp or any(K[i]['t'] in PLOT or 'k' in K[i] and any(z['t'] in PLOT for z in P.leaves(K[i])) for i in g)) else gp or g; cx = x
            hug = not use and free > 0
            for i, (k, (a, b)) in enumerate(zip(K, S)):
                a2 = a + (free / len(use) if i in use and free > 0 else 0)
                if free < 0: a2 = a * (w - 7 * (len(S) - 1)) / max(1, sum(q for q, _ in S))
                full = isflex(k) and (k['t'] in PLOT or k['t'] in ('axisy', 'axisr')) or 'k' in k and any(z['t'] in PLOT for z in P.leaves(k)) or k['t'] in ('axisy', 'axisr'); hh = h if full else b
                draw(d, k, cx, y + (h - hh) / 2, a2, hh); cx += a2 + 7
        elif t == 'c':
            T = table(n); S = [size(k) for k in K]; cy = y; extra = h - size(n)[1]; fl = [i for i, k in enumerate(K) if k['t'] == 'gap']; big = [i for i, k in enumerate(K) if any(z['t'] in PLOT for z in P.leaves(k))]; cols = None
            for i, (k, (a, b)) in enumerate(zip(K, S)):
                b2 = b + (extra / len(fl) if i in fl and extra > 0 else extra / len(big) if not fl and i in big and extra > 0 else 0)
                if T and (i == T[0] or any(k is q for q in T[1])): drawcols(d, k, x, cy, w, b2, n, T)
                else:
                    ww = w if isflex(k) or k['t'] in ('r', 'z') and isflex(k) or (k['t'] in ('r', 'box')) else min(a, w); xx = x + (w - ww) / 2 if k.get('mid') else x + w - ww if k.get('right') else x; draw(d, k, xx, cy, ww, b2)
                cy += b2 + (gapof(k, K[i + 1]) if i + 1 < len(K) else 0)
        elif t == 'z':
            draw(d, K[0], x, y, w, h)
            for k in K[1:]:
                a, b = size(k); at = k.get('at', 'mm'); ring = K[0]['t'] in ('p-ring', 'p-gauge', 'ring') and at == 'mm'
                if ring:   # words inside a ring are drawn as small as the ring leaves them
                    R0 = {'p-ring': 34, 'p-gauge': 44, 'ring': 18}[K[0]['t']]; f = min(1, R0 / max(a, 1), R0 * .8 / max(b, 1)); cx, cy = {'p-ring': (x + 31, y + 31), 'p-gauge': (x + 39, y + 33), 'ring': (x + 17, y + 17)}[K[0]['t']]; q = D(d.hi); q.shown = getattr(d, 'shown', 0); draw(q, dict(k, mid=True) if 'k' not in k else dict(k, k=[dict(z, mid=True) for z in k['k']]), 0, 0, a, b); d.o.append('<g transform="translate(%.1f %.1f) scale(%.3f)">%s</g>' % (cx - a * f / 2, cy - b * f / 2, f, ''.join(q.o))); d.pos += [(t1, cx + (x1 - a / 2) * f, cy + (y1 - b / 2) * f, w1 * f, h1 * f, s1) for t1, x1, y1, w1, h1, s1 in q.pos]; d.shown = getattr(q, 'shown', 0); continue
                a = min(a, w - 12); px = {'l': x + 6, 'm': x + (w - a) / 2, 'r': x + w - a - 6}[at[1]]; py = {'t': y + 6, 'm': y + (h - b) / 2, 'b': y + h - b - 6}[at[0]]; draw(d, k, px, py, a, b)
        elif t == 'box': d.r(x, y, w, h, GROUND, 5, LINE); draw(d, K[0], x + 9, y + 9, w - 18, h - 18)
        else:
            c = int(t[1:]); cw = (w - 8 * (c - 1)) / c; rows = -(-len(K) // c); ch = (h - 8 * (rows - 1)) / rows
            for i, k in enumerate(K): draw(d, k, x + (i % c) * (cw + 8), y + (i // c) * (ch + 8), cw, ch)
        return
    t0 = n.get('t0', t); d.pos.append((t0, x, y, w, h, bool(n.get('strong')))); i0 = len(d.o); leaf(d, n, x, y, w, h)
    if d.hi and AT.OLD.get(t0, t0) == d.hi:
        if not getattr(d, 'shown', 0): d.r(x - 4, y - 4, w + 8, h + 8, 'none', 5, BLUE); d.shown = 1
        else: d.o[i0:] = ['<g opacity=".3">%s</g>' % ''.join(d.o[i0:])]
    elif d.hi: d.o[i0:] = ['<g opacity=".3">%s</g>' % ''.join(d.o[i0:])]
def leaf(d, n, x, y, w, h):
    t = n['t']; st = n.get('strong')
    if t in WORD:
        if t == 'key': d.r(x, y, w, h, GROUND, 3, LINE); d.r(x + 5, y + h / 2 - 2, w - 10, 4, PALE, 1); return
        col = INK if st else {'title': '#4a515e', 'name': '#4a515e', 'value': '#4a515e', 'price': '#4a515e', 'label': MID, 'error': '#d4483b', 'change': '#2f9e63', 'link': BLUE, 'total': MID, 'place': MID}.get(t, PALE)
        d.r(x, y, w, h, col, 2)
        if t == 'old': d.r(x - 1, y + h / 2 - .5, w + 2, 1, MID, 0)
        return
    if t == 'gap': return
    if t == 'body':
        for i, f in list(enumerate((1, .94, .98, .6) if BODY[0] > 2 else (1, .6) if BODY[0] == 2 else (.9,))): 
            if i * 8 + 5 <= h + 4: d.r(x, y + i * 8, w * f, 5 if not st else 5.5, INK if st and i < 1 else PALE if not st else MID, 2)
        return
    if t == 'icon': d.r(x + 1, y + 1, 10, 10, 'none', 3, MID if not st else INK); return
    if t == 'logo': d.r(x, y, 15, 15, INK, 5); return
    if t == 'face': d.c(x + 11, y + 11, 11, BLUE2); d.c(x + 11, y + 8.5, 3.6, BLUE); d.p('M%.1f %.1fa7 6 0 0 1 14 0z' % (x + 4, y + 19.5), BLUE); return
    if t == 'faces': [d.c(x + 9 + i * 12, y + 9, 9, (BLUE2, BLUE3, BLUE2)[i], GROUND) for i in range(3)]; return
    if t == 'flag': d.r(x, y, w, h, BLUE2, 1); d.r(x, y, w / 3, h, BLUE, 1); return
    if t == 'dot': d.c(x + 3, y + 3, 3, BLUE); return
    if t == 'chip': d.r(x, y, w, h, BLUE3, h / 2); d.r(x + 8, y + h / 2 - 2, w - 16, 4, BLUE, 2); return
    if t == 'chips':
        k = int(w // 36) or 1
        for i in range(min(k, 5)): d.r(x + i * 36, y, 32, h, GROUND if i else INK, h / 2, LINE if i else None); d.r(x + i * 36 + 8, y + h / 2 - 2, 16, 4, PALE if i else GROUND, 2)
        return
    if t == 'badge': d.c(x + 6.5, y + 6.5, 6.5, INK if st else BLUE); return
    if t == 'check': d.r(x, y, 12, 12, BLUE, 3); d.p('M%.1f %.1fl2.4 2.6 4.4-5' % (x + 2.8, y + 6.2), 'none', GROUND, 1.6); return
    if t == 'radio': d.c(x + 6, y + 6, 5.4, GROUND, MID); d.c(x + 6, y + 6, 2.6, BLUE); return
    if t == 'switch': d.r(x, y, 22, 12, BLUE, 6); d.c(x + 16, y + 6, 4.4, GROUND); return
    if t == 'stars': [d.p('M%.1f %.1fl1.5 3.2 3.4.4-2.5 2.4.7 3.4-3.1-1.7-3.1 1.7.7-3.4-2.5-2.4 3.4-.4z' % (x + 5 + i * 10, y), '#f0a92b' if i < 4 else LINE) for i in range(5)]; return
    if t == 'grip': [d.c(x + 2 + (i % 2) * 4, y + 2 + (i // 2) * 4, 1, PALE) for i in range(6)]; return
    if t == 'chevron': d.p('M%.1f %.1fl4 4-4 4' % (x + 2, y + 1), 'none', MID); return
    if t == 'close': d.p('M%.1f %.1fl7 7m0-7l-7 7' % (x + 1.5, y + 1.5), 'none', MID); return
    if t == 'more': [d.c(x + 2 + i * 4, y + 2, 1.2, MID) for i in range(3)]; return
    if t == 'line': d.r(x, y, w, 1, LINE, 0); return
    if t == 'act': d.r(x, y, min(w, 260), h, ACT, 5); d.r(x + min(w, 260) / 2 - 11, y + h / 2 - 2, 22, 4, GROUND, 2); return
    if t == 'act2': d.r(x, y, w, h, GROUND, 5, PALE); d.r(x + w / 2 - 10, y + h / 2 - 2, 20, 4, MID, 2); return
    if t == 'acts': [d.r(x + i * 18, y, 14, 14, GROUND, 4, PALE) for i in range(int((w + 4) // 18))][:4]; return
    if t == 'tabs': 
        for i in range(int(w // 34)): d.r(x + i * 34, y + 2, 24, 5, INK if not i else PALE, 2)
        d.r(x, y + h - 1, w, 1, LINE, 0); d.r(x, y + h - 2, 24, 2, INK, 0); return
    if t == 'seg':
        w = min(w, 96); d.r(x, y, w, h, SOFT, 5, LINE); d.r(x + 2, y + 2, w / 3, h - 4, GROUND, 4, LINE)
        for i in range(3): d.r(x + 2 + w / 3 * i + w / 6 - 7, y + h / 2 - 2, 13, 4, INK if not i else PALE, 2)
        return
    if t in ('pick', 'find', 'field'):
        d.r(x, y, w, h, GROUND, 5, PALE); d.r(x + (18 if t == 'find' else 8), y + h / 2 - 2, min(34, w * .5), 4, PALE, 2)
        if t == 'find': d.c(x + 9, y + h / 2 - .5, 3, 'none', MID)
        if t == 'pick': d.p('M%.1f %.1fl3 3 3-3' % (x + w - 13, y + h / 2 - 1.5), 'none', MID)
        return
    if t == 'area': d.r(x, y, w, h, GROUND, 5, PALE); d.r(x + 8, y + 9, w * .6, 4, PALE, 2); d.r(x + 8, y + 18, w * .42, 4, PALE, 2); return
    if t == 'slider': d.r(x, y + 3.5, w, 3, LINE, 1.5); d.r(x, y + 3.5, w * .6, 3, BLUE, 1.5); d.c(x + w * .6, y + 5, 5, GROUND, BLUE); return
    if t == 'play': d.c(x + 10, y + 10, 10, INK); d.p('M%.1f %.1fl7 4-7 4z' % (x + 7.6, y + 6), GROUND); return
    if t == 'pages': [d.r(x + i * 16, y, 12, 12, INK if i == 1 else GROUND, 3, None if i == 1 else LINE) for i in range(int(min(w, 100) // 16))]; return
    if t == 'legend': [(d.c(x + 3 + i * 32, y + 3, 3, (BLUE, BLUE2, INK)[i]), d.r(x + 9 + i * 32, y + 1, 17, 4, PALE, 2)) for i in range(3) if i * 32 + 26 <= w + 2]; return
    if t == 'mark': d.r(x, y, w, h, INK, 6); d.r(x + 8, y + h / 2 - 2, w - 16, 4, GROUND, 2); return
    if t == 'bar': d.r(x, y, w, h, LINE, 3); d.r(x, y, w * .64, h, BLUE if not st else INK, 3); return
    if t == 'ring': d.c(x + 17, y + 17, 14, 'none', LINE); d.p('M%.1f %.1fa14 14 0 1 1-13 9' % (x + 17, y + 3), 'none', BLUE, 4); return
    if t == 'axisx': [d.r(x + w * (i + .5) / 6 - 7, y, 14, 4, PALE, 2) for i in range(6)]; return
    if t in ('axisy', 'axisr'): [d.r(x + (2 if t == 'axisy' else 0), y + 4 + (h - 14) * i / 3, 14, 4, PALE, 2) for i in range(4)]; return
    if t in ('pic', 'film', 'drawing'):
        d.r(x, y, w, h, BLUE2 if t != 'film' else INK, 5 if w > 40 else 4)
        if t == 'film': d.p('M%.1f %.1fl12 7-12 7z' % (x + w / 2 - 5, y + h / 2 - 7), GROUND)
        elif w > 40: d.p('M%.1f %.1fl%.1f %.1f %.1f %.1f %.1f %.1f %.1f %.1fz' % (x, y + h * .8, w * .3, -h * .34, w * .24, h * .22, w * .2, -h * .16, w * .26, h * .28), '#9bb4ee'); d.c(x + w * .76, y + h * .24, min(w, h) * .07, '#9bb4ee')
        return
    if t == 'map':
        d.r(x, y, w, h, SOFT, 5); d.p('M%.1f %.1fl%.1f %.1f %.1f %.1fM%.1f %.1fl%.1f %.1fM%.1f %.1fl%.1f %.1f' % (x, y + h * .62, w * .36, -h * .2, w * .64, h * .3, x + w * .3, y, w * .12, h, x + w * .7, y, -w * .1, h), 'none', LINE, 3)
        for a, b in ((.3, .4), (.56, .66), (.74, .3)): d.c(x + w * a, y + h * b, 4, BLUE, GROUND)
        return
    if t == 'p-ring': d.p('M%.1f %.1fa23 23 0 1 1-.1 0z' % (x + 31, y + 8), 'none', BLUE3, 9); d.p('M%.1f %.1fA23 23 0 0 1 %.1f %.1f' % (x + 17.5, y + 49.6, x + 12.4, y + 17.5), 'none', BLUE2, 9); d.p('M%.1f %.1fA23 23 0 1 1 %.1f %.1f' % (x + 31, y + 8, x + 17.5, y + 49.6), 'none', BLUE, 9); return
    if t == 'p-gauge': d.p('M%.1f %.1fa31 31 0 0 1 62 0' % (x + 8, y + 40), 'none', BLUE3, 9); d.p('M%.1f %.1fa31 31 0 0 1 46-28.5' % (x + 8, y + 40), 'none', BLUE, 9); return
    if t == 'p-radar':
        import math
        P6 = lambda r: 'M' + 'L'.join('%.1f %.1f' % (x + 42 + r * v * math.sin(i * math.pi / 3), y + 41 - r * v * math.cos(i * math.pi / 3)) for i, v in enumerate((1, 1, 1, 1, 1, 1) if r > 0 else (0,) * 6)) + 'z'
        [d.p(P6(r), 'none', LINE, 1) for r in (36, 24, 12)]; V6 = (.9, .6, .8, .5, .86, .7); d.p('M' + 'L'.join('%.1f %.1f' % (x + 42 + 36 * v * math.sin(i * math.pi / 3), y + 41 - 36 * v * math.cos(i * math.pi / 3)) for i, v in enumerate(V6)) + 'z', BLUE3, BLUE, 1.8); return
    if t == 'p-candles':
        m = max(8, min(16, int(w // 14))); bw = w / m; v = .7
        for i in range(m):
            dv = (-.12, .07, -.1, -.14, .09, -.08, .12, -.16, .06, -.1, -.07, .1, -.12, .05, -.09, -.06)[i]; a, b = sorted((v, v + dv)); d.r(x + i * bw + bw * .48, y + h * (a - .06), 1.2, h * (b - a + .12), MID, 0); d.r(x + i * bw + bw * .22, y + h * a, bw * .6, h * (b - a), BLUE if dv < 0 else BLUE2, 1); v += dv
        return
    if t == 'p-units': q = min(w, h) / 8; [d.r(x + (i % 8) * q, y + (i // 8) * q, q * .76, q * .76, BLUE if i < 32 else BLUE2 if i < 56 else SOFT, 2) for i in range(64)]; return
    if t == 'p-spark': [d.r(x + i * (w / 8), y + h - h * v, w / 8 - 2, h * v, BLUE if i == 7 else BLUE2, 1) for i, v in enumerate((.4, .52, .46, .6, .58, .74, .7, .95))]; return
    if t in ('p-bars', 'p-stack'):
        m = max(6, min(12, int(w // 20))); bw = w / m
        for i in range(m):
            v = (.55, .7, .62, .8, .74, .6, .9, .84, .5, .56, .42, .34)[i % 12]; d.r(x + i * bw + bw * .16, y + h - h * v, bw * .68, h * v, BLUE if i == m - 4 else BLUE2, 2)
            if t == 'p-stack': d.r(x + i * bw + bw * .16, y + h - h * v, bw * .68, h * v * .28, INK if i == m - 4 else BLUE3, 2)
        d.r(x, y + h - .5, w, 1, LINE, 0); return
    if t == 'p-hbars': [d.r(x, y + i * (h / 5) + 2, w * v, h / 5 - 5, BLUE if not i else BLUE2, 2) for i, v in enumerate((.95, .74, .6, .42, .26))]; return
    if t in ('p-line', 'p-area'):
        pts = [(x + w * i / 7, y + h * v) for i, v in enumerate((.8, .66, .72, .5, .56, .36, .4, .16))]; s = 'M' + 'L'.join('%.1f %.1f' % q for q in pts)
        [d.r(x, y + h * i / 3, w, .8, LINE, 0) for i in range(1, 4)]
        if t == 'p-area': d.p(s + 'L%.1f %.1fL%.1f %.1fz' % (x + w, y + h, x, y + h), BLUE3)
        d.p(s, 'none', BLUE, 2); return
    if t == 'p-heat': c = max(6, int(w // 12)); r_ = max(3, int(h // 12)); [d.r(x + i % c * (w / c), y + i // c * (h / r_), w / c - 2, h / r_ - 2, (SOFT, BLUE3, BLUE2, BLUE)[(i * 7 + i // 5) % 4], 2) for i in range(c * r_)]; return
    if t == 'p-dots': d.r(x, y, .8, h, LINE, 0); d.r(x, y + h, w, .8, LINE, 0); [d.c(x + w * a, y + h * b, q, BLUE2 if i else BLUE) for i, (a, b, q) in enumerate(((.7, .3, 5), (.2, .7, 3), (.34, .56, 4), (.46, .64, 2.5), (.56, .44, 4), (.82, .5, 3), (.9, .2, 3.4)))]; return
    if t == 'p-funnel': [d.r(x + i * w / 4 + 1, y + h * (1 - v) / 2, w / 4 - 3, h * v, (BLUE, '#7fa0f3', BLUE2, BLUE3)[i], 3) for i, v in enumerate((1, .7, .46, .3))]; return
    if t == 'p-time': [d.r(x + w * a, y + i * (h / 5) + 2, w * b, h / 5 - 5, (BLUE2, BLUE, BLUE2, BLUE3, BLUE2)[i], 3) for i, (a, b) in enumerate(((0, .4), (.2, .36), (.42, .3), (.5, .46), (.74, .24)))]; return
    if t == 'p-flow': d.r(x, y, w, h, SOFT, 5); [d.p('M%.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1f' % (x + w * a, y + h * b, x + w * .4, y + h * b, x + w * .5, y + h * .6, x + w * .62, y + h * .6), 'none', BLUE2, 2.4) for a, b in ((.08, .3), (.12, .8), (.3, .16))]; d.c(x + w * .62, y + h * .6, 5, BLUE, GROUND); return
    d.r(x, y, w, h, PALE, 2)
def drawcols(d, k, x, y, w, h, tab, T):
    """a row of a table on the shared columns"""
    rows = [tab['k'][T[0]]] + T[1]; cells = lambda q: [z for z in q['k'] if z['t'] != 'gap']; m = max(len(cells(q)) for q in rows); W = [0] * m
    for q in rows:
        for i, z in enumerate(cells(q)): W[i] = max(W[i], size(z)[0])
    free = max(0, w - sum(W) - 10 * (m - 1)); W[0] += free * .4; W = [a + (free * .6 / (m - 1) if i and m > 1 else 0) for i, a in enumerate(W)]; s = min(1, (w - 10 * (m - 1)) / sum(W)); W = [a * s for a in W]; cx = x
    ref = cells(T[1][0]) if T[1] else []
    for i, z in enumerate(cells(k)):
        a, b = size(z); a = min(a, W[i]); rt = z.get('right') or i < len(ref) and ref[i].get('right'); draw(d, z, cx + (W[i] - a if rt else 0), y + (h - b) / 2, W[i] if isflex(z) else a, b); cx += W[i] + 10
    if k is not rows[-1]: d.r(x, y + h + 3.5, w, .8, LINE, 0)
def places(tree, kind='card', width=None):
    """where each atom stands, as shares of the component: (atom, left, top, width, height, strongest)"""
    n = prep(tree); a, b = size(n); k = AT.COMPONENTS[kind][4] or kind if kind in AT.COMPONENTS else kind; w = max(width or (300 if k in WIDE else 190 if k == 'sidemenu' else 250), min(a, 420)); d = D(); draw(d, n, 0, 0, w, b); return [(t, x / w, y / max(b, 1), ww / w, h / max(b, 1), s) for t, x, y, ww, h, s in d.pos], w, b
WIDE = {'chart', 'table', 'map', 'topbar', 'pagehead', 'toolbar', 'hero', 'band', 'calendar', 'filter', 'form', 'composer', 'steps', 'sitefoot', 'logos', 'code', 'tabs', 'footbar', 'player', 'thing', 'sectionhead'}
def svg(line, kind='card', title='', width=None, hi=None):
    BODY[0] = 1 if re.search('one line', title, re.I) else 2 if kind in ('list', 'list-item', 'tabs', 'menu', 'table', 'choice', 'timeline', 'stepper') or re.search('two lines', title, re.I) else 4
    if kind == 'table': line = re.sub(r'plot-(hbars|time|stack|flow|funnel)\b', 'progress-bar', re.sub(r'plot-(heat|units|line|area|bars|dots|candles)\b', 'plot-spark', line))   # a plot in a cell is small
    n = prep(P.parse(line)); a, b = size(n); kind = AT.COMPONENTS[kind][4] or kind if kind in AT.COMPONENTS else kind; w = width or (300 if kind in WIDE else 190 if kind == 'sidemenu' else 250); w = max(w, min(a, 420)); d = D(hi); h = b; draw(d, n, 12, 12, w, h)
    return '<svg class="anat" viewBox="0 0 %.0f %.0f" width="%.0f" height="%.0f" role="img" aria-label="%s"><rect x=".5" y=".5" width="%.1f" height="%.1f" rx="8" fill="#fff" stroke="%s"/>%s</svg>' % (w + 24, h + 24, w + 24, h + 24, title.replace('"', ''), w + 23, h + 23, LINE, ''.join(d.o))
