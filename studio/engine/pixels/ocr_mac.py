"""Every line of text on a picture with its exact box: the text reader of macOS, run on the same machine: nothing is sent. read(image) -> [{t, box px, c}]"""
import io, sys, time
import numpy as np
def read(im):
    import Vision; from Foundation import NSData; from PIL import Image
    W, H = im.size; z = 1.0 if max(W, H) >= 2600 else min(2.0, 2800 / max(W, H)); big = im.convert('RGB') if z == 1 else im.convert('RGB').resize((int(W * z), int(H * z)), Image.LANCZOS); b = io.BytesIO(); big.save(b, 'PNG', compress_level=1); d = NSData.dataWithBytes_length_(b.getvalue(), len(b.getvalue())); o = []
    h = Vision.VNImageRequestHandler.alloc().initWithData_options_(d, None); r = Vision.VNRecognizeTextRequest.alloc().init(); r.setRecognitionLevel_(0); r.setUsesLanguageCorrection_(False); r.setMinimumTextHeight_(0.003); ok, e = h.performRequests_error_([r], None)
    g = np.array(im.convert('L')).astype(int)
    for x in r.results() or []:
        c = x.topCandidates_(1)
        if not c: continue
        q = x.boundingBox(); B = [q.origin.x * W, (1 - q.origin.y - q.size.height) * H, (q.origin.x + q.size.width) * W, (1 - q.origin.y) * H]; o.append(dict(t=str(c[0].string()).strip(), c=round(float(c[0].confidence()), 2), box=tight(g, B)))
    return sorted([q for q in o if q['t']], key=lambda q: (q['box'][1], q['box'][0]))
def tight(g, b, cut=0):
    """the box of the ink itself; cut: share of the height to leave out above and below, where the edge of a button can lie"""
    H, W = g.shape; c = cut * (b[3] - b[1]); b = [b[0] + .4 * c, b[1] + c, b[2] - .4 * c, b[3] - c]
    if cut: x0, y0, x1, y1 = [int(round(v)) for v in (max(0, b[0]), max(0, b[1]), min(W, b[2]), min(H, b[3]))]
    else: x0, y0, x1, y1 = [int(v) for v in (max(0, b[0] - 3), max(0, b[1] - 1), min(W, b[2] + 4), min(H, b[3] + 2))]
    a = g[y0:y1, x0:x1]
    if a.size < 12: return [round(v, 1) for v in b]
    bg = np.median(np.concatenate([a[0], a[-1]])); m = np.abs(a - bg) > max(14, .3 * np.abs(a - bg).max()); ys, xs = np.where(m.sum(1) > 0)[0], np.where(m.sum(0) > 0)[0]
    return [round(v, 1) for v in b] if not len(ys) or not len(xs) else [int(x0 + xs[0]), int(y0 + ys[0]), int(x0 + xs[-1] + 1), int(y0 + ys[-1] + 1)]
