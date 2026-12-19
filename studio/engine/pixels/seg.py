"""The parts of a screen from its pixels: cards, bars, fields, buttons, signs, images. No model. Exact edges.
parts(im, words) -> list of nodes {b:[x0,y0,x1,y1], kind:'box'|'text'|'sign'|'image', kids:[...]}"""
import cv2, numpy as np
A = lambda b: max(0, b[2] - b[0]) * max(0, b[3] - b[1])
def inter(a, b): return max(0, min(a[2], b[2]) - max(a[0], b[0])) * max(0, min(a[3], b[3]) - max(a[1], b[1]))
def iou(a, b): i = inter(a, b); return i / max(1e-6, A(a) + A(b) - i)
def inside(a, b, t=.92): return inter(a, b) >= t * A(a)
_memo = [None, None]     # the last picture and its outlines: edges_of and parse.take read the same picture


def outlines(im):
    if _memo[0] is im:
        return [list(b) for b in _memo[1]]
    out = _outlines(im)
    _memo[0], _memo[1] = im, [list(b) for b in out]
    return out


def _outlines(im):
    """closed outlines and filled areas at several strengths, down to a border two steps from its ground"""
    g = np.array(im.convert('RGB')); h, w = g.shape[:2]; lab = cv2.cvtColor(g, cv2.COLOR_RGB2LAB).astype(np.int16); e = np.zeros((h, w), np.int16)
    for c in range(3):
        d = lab[:, :, c]; dx = np.abs(np.diff(d, axis=1, prepend=d[:, :1])); dy = np.abs(np.diff(d, axis=0, prepend=d[:1])); e = np.maximum(e, np.maximum(dx, dy))
    B = []
    for t in (1, 2, 4, 8, 16, 32):
        m = (e > t).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); cs, hi = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
        for c in cs:
            x, y, a, b = cv2.boundingRect(c)
            if a < 10 or b < 8 or a * b > .96 * w * h: continue
            f = cv2.contourArea(c) / (a * b)
            if f > .86: B.append(([x, y, x + a, y + b], t, f))
    # one box for each thing: near copies are merged, the sharpest one stays
    B.sort(key=lambda q: -q[1]); K = []
    for b, t, f in B:
        if not any(iou(b, k) > .88 for k, _ in K): K.append((b, t))
    return [b for b, _ in K]
def rules_(im):
    """long straight lines that cut the screen (a bar's lower edge, the edge of a menu)"""
    g = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2LAB)[:, :, 0].astype(np.int16); h, w = g.shape; dy = np.abs(np.diff(g, axis=0)) >= 2; dx = np.abs(np.diff(g, axis=1)) >= 2; H = [int(y) for y in np.where(dy.mean(1) > .55)[0]]; V = [int(x) for x in np.where(dx.mean(0) > .55)[0]]; return H, V
