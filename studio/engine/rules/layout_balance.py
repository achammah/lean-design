"""Questions and calculations for the subject "layout, balance and composition" (19 rules).
The small helpers at the top (names with a leading underscore) are shared by the five sibling files of this group.
Code measures; the decision model decides. A limit comes from `limits(rule_id)[name]`, read inside the function."""
from ..tagged import Fact

PX = 1.5                      # a measure from pixels is off by about 1 px: a smaller difference is no fault
CHROME = ("side-nav", "top-bar", "bottom-nav", "status-bar", "toolbar", "floating-button", "site-footer")
CARDS = ("card", "stat", "pricing-card", "profile", "event", "media", "review", "post", "list-item", "alert")


# ---- shared helpers ------------------------------------------------------------------------------------------
def _lim(rid, name):
    """The value that `limits(rid)` holds under `name`: a number, a (least, most) pair, or None when nothing is typed."""
    try:
        from ..overrides import limits
        return limits(rid).get(name)
    except (ImportError, KeyError, AttributeError):
        return None


def _pair(v):
    """A typed limit of the shape (least, most) with None on a side that it does not have, as engine/limits.py gives it: (24.0, None) is at least 24."""
    return isinstance(v, (list, tuple)) and len(v) == 2 and None in v


def _lo(v):
    """The least that a limit asks, or None when it asks none (a limit with only a most)."""
    if v is None: return None
    if _pair(v): return v[0]
    return min(v) if isinstance(v, (list, tuple)) else v


def _hi(v):
    """The most that a limit allows, or None when it allows no most (a limit with only a least)."""
    if v is None: return None
    if _pair(v): return v[1]
    return max(v) if isinstance(v, (list, tuple)) else v


def _n(x):
    """A figure in words: 12, 12.5."""
    if x is None: return "none"
    return str(int(round(x))) if abs(x - round(x)) < 0.05 else ("%.1f" % x)


def _fact(says, limit="", holds=None, at=(), prop="", now=None, want=None, unit=""):
    """at holds only the elements that break the rule: a figure that meets its limit names none."""
    if holds is True: at = ()
    return Fact(says=says[:90], limit=limit, holds=holds, at=list(at)[:12], prop=prop, now=now, want=want, unit=unit)


def _check(rid, name, how, x, unit=""):
    """(limit text, holds) of the figure x against the typed value. how: max, min, exact, range. No value typed: ("", None)."""
    v = _lim(rid, name)
    if v is None: return "", None
    tol = PX if unit == "px" else 0
    u = (" " + unit) if unit and unit != "%" else unit
    lo, hi = _lo(v), _hi(v)
    if how == "max":
        return ("", None) if hi is None else ("at most %s%s" % (_n(hi), u), x <= hi + tol)
    if how == "min":
        return ("", None) if lo is None else ("at least %s%s" % (_n(lo), u), x >= lo - tol)
    if how == "exact":
        return ("", None) if lo is None else (("none" if lo == 0 else "exactly %s%s" % (_n(lo), u)), abs(x - lo) <= tol)
    if lo is None or hi is None:                       # a range with an open side is a max or a min
        return _check(rid, name, "max" if lo is None else "min", x, unit)
    return "%s to %s%s" % (_n(lo), _n(hi), u), lo - tol <= x <= hi + tol


def _want(rid, name, how):
    v = _lim(rid, name)
    if v is None: return None
    return {"max": (None, _hi(v)), "min": (_lo(v), None), "exact": (_lo(v), _lo(v)), "range": (_lo(v), _hi(v))}[how]


def _pl(n, one, many=None):
    """'1 button', '2 buttons'."""
    return "%d %s" % (n, one if n == 1 else (many or one + "s"))


def _area(e): return max(0.0, e.w) * max(0.0, e.h)


def _overlap(a, b):
    """(width, height) of the shared part of two boxes, zeros when they do not touch."""
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])), max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def _cx(e): return (e.box[0] + e.box[2]) / 2
def _cy(e): return (e.box[1] + e.box[3]) / 2


def _ids(es): return [e.id for e in es]


def _cluster(vals, tol=PX):
    """Values that lie within tol of the one before join one group; returns the groups."""
    out = []
    for v in sorted(vals):
        if out and v - out[-1][-1] <= tol: out[-1].append(v)
        else: out.append([v])
    return out


def _is_in(e, p): return e.id.startswith(p.id + ".") or (e.parent == p.id)


def _sets(s, *kinds):
    """The sets of like elements (two or more members) whose members have one of the kinds (all kinds when none)."""
    return [m for m in s.sets().values() if not kinds or m[0].kind in kinds]


def _atoms_in(s, e): return [a for a in s.inside(e.id) if a.level == "atom"]


def _regions(s):
    """The top level parts without the chrome (menus, bars)."""
    return [e for e in s.children("") if e.kind not in CHROME]


def _lum(c):
    c = c.lstrip("#")
    if len(c) == 3: c = "".join(ch * 2 for ch in c)
    try: r, g, b = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    except ValueError: return None
    f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def _contrast(a, b):
    la, lb = _lum(a or ""), _lum(b or "")
    if la is None or lb is None: return None
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def _columns(s):
    """The most parts of content that stand side by side (menus and bars left out; members of one set count once). Returns (n, parts)."""
    c = _regions(s)
    if len(c) <= 1 and c: c = [e for e in s.children(c[0].id) if e.kind not in CHROME] or c
    seen, parts = set(), []
    for e in c:
        if e.like:
            if e.like in seen: continue
            seen.add(e.like)
            same = [m for m in c if m.like == e.like]
            box = (min(m.box[0] for m in same), min(m.box[1] for m in same), max(m.box[2] for m in same), max(m.box[3] for m in same))
            e = type(e)(**{**e.__dict__, "box": box})
        parts.append(e)
    best, at = 0, []
    for p in parts:
        y = _cy(p)
        row = sorted((q for q in parts if q.box[1] <= y <= q.box[3]), key=lambda q: q.box[0])
        lane = []
        for q in row:
            if not lane or q.box[0] >= lane[-1].box[2] - PX: lane.append(q)
        if len(lane) > best: best, at = len(lane), lane
    return best, at


# ---- LAY-1 ---------------------------------------------------------------------------------------------------
def _weight(s, e): return sum(_area(a) for a in _atoms_in(s, e)) or (_area(e) if e.level == "atom" else 0.0)


def facts_lay_1(s):
    out = []
    reg = _regions(s)
    left = [e for e in reg if _cx(e) < s.width / 2]
    right = [e for e in reg if _cx(e) >= s.width / 2]
    wl, wr = sum(_weight(s, e) for e in left), sum(_weight(s, e) for e in right)
    if wl + wr > 0 and left and right:
        heavy, light = (wl, wr) if wl >= wr else (wr, wl)
        ratio = heavy / light if light else 99.0
        lt, ok = _check("LAY-1", "layRegionWeightRatioMax", "max", ratio, "x")
        heavy_side = sorted(left if wl >= wr else right, key=lambda e: -_weight(s, e))
        out.append(_fact("Content on the %s half is %s times the other half" % ("left" if wl >= wr else "right", _n(min(ratio, 99))),
                         lt, ok, _ids(heavy_side[:3]), "add", round(ratio, 1), _want("LAY-1", "layRegionWeightRatioMax", "max"), "x"))
    for m in _sets(s, *CARDS):
        if len(m) < 3: continue
        w = [_weight(s, e) for e in m]
        if max(w) <= 0: continue
        share = 100.0 * min(w) / max(w)
        lo_t = _lo(_lim("LAY-1", "layTileFillMin"))
        lt, ok = _check("LAY-1", "layTileFillMin", "min", share, "%")
        out.append(_fact("Emptiest of %d like tiles holds %s%% of the fullest" % (len(m), _n(share)), lt, ok,
                         [m[w.index(min(w))].id] + [e.id for e in m if e is not m[w.index(min(w))]], "add", round(share), _want("LAY-1", "layTileFillMin", "min"), "%"))
        break
    return out


# ---- LAY-2 ---------------------------------------------------------------------------------------------------
_CENTRE = 0.02    # a block counts as centred on the page axis when its middle is within this share of the width


def facts_lay_2(s):
    out = []
    reg = _regions(s)
    if len(reg) >= 2:
        cen = [e for e in reg if abs(_cx(e) - s.width / 2) <= _CENTRE * s.width]
        out.append(_fact("%d of %d blocks stand centred on the page axis" % (len(cen), len(reg)), "", None, _ids(cen) if len(cen) == len(reg) else [],
                         "align", len(cen), None, "blocks"))
    wl = sum(_weight(s, e) for e in reg if _cx(e) < s.width / 2)
    wr = sum(_weight(s, e) for e in reg if _cx(e) >= s.width / 2)
    if wl + wr > 0:
        out.append(_fact("Content left of the middle line: %d%%, right: %d%%" % (round(100 * wl / (wl + wr)), round(100 * wr / (wl + wr))),
                         "", None, [], "add", round(100 * wl / (wl + wr)), None, "%"))
    return out


# ---- LAY-3 ---------------------------------------------------------------------------------------------------
def _dominant(s):
    t = [e for e in s.texts() if e.ink.size > 0]
    return max(t, key=lambda e: (e.ink.size, _area(e))) if t else None


def facts_lay_3(s):
    d = _dominant(s)
    if d is None or s.width <= 0 or s.height <= 0: return []
    x, y = _cx(d) / s.width, _cy(d) / s.height
    pts = [(a / 3, b / 3) for a in (1, 2) for b in (1, 2)]
    dist = lambda p: ((x - p[0]) ** 2 + (y - p[1]) ** 2) ** 0.5 * 100
    near = min(dist(p) for p in pts)
    mid = ((x - .5) ** 2 + (y - .5) ** 2) ** 0.5 * 100
    return [_fact("Largest text sits %d%% across, %d%% down; %s%% from a thirds point, %s%% from the centre" % (round(100 * x), round(100 * y), _n(near), _n(mid)),
                  "", None, [d.id], "place", "%d%% across, %d%% down" % (round(100 * x), round(100 * y)), ("thirds point",), "")]


# ---- LAY-4 ---------------------------------------------------------------------------------------------------
_NOT_RUNNING = ("button", "button-primary", "icon-button", "input", "select", "field", "label", "tab", "tag", "badge", "link", "title", "name", "value", "column-head", "search-field", "textarea", "caption")


def facts_lay_4(s):
    out = []
    reg = _regions(s)
    if not reg: return out
    x0, x1 = min(e.box[0] for e in reg), max(e.box[2] for e in reg)
    width = x1 - x0
    narrow = [e for e in reg if e.kind in ("form", "text-block", "description-list", "document", "dialog", "empty-state")]
    for e in narrow[:1]:
        lt, ok = _check("LAY-4", "layNaturalWidth", "max", e.w, "px")
        wide = _hi(_lim("LAY-4", "layStretchViewport"))
        if wide is not None and s.width < wide: ok = None if ok is False else ok
        out.append(_fact("%s is %d px wide in a window of %d px" % (e.name or e.kind, round(e.w), round(s.width)), lt, ok, [e.id],
                         "width", round(e.w), _want("LAY-4", "layNaturalWidth", "max"), "px"))
        out[-1].ask = "natural"                        # a fact belongs to the question that it measures (decide.facts_by_question)
    shell = _lim("LAY-4", "layShellWidth")
    if shell is not None:
        gap = (x0 + (s.width - x1)) / 2
        need = min(_lo(shell), s.width)
        ok = width >= need - PX
        out.append(_fact("Content spans %d px of %d; empty band each side about %d px" % (round(width), round(s.width), round(gap)),
                         "at least %s px, or the whole window" % _n(need), ok, _ids(reg), "width", round(width), (need, None), "px"))
        out[-1].ask = "shell"
    # running text only: controls, labels and fields wrap now and then, and a short line in a narrow column is no fault
    long = [e for e in s.texts() if e.ink.lines >= 2 and e.text and e.kind not in _NOT_RUNNING and not any(
        (s.get(e.parent) is not None and s.get(e.parent).kind in _NOT_RUNNING) for _ in (0,))]
    if long:
        per = [(len(e.text) / e.ink.lines, e) for e in long]
        worst = max(per, key=lambda q: q[0])
        lt, ok = _check("LAY-4", "layLineLength", "max", worst[0], "characters")
        out.append(_fact("Longest line of running text: about %d characters" % round(worst[0]), lt, ok, [worst[1].id], "measure", round(worst[0]),
                         _want("LAY-4", "layLineLength", "max"), "characters"))
        out[-1].ask = "line"
    return out


# ---- LAY-5 ---------------------------------------------------------------------------------------------------
def facts_lay_5(s):
    out = []
    blocks = [e for e in s.elements if e.level in ("organism", "molecule") and e.kind not in ("tooltip",)]
    if blocks:
        groups = _cluster([e.box[0] for e in blocks])
        lt, ok = _check("LAY-5", "layGridEdgeValues", "max", len(groups))
        keep = sorted(groups, key=lambda g: -sum(1 for e in blocks if g[0] - PX <= e.box[0] <= g[-1] + PX))[:int(_hi(_lim("LAY-5", "layGridEdgeValues")) or len(groups))]
        odd = [e for e in blocks if not any(g[0] - PX <= e.box[0] <= g[-1] + PX for g in keep)]
        out.append(_fact("%d different left edges across %d blocks" % (len(groups), len(blocks)), lt, ok, _ids(odd), "edge", len(groups),
                         _want("LAY-5", "layGridEdgeValues", "max"), "edges"))
        out[-1].ask = "edges"                          # a fact belongs to the question that it measures: a floating part is not evidence of too many edges
    for m in _sets(s, "list-item", "tab", "menu-item"):
        first = []
        for e in m:
            t = [a for a in _atoms_in(s, e) if a.text]
            if t: first.append(min(t, key=lambda a: a.box[0]))
        if len(first) >= 3:
            spread = max(a.box[0] for a in first) - min(a.box[0] for a in first)
            lt, ok = _check("LAY-5", "layLabelEdgeSpread", "max", spread, "px")
            med = sorted(a.box[0] for a in first)[len(first) // 2]
            out.append(_fact("Labels of %d like lines start %d px apart" % (len(first), round(spread)), lt, ok,
                             [a.id for a in first if abs(a.box[0] - med) > PX], "edge", round(spread), _want("LAY-5", "layLabelEdgeSpread", "max"), "px"))
            out[-1].ask = "labels"
            break
    for m in _sets(s, *CARDS):
        if len(m) < 3: continue
        rows = _cluster([e.box[1] for e in m])
        per = [sum(1 for e in m if abs(e.box[1] - r[0]) <= PX + (r[-1] - r[0])) for r in rows]
        lt, ok = _check("LAY-5", "layTilesPerRow", "max", max(per))
        hs = max(e.h for e in m) - min(e.h for e in m)
        lt2, ok2 = _check("LAY-5", "layTileHeightSpread", "max", hs, "px")
        hi_t = _hi(_lim("LAY-5", "layTilesPerRow"))
        crowded = [e for r, k in zip(rows, per) if hi_t is not None and k > hi_t for e in m if abs(e.box[1] - r[0]) <= PX + (r[-1] - r[0])]
        out.append(_fact("%d like tiles, at most %d in a row" % (len(m), max(per)), lt, ok, _ids(crowded), "count", max(per), _want("LAY-5", "layTilesPerRow", "max"), "tiles"))
        out[-1].ask = "tiles"
        medh = sorted(e.h for e in m)[len(m) // 2]
        out.append(_fact("Heights of the %d tiles differ by %d px" % (len(m), round(hs)), lt2, ok2, [e.id for e in m if abs(e.h - medh) > PX], "height", round(hs), _want("LAY-5", "layTileHeightSpread", "max"), "px"))
        out[-1].ask = "tiles"
        if len(rows) >= 2 and per[-1] == 1 and per[0] > 1:
            out.append(_fact("The last row holds one tile; the rows above hold %d" % per[0], "no lone tile in the last row", False, [e.id for e in m if abs(e.box[1] - rows[-1][0]) <= PX], "count", 1, (per[0], None), "tiles"))
            out[-1].ask = "tiles"
        break
    out += _floating_facts(s)             # last: a fact without a named question is given to a question by its place in the list
    return out


def _floating_facts(s):
    """One fact for each part that floats (engine/rules/floating.py). The tolerance is 0.4 percent of the width; `fact.near` tells a near miss (up to 3 tolerances) from a clear case."""
    from . import floating
    out = []
    tol = floating.TOL * s.width
    for m in floating.measure(s):
        e = s.get(m["id"])
        d = round(m["distance"])
        f = _fact("%s lines up with nothing near it: %d px from the nearest edge" % (e.name or e.kind, d),
                  "within %s px of an edge" % _n(tol), False, [e.id], "edge", d, (0, round(tol, 1)), "px")
        f.ask = "floats"
        f.main = [m["with"]] if m["with"] else []
        f.edge, f.near = m["edge"], m["near"]
        out.append(f)
    return out


# ---- LAY-6 : not still -------------------------------------------------------------------------------------


# ---- LAY-7 ---------------------------------------------------------------------------------------------------
def facts_lay_7(s):
    reg = _regions(s)
    if not reg: return []
    out = [_fact("%d separate parts stand in the frame" % len(reg), "", None, [], "count", len(reg), None, "parts")]
    lone = []
    for e in reg:
        inner = [c for c in s.inside(e.id) if c.level in ("organism", "molecule")]
        if not inner and len(_atoms_in(s, e)) >= 8: lone.append(e)
    if lone:
        out.append(_fact("%d part holds %d items with no inner group" % (len(lone), max(len(_atoms_in(s, e)) for e in lone)), "", None, _ids(lone), "add", len(lone), None, "parts"))
    return out


# ---- LAY-8 ---------------------------------------------------------------------------------------------------
def facts_lay_8(s):
    cards = [e for e in s.elements if e.kind in ("card", "panel", "dialog", "popover", "stat", "pricing-card")]
    if not cards: return []
    bare = [e for e in cards if not (e.border or e.shadow or e.fill)]
    out = [_fact("%d of %d cards have no border, fill or shadow" % (len(bare), len(cards)), "", None, _ids(bare), "fill", len(bare), None, "cards")]
    diffs = []
    for e in cards:
        if not e.fill: continue
        p = s.get(e.parent)
        while p is not None and not p.fill: p = s.get(p.parent)
        if p is not None:
            c = _contrast(e.fill, p.fill)
            if c is not None: diffs.append((c, e))
    if diffs:
        c, e = min(diffs, key=lambda q: q[0])
        out.append(_fact("Weakest card ground against its page: %s to 1" % ("%.2f" % c), "", None, [e.id], "ground", round(c, 2), None, ":1"))
    return out


# ---- LAY-9 ---------------------------------------------------------------------------------------------------
def facts_lay_9(s):
    if not s.elements: return []
    at = [a for a in s.elements if a.level == "atom" and a.kind != "divider"]
    hits = []
    for i, a in enumerate(at):
        for b in at[i + 1:]:
            w, h = _overlap(a.box, b.box)
            if w > PX and h > PX and (a.text or b.text): hits.append((a, b))
    lt, ok = _check("LAY-9", "layOverlapMax", "exact", len(hits))
    out = [_fact("%d pair%s of items lie on top of each other" % (len(hits), "" if len(hits) == 1 else "s"), lt or "none", not hits if ok is None else ok,
                 [x.id for h in hits for x in h], "gap", len(hits), (0, 0), "pairs")]
    out_w = [e for e in s.elements if e.box[2] > s.width + PX or e.box[0] < -PX]
    out.append(_fact("%d item%s run past the side of the screen" % (len(out_w), "" if len(out_w) == 1 else "s"), "none", not out_w, _ids(out_w), "width", len(out_w), (0, 0), "items"))
    return out


# ---- LAY-10 : the model reads the regions from the picture and the names; no figure helps ------------------


# ---- LAY-11 ---------------------------------------------------------------------------------------------------
_FIGURE = ("value", "count", "price", "total", "plot-spark", "plot-bars", "plot-line", "plot-ring", "progress-bar", "progress-ring", "plot-gauge", "delta")


def facts_lay_11(s):
    out = []
    n_min = _lo(_lim("LAY-11", "layPeerCardGridMin")) or 3
    for m in _sets(s, "card", "stat", "pricing-card", "profile", "event"):
        if len(m) < n_min: continue
        same = max(max(e.w for e in m) - min(e.w for e in m), max(e.h for e in m) - min(e.h for e in m)) <= PX
        kinds = [{a.kind for a in _atoms_in(s, e)} for e in m]
        with_fig = [e for e, k in zip(m, kinds) if k & set(_FIGURE)]
        icon_head = [e for e, k in zip(m, kinds) if "icon" in k and not k & set(_FIGURE)]
        out.append(_fact("%d like cards of %s size; %d show a figure, %d are icon, heading and lines" % (len(m), "one" if same else "different", len(with_fig), len(icon_head)),
                         "", None, _ids(icon_head), "kind", len(icon_head), ("list",), "cards"))
        break
    heads = [e for e in s.of("title", "page-header", "section-header") if abs(_cx(e) - s.width / 2) <= _CENTRE * s.width]
    rows = [m for m in _sets(s, "card", "stat", "pricing-card") if len(m) >= 3]
    if heads and rows:
        out.append(_fact("A centred heading stands over a row of %d like cards" % len(rows[0]), "", None, [heads[0].id] + _ids(rows[0]), "align", "centre", ("left",), ""))
    return out


# ---- LAY-12 ---------------------------------------------------------------------------------------------------
def facts_lay_12(s):
    out = []
    bad, worst = [], None
    for im in s.of("image", "media", "video", "illustration"):
        p = s.get(im.parent)
        if p is None: continue
        ins = min(im.box[0] - p.box[0], im.box[1] - p.box[1], p.box[2] - im.box[2], p.box[3] - im.box[3])   # negative: the picture overhangs
        need = _lo(_lim("LAY-12", "layEdgeBleedMin"))
        if need is None: continue
        if -need + PX < ins < need - PX and abs(ins) > PX: bad.append((ins, im))
        if worst is None or abs(ins) < abs(worst[0]): worst = (ins, im)
    if worst is not None:
        ins, im = worst
        lt = "at least %s px of ground, or cut by that much" % _n(_lo(_lim("LAY-12", "layEdgeBleedMin")))
        out.append(_fact("Closest picture %s its frame by %d px" % ("overhangs" if ins < 0 else "stands inside", round(abs(ins))), lt, not bad, [b[1].id for b in bad] or [im.id],
                         "inset", round(ins), (_lo(_lim("LAY-12", "layEdgeBleedMin")), None), "px"))
    return out


# ---- LAY-13 ---------------------------------------------------------------------------------------------------
def facts_lay_13(s):
    if s.device != "phone": return []
    bars = [e for e in s.elements if e.kind in ("bottom-nav", "floating-button", "toolbar", "top-bar", "status-bar", "snackbar", "toast")]
    out = []
    low = [e for e in bars if _cy(e) > s.height / 2]
    if low:
        e = max(low, key=lambda q: q.box[3])
        out.append(_fact("%s ends %d px above the bottom edge" % (e.name or e.kind, round(s.height - e.box[3])), "", None, [e.id], "inset", round(s.height - e.box[3]), None, "px"))
    high = [e for e in bars if _cy(e) <= s.height / 2]
    if high:
        e = min(high, key=lambda q: q.box[1])
        out.append(_fact("%s starts %d px below the top edge" % (e.name or e.kind, round(e.box[1])), "", None, [e.id], "inset", round(e.box[1]), None, "px"))
    return out


# ---- LAY-14 ---------------------------------------------------------------------------------------------------
def facts_lay_14(s):
    out = []
    chips = [e for e in s.elements if e.kind in ("tag", "badge", "chip")]
    if not chips: return out
    cut = [e for e in chips if (e.text.endswith("…") or e.text.endswith("...")) or (e.ink and e.ink.lines > 1)]
    out.append(_fact("%d of %d chips are cut or wrap onto two lines" % (len(cut), len(chips)), "none", not cut, _ids(cut), "words", len(cut), (0, 0), "chips"))
    out_b = []
    for e in chips:
        p = s.get(e.parent)
        if p is not None and (e.box[2] > p.box[2] + PX or e.box[0] < p.box[0] - PX): out_b.append(e)
    out.append(_fact("%d of %d chips run out of their box" % (len(out_b), len(chips)), "none", not out_b, _ids(out_b), "width", len(out_b), (0, 0), "chips"))
    return out


# ---- LAY-15 ---------------------------------------------------------------------------------------------------
def facts_lay_15(s):
    if s.device != "tablet": return []
    n, at = _columns(s)
    lt, ok = _check("LAY-15", "layoutTabletColumns", "min", n)
    return [_fact("The tablet screen holds %d column%s of content" % (n, "" if n == 1 else "s"), lt, ok, _ids(at), "count", n, _want("LAY-15", "layoutTabletColumns", "min"), "columns")]


# ---- LAY-16, 17, 18, 19 -------------------------------------------------------------------------------------
def facts_lay_16(s):
    out = []
    for e in s.of("page-header"):
        top = 100.0 * e.box[1] / s.height if s.height else 0
        lt, ok = _check("LAY-16", "layHeaderTopShare", "max", top, "%")
        out.append(_fact("Page header starts %d%% down the screen" % round(top), lt, ok, [e.id], "place", round(top), _want("LAY-16", "layHeaderTopShare", "max"), "%"))
    return out


def facts_lay_17(s):
    out = []
    for f in s.of("site-footer"):
        under = [e for e in s.elements if e.id != f.id and not e.id.startswith(f.id + ".") and e.box[1] >= f.box[3] - PX]
        out.append(_fact("%d item%s stand under the footer" % (len(under), "" if len(under) == 1 else "s"), "none", not under, _ids(under), "place", len(under), (0, 0), "items"))
    return out


def facts_lay_18(s):
    out = []
    for b in s.of("status-bar"):
        ins = [e for e in s.inside(b.id) if e.level == "atom"]
        txt = [e for e in ins if e.text]
        sig = [e for e in ins if not e.text]
        time_left = all(_cx(e) < s.width / 2 for e in txt[:1]) if txt else None
        sig_right = all(_cx(e) >= s.width / 2 for e in sig) if sig else None
        out.append(_fact("Strip starts %d px from the top; time at %s, signs at %s" % (round(b.box[1]), "the left" if time_left else "other places" if time_left is False else "none",
                         "the right" if sig_right else "other places" if sig_right is False else "none"), "", None, [b.id] + _ids(txt[:1]) + _ids(sig), "place", round(b.box[1]), None, "px"))
    return out


def facts_lay_19(s):
    out = []
    for e in s.of("toolbar"):
        top = 100.0 * e.box[1] / s.height if s.height else 0
        lt, ok = _check("LAY-19", "layToolbarTopShare", "max", top, "%")
        out.append(_fact("Toolbar starts %d%% down the screen" % round(top), lt, ok, [e.id], "place", round(top), _want("LAY-19", "layToolbarTopShare", "max"), "%"))
    return out


def _q(key, q, yes, no): return {"key": key, "q": q, "yes": yes, "no": no}


def _merge(rules, text, say):
    """Adds to each question its change text (name, now, now0, do, done, why) and to each rule its `say`.
    Slots: {n} how many offenders, {at} their names, {now} the figure with its unit, {want} the target with its unit."""
    for (rid, key), (name, now, now0, do, done, why) in text.items():
        a = next(x for x in rules[rid]["ask"] if x["key"] == key)
        a.update(name=name, now=now, now0=now0, do=do, done=done, why=why)
    for rid, s in say.items(): rules[rid]["say"] = s


RULES = {
    "LAY-1": {"seen": "still", "about": (),
              "ask": [_q("weight", "Is the visual weight spread over the screen, with no heavy side facing a nearly empty side?",
                         "Text, figures and pictures are spread so that no side carries several times the weight of the other.",
                         "One side is crowded while the opposite side holds almost nothing, and nothing says that this is on purpose."),
                      _q("tiles", "Do the tiles of one row hold a similar amount of content?",
                         "The tiles of a row are loaded alike; the emptiest one holds most of what the fullest holds.",
                         "One tile of the row is mostly empty beside a full one.")],
              "facts": facts_lay_1, "fix": "Even out the weight of {at}", "kept": "Weight is spread across the screen"},
    "LAY-2": {"seen": "still", "about": (),
              "ask": [_q("mirror", "If you fold the screen at its middle line, does each heavy part have a counterweight on the other side?",
                         "Heavy parts have a part of similar weight opposite, or a smaller counterpoint on the light side.",
                         "A heavy part has nothing opposite and no counterpoint, so the screen leans to one side."),
                      _q("centred", "Is centring kept to one short block, with running content on a few left edges?",
                         "Only a short block is centred; the rest of the content follows left edges.",
                         "Every block is centred on the page axis, so the symmetry is by default and not by choice.")],
              "facts": facts_lay_2, "fix": "Add a counterweight opposite {at}", "kept": "Heavy parts have a counterweight"},
    "LAY-3": {"seen": "still", "about": (),
              "ask": [_q("thirds", "Does the leading element stand on a thirds point, or in the centre with calm space that centres it?",
                         "The leading element sits on a thirds point, or in the centre where its surroundings are even.",
                         "The leading element sits dead centre in uneven space, leaving unbalanced margins with no reason.")],
              "facts": facts_lay_3, "fix": "Move the lead element to a thirds point", "kept": "The lead element has its place"},
    "LAY-4": {"seen": "still", "about": (),
              "ask": [_q("natural", "Does each component keep a width that suits its content, not the full width just because it is there?",
                         "Forms, summaries and text blocks keep a comfortable width and the room around them looks intended.",
                         "A form or summary is stretched across a wide window, with a thin column of content in large gaps."),
                      _q("shell", "Does the app fill the window, with no empty band on both sides?",
                         "The working area fills the window, or caps at the width a page of its kind takes, with no wasted bands.",
                         "The content stands in a narrow column between two empty bands on a wide window."),
                      _q("line", "Are lines of running text a comfortable length?",
                         "Running text holds lines that are easy to follow from end to start.",
                         "Lines of running text are too long or too short to follow.")],
              "facts": facts_lay_4, "fix": "Narrow {at} to the width of its content", "kept": "Components keep a fitting width"},
    "LAY-5": {"seen": "still", "about": (),
              "ask": [_q("edges", "Do the edges of the blocks fall on a few shared lines?",
                         "Block edges land on a small set of repeated left edges, as on a grid.",
                         "Block edges start at many one-off positions, as if placed by eye."),
                      _q("labels", "Do the labels of a list or menu start on one edge, with one gap from icon to label?",
                         "Every label of a list or menu starts on the same edge, and each icon sits in a box of one width.",
                         "Labels start at different edges because the icons differ in width."),
                      _q("tiles", "Do the tiles of a row share one height, with no lone or missing tile?",
                         "A row holds three or four tiles of one height, with no lone tile in the last row.",
                         "Tiles have different heights, or the last row holds one tile or an empty cell."),
                      _q("floats", "Does every part stand on a line with a part near it: a shared edge, the centre line, or a gap of the screen's own spacing?",
                         "Each part shares an edge with a neighbour or with its container, is centred, or sits at a spacing step that the screen uses.",
                         "A part stands where no edge, no centre line and no spacing step of the screen puts it, and nothing says that this is on purpose.")],
              "facts": facts_lay_5, "fix": "Put {at} on one edge", "kept": "Edges fall on few shared lines"},
    "LAY-6": {"seen": "needs the phone and desktop screens", "about": (), "ask": [], "facts": None,
              "fix": "Redraw the phone layout", "kept": "The phone layout is redrawn"},
    "LAY-7": {"seen": "still", "about": (),
              "ask": [_q("zones", "Is the screen divided into zones that each have one clear job?",
                         "Distinct, labelled zones each do one job, and none does everything.",
                         "The screen is one undifferentiated mass, or thin chrome around content with no inner zones.")],
              "facts": facts_lay_7, "fix": "Split {at} into zones with one job each", "kept": "Zones have one job each"},
    "LAY-8": {"seen": "still", "about": ("card", "panel", "dialog", "popover", "stat", "pricing-card"),
              "ask": [_q("ground", "Does the main content stand out from its background, so that it reads as the front?",
                         "Panels and cards detach from the page by an edge, a lighter or darker ground, or a shadow.",
                         "Cards or panels melt into a page of a similar tone, so it is unclear what is in front.")],
              "facts": facts_lay_8, "fix": "Separate {at} from the page", "kept": "Content stands out from its ground"},
    "LAY-9": {"seen": "still", "about": (),
              "ask": [_q("overlap", "Is every text clear of other elements, with nothing hidden or pushed past the screen edge?",
                         "No text lies under another element or runs beyond the edge.",
                         "A badge or label sits on a name, or a part runs past the side of the screen.")],
              "facts": facts_lay_9, "fix": "Clear {at} of overlaps", "kept": "Nothing overlaps or runs out"},
    "LAY-10": {"seen": "still", "about": (),
               "ask": [_q("home", "Does each region hold only what belongs to its job, and does each result have a home?",
                          "Overview, selected detail and outcome each have a region of their own, and nothing is homeless.",
                          "Detail sits in the overview, a result floats in a corner, or two regions do the same job.")],
               "facts": None, "fix": "Move content to the region of its job", "kept": "Each region has its own job"},
    "LAY-11": {"seen": "still", "about": ("card", "stat", "pricing-card", "profile", "event", "title", "page-header", "section-header"),
               "ask": [_q("template", "Do the cards show real figures or things to act on, rather than icon, heading and two lines repeated?",
                          "Each card holds a real figure with its own picture, or is a thing one acts on.",
                          "Three or more equal cards each hold an icon tile, a heading and two grey lines."),
                       _q("reason", "Can the way the screen is divided be explained by its content?",
                          "The division follows the content: tiers, a sequence, a comparison, or one record and its parts.",
                          "A centred heading over equal cards: the division is a template and not a reading of the content.")],
               "facts": facts_lay_11, "fix": "Show {at} as a list or a table", "kept": "The division follows the content"},
    "LAY-12": {"seen": "still", "about": (),
               "ask": [_q("hair", "Is every picture or box either clear of an edge or cut deep enough to read as a bleed?",
                          "Pictures keep ground inside their frame, or are cut well past it.",
                          "A picture overhangs its frame by a few pixels, or a box is cut by a hair at an edge.")],
               "facts": facts_lay_12, "fix": "Set {at} well inside its frame or well past it", "kept": "No box is cut by a hair"},
    "LAY-13": {"seen": "still", "about": ("bottom-nav", "floating-button", "toolbar", "top-bar", "status-bar"),
               "ask": [_q("safe", "On this phone screen, do the fixed bars and buttons stay clear of the notch, the home bar and the rounded corners?",
                          "Fixed bars keep their controls inside the safe area, while their background reaches the edge.",
                          "A bottom bar or button sits under the home indicator, or a control touches a rounded corner.")],
               "facts": facts_lay_13, "fix": "Keep the bars off the home bar", "kept": "Controls stay in the safe area"},
    "LAY-14": {"seen": "still", "about": ("tag", "badge", "tags"),
               "ask": [_q("whole", "Is every tag and badge whole, on one line and inside its box?",
                          "Badges are whole, and a long set shows the first ones with a count of the rest.",
                          "A tag is cut at the edge, wraps onto two lines or runs out of its box.")],
               "facts": facts_lay_14, "fix": "Show {at} whole and fold the rest", "kept": "Tags and badges stay whole"},
    "LAY-15": {"seen": "still", "about": (),
               "ask": [_q("tablet", "On a tablet screen, does the layout hold two columns, side panels or a list beside its detail?",
                          "The tablet screen uses its width with at least two columns or a master and detail.",
                          "The tablet screen shows the phone layout stretched into one column.")],
               "facts": facts_lay_15, "fix": "Put the tablet list beside its detail", "kept": "The tablet uses its width"},
    "LAY-16": {"seen": "still", "about": ("page-header",),
               "ask": [_q("top", "Does the page header stand at the top of the page, under the top bar?",
                          "The page header is the first band of the page, under the top bar.",
                          "The name of the place stands lower on the page, under other content.")],
               "facts": facts_lay_16, "fix": "Move the page header to the top", "kept": "The page header stands at the top"},
    "LAY-17": {"seen": "still", "about": ("site-footer",),
               "ask": [_q("last", "Is the footer the last band of the page, with nothing under it?",
                          "The footer is the last band at the foot of the page.",
                          "Footer links stand in the middle of the page, with content under them.")],
               "facts": facts_lay_17, "fix": "Move the footer to the foot of the page", "kept": "The footer is the last band"},
    "LAY-18": {"seen": "still", "about": ("status-bar",),
               "ask": [_q("strip", "Does the status strip touch the top edge, with the time at the left and the signs at the right?",
                          "Time at the left end, signal and battery at the right end, at the top edge.",
                          "The time is in the middle or at the right, or the signs are at the left.")],
               "facts": facts_lay_18, "fix": "Put the time left and the signs right", "kept": "Time left, signs right"},
    "LAY-19": {"seen": "still", "about": ("toolbar",),
               "ask": [_q("top", "On a screen of a list beside a detail, does the toolbar stand at the top, above both?",
                          "The toolbar stands above the list and the detail, in the top part of the screen.",
                          "The toolbar sits between the list and the detail or lower on the screen.")],
               "facts": facts_lay_19, "fix": "Move the toolbar above the list and the detail", "kept": "The toolbar stands on top"},
}


TEXT = {
    ("LAY-1", "weight"): ("Balance the two sides", "One side holds {now} the content of the other side.", "One side of the screen holds much more than the other.",
                          "Move some of {at} to the thin side, or add content there.", "Both sides hold about the same", "A screen that leans to one side looks unfinished, and the empty side is ignored."),
    ("LAY-1", "tiles"): ("Fill the thin tile", "{at} holds only {now} of the content of the fullest tile.", "One tile of the row holds far less than the others.",
                         "Add the missing content to {at}, or join it to a neighbour tile.", "Tiles of a row hold similar content", "A half empty tile beside a full one looks like something failed to load."),
    ("LAY-2", "mirror"): ("Balance the heavy part", "{now} of the content stands left of the middle line.", "A heavy part has nothing of similar weight on the other side.",
                          "Balance the sides: now {now} of the content is left of the middle. Move a heavy part across.", "Both sides of the middle line weigh alike", "A screen that leans to one side feels unstable and drags the eye away."),
    ("LAY-2", "centred"): ("Align running content left", "{n} blocks stand centred on the page, not one short block.", "Every block stands centred on the page middle.",
                           "Keep one short block centred and align the other {n} blocks to a few left edges.", "Only one short block is centred", "Centred blocks read like a template, and the eye finds no edge to follow."),
    ("LAY-3", "thirds"): ("Move the main element off centre", "{at} stands {now}, not on a thirds point.", "The main element sits in the middle with uneven space around it.",
                          "Move {at} to a point one third in from an edge. Put a smaller part opposite.", "The main element sits on a thirds point", "Dead centre with uneven margins leaves empty room on both sides for no reason."),
    ("LAY-4", "natural"): ("Narrow the stretched panel", "{at} is {now} wide, but its content needs {want} at most.", "A form or summary is stretched across a wide window.",
                           "Set the width of {at} to {want} and centre it in the window.", "The panel keeps the width of its content", "A thin column of content in wide gaps is hard to read and looks lost."),
    ("LAY-4", "shell"): ("Fill the window", "The content spans {now} of the window, with an empty band on each side.", "The content stands in a narrow column between empty bands.",
                         "Widen the working area to {want}, or add a column to use the room.", "The working area fills the window", "Empty bands on a wide window waste room that the work needs."),
    ("LAY-4", "line"): ("Shorten the long lines", "Lines of text run {now} characters at the longest.", "Lines of running text are too long or too short to follow.",
                        "Set the text width so a line holds {want}.", "Lines of text are easy to follow", "Very long lines make the eye lose its place when it jumps to the next line."),
    ("LAY-5", "edges"): ("Line blocks up on few edges", "Blocks start at {now} different left edges. {n} of them sit off the common edges.", "Blocks start at many different left edges.",
                         "Move {at} onto the nearest common left edge.", "Blocks share a few left edges", "Edges placed by eye make a screen look careless and hard to scan."),
    ("LAY-5", "labels"): ("Start the labels on one edge", "{n} labels start off the common edge, up to {now} away.", "Labels of a list start at different edges.",
                          "Give every icon the same box width, so {at} starts on the edge of the others.", "All labels start on one edge", "Labels that start at different places make a list look ragged."),
    ("LAY-5", "tiles"): ("Make the tiles even", "{n} tiles break the row: heights differ by {now}, or a row holds too many.", "Tiles differ in height, or one stands alone in a row.",
                         "Give {at} the same height as the others, and fill the last row.", "Tiles share one height and fill their rows", "Uneven tiles and gaps in a row look broken."),
    ("LAY-5", "floats"): ("Line the floating part up", "In {at}, no part near it lines up with it. The nearest edge of another part is {now} away.", "A part stands where no edge or spacing step of the screen puts it.",
                          "Align the edge of {at} with the edge of the nearest part.", "Every part stands on a line of the screen", "A part that floats free of every edge looks placed by chance."),
    ("LAY-7", "zones"): ("Split the page into zones", "{n} part holds many items with no inner group.", "The screen is one mass with no zones.",
                         "Give each of the {n} crowded parts a header, a body and a footer.", "Each zone has one job", "With no zones, one long text can break the whole screen."),
    ("LAY-8", "ground"): ("Lift the cards off the page", "{n} cards have no edge, fill or shadow, so they melt into the page.", "Cards or panels blend into the page behind them.",
                          "Give {at} a border, a lighter or darker fill, or a soft shadow.", "Cards stand out from the page", "When a card blends into the page, people cannot tell what is in front."),
    ("LAY-9", "overlap"): ("Clear the overlapping text", "{n} items lie on top of each other or run past the screen edge.", "Text lies under another element or past the edge.",
                           "Move {at} apart, or let the name wrap below the badge.", "Nothing overlaps or runs past the edge", "Hidden or overlapped words cannot be read and look broken."),
    ("LAY-10", "home"): ("Give each area one job", "Some content stands in an area that has another job.", "Detail sits in the list area, or a result floats in a corner.",
                         "Move each piece to the area of its job. Choose in the list, inspect beside it, decide below.", "Each area holds one job", "When areas mix jobs, people cannot tell where to look for what they need."),
    ("LAY-11", "template"): ("Replace the repeated cards", "{n} equal cards each hold an icon, a heading and two lines.", "Equal cards repeat an icon, a heading and two lines.",
                            "Show {at} as a list, or put a real figure in each card.", "Cards show real figures or things to act on", "Equal cards with nothing to compare look like a template."),
    ("LAY-11", "reason"): ("Divide the page by its content", "A centred heading stands over a row of {n} equal cards.", "The division follows no reading of the content.",
                           "Split the page the way its content splits, not {n} equal cards under a heading.", "The division follows the content", "A layout that fits any product tells the reader nothing about this one."),
    ("LAY-12", "hair"): ("Set the picture well in or well out", "{at} sticks out of its frame by {now}.", "A picture sticks out of its frame by a few pixels.",
                         "Move the picture {want} inside its frame, or cut it clearly past the edge.", "The picture sits well inside or is cut deep", "A picture off by a hair looks like a mistake."),
    ("LAY-13", "safe"): ("Keep bars off the home bar", "{at} ends {now} from the screen edge, where the phone has its own bar.", "A bar or button sits where the phone has a notch or home bar.",
                         "Pad {at} so its buttons clear the home bar. Let its background reach the edge.", "Buttons clear the notch and home bar", "A button under the home bar is hard to press and looks cut."),
    ("LAY-14", "whole"): ("Keep every tag whole", "{n} tags are cut, wrap, or run out of their box.", "A tag is cut at the edge or runs out of its box.",
                          "Show the first tags whole and a count for the rest, like +9. Cut the name, not {at}.", "Every tag is whole on one line", "A cut tag hides what it says."),
    ("LAY-15", "tablet"): ("Use the tablet width", "The tablet screen holds {now} column of content.", "The tablet shows the phone layout stretched.",
                           "Put the list beside its detail, so the screen holds {want} columns.", "The tablet screen holds two columns", "One stretched column wastes the tablet and hides the detail."),
    ("LAY-16", "top"): ("Move the page header to the top", "{at} starts {now} down the screen.", "The name of the page stands lower than the top.",
                        "Put {at} as the first band under the top bar.", "The page header is the first band", "People look at the top to learn where they are."),
    ("LAY-17", "last"): ("Move the footer to the bottom", "{n} items stand under the footer.", "Content stands under the footer.",
                         "Put {at} above the footer, so the footer is the last band.", "Nothing stands under the footer", "Links in the middle of a page break the order people expect."),
    ("LAY-18", "strip"): ("Set the time left and signs right", "The status strip puts the time or the signs in the wrong place.", "The time or the signs stand in the wrong place.",
                          "Put the time at the left end and the signs at the right end.", "Time at the left, signs at the right", "A strip that differs from the phone looks fake and confusing."),
    ("LAY-19", "top"): ("Put the toolbar above both", "{at} starts {now} down the screen.", "The toolbar sits between the list and the detail.",
                        "Move {at} above the list and the detail.", "The toolbar stands on top of both", "A toolbar in the middle hides which part it acts on."),
}

SAY = {
    "LAY-1": "Both sides of the screen carry about the same amount of content.",
    "LAY-2": "Each heavy part has a part of similar weight opposite it, and running text aligns left.",
    "LAY-3": "The main number sits a third of the way in, not dead centre.",
    "LAY-4": "A form keeps the width its content needs, and the app fills the window.",
    "LAY-5": "Blocks line up on a few shared left edges.",
    "LAY-7": "A screen is built from zones, and each zone has one job.",
    "LAY-8": "A card stands out from the page behind it.",
    "LAY-9": "No text lies under another element or runs past the screen edge.",
    "LAY-10": "Each area of the screen holds one job, and each result has its place.",
    "LAY-11": "A screen is divided the way its content divides, not into equal cards.",
    "LAY-12": "A picture sits well inside its frame, or is cut deep.",
    "LAY-13": "On a phone, bars and buttons stay clear of the notch and the home bar.",
    "LAY-14": "Every tag stays whole on one line and inside its box.",
    "LAY-15": "On a tablet, the screen holds two columns, not one stretched column.",
    "LAY-16": "The page header is the first band of the page, under the top bar.",
    "LAY-17": "The footer is the last band of the page.",
    "LAY-18": "In the status strip the time stands at the left and the signs at the right.",
    "LAY-19": "On a list beside a detail, the toolbar stands above both.",
}
_merge(RULES, TEXT, SAY)

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'LAY-6': 'On a phone a big headline shrinks much more than small text.',
}.items():
    RULES[_id]["say"] = _say

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('LAY-10', 'home'), ('LAY-18', 'strip')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False

for _sid, _skey in [('LAY-1', 'weight')]:  # no value or named part to give: the change stays possible
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
