"""Subject: data and money legibility (DATA-1 to DATA-17). Questions and calculations; no verdict from code.
Also holds the small helpers that the other six files of this group import (navigation, feedback, errors, diagrams, generated, accessibility)."""
import re

from ..tagged import Fact

TOL = 1.0  # a measure from pixels is off by about 1 px: a difference of 1 px is never a fault
FIGURE = ("value", "price", "total", "count", "delta")


# ---------------------------------------------------------------- helpers shared by the group
def lim(rule, name):
    """One value that a rule cites, from engine/limits.py: (least, most) with None on an open side; a longer tuple for a set; None when the rule does not cite it."""
    from ..overrides import limits  # the studio's limits (engine/limits.py), with a signed-in person's own figures during their reading
    try:
        v = limits(rule)[name]
    except (KeyError, TypeError):
        return None
    if isinstance(v, (int, float)):
        return (v, v)
    if isinstance(v, (list, tuple)):
        v = tuple(v)
        return (v[0], v[0]) if len(v) == 1 else v
    return None


def lo(v):
    return v[0] if v else None


def hi(v):
    return v[1] if v and len(v) == 2 else None


def say(v, unit=""):
    if isinstance(v, float) and v == int(v):
        v = int(v)
    elif isinstance(v, float):
        v = round(v, 1)
    return ("%s %s" % (v, unit)).strip()


def bound(v, unit="", kind=None):
    """'at least 12 px', 'at most 5', '4 to 5 ticks' from a value of limits(); '' when the value is missing."""
    if not v or len(v) != 2 or (v[0] is None and v[1] is None):
        return ""
    if v[0] is None:
        return "at most " + say(v[1], unit)
    if v[1] is None:
        return "at least " + say(v[0], unit)
    return say(v[0], unit) if v[0] == v[1] else "%s to %s" % (say(v[0]), say(v[1], unit))


def meets(x, v, kind=None):
    """Does x meet a value of limits(); None when there is none."""
    if v is None or x is None or len(v) != 2:
        return None
    return (v[0] is None or x >= v[0]) and (v[1] is None or x <= v[1])


def fact(says, limit="", holds=None, at=(), prop="", now=None, want=None, unit=""):
    return Fact(says=says[:90], limit=limit, holds=holds, at=list(dict.fromkeys(at))[:12], prop=prop, now=now, want=want, unit=unit)


def ids(els):
    return [e.id for e in els]


def Q(key, q, yes, no, name="", now="", now0="", do="", done="", why=""):
    """One question. name: the act and the thing; now / now0: what stands on this screen (with / without a measure);
    do: the change; done: what one sees when it is right; why: what it costs the person who uses the screen."""
    return {"key": key, "q": q, "yes": yes, "no": no, "name": name, "now": now, "now0": now0, "do": do, "done": done, "why": why}


def entry(about, ask, facts, fix, kept, say="", tags=None):
    def on_screen(s):
        out = facts(s) if s.elements else []  # an empty screen has nothing to measure
        for f in out:  # each fact names the question it belongs to: the first tag found in its words
            for part, key in (tags or {}).items():
                if part in f.says:
                    f.ask = key
                    break
        return out

    return {"seen": "still", "about": tuple(about), "say": say, "ask": ask, "facts": on_screen, "fix": fix, "kept": kept}


def far(reason, fix, kept, about=()):
    """A rule that one still picture cannot show: the reason (3 to 8 words) and no question."""
    return {"seen": reason, "about": tuple(about), "ask": [], "facts": None, "fix": fix, "kept": kept}


# ---------------------------------------------------------------- reading numbers and places
_NUM = re.compile(r"[-−]?\d[\d,.  ]*\d|[-−]?\d")


def num(text):
    """The first number of a text as a float ('€1,234.50' -> 1234.5, '12K' -> 12000), or None."""
    m = _NUM.search(text or "")
    if not m:
        return None
    s = m.group(0).replace(" ", "").replace(" ", "").replace("−", "-")
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif "," in s:
        s = s.replace(",", "") if len(s.split(",")[-1]) == 3 else s.replace(",", ".")
    elif s.count(".") > 1:
        s = s.replace(".", "")
    try:
        v = float(s)
    except ValueError:
        return None
    return v * {"K": 1e3, "M": 1e6, "B": 1e9}.get((text[m.end():m.end() + 1] or "").upper(), 1)


def decimals(text):
    """How many digits stand after the decimal mark of the first number (a comma before exactly three digits is a thousands mark)."""
    m = _NUM.search(text or "")
    if not m:
        return None
    s = m.group(0)
    if "." in s and "," in s:
        return len(s[max(s.rfind("."), s.rfind(",")) + 1:])
    if "," in s:
        tail = s.rsplit(",", 1)[1]
        return 0 if len(tail) == 3 or s.count(",") > 1 else len(tail)
    if "." in s and s.count(".") == 1:
        return len(s.split(".")[1])
    return 0


def last(e):
    return e.id.rsplit(".", 1)[-1]


def column_key(e):
    return last(e)  # the column is the position in the row: value-2 of every line


def inside_of(s, e):
    return s.inside(e.id)


def within(e, box, slack=0.0):
    return e.box[0] >= box[0] - slack and e.box[1] >= box[1] - slack and e.box[2] <= box[2] + slack and e.box[3] <= box[3] + slack


def area(e):
    return max(0.0, e.w) * max(0.0, e.h)


def figures_in(s, scope=None):
    els = s.inside(scope.id) if scope is not None else s.elements
    return [e for e in els if e.kind in FIGURE and e.text and num(e.text) is not None]


def size_of(e):
    return e.ink.size if e.ink else 0.0


def hue_sat(colour):
    """(hue 0 to 360, saturation 0 to 1) of '#rrggbb'; None when it is no colour."""
    c = (colour or "").strip().split(" ")[0]
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", c):
        return None
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    mx, mn = max(r, g, b), min(r, g, b)
    d = mx - mn
    if d == 0:
        return 0.0, 0.0
    h = ((g - b) / d % 6) if mx == r else ((b - r) / d + 2) if mx == g else ((r - g) / d + 4)
    return h * 60, d / (1 - abs(mx + mn - 1)) if 0 < mx + mn < 2 else 0.0


def grey_of(colour):
    """Luminance 0 to 1 of '#rrggbb' (what a grayscale copy shows); None when it is no colour."""
    c = (colour or "").strip().split(" ")[0]
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", c):
        return None
    r, g, b = (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


MARKS = ("dot", "flag", "badge", "tag", "plot-dots")


def colour_only_marks(s, scope=None):
    """Status marks that carry no word and no icon beside them (same parent): the colour alone tells them apart.
    Returns (marks_with_colour_only, all_marks)."""
    els = s.inside(scope.id) if scope is not None else s.elements
    allm = [e for e in els if e.kind in MARKS]
    only = []
    for m in allm:
        if m.text.strip():
            continue
        kin = [e for e in s.elements if e.parent == m.parent and e is not m]
        if any((e.text.strip() and e.kind not in MARKS) or e.kind == "icon" for e in kin):
            continue
        if any(e.kind == "icon" for e in s.inside(m.id)):
            continue
        only.append(m)
    return only, allm


def colour_only_fact(s, rule, scope=None):
    only, allm = colour_only_marks(s, scope)
    if not allm:
        return []
    return [fact("Marks told by colour alone: %d of %d" % (len(only), len(allm)), "each mark also has an icon or a word",
                 not only, ids(only), "icon", "colour only" if only else "colour and word", ("icon or word",), "marks")]


def spread(vals):
    return (max(vals) - min(vals)) if vals else 0.0


# ================================================================ DATA-1
def facts_data_1(s):
    out = []
    need = lo(lim("DATA-1", "dataOutlierTableMinValues"))
    for T in s.of("table", "list"):
        cols = {}
        for e in figures_in(s, T):
            cols.setdefault(column_key(e), []).append(e)
        for key, els in cols.items():
            if need is not None and len(els) < need:
                continue
            styles = {((e.ink.weight, e.ink.colour) if e.ink else (0, "")) for e in els}
            weights = sorted({e.ink.weight for e in els if e.ink})
            colours = {e.ink.colour for e in els if e.ink}
            out.append(fact("%d values in one column, %d look%s: weight %s, %d colour%s" % (len(els), len(styles), "" if len(styles) > 1 else "s", "/".join(map(str, weights)) or "?", len(colours), "" if len(colours) == 1 else "s"),
                            "", None, [T.id], "weight", len(styles), None, "looks"))
            break
        cells = [e for e in s.inside(T.id) if e.fill and e.kind == "cell"]  # a chip or a dot inside a cell is no cell fill
        if cells:
            fills = {e.fill for e in cells}
            out.append(fact("%d cells with a fill, %d different fills" % (len(cells), len(fills)), "no fills on the cells", False, ids(cells), "fill", len(fills), (None, 0), "fills"))
    return out


# ================================================================ DATA-2
def facts_data_2(s):
    out = []
    for R in s.of("stat-row", "card-grid", "section", "panel"):
        figs = [e for e in figures_in(s, R) if e.ink]
        if len(figs) < 3:
            continue
        figs.sort(key=lambda e: (-size_of(e), -e.ink.weight, -e.ink.contrast))
        a, b = figs[0], figs[1]
        lead = size_of(a) - size_of(b) > TOL or (abs(size_of(a) - size_of(b)) <= TOL and a.ink.weight > b.ink.weight)
        tied = [e for e in figs if abs(size_of(e) - size_of(a)) <= TOL and e.ink.weight == a.ink.weight]
        f0 = fact("Largest figure %s px, next %s px" % (say(size_of(a)), say(size_of(b))), "larger than every other figure", lead, ids([e for e in tied if e is not a] if not lead else figs[1:2]), "size", size_of(a), (size_of(b) + 2 * TOL, None), "px")
        f0.main = [a.id]  # the figure that stays the largest
        out.append(f0)
        break
    pairs = [e for e in s.elements if e.level == "atom" and re.match(r"^[^:\n]{1,30}:\s*\S", e.text or "")]
    need = lo(lim("DATA-2", "dataLabelValueRunMax"))
    if pairs:
        weights = {e.ink.weight for e in pairs if e.ink}
        out.append(fact("%d 'Label: value' fields at %s weight" % (len(pairs), "one" if len(weights) <= 1 else "several"), "fewer than %s at equal weight" % say(need) if need is not None else "",
                        None if need is None else not (len(pairs) >= need and len(weights) <= 1), ids(pairs), "weight"))
    bare = []
    for t in s.of("stat"):
        kids = {e.kind for e in s.inside(t.id)}
        if kids & {"value", "price", "total"} and not kids & {"delta", "compare", "plot-spark", "plot-line", "plot-bars", "unit"} and len(kids & {"value", "label", "title", "name", "caption"}) >= 1:
            bare.append(t)
    run = None  # no value of the rule counts the tiles in a row: the figure goes without a limit
    if s.of("stat"):
        out.append(fact("%d of %d tiles hold a number and a label only" % (len(bare), len(s.of("stat"))), "fewer than %s in a row" % say(run) if run is not None else "",
                        None if run is None else len(bare) < run, ids(bare), "add", len(bare), ("comparison",)))
    return out


# ================================================================ DATA-3
def facts_data_3(s):
    out = []
    lone = []
    for t in s.of("stat"):
        kids = {e.kind for e in s.inside(t.id)}
        if kids & {"value", "price", "total", "count"} and not kids & {"delta", "compare", "plot-spark", "plot-line", "plot-bars", "plot-area"}:
            lone.append(t)
    stats = s.of("stat")
    if stats:
        out.append(fact("%d of %d figures stand with nothing to compare" % (len(lone), len(stats)), "each figure has a comparison", not lone, ids(lone), "add", len(lone), ("comparison",)))
    sp = s.of("plot-spark")
    rng = lim("DATA-3", "dataSparklineHeight")
    if sp:
        bad = [e for e in sp if rng and (e.h < rng[0] - TOL or e.h > rng[1] + TOL)]
        hs = [e.h for e in sp]
        out.append(fact("%d sparklines, %s to %s px tall" % (len(sp), say(min(hs)), say(max(hs))), bound(rng, "px"), None if not rng else not bad,
                        ids(bad or sp), "height", max(hs, key=lambda h: abs(h - (rng[0] + rng[1]) / 2)) if rng else min(hs), rng, "px"))
    cmp_ = s.of("compare", "delta")
    cap = hi(lim("DATA-3", "dataHeadlineComparisonWords"))
    if cmp_ and cap is not None:
        words = lambda e: max(len([w for w in (e.text or "").replace("\u25b2", " ").replace("\u25bc", " ").split() if w.lower() != "vs"]) - 1, 0)  # words after the figure
        long_ = [e for e in cmp_ if words(e) > cap]
        out.append(fact("%d comparison lines, longest %d words after the figure" % (len(cmp_), max(words(e) for e in cmp_)), "at most %s words after the figure" % say(cap), not long_, ids(long_), "words", max(words(e) for e in cmp_), (None, cap)))
    return out


# ================================================================ DATA-4
def facts_data_4(s):
    out = []
    charts = s.of("chart")
    legends = [e for e in s.of("legend", "legend-block") if any(within(e, c.box, TOL) for c in charts)]
    if charts:
        out.append(fact("%d charts, %d keys that name the series" % (len(charts), len(legends)), "labels on the marks", not legends, ids(legends), "remove", len(legends), (None, 0), "keys"))
    bare = []
    for e in s.of("plot-ring", "plot-gauge", "progress-ring", "progress-bar"):
        near = [k for k in s.elements if k.parent == e.parent and k is not e and k.kind in FIGURE + ("label", "caption", "unit") and num(k.text) is not None]
        inner = [k for k in s.inside(e.id) if num(k.text) is not None]
        if not near and not inner and num(e.text) is None:
            bare.append(e)
    allm = s.of("plot-ring", "plot-gauge", "progress-ring", "progress-bar")
    if allm:
        out.append(fact("%d of %d rings and bars have no number beside them" % (len(bare), len(allm)), "each has its numeral", not bare, ids(bare), "add", len(bare), ("numeral",)))
    words = [e for e in s.elements if e.level == "atom" and re.search(r"\b(as of|updated|ago|refresh|net of|incl|excl|before tax|after tax|VAT|live)\b", e.text or "", re.I)]
    money = [e for e in s.elements if e.level == "atom" and re.search(r"[€$£¥]|\b(EUR|USD|GBP)\b", e.text or "")]
    if money or words:  # only a screen with money or live data owes a basis or an age
        out.append(fact("%d lines tell the basis or the age of the data" % len(words), "once on the screen", bool(words), ids(words), "add", len(words), ("basis",)))
    unnamed = [c for c in charts if not any(within(e, c.box, 40) for e in s.of("caption", "legend"))]
    if charts:
        out.append(fact("%d of %d charts have no line that names one mark" % (len(unnamed), len(charts)), "each chart names its marks", not unnamed, ids(unnamed), "add", len(unnamed), ("words",)))
    return out


# ================================================================ DATA-5
def facts_data_5(s):
    out = []
    need = lo(lim("DATA-5", "dataSortTableMinRows"))
    for T in s.of("table", "list"):
        rows = [e for e in s.inside(T.id) if e.kind == "list-item" or last(e).startswith(("line", "row"))]
        if need is not None and len(rows) < need:
            continue
        cols = {}
        for e in figures_in(s, T):
            cols.setdefault(column_key(e), []).append(e)
        best = None
        for key, els in cols.items():
            v = [num(e.text) for e in sorted(els, key=lambda e: e.box[1])]
            if len(v) >= 3:
                up = all(a <= b for a, b in zip(v, v[1:]))
                down = all(a >= b for a, b in zip(v, v[1:]))
                best = best or (key, "ascending" if up and not down else "descending" if down else "mixed", els)
                if up or down:
                    best = (key, "ascending" if up and not down else "descending", els)
                    break
        heads = [e for e in s.inside(T.id) if e.kind == "column-head"]
        marked = [h for h in heads if any(k.kind in ("chevron", "icon") for k in s.inside(h.id)) or re.search(r"[▲▼↑↓]", h.text or "")]
        if best:
            out.append(fact("%d rows; first figure column runs %s" % (len(rows), best[1]), "", None, ids(best[2]), "order", best[1], ("descending", "ascending")))
        if heads:
            out.append(fact("%d of %d column heads show a sort mark" % (len(marked), len(heads)), "a sort mark on the main figure", bool(marked), ids(heads) if not marked else ids(marked), "add", len(marked), ("sort mark",)))
        break
    return out


# ================================================================ DATA-6
def facts_data_6(s):
    out = []
    for c in s.of("chart", "map", "plot-line", "plot-bars", "plot-area"):
        if c.kind in ("plot-line", "plot-bars", "plot-area") and any(c.id.startswith(o.id + ".") for o in s.of("chart", "map")):
            continue
        texts = [e for e in s.inside(c.id) if e.text and num(e.text) is not None and e.kind not in ("axis-x", "axis-y", "axis-right", "legend", "title")]
        marks = [e for e in s.inside(c.id) if e.kind.startswith("plot-") or e.kind in ("dot", "bar")]
        out.append(fact("%d values printed on a chart of %d marks" % (len(texts), len(marks)), "", None, ids(texts), "remove", len(texts), (None, None), "labels"))
    return out


# ================================================================ DATA-7
def facts_data_7(s):
    out = []
    for t in s.of("total"):
        grp = [e for e in s.elements if e.parent == t.parent and e is not t and e.kind in FIGURE and num(e.text) is not None]
        if not grp:
            out.append(fact("Total %s stands with no parts beside it" % t.text.strip(), "parts and total in one group", False, [t.id], "add", 0, ("parts",)))
            continue
        tot = num(t.text)
        sub = [num(e.text) for e in grp]
        d = max([decimals(e.text) or 0 for e in grp] + [decimals(t.text) or 0])
        step = 0.5 * 10 ** (-d)
        # signed parts: a figure that reads with a minus counts as a deduction already; the others add
        sm = sum(sub)
        ok = abs(sm - tot) <= step or abs(sum(abs(v) for v in sub if v is not None and v > 0) - sum(abs(v) for v in sub if v is not None and v < 0) - tot) <= step
        biggest = max([e for e in grp if e.ink] + [t], key=size_of) if t.ink else None
        below = t.box[1] >= max(e.box[1] for e in grp) - TOL
        out.append(fact("Parts add to %s, total reads %s" % (say(round(sm, 2)), say(tot)), "parts add up to the total", ok, [t.id] + ids(grp), "words", tot, (round(sm, 2), round(sm, 2))))
        out.append(fact("Total stands %s the parts, size %s px against %s px" % ("below" if below else "above", say(size_of(t)), say(max(size_of(e) for e in grp))), "last, and the largest", below and size_of(t) > max(size_of(e) for e in grp) + TOL,
                        [t.id], "order", "above" if not below else "below", ("below",), "") )
    money = [e for e in figures_in(s) if e.kind in ("price", "total", "value") and re.search(r"[€$£¥]|\b(EUR|USD|GBP)\b", e.text or "")]
    groups = {}
    for e in money:
        groups.setdefault(e.parent.rsplit(".", 1)[0] if "." in e.parent else e.parent, []).append(e)
    if len(money) >= 3:
        out.append(fact("%d money figures stand in %d groups" % (len(money), len(groups)), "one region", len(groups) == 1, ids(money), "place", len(groups), (None, 1), "groups"))
    return out


# ================================================================ DATA-8
def _align(els):
    left = spread([e.box[0] for e in els])
    right = spread([e.box[2] for e in els])
    mid = spread([(e.box[0] + e.box[2]) / 2 for e in els])
    if right <= TOL and left > TOL:
        return "right", right, left
    if left <= TOL and right > TOL:
        return "left", right, left
    if mid <= TOL and left > TOL:
        return "centre", right, left
    return ("right" if right <= TOL else "mixed"), right, left


ARTEFACT = re.compile(r"\bNaN\b|\bInfinity\b|\bundefined\b|\bnull\b|(?<![\d.])-0(?![\d.,])|\b1m 60s\b|\b1 [a-z]{3,}[^s\W]s\b|\b1 (?:members|visitors|users|items|results|days|orders)\b|\[object|</?[a-z]+>", re.I)


def facts_data_8(s):
    out = []
    for T in s.of("table", "list", "description-list"):
        cols = {}
        for e in figures_in(s, T):
            cols.setdefault(column_key(e), []).append(e)
        for key, els in cols.items():
            if len(els) < 3:
                continue
            a, r, l = _align(els)
            edge = sorted(e.box[2] for e in els)[len(els) // 2]
            off = [e for e in els if abs(e.box[2] - edge) > TOL]
            out.append(fact("%d figures in a column, right edges differ by %s px" % (len(els), say(round(r, 1))), "one right edge (within %s px)" % say(TOL), r <= TOL, ids(off), "align", a, ("right",), "px"))
            dec = [decimals(e.text) for e in els]
            if len(set(dec)) > 1:
                usual = max(set(dec), key=dec.count)
                out.append(fact("Decimals in one column: %s" % ", ".join(str(d) for d in sorted(set(dec))), "one precision for a column", False, ids([e for e, d in zip(els, dec) if d != usual]), "words", len(set(dec)), (None, 1)))
            break
    bad = [e for e in s.elements if e.text and e.level == "atom" and ARTEFACT.search(e.text)]
    out.append(fact("%d texts show a computing artefact" % len(bad), "none", not bad, ids(bad), "words", len(bad), (None, 0)))
    return out


# ================================================================ DATA-9
def facts_data_9(s):
    out = colour_only_fact(s, "DATA-9")
    kinds = [e for e in s.elements if e.kind in MARKS and e.fill]
    greys = sorted({round(grey_of(e.fill), 3) for e in kinds if grey_of(e.fill) is not None})
    if len(greys) >= 2:  # no value of the rule sets how far apart two greys must be: the figure goes without a limit
        gap = min(b - a for a, b in zip(greys, greys[1:]))
        out.append(fact("Closest two status colours differ by %s in grey (0 to 1)" % say(round(gap, 2)), "", None,
                        ids([e for e in kinds if grey_of(e.fill) in greys]), "colour", round(gap, 2)))
    return out


# ================================================================ DATA-10
def facts_data_10(s):
    out = []
    for key, grid in s.sets().items():
        cs = [e for e in grid if e.kind == "chart"]
        if len(cs) < 2:
            continue
        w, h = spread([e.w for e in cs]), spread([e.h for e in cs])
        out.append(fact("%d small charts, sizes differ by %s by %s px" % (len(cs), say(round(w, 1)), say(round(h, 1))), "one size (within %s px)" % say(TOL), w <= TOL and h <= TOL, ids([c for c in cs if abs(c.w - sorted(x.w for x in cs)[len(cs) // 2]) > TOL or abs(c.h - sorted(x.h for x in cs)[len(cs) // 2]) > TOL]), "width", max(w, h), (None, TOL), "px"))
        tops = []
        for c in cs:
            ticks = [v for e in s.inside(c.id) if e.kind in ("axis-y", "axis-right") for v in map(num, e.text.split()) if v is not None]
            if ticks:
                tops.append((max(ticks), c))
        if len(tops) >= 2:
            out.append(fact("Highest tick of each panel: %s" % ", ".join(say(v) for v, _ in tops[:6]), "one range for all panels", len({v for v, _ in tops}) == 1, ids([c for v, c in tops if v != max(set(x for x, _ in tops), key=[x for x, _ in tops].count)]), "measure", len({v for v, _ in tops}), (None, 1), "ranges"))
        break
    return out


# ================================================================ DATA-11
def facts_data_11(s):
    out = []
    parts_max = hi(lim("DATA-11", "dataPieMaxParts"))
    for c in s.of("plot-ring", "plot-stack"):
        keys = [e for e in s.elements if e.kind == "legend" and e.parent in (c.parent, c.id)]
        count = max(len(keys), len([e for e in s.inside(c.id)]))
        if parts_max is not None:
            out.append(fact("A ring or pie with %d parts" % count, bound((None, parts_max), "parts"), count <= parts_max, [c.id], "count", count, (None, parts_max)))
        break
    for ch in s.of("chart"):
        ys = [e for e in s.inside(ch.id) if e.kind == "axis-y"]
        xs = [e for e in s.inside(ch.id) if e.kind == "axis-x"]
        tick = lambda e: len([w for w in re.split(r"\s+", e.text.strip()) if w])
        rng_y, rng_x = lim("DATA-11", "dataYTicks"), lim("DATA-11", "dataXTicks")
        if ys:
            n = sum(tick(e) for e in ys)
            first = [num(w) for e in ys for w in re.split(r"\s+", e.text.strip())]
            first = [v for v in first if v is not None]
            out.append(fact("Value axis: %d ticks, from %s to %s" % (n, say(min(first)) if first else "?", say(max(first)) if first else "?"), bound(rng_y, "ticks"), meets(n, rng_y), ids(ys), "count", n, rng_y, "ticks"))
            if first and any(p.kind == "plot-bars" for p in s.inside(ch.id)):
                out.append(fact("Bars: lowest tick %s" % say(min(first)), "bars start at zero", min(first) == 0, ids(ys), "measure", min(first), (0, 0)))
        if xs:
            n = sum(tick(e) for e in xs)
            out.append(fact("Time axis: %d ticks" % n, bound(rng_x, "ticks"), meets(n, rng_x), ids(xs), "count", n, rng_x, "ticks"))
        marks = [e for e in s.inside(ch.id) if e.kind.startswith("plot-") and e.fill and hue_sat(e.fill) and hue_sat(e.fill)[1] > 0.25]
        hues = {round(hue_sat(e.fill)[0] / 30) % 12 for e in marks}
        cap = None  # no value of the rule counts the hues
        if marks:
            out.append(fact("Marks use %d strong hues" % len(hues), "", None, ids(marks), "colour", len(hues), None, "hues"))
        shiny = [e for e in s.inside(ch.id) if e.shadow]
        if shiny:
            out.append(fact("%d marks carry a shadow or glow" % len(shiny), "flat fills", False, ids(shiny), "shadow", "shadow", ("none",)))
        break
    return out


# ================================================================ DATA-12
FILLER = re.compile(r"lorem|ipsum|\bItem \d+\b|\bTest user\b|\bJohn Doe\b|\bFoo\b|\bUser \d+\b|\bName \d+\b|\bText here\b", re.I)
CLAIM = re.compile(r"\b\d[\d,.]*\+? (teams|companies|users|customers|people)\b|\b\d+x (faster|more)\b|\bloved by\b|\btrusted by\b", re.I)


def facts_data_12(s):
    out = []
    bad = [e for e in s.elements if e.level == "atom" and FILLER.search(e.text or "")]
    out.append(fact("%d texts read like filler" % len(bad), "none", not bad, ids(bad), "words", len(bad), (None, 0)))
    need = None  # no value of the rule counts the rows of a typical account
    for T in s.of("table", "list"):
        rows = [e for e in s.inside(T.id) if e.kind == "list-item" or last(e).startswith(("line", "row"))]
        if rows:
            texts = [" ".join(k.text for k in s.inside(r.id) if k.text) for r in rows]
            same = len(texts) - len(set(texts))
            dup = [r for r, t in zip(rows, texts) if texts.count(t) > 1]
            out.append(fact("%d rows, %d repeat another row word for word" % (len(rows), same), bound(need, "rows"), not same if need is None else len(rows) >= need and not same, ids(dup) or [T.id], "count", len(rows), (need, None) if need is not None else None, "rows"))
        break
    seen = {}
    for e in figures_in(s):
        seen.setdefault((e.text or "").strip(), []).append(e)
    twice = {k: v for k, v in seen.items() if len(v) > 1 and e.kind != "delta"}
    if twice:
        out.append(fact("%d figures show twice: %s" % (len(twice), ", ".join(list(twice)[:3])), "the same value in both places", None, [x.id for v in twice.values() for x in v], "words"))
    claims = [e for e in s.elements if e.level == "atom" and CLAIM.search(e.text or "")]
    if claims:
        out.append(fact("%d claims of count, speed or praise" % len(claims), "each has a source", None, ids(claims), "words", len(claims)))
    return out


# ================================================================ DATA-13
def facts_data_13(s):
    out = []
    rng = lim("DATA-13", "dataMonitorFigures")
    stats = [e for e in s.of("stat") if e.box[1] < s.height]
    if stats:
        out.append(fact("%d headline figures on the screen" % len(stats), bound(rng, "figures"), meets(len(stats), rng), ids(stats), "count", len(stats), rng))
    ch = sorted(s.of("chart"), key=lambda e: -area(e))
    ratio = lo(lim("DATA-13", "dataLeadChartMargin"))
    ratio = ratio / 100 if ratio is not None else None
    if len(ch) >= 2:
        r = area(ch[1]) / area(ch[0]) if area(ch[0]) else 0
        out.append(fact("Second largest chart is %d%% of the largest" % round(r * 100), "less than %d%% of it" % round((1 - ratio) * 100) if ratio is not None else "", None if ratio is None else r <= 1 - ratio, ids(ch[1:2]), "size", round(r, 2), (None, round(1 - ratio, 2)) if ratio is not None else None))
    view = lo(lim("DATA-13", "dataMonitorViewport"))  # 1440.9 stands for 1440 by 900
    fold = round((view - int(view)) * 1000) if view is not None else None
    low = [e for e in stats if fold is not None and e.box[3] > fold + TOL]
    if fold is not None:
        out.append(fact("%d headline figures reach below %s px" % (len(low), say(fold)), "headline figures inside %s px" % say(fold), not low, ids(low), "place", s.height, (None, fold), "px"))
    return out


# ================================================================ DATA-15
def facts_data_15(s):
    out = []
    dials = s.of("plot-gauge", "progress-ring")
    if dials or s.of("plot-funnel"):
        out.append(fact("%d dials or rings, %d funnels" % (len(dials), len(s.of("plot-funnel"))), "a bullet graph for a target", not dials, ids(dials), "kind", "dial" if dials else "bullet", ("bullet",)))
    cap = hi(lim("DATA-15", "dataFlowStepsMax"))
    for f in s.of("plot-funnel"):
        bars = [e for e in s.inside(f.id)] or [f]
        hs = [e.h for e in bars if e.h > 0]
        out.append(fact("%d steps, bar heights differ by %s px" % (len(bars), say(round(spread(hs), 1))), "equal heights, %s" % bound((None, cap), "steps"), spread(hs) <= TOL and meets(len(bars), (None, cap)) is not False, ids(bars), "height", round(spread(hs), 1), (None, TOL), "px"))
        break
    return out


# ================================================================ DATA-16
def facts_data_16(s):
    out = []
    for c in s.of("chart"):
        words = [e for e in s.inside(c.id) if re.search(r"forecast|plan|target|today|projected|expected|booked", e.text or "", re.I)]
        lines = [e for e in s.inside(c.id) if e.kind in ("plot-line", "plot-area", "plot-bars", "plot-time")]
        out.append(fact("%d marks, %d words that name forecast, plan or today" % (len(lines), len(words)), "", None, ids(words or lines), "words", len(words), ("today",)))
        break
    return out


# ================================================================ DATA-17
def facts_data_17(s):
    out = []
    for m in s.of("map"):
        inner = s.inside(m.id) + [e for e in s.elements if e.parent == m.parent and e.kind in ("legend", "caption", "label") and e is not m]
        legend = [e for e in inner if e.kind == "legend" or e.kind == "label"]
        rates = [e for e in legend if re.search(r"%|per \d|/\s*\d|rate|share|per", e.text or "", re.I)]
        src = [e for e in inner if re.search(r"source|©|\(c\)|data from|as of|updated", e.text or "", re.I)]
        out.append(fact("%d map keys, %d state a rate or share" % (len(legend), len(rates)), "areas filled by a rate", bool(rates) if legend else None, ids(legend), "words", len(rates), ("rate",)))
        out.append(fact("%d lines name the source or the date" % len(src), "source and date on the map", bool(src), ids(src), "add", len(src), ("source",)))
        break
    return out


# ================================================================ the entries
RULES = {
    "DATA-1": entry(("table", "list"), [
        Q("pop", "In each long column or list, does the value that matters look different from the routine ones (heavier weight or the colour of its state)?",
          "The exceptional value stands out by weight or by the colour of its state, so the eye finds it at once.",
          "Every value looks the same, so the one that matters is found only by reading them all.",
          name="Make the key values stand out", now="All the values in {at} look the same.", now0="Every value in the column looks the same.",
          do="On {at}: set the values that matter in bold or in the colour of their state.", done="The values that matter stand out in the column",
          why="The reader has to read every row to find the one that matters."),
        Q("fills", "In a comparison table, are the cells free of fill colours?",
          "Cells have no fills, so the numbers are what the eye sees.",
          "Cells carry many fill colours, a rainbow that competes with the values.",
          name="Remove the cell fills", now="Cells with a fill colour: {at}.", now0="Cells of the table carry fill colours.",
          do="On {at}: remove the fills. Set the best value of each row in bold.", done="Cells have no fills; the best value is bold",
          why="Many fill colours pull the eye away from the numbers.")], facts_data_1,
        "Make the value that matters in {at} heavier", "The value that matters stands out",
        say="The few values that matter look different from the others.", tags={'values in one column': 'pop', 'cells with a fill': 'fills'}),
    "DATA-2": entry(("stat-row", "card-grid", "section", "panel"), [
        Q("lead", "Does one figure of the region lead, larger or heavier than every other number?",
          "One figure is clearly the largest and heaviest; the others are smaller and grouped with their meaning.",
          "Several figures share the same size and weight, so a reader must read them all to find the story.",
          name="Make one figure the largest", now="Figures that share the top size: {at}.", now0="Several figures have the same size and weight.",
          do="Keep {main} the largest and boldest. Make {at} smaller.", done="One figure is clearly the largest",
          why="Readers must read every number to find the main one."),
        Q("labelled", "Is each supporting figure grouped with its own label?",
          "Each supporting figure sits under or beside its label, in a group.",
          "Three or more 'Label: value' lines stand at equal weight with nothing grouping them.",
          name="Put each figure next to its label", now="{n} 'Label: value' lines have the same weight: {at}.", now0="Label and value lines all have the same weight.",
          do="On {at}: group each figure under its label. Make the value bold and the label small.", done="Each figure sits with its label",
          why="A flat list of lines makes the reader sort the numbers by hand."),
        Q("template", "Does each tile with a big number also hold a comparison or its derivation, not just a number over a small label?",
          "Each big number has its history, comparison or derivation beside it.",
          "Tiles repeat a big number over a small label with decoration and explain nothing.",
          name="Add a comparison to each big number", now="Tiles with only a big number and a label: {at}.", now0="Tiles show only a big number and a small label.",
          do="On {at}: add the earlier value or a trend to each tile, or remove the tile.", done="Each big number has a comparison beside it",
          why="A number with nothing beside it does not say if it is good or bad.")], facts_data_2,
        "Make one figure of {at} lead the others", "One figure leads the region",
        say="One figure is the biggest; the others are smaller and sit with their labels.", tags={'Largest figure': 'lead', "'Label: value'": 'labelled', 'tiles hold': 'template'}),
    "DATA-3": entry(("stat", "stat-row", "chart"), [
        Q("compare", "Does each headline figure show something to compare with (earlier period, target or trend) in the same view?",
          "Each figure carries a comparison or a short history beside it.",
          "A figure stands alone, so the reader cannot tell if it is good or bad.",
          name="Add a comparison to each figure", now="Figures with nothing to compare: {at}.", now0="Some figures have nothing to compare with.",
          do="On {at}: add last month, a target or a short trend line beside each figure.", done="Each figure has a comparison beside it",
          why="Alone, a figure does not say if it is good or bad."),
        Q("spark", "Is each sparkline a short plain strip, not a full chart?",
          "Sparklines are short strips with a dot on the last point.",
          "A sparkline is too tall or too flat to read, or carries axes.",
          name="Resize the sparklines", now="Sparklines of the wrong height: {at}. Height now: {now} px. Right height: {want} px.", now0="Some sparklines are too tall or too short.",
          do="Set the height of each sparkline to {want} px, with no axes.", done="Sparklines are short plain strips",
          why="A tall sparkline turns into a chart that competes with the figure."),
        Q("one", "Does each headline figure carry one comparison, said with a symbol and a few words?",
          "One short comparison such as '▲ 12% vs last month'.",
          "The comparison is a long sentence or several baselines at once.",
          name="Shorten the comparison", now="Comparisons longer than {want} words: {at}.", now0="Some comparisons are long sentences.",
          do="Cut each to a symbol and a few words, such as '▲ 12% last month'.", done="Each comparison is a symbol and a few words",
          why="A long comparison is read as text, not seen at a glance.")], facts_data_3,
        "Add a comparison to {at}", "Figures come with a comparison",
        say="Every figure has a comparison next to it: an earlier value, a target or a trend.", tags={'stand with nothing': 'compare', 'sparklines,': 'spark', 'comparison lines': 'one'}),
    "DATA-4": entry((), [
        Q("labels", "Can each series of a chart be named from a label on or beside it, without looking up a key?",
          "Lines or bars are labelled in place; no key hunt is needed.",
          "Series are named only in a key away from the marks, so the reader goes back and forth.",
          name="Label the lines in place", now="Charts that name their lines only in a key: {at}.", now0="Charts name their lines only in a key far from the lines.",
          do="On {at}: write each name at the end of its line. Remove the key.", done="Each line carries its own name",
          why="The eye must jump between the key and the line for every series."),
        Q("numeral", "Does each ring, bar or gauge have its number beside it?",
          "Every ring, bar and gauge shows its figure as a numeral.",
          "A ring or bar stands alone with no number, so its value can only be guessed.",
          name="Show a number beside each ring", now="Rings or bars with no number: {at}.", now0="Some rings or bars show no number.",
          do="Write the figure in or beside each ring or bar, such as 72%.", done="Every ring and bar shows its number",
          why="Without the number the reader can only guess the value."),
        Q("basis", "Does the screen say what its money includes?",
          "A short line tells the basis, such as net, gross and currency.",
          "Nothing says what the money includes.",
          name="Say what the money includes", now="No line says what the money includes.", now0="No line says what the money includes.",
          do="Add one line near the figures, such as 'Net of VAT, in EUR'.", done="One line states the basis of the money",
          why="Gross and net look the same, so readers compare the wrong numbers."),
        Q("fresh", "Does the screen say when its data was fetched?",
          "A short line tells the age of the data.",
          "Nothing says how fresh the data is.",
          name="Say when the data was fetched", now="No line says when the data was fetched.", now0="No line says when the data was fetched.",
          do="Add a line such as 'Updated 2 min ago' beside the data.", done="A line shows the age of the data",
          why="Readers cannot tell if the figures are live or stale."),
        Q("mark", "Does each chart say in words what one mark is and what it measures?",
          "A line on or beside the chart names what one mark stands for.",
          "A row of dots or bars has no words saying what a mark is.",
          name="Say what one mark is", now="Charts that do not say what one mark is: {at}.", now0="Some charts do not say what one mark stands for.",
          do="On {at}: add a line such as 'One dot is one day; filled is paid'.", done="Each chart names its marks in words",
          why="Readers guess what a dot or bar means, and some guess wrong.")], facts_data_4,
        "Label {at} in place", "Charts are labelled and honest",
        say="Charts name their lines and marks, rings show numbers, and money says its basis and age.", tags={'keys that name': 'labels', 'rings and bars': 'numeral', 'tell the basis': 'basis', 'names one mark': 'mark'}),
    "DATA-5": entry(("table", "list"), [
        Q("order", "Does a long table list its rows in an order that shows the story (by size, state or date), not an arbitrary one?",
          "Rows run by the main figure, or by severity or recency.",
          "Rows stand alphabetically or in no order, so extremes are scattered through the list.",
          name="Sort the rows by the main figure", now="The main figure column is in {now} order.", now0="Rows are in no useful order.",
          do="Sort the table by the main figure, biggest first; the column now runs {now}.", done="Rows run from the biggest value down",
          why="Extremes are scattered, so the reader has to scan every row."),
        Q("sort", "Does the head of the main figure column show that the column can be sorted?",
          "The head of the main column carries a sort mark.",
          "No column head shows a way to sort.",
          name="Add a sort mark to the main column", now="No column head shows a sort mark: {at}.", now0="No column head shows a sort mark.",
          do="On {at}: add an arrow to the head of the main figure column. Sort on press.", done="The main column head shows it can be sorted",
          why="Without it, the reader cannot reorder the rows to find the story.")], facts_data_5,
        "Show a sort mark on {at}", "Order is chosen and can change",
        say="Long tables are sorted by what matters, and the main column can be sorted again.", tags={'first figure column': 'order', 'column heads show': 'sort'}),
    "DATA-6": entry(("chart", "map"), [
        Q("quiet", "Does the chart keep its overview clean, with exact values left for hover or a press, and not printed on every mark?",
          "Only the key values are printed; the rest is a hover away.",
          "Every mark carries its own number, so the chart is noise.",
          name="Remove the printed values", now="Values printed on the chart: {at}.", now0="Every mark of the chart carries its number.",
          do="On {at}: keep only the key values. Show the rest on hover.", done="Few numbers are printed on the chart",
          why="Every number printed adds noise, so the shape of the data is lost.")], facts_data_6,
        "Print fewer values on {at}", "The overview stays clean",
        say="The overview stays clean; exact values show only when someone points at a mark."),
    "DATA-7": entry(("stat", "card", "section", "panel", "table", "list"), [
        Q("tally", "Is each computed figure shown as one group, with its parts in the order of the calculation?",
          "Parts and signs stand in one block, in the order of the sum.",
          "The parts and the result are scattered as equal chips.",
          name="Group the parts of each sum", now="The parts of the sum in {at} do not form one group.", now0="A computed figure does not show its parts.",
          do="On {at}: put the parts in one block, in sum order, result last.", done="Parts and result stand in one block",
          why="Readers must work out the sum in their head."),
        Q("result", "Is the result of each sum the largest figure of its group, and placed last?",
          "The result ends the group and is larger and bolder than its parts.",
          "The result stands first or is no larger than its parts.",
          name="Make the result the largest", now="The result in {at} is not last or not the largest.", now0="The result of a sum is not last or not the largest.",
          do="On {at}: put the result last. Make it larger and bolder than the parts.", done="The result is last, largest and bold",
          why="Readers cannot tell where the sum ends."),
        Q("adds", "Do the visible parts add up to the stated total, or does the screen say why not?",
          "The parts add up to the total.",
          "The parts do not add up to the total and nothing explains the gap.",
          name="Make the parts add up", now="The parts add to {want}, but the total reads {now}.", now0="The parts do not add up to the total.",
          do="Make the parts add to the total, or say why they differ: {now} against {want}.", done="The parts add up to the total",
          why="A total that does not add up makes every figure doubtful."),
        Q("region", "Do all related money figures stand in one region?",
          "The related money figures are together.",
          "Related money figures sit in different corners with equal weight.",
          name="Bring the money figures together", now="Money figures stand apart. Groups on the screen: {now}. Figures: {at}.", now0="Money figures are spread over the screen.",
          do="On {at}: put the related money figures in one block.", done="Related money figures stand in one block",
          why="Scattered amounts look unrelated, so readers cannot add them up.")], facts_data_7,
        "Group the parts of {at} as one tally", "Derived money shows its arithmetic",
        say="A computed figure shows its sum: labelled parts in order, ending on the result.", tags={'stands with no parts': 'tally', 'Parts add to': 'adds', 'Total stands': 'result', 'money figures stand': 'region'}),
    "DATA-8": entry(("table", "list", "description-list"), [
        Q("right", "Do the figures of each column end on the same right edge, so their digits stand under each other?",
          "Every amount, count or share ends on one right edge, with the units under each other.",
          "Amounts start on the left or are centred, so their digits do not stand under each other.",
          name="Align the figures on the right", now="Figures that do not end on the right edge: {at}.", now0="Figures in a column start on the left or are centred.",
          do="On {at}: set the figures of the column to align right.", done="Figures end on one right edge",
          why="Digits that do not stand under each other cannot be compared."),
        Q("precision", "Does each column use one number of decimals?",
          "One number of decimals in each column.",
          "A column mixes two and zero decimals.",
          name="Use one number of decimals", now="The column mixes numbers of decimals. Kinds: {now}. Odd ones: {at}.", now0="A column mixes numbers with different decimals.",
          do="On {at}: give every figure of the column the same number of decimals.", done="Every figure of the column has the same decimals",
          why="Decimals fall in different places, so the eye cannot compare."),
        Q("clean", "Is every number free of computing leftovers such as NaN, undefined, '-0' or '1 members'?",
          "All numbers read as a person would write them.",
          "A number shows a leftover such as NaN, undefined or a wrong plural.",
          name="Remove the broken numbers", now="Texts with a broken number: {at}.", now0="Some numbers show NaN, undefined or a wrong plural.",
          do="On {at}: replace each with the real value, or a dash when there is no value.", done="No number shows NaN, undefined or a wrong plural",
          why="A broken number tells the reader the product is not reliable.")], facts_data_8,
        "Line the figures of {at} up on the right", "Figures end on one right edge",
        say="Numbers in a column end on the same right edge and use the same decimals.", tags={'right edges differ': 'right', 'Decimals in one column': 'precision', 'computing artefact': 'clean'}),
    "DATA-9": entry((), [
        Q("two", "Is each status told in at least two ways (colour with an icon or a word), so it survives in grey?",
          "Each status has a word or an icon as well as its colour.",
          "Statuses differ by colour alone, such as red and green dots.",
          name="Add an icon or word to each status", now="Marks that show a status by colour alone: {at}.", now0="Some statuses differ only by colour.",
          do="On {at}: add a word or an icon beside each mark.", done="Each status has a word or an icon",
          why="Colour alone is lost in grey and for readers who confuse colours.")], facts_data_9,
        "Add an icon or word to {at}", "Status uses colour and a second sign",
        say="A status is never told by colour alone: it also has an icon or a word."),
    "DATA-10": entry(("chart",), [
        Q("range", "Do all small charts of the set use one axis range, so equal bars mean equal numbers?",
          "The charts share one range, so a taller bar is really larger.",
          "Charts have their own ranges, so equal values look different.",
          name="Give the small charts one range", now="Charts with a different top value: {at}.", now0="The small charts use different axis ranges.",
          do="On {at}: set the same axis range on every small chart.", done="All small charts share one range",
          why="Equal bars look different, so readers compare false sizes."),
        Q("size", "Do all small charts of the set have the same size?",
          "The charts are identical in size.",
          "Charts differ in size.",
          name="Give the small charts one size", now="Charts of a different size: {at}. The largest difference is {now} px.", now0="The small charts have different sizes.",
          do="On {at}: make every chart the same width and height.", done="All small charts have the same size",
          why="Different sizes make equal values look different."),
        Q("heads", "Do the rows and columns of the set say which dimension varies?",
          "Row and column heads name what changes.",
          "The set has no heads, so the reader cannot tell what each chart is.",
          name="Name what each row and column is", now="The rows and columns of {at} have no headings.", now0="Rows and columns of the set have no headings.",
          do="On {at}: add a heading to each row and column saying what changes.", done="Each row and column has a heading",
          why="Readers cannot tell what each small chart shows.")], facts_data_10,
        "Give the small charts of {at} one size and range", "Small charts repeat one frame",
        say="Small charts of one set share one size and one axis range.", tags={'small charts, sizes': 'size', 'Highest tick': 'range'}),
    "DATA-11": entry(("chart",), [
        Q("type", "Does each chart type fit its question (a line for change over time, bars to compare, a ring only for a share of a whole)?",
          "The chart type answers the question the data asks.",
          "The chart type hides its question, such as a ring for a trend.",
          name="Change the chart type", now="The type of {at} does not fit its question.", now0="A chart type does not fit its question.",
          do="On {at}: use a line for time, bars to compare, a ring for a share.", done="Each chart type fits its question",
          why="The wrong type hides the answer the chart is there to give."),
        Q("parts", "Does a ring or pie have few parts (the limit or fewer)?",
          "The ring has a few parts, or the shares are one segmented bar.",
          "A ring is cut in many slices that are hard to compare.",
          name="Cut the ring to a few parts", now="Parts of the ring {at}: {now}. The most is {want}.", now0="A ring or pie has too many parts.",
          do="On {at}: keep the largest parts and group the rest as 'Other', or use bars.", done="The ring has {want} parts or fewer",
          why="Small slices cannot be compared by eye."),
        Q("zero", "Do the bars start at zero?",
          "Bars start at zero.",
          "The axis starts above zero.",
          name="Start the bars at zero", now="The bars of {at} start at {now}, not at 0.", now0="Bars do not start at zero.",
          do="Start the axis at 0 so bar lengths match the values.", done="Bars start at zero",
          why="A cut axis makes a small difference look large."),
        Q("ticks", "Does each axis carry a few round ticks, not too many or too few?",
          "The ticks are round and in the right number.",
          "The axis carries too many ticks, or too few.",
          name="Use round ticks in the right number", now="Ticks on the axis {at}: {now}. The right number is {want}.", now0="An axis has too many or too few ticks.",
          do="Show round ticks on the axis. The right number is {want}.", done="The axis has round ticks in the right number",
          why="Too many ticks add noise; too few leave readers guessing."),
        Q("neutral", "Do the bars, lines and rings of a chart stay grey or ink, with colour only on the one mark that asks for an act, when the screen has such a chart?",
          "Chart marks are grey or ink; the exception takes the colour.",
          "Every bar or line has its own strong colour, or good and bad are painted by hue.",
          name="Colour only the mark that matters", now="Strong hues on the marks: {now}. Marks: {at}.", now0="Many marks have strong colours of their own.",
          do="On {at}: draw all marks grey. Give colour only to the one that asks for action.", done="Marks are grey; one mark has colour",
          why="With every mark in colour, the eye cannot find the one that matters."),
        Q("flat", "Are the marks flat fills, with no gradient, glow or shadow?",
          "Marks are plain flat fills.",
          "Marks carry a gradient, glow or shadow.",
          name="Remove the shadow from the marks", now="Marks with a shadow or glow: {at}.", now0="Marks of the chart carry a gradient, glow or shadow.",
          do="On {at}: fill each mark with one flat colour. Remove the glow.", done="Marks are flat fills",
          why="Effects on data marks distort how big a bar looks."),
        Q("empty", "Does a chart with no data say so and say what will fill it?",
          "An empty chart gives a plain sentence.",
          "An empty axis frame or invented points stand in place of a statement.",
          name="Say what will fill the empty chart", now="The chart {at} is empty and says nothing.", now0="A chart with no data shows an empty frame.",
          do="On {at}: replace the empty frame with a sentence, such as 'No sales yet'.", done="The empty chart says what will fill it",
          why="An empty frame looks broken.")], facts_data_11,
        "Fit {at} to its question", "Charts fit the data",
        say="Each chart type fits its question, and the axis and colours stay honest.", tags={'A ring or pie': 'parts', 'Bars: lowest tick': 'zero', 'Value axis': 'ticks', 'Time axis': 'ticks', 'strong hues': 'neutral', 'shadow or glow': 'flat'}),
    "DATA-12": entry((), [
        Q("real", "Is every name, value and date real or shaped like the product's world, with no filler?",
          "The content looks like a real account.",
          "The screen holds filler such as 'Item 1', 'Test user' or lorem text.",
          name="Replace the filler with real content", now="Texts that read like filler: {at}.", now0="Some names and values are filler, such as 'Item 1'.",
          do="On {at}: write the real names, values and dates of the product.", done="All names and values look real",
          why="Filler hides how the screen works with real data."),
        Q("rows", "Does a list show the item count of a typical account, with rows that differ?",
          "The list is as long as a real one and the rows differ.",
          "A list has three rows or repeats the same row.",
          name="Show a realistic list", now="Rows in the list {at}: {now}. Some repeat.", now0="The list is short or repeats the same row.",
          do="On {at}: fill the list with as many different rows as a real account has.", done="The list is as long as a real one",
          why="A three-row list hides how the screen looks and scrolls."),
        Q("twice", "Does each figure shown in two places read the same in both?",
          "Every repeated figure matches.",
          "A figure reads differently in two places.",
          name="Make repeated figures match", now="Figures that show twice: {at}.", now0="A figure appears in two places.",
          do="On {at}: use one value for each figure everywhere.", done="Each repeated figure reads the same",
          why="Two values for one figure make readers distrust both."),
        Q("claim", "Does each claim of count, speed or praise carry a source?",
          "Claims have a source or are left out.",
          "A claim such as 'loved by 50,000 teams' has no source.",
          name="Add a source or remove the claim", now="Claims with no source: {at}.", now0="Some claims of count or praise have no source.",
          do="On {at}: add a source for each claim, or remove it.", done="Every claim has a source",
          why="An unproved claim looks like marketing and costs trust.")], facts_data_12,
        "Use real content in {at}", "Content looks real",
        say="The screen uses real content: realistic rows, a total that adds up, no filler.", tags={'read like filler': 'real', 'rows,': 'rows', 'show twice': 'twice', 'claims of count': 'claim'}),
    "DATA-13": entry((), [
        Q("few", "Does the screen show only a few headline figures that answer one question?",
          "A few figures answer one clear question.",
          "Too many or too few figures, with no clear question.",
          name="Cut to a few headline figures", now="Headline figures on the screen: {now}. The right number is {want}.", now0="The screen shows too many or too few headline figures.",
          do="Keep the right number of figures ({want}) that answer one question.", done="{want} headline figures answer one question",
          why="Too many figures hide the answer; too few leave questions open."),
        Q("lead", "Is one chart clearly the largest, so the eye knows where to start?",
          "One chart is clearly the biggest.",
          "Two charts are almost the same size and compete.",
          name="Make one chart the largest", now="The two largest charts are nearly the same size: {at}.", now0="Two charts are almost the same size.",
          do="Make {at} clearly smaller than the largest chart.", done="One chart is clearly the largest",
          why="Equal charts compete, so the eye does not know where to start."),
        Q("act", "Does each problem on the screen carry its action on it or beside it?",
          "Each problem has its button or link.",
          "A problem is shown with no way to act on it.",
          name="Put an action on each problem", now="Problems with no action: {at}.", now0="Some problems show no way to act on them.",
          do="On {at}: add a button to each problem row, such as 'Remind'.", done="Each problem has its action beside it",
          why="Readers see the problem, then must hunt for what to do."),
        Q("fold", "Do the headline figures and the problem view fit the first screen without scrolling?",
          "Everything that matters is in the first screen.",
          "Key figures lie below the first screen.",
          name="Move the key figures up", now="Headline figures below {want} px: {at}.", now0="Key figures lie below the first screen.",
          do="Move the headline figures and the problem list above {want} px.", done="Key figures fit the first screen",
          why="Readers who do not scroll miss them.")], facts_data_13,
        "Make one chart of {at} lead", "A monitoring screen answers one question",
        say="A monitoring screen shows a few figures that answer one question, then a list of problems.", tags={'headline figures on': 'few', 'Second largest': 'lead', 'reach below': 'fold'}),
    "DATA-14": far("needs hover on the chart", "Lead tooltips with the exact value", "Tooltips lead with the exact value", ("chart",)),
    "DATA-15": entry(("chart", "plot-gauge", "plot-funnel"), [
        Q("bullet", "Is a measure against a target drawn as a bullet bar, not as a dial or ring?",
          "Targets are bullet bars.",
          "A speedometer or ring stands for a target.",
          name="Draw the target as a bullet bar", now="Targets drawn as a dial or ring: {at}.", now0="A target is drawn as a dial or a ring.",
          do="On {at}: replace each dial with a bar, a target mark and shaded ranges.", done="Targets are bars with a target mark",
          why="Dials are hard to read exactly and take much room."),
        Q("funnel", "Is a step flow drawn as bars of equal height?",
          "Steps are equal bars as wide as their share.",
          "The flow is a funnel shape or the bars differ in height.",
          name="Draw the steps as equal bars", now="The bars of {at} differ in height by up to {now} px.", now0="The step flow is a funnel or the bars differ in height.",
          do="On {at}: draw each step as an equal-height bar as wide as its share.", done="All step bars have the same height",
          why="Different heights make the steps look unequal.")], facts_data_15,
        "Draw {at} as a bullet bar", "Targets are bullet bars",
        say="A measure against a target is a bullet bar; a step flow is equal bars.", tags={'dials or rings': 'bullet', 'bar heights': 'funnel'}),
    "DATA-16": entry(("chart",), [
        Q("expected", "Does the expected part of the chart look unlike the measured part (dashed or paler), with today marked?",
          "The forecast is dashed or pale and the point of today is marked.",
          "A forecast is drawn in the same ink as the past, with no mark for today.",
          name="Draw the forecast unlike the past", now="The forecast of {at} looks the same as the measured past.", now0="The forecast looks the same as the measured part.",
          do="On {at}: draw the forecast dashed or paler. Mark today with a line.", done="The forecast looks unlike the past",
          why="Readers take a forecast for a measured fact.")], facts_data_16,
        "Draw the forecast of {at} dashed", "Forecast looks unlike the past",
        say="A forecast is drawn dashed or paler than the past, with today marked."),
    "DATA-17": entry(("map",), [
        Q("rate", "Is each filled area of the map filled by a rate or a share, not by a raw count?",
          "Areas show a rate, such as late deliveries per hundred orders.",
          "The biggest region is the darkest only because most people live there.",
          name="Fill the map by a rate", now="Map areas filled by a count: {at}.", now0="Map areas are filled by a raw count.",
          do="Fill each area by a rate such as per 100 orders. Show counts as circles.", done="Areas show a rate",
          why="The biggest region looks worst only because most people live there."),
        Q("source", "Does the map name its source and its date?",
          "A line names the source and the date.",
          "No source or date stands on the map.",
          name="Name the source of the map", now="No line gives the source or date of {at}.", now0="No line gives the source or date of the map.",
          do="Add a line such as 'Source: city office, March 2026'.", done="The map names its source and date",
          why="Readers cannot judge how far to trust the data."),
        Q("ground", "Is the ground of the map pale, so the data is the strongest layer?",
          "Streets and borders are pale; the data stands out.",
          "The ground competes with the data.",
          name="Make the map ground pale", now="The ground of {at} is as strong as the data.", now0="Streets and borders compete with the data.",
          do="On {at}: draw streets and borders in light grey. Keep the data strong.", done="The data is the strongest layer of the map",
          why="A busy ground hides the data.")], facts_data_17,
        "Fill {at} by a rate", "Maps show rates and name the source",
        say="Map areas show a rate, not a count, and the map names its source.", tags={'map keys': 'rate', 'name the source': 'source'}),
}

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'DATA-14': 'A hover box on a chart shows the exact value first, then the date.',
}.items():
    RULES[_id]["say"] = _say

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('DATA-4', 'basis')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False

for _sid, _skey in [('DATA-6', 'quiet'), ('DATA-3', 'one')]:  # no value or named part to give: the change stays possible
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
