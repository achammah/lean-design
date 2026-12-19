"""What is wrong and what is right on a screen, said with its own words and figures. Every finding: what is seen, where, what to change, the rule.
find(im, words, S, parts, sets, layout, D) -> [{id, kind: fault|good, title, seen, change, rule, where: [boxes], weight, alt}]"""
import re, statistics as st
from collections import Counter, defaultdict
import cv2, numpy as np
from .seg import A, inter, inside, iou
SCORES = {'bar': ('A demanding design lead compares this screen with the best products of its category. Where does it stand?', ['far below', 'below', 'close', 'level with them']), 'clear': ('How fast does a stranger understand what this screen is about and what to do first?', ['not at all: it needs an explanation', 'after some study', 'within half a minute', 'within five seconds']), 'order': ('How clear is the order of importance: one thing first, then the next?', ['everything has the same weight', 'two or more things compete', 'mostly clear', 'one clear leader, then a clear order']), 'calm': ('How calm is the screen?', ['cluttered: many boxes, colours and texts compete', 'busy', 'mostly calm', 'calm: each thing has its room']), 'craft': ('How well is it made: spacing, alignment, type, contrast?', ['clumsy, uneven', 'ordinary', 'careful', 'as good as the best products'])}
PL = {'card': 'cards', 'list-item': 'lines', 'stat': 'figures', 'pricing-card': 'plans', 'event': 'events', 'profile': 'people', 'media': 'pictures', 'message': 'messages', 'post': 'posts', 'review': 'reviews', 'alert': 'notices', 'choice': 'choices', 'field': 'fields', 'button-row': 'button rows', 'list': 'lists', 'table': 'tables', 'chart': 'charts', 'form': 'forms', 'section': 'sections', 'user': 'people', 'empty-state': 'empty places', 'description-list': 'blocks of facts'}
NUM = 'no one two three four five six seven eight nine ten'.split()
n_ = lambda k: NUM[k] if 0 <= k <= 10 else str(k)
cap = lambda s: s[:1].upper() + s[1:]
q_ = lambda t, m=46: '“%s”' % (t if len(t) <= m else t[:m - 1].rstrip() + '…')
def qs(L, m=3): L = [q_(t) for t in dict.fromkeys(L)][:m]; return ', '.join(L[:-1]) + ' and ' + L[-1] if len(L) > 1 else (L or [''])[0]
norm = lambda t: re.sub(r'\W+', ' ', t.lower()).strip()
def em(w):
    """the size of the type from the height of its ink"""
    t = w['t']; h = w['box'][3] - w['box'][1]; return h / ((.72 if re.search(r'[A-Zbdfhklt0-9]', t) else .54) + (.2 if re.search(r'[gjpqy,(){}\[\]/|]', t) else 0))
def lum(c): v = [(x / 255) / 12.92 if x / 255 <= .03928 else ((x / 255 + .055) / 1.055) ** 2.4 for x in c]; return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
def ratio(a, b): x, y = sorted((lum(a), lum(b)), reverse=True); return (x + .05) / (y + .05)
def ink(g, b):
    """the colour of the words and of their ground"""
    x0, y0, x1, y1 = [int(v) for v in b]; H, W = g.shape[:2]; a = g[max(0, y0 - 2):min(H, y1 + 2), max(0, x0 - 3):min(W, x1 + 3)].reshape(-1, 3).astype(int)
    if len(a) < 30: return None
    e = np.concatenate([g[max(0, y0 - 3):y0, x0:x1].reshape(-1, 3), g[y1:min(H, y1 + 3), x0:x1].reshape(-1, 3)]).astype(int); bg = np.median(e if len(e) else a, axis=0); d = np.abs(a - bg).sum(1); k = a[d >= np.percentile(d, 98.5)]; return np.median(k, axis=0), bg, float(d.std())


def find(im, ws, S, parts, big, lay, D):
    W, H = im.size; g = np.array(im.convert('RGB')); F = []; add = lambda id, kind, title, seen, change, rule, where, weight, alt='': F.append(dict(id=id, kind=kind, title=title, seen=seen, change=change, rule=rule, where=[[float(v) for v in b] for b in where][:40], weight=weight, alt=alt))
    if not ws: return F
    sz = [em(w) for w in ws]; base = st.median(sz); G = defaultdict(list); [G[p['set']].append(p) for p in parts if p['set']]; L_ = [b for k in ('images', 'signs') for b in S[k]] + [w['box'] for w in ws]; dev = lay['device'][0]; bars = {n: b for n, b in S['bars']}
    for sid, M in sorted(G.items(), key=lambda q: -len(q[1]) * A(q[1][0]['b'])):
        n = len(M); k = M[0]['k']; nm = PL.get(k, 'blocks'); u = [min(p['b'][0] for p in M), min(p['b'][1] for p in M), max(p['b'][2] for p in M), max(p['b'][3] for p in M)]; T = [[z for z in p.get('atoms', []) if z['t']] for p in M]
        if n < 3 or sum(map(len, T)) < n: continue
        def lead(L): return max(L, key=lambda z: (em(dict(t=z['t'], box=z.get('i', z['b']))) + (.25 * base if z['a'] in ('name', 'title') else 0) - (.3 * base if z['a'] in ('tag', 'button', 'time', 'count') else 0), -z['b'][1])) if L else None
        CC = Counter(x for t in T for x in {norm(z['t']) for z in t}); usual = {x for x, c in CC.items() if n >= 4 and c >= .8 * n}; LD = [lead([z for z in t if norm(z['t']) not in usual] or t) for t in T]
        # 1 words that stand on every one of them
        C = Counter(x for t in T for x in {norm(z['t']) for z in t if len(norm(z['t'])) > 1}); same = [x for x, c in C.items() if n >= 4 and c >= max(4, .8 * n) and x not in {norm(z['t']) for z in LD if z}]; show = lambda x: next(z['t'] for t in T for z in t if norm(z['t']) == x)
        act = {norm(z['t']) for t in T for z in t if z['a'] in ('button', 'button-primary', 'link')}; same = [x for x in same if x not in act]
        if same:
            c = [C[x] for x in same]; w = [z['b'] for t in T for z in t if norm(z['t']) in same]; add('same-words', 'fault', '%s on every %s tell%s nothing' % (qs([show(x) for x in same]), nm.rstrip('s') if nm != 'people' else 'person', '' if len(same) > 1 else 's'), '%s stand%s on %s %s. Words that never change cannot help to tell one from another.' % (qs([show(x) for x in same]), '' if len(same) > 1 else 's', '%d of %d' % (min(c), n) if min(c) < n else 'all %d' % n, nm), 'Say it once above the %s. Keep it on a single one only where it differs.' % nm, 'DENS-3', w, 9 + min(3, len(same)))
        # 2 the same name on several
        N = Counter(norm(z['t']) for z in LD if z); dup = [(x, c) for x, c in N.most_common(3) if c >= 2 and len(x) > 2]
        if dup and n >= 3 and dup[0][0] not in same and N[dup[0][0]] < .8 * n:
            x, c = dup[0]; I = [i for i in range(n) if LD[i] and norm(LD[i]['t']) == x]; sec = [next((z['t'] for z in sorted(T[i], key=lambda z: z['b'][1]) if z['b'][1] > LD[i]['b'][3] - 2 and norm(z['t']) not in same), '') for i in I]; sec = [s for s in sec if s]; more = ' %s also stands twice.' % q_(next(z['t'] for z in LD if z and norm(z['t']) == dup[1][0])) if len(dup) > 1 else ''
            add('same-name', 'fault', '%s %s have the same name' % (cap(n_(c)), nm), '%s of %s %s are called %s.%s%s' % (cap(n_(c)), n, nm, q_(LD[I[0]]['t']), ' Only a smaller line tells them apart: %s.' % qs(sec, 2) if sec else '', more), 'Put the part that differs into the name: %s.' % q_(LD[I[0]]['t'] + ', ' + re.split(r'\s[—–-]\s', sec[0])[-1].strip(), 64) if sec else 'Give each one a name of its own, or show what differs beside the name.', 'TABLE-1', [LD[i]['b'] for i in I], 13)
        # 3 a state on a few, silence on the others
        tg = defaultdict(list); [tg[norm(z['t'])].append((i, z)) for i, t in enumerate(T) for z in t if z['a'] == 'tag' and norm(z['t']) not in same]; few = [(x, v) for x, v in tg.items() if len(v) < .5 * n]; marked = {i for x, v in few for i, _ in v}
        if few and n >= 5 and len(marked) < .6 * n: x, v = max(few, key=lambda q: len(q[1])); add('half-state', 'fault', '%s %s no state' % (cap(n_(n - len(marked))), (nm if n - len(marked) > 1 else nm.rstrip('s')) + (' show' if n - len(marked) > 1 else ' shows')), '%s stands on %s of %s %s. The other %s say nothing, so a person cannot know if they run well.' % (q_(v[0][1]['t']), n_(len(v)), n, nm, n_(n - len(marked))), 'Show the state on each one in the same place, and put those that need a person first.', 'FEED-9', [z['b'] for _, z in v] + [M[i]['b'] for i in range(n) if i not in marked][:12], 10)
        # 4 facts that this kind usually carries
        R = {z['a'] for t in T for z in t} | {z['a'] for p in M for z in p.get('atoms', [])}; fact = {'value', 'time', 'count', 'delta', 'price', 'progress-bar', 'plot-bars', 'plot-line', 'unit'}
        if n >= 4 and k in ('card', 'list-item', 'profile', 'event') and not R & fact and not any(re.search(r'\d', z['t']) and z['a'] not in ('name', 'title', 'subtitle') for t in T for z in t): add('no-fact', 'fault', 'No %s says how it is doing' % (nm.rstrip('s') if nm != 'people' else 'person'), 'None of the %s %s shows a number or a time. A person must open each one to learn which needs work.' % (n, nm), 'Add the one fact that decides: the last use, the amount of work, or what failed. Give it the right end of the %s.' % (nm.rstrip('s') if nm != 'people' else 'line'), 'COMP-6', [p['b'] for p in M], 11)
        # 5 the same few facts in large boxes: a table compares better
        tn = st.median(len([z for z in t if norm(z['t']) not in same]) for t in T); h = st.median(p['b'][3] - p['b'][1] for p in M); row = 3.4 * base; tall = u[3] - u[1]
        if k in ('card', 'pricing-card', 'profile') and n >= 8 and tn <= 5 and (n + 1) * row < .95 * tall and not any(iou(b, p['b']) < .5 and inside(b, p['b']) and A(b) > .3 * A(p['b']) for p in M for b in S['images']): add('table', 'fault', 'A table would compare these %s %s better' % (n, nm), 'Each one holds only %s facts that differ, in a box %d times as high as its text. Together they take %d%% of the height.' % (n_(int(tn)), round(h / base), round(100 * tall / H)), 'Offer a list view with one line each: name, kind, state, last use. It needs about %d%% of the height.' % round(100 * (n + 1) * row / H), 'CHOICE-2', [u], 8, 'table')
        # 6 many in one flat field
        if n >= 9 and not any(inside(w['box'], u, .9) and not any(inside(w['box'], p['b'], .6) for p in M) for w in ws): add('flat', 'fault', '%s %s in one flat field' % (n, nm), 'Nothing groups the %s %s, and no line says how many there are or what they have in common.' % (n, nm), 'Group them by what a person looks for, such as state, client or channel, with the count beside each head.', 'DENS-2', [u], 7)
        # 7 gaps and sizes
        xs = sorted({round(p['b'][0] / 4) for p in M}); ys = sorted({round(p['b'][1] / 4) for p in M}); rows = defaultdict(list); [rows[round(p['b'][1] / max(8, .4 * h))].append(p['b']) for p in M]; gx = [b[0] - a[2] for r in rows.values() for a, b in zip(sorted(r), sorted(r)[1:])]; hs = [p['b'][3] - p['b'][1] for p in M]
        if len(gx) >= 3 and max(gx) - min(gx) > max(4, .35 * st.median(gx)) and st.median(gx) > 2: add('gaps', 'fault', 'The gaps between the %s differ' % nm, 'The space between two neighbours goes from %d to %d pixels.' % (min(gx), max(gx)), 'Use one gap for all of them.', 'SPACE-3', [p['b'] for p in M], 5)
        elif n >= 4 and max(hs) - min(hs) <= 6: add('even', 'good', 'The %s %s share one size and one grid' % (n, nm), 'All have the same height, and their sides stand on the same lines. The eye can run across them.', '', 'LAY-5', [p['b'] for p in M], 3)
    # 8 left-over test data
    te = [w for w in ws if re.search(r'\b(test|lorem|ipsum|foo|bar|asdf|zz_\w*|untitled|dummy|todo|xxx+)\b|zz_', w['t'], re.I) and len(w['t']) < 60]
    if te: add('test-data', 'fault', 'Test data stands among real work', '%s look%s like left-over trials.' % (qs([w['t'] for w in te]), '' if len(te) > 1 else 's'), 'Hide trials from the usual view, or keep them in a place of their own.', 'DATA-12', [w['box'] for w in te], 6)
    # 9 the empty part
    bars = {n: b for n, b in S['bars'] if not (n == 'left' and b[2] > .4 * W)}; body = [max(0, bars['left'][2]) if 'left' in bars else 0, max([b[3] for n, b in S['bars'] if n == 'top'] or [0]), bars['right'][0] if 'right' in bars else W, H]; ins = [b for b in L_ if inside(b, body, .5)]; m = np.zeros((90, 120), np.uint8)
    # a set counts by its members, so that the place of a missing last card stays free
    for b in ins + [p['b'] for p in parts if A(p['b']) < .5 * W * H and p['k'] not in ('card-grid', 'list', 'section', 'panel', 'canvas', 'side-nav')]:
        x0, y0, x1, y1 = [(b[0] - body[0]) / (body[2] - body[0]) * 120, (b[1] - body[1]) / (body[3] - body[1]) * 90, (b[2] - body[0]) / (body[2] - body[0]) * 120, (b[3] - body[1]) / (body[3] - body[1]) * 90]; m[max(0, int(y0) - 1):int(y1) + 2, max(0, int(x0) - 1):int(x1) + 2] = 1
    best = (0, None); ht = np.zeros(120, int)
    for y in range(90):
        ht = np.where(m[y] == 0, ht + 1, 0); stck = []
        for x in range(121):
            c = ht[x] if x < 120 else 0
            while stck and ht[stck[-1]] >= c:
                q = ht[stck.pop()]; l = stck[-1] + 1 if stck else 0
                if q * (x - l) > best[0]: best = (q * (x - l), [l, y - q + 1, x, y + 1])
            stck.append(x)
    if best[1] and lay['whole'][0] != 'part':
        b = best[1]; box = [body[0] + b[0] / 120 * (body[2] - body[0]), body[1] + b[1] / 90 * (body[3] - body[1]), body[0] + b[2] / 120 * (body[2] - body[0]), body[1] + b[3] / 90 * (body[3] - body[1])]; sh = A(box) / (W * H)
        if sh >= .26: low = box[3] > .93 * H and box[2] - box[0] > .6 * (body[2] - body[0]); add('empty', 'fault', '%d%% of the window is empty' % round(100 * sh), 'The content ends at %d%% of the height, and nothing follows.' % round(100 * box[1] / H) if low else 'One area of %d%% of the window holds nothing.' % round(100 * sh), 'Use the room for what a person does next: the items that need work, the last events, or more facts for each item.', 'CRAFT-7', [box], 10 if sh > .38 else 7)
    # 10 nothing leads
    big_ = max(sz); top = [w for w, s in zip(ws, sz) if s >= .93 * big_]; inner = [w for w in top if w['box'][1] > body[1] - 2]
    if lay['whole'][0] != 'part' and big_ < 1.55 * base: add('no-leader', 'fault', 'Nothing leads this screen', 'The largest text, %s, is only %.1f times the usual text%s.' % (q_(top[0]['t'], 30), big_ / base, ', and %s texts have that size' % n_(len(top)) if len(top) > 2 else ''), 'Make one thing lead: the answer a person comes for, at about twice the usual text. A count of what needs work is a good start.', 'HIER-1', [w['box'] for w in top[:14]], 12)
    elif big_ >= 1.9 * base and len(top) <= 2: add('leader', 'good', '%s leads the screen' % q_(top[0]['t'], 30), 'It is %.1f times the usual text, and %s.' % (big_ / base, 'nothing else has its size' if len(top) == 1 else 'one other text has its size'), '', 'HIER-1', [w['box'] for w in top], 4)
    # 11 words that are hard to read
    low = []
    for w, s in zip(ws, sz):
        r = ink(g, w['box'])
        if not r or r[2] < 4 or len(w['t']) < 3: continue
        c = ratio(r[0], r[1]); lim = 3 if s > 1.7 * base else 4.5
        if c < lim - .35: low.append((c, w))
    low.sort(key=lambda q: q[0]); low = [q for q in low if not any(inside(q[1]['box'], b, .7) for b in S['images'])]
    if len(low) >= 1 and len(low) < .75 * len(ws): add('contrast', 'fault', '%s text%s too pale to read with ease' % (cap(n_(len(low))), ' is' if len(low) == 1 else 's are'), '%s has a contrast of %.1f to 1. Text of this size needs 4.5 to 1.' % (q_(low[0][1]['t']), low[0][0]), 'Make the grey darker until it reaches 4.5 to 1. The order can come from size and weight.', 'COLOR-6', [w['box'] for _, w in low], 6 + min(4, len(low) // 4))
    elif not low: add('contrast-ok', 'good', 'Every text is dark enough to read', 'All %d texts reach the contrast that their size needs.' % len(ws), '', 'COLOR-6', [], 2)
    # 12 a menu of signs without words
    for n, b in S['bars']:
        if n != 'left': continue
        sg = [q for q in S['signs'] + S['images'] + S['boxes'] if inside(q, b, .9) and .25 < (q[2] - q[0]) / max(1, q[3] - q[1]) < 4 and (q[3] - q[1]) < .07 * H and (q[2] - q[0]) > .18 * (b[2] - b[0])]; tx = [w for w in ws if inside(w['box'], b, .8) and len(w['t']) > 2]; sg = [q for i, q in enumerate(sg) if not any(iou(q, z) > .3 or inside(q, z) for z in sg[:i])]
        if len(sg) >= 5 and len(tx) <= .25 * len(sg): add('menu-signs', 'fault', 'The menu has %s signs and no words' % n_(len(sg)), 'A person has to guess or try each sign. %s' % ('Only the lit one can be matched with the page.' if len(sg) > 5 else ''), 'Write one word under each sign, as there is room for it.', 'AFFORD-9', sg, 8)
        elif len(tx) >= 4: add('menu-words', 'good', 'Each line of the menu has its word', 'The menu names %s places, among them %s.' % (n_(len(tx)), qs([w['t'] for w in tx[1:]], 2)), '', 'NAV-1', [b], 2)
    # 13 the main act
    st_ = [z for p in parts for z in p.get('atoms', []) if z['a'] == 'button-primary' and z['t']]; st_ = [z for i, z in enumerate(st_) if not any(iou(z['b'], y['b']) > .5 for y in st_[:i])]; filled = []
    for z in st_:
        r = ink(g, z['b'])
        if r is not None:
            x0, y0, x1, y1 = [int(v) for v in z['b']]; mid = np.median(g[y0:y1, x0:x1].reshape(-1, 3), axis=0); out = np.median(np.concatenate([g[max(0, y0 - 6):max(1, y0 - 2), x0:x1].reshape(-1, 3), g[min(H - 1, y1 + 2):min(H, y1 + 6), x0:x1].reshape(-1, 3)]), axis=0) if y0 > 6 else mid
            if np.abs(mid - out).sum() > 150: filled.append(z)
    rep = Counter(norm(z['t']) for z in filled); solo = [z for z in filled if rep[norm(z['t'])] == 1]
    if len(filled) == 1: add('one-act', 'good', 'One strong button: %s' % q_(filled[0]['t'], 30), 'It is the only filled button, so the main act is clear at once.', '', 'AFFORD-10', [filled[0]['b']], 4)
    elif len(solo) >= 3: add('many-acts', 'fault', '%s strong buttons compete' % cap(n_(len(solo))), '%s all have the same weight.' % qs([z['t'] for z in solo]), 'Keep one filled button for the act that matters most, and draw the others in outline.', 'AFFORD-10', [z['b'] for z in solo], 8)
    # 14 cut words, too many sizes, many colours
    cutw = [w for w in ws if re.search(r'(…|\.\.\.)$', w['t']) and len(w['t']) > 5]
    if cutw: add('cut', 'fault', '%s text%s cut off' % (cap(n_(len(cutw))), ' is' if len(cutw) == 1 else 's are'), '%s end%s before the word that could matter.' % (qs([w['t'] for w in cutw], 2), '' if len(cutw) > 1 else 's'), 'Give the text a second line, or shorten it at a word that still tells it apart.', 'LAY-14', [w['box'] for w in cutw], 5)
    B = sorted(round(s / base, 2) for s in sz); gr = []
    for s in B:
        if gr and s / gr[-1][-1] < 1.07: gr[-1].append(s)
        else: gr.append([s])
    gr = [k for k in gr if len(k) >= 2 or k[0] > 1.6]
    if len(gr) >= 7: add('sizes', 'fault', '%s sizes of text' % cap(n_(len(gr))), 'The text runs from %.1f to %.1f times the usual size, in %s steps. The eye cannot learn what each one means.' % (gr[0][0], gr[-1][-1], n_(len(gr))), 'Keep four or five sizes, each with one job.', 'TYPE-1', [], 5)
    hsv = cv2.cvtColor(cv2.resize(g, (min(700, W), int(min(700, W) * H / W)), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2HSV); mk = np.ones(hsv.shape[:2], bool); z = hsv.shape[1] / W
    for b in S['images']: mk[int(b[1] * z):int(b[3] * z) + 1, int(b[0] * z):int(b[2] * z) + 1] = False
    c = hsv[mk & (hsv[:, :, 1] > 80) & (hsv[:, :, 2] > 70)]; hu = np.bincount(((c[:, 0].astype(int) + 7) // 15) % 12, minlength=12) if len(c) else np.zeros(12); fam = int((hu > .0009 * mk.sum()).sum())
    if fam >= 5: add('colours', 'fault', '%s colour families' % cap(n_(fam)), 'Many colours share the screen, so none of them marks what matters.', 'Keep one accent for the thing that needs a person, and let the rest be grey.', 'COLOR-3', [], 6)
    elif 1 <= fam <= 2 and len(ws) > 12: add('few-colours', 'good', 'Colour is kept for few things', 'Only %s colour famil%s besides grey.' % (n_(fam), 'y stands' if fam == 1 else 'ies stand'), '', 'COLOR-3', [], 2)
    F.sort(key=lambda f: (f['kind'] == 'good', -f['weight'])); return F
