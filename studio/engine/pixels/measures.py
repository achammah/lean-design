"""Measures for the design rules whose written limit is a number: plain code on pixels, word boxes and text.
find(im, ws, S, parts, lay) -> [{id, kind, title, seen, change, rule, where, weight, alt}], the same as findings.find.
Each measure fires only when the measured value is past the limit that the rule writes; `seen` quotes that limit.
One picture pixel is read as one screen pixel (the checks are made on a window of about 2000 px, never scaled up).
"""
import re, statistics as st
from collections import Counter, defaultdict
import cv2, numpy as np
from . import findings as FI
from .seg import A, inside, iou

n_, cap, q_, qs, norm, em = FI.n_, FI.cap, FI.q_, FI.qs, FI.norm, FI.em
INTER = ('button', 'button-primary', 'select', 'tab', 'link', 'toggle', 'checkbox', 'input')
FIELDS = ('search-field', 'field')


def some(L, k=3):
    """up to k names, then 'and N more'"""
    L = list(dict.fromkeys(L)); s = qs(L[:k]) if L else ''
    return s + (' and %d more' % (len(L) - k) if len(L) > k else '')


def frame_of(b, boxes):
    """the smallest drawn frame that holds the box b and is not far larger than it"""
    C = [f for f in boxes if f[0] - 1 <= b[0] and f[1] - 1 <= b[1] and f[2] + 1 >= b[2] and f[3] + 1 >= b[3] and A(f) <= 30 * max(A(b), 60) and f[3] - f[1] <= 3 * (b[3] - b[1]) + 16]
    return min(C, key=A) if C else None


def targets(S, parts):
    """each control that has a drawn frame: (name, frame, text box or None)"""
    boxes = [list(b) for b in S['boxes']]; boxes += [list(p['b']) for p in parts if p['k'] in FIELDS]; T = []
    for p in parts:
        for z in p.get('atoms', []):
            if z['a'] in INTER and z['t']:
                held = [float(v) for v in z['b']]; i = [float(v) for v in z.get('i', z['b'])]
                f = held if held != i else frame_of(held, boxes)
                if f: T.append((z['t'], [float(v) for v in f], i))
        if p['k'] in FIELDS: T.append((next((z['t'] for z in p.get('atoms', []) if z['t']), p['k'].replace('-', ' ')), [float(v) for v in p['b']], None))
        if p['k'] == 'tabs' and not any(z['t'] for z in p.get('atoms', [])) and any(iou(p['b'], f) > .8 for f in S['boxes']): T.append(('the view switch', [float(v) for v in p['b']], None))
    U = []
    for t in T:
        if not any(iou(t[1], u[1]) > .5 for u in U): U.append(t)
    return U


def sizes_and_gaps(add, S, parts, lay):
    T = targets(S, parts); lim = 32 if lay['device'][0] == 'desktop' else 44; who = 'on a desktop with a pointer' if lim == 32 else 'on a touch surface'
    small = [(t, min(f[2] - f[0], f[3] - f[1])) for t in T for f in [t[1]] if min(f[2] - f[0], f[3] - f[1]) < lim]
    if small:
        small.sort(key=lambda q: q[1]); under = [q for q in small if q[1] < 24]; ds = ['%s is %d by %d' % (q[0][0] if q[0][0].startswith('the ') else q_(q[0][0], 24), q[0][1][2] - q[0][1][0], q[0][1][3] - q[0][1][1]) for q in small]
        add('target-size', 'fault', '%s control%s smaller than %d pixels' % (cap(n_(len(small))), ' is' if len(small) == 1 else 's are', lim),
            '%s pixels. The rule asks for at least %d by %d %s, and never under 24%s.' % (', '.join(ds[:4]) + (' and %d more' % (len(ds) - 4) if len(ds) > 4 else ''), lim, lim, who, '; %s %s under 24' % (n_(len(under)), 'is' if len(under) == 1 else 'are') if under else ''),
            'Give each control a hit area of %d by %d pixels: add padding, the glyph can stay small.' % (lim, lim), 'SPACE-6', [q[0][1] for q in small], 6 + min(3, len(small) // 2))
    near = []
    for i, a in enumerate(T):
        for b in T[i + 1:]:
            A_, B_ = a[1], b[1]; ov = min(A_[3], B_[3]) - max(A_[1], B_[1])
            if ov < .5 * min(A_[3] - A_[1], B_[3] - B_[1]): continue
            g = max(A_[0], B_[0]) - min(A_[2], B_[2])
            if 0 <= g < 8: near.append((g, a, b))
            elif g < 0 and iou(A_, B_) < .1: near.append((g, a, b))
    if near:
        g, a, b = min(near, key=lambda q: q[0]); gp = [q[0] for q in near]
        add('target-gap', 'fault', 'Controls touch each other', '%s and %s are %d pixels apart. The rule asks for at least 8 pixels between the hit areas.' % (q_(a[0], 24), q_(b[0], 24), max(0, g)), 'Leave 8 pixels or more between neighbouring controls.', 'AFFORD-6', [x for q in near for x in (q[1][1], q[2][1])], 6)


def ink_inset(g, f):
    """the room between what is drawn inside a frame (words, sign) and the frame's edge: (left, right) in pixels"""
    x0, y0, x1, y1 = [int(round(v)) for v in f]; r = g[y0 + 2:y1 - 2, x0 + 2:x1 - 2].astype(int)
    if r.shape[0] < 6 or r.shape[1] < 12: return None
    ring = np.concatenate([r[0], r[-1], r[:, 0], r[:, -1]]); fill = np.median(ring, axis=0); h4 = max(1, r.shape[0] // 4); m = np.abs(r - fill).sum(2)[h4:r.shape[0] - h4] > 100; c = np.where(m.any(0))[0]
    if m.sum() < 15 or len(c) == 0: return None
    clean = np.where(~m.any(0))[0]
    if len(clean) == 0: return None
    a, z = clean[0], clean[-1]; k = c[(c > a) & (c < z)]
    if len(k) == 0 or a > r.shape[1] / 3: return None
    return int(k[0]) + 2, int(r.shape[1] - 1 - k[-1]) + 2


def insets(add, g, S, parts):
    """the room between the text and the frame that holds it"""
    boxes = [list(b) for b in S['boxes']]; R = []
    for p in parts:
        for z in p.get('atoms', []):
            if z['a'] in INTER + ('tag',) and z['t']:
                i = [float(v) for v in z.get('i', z['b'])]; f = [float(v) for v in z['b']]
                if f == i: f = frame_of(i, boxes)
                if not f or f == i or A(f) > 25 * A(i): continue
                r = ink_inset(g, f)
                if r and min(r) < 7: R.append((min(r), z['t'], f))
    R = [q for i, q in enumerate(R) if not any(iou(q[2], z[2]) > .5 for z in R[:i])]
    if R:
        m, t, f = min(R); add('inset', 'fault', 'Text sits close to the edge of its frame', '%s has %d pixels between what is drawn in it and the edge of its frame%s. The rule asks for 8 (the reading is one pixel off).' % (q_(t, 30), m, '' if len(R) == 1 else '; %s more %s under 8' % (n_(len(R) - 1), 'is' if len(R) == 2 else 'are')), 'Give the text at least 8 pixels at each side inside the frame.', 'SPACE-7', [q[2] for q in R], 5)


def type_floor(add, ws, sz):
    low = [(s, w) for s, w in zip(sz, ws) if s < 10.9 and len(w['t']) >= 3 and re.search(r'[A-Za-z0-9]', w['t'])]
    if low:
        s, w = min(low, key=lambda q: q[0])
        add('type-floor', 'fault', '%s text%s under 12 pixels' % (cap(n_(len(low))), ' is' if len(low) == 1 else 's are'), '%s is about %.1f pixels high (9 points is 12 pixels, the rule asks for no less; read from the ink height, which is one pixel in 1.1 of size).%s' % (q_(w['t'], 30), s, '' if len(low) == 1 else ' %s more are as small.' % cap(n_(len(low) - 1))), 'Set the text at 12 pixels or more, small notes included.', 'TYPE-5', [q[1]['box'] for q in low], 6)


def paragraphs(ws):
    """wrapped text: lines that stand one under the other on one left edge, in one size"""
    nxt = {}; h = lambda w: w['box'][3] - w['box'][1]
    for i, a in enumerate(ws):
        if len(a['t']) < 30: continue
        c = [(b['box'][1] - a['box'][3], j) for j, b in enumerate(ws) if j != i and abs(b['box'][0] - a['box'][0]) <= 4 and -2 <= b['box'][1] - a['box'][3] <= 1.2 * h(a) and abs(h(b) - h(a)) <= .25 * h(a) and len(b['t']) >= 12]
        if c: nxt[i] = min(c)[1]
    hit = set(nxt.values()); P = []
    for i in range(len(ws)):
        if i in hit or i not in nxt: continue
        L = [i]
        while L[-1] in nxt and nxt[L[-1]] not in L: L.append(nxt[L[-1]])
        P.append([ws[j] for j in L])
    return P


def reading(add, ws):
    for L in paragraphs(ws):
        ch = [len(w['t']) for w in L[:-1]]; rep = st.median(ch); size = st.median(em(w) for w in L); pitch = st.mean(b['box'][1] - a['box'][1] for a, b in zip(L, L[1:])); lh = pitch / size; wh = [w['box'] for w in L]
        if rep > 75: add('line-long', 'fault', 'Lines of %d characters are too long to read' % rep, 'The text starting %s runs %d characters to a line over %d lines. The rule asks for 45 to 75.' % (q_(L[0]['t'], 30), rep, len(L)), 'Cap the width at about 65 characters, or set the text in two columns.', 'TYPE-4', wh, 6)
        elif rep < 45 and len(L) >= 3: add('line-short', 'fault', 'Lines of %d characters are too short' % rep, 'The text starting %s runs %d characters to a line over %d lines. The rule asks for 45 to 75.' % (q_(L[0]['t'], 30), rep, len(L)), 'Widen the column to about 65 characters.', 'TYPE-4', wh, 4)
        if rep > 75 and lh < 1.75: add('leading-tight', 'fault', 'Long lines have tight leading', 'The text starting %s has lines of %d characters and a line height of %.2f times its size. The rule asks for 1.75 or more over 75 characters.' % (q_(L[0]['t'], 30), rep, lh), 'Raise the line height to 1.75, or shorten the lines to 75 characters.', 'TYPE-2', wh, 5)
        if size >= 30 and lh > 1.2: add('leading-loose', 'fault', 'A large heading has loose leading', 'The heading %s has a line height of %.2f times its size of %d pixels. The rule asks for 1.2 or less from 30 pixels.' % (q_(L[0]['t'], 30), lh, size), 'Lower the line height of the heading to 1.2.', 'TYPE-2', wh, 4)


def links(add, g, parts):
    seen = []
    for p in parts:
        for z in p.get('atoms', []):
            if z['a'] == 'link' and z['t'] and not any(iou(z['b'], y[1]) > .5 for y in seen):
                r = FI.ink(g, z.get('i', z['b']))
                if r is not None:
                    c = cv2.cvtColor(np.uint8([[r[0]]]), cv2.COLOR_RGB2HSV)[0, 0]
                    if c[1] > 90 and c[2] > 60: seen.append((z['t'], z['b']))
    if len(seen) > 4: add('links-loud', 'fault', '%s links in colour' % cap(n_(len(seen))), '%s links are drawn in a saturated colour. The rule allows 4 at most.' % cap(n_(len(seen))), 'Keep colour for the main links and set the others in the text grey.', 'TYPE-6', [b for _, b in seen], 5)


def nav(add, S, parts, ws, W, H):
    for n, bar in S['bars']:
        if n != 'left' or bar[2] - bar[0] > .4 * W: continue
        its = [q for q in S['signs'] + S['images'] if inside(q, bar, .9) and 8 <= q[2] - q[0] <= 48 and 8 <= q[3] - q[1] <= 48]; its = [q for i, q in enumerate(its) if not any(iou(q, z) > .3 or inside(q, z, .8) or inside(z, q, .8) for z in its[:i])]
        tx = [w for w in ws if inside(w['box'], bar, .8) and len(w['t']) > 2]; rows = sorted({round(((q[1] + q[3]) / 2) / 14) for q in its} | {round(((w['box'][1] + w['box'][3]) / 2) / 14) for w in tx})
        if len(rows) > 7: add('menu-long', 'fault', 'The side menu offers %s places' % n_(len(rows)), 'The menu on the side lists %d places at once%s. The rule allows about 7 at the top level.' % (len(rows), ' as signs without words' if not tx else ''), 'Keep about seven places in view and move the rest under one of them or behind one more step.', 'NAV-3', [bar], 6)
    tabs = [p for p in parts if p['k'] in ('tabs', 'top-bar', 'toolbar') and p['b'][1] < .15 * H]
    for p in tabs:
        t = [z for z in p.get('atoms', []) if z['a'] == 'tab' and z['t']]
        if len(t) > 7: add('menu-long-top', 'fault', 'The top menu offers %s places' % n_(len(t)), 'The top menu lists %d places at once. The rule allows about 7 at the top level.' % len(t), 'Keep about seven places in view and group the rest.', 'NAV-3', [p['b']], 6)


def figures(add, g, parts, ws):
    """DATA-2: one headline figure; no run of 3 Label: Value lines in one weight"""
    num = lambda t: bool(re.search(r'\d', t)) and len(re.sub(r'\D', '', t)) >= 2
    S_ = [p for p in parts if p['k'] == 'stat']; V = []
    for p in S_:
        c = [w for w in ws if inside(w['box'], p['b'], .9) and num(w['t'])]
        if c: V.append(max(c, key=em))
    if len(S_) >= 3 and len(V) >= 3:
        e = [em(w) for w in V]; top = max(e)
        if sum(1 for x in e if x >= .9 * top) >= 3 and max(e) < 1.15 * min(e):
            dark = [FI.ink(g, w['box']) for w in V]; lum = [FI.lum(d[0]) for d in dark if d is not None]
            if not lum or max(lum) - min(lum) < .1: add('no-headline', 'fault', 'No figure leads the %s figures' % n_(len(V)), '%s have the same size (%d to %d pixels) and the same darkness. The rule asks for one headline figure clearly larger, bolder or darker than the others in the region.' % (qs([w['t'] for w in V]), min(e), max(e)), 'Make the figure that matters most about 1.5 times larger than the others.', 'DATA-2', [w['box'] for w in V], 7)
    lv = [w for w in ws if re.match(r'^[^\d\W][\w /&-]{1,24}:\s*\S+', w['t'])]; run = []
    for w in sorted(lv, key=lambda w: (round(w['box'][0] / 6), w['box'][1])):
        if run and abs(w['box'][0] - run[-1]['box'][0]) <= 6 and abs((w['box'][3] - w['box'][1]) - (run[-1]['box'][3] - run[-1]['box'][1])) <= 2 and w['box'][1] - run[-1]['box'][3] < 2 * (w['box'][3] - w['box'][1]): run.append(w)
        else:
            if len(run) >= 3: break
            run = [w]
    if len(run) >= 3: add('label-value-run', 'fault', 'Facts in a run of Label: Value lines', '%s stand one under the other in one size. The rule allows no run of 3 fields of equal weight in that form.' % qs([w['t'] for w in run]), 'Set the value larger or bolder than its label, or lead with the one fact that matters.', 'DATA-2', [w['box'] for w in run], 5)


def colours(add, im, S):
    g = np.array(im.convert('RGB')); H, W = g.shape[:2]; hsv = cv2.cvtColor(cv2.resize(g, (min(700, W), int(min(700, W) * H / W)), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2HSV); mk = np.ones(hsv.shape[:2], bool); z = hsv.shape[1] / W
    for b in S['images']: mk[int(b[1] * z):int(b[3] * z) + 1, int(b[0] * z):int(b[2] * z) + 1] = False
    c = hsv[mk & (hsv[:, :, 1] > 80) & (hsv[:, :, 2] > 70)]; hu = np.bincount(((c[:, 0].astype(int) + 7) // 15) % 12, minlength=12) if len(c) else np.zeros(12); fam = int((hu > .0009 * mk.sum()).sum())
    if fam == 4: add('accents-four', 'fault', 'Four accent colours', 'Four colour families stand on the screen besides grey. The rule allows 3 at most.', 'Drop one accent, or give it the grey of the rest.', 'COLOR-3', [], 5)
    if fam > 7: add('hues-many', 'fault', '%s hues on one screen' % cap(n_(fam)), '%d colour families stand on the screen. The rule allows 7 hues at most for one kind of thing.' % fam, 'Keep seven hues or fewer, and give each one a single meaning.', 'COLOR-8', [], 5)


def depth(add, im, parts):
    """DEPTH-3: a raised block is lighter than the ground it stands on"""
    g = np.array(im.convert('RGB')).astype(float); H, W = g.shape[:2]; lab = cv2.cvtColor(np.uint8(g), cv2.COLOR_RGB2LAB)[:, :, 0].astype(float) * 100 / 255; R = []
    for p in parts:
        if p['k'] not in ('card', 'stat-row', 'table', 'panel', 'stat', 'list') or A(p['b']) > .6 * W * H or A(p['b']) < 4000: continue
        x0, y0, x1, y1 = [int(v) for v in p['b']]
        if x0 < 12 or y0 < 12 or x1 > W - 12 or y1 > H - 12: continue
        inn = lab[y0 + 6:y1 - 6, x0 + 6:x1 - 6]; ring = np.concatenate([lab[y0 - 10:y0 - 4, x0:x1].ravel(), lab[y1 + 4:y1 + 10, x0:x1].ravel(), lab[y0:y1, x0 - 10:x0 - 4].ravel(), lab[y0:y1, x1 + 4:x1 + 10].ravel()])
        if inn.size and ring.size:
            a, b = float(np.median(inn)), float(np.median(ring))
            if a < b - 1.5 and b > 50: R.append((b - a, p, a, b))
    if R:
        d, p, a, b = max(R, key=lambda q: q[0]); add('raised-darker', 'fault', 'Raised blocks are darker than the ground', 'A %s has a lightness of %.0f on a ground of %.0f. The rule asks every raised block to be strictly lighter than the page.' % (p['k'].replace('-', ' '), a, b), 'Make the blocks lighter than the ground, or lay them in with a lower tone and no shadow.', 'DEPTH-3', [q[1]['b'] for q in R], 4)


def cuts(add, S, parts, W, H):
    """LAY-12: a box cut by the edge of the screen shows less than 96 px"""
    R = []
    for p in parts:
        b = p['b']
        if p['k'] in ('top-bar', 'side-nav', 'status-bar', 'toolbar', 'page-header', 'site-footer', 'card-grid', 'section') or A(b) < 2500: continue
        if b[3] >= H - 2 and 24 <= H - b[1] < 96 and b[2] - b[0] < .95 * W: R.append((H - b[1], p, 'bottom'))
        if b[2] >= W - 2 and 24 <= W - b[0] < 96 and b[3] - b[1] < .95 * H: R.append((W - b[0], p, 'right'))
    if R:
        v, p, s = min(R, key=lambda q: q[0]); add('cut-hair', 'fault', 'A box is cut by the edge of the screen', 'A %s shows only %d pixels of itself before the %s edge. The rule asks for a cut of 96 pixels or more, or none.' % (p['k'].replace('-', ' '), v, s), 'Show the whole box, or let the edge cut it so deep that it reads as continuing.', 'LAY-12', [q[1]['b'] for q in R], 5)


def hints(add, parts):
    R = []
    for p in parts:
        for z in p.get('atoms', []):
            if z['a'] in ('hint', 'body', 'caption') and z['t'] and z['a'] == 'hint':
                s = [x for x in re.split(r'(?<=[.!?])\s+(?=[A-Z])', z['t'].strip()) if len(x) > 3]
                if len(s) >= 2: R.append((len(s), z))
    if R:
        n, z = max(R, key=lambda q: q[0]); add('hint-long', 'fault', 'Help text runs over %s sentences' % n_(n), '%s has %d sentences. The rule allows one short sentence of instruction.' % (q_(z['t'], 40), n), 'Cut the help to one short sentence, or make the control clear without it.', 'EMPTY-2', [q[1]['b'] for q in R], 4)


MONTHS = set('jan feb mar apr may jun jul aug sep sept oct nov dec january february march april june july august september october november december mon tue wed thu fri sat sun monday tuesday wednesday thursday friday saturday sunday am pm'.split())
UNIT_LED = re.compile(r"^[€$£]?\d[\d.,:%/]*\s*(to\s+\d[\d.,]*\s*)?(s|secs?|seconds?|min|mins|minutes?|h|hrs?|hours?|d|days?|w|wks?|weeks?|mo|months?|yrs?|years?|k|bn|eur|usd|gbp|kg|km|px|gb|mb)\b", re.I)
def sentence_label(t):
    """A short text that reads as a sentence: a count inside words ("5 People missing"), or a short line that ends
    as a sentence ("Nothing to review."). A name with a figure beside it ("Missing 5", "Open 12") or a date stays."""
    w = re.findall(r"[A-Za-z][A-Za-z'’-]*|\d[\d.,:%/]*", t.strip()); a = [x for x in w if x[0].isalpha()]; d = [x for x in w if x[0].isdigit()]
    if not 2 <= len(w) <= 9 or any(x.lower() in MONTHS for x in a) or re.search(r"\d\s*(of|/)\s*\d", t): return False
    if UNIT_LED.match(t.strip()): return False  # a duration or an amount ("2 days 18 h", "15 days late", "18.4k GPU-hours") is a figure, not a sentence
    if d and len(a) >= 2 and not (len(a) == 1) and t.strip()[0].isdigit(): return True
    if len(a) >= 3 and t.strip()[-1:] in '.!' and not re.search(r'\d', t): return True
    return False
def sentences(add, ws):
    L = [w for w in ws if sentence_label(w.get('t', ''))]
    if L: add('sentence-label', 'fault', '%s label%s read%s as a sentence' % (cap(n_(len(L))), '' if len(L) == 1 else 's', 's' if len(L) == 1 else ''), '%s. A label is a name, with its figure beside it.' % qs([w['t'] for w in L], 3), 'Write each as a name and a figure: %s.' % q_(re.sub(r'^(\d[\d.,]*)\s+(\w+)\s+(\w+).*$', lambda m: m.group(3).capitalize() + ' ' + m.group(1), L[0]['t']), 40), 'COPY-8', [w['box'] for w in L], 9)

def find(im, ws, S, parts, lay):
    W, H = im.size; g = np.array(im.convert('RGB')); F = []; add = lambda id, kind, title, seen, change, rule, where, weight, alt='': F.append(dict(id=id, kind=kind, title=title, seen=seen, change=change, rule=rule, where=[[float(v) for v in b] for b in where][:40], weight=weight, alt=alt))
    sz = [em(w) for w in ws]
    for fn in (lambda: sizes_and_gaps(add, S, parts, lay), lambda: insets(add, g, S, parts), lambda: type_floor(add, ws, sz), lambda: reading(add, ws), lambda: sentences(add, ws), lambda: links(add, g, parts), lambda: nav(add, S, parts, ws, W, H), lambda: figures(add, g, parts, ws), lambda: colours(add, im, S), lambda: depth(add, im, parts), lambda: cuts(add, S, parts, W, H), lambda: hints(add, parts)):
        fn()
    F.sort(key=lambda f: (f['kind'] == 'good', -f['weight'])); return F
