#!/usr/bin/env python3
"""What a component decides. Each component has a few facets (its body, its head, the place of its act). The options come from the anatomies that were read.
A variant = one option for each KEY facet. Its name is made of those options.  python3 -I facets.py [component] prints the counts"""
import os, sys
from collections import Counter, defaultdict
from . import parts as P, atomic as AT, anat
PLOT = {'plot-line': 'Line', 'plot-area': 'Area', 'plot-bars': 'Bars', 'plot-hbars': 'Lying bars', 'plot-stack': 'Stacked bars', 'plot-ring': 'Ring', 'plot-spark': 'Sparkline', 'plot-heat': 'Heat grid', 'plot-units': 'Units', 'plot-dots': 'Dots', 'plot-funnel': 'Funnel', 'plot-time': 'Time bars', 'plot-flow': 'Flow', 'plot-radar': 'Radar', 'plot-gauge': 'Gauge', 'plot-candles': 'Candles', 'progress-bar': 'Progress bar', 'progress-ring': 'Progress ring'}
PIC = ('image', 'video', 'illustration', 'map'); BTN = ('button-primary', 'button', 'link', 'icon-button', 'button-group', 'more'); WBTN = ('button-primary', 'button'); HEAD = ('title', 'name'); SECOND = ('subtitle', 'caption', 'body', 'time', 'help'); PICK = ('select', 'segment', 'tab'); NOTE = ('subtitle', 'caption', 'time', 'scope', 'compare')
class F:
    def __init__(s, x):
        s.x = x; s.k = x['kind']; s.t = x['tree']; s.pl = []; s.L = P.leaves(s.t)
        try: s.pl = anat.places(s.t, s.k)[0]
        except Exception: pass
        s.A = {l['t'] for l in s.L}; s.at = {}; s.c = Counter(p[0] for p in s.pl)
        for p in s.pl: s.at.setdefault(p[0], p[1:5])
        s.strong = next((l['t'] for l in s.L if l.get('strong')), ''); r = s.t
        while r['t'] == 'box' and r.get('k'): r = r['k'][0]
        s.root = r; s.it = s.item()
    def has(s, *a): return any(t in s.A for t in a)
    def first(s, *a): return min((s.at[t] for t in a if t in s.at), key=lambda q: (round(q[1], 2), q[0]), default=None)
    def mid(s, *a): q = s.first(*a); return None if not q else (q[0] + q[2] / 2, q[1] + q[3] / 2)
    def rel(s, a, b):
        """how the first a stands to the first b: over, under, left, right, on (one lies on the other), '' when one is missing"""
        a, b = [(q,) if isinstance(q, str) else q for q in (a, b)]; pa = s.path(a); pb = s.path(b)
        if not pa or not pb: return ''
        i = 0
        while i < min(len(pa), len(pb)) and pa[i][1] == pb[i][1]: i += 1
        if i >= min(len(pa), len(pb)): return ''
        t = pa[i][0]; first = pa[i][1] < pb[i][1]
        return 'on' if t == 'z' else ('over' if first else 'under') if t == 'c' else ('left' if first else 'right')
    def path(s, T):
        """way from the root to the first leaf of one of these kinds: (kind of the parent, number of the child)"""
        def w(n, p):
            if 'k' not in n: return p if n['t'] in T else None
            for i, k in enumerate(n['k']):
                q = w(k, p + [(n['t'][0] if n['t'] != 'box' else 'c', i)])
                if q: return q
        return w(s.t, [])
    def over(s, a, b): return s.rel(a, b) == 'over'
    def left(s, a, b): return s.rel(a, b) == 'left'
    def lies(s, *a):  # a lies on a picture or a plot: the place, or ''
        o = []
        def w(n, on):
            if 'k' in n:
                for i, k in enumerate(n['k']): w(k, k.get('at', 'mm') if n['t'] == 'z' and i else on)
            elif n['t'] in a and on: o.append(on)
        w(s.t, ''); return o[0] if o else ''
    def item(s):  # the part that repeats
        b = []
        def w(n, d):
            if 'k' in n:
                if n.get('n', 1) > 1: b.append((len(P.leaves(n)) * 0 + n['n'], -d, n))
                sib = defaultdict(list)
                for k in n['k']:
                    if 'k' in k: sib[P.sig(k, False) if len(P.leaves(k)) < 12 else id(k)].append(k)
                for v in sib.values():
                    if len(v) > 1: b.append((len(v), -d, v[0]))
                for k in n['k']: w(k, d + 1)
        w(s.t, 0); return max(b, key=lambda q: (len(P.leaves(q[2])) > 1, q[0] * min(4, len(P.leaves(q[2]))), q[1]))[2] if b else s.root
    def fields(s): return sum(s.c[t] for t in ('input', 'textarea', 'select', 'switch', 'slider', 'segment', 'checkbox', 'radio', 'hint'))
TL = {'tl': 'top left', 'tr': 'top right', 'tm': 'top', 'bl': 'bottom left', 'br': 'bottom right', 'bm': 'bottom', 'mm': 'middle', 'ml': 'left', 'mr': 'right'}
def pick(*p):
    for c, v in p:
        if c: return v() if callable(v) else v
    return ''
def names_of(n): return {l['t'] for l in P.leaves(n)}
def lead(n):  # what an item starts with
    L = [l['t'] for l in P.leaves(n) if l['t'] not in ('chevron', 'grip', 'more', 'spacer', 'divider')]; t = L[0] if L else ''
    return pick((t in ('avatar', 'avatar-group'), 'Avatar'), (t in PIC, 'Image'), (t in ('icon', 'logo', 'flag'), 'Icon'), (t in ('checkbox', 'radio', 'switch'), 'Checkbox'), (t == 'dot', 'Dot'), (t in ('time',), 'Time'), (t in ('count', 'badge'), 'Number'), (t == 'plot-spark', 'Plot'), (1, 'Words'))
def lines(n):  # how many text lines an item has
    n = n['k'][0] if n['t'] == 'box' else n
    best = 1
    def w(m):
        nonlocal best
        if 'k' in m:
            if m['t'] == 'c': best = max(best, sum(1 for k in m['k'] if names_of(k) & {'name', 'title', 'label', 'subtitle', 'caption', 'body', 'time', 'value', 'tag', 'tags', 'price'}))
            for k in m['k']: w(k)
    w(n); return 'one line' if best == 1 else 'two lines' if best == 2 else 'three lines or more'
def end(n):  # what an item ends with
    n = n['k'][0] if n['t'] == 'box' else n; L = [l['t'] for l in P.leaves(n) if l['t'] not in ('spacer', 'divider')]
    if len(L) < 2 or n['t'] not in ('r', 'z', 'c'): return ''
    r = n if n['t'] == 'r' else next((k for k in n.get('k', []) if k['t'] == 'r'), None)
    if not r: return ''
    i = next((j for j, k in enumerate(r['k']) if k['t'] == 'spacer'), None); R = set()
    for k in (r['k'][i + 1:] if i is not None else [q for q in r['k'] if any(l.get('right') for l in P.leaves(q))]): R |= names_of(k)
    return pick((R & {'button-primary', 'button', 'link'}, 'button at the end'), (R & {'switch', 'checkbox', 'radio'}, 'switch at the end'), (R & {'value', 'price', 'delta', 'total'}, 'value at the end'), (R & {'tag', 'tags'}, 'tag at the end'), (R & {'time', 'caption'}, 'time at the end'), (R & {'badge', 'count', 'label', 'key'}, 'count at the end'), (R & {'icon-button', 'more', 'chevron', 'icon', 'button-group'}, 'sign at the end'))
def plots(f):
    L = [t for t in PLOT if t in f.A and not (t.startswith('progress') and len(f.A & set(PLOT)) > 1)]
    if 'plot-spark' in L and len(L) > 1: L.remove('plot-spark')
    return pick((not L, lambda: 'Picture' if f.has('illustration', 'image') else 'Axis alone' if f.has('axis-x', 'axis-y') else 'Words alone'), (len(L) == 1, lambda: PLOT[L[0]]), (set(L) == {'plot-line', 'plot-area'}, 'Area'), (len(L) == 2 and 'plot-line' in L, lambda: PLOT[[t for t in L if t != 'plot-line'][0]] + ' with a line'), (1, 'Several plots'))
def btns(f, over1='two buttons'):
    p, b = f.c['button-primary'], f.c['button']; n = p + b
    return pick((n == 0 and f.has('link'), 'link'), (n == 0, ''), (n == 1, 'one button'), (n == 2, over1), (1, 'three buttons or more'))
ALLP = tuple(PLOT); TEXT = ('title', 'name', 'body', 'label', 'value', 'subtitle')
def picplace(f, txt=TEXT, pics=PIC):
    if not f.has(*pics): return ''
    if f.lies(*txt): return 'Words on the image'
    return pick((f.over(pics, txt), 'Image on top'), (f.over(txt, pics), 'Image under the words'), (f.left(pics, txt), 'Image at the left'), (f.left(txt, pics), 'Image at the right'), (1, 'Image on top'))
def signplace(f, sg, txt=TEXT, w='Icon'):
    if not f.has(*sg): return ''
    return pick((f.over(sg, txt), w + ' on top'), (f.left(sg, txt), w + ' at the left'), (f.left(txt, sg), w + ' at the right'), (1, w))
def many(f, t): return f.c[t]
def toolbarside(f, t=BTN):
    q = f.mid(*t); return pick((not q, ''), (q and q[0] > .66, 'right'), (q and q[0] < .34, 'left'), (1, 'middle'))
def has(*a): return lambda f: f.has(*a)
def yes(w, *a): return lambda f: w if f.has(*a) else ''
# component: list of (facet name, function, key or not)
S = {}
S['stat'] = [('Order', lambda f: pick((f.has('value') and f.has('label', 'title', 'caption', 'name') and f.over(('label', 'title', 'name', 'caption'), 'value'), 'Value under its label'), (f.has('label', 'title', 'caption', 'name') and f.over('value', ('label', 'title', 'caption', 'name')), 'Value over its label'), (f.has('label', 'title', 'caption', 'name'), 'Value beside its label'), (1, 'Value alone')), 1),
  ('Change', lambda f: pick((not f.has('delta', 'compare'), ''), (f.over('value', ('delta', 'compare')), 'change under it'), (f.over(('delta', 'compare'), 'value'), 'change over it'), (1, 'change beside it')), 1),
  ('Plot', lambda f: pick((f.has(*[t for t in PLOT if t[:4] == 'plot']), 'with a plot'), (f.has('progress-bar', 'progress-ring'), 'with its progress')), 1), ('Icon', lambda f: signplace(f, ('icon', 'logo'), ('value',), 'icon').replace('icon on top', 'icon over the value'), 0), ('Box', lambda f: 'in a box' if f.t['t'] == 'box' else '', 0)]
S['chart'] = [('Plot', plots, 1),
  ('Head', lambda f: pick((f.over('value', ALLP) and f.has(*HEAD, 'label'), 'its figure on top'), (f.over('value', ALLP), 'its figure on top'), (f.over(HEAD + ('label',), ALLP), 'title on top'), (f.lies('value', 'title', 'label'), 'its figure in the middle'), (f.over(ALLP, HEAD), 'title under it'), (1, 'no title')), 1),
  ('Legend', lambda f: pick((not f.has('legend'), ''), (f.over('legend', ALLP), 'legend on top'), (f.over(ALLP, 'legend'), 'legend under it'), (1, 'legend at the side')), 1),
  ('Axes', lambda f: pick((f.has('axis-x') and f.has('axis-y', 'axis-right'), 'both axes'), (f.has('axis-x'), 'bottom axis only'), (f.has('axis-y', 'axis-right'), 'side axis only'), (1, 'no axis')), 0), ('Control', lambda f: pick((f.has('segment', 'tab'), 'period as joined choices'), (f.has('select'), 'choice in a list'), (f.has('icon-button', 'more'), 'menu sign')), 0), ('Callout', yes('value printed on the plot', 'callout'), 0)]
def trow(f):
    n = f.it; N = names_of(n); first = [l['t'] for l in P.leaves(n)][:3]
    return pick((first and first[0] in ('checkbox', 'radio'), 'Lines to select'), (N & {'plot-hbars', 'progress-bar', 'plot-bars', 'plot-spark', 'plot-area', 'plot-line', 'plot-stack'}, 'Plot in the lines'), (first and first[0] in ('avatar', 'image', 'avatar-group'), 'Faces or images first'), (first and first[0] in ('icon', 'logo', 'flag', 'dot'), 'Sign first'), (first and first[0] == 'chevron', 'Lines that open'), (len(N & {'input', 'select', 'switch'}) > 0, 'Cells to fill'), (1, 'Plain lines'))
S['table'] = [('Line', trow, 1), ('Column heads', lambda f: 'column heads' if f.has('column-head') else 'no column heads', 1), ('Head', lambda f: pick((f.has('tab', 'segment', 'search', 'select', 'filter') and f.over(('tab', 'segment', 'search', 'select'), ('name', 'label', 'value')), 'tools on top'), (f.over('title', ('name', 'value', 'label')), 'title on top')), 1),
  ('State', yes('a tag in each line', 'tag', 'tags'), 0), ('Act', lambda f: pick((names_of(f.it) & set(WBTN + ('link',)), 'button in the line'), (names_of(f.it) & {'more', 'icon-button'}, 'menu sign in the line'), (names_of(f.it) & {'chevron'}, 'arrow in the line')), 0), ('Foot', lambda f: pick((f.has('pager'), 'page numbers'), (f.has('total'), 'totals')), 0)]
def wordsfirst(n): return 'Words, then an image' if names_of(n) & set(PIC) else 'Words only'
S['list'] = [('Item', lambda f: pick((names_of(f.it) & set(ALLP), 'Plot in each item'), (f.it['t'] == 'box' or any(k['t'] == 'box' for k in f.it.get('k', [])), 'Items in boxes'), (1, lambda: {'Words': wordsfirst(f.it)}.get(lead(f.it), lead(f.it) + ' first'))), 1), ('Lines', lambda f: lines(f.it), 1), ('End', lambda f: end(f.it), 1),
  ('Head', lambda f: pick((f.has('title') and f.has(*BTN), 'title and its act'), (f.has('title'), 'title'), (f.has('eyebrow'), 'small label'), (1, 'no title')), 0)]
S['list-item'] = [('Start', lambda f: {'Words': wordsfirst(f.root)}.get(lead(f.root), lead(f.root) + ' first'), 1), ('Lines', lambda f: lines(f.root), 1), ('End', lambda f: end(f.root), 1)]
S['description-list'] = [('Place of the value', lambda f: pick((not f.has('label', 'icon'), 'Value alone'), (f.over('label', 'value') and not f.left('label', 'value'), 'Value under its label'), (f.over('value', 'label') and not f.left('value', 'label'), 'Value over its label'), (not f.has('label') and f.has('icon'), 'Icon in place of the label'), (1, 'Value beside its label')), 1), ('Signs', lambda f: 'with signs' if f.has('icon', 'avatar', 'flag', 'logo') and f.has('label') else '', 1), ('Head', lambda f: 'title on top' if f.has('title') else '', 1), ('Act', lambda f: 'with an act' if f.has(*BTN) else '', 0)]
S['progress'] = [('Form', lambda f: 'Ring' if f.has('progress-ring', 'plot-gauge', 'plot-ring') else 'Bar' if f.has('progress-bar', 'plot-bars', 'plot-hbars', 'slider') else 'Words only', 1), ('Words', lambda f: pick((f.lies('value', 'label'), 'value in it'), (f.over(('label', 'value', 'title'), ('progress-bar', 'progress-ring')), 'words over it'), (f.over(('progress-bar', 'progress-ring'), ('label', 'value', 'title')), 'words under it'), (f.has('label', 'value', 'title'), 'words beside it'), (1, 'no words')), 1), ('Limit', lambda f: 'what is left' if f.has('caption', 'compare', 'total', 'subtitle') else '', 0)]
S['event'] = [('Time', lambda f: pick((not f.has('time'), 'No time'), (f.left('time', ('name', 'title', 'body', 'label')), 'Time at the left'), (f.over('time', ('name', 'title', 'body', 'label')), 'Time over the name'), (f.over(('name', 'title', 'body', 'label'), 'time'), 'Time under the name'), (1, 'Time at the right')), 1), ('Start', lambda f: pick((f.has('avatar', 'avatar-group'), 'with people'), (f.has('icon', 'logo'), 'with an icon'), (f.has('dot'), 'with a dot'), (f.has(*PIC), 'with an image')), 1)]
S['stepper'] = [('Direction', lambda f: 'Steps in a column' if f.root['t'] == 'c' and not any(k['t'] == 'r' and k.get('n', 1) == 1 and len(P.leaves(k)) > 4 for k in f.root['k']) and sum(1 for k in f.root['k'] if k['t'] != 'divider') > 2 else 'Steps in a line', 1), ('Sign', lambda f: pick((f.has('count', 'badge'), 'numbers'), (f.has('icon', 'checkbox'), 'icons'), (f.has('progress-bar'), 'bars'), (f.has('dot', 'pager'), 'dots'), (1, 'words')), 1), ('Words', lambda f: pick((f.has('caption', 'subtitle', 'help', 'body'), 'two lines of words'), (f.has('label', 'title', 'name'), 'one line of words'), (1, 'no words')), 1)]
S['legend-block'] = [('Direction', lambda f: 'In a line' if f.root['t'] == 'r' else 'In a column', 1), ('Value', yes('with its value', 'value', 'count', 'caption'), 1)]
def cardform(f):
    return pick((f.has(*[t for t in PLOT if t[:4] == 'plot']), 'Plot in the card'), (f.has(*PIC), lambda: picplace(f)), (f.fields() >= 1, 'Control in the card'), (f.strong in ('value', 'price', 'count') , 'Figure first'), (f.c['label'] >= 2 and f.c['value'] >= 2, 'Facts'), (f.has('avatar', 'avatar-group') and lead(f.root) == 'Avatar', 'Avatar first'), (f.has('icon', 'logo', 'flag') and lead(f.root) == 'Icon', lambda: signplace(f, ('icon', 'logo', 'flag'))), (1, 'Words only'))
S['card'] = [('Body', cardform, 1), ('Foot', lambda f: pick((f.c['button-primary'] + f.c['button'] == 1, 'one button'), (f.c['button-primary'] + f.c['button'] > 1, 'two buttons or more'), (f.has('link'), 'link'), (f.has('icon-button', 'more', 'button-group'), 'sign to act')), 1), ('Extra', lambda f: pick((f.has('price'), 'price'), (f.has('tag', 'tags'), 'tags'), (f.has('progress-bar', 'progress-ring'), 'progress'), (f.has('time', 'caption'), 'small note')), 1), ('Text', lambda f: pick((f.has('body'), 'running text'), (f.has('subtitle', 'caption'), 'second line'), (1, 'name only')), 0)]
S['user'] = [('Form', lambda f: pick((f.over('avatar', ('name', 'title', 'label')), 'Name under the avatar'), (f.has('avatar', 'avatar-group'), 'Name beside the avatar'), (1, 'Name only')), 1), ('Lines', lambda f: lines(f.root), 1), ('End', lambda f: end(f.root), 1)]
S['media'] = [('Form', lambda f: pick((f.c['image'] + f.c['video'] + f.c['illustration'] > 1 and f.root['t'] != 'z', 'Large image with small ones'), (f.has('video') or f.has('play'), 'Video'), (f.has('map'), 'Map picture'), (f.has('illustration'), 'Illustration'), (1, 'Image')), 1), ('On it', lambda f: pick((f.lies('title', 'body', 'name', 'eyebrow', 'subtitle', 'label', 'caption'), lambda: 'words ' + TL[f.lies('title', 'body', 'name', 'eyebrow', 'subtitle', 'label', 'caption')]), (f.lies('tag', 'tags', 'badge'), lambda: 'tag ' + TL[f.lies('tag', 'tags', 'badge')]), (f.lies(*BTN, 'play', 'icon'), lambda: 'sign ' + TL[f.lies(*BTN, 'play', 'icon')]), (f.over(PIC, TEXT + ('caption',)), 'words under it'), (f.over(TEXT + ('caption',), PIC), 'words over it'), (1, 'nothing on it')), 1)]
S['player'] = [('Form', lambda f: pick((f.has('image', 'video', 'illustration') and f.left(('image', 'video', 'illustration'), ('play', 'name', 'title')), 'Cover at the left'), (f.has('image', 'video', 'illustration'), 'Cover on top'), (1, 'No cover')), 1), ('Time', lambda f: 'time line' if f.has('progress-bar', 'slider', 'plot-bars', 'plot-spark', 'plot-time') else '', 1)]
S['review'] = [('First', lambda f: pick((f.has('stars') and f.over('stars', ('body', 'avatar', 'name')), 'Score first'), (f.over(('avatar', 'name'), 'body'), 'Person first'), (f.over('body', ('avatar', 'name')), 'Words first'), (1, 'In one line')), 1), ('Score', yes('with stars', 'stars'), 1)]
S['quote'] = [('First', lambda f: pick((f.over('body', ('avatar', 'name', 'logo')), 'Words first'), (f.over(('avatar', 'name', 'logo', 'icon', 'image'), 'body'), 'Person or logo first'), (f.has('avatar', 'name', 'image'), 'Person beside the words'), (1, 'Words only')), 1), ('Sign', lambda f: pick((f.has('image'), 'image'), (f.has('avatar'), 'avatar'), (f.has('logo'), 'logo')), 1)]
S['message'] = [('Person', lambda f: pick((f.has('avatar', 'avatar-group', 'logo', 'icon') and f.left(('avatar', 'logo', 'icon'), ('body', 'name', 'title')), 'Avatar at the left'), (f.has('avatar'), 'With an avatar'), (f.has('name'), 'Name and words'), (1, 'Words only')), 1), ('Ground', lambda f: 'in a bubble' if any('k' in n and n['t'] == 'box' for n in flat(f.t)) else 'on the page', 1), ('Act', lambda f: 'with acts' if f.has(*BTN) else '', 1), ('Time', yes('with its time', 'time', 'caption'), 0)]
def flat(n): return [n] + [q for k in n.get('k', []) for q in flat(k)]
S['alert'] = [('Lines', lambda f: pick((f.over(('title', 'name', 'label'), ('body', 'subtitle', 'caption')) or lines(f.root) != 'one line', 'Title and text'), (1, 'One line')), 1), ('Sign', lambda f: pick((f.has('icon', 'logo', 'dot'), 'icon'), (f.has('image', 'avatar', 'illustration'), 'image'), (f.has('tag', 'badge'), 'tag')), 1), ('Act', lambda f: pick((f.has(*WBTN), 'button'), (f.has('link'), 'link'), (f.has('close', 'icon-button'), 'only a close sign')), 1)]
S['empty-state'] = [('On top', lambda f: pick((f.has('illustration', 'image'), 'Illustration on top'), (f.has('icon', 'logo'), 'Icon on top'), (1, 'Words only')), 1), ('Act', lambda f: btns(f) or 'no act', 1), ('Text', yes('text under the title', 'body', 'subtitle', 'caption'), 0)]
CTRL = (('textarea', 'Text area'), ('slider', 'Slider'), ('switch', 'Switch'), ('checkbox', 'Checkbox'), ('radio', 'Radio'), ('segment', 'Joined choices'), ('select', 'Select'), ('input', 'Input'))
S['field'] = [('Control', lambda f: next((w for t, w in CTRL if t in f.A), 'Input'), 1), ('Label', lambda f: pick((not f.has('label', 'title', 'name'), 'no label'), (f.over(('label', 'title', 'name'), ('input', 'textarea', 'select', 'slider', 'segment', 'value', 'hint')), 'label over it'), (f.left(('label', 'title', 'name'), ('input', 'textarea', 'select', 'slider', 'segment', 'switch', 'value', 'hint')), 'label at the left'), (f.left(('switch', 'checkbox', 'radio'), ('label', 'title', 'name')), 'label at the right'), (1, 'label in it')), 1), ('Help', lambda f: pick((f.has('error'), 'error text'), (f.has('help', 'caption', 'subtitle', 'body'), 'help text')), 1)]
S['choice'] = [('Control', lambda f: pick((f.has('radio'), 'Radio'), (f.has('checkbox'), 'Checkbox'), (f.has('switch'), 'Switch'), (f.has(*PIC), 'Image to pick'), (f.has('icon', 'logo', 'flag'), 'Icon to pick'), (f.has('dot'), 'Colour to pick'), (1, 'Word to pick')), 1), ('Text', lambda f: pick((f.has('body', 'subtitle', 'caption', 'help'), 'with what it means'), (f.has('label', 'title', 'name'), 'one line'), (1, 'no words')), 1), ('Box', lambda f: 'in a box' if any(n['t'] == 'box' for n in flat(f.t)) else '', 0)]
S['search-field'] = [('Form', lambda f: 'Icon and words' if f.has('icon', 'search') else 'Words only', 1), ('End', lambda f: pick((f.has('key'), 'shortcut at the end'), (f.has('close'), 'clear sign at the end'), (f.has(*WBTN), 'button at the end'), (f.has('icon-button', 'button-group'), 'sign at the end'), (f.has('select', 'chevron', 'segment'), 'choice at the end')), 1)]
S['filter-bar'] = [('First', lambda f: pick((f.has('search', 'hint', 'input'), 'Search first'), (f.has('tag', 'tags'), 'Tags'), (f.has('checkbox', 'radio', 'slider'), 'Checkboxes'), (f.has('tab', 'segment'), 'Tabs'), (f.has('select') or f.has('chevron'), 'Lists to pick from'), (1, 'Buttons')), 1), ('Direction', lambda f: 'in a column' if f.root['t'] == 'c' and len(f.root['k']) > 2 else 'in a line', 1), ('Right end', lambda f: pick((f.has('count', 'total', 'caption'), 'how many are found'), (f.has('button-primary'), 'main button'), (f.has('icon-button', 'button-group'), 'view signs')), 1)]
S['tabs'] = [('Form', lambda f: pick((f.has('segment'), 'Joined choices'), (f.root['t'] == 'c', 'Tabs in a column'), (f.has('icon', 'logo') and f.has('tab', 'label'), 'Icons and words'), (f.has('count', 'badge'), 'Words and counts'), (1, 'Words')), 1), ('Right end', lambda f: 'tools at the right' if f.has(*BTN, 'select', 'search') else '', 1)]
S['button-row'] = [('Order', lambda f: pick((f.has('button-primary') and f.has('button', 'link') and f.left('button-primary', ('button', 'link')), 'Main button first'), (f.has('button-primary') and f.has('button', 'link') and f.over('button-primary', ('button', 'link')), 'Main button on top'), (f.has('button-primary') and f.has('button', 'link'), 'Main button last'), (f.has('button-primary') and f.has('icon-button', 'button-group'), 'Main button and signs'), (f.has('button-primary') and len(f.A - {'spacer', 'icon', 'chevron'}) == 1, 'Main button alone'), (f.has('button') and f.c['button'] == 1 and not f.has('icon-button'), 'One plain button'), (f.has('button'), 'Equal buttons'), (f.has('icon-button', 'button-group'), 'Signs only'), (f.has('avatar', 'logo'), 'Account button'), (f.has('icon', 'chevron'), 'Icon and word'), (1, 'Word')), 1)]
S['upload'] = [('Form', lambda f: pick((f.has('progress-bar', 'progress-ring'), 'File on its way'), (f.has(*PIC), 'Files that are in'), (1, 'Place to drop a file')), 1), ('Act', lambda f: btns(f), 1)]
S['section-header'] = [('Words', lambda f: pick((f.has('eyebrow') or f.over(('caption', 'tag'), 'title'), 'Small label, then title'), (f.over('title', ('subtitle', 'body', 'caption')), 'Title and second line'), (f.has('subtitle', 'body', 'count', 'scope', 'caption'), 'Title and note in one line'), (1, 'Title')), 1), ('Right end', lambda f: pick((f.has('segment', 'tab', 'select', 'search'), 'choice at the right'), (f.has('link'), 'link at the right'), (f.has(*WBTN), 'button at the right'), (f.has('icon-button', 'more', 'button-group'), 'sign at the right')), 1)]
S['breadcrumb'] = [('Form', lambda f: pick((f.c['crumb'] + f.c['label'] + f.c['link'] + f.c['title'] + f.c['name'] <= 1, 'One step back'), (1, 'Whole path')), 1), ('Sign', lambda f: 'with icons' if f.has('icon', 'icon-button', 'logo') else '', 1)]
S['logo-row'] = [('Words', lambda f: pick((f.over(('eyebrow', 'title', 'caption', 'label', 'body', 'subtitle'), 'logo'), 'Line over the logos'), (f.left(('eyebrow', 'title', 'caption', 'label', 'body'), 'logo'), 'Line beside the logos'), (1, 'Logos alone')), 1)]
S['tooltip'] = [('Form', lambda f: pick((f.has('value'), 'Values'), (f.has('title', 'body'), 'Words of more than one line'), (1, 'One word')), 1)]
def left_of(f):
    L = [l['t'] for l in f.L if l['t'] not in ('spacer', 'divider')][:3]; return pick((not L, ''), (L[0] in ('logo',) or 'logo' in L[:2], 'Logo'), (L[0] == 'crumb' or 'crumb' in L, 'Path'), (L[0] in ('icon-button', 'button', 'link'), 'Back or menu sign'), (L[0] in ('avatar',), 'Person'), (L[0] in ('search', 'hint', 'input') or set(L[:2]) & {'search', 'hint', 'input'}, 'Search'), (L[0] in ('time', 'value', 'caption'), 'State of the phone'), (1, 'Title'))
S['top-bar'] = [('Left', lambda f: left_of(f) + ' at the left' if left_of(f) else '', 1), ('Middle', lambda f: pick((f.has('tab', 'segment'), 'tabs'), (f.c['label'] + f.c['link'] >= 3, 'menu'), (f.has('search', 'hint', 'input') and left_of(f) != 'Search', 'search')), 1), ('Right', lambda f: pick((f.has('button-primary', 'button') and f.has('avatar'), 'button and avatar at the right'), (f.has('button-primary', 'button'), 'button at the right'), (f.has('avatar', 'avatar-group'), 'avatar at the right'), (f.has('icon-button', 'button-group', 'more'), 'signs at the right')), 1)]
S['side-nav'] = [('Lines', lambda f: pick((not f.has('label', 'name', 'title', 'link', 'tab', 'value'), 'Icons only'), (f.has('icon', 'icon-button', 'avatar', 'image', 'dot', 'chevron'), 'Icons and words'), (1, 'Words only')), 1), ('Order', lambda f: pick((f.has('eyebrow') or groups(f) > 1, 'in named groups'), (f.has('divider') or sum(1 for k in f.root.get('k', []) if k['t'] == 'spacer'), 'in two blocks'), (1, 'one list')), 1), ('Foot', lambda f: foot(f), 1), ('Head', lambda f: pick((f.has('search', 'hint', 'input'), 'search at the top'), (lead(f.root) == 'Avatar', 'person at the top'), (f.has('logo') and f.has('chevron'), 'workspace to switch at the top'), (f.has('logo'), 'logo at the top')), 0), ('Counts', yes('counts in the lines', 'badge', 'count'), 0)]
def groups(f): return sum(1 for k in f.root.get('k', []) if k['t'] in ('label', 'eyebrow', 'title'))
def foot(f):
    K = [k for k in f.root.get('k', []) if k['t'] != 'divider']
    if not K or f.root['t'] != 'c': return ''
    N = names_of(K[-1]) | (names_of(K[-1]) if K[-1]['t'] != 'box' else set()); tail = names_of(K[-1]) | (names_of(K[-2]) if len(K) > 1 else set())
    return pick((N & {'avatar'}, 'person at the foot'), ((K[-1]['t'] == 'box' or (len(K) > 1 and K[-2]['t'] == 'box')) and tail & {'body', 'button', 'button-primary', 'progress-bar', 'title', 'caption'}, 'card at the foot'), (any(k['t'] == 'spacer' for k in K), 'settings at the foot'))
S['bottom-nav'] = [('Places', lambda f: pick((f.has('label', 'tab') and f.c['label'] + f.c['tab'] == 1, 'Only the chosen place has its word'), (f.has('label', 'tab'), 'Icons and words'), (1, 'Icons only')), 1), ('Main act', lambda f: pick((f.has('button-primary', 'button'), 'main button in the bar')), 1)]
S['toolbar'] = [('Tools', lambda f: pick((f.has('tab', 'segment'), 'Views or modes'), (f.has('crumb'), 'Path and tools'), (f.has('title', 'name') and f.has(*BTN), 'Name and tools'), (f.has('button-primary'), 'Main button and tools'), (f.has('icon-button', 'button-group') and not f.has('label', 'button', 'select', 'value'), 'Signs only'), (f.has('select', 'value', 'slider', 'input'), 'Values to set'), (f.has('button', 'icon-button'), 'Buttons with words'), (f.has('label') and f.has('icon'), 'Icons and words'), (1, 'Words')), 1), ('Direction', lambda f: 'in a column' if f.root['t'] == 'c' and len(f.root['k']) > 2 else 'in a line', 1)]
S['page-header'] = [('Words', lambda f: pick((f.has('crumb') or f.over(('link', 'caption', 'eyebrow', 'label', 'time'), HEAD), 'Path or label, then title'), (f.over(HEAD, SECOND), 'Title and second line'), (f.has(*SECOND, 'scope', 'count', 'tag'), 'Title and note in one line'), (1, 'Title')), 1), ('Right end', lambda f: pick((f.has('button-primary') and f.has('button', 'icon-button', 'button-group'), 'main button and more at the right'), (f.has('button-primary', 'button'), 'button at the right'), (f.has('segment', 'select', 'search'), 'choice at the right'), (f.has('icon-button', 'button-group', 'more'), 'signs at the right')), 1), ('Sign', lambda f: pick((f.has('avatar', 'avatar-group'), 'with an avatar'), (f.has('image', 'logo', 'icon'), 'with an icon'), (f.has('tab'), 'tabs under it')), 0)]
S['site-footer'] = [('Form', lambda f: pick((f.c['link'] + f.c['label'] >= 8, 'Columns of links'), (f.has('input', 'hint'), 'Field for an email'), (1, 'One line')), 1), ('Signs', lambda f: pick((f.has('logo') and f.has('icon', 'icon-button'), 'logo and signs'), (f.has('logo'), 'logo'), (f.has('icon', 'icon-button'), 'signs')), 1)]
S['map'] = [('On it', lambda f: pick((f.lies(*BTN, 'search', 'segment') and f.lies('title', 'label', 'name', 'value', 'caption'), 'Cards and controls on the map'), (f.lies('title', 'label', 'name', 'value', 'caption', 'avatar', 'image', 'tag', 'callout'), 'Cards or marks on the map'), (f.lies(*BTN, 'search', 'segment', 'icon'), 'Controls on the map'), (1, 'Map alone')), 1), ('Beside it', lambda f: pick((f.over(('title', 'name', 'label'), ('map',)) and not f.lies('title', 'name', 'label'), 'title on top'), (f.over(('map',), ('title', 'name', 'label', 'legend')), 'words under it')), 1)]
S['calendar'] = [('Grid', lambda f: pick((f.has('plot-time') or f.has('plot-heat'), 'Bars or heat over days'), (f.has('day-cell'), 'Month of days'), (f.has('time') or f.c['column-head'] > 2, 'Days with hours'), (1, 'Row of days')), 1), ('Extra', lambda f: pick((f.has('segment', 'tab', 'select'), 'choice of the view'), (f.has('button', 'button-primary'), 'buttons'), (f.has('icon-button', 'chevron', 'button-group'), 'arrows to move')), 1)]
S['diagram'] = [('Form', lambda f: pick((f.has('plot-flow'), 'Boxes joined by lines'), (f.has(*PIC), 'Drawing with words'), (f.root['t'] == 'r', 'From left to right'), (1, 'From top to bottom')), 1), ('Signs', lambda f: 'with icons' if f.has('icon', 'logo', 'avatar') else '', 1)]
S['canvas'] = [('Content', lambda f: pick((f.has(*PIC) and len(f.A - {'spacer'} - set(PIC)) == 0, 'One large image'), (f.has(*PIC), 'Image with words or tools'), (f.has('body', 'title'), 'Page to write'), (1, 'Boxes on a ground')), 1), ('Tools', lambda f: 'tools on it' if f.lies(*BTN, 'value', 'segment') else '', 1)]
S['profile'] = [('Form', lambda f: pick((f.lies('avatar') or f.lies('name', 'title'), 'Person on a cover image'), (f.over(('avatar', 'image', 'illustration'), ('name', 'title')), 'Name under the avatar'), (f.has('avatar', 'image', 'illustration', 'logo'), 'Name beside the avatar'), (1, 'Words only')), 1), ('Facts', lambda f: pick((f.c['value'] >= 2, 'counts'), (f.has('body'), 'text about the person'), (f.has('tag', 'tags'), 'tags')), 1), ('Act', lambda f: btns(f, 'two buttons') or ('signs to act' if f.has('icon-button', 'button-group', 'more') else ''), 1)]
S['record-header'] = [('Form', lambda f: pick((f.has(*PIC), lambda: picplace(f)), (f.has('avatar'), 'Avatar at the left'), (f.has('icon', 'logo', 'flag'), 'Icon at the left'), (1, 'Words only')), 1), ('Facts', lambda f: pick((f.c['value'] >= 2, 'facts under the name'), (f.has('tag', 'tags'), 'tags'), (f.has('price', 'value'), 'price or value')), 1), ('Act', lambda f: btns(f) or ('signs to act' if f.has('icon-button', 'button-group', 'more') else ''), 1)]
S['pricing-card'] = [('Count', lambda f: 'Plans side by side' if f.c['price'] > 1 and f.t['t'] in ('g3', 'g2', 'g4', 'r', 'g5') else 'One plan', 1), ('Button', lambda f: pick((not f.has(*WBTN), 'no button'), (f.over(WBTN, ('checkbox', 'icon', 'label', 'tags')), 'button over what it holds'), (1, 'button under what it holds')), 1), ('Contents', lambda f: pick((f.has('icon', 'checkbox'), 'signs in the list'), (f.has('label', 'body'), 'words only')), 0), ('Mark', yes('one plan marked', 'tag', 'badge'), 0)]
S['post'] = [('Order', lambda f: pick((f.over(PIC, ('body', 'title', 'caption')), 'Image, then words'), (f.has(*PIC), 'Words, then image'), (1, 'Words only')), 1), ('Person', lambda f: 'person on top' if f.over(('avatar', 'name'), ('body', 'title', 'image', 'video')) else '', 1), ('Answers', lambda f: 'ways to answer' if f.has('icon-button', 'icon', 'button-group', 'count', 'button', 'link') else '', 1)]
S['text-block'] = [('Form', lambda f: pick((f.c['title'] + f.c['name'] > 1, 'Several titles with text'), (f.has('title', 'name'), 'One title with text'), (1, 'Text alone')), 1), ('Extra', lambda f: pick((f.has(*PIC), 'image'), (f.has('icon', 'checkbox', 'dot', 'count'), 'points'), (f.has('link', 'button', 'button-primary'), 'button or link'), (f.has('eyebrow', 'caption', 'time', 'avatar'), 'small line on top')), 1)]
S['code-block'] = [('Head', lambda f: pick((f.has('tab', 'segment', 'select'), 'Tabs on top'), (f.has('title', 'name', 'label', 'caption'), 'Name on top'), (f.has('dot'), 'Window dots on top'), (1, 'Code alone')), 1), ('Act', lambda f: 'sign to copy' if f.has('icon-button', 'button', 'icon') else '', 1)]
def cols(f):
    X = [round(p[1], 1) for p in f.pl if p[0] in ('input', 'select', 'textarea')]; return len(set(X)) > 1
S['form'] = [('Fields', lambda f: pick((f.fields() <= 1, 'One field'), (cols(f), 'Fields in two columns'), (f.has('slider', 'switch', 'segment') and not f.has('button-primary'), 'Settings that act at once'), (1, 'Fields in one column')), 1), ('Label', lambda f: pick((not f.has('label'), ''), (f.over('label', ('input', 'select', 'textarea', 'slider', 'segment')), 'labels over them'), (1, 'labels at the left')), 1), ('Groups', lambda f: 'in named groups' if f.c['title'] + f.c['eyebrow'] > 1 or f.c['divider'] > 1 else '', 1), ('Button', lambda f: pick((not f.has(*WBTN), 'no button'), (f.mid(*WBTN)[0] > .6, 'button at the right'), (f.first(*WBTN)[2] > .7, 'button over the full width'), (1, 'button at the left')) if f.pl else '', 0)]
S['composer'] = [('Form', lambda f: 'Tools under the words' if f.root['t'] == 'c' or any(n['t'] == 'c' for n in flat(f.t)) else 'One line', 1), ('Tools', lambda f: pick((f.has('select', 'segment') or (f.has('label') and f.has('chevron')), 'choice of the model or mode'), (f.has(*WBTN), 'button with a word'), (f.c['icon-button'] + f.c['button-group'] > 1, 'several signs'), (f.has('icon-button', 'icon'), 'one sign')), 1), ('Around', lambda f: pick((f.has('tag', 'tags') , 'things attached'), (f.has('caption', 'help'), 'small note')), 0)]
NEAR = {'behind': 'Words on the image', 'right': 'Image at the right', 'left': 'Image at the left', 'under': 'Image under the words', 'top': 'Image on top'}
S['hero'] = [('Image', lambda f: pick((not f.has(*PIC), lambda: NEAR.get(f.x.get('near'), 'Words only')), (f.lies(*TEXT, *WBTN), 'Words on the image'), (1, lambda: picplace(f, ('title', 'body')))), 1), ('Acts', lambda f: 'a field to fill' if f.has('input', 'hint', 'search', 'textarea') else btns(f) or 'no button', 1), ('Over the title', lambda f: pick((f.over(('tag', 'badge', 'eyebrow', 'label', 'caption', 'icon'), 'title'), 'small label on top'), (f.over(('avatar-group', 'avatar', 'stars'), 'title'), 'faces on top')), 1), ('Proof', yes('logos, faces or a score', 'logo', 'stars', 'avatar-group'), 0)]
S['section'] = [('Image', lambda f: pick((not f.has(*PIC), lambda: NEAR.get(f.x.get('near'), 'Words only')), (1, lambda: picplace(f, ('title', 'body')))), 1), ('Acts', lambda f: btns(f), 1)]
S['dialog'] = [('Content', lambda f: pick((f.has('hint', 'search') and not f.has('input', 'textarea') and f.c['label'] + f.c['name'] >= 2, 'Search and results'), (f.fields() >= 1, 'Form'), (f.has(*PIC) and f.over(PIC, HEAD + ('body',)), 'Image on top'), (f.has('icon') and f.over('icon', HEAD), 'Icon on top'), (f.c['name'] + f.c['label'] >= 4, 'List of things'), (1, 'Question or message')), 1), ('Buttons', lambda f: pick((not f.has(*WBTN), 'no button'), (f.c['button-primary'] + f.c['button'] == 1, 'one button'), (f.over('button-primary', 'button') or f.over('button', 'button-primary'), 'buttons one over the other'), (1, 'buttons side by side')), 1), ('Close', yes('close sign', 'close'), 0)]
S['menu'] = [('Lines', lambda f: pick((f.has('avatar', 'image', 'logo'), 'With faces or logos'), (f.has('checkbox', 'radio'), 'With checks'), (f.has('icon'), 'Icons and words'), (1, 'Words')), 1), ('Order', lambda f: pick((f.has('search', 'hint', 'input'), 'search on top'), (f.has('divider', 'eyebrow', 'title'), 'in groups')), 1), ('End', lambda f: pick((f.has('key'), 'shortcuts at the end'), (f.has('chevron'), 'arrows at the end')), 0)]
S['popover'] = [('Content', lambda f: pick((f.fields() >= 1, 'Form'), (f.c['value'] >= 2, 'Facts'), (f.c['name'] + f.c['label'] >= 3, 'List'), (1, 'Words')), 1), ('Act', lambda f: btns(f), 1)]
S['gallery'] = [('Form', lambda f: pick((f.root['t'] == 'r', 'Images in a line'), (f.root['t'][0] == 'g' or any(n['t'][0] == 'g' for n in flat(f.t) if 'k' in n), 'Images in a grid'), (1, 'Images in columns')), 1), ('Words', lambda f: pick((f.lies(*TEXT, 'caption', 'tag'), 'words on them'), (f.has(*TEXT, 'caption'), 'words under them')), 1)]
S['pagination'] = [('Form', lambda f: pick((f.has('pager') and not f.has('button', 'icon-button'), 'Numbers or dots'), (f.has('dot'), 'Dots'), (f.has('count', 'value', 'label', 'caption', 'pager') and f.has('icon-button', 'button', 'icon', 'button-group'), 'Number between two arrows'), (1, 'Arrows')), 1)]
S['color-picker'] = [('Form', lambda f: pick((f.has('slider', 'image', 'plot-heat'), 'Field of colour with a handle'), (1, 'Colours in a row or grid')), 1), ('Value', lambda f: 'code of the colour' if f.has('value', 'input', 'hint') else '', 1)]
S['time-scrubber'] = [('Form', lambda f: pick((f.has('play', 'icon-button'), 'Start button and time line'), (1, 'Time line')), 1), ('Words', yes('dates along it', 'label', 'time', 'axis-x', 'value'), 1)]
S['floating-button'] = [('Form', lambda f: pick((f.has('label', 'button', 'button-primary') , 'Sign and word'), (1, 'Sign only')), 1)]
S['status-bar'] = [('Holds', lambda f: pick((f.has(*BTN, 'icon'), 'State and acts'), (1, 'State only')), 1), ('Split', lambda f: 'two ends' if f.has('spacer') else '', 1)]
S['skeleton'] = [('Form', lambda f: pick((f.has(*PIC, 'avatar', 'icon'), 'Shapes of images and lines'), (1, 'Lines')), 1)]
S['carousel'] = [('Item', lambda f: pick((f.has(*PIC) and f.has(*TEXT), 'Images with words'), (f.has(*PIC), 'Images'), (1, 'Cards of words')), 1), ('Move', lambda f: pick((f.has('icon-button', 'button-group', 'chevron') and f.has('pager', 'dot'), 'arrows and dots'), (f.has('icon-button', 'button-group', 'chevron'), 'arrows'), (f.has('pager', 'dot'), 'dots')), 1)]
S['kanban'] = [('Card', lambda f: pick((f.has(*PIC), 'Cards with images'), (f.has('avatar', 'avatar-group'), 'Cards with people'), (f.has('tag', 'tags'), 'Cards with tags'), (1, 'Cards of words')), 1), ('Column head', lambda f: pick((f.has('count', 'badge'), 'count in the head'), (f.has('title', 'label', 'column-head'), 'name in the head')), 1), ('Act', yes('add a card', 'icon-button', 'button', 'button-primary'), 0)]
S['accordion'] = [('Sign', lambda f: pick((f.left(('chevron', 'icon', 'icon-button'), ('title', 'name', 'label', 'body')), 'Sign at the left'), (f.has('chevron', 'icon', 'icon-button'), 'Sign at the right'), (1, 'No sign')), 1), ('Text', yes('one open', 'body', 'subtitle'), 1), ('Head', lambda f: 'title on top' if f.has('title') and f.has('name', 'label') else '', 0)]
S['panel'] = [('Content', lambda f: pick((f.fields() >= 2, 'Settings'), (f.c['value'] >= 3, 'Facts'), (f.has(*PIC), 'Image and words'), (f.c['name'] + f.c['label'] >= 4, 'List'), (1, 'Words')), 1), ('Head', lambda f: pick((f.has('tab', 'segment'), 'tabs on top'), (f.has('title', 'name') and f.has('close', 'icon-button'), 'title and close sign'), (f.has('title', 'name'), 'title on top')), 1), ('Foot', lambda f: btns(f), 1)]
S['document'] = [('Content', lambda f: pick((f.has('total', 'price') or f.c['value'] >= 4, 'Lines with amounts'), (f.has('body'), 'Running text'), (1, 'Titles and facts')), 1), ('Head', lambda f: pick((f.has('logo'), 'logo on top'), (f.has('title'), 'title on top')), 1)]
def read(x):
    """options of one anatomy, in the order of its facets"""
    f = F(x); o = []
    for n, fn, key in S.get(x['kind'], []):
        try: v = fn(f) or ''
        except (TypeError, IndexError, KeyError): v = ''
        o.append((n, v, key))
    return o
def name(o):
    K = [v for _, v, k in o if k and v]; return (K[0] + ''.join(', ' + v for v in K[1:])) if K else 'Other'
