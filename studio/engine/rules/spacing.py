"""Subject: spacing-systems. Also holds the geometry helpers that grouping.py and tables.py share."""
from .typography import (A, CONTROLS, TOL, at_least, at_most, clusters, contains, fact, fmt, limit, texts, worst_first)

TARGETS = ("button", "button-primary", "icon-button", "checkbox", "radio", "switch", "tab", "select", "input", "segment",
           "search", "textarea")
GLYPHS = ("more", "close", "chevron", "grip")        # drawn as a bare mark: the hit area around it is not in the picture
GROUPED = ("button-group", "segment", "tabs", "pagination", "button-row")
CONTAINERS = ("card", "panel", "side-nav", "dialog", "stat", "pricing-card", "popover", "menu", "alert", "form", "list-item")
PADDED = ("card", "panel", "side-nav", "dialog", "stat", "pricing-card", "popover", "alert", "form")


# ---------------------------------------------------------------- geometry shared by the group
def kids(s, e):
    return s.children(e.id) or [x for x in s.inside(e.id) if x.parent == e.id]


def padding(s, e):
    """(left, top, right, bottom) between the box of e and everything inside it, or None."""
    K = [k for k in (kids(s, e) or s.inside(e.id)) if k.w > 0 and k.h > 0]
    if not K:
        return None
    return tuple(max(0.0, v) for v in (min(k.box[0] for k in K) - e.box[0], min(k.box[1] for k in K) - e.box[1],
                                      e.box[2] - max(k.box[2] for k in K), e.box[3] - max(k.box[3] for k in K)))


def overlap(a0, a1, b0, b1):
    return min(a1, b1) - max(a0, b0)


def gaps(s):
    """(value, axis, a, b): the clear space from each element to its nearest sibling below and to its right."""
    out = []
    by = {}
    for e in s.elements:
        by.setdefault(e.parent, []).append(e)
    for P, L in by.items():
        for a in L:
            below = [b for b in L if b is not a and b.box[1] >= a.box[3] - TOL and overlap(a.box[0], a.box[2], b.box[0], b.box[2]) > 0]
            if below:
                b = min(below, key=lambda b: b.box[1])
                out.append((max(0.0, b.box[1] - a.box[3]), "y", a, b))
            right = [b for b in L if b is not a and b.box[0] >= a.box[2] - TOL and overlap(a.box[1], a.box[3], b.box[1], b.box[3]) > 0]
            if right:
                b = min(right, key=lambda b: b.box[0])
                out.append((max(0.0, b.box[0] - a.box[2]), "x", a, b))
    return out


def stacks(s):
    """For each parent: its children in one vertical stack, top first, with the gaps between them."""
    by = {}
    for e in s.elements:
        by.setdefault(e.parent, []).append(e)
    out = []
    for P, L in by.items():
        L = sorted(L, key=lambda e: (e.box[1], e.box[0]))
        chain = []
        for e in L:
            if chain and e.box[1] >= chain[-1].box[3] - TOL and overlap(chain[-1].box[0], chain[-1].box[2], e.box[0], e.box[2]) > 0:
                chain.append(e)
            elif not chain:
                chain.append(e)
            else:
                if len(chain) >= 3:
                    out.append(chain)
                chain = [e]
        if len(chain) >= 3:
            out.append(chain)
    return out


def chain_gaps(chain):
    return [max(0.0, b.box[1] - a.box[3]) for a, b in zip(chain, chain[1:])]


# ---------------------------------------------------------------- SPACE-1
def facts_space_1(s):
    out = []
    least = limit("SPACE-1", "spaceDensityPanelPad", 16, "lo")
    P = []
    for c in [e for e in s.elements if e.kind in PADDED and (e.fill or e.border or e.shadow)]:
        p = padding(s, c)
        if p:
            P.append((min(p), c))
    if P:
        low = min(P, key=lambda x: x[0])
        out.append(fact("Smallest padding inside a card or panel: %s px" % fmt(low[0]), at_least(least, "px"),
                        low[0] >= least - TOL, worst_first([x for x in P if x[0] < least - TOL] or [low]), "inset", round(low[0], 1),
                        (least, None), "px"))
    sec_least = limit("SPACE-1", "spaceDensitySectionGap", 32, "lo")
    top = [e for e in s.children("") if e.level == "organism"]
    top.sort(key=lambda e: e.box[1])
    G = [(b.box[1] - a.box[3], b) for a, b in zip(top, top[1:]) if b.box[1] >= a.box[3] and overlap(a.box[0], a.box[2], b.box[0], b.box[2]) > 0]
    if G:
        low = min(G, key=lambda x: x[0])
        out.append(fact("Smallest gap between sections: %s px" % fmt(low[0]), at_least(sec_least, "px"), low[0] >= sec_least - TOL,
                        worst_first([g for g in G if g[0] < sec_least - TOL]), "gap", round(low[0], 1), (sec_least, None), "px"))
    return out


# ---------------------------------------------------------------- SPACE-2
def spacing_values(s):
    vals = [(g, a, b) for g, _, a, b in gaps(s) if g >= 2]
    for c in [e for e in s.elements if e.kind in CONTAINERS]:
        p = padding(s, c)
        if p:
            vals += [(v, c, c) for v in p if v >= 2]
    return vals


SPACE_TOL = 2 * TOL      # two spacing values within 2 px are one value: each is a measure from pixels, off by about 1 px


def merged(V):
    """The spacing values of the screen merged within the tolerance: [(mean, [(value, a, b), ...]), ...]."""
    out = []
    for item in sorted(V, key=lambda v: v[0]):
        if out and item[0] - out[-1][1][0][0] <= SPACE_TOL:
            out[-1][1].append(item)
        else:
            out.append((0.0, [item]))
    return [(sum(i[0] for i in L) / len(L), L) for _, L in out]


def facts_space_2(s):
    V = spacing_values(s)
    if len(V) < 4:
        return []
    out = []
    most = limit("SPACE-2", "spaceDistinctSet", 8, "hi")
    step = limit("SPACE-2", "spaceStepGrowth", 25, "lo") / 100
    M = merged(V)
    strays = [x for _, L in M if len(L) == 1 for x in L]
    out.append(fact("Spacing values in use: %d, %d of them used once" % (len(M), len(strays)), at_most(most, "values"), len(M) <= most,
                    [x.id for _, a, b in strays for x in (a, b)], "gap", len(M), (None, most), "spacing values"))
    close = [(a, b) for a, b in zip(M, M[1:]) if (b[0] - a[0]) / max(a[0], 1) < step]
    out.append(fact("Neighbouring spacing steps less than %d percent apart: %d" % (round(step * 100), len(close)), "none", not close,
                    [x.id for a, b in close for _, L in (a, b) for _, p, q in L for x in (p, q)],
                    "gap", len(close), (None, 0), "pairs"))
    return out


# ---------------------------------------------------------------- SPACE-3
def facts_space_3(s):
    V = spacing_values(s)
    if len(V) < 4:
        return []
    out = []
    band = limit("SPACE-3", "spaceNearDupTol", 20, "hi") / 100
    M = merged(V)
    cl = [m for m, _ in M]
    twins = [(a, b) for a, b in zip(M, M[1:]) if (b[0] - a[0]) / max(a[0], 1) < band]
    out.append(fact("Spacing values within %d percent of each other but not equal: %d pairs" % (round(band * 100), len(twins)),
                    "none", not twins, [x.id for a, b in twins for _, L in (a, b) for _, p, q in L for x in (p, q)],
                    "gap", len(twins), (None, 0), "pairs"))
    odd = []
    for like, L in s.sets().items():
        ps = [(min(p) if (p := padding(s, e)) else None, e) for e in L if e.kind in CONTAINERS]
        ps = [(v, e) for v, e in ps if v is not None]
        if len(ps) > 1 and max(v for v, _ in ps) - min(v for v, _ in ps) > TOL:
            odd.append((like, ps))
    out.append(fact("Sets of alike boxes whose padding differs: %d" % len(odd), "none", not odd,
                    [e.id for _, ps in odd for _, e in ps], "inset", len(odd), (None, 0), "sets"))
    if len(V) >= limit("SPACE-3", "oneValueMin", 6, "lo") and len(cl) == 1:
        out.append(fact("One spacing value for every gap: %s px" % fmt(cl[0]), "at least 2 steps", False,
                        [x.id for _, a, b in V for x in (a, b)], "gap", round(cl[0], 1), None, "px"))
    nested = [(e) for e in s.elements if e.radius and e.parent and (p := s.get(e.parent)) and p.radius
              and abs(p.radius - e.radius) <= TOL]
    out.append(fact("Boxes with the same corner radius as the box around them: %d" % len(nested), "none", not nested,
                    [e.id for e in nested], "radius", len(nested), (None, 0), "boxes"))
    return out


def label_float(s):
    """(labels that have an item above and one below, those nearer the item above than the one they name)."""
    lab, n = [], 0
    for a, b in [(g[2], g[3]) for g in gaps(s) if g[1] == "y"]:
        if a.kind == "label":
            above = [x for x in s.elements if x.parent == a.parent and x is not a and x.box[3] <= a.box[1] + TOL
                     and overlap(x.box[0], x.box[2], a.box[0], a.box[2]) > 0]
            if above:
                n += 1
                up = a.box[1] - max(x.box[3] for x in above)
                down = b.box[1] - a.box[3]
                if up <= down + TOL:
                    lab.append((down - up, a))
    return n, lab


# ---------------------------------------------------------------- SPACE-4
def facts_space_4(s):
    out = []
    ratio_least = limit("SPACE-4", "spaceGroupRatio", 2.1, "lo")
    worst = None
    for chain in stacks(s):
        if len({e.kind for e in chain}) < 2:
            continue
        g = chain_gaps(chain)
        lo, hi = min(g), max(g)
        if lo <= 0:
            continue
        r = hi / lo
        if worst is None or r < worst[0]:
            worst = (r, lo, hi, chain)
    if worst:
        r, lo, hi, chain = worst
        out.append(fact("Gap between groups to gap inside a group: %s to 1 (%s and %s px)" % (fmt(r), fmt(hi), fmt(lo)),
                        at_least(ratio_least, "to 1"), r >= ratio_least - 0.05, [e.id for e in chain], "gap", round(r, 1),
                        (ratio_least, None), "to 1"))
    n, lab = label_float(s)
    if n:
        out.append(fact("Labels as near the item above as the one they name: %d of %d" % (len(lab), n), "none", not lab,
                        worst_first(lab, True), "gap", len(lab), (None, 0), "labels"))
    heads = []
    nh = 0
    for g, ax, a, b in gaps(s):
        if ax == "y" and a.kind in ("title", "section-header") and a.level == "atom":
            above = [x for x in s.elements if x.parent == a.parent and x is not a and x.box[3] <= a.box[1] + TOL
                     and overlap(x.box[0], x.box[2], a.box[0], a.box[2]) > 0]
            if above:
                nh += 1
                up = a.box[1] - max(x.box[3] for x in above)
                if up < g - TOL:
                    heads.append((g - up, a))
    if nh:
        out.append(fact("Headings with less room above than below: %d of %d" % (len(heads), nh), "none", not heads,
                        worst_first(heads, True), "gap", len(heads), (None, 0), "headings"))
    return out


# ---------------------------------------------------------------- SPACE-5
def facts_space_5(s):
    fields = s.of("input", "select", "textarea", "search")
    labels = s.of("label")
    bad, n = [], 0
    mols = [m for m in s.of("field") if any(x.kind == "label" for x in s.inside(m.id))]
    for m in mols:
        inner = [x for x in s.inside(m.id) if x.level == "atom" and x.w > 0]
        lab = [x for x in inner if x.kind == "label"]
        rest = [x for x in inner if x.kind != "label" and x.box[1] >= lab[0].box[3] - TOL]
        nxt = [o for o in mols if o is not m and o.box[1] >= m.box[3] - TOL and overlap(o.box[0], o.box[2], m.box[0], m.box[2]) > 0]
        if lab and rest and nxt:
            n += 1
            d_own = min(x.box[1] for x in rest) - lab[0].box[3]
            d_other = min(o.box[1] for o in nxt) - max(x.box[3] for x in inner)
            if d_other <= d_own + TOL:
                bad.append((d_own - d_other, m))
    for f in fields:
        own = [l for l in labels if l.box[3] <= f.box[1] + TOL and overlap(l.box[0], l.box[2], f.box[0], f.box[2]) > 0]
        other = [l for l in labels if l.box[1] >= f.box[3] - TOL and overlap(l.box[0], l.box[2], f.box[0], f.box[2]) > 0]
        if own and other:
            n += 1
            d_own = f.box[1] - max(l.box[3] for l in own)
            d_other = min(l.box[1] for l in other) - f.box[3]
            if d_other <= d_own + TOL:
                bad.append((d_own - d_other, f))
    if not n:
        return []
    return [fact("Fields as near the next label as their own: %d of %d" % (len(bad), n), "none", not bad, worst_first(bad, True),
                 "gap", len(bad), (None, 0), "fields")]


# ---------------------------------------------------------------- SPACE-6
def facts_space_6(s):
    T = [e for e in s.elements if e.kind in TARGETS and min(e.w, e.h) >= 8]
    G = [e for e in s.elements if e.kind in GLYPHS and e.w > 0]
    if not T and not G:
        return []
    touch = s.device in ("phone", "tablet")
    floor = limit("SPACE-6", "spaceTouchFloor" if touch else "spacePointerFloor", 44 if touch else 32, "lo")
    never = limit("SPACE-6", "spaceNeverUnder", 24, "lo")
    sep = limit("SPACE-6", "spaceAdjGap", 8, "lo")
    out = []
    if T:
        small = [(e.side, e) for e in T if e.side < floor - TOL]            # a control is measured on its own box, never on its text
        low = min(e.side for e in T)
        out.append(fact("Smallest target: %s px on its short side" % fmt(low), at_least(floor, "px") + ", never under %s px" % fmt(never),
                        not small, worst_first(small) or [min(T, key=lambda e: e.side).id], "height", round(low, 1),
                        (floor, None), "px"))
    if G:
        mark = min(G, key=lambda e: min(e.w, e.h))
        out.append(fact("Icon-only controls: %d, the smallest mark %s px (the hit area is not measured)" % (len(G), fmt(min(mark.w, mark.h))),
                        "", None, [e.id for e in sorted(G, key=lambda e: min(e.w, e.h))], "height", round(min(mark.w, mark.h), 1), None, "px"))
    close = []
    for i, a in enumerate(T):
        for b in T[i + 1:]:
            if a.parent == b.parent and (s.get(a.parent) and s.get(a.parent).kind in GROUPED):
                continue
            gx = max(a.box[0], b.box[0]) - min(a.box[2], b.box[2])
            gy = max(a.box[1], b.box[1]) - min(a.box[3], b.box[3])
            if (gx >= 0 and overlap(a.box[1], a.box[3], b.box[1], b.box[3]) > 0 and gx < sep - TOL) or \
               (gy >= 0 and overlap(a.box[0], a.box[2], b.box[0], b.box[2]) > 0 and gy < sep - TOL):
                close.append((min(gx if gx >= 0 else 1e9, gy if gy >= 0 else 1e9), a, b))
    if T:
        out.append(fact("Neighbouring targets closer than %s px: %d pairs" % (fmt(sep), len(close)), at_least(sep, "px") + " between", not close,
                        [x.id for _, a, b in sorted(close, key=lambda c: c[0]) for x in (a, b)], "gap",
                        round(min((c[0] for c in close), default=sep), 1), (sep, None), "px"))
    return out


# ---------------------------------------------------------------- SPACE-7
def facts_space_7(s):
    T = texts(s)
    if not T or not s.width:
        return []
    out = []
    inset = limit("SPACE-7", "spaceTextInsetMin", 8, "lo")
    ins = []
    for e in T:
        box = [c for c in s.elements if c is not e and (c.fill or c.border) and c.level != "atom" or (c.kind in CONTROLS and c is not e)]
        box = [c for c in box if contains(c.box, e.box) and c.w < 0.98 * s.width]
        if box:
            c = min(box, key=lambda c: c.w * c.h)
            ins.append((max(0.0, min(e.box[0] - c.box[0], e.box[1] - c.box[1], c.box[2] - e.box[2], c.box[3] - e.box[3])), e))
    if ins:
        low = min(ins, key=lambda x: x[0])
        bad = [x for x in ins if x[0] < inset - TOL]
        out.append(fact("Text closest to the edge of its box: %s px" % fmt(low[0]), at_least(inset, "px"), not bad,
                        worst_first(bad) or [low[1].id], "inset", round(low[0], 1), (inset, None), "px"))
    edge = limit("SPACE-7", "spaceWindowEdgePhone" if s.width <= limit("SPACE-7", "spacePhoneWidthMax", 480, "hi") else "spaceWindowEdgeMin", 12 if s.width <= 480 else 16, "lo")
    e_ = [(min(e.box[0], s.width - e.box[2]), e) for e in T]
    low = min(e_, key=lambda x: x[0])
    bad = [x for x in e_ if x[0] < edge - TOL]
    out.append(fact("Text closest to the window edge: %s px" % fmt(low[0]), at_least(edge, "px"), not bad,
                    worst_first(bad) or [low[1].id], "inset", round(low[0], 1), (edge, None), "px"))
    chrome = ("side-nav", "top-bar", "bottom-nav", "site-footer", "toolbar", "status-bar")
    side = [e for e in s.of("side-nav") if e.h > e.w and e.box[2] < 0.5 * s.width]
    edge_l = max((e.box[2] for e in side), default=0.0)
    body = [e for e in s.elements if e.level == "organism" and e.kind not in chrome and e.w < 0.98 * s.width and e.w > 0
            and e.box[0] >= edge_l - TOL]
    if body:
        left = min(e.box[0] for e in body) - edge_l
        right = s.width - max(e.box[2] for e in body)
        d = abs(left - right)
        delta = limit("SPACE-7", "spaceSideMarginDelta", 1, "hi")
        out.append(fact("Side margins: %s px at the left, %s px at the right" % (fmt(left), fmt(right)), "equal within %s px" % fmt(delta),
                        d <= delta, [min(body, key=lambda e: e.box[0]).id, max(body, key=lambda e: e.box[2]).id], "inset",
                        round(d, 1), (None, delta), "px"))
    return out


RULES = {
    "SPACE-1": {
        "seen": "still", "about": (), "say": "Cards and sections have room around their content, not just enough to avoid touching.",
        "ask": [
            A("room", "Do cards and panels have room between their edge and their content?", "Padding is generous and the card reads calm.",
              "Content sits at the bare edge of its box.", "Add room inside cards", "The padding inside {at} is only {now}. It needs {want}.",
              "Content sits at the bare edge of its box.", "Set the padding of {at} to {want}.", "Cards have room around their content",
              "Content at the edge of its box looks cramped and is tiring to read.", ("Smallest padding",)),
            A("sections", "Do the sections of the page stand clearly apart?", "A clear gap separates each section.",
              "Sections sit almost against each other.", "Add space between sections", "The gap near {at} is only {now}. Sections need {want}.",
              "Sections sit almost against each other.", "Set the gap between the sections at {at} to {want}.", "Sections stand clearly apart",
              "Sections that touch blur into one block.", ("Smallest gap between sections",))],
        "facts": facts_space_1, "fix": "Give {at} {want} of padding", "kept": "Room around content"},
    "SPACE-2": {
        "seen": "still", "about": (), "say": "Gaps and paddings come from a few repeated values, each clearly bigger than the one before.",
        "ask": [
            A("values", "Does the screen use only a few different spacing values?", "A few values repeat everywhere.",
              "Many scattered values are in use.", "Reuse a few spacing values", "The screen uses {now}. The odd ones are near {at}.",
              "Many scattered spacing values are in use.", "Set the spacing near {at} to a value that already repeats on the screen. Keep {want}.",
              "A few spacing values repeat", "Scattered values look careless, and nobody can keep them in step.", ("Spacing values in use",)),
            A("steps", "Is each spacing value clearly bigger than the one before it?", "Neighbouring values differ by a quarter or more.",
              "Two values differ by only a few pixels.", "Merge spacing values that are almost equal",
              "Almost equal spacing values: {now}, near {at}.", "Two spacing values differ by only a few pixels.",
              "Merge the almost equal values near {at} into one value.", "Each spacing value is clearly different",
              "A difference of a few pixels cannot be seen, but it is a cost to keep.", ("Neighbouring spacing steps",))],
        "facts": facts_space_2, "fix": "Move the spacing of {at} onto the repeated values", "kept": "Spacing comes from a few values"},
    "SPACE-3": {
        "seen": "still", "about": (), "say": "Nearly equal spacings become exactly equal, and there are at least two spacing steps.",
        "ask": [
            A("same", "Where two spacings are meant to match, do they match exactly?", "Alike gaps are identical.",
              "Two gaps differ by a pixel or two for no reason.", "Make almost equal spacings equal",
              "Almost equal gaps that are not the same: {now}, near {at}.", "Two gaps differ by a few pixels for no reason.",
              "Set the almost equal spacings near {at} to one value.", "Alike gaps are identical",
              "Gaps that differ by a few pixels look like a slip.", ("Spacing values within",)),
            A("boxes", "Do alike boxes share one padding?", "Every box of one kind has the same padding.",
              "Boxes of one kind have different paddings.", "Give alike boxes one padding",
              "Sets of alike boxes with different padding: {now}. They are {at}.", "Boxes of one kind have different paddings.",
              "Give the alike boxes in {at} the same padding.", "Alike boxes share one padding", "Boxes of one kind with different padding look unfinished.",
              ("Sets of alike boxes",)),
            A("steps", "Does the screen use at least two clearly different spacing steps?", "Small gaps inside groups, larger gaps between them.",
              "Every gap on the screen is the same.", "Use two or more spacing steps", "Every gap on the screen is {now}.",
              "Every gap on the screen is the same.", "Make gaps inside groups smaller and gaps between groups larger; all gaps are now {now}.", "Small gaps inside, larger gaps between",
              "When all gaps match, nothing tells which things belong together.", ("One spacing value",)),
            A("radius", "Does each box inside another box have a smaller corner radius than the box around it?", "Inner corners are tighter than outer corners.",
              "An inner box has the same corner radius as its container.", "Tighten the corners of inner boxes",
              "At {at}, the corner radius equals that of the box around it.", "An inner box has the same corner radius as its container.",
              "Reduce the corner radius of {at} so it is smaller than its container.", "Inner corners are tighter",
              "Equal corners on nested boxes leave an uneven gap at the corners.", ("Boxes with the same corner",))],
        "facts": facts_space_3, "fix": "Make the padding of {at} identical", "kept": "Alike things share one value"},
    "SPACE-4": {
        "seen": "still", "about": (), "say": "The space inside a group is smaller than the space between groups.",
        "ask": [
            A("within", "Is the space inside each group clearly smaller than the space between groups?", "Groups read at a glance because the gap between them is larger.",
              "Gaps are equal, so group membership is unclear.", "Make gaps between groups larger",
              "Space between groups against space inside them is {now} at {at}. It needs {want}.", "Gaps are equal, so groups blur together.",
              "Increase the space between the groups at {at}, or reduce the space inside them.", "Groups are clearly apart",
              "When gaps are equal, people cannot see which things belong together.", ("Gap between groups",)),
            A("label", "Does each label stand nearer to what it names than to the item above?", "Each label is close to its own field.",
              "A label floats halfway between two fields.", "Move labels closer to their field",
              "At {at}, the label stands as near the item above as the field it names.", "A label floats halfway between two fields.",
              "Add space above {at} and keep it close to its own field.", "Each label sits by its own field",
              "A label between two fields leaves people unsure which one it names.", ("Labels as near",)),
            A("heading", "Does each heading have more room above it than below it?", "A heading hugs the content it opens.",
              "A heading is as near the content above as the content below.", "Put more space above headings",
              "At {at}, the heading has less room above than below.", "A heading is as near the content above as the content below.",
              "Add space above {at} and keep it close to the content it opens.", "Headings stand with their content",
              "A heading closer to the text above reads as the end of it.", ("Headings with less",))],
        "facts": facts_space_4, "fix": "Set the gap between groups of {at} to {want}", "kept": "Space between groups is larger"},
    "SPACE-5": {
        "seen": "still", "about": (), "say": "Each control stands nearest to its own label.",
        "ask": [A("nearest", "Is the nearest neighbour of each control its own label?", "Each control sits next to its own label.",
                  "A control sits as near another label as its own.", "Move controls next to their own label",
                  "At {at}, the field stands as near the next label as its own.", "A control sits as near another label as its own.",
                  "Move {at} closer to its own label, or add space above the next label.", "Each control sits by its own label",
                  "A control between two labels leaves people unsure which one it belongs to.", ("Fields as near",))],
        "facts": facts_space_5, "fix": "Move {at} nearer its own label", "kept": "Controls sit by their own labels"},
    "SPACE-6": {
        "seen": "still", "about": (), "say": "Buttons and controls are big enough to press, and apart from each other.",
        "ask": [
            A("size", "Is every button, switch and tab big enough to hit with ease?", "Targets are comfortably large.",
              "Some targets are small.", "Enlarge small buttons", "At {at}, the control is only {now} on its short side. Targets need {want}.",
              "Some buttons or controls are too small to hit.", "Enlarge {at} to {want} on both sides.", "Every button is big enough to press",
              "Small targets get missed, and people press the wrong one.", ("Smallest target",)),
            A("apart", "Do neighbouring controls have clear room between them?", "Controls have a clear gutter.", "Two controls nearly touch.",
              "Space out neighbouring controls", "At {at}, the gap between controls is {now}. It needs {want}.", "Two controls nearly touch.",
              "Move the controls {at} apart to {want}.", "Controls have clear room between them",
              "Controls that nearly touch get pressed by mistake.", ("Neighbouring targets",))],
        "facts": facts_space_6, "fix": "Enlarge {at} to {want}", "kept": "Targets are large and apart"},
    "SPACE-7": {
        "seen": "still", "about": (), "say": "Text keeps clear of box edges and the window edge, and both page margins match.",
        "ask": [
            A("box", "Does text keep clear of the edge of its box?", "Text has air inside chips and cards.", "Text touches its border.",
              "Add padding inside boxes", "The text of {at} is {now} from the edge of its box. It needs {want}.", "Text touches the border of its box.",
              "Add padding around the text of {at} to reach {want}.", "Text has room inside its box", "Text touching its border looks squeezed.",
              ("Text closest to the edge of its box",)),
            A("edge", "Does text keep clear of the window edge?", "Text stands well inside the window.", "Text touches the window edge.",
              "Keep text off the window edge", "The text of {at} is {now} from the window edge. It needs {want}.", "Text touches the window edge.",
              "Add margin so the text of {at} stands {want} from the window edge.", "Text stands clear of the window edge",
              "Text at the window edge is hard to read and easy to cut off.", ("Text closest to the window",)),
            A("margins", "Are the left and right page margins equal?", "Both side margins match.", "One side margin is wider than the other.",
              "Make the side margins equal", "The left and right page margins differ by {now}.", "One side margin is wider than the other.",
              "Set the left and right page margins to one value; they differ by {now}.", "Both side margins match",
              "Uneven margins make the page look pushed to one side.", ("Side margins",))],
        "facts": facts_space_7, "fix": "Inset the text of {at} by {want}", "kept": "Text keeps clear of edges"},
}
