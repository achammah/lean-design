#!/usr/bin/env python3
"""Draws the plan of a layout in code (SVG) from one short line.

  r(a:20, b)      a row: parts side by side, with weights       c(a:10, b)   a column: parts one above the other
  g3(card*6)      a grid of 3 columns                            z(a, b)      b on top of a
  at[x y w h](a)  a part at a place, in per cent                 card(a)      a white box round a part; panel(a) a pale one; pad(a) air round it
  leaf*n:w        a part with n items and the weight w
Leaves: see LEAF. Frames: desktop tablet phone watch widget wide tv car band print game.
  python3 -I wire.py sheet out.html   every sample, to look at"""
import html, re, sys
FRAME = {'desktop': (176, 112, 4), 'tablet': (132, 100, 5), 'phone': (60, 122, 8), 'watch': (64, 76, 18), 'widget': (76, 76, 14), 'wide': (152, 72, 14), 'tv': (184, 104, 3), 'car': (176, 98, 8), 'band': (176, 62, 3), 'print': (84, 118, 1), 'game': (176, 100, 3), 'square': (76, 76, 38), 'tall': (84, 150, 3)}
TOK = re.compile(r'\s*(?:(?P<name>[a-z]+)(?P<num>\d+)?(?P<at>\[[^\]]*\])?(?P<open>\()?|(?P<p>[(),])|\*(?P<n>\d+)|:(?P<w>[\d.]+))')


class Node:
    def __init__(s, name, num, at): s.name, s.num, s.at, s.kids, s.n, s.w = name, num, at, [], None, None


def parse(t):
    pos = 0; stack = [Node('root', None, None)]; last = None
    while pos < len(t):
        if t[pos:].strip() == '': break
        m = TOK.match(t, pos)
        if not m or m.end() == pos: raise ValueError('cannot read %r at %r' % (t, t[pos:pos + 12]))
        pos = m.end()
        if m.group('name'):
            last = Node(m.group('name'), int(m.group('num') or 0), [float(x) for x in m.group('at')[1:-1].split()] if m.group('at') else None); stack[-1].kids.append(last)
            if m.group('open'): stack.append(last)
        elif m.group('p') == '(': raise ValueError('stray ( in %r' % t)
        elif m.group('p') == ')':
            last = stack.pop()
            if not stack: raise ValueError('one ) too many in %r' % t)
        elif m.group('n'): last.n = int(m.group('n'))
        elif m.group('w'): last.w = float(m.group('w'))
    if len(stack) != 1: raise ValueError('a ) is missing in %r' % t)
    if len(stack[0].kids) != 1: raise ValueError('one outer part is needed in %r' % t)
    return stack[0].kids[0]


class Pen:
    def __init__(s): s.o = []
    def b(s, c, x, y, w, h, r=1.5):
        if w > .4 and h > .4: s.o.append('<rect class="%s" x="%.1f" y="%.1f" width="%.1f" height="%.1f"%s/>' % (c, x, y, w, h, ' rx="%.1f"' % min(r, w / 2, h / 2) if r else ''))
    def c(s, c, x, y, r): s.o.append('<circle class="%s" cx="%.1f" cy="%.1f" r="%.1f"/>' % (c, x, y, r))
    def p(s, c, d): s.o.append('<path class="%s" d="%s"/>' % (c, d))


def lines(P, x, y, w, h, n, c='t', widths=(1, .94, .98, .7), step=None, th=1.8):
    step = step or min(5.2, h / max(1, n))
    for i in range(n):
        if (i + .5) * step > h + .5: break
        P.b(c, x, y + i * step + (step - th) / 2, w * widths[i % len(widths)], th, .9)


def leaf(P, k, n, x, y, w, h, num=0):
    s = min(w, h)
    if k == 'gap': return
    if k in ('pic', 'film'):
        P.b('pi', x, y, w, h, 2)
        if k == 'pic' and w > 12 and h > 9: P.p('ph', 'M%.1f %.1fl%.1f %.1fl%.1f %.1fl%.1f %.1fl%.1f %.1fv%.1fh%.1fz' % (x + 1, y + h * .8, w * .28, -h * .34, w * .2, h * .2, w * .18, -h * .16, w * .34 - 2, h * .22, h * .28 - 1, -(w - 2) )); P.c('ph', x + w * .74, y + h * .28, min(3, s * .1))
        if k == 'film': q = min(7, s * .18); P.c('wh', x + w / 2, y + h / 2, q); P.p('in', 'M%.1f %.1fl%.1f %.1fl%.1f %.1fz' % (x + w / 2 - q * .3, y + h / 2 - q * .45, q * .9, q * .45, -q * .9, q * .45))
    elif k == 'side':
        P.b('na', x, y, w, h, 0); P.b('in', x + w * .14, y + 5, w * .42, 2.4); m = n or max(3, int((h - 16) / 7))
        for i in range(m):
            yy = y + 14 + i * 7
            if yy + 4 > y + h: break
            if i == 1: P.b('wh', x + w * .07, yy - 2.2, w * .86, 6.2, 2)
            P.b('ic', x + w * .14, yy - .7, 3, 3, 1); P.b('t', x + w * .14 + 5.5, yy, w * (.5 if i % 2 else .4), 1.7)
    elif k == 'rail':
        P.b('na', x, y, w, h, 0)
        for i in range(n or 5):
            yy = y + 6 + i * 9
            if yy + 4 > y + h: break
            if i == 1: P.b('wh', x + w / 2 - 3.6, yy - 1.6, 7.2, 7.2, 2)
            P.b('ic', x + w / 2 - 2, yy, 4, 4, 1.2)
    elif k == 'bar': P.b('na', x, y, w, h, 0); P.b('in', x + 4, y + h / 2 - 1.2, min(16, w * .22), 2.4); [P.b('t', x + w * .42 + i * 12, y + h / 2 - .9, 8, 1.8) for i in range(min(n or 3, int(w * .4 / 12)))]; P.b('ic', x + w - 9, y + h / 2 - 2, 4, 4, 2)
    elif k == 'back': P.p('st', 'M%.1f %.1fl-3 3l3 3' % (x + 7, y + h / 2 - 3)); P.b('in', x + w * .3, y + h / 2 - 1.1, w * .4, 2.2); P.b('ic', x + w - 8, y + h / 2 - 1.6, 3.2, 3.2, 1.6)
    elif k == 'tabbar':
        P.b('na', x, y, w, h, 0); m = n or 4
        for i in range(m): cx = x + w * (i + .5) / m; P.b('in' if i == 0 else 'ic', cx - 2, y + h / 2 - 3, 4, 4, 1.2); P.b('in' if i == 0 else 't', cx - 2.6, y + h / 2 + 2.4, 5.2, 1.2)
    elif k == 'head': P.b('in', x, y + h / 2 - 1.8, min(46, w * .4), 3.6); P.b('ac', x + w - min(20, w * .2), y + h / 2 - 3.4, min(20, w * .2), 6.8, 2)
    elif k == 'title': P.b('in', x, y + h / 2 - 1.8, min(52, w * .62), 3.6)
    elif k == 'big': q = min(h * .5, 8); P.b('in', x, y + h / 2 - q / 2, w * .8, q, 1.5)
    elif k == 'cbig':
        m = n or 1; q = min(h / m * .62, 7)
        for i in range(m): ww = w * (.74 if i % 2 == 0 else .5); P.b('in', x + (w - ww) / 2, y + h * (i + .5) / m - q / 2, ww, q, 1.5)
    elif k == 'lbig':
        m = n or 2; q = min(h / m * .62, 7)
        for i in range(m): P.b('in', x, y + h * (i + .5) / m - q / 2, w * (.94 if i % 2 == 0 else .62), q, 1.5)
    elif k == 'text': m = n or max(1, int(h / 4.6)); lines(P, x, y, w, h, m)
    elif k == 'ctext':
        for i in range(n or 2): ww = w * (.66 if i % 2 == 0 else .44); P.b('t', x + (w - ww) / 2, y + i * 4.6 + 1.2, ww, 1.8)
    elif k == 'label': P.b('t', x, y + h / 2 - .9, min(w * .5, 26), 1.8)
    elif k == 'list':
        m = n or max(2, int(h / 11)); st = h / m; q = min(st * .62, 8)
        for i in range(m):
            yy = y + i * st; P.b('ob', x, yy + (st - q) / 2, q, q, 2); P.b('in', x + q + 3, yy + st / 2 - 2.6, w * (.42 if i % 2 else .34), 1.8); P.b('t', x + q + 3, yy + st / 2 + 1, w * (.3 if i % 2 else .46), 1.5)
            if w > 46: P.b('t', x + w - 9, yy + st / 2 - 1, 9, 1.8)
            if i and st > 7: P.b('li', x, yy, w, .5, 0)
    elif k == 'rows':
        m = n or max(3, int(h / 7)); st = h / (m + 1); cs = num or 4
        P.b('sf', x, y, w, st, 0)
        for j in range(cs): P.b('t', x + w * j / cs + 2, y + st / 2 - .8, w / cs * .45, 1.6)
        for i in range(m):
            yy = y + (i + 1) * st; P.b('li', x, yy, w, .5, 0)
            for j in range(cs): P.b('in' if j == 0 else 't', x + w * j / cs + 2, yy + st / 2 - .8, w / cs * (.68 if j == 0 else (.5, .36, .56)[(i + j) % 3]), 1.6)
    elif k == 'cards':
        m = n or 6; cs = num or 3; rs = -(-m // cs); gp = 4; cw = (w - gp * (cs - 1)) / cs; ch = (h - gp * (rs - 1)) / rs
        for i in range(m): cx = x + (i % cs) * (cw + gp); cy = y + (i // cs) * (ch + gp); P.b('cd', cx, cy, cw, ch, 2); P.b('pi', cx + 1.2, cy + 1.2, cw - 2.4, ch * .56, 1.5); P.b('in', cx + 2.5, cy + ch * .66, cw * .55, 1.7); ch > 15 and P.b('t', cx + 2.5, cy + ch * .82, cw * .36, 1.4)
    elif k in ('tiles', 'mix'):
        m = n or 9; cs = num or 3; rs = -(-m // cs); gp = 2.5; cw = (w - gp * (cs - 1)) / cs; ch = (h - gp * (rs - 1)) / rs
        if k == 'tiles': [P.b('pi', x + (i % cs) * (cw + gp), y + (i // cs) * (ch + gp), cw, ch, 1.5) for i in range(m)]
        else:
            hs = [[.34, .42, .24], [.5, .22, .28], [.26, .34, .4], [.44, .3, .26], [.3, .28, .42]]
            for j in range(cs):
                yy = y
                for q in hs[j % 5]: P.b('pi', x + j * (cw + gp), yy, cw, h * q - gp, 1.5); yy += h * q
    elif k == 'kpi':
        m = n or 4; gp = 4; cw = (w - gp * (m - 1)) / m
        for i in range(m): cx = x + i * (cw + gp); P.b('cd', cx, y, cw, h, 2); P.b('t', cx + 3, y + h * .2, cw * .5, 1.5); P.b('fi', cx + 3, y + h * .48, cw * .46, min(5, h * .3), 1)
    elif k == 'figure': q = min(h * .6, 11); P.b('fi', x, y + (h - q) / 2, min(w * .62, q * 5), q, 1.5)
    elif k == 'cfigure': q = min(h * .6, 13); ww = min(w * .7, q * 4); P.b('fi', x + (w - ww) / 2, y + (h - q) / 2, ww, q, 1.5)
    elif k in ('chart', 'area'):
        for i in range(1, 4): P.b('li', x, y + h * i / 4, w, .5, 0)
        pts = [.72, .6, .66, .42, .5, .28, .34, .14]; d = 'M' + 'L'.join('%.1f %.1f' % (x + w * i / 7, y + h * v) for i, v in enumerate(pts))
        if k == 'area': P.p('fa', d + 'V%.1fH%.1fz' % (y + h, x))
        P.p('sb', d)
    elif k in ('bars', 'hbars', 'stack'):
        m = n or 7; v = [.5, .72, .44, .9, .62, .8, .36, .58, .7, .48, .84, .66]
        for i in range(m):
            q = v[i % 12]
            if k == 'hbars': st = h / m; P.b('t', x, y + i * st + st / 2 - .8, w * .2, 1.6); P.b('fi', x + w * .26, y + i * st + st * .22, w * .74 * (1 - i / (m + 2)), st * .56, 1)
            else:
                st = w / m; P.b('fi', x + i * st + st * .18, y + h * (1 - q), st * .64, h * q, 1)
                if k == 'stack': P.b('pi', x + i * st + st * .18, y + h * (1 - q), st * .64, h * q * .4, 1)
    elif k == 'ring': r = s * .36; P.c('rg', x + w / 2, y + h / 2, r); P.p('rb', 'M%.1f %.1fA%.1f %.1f 0 1 1 %.1f %.1f' % (x + w / 2, y + h / 2 - r, r, r, x + w / 2 - r * .95, y + h / 2 + r * .31)); r > 9 and P.b('in', x + w / 2 - r * .42, y + h / 2 - 1.6, r * .84, 3.2)
    elif k == 'map':
        P.b('mp', x, y, w, h, 0); P.p('rd', 'M%.1f %.1fL%.1f %.1fM%.1f %.1fL%.1f %.1fM%.1f %.1fL%.1f %.1f' % (x, y + h * .7, x + w, y + h * .3, x + w * .3, y, x + w * .45, y + h, x + w * .78, y, x + w * .62, y + h))
        for a, b in [(.24, .36), (.56, .54), (.8, .24), (.42, .78)][:n or 3]: P.c('ac' if a == .56 else 'fi', x + w * a, y + h * b, 2.6)
    elif k == 'route': P.b('mp', x, y, w, h, 0); P.p('sb', 'M%.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1f' % (x + w * .2, y + h * .8, x + w * .3, y + h * .3, x + w * .6, y + h * .8, x + w * .8, y + h * .24)); P.c('in', x + w * .2, y + h * .8, 2.4); P.c('ac', x + w * .8, y + h * .24, 2.8)
    elif k == 'month':
        cw, ch = w / 7, h / 5
        for i in range(8): P.b('li', x + i * cw, y, .5, h, 0)
        for i in range(6): P.b('li', x, y + i * ch, w, .5, 0)
        for a, b, l in [(1, 0, 1), (3, 1, 2), (0, 2, 1), (5, 2, 1), (2, 3, 3), (6, 3, 1), (4, 4, 1)]: P.b('fi', x + a * cw + 1, y + b * ch + ch * .45, cw * l - 2, min(3.4, ch * .3), 1)
        P.b('ac', x + 3 * cw + 1, y + 2 * ch + 1, 3, 3, 1.5)
    elif k in ('week', 'day'):
        cs = num or (5 if k == 'week' else 1); cw = (w - 8) / cs
        for i in range(6): P.b('li', x + 8, y + h * i / 6, w - 8, .5, 0); P.b('t', x, y + h * i / 6, 5, 1.3)
        for j in range(cs):
            j and P.b('li', x + 8 + j * cw, y, .5, h, 0)
            for a, b in ([(.08, .24), (.5, .18)], [(.22, .34)], [(.04, .16), (.36, .3), (.76, .16)], [(.3, .2), (.62, .28)], [(.14, .5)])[j % 5]: P.b('fi', x + 9 + j * cw, y + h * a, cw - 2, h * b, 1.2)
        P.b('ac', x + 8, y + h * .46, w - 8, .9, 0)
    elif k in ('gantt', 'sched'):
        m = n or max(3, int(h / 9)); st = h / m; lw = w * .24
        for i in range(m):
            P.b('li', x, y + i * st, w, .5, 0); P.b('ob' if k == 'sched' else 't', x, y + i * st + st / 2 - (1.8 if k == 'sched' else .8), 3.6 if k == 'sched' else lw * .7, 3.6 if k == 'sched' else 1.7, 1.8); k == 'sched' and P.b('t', x + 5.5, y + i * st + st / 2 - .8, lw * .5, 1.6)
            for a, b in ([(.02, .34), (.5, .3)] if k == 'sched' else [(.04 + .12 * i, .34)]): P.b('fi', x + lw + (w - lw) * ((a + .1 * (i % 3)) if k == 'sched' else a), y + i * st + st * .24, (w - lw) * min(b, .98 - a - (.1 * (i % 3) if k == 'sched' else 0)), st * .52, 1.2)
        P.b('ac', x + lw + (w - lw) * .45, y, .9, h, 0)
    elif k == 'board':
        m = n or 4; gp = 3.5; cw = (w - gp * (m - 1)) / m
        for i in range(m):
            cx = x + i * (cw + gp); P.b('sf', cx, y, cw, h, 2); P.b('in', cx + 3, y + 3, cw * .44, 1.8); yy = y + 8
            for q in ([.2, .26, .18], [.26, .18], [.18, .2], [.3], [.2, .2])[i % 5]:
                if yy + h * q < y + h: P.b('cd', cx + 2, yy, cw - 4, h * q, 1.6); P.b('t', cx + 4, yy + 2.6, cw * .5, 1.5); yy += h * q + 2.6
    elif k == 'tree':
        m = n or max(4, int(h / 6)); st = h / m
        for i in range(m): d = (0, 1, 1, 2, 2, 1, 0, 1)[i % 8]; P.b('ic', x + d * 5, y + i * st + st / 2 - 1.4, 2.8, 2.8, .8); P.b('in' if d == 0 else 't', x + d * 5 + 4.6, y + i * st + st / 2 - .8, w * (.44 - .05 * d), 1.7)
    elif k == 'graph':
        q = [(.04, .4), (.36, .14), (.36, .66), (.7, .4)]; bw, bh = w * .24, h * .2
        for a, b in ((0, 1), (0, 2), (1, 3), (2, 3)): P.p('st', 'M%.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1f' % (x + w * q[a][0] + bw, y + h * q[a][1] + bh / 2, x + w * q[a][0] + bw + 7, y + h * q[a][1] + bh / 2, x + w * q[b][0] - 7, y + h * q[b][1] + bh / 2, x + w * q[b][0], y + h * q[b][1] + bh / 2))
        for i, (a, b) in enumerate(q): P.b('cd', x + w * a, y + h * b, bw, bh, 2); P.b('ac' if i == 3 else 'fi', x + w * a + 2, y + h * b + bh / 2 - 1.5, 3, 3, 1); P.b('t', x + w * a + 7, y + h * b + bh / 2 - .8, bw * .5, 1.6)
    elif k == 'net':
        q = [(.5, .5), (.2, .3), (.3, .78), (.75, .22), (.82, .7), (.52, .1)]
        for a, b in ((0, 1), (0, 2), (0, 3), (0, 4), (3, 5), (1, 2)): P.p('st', 'M%.1f %.1fL%.1f %.1f' % (x + w * q[a][0], y + h * q[a][1], x + w * q[b][0], y + h * q[b][1]))
        for i, (a, b) in enumerate(q): P.c('ac' if i == 0 else 'fi', x + w * a, y + h * b, 4.4 if i == 0 else 3)
    elif k == 'org':
        bw, bh = w * .2, h * .18; P.p('st', 'M%.1f %.1fV%.1fM%.1f %.1fV%.1fH%.1fV%.1f' % (x + w / 2, y + bh, y + h * .6, x + w * .14, y + h * .6, y + h * .32, x + w * .86, y + h * .6))
        for a, b in ((.5, 0), (.14, .6), (.5, .6), (.86, .6)): P.b('cd', x + w * a - bw / 2, y + h * b, bw, bh, 2); P.b('ob', x + w * a - bw / 2 + 2, y + h * b + bh / 2 - 2, 4, 4, 2); P.b('t', x + w * a - bw / 2 + 8, y + h * b + bh / 2 - .8, bw * .4, 1.6)
    elif k == 'heat':
        cs, rs = num or 12, n or 6; cw, ch = w / cs, h / rs
        for i in range(cs * rs): v = (i * 7 + (i // cs) * 5) % 4; P.b(('sf', 'fa', 'pi', 'fi')[v], x + (i % cs) * cw + .5, y + (i // cs) * ch + .5, cw - 1, ch - 1, .8)
    elif k == 'treemap':
        for a, b, cw, ch, cl in ((0, 0, .5, .62, 'fi'), (.5, 0, .3, .62, 'pi'), (.8, 0, .2, .36, 'fa'), (.8, .36, .2, .26, 'pi'), (0, .62, .34, .38, 'pi'), (.34, .62, .36, .38, 'fa'), (.7, .62, .3, .38, 'fi')): P.b(cl, x + a * w + .6, y + b * h + .6, cw * w - 1.2, ch * h - 1.2, 1)
    elif k == 'code': [P.b(('in', 'fi', 't', 't')[i % 4], x + (0, 6, 12, 12, 6)[i % 5], y + i * 5 + 1.5, w * (.3, .44, .5, .28, .36)[i % 5], 1.8) for i in range(n or max(2, int(h / 5)))]
    elif k in ('form', 'fields'):
        m = n or max(2, int(h / 14)); st = h / m
        for i in range(m): P.b('t', x, y + i * st + 1, w * .3, 1.6); P.b('fd', x, y + i * st + 4.4, w, min(8, st - 6), 1.6)
    elif k == 'setrows':
        m = n or max(2, int(h / 12)); st = h / m
        for i in range(m): i and P.b('li', x, y + i * st, w, .5, 0); P.b('in', x, y + i * st + st / 2 - 2.6, w * .32, 1.8); P.b('t', x, y + i * st + st / 2 + 1, w * .46, 1.5); P.b('fi' if i % 2 == 0 else 'ic', x + w - 8, y + i * st + st / 2 - 2, 8, 4, 2)
    elif k == 'field': P.b('fd', x, y + h / 2 - min(5, h / 2), w, min(10, h), 2); P.b('t', x + 4, y + h / 2 - .9, w * .34, 1.8)
    elif k == 'find': P.b('fd', x, y + h / 2 - min(5, h / 2), w, min(10, h), 5); P.c('st', x + 6, y + h / 2 - .4, 1.9); P.b('t', x + 11, y + h / 2 - .9, w * .3, 1.8)
    elif k == 'btn': P.b('ac', x, y + h / 2 - min(5, h / 2), w, min(10, h), 2.5); P.b('wh', x + w / 2 - min(8, w * .2), y + h / 2 - .9, min(16, w * .4), 1.8)
    elif k == 'ghost': P.b('fd', x, y + h / 2 - min(5, h / 2), w, min(10, h), 2.5); P.b('t', x + w / 2 - min(8, w * .2), y + h / 2 - .9, min(16, w * .4), 1.8)
    elif k == 'cbtn': ww = min(34, w * .5); P.b('ac', x + (w - ww) / 2, y + h / 2 - min(4.4, h / 2), ww, min(8.8, h), 4.4)
    elif k == 'lbtn': P.b('ac', x, y + h / 2 - min(4, h / 2), min(26, w * .6), min(8, h), 3)
    elif k == 'fab': q = min(7, s / 2); P.c('ac', x + w - q, y + h - q, q); P.p('sw', 'M%.1f %.1fh5m-2.5 -2.5v5' % (x + w - q - 2.5, y + h - q))
    elif k == 'chips': [P.b('in' if i == 0 else 'fd', x + i * 17, y + h / 2 - min(3.4, h / 2), 15, min(6.8, h), 3.4) for i in range(min(n or 4, int((w + 2) / 17)))]
    elif k == 'tabs':
        m = n or 4; [P.b('in' if i == 0 else 't', x + i * 17, y + h / 2 - .9, 11, 1.8) for i in range(min(m, int((w + 5) / 17)))]; P.b('li', x, y + h - .6, w, .6, 0); P.b('in', x, y + h - 1.2, 11, 1.2, 0)
    elif k == 'seg': m = n or 3; P.b('sf', x, y + h / 2 - 4, w, 8, 4); P.b('wh', x + 1, y + h / 2 - 3, w / m - 1, 6, 3); [P.b('in' if i == 0 else 't', x + w * (i + .5) / m - 4, y + h / 2 - .8, 8, 1.6) for i in range(m)]
    elif k in ('face', 'faces'):
        m = n or 1; st = min(w / m, h * 1.25 if m > 1 else w)
        for i in range(m): P.c('ob', x + st * (i + .5) if m > 1 else x + w / 2, y + h / 2, min(st * .4, h * .46))
    elif k == 'chat':
        m = n or max(2, int(h / 14)); st = h / m
        for i in range(m): me = i % 2; ww = w * (.5 if me else .64); P.b('fi' if me else 'sf', x + (w - ww if me else 0), y + i * st + 1, ww, st - 4, 3); P.b('wh' if me else 't', x + (w - ww if me else 0) + 4, y + i * st + st / 2 - 1.6, ww * .6, 1.7)
    elif k == 'composer': P.b('fd', x, y + max(0, h - 13) / 2, w, min(13, h), 4); P.b('t', x + 5, y + h / 2 - .9, w * .4, 1.8); P.c('ac', x + w - 6.4, y + h / 2, min(3.8, h * .36))
    elif k == 'keypad':
        cw, ch = w / 3, h / 4; [P.b('in', x + (i % 3 + .5) * cw - 1.4, y + (i // 3 + .5) * ch - 2, 2.8, 4, 1) for i in range(12)]
    elif k == 'keys':
        P.b('na', x, y, w, h, 0); ch = h / 4; [P.b('wh', x + 2 + i * (w - 2) / 10, y + r_ * ch + 1.4, (w - 2) / 10 - 1.4, ch - 2.4, 1) for r_ in range(3) for i in range(10)]; P.b('wh', x + w * .24, y + 3 * ch + 1.4, w * .52, ch - 2.4, 1)
    elif k == 'steps':
        m = n or 4; P.b('li', x + 4, y + h / 2 - .5, w - 8, 1, 0)
        for i in range(m): P.c('ac' if i == 1 else 'fi' if i == 0 else 'ic', x + 4 + (w - 8) * i / (m - 1), y + h / 2, min(3.6, h * .42))
    elif k == 'vsteps':
        m = n or 4; st = h / m; P.b('li', x + 3.5, y + st / 2, 1, h - st, 0)
        for i in range(m): P.c('ac' if i == 1 else 'fi' if i == 0 else 'ic', x + 4, y + st * (i + .5), 3); P.b('in' if i == 1 else 't', x + 11, y + st * (i + .5) - .9, w * .5, 1.8)
    elif k == 'meter': P.b('ic', x, y + h / 2 - 1.5, w, 3, 1.5); P.b('fi', x, y + h / 2 - 1.5, w * .58, 3, 1.5)
    elif k == 'slider': P.b('ic', x, y + h / 2 - .8, w, 1.6, .8); P.b('fi', x, y + h / 2 - .8, w * .5, 1.6, .8); P.c('ac', x + w * .5, y + h / 2, 2.8)
    elif k == 'ctrls': m = n or 3; [P.c('ac' if i == m // 2 else 'ic', x + w * (i + .5) / m, y + h / 2, min(h * .46, w / m * .4, 8 if i == m // 2 else 5)) for i in range(m)]
    elif k == 'logos': m = n or 5; [P.b('ic', x + w * (i + .18) / m, y + h / 2 - 1.8, w / m * .64, 3.6, 1.2) for i in range(m)]
    elif k == 'cols': m = n or 3; [(P.b('ob', x + w * i / m, y, 5, 5, 1.6), P.b('in', x + w * i / m, y + 8, w / m * .55, 2), lines(P, x + w * i / m, y + 12, w / m * .82, h - 12, min(3, max(1, int((h - 12) / 4.4))), step=4.4, th=1.5)) for i in range(m)]
    elif k == 'prices':
        m = n or 3; gp = 4; cw = (w - gp * (m - 1)) / m
        for i in range(m): up = 3 if i == 1 and m > 2 else 0; cx = x + i * (cw + gp); P.b('ca' if up else 'cd', cx, y + 3 - up, cw, h - 3 + up, 2.5); P.b('t', cx + 4, y + 8 - up, cw * .4, 1.6); P.b('in', cx + 4, y + 12 - up, cw * .5, 4.6, 1); lines(P, cx + 4, y + 20, cw - 8, h - 32, max(1, int((h - 32) / 4.4)), step=4.4, th=1.4); P.b('ac' if up else 'fd', cx + 4, y + h - 9, cw - 8, 6, 2)
    elif k == 'foot': P.b('na', x, y, w, h, 0); [(P.b('in', x + 6 + w * i / 4, y + 4, 9, 1.6), lines(P, x + 6 + w * i / 4, y + 8, w / 4 * .5, h - 9, 3, step=3.8, th=1.3)) for i in range(4)]
    elif k == 'quote': P.b('fi', x, y, 5, 4, 1); lines(P, x, y + 7, w, h - 14, max(2, int((h - 14) / 5)), 'in', step=5); P.c('ob', x + 3, y + h - 3, 2.8); P.b('t', x + 8, y + h - 3.8, w * .3, 1.6)
    elif k == 'cloud': q = max(6, s * .3); P.c('fa', x + w / 2, y + h / 2, q); P.b('pi', x + w / 2 - q * .42, y + h / 2 - q * .34, q * .84, q * .68, 1.5)
    elif k == 'phonepic': ww = min(w * .7, h * .5); P.b('in', x + (w - ww) / 2, y, ww, h, 5); P.b('wh', x + (w - ww) / 2 + 1.5, y + 1.5, ww - 3, h - 3, 4); P.b('fa', x + (w - ww) / 2 + 4, y + 8, ww - 8, h * .3, 2); lines(P, x + (w - ww) / 2 + 4, y + h * .3 + 12, ww - 8, h * .4, 4)
    elif k == 'dial': r = s * .44; P.c('rg', x + w / 2, y + h / 2, r); [P.b('in', x + w / 2 - .7 + r * .8 * a, y + h / 2 - .7 + r * .8 * b, 1.6, 1.6, .8) for a, b in ((0, -1), (.5, -.87), (.87, -.5), (1, 0), (.87, .5), (.5, .87), (0, 1), (-.5, .87), (-.87, .5), (-1, 0), (-.87, -.5), (-.5, -.87))]; P.p('st', 'M%.1f %.1fL%.1f %.1fM%.1f %.1fL%.1f %.1f' % (x + w / 2, y + h / 2, x + w / 2, y + h / 2 - r * .6, x + w / 2, y + h / 2, x + w / 2 + r * .4, y + h / 2 + r * .2))
    elif k == 'slots': [P.c('fa', x + w * a, y + h * b, s * .13) for a, b in ((.14, .12), (.86, .12), (.14, .88), (.86, .88))]
    elif k == 'spine': m = n or 4; st = h / m; P.b('li', x + w / 2 - .5, y, 1, h, 0); [(P.c('ac' if i == 0 else 'fi', x + w / 2, y + st * (i + .5), 2.4), P.b('cd', x + (0 if i % 2 == 0 else w / 2 + 7), y + st * i + 1.5, w / 2 - 7, st - 3, 2), P.b('t', x + (3 if i % 2 == 0 else w / 2 + 10), y + st * (i + .5) - .8, w * .24, 1.6)) for i in range(m)]
    elif k == 'line': m = n or 5; st = h / m; P.b('li', x + 3.5, y, 1, h, 0); [(P.c('ac' if i == 0 else 'fi', x + 4, y + st * (i + .5), 2.3), P.b('in', x + 11, y + st * (i + .5) - 2.6, w * .4, 1.8), P.b('t', x + 11, y + st * (i + .5) + 1, w * .58, 1.5)) for i in range(m)]
    elif k == 'dots': m = n or 4; [P.c('in' if i == 0 else 'ic', x + w / 2 + (i - (m - 1) / 2) * 5, y + h / 2, 1.3) for i in range(m)]
    elif k == 'grip': P.b('ic', x + w / 2 - 6, y + h / 2 - .8, 12, 1.6, .8)
    elif k == 'peek': m = n or 2; cw = w / (m + .35); [(P.b('cd', x + i * cw, y, min(cw - 3.5, w - i * cw), h, 2), P.b('pi', x + i * cw + 1.2, y + 1.2, min(cw - 5.9, max(1, w - i * cw - 1.2)), h * .6, 1.5), P.b('in', x + i * cw + 2.6, y + h * .72, min(cw * .5, max(1, w - i * cw - 4)), 1.7)) for i in range(m + 1)]
    elif k == 'letters': m = n or 14; [P.b('t', x + w / 2 - 1, y + h * i / m + 1, 2, 1.6, .5) for i in range(m)]
    elif k == 'block': P.b('cd', x, y, w, h, 2); P.b('in', x + 4, y + 4, w * .4, 1.8); h > 14 and P.b('fa', x + 4, y + 9, w - 8, h - 13, 1.5)
    elif k == 'plain': P.b('sf', x, y, w, h, 2)
    elif k == 'ink': P.b('in', x, y, w, h, 0)
    elif k == 'tint': P.b('fa', x, y, w, h, 2)
    elif k == 'pile': P.b('pi', x, y, w, h, 2)
    elif k == 'accent': P.b('ac', x, y, w, h, 2)
    elif k == 'blue': P.b('fi', x, y, w, h, 2)
    elif k == 'dim': P.b('dm', x, y, w, h, 0)
    elif k == 'split': P.b('li', x + w / 2 - .4, y, .8, h, 0)
    elif k == 'key': P.b('wh', x + 2, y + 1, w - 4, h - 2, 2); P.b('ac', x + 6, y + h / 2 - 2, 4, 4, 1); P.b('t', x + 13, y + h / 2 - .8, w * .4, 1.6)
    elif k == 'ticks': m = n or 7; st = h / m; [(P.c('fi' if i < 2 else 'ob', x + 3.4, y + st * (i + .5), 2.6), P.b('t' if i < 2 else 'in', x + 10, y + st * (i + .5) - .9, (w - 10) * (.7, .5, .84, .6)[i % 4], 1.8)) for i in range(m)]
    elif k == 'pairs': m = n or 7; st = h / m; [(i and P.b('li', x, y + i * st, w, .5, 0), P.b('t', x, y + st * (i + .5) - .8, w * (.2, .15, .24)[i % 3], 1.6), P.b('in', x + w * .34, y + st * (i + .5) - .9, w * (.4, .56, .3, .48)[i % 4], 1.8)) for i in range(m)]
    elif k == 'marks':
        m = n or 8; cs = num or 3; st = h / (m + 1); lw = w * .4
        for j in range(cs): P.b('in', x + lw + (w - lw) * (j + .5) / cs - 8, y + st / 2 - 1, 16, 2)
        for i in range(m):
            yy = y + (i + 1) * st; P.b('li', x, yy, w, .5, 0); P.b('t', x, yy + st / 2 - .8, lw * (.7, .5, .6)[i % 3], 1.6)
            for j in range(cs): cx = x + lw + (w - lw) * (j + .5) / cs; P.c('fi', cx, yy + st / 2, 2) if j >= (i % 4) - 1 else P.b('ic', cx - 2, yy + st / 2 - .5, 4, 1)
    elif k in ('arrow', 'arrowl'):
        m = y + h / 2; P.b('t', x + (0 if k == 'arrow' else 3), m - .5, max(1, w - 3), 1, 0)
        P.p('t', 'M%.1f %.1fL%.1f %.1fL%.1f %.1fz' % ((x + w, m, x + w - 4, m - 2.4, x + w - 4, m + 2.4) if k == 'arrow' else (x, m, x + 4, m - 2.4, x + 4, m + 2.4)))
    elif k == 'ruler':
        m = n or 31
        for i in range(m): big = i % 5 == 0; P.b('t', x + (w - 1) * i / (m - 1), y, .9, h if big else h * .55, 0)
        P.b('ac', x + w * .42, y - 1.5, 1.4, h + 3, 0)
    elif k == 'units':
        m = n or 64; cs = max(1, round((m * w / h) ** .5)); st = min(w / cs, h / -(-m // cs)); q = st * .78
        for i in range(m): P.b('fi' if i < m * .5 else 'pi' if i < m * .86 else 'cd', x + (i % cs) * st, y + (i // cs) * st, q, q, q * .24)
    elif k == 'backs':
        m = n or 9
        for i in range(m): g = w / m; hh = h * (.86, 1, .92, .8, .96)[i % 5]; P.b(('pi', 'fa', 'fi', 'pi', 'in')[i % 5], x + g * i, y + h - hh, g * .82, hh, .6)
    elif k == 'life':
        m = n or 4
        for i in range(m): P.b('li', x + w * (i + .5) / m, y, .7, h, 0)
    elif k == 'dotsxy':
        P.b('li', x, y, .7, h, 0); P.b('li', x, y + h, w, .7, 0)
        for i, (a, b, q) in enumerate(((.12, .8, 2), (.2, .66, 3), (.3, .72, 2), (.36, .5, 4), (.46, .56, 2.4), (.54, .36, 3), (.62, .44, 2), (.7, .24, 4.4), (.84, .7, 3.4), (.9, .18, 2.4))): P.c('ac' if i == 8 else 'fi', x + w * a, y + h * b, q)
    elif k == 'sankey':
        for a, b, c_, d, t_ in ((.02, .34, .0, .22, 'pi'), (.36, .18, .5, .18, 'fa'), (.56, .42, .24, .24, 'fa'), (.56 + .2, .2, .7, .28, 'pi')): P.p(t_, 'M%.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1fV%.1fC%.1f %.1f %.1f %.1f %.1f %.1fz' % (x + 4, y + h * a, x + w * .45, y + h * a, x + w * .55, y + h * c_, x + w - 4, y + h * c_, y + h * (c_ + d), x + w * .55, y + h * (c_ + d), x + w * .45, y + h * min(.98, a + b), x + 4, y + h * min(.98, a + b)))
        [P.b('fi', x, y + h * a, 4, h * b, 1) for a, b in ((.02, .34), (.38, .16), (.56, .42))]; [P.b('fi', x + w - 4, y + h * a, 4, h * b, 1) for a, b in ((0, .22), (.24, .22), (.5, .18), (.7, .28))]
    elif k == 'mind':
        for sx in (-1, 1):
            for j, b in enumerate((.14, .5, .86)): P.p('st', 'M%.1f %.1fC%.1f %.1f %.1f %.1f %.1f %.1f' % (x + w / 2, y + h / 2, x + w * (.5 + sx * .14), y + h / 2, x + w * (.5 + sx * .12), y + h * b, x + w * (.5 + sx * .24), y + h * b)); P.b('cd', x + w * (.5 + sx * .34) - w * .1, y + h * b - 4, w * .2, 8, 4); P.b('t', x + w * (.5 + sx * .34) - w * .07, y + h * b - .8, w * .12, 1.6)
        P.b('ac', x + w / 2 - w * .1, y + h / 2 - 5, w * .2, 10, 5)
    elif k == 'areas':
        q = [((.06, .2), (.3, .06), (.38, .34), (.2, .5), (.04, .44), 'fi'), ((.3, .06), (.62, .1), (.6, .36), (.38, .34), (.34, .2), 'pi'), ((.62, .1), (.94, .22), (.88, .48), (.6, .36), (.61, .2), 'fa'), ((.2, .5), (.38, .34), (.6, .36), (.54, .68), (.26, .74), 'fa'), ((.6, .36), (.88, .48), (.8, .82), (.54, .68), (.57, .5), 'fi'), ((.26, .74), (.54, .68), (.8, .82), (.6, .96), (.34, .94), 'pi')]
        for z_ in q: P.p(z_[5], 'M' + 'L'.join('%.1f %.1f' % (x + w * a, y + h * b) for a, b in z_[:5]) + 'z')
        for z_ in q: P.p('sw', 'M' + 'L'.join('%.1f %.1f' % (x + w * a, y + h * b) for a, b in z_[:5]) + 'z')
    else: raise ValueError('unknown part %r' % k)


def once(q): m = Node(q.name, q.num, q.at); m.kids = q.kids; return m


def draw(P, t, x, y, w, h):
    k = t.name; kids = t.kids
    if k in ('r', 'c'):
        gp = 0 if t.num == 0 and (any(q.name in ('side', 'rail', 'bar', 'tabbar', 'map', 'route', 'foot', 'keys', 'split', 'ink') for q in kids) or (any(q.name in ('pic', 'film') for q in kids) and any(q.name in ('pad', 'panel') for q in kids))) else 4
        free = (w if k == 'r' else h) - gp * (len(kids) - 1); known = sum(q.w or 0 for q in kids); un = [q for q in kids if not q.w]
        rest = max(0, 100 - known) if un else 0; tot = (known + rest) if un else known
        pos = x if k == 'r' else y
        for q in kids:
            sz = free * ((q.w if q.w else rest / len(un)) / tot)
            draw(P, q, pos, y, sz, h) if k == 'r' else draw(P, q, x, pos, w, sz)
            pos += sz + gp
    elif k == 'g':
        cs = t.num or 2; items = [once(q) for _ in range(kids[0].n) for q in kids] if len(kids) == 1 and kids[0].n else kids; rs = -(-len(items) // cs); gp = 4; cw = (w - gp * (cs - 1)) / cs; ch = (h - gp * (rs - 1)) / rs
        for i, q in enumerate(items): draw(P, q, x + (i % cs) * (cw + gp), y + (i // cs) * (ch + gp), cw, ch)
    elif k == 'z': [draw(P, q, x, y, w, h) for q in kids]
    elif k == 'at': a, b, c_, d = t.at; [draw(P, q, x + w * a / 100, y + h * b / 100, w * c_ / 100, h * d / 100) for q in kids]
    elif k == 'pad': m = t.num or 6; [draw(P, q, x + m, y + m, w - 2 * m, h - 2 * m) for q in kids]
    elif k in ('card', 'panel', 'sheet', 'dark'):
        if k == 'sheet': P.b('sh', x, y, w, h, 5)
        else: P.b({'card': 'cd', 'panel': 'sf', 'dark': 'in'}[k], x, y, w, h, 2.5)
        m = t.num or 4; [draw(P, q, x + m, y + m, w - 2 * m, h - 2 * m) for q in kids]
    elif kids: raise ValueError('%r holds no parts' % k)
    else: leaf(P, k, t.n, x, y, w, h, t.num)


def svg(frame, dsl, label='', scale=1.0):
    W, H, r = FRAME[frame]; P = Pen(); draw(P, parse(dsl), 0, 0, W, H)
    cid = 'w%x' % (abs(hash((frame, dsl))) % (1 << 32))
    return '<svg class="wire f-%s" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s"><clipPath id="%s"><rect width="%d" height="%d" rx="%d"/></clipPath><g clip-path="url(#%s)"><rect class="bg" width="%d" height="%d"/>%s</g><rect class="fr" x=".5" y=".5" width="%d" height="%d" rx="%d"/></svg>' % (frame, W, H, round(W * scale), round(H * scale), html.escape(label), cid, W, H, r, cid, W, H, ''.join(P.o), W - 1, H - 1, r)


CSS = '''.wire{display:block;flex:none}.wire .bg{fill:#fff}.wire .fr{fill:none;stroke:hsl(222 12% 82%)}.wire .na{fill:hsl(222 14% 94%)}.wire .sf{fill:hsl(222 14% 95%)}.wire .cd{fill:#fff;stroke:hsl(222 12% 86%);stroke-width:.8}.wire .ca{fill:#fff;stroke:hsl(222 84% 54%);stroke-width:1.2}.wire .sh{fill:#fff;stroke:hsl(222 12% 80%);stroke-width:.8}.wire .fd{fill:#fff;stroke:hsl(222 12% 78%);stroke-width:.8}
.wire .t{fill:hsl(222 10% 74%)}.wire .in{fill:hsl(222 18% 24%)}.wire .ic{fill:hsl(222 12% 82%)}.wire .li{fill:hsl(222 12% 88%)}.wire .wh{fill:#fff}.wire .ob{fill:hsl(222 50% 80%)}.wire .fi{fill:hsl(222 84% 62%)}.wire .fa{fill:hsl(222 84% 93%)}.wire .pi{fill:hsl(222 60% 86%)}.wire .ph{fill:hsl(222 50% 76%)}.wire .ac{fill:hsl(20 92% 50%)}.wire .mp{fill:hsl(222 24% 93%)}.wire .dm{fill:hsl(222 18% 14%/.45)}
.wire .rd{fill:none;stroke:#fff;stroke-width:2.4}.wire .st{fill:none;stroke:hsl(222 10% 62%);stroke-width:1}.wire .sb{fill:none;stroke:hsl(222 84% 54%);stroke-width:1.6;stroke-linejoin:round}.wire .sw{fill:none;stroke:#fff;stroke-width:1.2}.wire .rg{fill:none;stroke:hsl(222 12% 88%);stroke-width:4}.wire .rb{fill:none;stroke:hsl(222 84% 54%);stroke-width:4;stroke-linecap:round}'''
