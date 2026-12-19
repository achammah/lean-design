"""Questions and calculations for the subject "Color and shade systems" (contract: studio/DECIDE.md).

Also holds the small helpers that the files actions, overlays, forms and empty share: limits, facts, colour maths,
kind sets. Code measures here; the decision model gives every verdict."""
import math
from collections import Counter

from ..tagged import Fact

# ---------- limits -------------------------------------------------------------------------------------------

def limits(rule_id):
    """The typed values of one rule (module engine/limits.py). {} while that module is not there."""
    try:
        from ..overrides import limits as typed       # the studio's limits, with a signed-in person's own figures during their reading
    except ImportError:
        return {}
    return typed(rule_id) or {}


def lim(rule_id, name, side=None):
    """One number of a typed value by its id in the Lean source: the low side of at least, exactly and between, the high side of at most
    and under; side "lo" or "hi" picks one of a between. A set (oneOf) comes back as a list. None when the rule has no such value."""
    v = limits(rule_id).get(name)
    if isinstance(v, tuple):
        lo, hi = v
        if side == "hi":
            return hi
        return lo if (side == "lo" or lo is not None) else hi
    if isinstance(v, list) and len(v) == 1:
        return v[0]
    return v


def num(v):
    return ("%g" % round(v, 1)) if isinstance(v, (int, float)) else str(v)


def _u(unit):
    return (" " + unit) if unit and unit not in ("%", "x", ":1") else unit


def stays(f, ids):
    """Name the parts that stay as they are ({main} in the texts): up to three ids, set on the fact."""
    f.main = list(dict.fromkeys(ids))[:3]
    return f


def near_black():
    """The value that replaces pure black: a dark grey with the cool tint and the lowest tint step of the grey rule, at 12 percent lightness."""
    import colorsys
    hue = lim("COLOR-5", "colorGreyHueCool", "lo") or 208
    sat = (lim("COLOR-5", "colorGreySatBand", "lo") or 12) / 100
    r, g, b = colorsys.hls_to_rgb(hue / 360, 0.12, sat)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def fact(says, limit="", holds=None, at=(), prop="", now=None, want=None, unit=""):
    return Fact(says=says[:90], limit=limit, holds=holds, at=list(dict.fromkeys(at))[:12], prop=prop, now=now, want=want, unit=unit)


def measured(name, value, op, bound, unit, at, prop, tol=1.0, now=None):
    """One figure against its limit. op is ">=", "<=", "<" or "==". A figure within `tol` of the limit still holds
    (a measure from pixels is off by about 1 px). No limit given: the figure alone, holds None."""
    now = value if now is None else now
    says = "%s: %s%s" % (name, num(value), _u(unit))
    if bound is None:
        return fact(says, at=at, prop=prop, now=now, unit=unit)
    ok = {">=": value >= bound - tol, "<=": value <= bound + tol, "<": value < bound}.get(op, abs(value - bound) <= tol)
    word = {">=": "at least", "<=": "at most", "<": "under"}.get(op, "exactly")
    return fact(says, "%s %s%s" % (word, num(bound), _u(unit)), ok, at, prop, now,
                {">=": (bound, None), "<=": (None, bound), "<": (None, bound)}.get(op, (bound, bound)), unit)


# ---------- kinds and boxes ----------------------------------------------------------------------------------

BUTTONS = ("button", "button-primary", "icon-button")
INPUTS = ("input", "textarea", "select", "search", "slider")
CHECKS = ("checkbox", "radio", "switch")
ACTIONS = BUTTONS + ("link", "tab", "segment") + INPUTS + CHECKS
STATUS = ("badge", "tag", "dot", "delta", "flag", "alert")
PLOTS = ("plot-line", "plot-area", "plot-bars", "plot-hbars", "plot-stack", "plot-ring", "plot-spark", "plot-heat", "plot-units",
         "plot-dots", "plot-funnel", "plot-time", "plot-flow", "plot-radar", "plot-gauge", "plot-candles", "legend", "progress-bar", "progress-ring")
LAYERS = ("dialog", "popover", "menu", "tooltip")


def of(s, *kinds):
    return [e for e in s.elements if e.kind in kinds]


def texts(s):
    return [e for e in s.elements if e.ink and e.text and not e.under]


def within(a, b, slack=0.0):
    """Is box a inside box b."""
    return a[0] >= b[0] - slack and a[1] >= b[1] - slack and a[2] <= b[2] + slack and a[3] <= b[3] + slack


def overlap(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def area(box):
    return max(0.0, box[2] - box[0]) * max(0.0, box[3] - box[1])


def children_of(s, e):
    return [c for c in s.elements if c.id.startswith(e.id + ".")]


def entry(seen, about, ask, facts, fix, kept):
    return {"seen": seen, "about": about, "ask": ask, "facts": facts, "fix": fix, "kept": kept}


def q(key, text, yes, no):
    return {"key": key, "q": text, "yes": yes, "no": no}


def not_still(why, fix, kept):
    return entry(why, (), [], None, fix, kept)



# ---------- the text of each change (contract: DECIDE.md, "The text of a change") ---------------------------

TEXT_FIELDS = ("name", "now", "now0", "do", "done", "why", "from")


def add_text(rules, text):
    """Put the plain text of each change into the entries. `from` names the fact (the start of its `says`) that fills {n} {at} {now} {want}
    of that question: {n} is how many elements are in its `at`, {at} their names, {now} its figure, {want} the limit side that is set."""
    for rid, r in rules.items():
        if r["seen"] != "still":
            continue
        t = text[rid]
        r["say"] = t["say"]
        assert set(a["key"] for a in r["ask"]) == set(t["qs"]), rid
        for a in r["ask"]:
            a.update(zip(TEXT_FIELDS, t["qs"][a["key"]]))
    assert set(text) == {rid for rid, r in rules.items() if r["seen"] == "still"}


def Q(name, now, now0, do, done, why, frm=""):
    return (name, now, now0, do, done, why, frm)


# ---------- colour maths -------------------------------------------------------------------------------------

def rgb(hexa):
    h = (hexa or "").strip().split(" ")[0].lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) not in (6, 8):
        return None
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


def hsl(hexa):
    """(hue 0..360, saturation 0..1, lightness 0..1) of a hex colour; None when it is no colour."""
    c = rgb(hexa)
    if c is None:
        return None
    r, g, b = (x / 255 for x in c)
    hi, lo = max(r, g, b), min(r, g, b)
    l = (hi + lo) / 2
    if hi == lo:
        return 0.0, 0.0, l
    d = hi - lo
    sat = d / (1 - abs(2 * l - 1))
    if hi == r:
        h = ((g - b) / d) % 6
    elif hi == g:
        h = (b - r) / d + 2
    else:
        h = (r - g) / d + 4
    return h * 60, sat, l


def lin(v):
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def luminance(c):
    return 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2])


def ratio(a, b):
    ca, cb = rgb(a), rgb(b)
    if ca is None or cb is None:
        return None
    x, y = sorted((luminance(ca), luminance(cb)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def contrast_of(e):
    """WCAG ratio of a text: the measured one, else computed from its colour and its ground."""
    if e.ink is None:
        return None
    return e.ink.contrast or ratio(e.ink.colour, e.ink.ground)


GREY_SAT = 0.10        # what is called a grey: saturation under this
COLOUR_SAT = 0.25      # what is called a colour: saturation over this
HUE_MERGE = 20.0       # hues this close are one hue
INK_SAT = 0.35         # a text colour under this saturation belongs to the grey tiers of the ink
GREY_MERGE = 0.04      # greys this close in lightness are one grey


def is_grey(hexa):
    x = hsl(hexa)
    return x is not None and x[1] < GREY_SAT


def is_colour(hexa):
    x = hsl(hexa)
    return x is not None and x[1] >= COLOUR_SAT and 0.08 < x[2] < 0.94


def hue_gap(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def border_colour(e):
    return (e.border or "").split(" ")[0] if e.border else ""


def uses(s):
    """Every colour put to use: (hex, element id, element kind, 'fill' | 'ink' | 'line')."""
    out = []
    for e in s.elements:
        if e.fill:
            out.append((e.fill, e.id, e.kind, "fill"))
        if e.ink and e.ink.colour:
            out.append((e.ink.colour, e.id, e.kind, "ink" if e.text else "fill"))
        if e.border:
            out.append((border_colour(e), e.id, e.kind, "line"))
    return [u for u in out if hsl(u[0]) is not None]


def hue_groups(items):
    """Group (hex, id, kind, how) colours by hue: [{'hue', 'items'}], biggest first."""
    groups = []
    for it in items:
        h = hsl(it[0])[0]
        for g in groups:
            if hue_gap(g["hue"], h) <= HUE_MERGE:
                g["items"].append(it)
                break
        else:
            groups.append({"hue": h, "items": [it]})
    return sorted(groups, key=lambda g: -len(g["items"]))


def grey_groups(items):
    """Group greys by lightness: a list of lists, darkest first."""
    groups = []
    for it in sorted(items, key=lambda i: hsl(i[0])[2]):
        if groups and hsl(it[0])[2] - hsl(groups[-1][-1][0])[2] <= GREY_MERGE:
            groups[-1].append(it)
        else:
            groups.append([it])
    return groups


_SIM = {
    "protan": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "deutan": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "tritan": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}


def _lab(c):
    r, g, b = (lin(x) for x in c)
    x = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def _simulate(c, kind):
    r, g, b = (lin(x) for x in c)
    out = []
    for row in _SIM[kind]:
        v = max(0.0, min(1.0, row[0] * r + row[1] * g + row[2] * b))
        out.append(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))
    return tuple(out)


def seen_apart(a, b):
    """Smallest colour distance (Lab, delta E) between two hex colours: normal sight, a missing cone, or grey sight."""
    ca, cb = rgb(a), rgb(b)
    if ca is None or cb is None:
        return None
    dist = [math.dist(_lab(ca), _lab(cb))]
    dist += [math.dist(_lab(_simulate(ca, k)), _lab(_simulate(cb, k))) for k in _SIM]
    dist.append(abs(_lab(ca)[0] - _lab(cb)[0]))
    return min(dist)


def ground_of(s):
    """The page ground: the ground most texts stand on, else the largest fill."""
    c = Counter(e.ink.ground for e in texts(s) if e.ink.ground and rgb(e.ink.ground))
    if c:
        return c.most_common(1)[0][0]
    fills = [e for e in s.elements if e.fill and rgb(e.fill)]
    return max(fills, key=lambda e: e.w * e.h).fill if fills else ""


# ---------- the facts of this subject -----------------------------------------------------------------------

def facts_color_2(s):
    rid = "COLOR-2"
    grey = [u for u in uses(s) if is_grey(u[0])]
    if not grey:
        return []
    groups = grey_groups(grey)
    out = [measured("Greys in use", len(groups), "<=", None, "", [g[0][1] for g in sorted(groups, key=len)[:3]], "count", tol=0)]
    tinted = [u for u in grey if hsl(u[0])[1] >= 0.02]
    if len(tinted) > 1:
        hs = sorted(hsl(u[0])[0] for u in tinted)
        gaps = [(hs[(i + 1) % len(hs)] - hs[i]) % 360 for i in range(len(hs))]
        out.append(measured("Spread of the grey tints", round(360 - max(gaps)) if len(hs) > 1 else 0, "<=", None,
                            "deg", [u[1] for u in tinted], "colour", tol=0))
    return out


def facts_color_3(s):
    rid = "COLOR-3"
    skip = ("image", "illustration", "avatar", "video", "map", "qr") + PLOTS
    state_ids = [e.id for e in s.elements if e.kind in STATUS]     # a state colour on a state mark is allowed: only the accents are counted
    items = [u for u in uses(s) if is_colour(u[0]) and u[2] not in skip and u[2] not in STATUS and u[3] != "line"
             and not any(u[1].startswith(i + ".") for i in state_ids)]
    out = []
    groups = hue_groups(items)
    if groups:
        most = lim(rid, "colorAccentMax")
        keep = int(most) if most is not None else 1
        small = [i[1] for g in groups[keep:] for i in g["items"]]
        stay = [e.id for e in of(s, "button-primary")] + [e.id for e in s.elements if e.state == "active"]
        out.append(stays(measured("Accent hues on the screen", len(groups), "<=", most, "", small, "count", tol=0), stay))
    pool = of(s, "divider", "icon", "tag", "tags", "badge", "dot", "chevron")
    deco = [e for e in pool if is_colour(e.fill or "") or (e.ink and is_colour(e.ink.colour))]
    if pool:
        out.append(fact("Coloured tags, badges, icons or dividers: %d of %d" % (len(deco), len(pool)), at=[e.id for e in deco], prop="colour", now=len(deco)))
    for key, members in s.sets().items():
        marked = [m for m in members if any(c.kind in STATUS and (is_colour(c.fill or "") or (c.ink and is_colour(c.ink.colour)))
                                            for c in children_of(s, m))]
        if marked:
            out.append(fact("Lines of one set with a colour mark: %d of %d" % (len(marked), len(members)), at=[m.id for m in marked],
                            prop="colour", now=len(marked)))
            break
    return out


def facts_color_5(s):
    rid = "COLOR-5"
    out = []
    grey = [u for u in uses(s) if is_grey(u[0]) and 0.05 < hsl(u[0])[2] < 0.97]
    if grey:
        sats = sorted(round(hsl(u[0])[1] * 100) for u in grey)
        mid = sats[len(sats) // 2]
        flat = [u[1] for u in grey if hsl(u[0])[1] < 0.01]
        lo, hi = lim(rid, "colorGreySatBand", "lo"), lim(rid, "colorGreySatBand", "hi")
        f = fact("Median tint of the greys: %d%%; flat greys: %d of %d" % (mid, len(flat), len(grey)), at=flat, prop="colour", now=mid, unit="%")
        # the typed band (12 to 21 percent) is for the steps of a grey scale, not for every grey on a screen with near white grounds: the figure goes to the model
        out.append(f)
    # pure black is called only at 0,0,0 within 2 of 255 on each channel, and only where the strokes are thick enough to hold a solid pixel:
    # thin small text is read from antialiased pixels, so its darkest value is not its colour
    solid = [e for e in texts(s) if e.ink.size >= 16 or e.ink.weight >= 600]
    black = [e for e in solid if rgb(e.ink.colour) and max(rgb(e.ink.colour)) <= 2]
    if solid:
        f = measured("Text in pure black", len(black), "<=", lim(rid, "colorInkNever"), "", [e.id for e in black], "colour", tol=0)
        f.want = (near_black(),)
        out.append(f)
    ink = [(e.ink.colour, e.id, e.kind, "ink") for e in texts(s) if hsl(e.ink.colour or "") and hsl(e.ink.colour)[1] < INK_SAT]
    if ink:
        tiers = grey_groups(ink)
        out.append(measured("Text tiers", len(tiers), "<=", None, "", [g[0][1] for g in sorted(tiers, key=len)[:3]], "count", tol=0))
    return out


def facts_color_6(s):
    rid = "COLOR-6"
    out = []
    pt_big, pt_bold = lim(rid, "colorLargeTextPt"), lim(rid, "colorBoldTextPt")
    big_px = None if pt_big is None else pt_big * 4 / 3
    bold_px = None if pt_bold is None else pt_bold * 4 / 3
    normal, large = [], []
    for e in texts(s):
        r = contrast_of(e)
        if r is None:
            continue
        isbig = (big_px is not None and e.ink.size >= big_px) or (bold_px is not None and e.ink.weight >= 600 and e.ink.size >= bold_px)
        (large if isbig else normal).append((r, e.id))
    for name, pool, key in (("Lowest contrast, normal text", normal, "colorTextContrastNormal"), ("Lowest contrast, large text", large, "colorTextContrastLarge")):
        if pool:
            pool.sort()
            bound = lim(rid, key)
            weak = [i for r, i in pool if bound is not None and r < bound - 0.05] or ([] if bound is not None else [pool[0][1]])
            out.append(measured(name, round(pool[0][0], 2), ">=", bound, ":1", weak, "contrast", tol=0.05))
    labels = of(s, "badge", "tag", "flag", "alert")
    bad = []
    for e in labels:
        x = hsl(e.fill) if e.fill else None
        t = hsl(e.ink.colour) if e.ink and e.ink.colour else None
        if x and t and x[1] >= 0.4 and 0.15 < x[2] < 0.85 and t[2] > x[2]:
            bad.append(e.id)
    if labels:
        out.append(fact("Solid saturated labels with light text: %d of %d" % (len(bad), len(labels)), at=bad, prop="fill", now=len(bad)))
    return out


def facts_color_7(s):
    rid = "COLOR-7"
    out = []
    marks = [e for e in of(s, "badge", "tag", "dot", "delta", "flag") if is_colour(e.fill or "") or (e.ink and is_colour(e.ink.colour))]
    only = []
    for e in marks:
        near = [c for c in s.elements if c is not e and e.parent and c.parent == e.parent and (c.kind == "icon" or c.text)]
        icon = [c for c in children_of(s, e) if c.kind == "icon"]
        if not e.text and not icon and not near:
            only.append(e.id)
    if marks:
        out.append(fact("Colour marks with no word, icon or shape: %d of %d" % (len(only), len(marks)), at=only, prop="icon", now=len(only)))
    cols = {}
    for e in marks:
        c = e.fill if is_colour(e.fill or "") else e.ink.colour
        cols.setdefault(c, e.id)
    pairs = []
    keys = list(cols)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            d = seen_apart(keys[i], keys[j])
            if d is not None:
                pairs.append((d, cols[keys[i]], cols[keys[j]]))
    if pairs:
        pairs.sort()
        out.append(measured("Closest state colours, weak colour sight", round(pairs[0][0], 1), ">=", None, "", [pairs[0][1], pairs[0][2]], "colour", tol=0))
    return out


ROLES = {"interactive": ACTIONS, "state": STATUS, "data": PLOTS, "decor": ("divider", "icon", "illustration", "chevron", "grip")}


def role_of(kind):
    return next((r for r, ks in ROLES.items() if kind in ks), "")


def sure_role(s, el_id):
    """The job of a coloured element, only where one picture can tell it: its kind names a job (a button, a status mark, a plot),
    or it is a small part (an icon, a chevron) inside such an element and takes its job. Any other element has no sure job."""
    e = s.get(el_id)
    while e is not None:
        r = role_of(e.kind)
        if r and r != "decor":
            return r
        e = s.get(e.parent) if e.parent else None
    return ""


def facts_color_8(s):
    rid = "COLOR-8"
    out = []
    items = [u for u in uses(s) if is_colour(u[0]) and u[3] != "line"]
    groups = hue_groups(items)
    roles = {u[1]: sure_role(s, u[1]) for u in items}
    if len({r for r in roles.values() if r}) < 2:
        groups = []  # the fact speaks only where at least two jobs are told for sure
    mixed = [g for g in groups if len({roles[i[1]] for i in g["items"]} - {""}) >= 2]
    if groups:
        mains, others = [], []
        for g in mixed:
            count = Counter(roles[i[1]] for i in g["items"] if roles[i[1]])
            top = "interactive" if "interactive" in count else count.most_common(1)[0][0]  # the job of the colour: pressing, else the most used
            mains += [i[1] for i in g["items"] if roles[i[1]] == top]
            others += [i[1] for i in g["items"] if roles[i[1]] and roles[i[1]] != top]
        out.append(stays(fact("Hues that do more than one job: %d of %d" % (len(mixed), len(groups)),
                             at=others, prop="colour", now=len(mixed), want=("grey",)), mains))
    data = [u for u in items if role_of(u[2]) == "data"]
    if data:
        dg = hue_groups(data)
        most = lim(rid, "colorHuesDimMax")
        extra = [u[1] for g in dg[int(most):] for u in g["items"]] if most is not None else []
        out.append(measured("Hues on data marks", len(dg), "<=", most, "", extra, "count", tol=0))
    same = [m for m in s.sets().values() if m[0].kind in BUTTONS + ("tab", "segment", "badge", "tag")]
    if same:
        odd = []
        for members in same:
            if len({(m.fill, m.border, m.radius) for m in members if m.state not in ("active", "disabled")}) > 1:
                odd += [m.id for m in members]
        out.append(fact("Controls of one set that look different: %d" % len(odd), at=odd, prop="fill", now=len(odd)))
    main = [e for e in of(s, "button-primary", "button") if is_colour(e.fill or "")]
    st = [e for e in of(s, "badge", "tag", "dot", "delta", "alert") if is_colour(e.fill or "") or (e.ink and is_colour(e.ink.colour))]
    if main and st:
        h0 = hsl(main[0].fill)[0]
        gaps = sorted((hue_gap(h0, hsl(e.fill if is_colour(e.fill or "") else e.ink.colour)[0]), e.id) for e in st)
        out.append(measured("Closest state hue to the main colour", round(gaps[0][0]), ">=", lim(rid, "colorStatusHueDistance"), "deg",
                            [i for g, i in gaps if lim(rid, "colorStatusHueDistance") is not None and g < lim(rid, "colorStatusHueDistance")], "colour", tol=0))
    return out


def facts_color_9(s):
    rid = "COLOR-9"
    photos = of(s, "image", "video", "illustration", "media", "hero")
    over = []
    for t in texts(s):
        if any(p is not t and within(t.box, p.box, 2) for p in photos):
            r = contrast_of(t)
            if r is not None:
                over.append((r, t.id))
    if not over:
        return []
    over.sort()
    return [measured("Lowest contrast of text on a photo", round(over[0][0], 2), ">=", lim("COLOR-6", "colorTextContrastNormal"), ":1",
                     [i for r, i in over if lim("COLOR-6", "colorTextContrastNormal") is not None and r < lim("COLOR-6", "colorTextContrastNormal") - 0.05], "contrast", tol=0.05),
            fact("Texts on a photo: %d" % len(over), prop="ground", now=len(over))]


def facts_color_10(s):
    rid = "COLOR-10"
    g = ground_of(s)
    x = hsl(g) if g else None
    if not x:
        return []
    f = measured("Tint of the page ground", round(x[1] * 100), "<=", None, "%", [], "ground", tol=1)
    f.says = "Page ground %s, tint %d%% at hue %d" % (g, round(x[1] * 100), round(x[0]))
    out = [f]
    if x[1] >= 0.03:
        cards = [e.id for e in of(s, "card", "panel", "list", "table", "stat") if e.fill and hsl(e.fill) and hsl(e.fill)[2] > x[2] and hsl(e.fill)[1] < x[1]]
        if cards:
            out.append(fact("White cards on a tinted page: %d" % len(cards), at=cards, prop="ground", now=len(cards)))
    return out


def facts_color_11(s):
    rid = "COLOR-11"
    lo, hi = lim(rid, "colorDefaultHueBand", "lo"), lim(rid, "colorDefaultHueBand", "hi")
    have = lo is not None and hi is not None
    btn = [e for e in of(s, "button-primary", "button") if is_colour(e.fill or "")]
    big = sorted([e for e in s.elements if is_colour(e.fill or "") and e.kind not in ("image", "video", "illustration") and e.level != "atom"],
                 key=lambda e: -e.w * e.h)
    out = []
    for name, pool in (("Hue of the main action colour", btn[:1]), ("Hue of the largest coloured field", big[:1])):
        if pool:
            h = round(hsl(pool[0].fill)[0])
            inside = have and lo <= h <= hi
            out.append(fact("%s: %d degrees" % (name, h), ("outside %s to %s degrees" % (num(lo), num(hi))) if have else "",
                            (not inside) if have else None, [pool[0].id] if (have and inside) else [], "colour", h, None, "deg"))
    return out


def facts_color_12(s):
    rid = "COLOR-12"
    g = ground_of(s)
    x = hsl(g) if g else None
    if not x or x[2] > 0.25:
        return []
    out = [fact("Page ground is dark: %s" % g, prop="ground", now=g)]
    tones = {e.fill for e in s.elements if e.fill and e.level != "atom" and rgb(e.fill)}
    out.append(measured("Surface tones on the dark screen", len(tones), ">=", None, "", [], "fill", tol=0))
    ratios = sorted((contrast_of(e), e.id) for e in texts(s) if contrast_of(e) is not None)
    if ratios:
        out.append(measured("Lowest text contrast on the dark screen", round(ratios[0][0], 2), ">=", lim(rid, "colorTextContrastNormal"), ":1",
                            [i for r, i in ratios if lim(rid, "colorTextContrastNormal") is not None and r < lim(rid, "colorTextContrastNormal") - 0.05], "contrast", tol=0.05))
    step = None
    pairs, flat = 0, []
    for e in s.elements:
        p = s.get(e.parent) if e.parent else None
        if e.fill and p is not None and p.fill and e.level != "atom" and rgb(e.fill) and rgb(p.fill):
            pairs += 1
            if (hsl(e.fill)[2] - hsl(p.fill)[2]) * 100 < (step if step is not None else 0.5):
                flat.append(e.id)
    if pairs:
        out.append(fact("Raised layers not lighter than their base: %d of %d" % (len(flat), pairs), at=flat, prop="fill", now=len(flat)))
    return out


# ---------- the rules ----------------------------------------------------------------------------------------

RULES = {
    "COLOR-1": not_still("needs the colour values in code", "Write related colours as hue, saturation and lightness", "Related colours show one shared hue"),
    "COLOR-2": entry("still", (), [
        q("few", "Does this screen use only a few greys, all steps of one grey family?",
          "The ground, a second layer, the line and the ink make a few greys of one family.",
          "Many greys that are close but not equal, or greys of different tints, are mixed on this screen.")],
        facts_color_2, "Cut the greys of {at} down to the steps of one family", "Few greys, all of one family"),
    "COLOR-3": entry("still", (), [
        q("few", "Is colour spent only on the main action, the chosen item and what needs an act?",
          "A near neutral screen where each accent colour has one job.",
          "Many accent hues, or colour on decoration, tags and every line: the eye finds no job for any."),
        q("lines", "In each list, do only the lines that ask for an act wear a state colour?",
          "Healthy lines stay in ink and grey; colour stands on the few lines that need an act.",
          "Every line of the list carries a coloured mark, also the lines that need nothing.")],
        facts_color_3, "Keep colour for the one action and what needs an act in {at}", "Colour spent on what matters"),
    "COLOR-4": not_still("needs the shade steps as values", "Raise saturation at the light and dark ends of a scale", "Shade steps keep their intensity"),
    "COLOR-5": entry("still", (), [
        q("tint", "Are the greys tinted slightly warm or cool instead of flat neutral grey?",
          "The greys lean a little to one temperature, or the look is quiet and neutral by choice.",
          "The greys are flat, lifeless neutral grey with no tint, and the look did not ask for that."),
        q("ink", "Is the text a near black of the grey family, never pure black?",
          "Text is a near black with a slight tint; lighter texts are lighter steps of it.",
          "Text is pure black.")],
        facts_color_5, "Tint the greys of {at} and use a near black for the ink", "Greys with a temperature"),
    "COLOR-6": entry("still", (), [
        q("floor", "Does every text reach the contrast that its size asks for against its ground?",
          "All texts are easy to read on their ground.",
          "Some texts, such as pale placeholders or light labels on colour, are hard to read on their ground."),
        q("labels", "Are state labels soft, dark text on a pale tint, rather than white on a solid saturated fill?",
          "State labels are ink with a mark, or dark text on a pale tint of one hue.",
          "State labels are solid saturated pills with white text that out-shout their rows.")],
        facts_color_6, "Raise the contrast of {at} to {want}", "Every text reads on its ground"),
    "COLOR-7": entry("still", (), [
        q("second", "Does each colour that carries a state, severity or category also carry a word, icon, shape or weight?",
          "Every colour mark has a second sign, so it survives without colour.",
          "Some marks differ by colour alone, such as green and red pills with no arrow or word."),
        q("apart", "Would each pair of state colours still be told apart by a person with weak colour sight?",
          "State colours differ in lightness or carry a second sign, so no two merge.",
          "Two state colours would look alike to a person with weak colour sight.")],
        facts_color_7, "Add an icon or word beside the colour marks of {at}", "Meaning never rests on colour alone"),
    "COLOR-8": entry("still", (), [
        q("role", "Does each accent colour have one job, for example blue only for what can be pressed?",
          "One colour, one job: interactive, warning and inert marks each have their own.",
          "One hue sits on actions, status marks and decoration at once and claims a kinship that is not there."),
        q("same", "Do controls with the same job look the same, in colour, shape and size?",
          "Same job, same look; only a state explains a difference.",
          "Controls of one job differ in colour, shape or radius with no state to explain it.")],
        facts_color_8, "Give each colour of {at} one job", "One colour for one job"),
    "COLOR-9": entry("still", ("image", "video", "hero", "media"), [
        q("one", "Does one text colour stay readable along the full width of each text that stands on a photo?",
          "Words sit on a calm part or on a solid box, so one colour holds from end to end.",
          "A text crosses light and dark parts of the photo and is lost along part of its width.")],
        facts_color_9, "Move the text of {at} to a calm part or a solid box", "Text on a photo stays readable"),
    "COLOR-10": entry("still", (), [
        q("white", "Is the page ground white or the lightest grey, not cream, beige or paper?",
          "The page ground is white or the lightest step of the greys.",
          "The page ground is cream or beige, often with white cards on it, and nothing asked for it.")],
        facts_color_10, "Set the page ground to white or the lightest grey", "A white or neutral ground"),
    "COLOR-11": entry("still", (), [
        q("brand", "Is the main colour of the screen a brand colour, not the default indigo or violet?",
          "The main action and the largest colour field use the brand colour, flat.",
          "The main colour is a default indigo or violet, or a purple to blue gradient, with no brand behind it.")],
        facts_color_11, "Use the brand colour for {at}", "The main colour comes from the brand"),
    "COLOR-12": entry("still", (), [
        q("steps", "On this dark screen, does each raised layer sit one step lighter than the layer below?",
          "Page, card, panel and popover each have their own tone, lighter as they rise.",
          "The layers are one near black band, or a raised layer is not lighter than its base.")],
        facts_color_12, "Lighten each raised layer of {at} by one step", "Dark layers rise in steps"),
    "COLOR-13": not_still("needs the token names", "Name colour tokens by role, not by hue", "Colour tokens named by role"),
    "COLOR-14": not_still("needs the component code", "Take every component colour from a role token", "Components use role tokens"),
    "COLOR-15": not_still("needs the token file", "Name colours in tiers: primitive, then role", "Colour names in tiers"),
}


TEXT = {
    "COLOR-2": {"say": "A screen uses a few greys, all from one family.", "qs": {
        "few": Q("Cut the number of greys", "{now} different greys are in use, and some are almost the same.", "Many near-identical greys are mixed on this screen.",
                 "Cut the {now} greys to the few that do a job: background, layer, line and text.",
                 "About four greys on the screen", "Near-identical greys look like mistakes and make the screen feel unplanned.", "Greys in use")}},
    "COLOR-3": {"say": "Colour is kept for the main button, the chosen item and what needs action.", "qs": {
        "few": Q("Keep colour for what matters", "{now} accent colours compete here, and {want} is the most. The extra ones are on {at}.",
                 "Many accent colours, or coloured decoration, compete for attention.",
                 "Turn {at} to grey. Keep colour only on {main}.",
                 "Only {main} carry colour; at most {want} hues", "When everything is coloured, nothing stands out and the eye has no place to start.", "Accent hues"),
        "lines": Q("Colour only the lines to act on", "These lines of the list carry a coloured mark: {at}.", "Every line of the list carries a coloured mark.",
                   "On {at}: draw the mark in grey on lines that need nothing. Keep colour for the lines that need action.",
                   "Colour only on lines that need action", "If every line is coloured, the lines that need action are lost in the rest.", "Lines of one set")}},
    "COLOR-5": {"say": "Greys lean a little warm or cool, and text is never pure black.", "qs": {
        "tint": Q("Tint the greys", "The median grey tint is {now} percent. The flat ones are {at}.", "The greys are flat grey with no tint.",
                  "Add a slight blue or warm tint to the flat greys, starting with {at}.",
                  "Grey tint between {want} percent", "Flat grey looks lifeless and cold next to your other colours.", "Median tint"),
        "ink": Q("Use near black for text", "These texts are pure black: {at}.", "Text is pure black, or uses many different greys.",
                 "Change {at} to {want}, a dark grey with a cool tint.",
                 "No text is pure black; the darkest is {want}", "Pure black on white is harsh and clashes with the softer greys around it.", "Text in pure black")}},
    "COLOR-6": {"say": "Every text is easy to read against its background.", "qs": {
        "floor": Q("Make the text easier to read", "These texts are hard to read, the worst at {now}:1: {at}.", "Some texts are too pale for their background.",
                   "Darken the text of {at}, or lighten its background, until it reaches {want}:1.",
                   "Every text at {want}:1 or more", "Pale text is lost on tired eyes, in bright light or with weak sight.", "Lowest contrast, normal"),
        "labels": Q("Soften the coloured labels", "These labels are white on a strong colour: {at}.", "Labels are white text on a strong solid colour.",
                    "Give {at} a pale background of the same colour, and dark text of that colour.",
                    "Dark text on a pale background", "Strong coloured labels shout louder than the row they belong to.", "Solid saturated")}},
    "COLOR-7": {"say": "A colour that carries meaning also has a word, an icon or a shape.", "qs": {
        "second": Q("Add a second sign to the colour", "These coloured marks have no word or icon: {at}.", "Some marks tell their meaning by colour alone.",
                    "Add a word or an icon, such as an arrow, to {at}.",
                    "Every coloured mark has a word or icon", "People who cannot tell the colours apart miss what the mark says.", "Colour marks with no"),
        "apart": Q("Separate the state colours", "Two state colours look almost alike with weak colour sight: {at}.", "Two state colours look almost alike with weak colour sight.",
                   "Make one of {at} clearly darker than the other.",
                   "State colours differ in lightness", "People with red-green colour blindness cannot tell the two states apart.", "Closest state")}},
    "COLOR-8": {"say": "Each colour has one job, for example blue only for what can be pressed.", "qs": {
        "role": Q("Give each colour one job", "These elements share a colour that has another job elsewhere: {at}.",
                  "One colour is used for actions, status marks and decoration.",
                  "Keep the colour on {main}. Change {at} to grey.",
                  "Only {main} carry this colour", "A repeated colour tells people two unrelated things belong together.", "Hues that do more"),
        "same": Q("Make like controls look alike", "These controls look different from others of their kind: {at}.",
                  "Controls that do the same thing differ in colour, shape or corners.",
                  "Give {at} the same fill, border and corners as the others of their kind.",
                  "One look for each kind of control", "A different look suggests a different job, and people hesitate.", "Controls of one set")}},
    "COLOR-9": {"say": "Text on a photo stays readable along its whole width.", "qs": {
        "one": Q("Make the text on the photo readable", "These texts on a photo reach only {now}:1 of contrast at worst: {at}.", "Text on a photo is lost where the photo is light or dark.",
                 "Move {at} to a plain part of the photo. Or put it on a solid box.",
                 "Text readable on every part of the photo", "Words that vanish over part of a photo cannot be read in full.", "Lowest contrast of text on a photo")}},
    "COLOR-10": {"say": "The page background is white or the lightest grey.", "qs": {
        "white": Q("Use a white page background", "The page background has a {now} percent tint, like cream or beige.", "The page background is cream or beige.",
                   "Set the page background to white or light grey; its tint is now {now} percent.",
                   "A white or light grey page background", "A cream page looks like an unchosen default and dirties white panels.", "Page ground")}},
    "COLOR-11": {"say": "The main colour is your brand colour, not a default violet.", "qs": {
        "brand": Q("Use your brand colour", "The main colour of {at} sits at {now} degrees, in the default violet range.", "The main colour is a default indigo or violet.",
                   "Set {at} to your brand colour. Draw it flat, with no gradient.",
                   "Main colour taken from the brand", "A default violet makes your product look like every other generated one.", "Hue of the main")}},
    "COLOR-12": {"say": "On a dark screen, each layer is one step lighter than the one below.", "qs": {
        "steps": Q("Lighten each raised layer", "These layers are not lighter than the layer under them: {at}.", "The dark layers blend into one near-black band.",
                   "Make {at} one step lighter than the layer they sit on.",
                   "Each layer lighter than the one below", "Without lighter steps, cards and panels melt into the background.", "Raised layers")}},
}
add_text(RULES, TEXT)

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'COLOR-1': 'Related colours are written as hue, saturation and lightness, so their link shows in the code.',
    'COLOR-4': 'Dark shades are richer, not just darker: saturation rises and the hue turns a little.',
    'COLOR-13': 'Colours are named by their role, such as text or border, not by their hue.',
    'COLOR-14': 'Components take their colour from the named roles, never from a loose colour value.',
    'COLOR-15': 'Colour names come in tiers: base colours, then roles, then the parts that use them.',
}.items():
    RULES[_id]["say"] = _say

for _sid, _skey in [('COLOR-3', 'lines'), ('COLOR-11', 'brand'), ('COLOR-2', 'few')]:  # no value or named part to give: the change stays possible
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False

for _sid, _skey in [('COLOR-8', 'same')]:  # the usual value of the others is not named by the fact: only possible
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
