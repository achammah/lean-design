"""A screen taken apart: exact frames from the pixels, exact words from the text reader, names from Gemini Decision 2.
steps(im) yields events while it works: {'words': [...]}, {'boxes': [...]}, {'parts': [...]}, {'name': ...}; see read2.py for the whole check."""
import os, re, threading
import cv2, numpy as np
from . import seg, ocr_mac as ocr
from .seg import A, inter, iou, inside
_lock = threading.Lock(); _eng = [None]


REC_BATCH = 1      # each line alone: a batch pads its lines to the widest one (on one slice 1.1 s alone, 2.0 s in batches of 6)


def threads_per_session():
    """Threads of one ONNX session: the processors this reading may count on (cgroup limit, OMP_NUM_THREADS), the session's pool is shared by the slices read at the same time.
    STUDIO_ORT_THREADS overrides; 0 leaves the choice to ONNX Runtime (every processor of the machine)."""
    from .. import tall
    try:
        return max(0, int(os.environ["STUDIO_ORT_THREADS"]))
    except (KeyError, ValueError):
        return tall.cpus()


def engine_params():
    params = {'Global.log_level': 'error'}
    n = threads_per_session()
    if n:
        params['EngineConfig.onnxruntime.intra_op_num_threads'] = n
        params['EngineConfig.onnxruntime.inter_op_num_threads'] = 1
    params['Rec.rec_batch_num'] = REC_BATCH
    return params


def engine():
    with _lock:
        if _eng[0] is None:
            from rapidocr import RapidOCR
            _eng[0] = RapidOCR(params=engine_params())
    return _eng[0]


CJK = re.compile(r'[　-鿿가-힯＀-￯]')


def words(im):
    """every line of text, spelled right, with the box of its ink"""
    g = np.array(im.convert('RGB')); gray = cv2.cvtColor(g, cv2.COLOR_RGB2GRAY).astype(int); W, H = im.size; r = engine()(g[:, :, ::-1].copy()); o = []
    if r is None or r.txts is None: return []
    many = sum(bool(CJK.search(t)) for t in r.txts) > .2 * len(r.txts)
    for t, b, s in zip(r.txts, r.boxes, r.scores):
        t = t.strip(); q = [float(b[:, 0].min()), float(b[:, 1].min()), float(b[:, 0].max()), float(b[:, 1].max())]
        if s < .55 or not re.search(r'[^\W_]', t) and len(t) < 3: continue
        if CJK.search(t) and not many: t = CJK.sub('', t).strip()
        if len(t) < 2 and not t.isdigit(): continue
        if len(t) > 9 and len(set(t.lower())) < .34 * min(len(t), 24): continue   # a pattern, no words
        k = ocr.tight(gray, q, .13); o.append(dict(t=t, c=round(float(s), 2), box=[float(v) for v in k]))
    return sorted(o, key=lambda q: (q['box'][1], q['box'][0]))


def signs(im, taken):
    """small marks that are no words: icons, dots, three points"""
    g = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2LAB); L = g[:, :, 0]; H, W = L.shape; bl = cv2.medianBlur(L, 41 if min(H, W) > 400 else 21); m = (cv2.absdiff(L, bl) > 22).astype(np.uint8); k = max(3, int(round(max(W, H) / 420))); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((k, k), np.uint8)); n, _, st, _ = cv2.connectedComponentsWithStats(m, 8); o = []; lo, hi = max(6, max(W, H) / 260), max(W, H) / 26
    for x, y, a, b, ar in st[1:]:
        if not (lo <= max(a, b) <= hi and min(a, b) >= lo / 4): continue
        q = [int(x), int(y), int(x + a), int(y + b)]
        if any(inter(q, t) > .35 * A(q) for t in taken): continue
        o.append(q)
    return o


def stacks(B, tol):
    """pieces that lie edge on edge with the same left and right side are one thing (a card and its foot)"""
    o = []
    for i, a in enumerate(B):
        for b in B:
            if a is b or b[1] < a[1]: continue
            if abs(a[0] - b[0]) <= tol and abs(a[2] - b[2]) <= tol and -tol <= b[1] - a[3] <= tol and (b[3] - b[1]) < 3 * (a[3] - a[1]): o.append([min(a[0], b[0]), a[1], max(a[2], b[2]), b[3]])
    return o


def uniq(B, t=.86):
    o = []
    for b in B:
        if not any(iou(b, k) > t for k in o): o.append(b)
    return o


def sets(B, W, H):
    """boxes of one size that stand in rows or columns: the same thing again and again"""
    left = sorted(B, key=lambda b: -A(b)); o = []
    while left:
        a = left.pop(0); w, h = a[2] - a[0], a[3] - a[1]
        g = [a] + [b for b in left if abs(b[2] - b[0] - w) <= max(4, .05 * w) and abs(b[3] - b[1] - h) <= max(4, .08 * h)]; keep = [a]
        for b in g[1:]:
            if any(inter(b, k) > .05 * A(b) for k in keep): continue
            if any(abs(b[0] - k[0]) <= max(4, .03 * w) or abs(b[1] - k[1]) <= max(4, .05 * h) for k in keep): keep.append(b)
        if len(keep) >= 2: left = [b for b in left if b not in keep]
        o.append(sorted(keep, key=lambda b: (round(b[1] / max(8, .5 * h)), b[0])))
    return o


def group(L, gx, gy):
    """leaves that stand close together"""
    p = list(range(len(L)))
    def f(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for i, a in enumerate(L):
        for j in range(i + 1, len(L)):
            b = L[j]
            if max(a[0], b[0]) - min(a[2], b[2]) <= gx and max(a[1], b[1]) - min(a[3], b[3]) <= gy: p[f(j)] = f(i)
    G = {}
    for i, b in enumerate(L): G.setdefault(f(i), []).append(b)
    return [(union(g), g) for g in G.values()]


def union(B): return [min(b[0] for b in B), min(b[1] for b in B), max(b[2] for b in B), max(b[3] for b in B)]


def bars(im, leaves, T_=(), boxes_=()):
    """the strips at the edges that long lines or a change of ground cut off: the menu, the head, the foot"""
    g = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2LAB).astype(np.int16); H, W = g.shape[:2]; o = []; dx = np.abs(np.diff(g, axis=1)).max(2) >= 2; dy = np.abs(np.diff(g, axis=0)).max(2) >= 2
    def lines(m, n, share):
        v = m.mean(0) if n == 'v' else m.mean(1); I = np.where(v > share)[0]; K = []
        for i in I:
            if K and i - K[-1][-1] <= 3: K[-1].append(int(i))
            else: K.append([int(i)])
        return [int(np.median(k)) for k in K]
    V = lines(dx[int(.15 * H):int(.9 * H)], 'v', .72); x0 = 0
    for x in V:
        if x < .012 * W or x > .34 * W: x0 = x if x < .012 * W else x0; continue
        L = [l for l in leaves if l[0] >= x0 - 2 and l[2] <= x + 2]
        if len(L) >= 4 and x - x0 > .02 * W: o.append(('left', [x0, min(l[1] for l in L) - 4, x, max(l[3] for l in L) + 4])); break
    xr = W
    for x in reversed(V):
        if x > .988 * W: xr = x; continue
        if x < .66 * W: break
        L = [l for l in leaves if l[0] >= x - 2 and l[2] <= xr + 2]
        if len(L) >= 4: o.append(('right', [x, min(l[1] for l in L) - 4, xr, max(l[3] for l in L) + 4])); break
    lx = o[0][1][2] if o and o[0][0] == 'left' else 0; U = lines(dy[:, lx:], 'h', .62); y0 = 0
    for y in U:
        if y > .22 * H: break
        L = [l for l in leaves if l[1] >= y0 - 2 and l[3] <= y + 2 and l[0] >= lx - 2]
        if len(L) >= 1 and .02 * H < y - y0 < .13 * H and any(l in T_ for l in L) and not any(b[1] < y - 4 < b[3] - 8 and b[1] > y0 - 4 for b in boxes_): o.append(('top', [max(lx, min(l[0] for l in L) - 8) if len(L) < 2 else lx, y0, W, y]))
        y0 = y
    return o


def take(im, ws):
    """words + pixels -> dict(words, images, signs, boxes, sets, bars, groups)"""
    W, H = im.size; tol = max(3, W // 500); T = [w['box'] for w in ws]; R = seg.outlines(im); g = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2LAB)
    def glyph(b): return any(inter(b, t) > .8 * A(b) and (b[3] - b[1]) <= 1.7 * (t[3] - t[1]) and (b[2] - b[0]) <= 1.12 * (t[2] - t[0]) + 4 for t in T)
    R = [b for b in R if not glyph(b)]; S = [b for b in stacks(R, tol) if A(b) < .6 * W * H]; R = uniq(sorted(S, key=lambda b: -A(b)) + R)
    hold = lambda b: [w for w in ws if inside(w['box'], b, .85)]; img, box = [], []
    for b in R:
        c = g[b[1]:b[3], b[0]:b[2]]; w, h = b[2] - b[0], b[3] - b[1]
        if c.size == 0 or max(w / h, h / w) > 60: continue
        tex = float(np.abs(np.diff(c[:, :, 0].astype(np.int16), axis=1)).mean() + np.abs(np.diff(c[:, :, 0].astype(np.int16), axis=0)).mean()); n = hold(b); cover = sum(inter(q['box'], b) for q in n) / max(1, A(b))
        uniqc = len(np.unique((c[::max(1, h // 40), ::max(1, w // 40)] // 12).reshape(-1, 3), axis=0))
        if tex > 4.5 and uniqc > 26 and cover < .12 and w > 12 and h > 12 and w / h < 6 and len(n) <= 1: img.append(b)
        else: box.append(b)
    img = [b for b in img if not any(k is not b and inside(b, k) for k in img)]
    box = [b for b in box if not any(inside(b, k, .9) for k in img)]
    # an outline without any content in it is no part, unless it can be a field, a button, a switch
    sg = [q for q in signs(im, T + img) if not any(inside(q, b) and A(b) < 3 * A(q) for b in [])]; leaves = T + img + sg
    box = [b for b in box if any(inside(l, b, .8) for l in leaves)]
    def twin(b):
        K = [k for k in box if k is not b and inside(k, b, .95) and abs((k[2] - k[0]) - (b[2] - b[0])) <= 3 * tol and .3 < (k[3] - k[1]) / (b[3] - b[1]) < .52]
        return any(abs((a[3] - a[1]) - (c[3] - c[1])) <= 3 * tol and a[3] <= c[1] + tol for a in K for c in K if a is not c)
    box = [b for b in box if not twin(b)]
    sg = [q for q in sg if not any(inter(q, b) > .9 * A(b) for b in box)]
    BR = bars(im, leaves, T, [b for b in box if (b[3] - b[1]) > .05 * H]); inbar = lambda b: any(inside(b, k, .9) for _, k in BR)
    two = [b for b in box if sum(inside(l, b, .8) for l in leaves) >= 2 and A(b) < .55 * W * H and (b[2] - b[0]) > .05 * W and (b[3] - b[1]) > .025 * H]
    ST = sets(two, W, H); cards = [b for s in ST for b in s]
    free = [l for l in leaves if not any(inside(l, b, .8) for b in cards) and not inbar(l)]
    GR = [(u, k) for u, k in group(free, .022 * W, .016 * H) if len(k) >= 2 or (k[0] in T and (k[0][3] - k[0][1]) > .014 * H)]
    return dict(W=W, H=H, words=ws, images=img, signs=sg, boxes=box, sets=ST, bars=BR, groups=GR)


