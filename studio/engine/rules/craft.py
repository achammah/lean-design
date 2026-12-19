"""Questions and calculations for the subject "aesthetic usability and craft" (13 rules). Helpers come from layout_balance.py."""
import re

from .layout_balance import PX, _area, _atoms_in, _check, _cluster, _cx, _cy, _fact, _ids, _lim, _lo, _merge, _n, _overlap, _pl, _q, _sets, _want

_FAMILY = 2.0     # rounded radii up to this multiple of each other are one family (6 and 8 px, not 4 and 16)
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⬆⬇]")
FIGURE = ("plot-spark", "plot-bars", "plot-line", "plot-area", "plot-ring", "plot-hbars", "plot-gauge", "progress-bar", "progress-ring", "delta", "compare")
HOLDERS = ("card", "list-item", "panel", "alert", "stat", "pricing-card", "message")


# ---- CRAFT-1 -------------------------------------------------------------------------------------------------
def _gaps(s):
    """The free spaces between neighbours that stand in one parent: stacked (vertical) and side by side (horizontal)."""
    out = []
    groups = {}
    for e in s.elements:
        if e.kind != "divider": groups.setdefault(e.parent, []).append(e)
    for p, es in groups.items():
        for axis in (1, 0):
            es2 = sorted(es, key=lambda e: e.box[axis])
            for a, b in zip(es2, es2[1:]):
                ow = _overlap(a.box, b.box)
                across = ow[0] if axis == 1 else ow[1]            # they share a span across the axis, so they are neighbours in a line
                gap = b.box[axis] - a.box[axis + 2]
                if across > PX and gap > PX: out.append((gap, a, b))
    return out


def facts_craft_1(s):
    scale = _lim("CRAFT-1", "craftSpacingScale")
    gaps = _gaps(s)
    if not gaps: return []
    n_min = _lo(_lim("CRAFT-1", "craftSpacingSampleMin"))
    out = []
    if scale:
        base = min(scale) if isinstance(scale, (list, tuple)) else scale
        off = [(g, a, b) for g, a, b in gaps if min(g % base, base - g % base) > PX]
        out.append(_fact("%d of %d gaps lie off the scale of %s px" % (len(off), len(gaps), "/".join(_n(v) for v in (scale if isinstance(scale, (list, tuple)) else [scale]))),
                         "every gap on the scale" + (" (a sample of %s or more)" % _n(n_min) if n_min else ""), not off, [x.id for _, a, b in off for x in (a, b)],
                         "gap", len(off), (0, 0), "gaps"))
    return out


# ---- CRAFT-3 -------------------------------------------------------------------------------------------------
def facts_craft_3(s):
    rad = [(e, round(e.radius)) for e in s.elements if e.kind in ("card", "button", "button-primary", "input", "select", "field", "panel", "dialog", "tag") and e.radius is not None]
    if not rad: return []
    vals = sorted({r for _, r in rad})
    # one convention: square, or rounded within one family (a small control and a larger card may differ a little)
    family = all(v > PX for v in vals) and max(vals) <= _FAMILY * min(vals) or len(vals) == 1
    by = {}
    for e, r in rad: by.setdefault(r, []).append(e.id)
    least = min(by, key=lambda r: len(by[r])) if len(vals) > 1 else vals[0]
    return [_fact("Cards, buttons and fields use %d corner radius%s: %s px" % (len(vals), "" if len(vals) == 1 else "es", ", ".join(_n(v) for v in vals[:6])), "one radius convention", family,
                  by[least] if not family else [], "radius", len(vals), (1, 1), "radii")]


# ---- CRAFT-5 -------------------------------------------------------------------------------------------------
def facts_craft_5(s):
    out = []
    wmin = _lo(_lim("CRAFT-5", "craftSideBarWidth"))
    bars = []
    for p in (e for e in s.elements if e.kind in HOLDERS):
        for c in s.inside(p.id):
            if c.fill and c.h > 3 * c.w and (wmin is None or c.w >= wmin - PX) and (abs(c.box[0] - p.box[0]) <= PX or abs(c.box[2] - p.box[2]) <= PX) and c.w < p.w / 4:
                bars.append((p, c))
        if re.search(r"\b(left|right)\b", p.border or ""): bars.append((p, p))
    if any(e.kind in HOLDERS for e in s.elements):
        out.append(_fact("%d card%s carry a coloured bar down one side" % (len(bars), "" if len(bars) == 1 else "s"), "none from %s px wide" % _n(wmin) if wmin is not None else "none", not bars,
                         [c.id for _, c in bars], "remove", len(bars), (0, 0), "bars"))
    seen, grads = set(), []
    for e in s.elements:
        if "gradient" in (e.fill or "").lower() and (e.like or e.id) not in seen:
            seen.add(e.like or e.id); grads.append(e)
    if grads:
        lt, ok = _check("CRAFT-5", "craftGradientSurfaces", "max", len(grads))
        out.append(_fact("%d gradient surface%s" % (len(grads), "" if len(grads) == 1 else "s"), lt, ok, _ids(grads[1:]), "fill", len(grads), _want("CRAFT-5", "craftGradientSurfaces", "max"), "surfaces"))
    tinted = []
    for e in s.of("stat"):
        p = s.get(e.parent)
        if e.fill and (p is None or e.fill != p.fill): tinted.append(e)
    if tinted:
        out.append(_fact("%d tile%s of figures lie on a tint" % (len(tinted), "" if len(tinted) == 1 else "s"), "", None, _ids(tinted), "fill", len(tinted), None, "tiles"))
    return out


# ---- CRAFT-6 -------------------------------------------------------------------------------------------------
def facts_craft_6(s):
    out = []
    stats = s.of("stat")
    if stats:
        bare = []
        for e in stats:
            kinds = {a.kind for a in s.inside(e.id)}
            if "value" in kinds and not kinds & set(FIGURE): bare.append(e)
        out.append(_fact("%d of %d figure tiles show a bare number" % (len(bare), len(stats)), "", None, _ids(bare), "add", len(bare), ("picture",), "tiles"))
    for d in s.of("diagram"):
        nodes = [e for e in s.children(d.id) if e.kind != "divider"]
        lt, ok = _check("CRAFT-6", "craftDiagramNodesMax", "max", len(nodes))
        out.append(_fact("The diagram holds %s" % _pl(len(nodes), "node"), lt, ok, [d.id], "count", len(nodes), _want("CRAFT-6", "craftDiagramNodesMax", "max"), "nodes"))
    return out


# ---- CRAFT-7 -------------------------------------------------------------------------------------------------
def _empty_share(s, cell=20.0):
    """The share of the window that the largest empty rectangle takes. Cells that any content touches are filled."""
    cols, rows = max(1, int(s.width // cell)), max(1, int(s.height // cell))
    grid = [[0] * cols for _ in range(rows)]
    for e in s.elements:
        if e.level != "atom" and e.kind not in ("image", "chart"): continue
        x0, x1 = int(max(0, e.box[0]) // cell), int(min(s.width - 1, e.box[2]) // cell)
        y0, y1 = int(max(0, e.box[1]) // cell), int(min(s.height - 1, e.box[3]) // cell)
        for y in range(y0, min(rows - 1, y1) + 1):
            for x in range(x0, min(cols - 1, x1) + 1): grid[y][x] = 1
    best, where, h = 0, None, [0] * cols
    for y in range(rows):
        h = [0 if grid[y][x] else h[x] + 1 for x in range(cols)]
        st = []
        for x in range(cols + 1):
            cur = h[x] if x < cols else 0
            while st and h[st[-1]] >= cur:
                hh = h[st.pop()]
                l = st[-1] + 1 if st else 0
                if hh * (x - l) > best: best, where = hh * (x - l), (l, y - hh + 1, x, y + 1)
            st.append(x)
    return best / (cols * rows), where, cell


def facts_craft_7(s):
    if not [e for e in s.elements if e.level == "atom"] or s.width <= 0: return []
    share, where, cell = _empty_share(s)
    pct = 100 * share
    v = _lim("CRAFT-7", "craftEmptyAreaShareMax")
    lt, ok = ("", None) if v is None else ("under %s%%" % _n(_hi_(v)), pct < _hi_(v))
    return [_fact("The largest empty area takes %d%% of the window" % round(pct), lt, ok, [], "add", round(pct), (None, _hi_(v)) if v is not None else None, "%")]


def _hi_(v): return max(v) if isinstance(v, (list, tuple)) else v


# ---- CRAFT-9 -------------------------------------------------------------------------------------------------
def facts_craft_9(s):
    out = []
    pics = [e for e in s.elements if e.kind in ("image", "media", "video", "illustration") and e.h > 0]
    rows = {}
    for e in pics: rows.setdefault(round(e.box[1] / 10), []).append(e)
    for r in rows.values():
        if len(r) < 2: continue
        ratios = sorted({round(e.w / e.h, 1) for e in r})
        sizes = max(e.w for e in r) - min(e.w for e in r)
        out.append(_fact("%d pictures in a row, %d aspect ratio%s: %s" % (len(r), len(ratios), "" if len(ratios) == 1 else "s", ", ".join(_n(x) for x in ratios[:4])), "one ratio and one size per row",
                         len(ratios) == 1 and sizes <= PX, [e.id for e in r if round(e.w / e.h, 1) != max(set(round(x.w / x.h, 1) for x in r), key=lambda v: sum(1 for x in r if round(x.w / x.h, 1) == v))], "kind", len(ratios), (1, 1), "ratios"))
        break
    small, lowest = [], None
    tmin = _lo(_lim("CRAFT-9", "craftScreenshotTextMin"))
    for im in s.of("image", "media"):
        for t in s.inside(im.id):
            if t.ink and t.text and t.ink.size > 0:
                if lowest is None or t.ink.size < lowest.ink.size: lowest = t
                if tmin is not None and t.ink.size < tmin - PX / 2: small.append(t)
    if lowest is not None:
        lt, ok = _check("CRAFT-9", "craftScreenshotTextMin", "min", lowest.ink.size, "px")
        out.append(_fact("Smallest text inside a picture: %s px" % _n(lowest.ink.size), lt, ok, [lowest.id] + _ids(small[:5]), "size", lowest.ink.size, _want("CRAFT-9", "craftScreenshotTextMin", "min"), "px"))
    return out


# ---- CRAFT-11 ------------------------------------------------------------------------------------------------
def facts_craft_11(s):
    out = []
    tiles = []
    for p in (e for e in s.elements if e.kind in HOLDERS):
        ic = [c for c in s.inside(p.id) if c.kind == "icon" and (c.fill or (s.get(c.parent) and s.get(c.parent) is not p and s.get(c.parent).fill and s.get(c.parent).level == "atom"))]
        tt = [c for c in s.inside(p.id) if c.kind in ("title", "name", "label") and c.text]
        if ic and tt and any(i.box[3] <= t.box[1] + PX for i in ic for t in tt): tiles.append(p)
    if tiles: out.append(_fact("%d card%s open with an icon tile above the heading" % (len(tiles), "" if len(tiles) == 1 else "s"), "", None, _ids(tiles), "remove", len(tiles), (0, 0), "cards"))
    need = _lo(_lim("CRAFT-11", "colorTextContrastNormal"))
    if need is not None and s.texts():
        low = sorted((t for t in s.texts() if 0 < t.ink.contrast < need), key=lambda t: t.ink.contrast)
        out.append(_fact("%d text%s under %s to 1 contrast" % (len(low), "" if len(low) == 1 else "s", _n(need)), "at least %s to 1" % _n(need), not low, _ids(low), "contrast", low[0].ink.contrast if low else None, (need, None), ":1"))
    emo = [e for e in s.elements if e.text and EMOJI.search(e.text)]
    if emo: out.append(_fact("%d emoji stand in the screen" % len(emo), "none", False, _ids(emo), "icon", len(emo), (0, 0), "emoji"))
    dash = [e for e in s.elements if e.text and "\u2014" in e.text]
    if dash: out.append(_fact("%d text%s hold a long dash" % (len(dash), "" if len(dash) == 1 else "s"), "none", False, _ids(dash), "words", len(dash), (0, 0), "texts"))
    return out


# ---- CRAFT-13 ------------------------------------------------------------------------------------------------
def _own(f, key):
    f.ask = key                       # the fact measures this question of the rule, no other
    return f


def facts_craft_13(s):
    out = []
    icons = [e for e in s.elements if e.kind == "icon"]
    grounds = []
    for i in icons:
        p = s.get(i.parent)
        own = bool(i.fill) or (p is not None and p.level == "atom" and p.fill and _area(p) <= 4 * _area(i) + 1)
        if own: grounds.append(i)
    if icons: out.append(_own(_fact("%d of %d icons stand on a ground of their own" % (len(grounds), len(icons)), "none on an app screen", not grounds, _ids(grounds), "remove", len(grounds), (0, 0), "icons"), "ground"))
    emo = [e for e in s.elements if e.text and EMOJI.search(e.text) and e.level == "atom"]
    if emo:
        f0 = _fact("%d emoji stand where an icon would" % len(emo), "none", False, _ids(emo), "icon", len(emo), (0, 0), "emoji")
        f0.main = [i.id for i in icons][:3]  # the real icons of the screen show the style to follow
        out.append(_own(f0, "emoji"))
    rows = []
    for i in icons:
        txt = [t for t in s.elements if t.ink and t.text and t.parent == i.parent and abs(_cy(t) - _cy(i)) <= max(t.h, i.h) / 2 and t.ink.size > 0]
        if txt:
            t = min(txt, key=lambda t: abs(_cx(t) - _cx(i)))
            side = i.ink.size if (i.ink and i.ink.size) else max(i.w, i.h)
            rows.append((side / t.ink.size, i, t))
    if rows:
        lo_, hi_ = _lo(_lim("CRAFT-13", "craftIconSizeToText")), _hi_(_lim("CRAFT-13", "craftIconSizeToText"))
        worst = max(rows, key=lambda r: abs(r[0] - 1.125))
        off = [r for r in rows if lo_ is not None and not (lo_ - 0.05 <= r[0] <= hi_ + 0.05)]
        lt, ok = _check("CRAFT-13", "craftIconSizeToText", "range", worst[0], "x")
        out.append(_own(_fact("Icon beside text: %s times the text size at the furthest (%d of %d outside)" % ("%.2f" % worst[0], len(off), len(rows)), lt, (not off) if lo_ is not None else None,
                         [worst[1].id, worst[2].id] + [r[1].id for r in off if r is not worst][:6], "size", round(worst[0], 2), _want("CRAFT-13", "craftIconSizeToText", "range"), "x"), "size"))
    return out


RULES = {
    "CRAFT-1": {"seen": "still", "about": (),
                "ask": [_q("one-scale", "Do the gaps and sizes of this screen come from one small, repeated set of steps?",
                           "Spacing clusters on a few repeated steps, so the screen reads as designed.",
                           "Spacing is scattered over one-off values, or controls come in mixed styles, so the screen reads as assembled.")],
                "facts": facts_craft_1, "fix": "Put the gaps around {at} on the spacing steps", "kept": "Spacing comes from a few steps"},
    "CRAFT-2": {"seen": "needs task results, not the picture", "about": (), "ask": [], "facts": None, "fix": "Gate the review on task results", "kept": "The review gates on task results"},
    "CRAFT-3": {"seen": "still", "about": (),
                "ask": [_q("corners", "Do all cards, buttons and fields share one corner radius?",
                           "One radius convention is used on every card, button and input.",
                           "A large corner, a square corner and a small corner stand together in one product."),
                        _q("voice", "Do the typeface, the colour temperature and the tone of the copy tell one personality?",
                           "Type, palette, density and tone of words point in one direction.",
                           "Typeface, colour or tone of the copy swing between conventions on this screen.")],
                "facts": facts_craft_3, "fix": "Use one corner radius for {at}", "kept": "One personality on every axis"},
    "CRAFT-4": {"seen": "needs how the values were chosen", "about": (), "ask": [], "facts": None, "fix": "Pick values from a defined scale", "kept": "Values are picked from scales"},
    "CRAFT-5": {"seen": "still", "about": ("card", "list-item", "panel", "alert", "stat", "pricing-card", "message"),
                "ask": [_q("bar", "Is every card, row, panel and alert free of a coloured bar down its left or right side?",
                           "Meaning is shown by a tinted ground, an icon or a filled label, not by a side bar.",
                           "A card or alert carries a coloured bar down one side."),
                        _q("flat", "Are the fills of panels, buttons and text flat, with at most one gradient?",
                           "Fills are flat; a soft gradient appears only in a product mark, an avatar or chart columns.",
                           "Panels, buttons or text carry gradients, or several gradient surfaces share the screen."),
                        _q("tint", "Does a tint on a panel appear only where a state asks for an act?",
                           "Tints mark alerts that need a person, and tiles of figures stay untinted.",
                           "Tiles of figures or other panels carry a tint for decoration.")],
                "facts": facts_craft_5, "fix": "Remove the side bar from {at}", "kept": "Flat fills, no side bars"},
    "CRAFT-6": {"seen": "still", "about": (),
                "ask": [_q("move", "Can the signature move of this screen be named as one concrete thing and pointed at?",
                           "One concrete thing, such as stock drawn as the fill of a shelf, can be named and pointed at.",
                           "The direction shows only as a colour scheme."),
                        _q("picture", "Is each figure that a reader compares also shown as a small picture of its real value?",
                           "A state, share, trend or level is drawn as a bar, ring or small chart beside its number.",
                           "Figures that are compared stand as bare numbers where a small picture would read faster."),
                        _q("point", "Does each picture make one point about this product?",
                           "Each picture earns its place with one point that names the product's own subject.",
                           "A picture is a stock or generated image that would fit any product."),
                        _q("diagram", "Does a diagram keep few nodes, each named in a few words?",
                           "The diagram has few nodes, each labelled with one to three words of the product.",
                           "The diagram holds many nodes or long labels.")],
                "facts": facts_craft_6, "fix": "Add a small bar or ring beside each bare number", "kept": "Figures also show as pictures"},
    "CRAFT-7": {"seen": "still", "about": (),
                "ask": [_q("care", "Does the calm of this screen show care, not an unfinished look?",
                           "Space, palette and structure are placed with evident intent.",
                           "The emptiness could just as well result from not finishing the work."),
                        _q("next", "Does the screen answer the reader's next question in view?",
                           "A trend stands beside the figure and a state beside the name, so rows hold a second layer of meaning.",
                           "Rows hold bare values on white with nothing that answers what comes next."),
                        _q("room", "Is the empty room small, with what a person does next filling the rest?",
                           "No region or empty end of the content takes more than a modest share of the window.",
                           "A large region or the end of the content is empty and holds nothing a person does next.")],
                "facts": facts_craft_7, "fix": "Use the empty room for what a person does next", "kept": "The room is used"},
    "CRAFT-8": {"seen": "needs motion and a real event", "about": (), "ask": [], "facts": None, "fix": "Keep one flourish for one real event", "kept": "Delight rides on a working core"},
    "CRAFT-9": {"seen": "still", "about": ("image", "media", "video", "illustration", "logo", "avatar", "gallery"),
                "ask": [_q("ratio", "Do the pictures in one row share one ratio and one size?",
                           "Pictures of a row are cropped to one ratio and one size.",
                           "A row mixes ratios, or a photo grid is jagged."),
                        _q("slots", "Is every picture slot filled with a real picture, not an empty, grey or broken box?",
                           "Every slot shows its picture, or a real fallback such as initials.",
                           "A slot is grey, empty, half loaded or shows a broken image."),
                        _q("logos", "Is every logo the owner's own mark, not a redrawn look-alike or a stand-in?",
                           "Each logo is the real mark in its own colours.",
                           "A logo is a letter in a circle, a grey box or a redrawn copy."),
                        _q("words", "Are the words near the pictures live text, not baked into the picture?",
                           "Headlines and buttons are live text beside the picture.",
                           "A picture has its headline or buttons baked into its pixels."),
                        _q("shot", "Is the text inside a screenshot big enough to read?",
                           "Text inside a screenshot stays readable at its shown size.",
                           "A screenshot is shrunk so far that its text smears."),
                        _q("edges", "Does each picture edge match or fade into the colour of the page?",
                           "A picture edge fades into the ground or matches it.",
                           "A picture has a hard edge of another colour on a coloured page.")],
                "facts": facts_craft_9, "fix": "Crop the pictures of {at} to one ratio", "kept": "Pictures are cropped and filled right"},
    "CRAFT-10": {"seen": "needs the review notes, not the picture", "about": (), "ask": [], "facts": None, "fix": "Extract named moves from references", "kept": "Admired moves become named rules"},
    "CRAFT-11": {"seen": "still", "about": (),
                 "ask": [_q("marks", "Is the screen free of the marks of a default look that nobody chose?",
                            "No default look shows: no icon tile above each heading, no cream ground with a serif face, no neon on near black, no glow or gradient nobody picked.",
                            "A cluster of default marks shows, such as an icon tile above every card, a gradient button and a cream ground with a serif headline."),
                         _q("read", "Is every text dark enough against its ground to read with ease?",
                            "All texts are easy to read against the colour behind them.",
                            "Some text is too pale against its ground."),
                         _q("dash", "Is the copy free of long dashes?",
                            "No long dash stands in the words.",
                            "A long dash stands in a heading or a sentence."),
                         _q("filler", "Is every word real content, with no filler and no emoji in place of an icon?",
                            "All words are real content, and icons are real icons.",
                            "Filler text stands in for content, or an emoji stands where an icon belongs.")],
                 "facts": facts_craft_11, "fix": "Remove the default marks from {at}", "kept": "No default marks that nobody chose"},
    "CRAFT-12": {"seen": "still", "about": (),
                 "ask": [_q("copy", "Is this screen a new design, not one product's page in other colours?",
                            "Components take different references one by one, around one move that belongs to this product.",
                            "The page layout, section order and components of one reference are reproduced in other colours."),
                         _q("own", "With the name hidden, does the screen show this product's own subject with real content?",
                            "A reader names the category, can do the main task and can point at what is this product's own.",
                            "A generic dashboard, chat or figure card stands where the product's own subject should be."),
                         _q("swap", "Would the first screen look odd with another company's name and logo on it?",
                            "Another name on it would look wrong, because the screen holds this product's own content.",
                            "Another company's name and logo would fit without any change.")],
                 "facts": None, "fix": "Rebuild {at} from the product's own subject", "kept": "A new design, not a copy"},
    "CRAFT-13": {"seen": "still", "about": ("icon", "icon-button"),
                 "ask": [_q("set", "Do all icons look like one family, with a filled icon only for the active item?",
                            "One outline family at one line weight; a filled twin only marks the active item.",
                            "Outline and filled icons, or icons of different styles, stand together."),
                         _q("emoji", "Is every icon a real icon, never an emoji or a text character?",
                            "Every icon is drawn by the set.",
                            "An emoji or a text character stands where an icon should."),
                         _q("ground", "Do the icons of this app screen stand free, without a tile or disc behind them?",
                            "Icons have no ground of their own, apart from a set of logos that share one treatment.",
                            "Icons sit on squares, discs or tiles of their own."),
                         _q("size", "Is each icon sized to the text beside it?",
                            "Each icon is close to the size of its text.",
                            "Icons are much larger or smaller than the text beside them.")],
                 "facts": facts_craft_13, "fix": "Size each icon to the text beside it", "kept": "One icon set, sized to its text"},
}


TEXT = {
    ("CRAFT-1", "one-scale"): ("Put the gaps on one set of steps", "{n} gaps next to {at} are off the steps.", "Gaps between elements are scattered over one-off values.",
                               "Set the gaps next to {at} to the nearest step in use.", "Every gap is one of a few steps", "Scattered gaps make a screen look put together by hand and by chance."),
    ("CRAFT-3", "corners"): ("Use one corner radius", "Cards, buttons and fields use {now} different corner radii.", "Corners differ from card to button to field.",
                             "Give {at} the same radius as the rest.", "One radius on cards, buttons and fields", "Mixed corners look like decisions nobody finished."),
    ("CRAFT-3", "voice"): ("Keep one voice in type and colour", "Type, colour or the tone of the words swing on this screen.", "Typeface, colour or tone change from part to part.",
                           "Pick one typeface, one colour mood and one tone, and use them everywhere.", "One voice in type, colour and words", "A product that changes voice looks like several products glued together."),
    ("CRAFT-5", "bar"): ("Remove the coloured side bar", "{n} cards carry a coloured bar down one side.", "A card or alert has a coloured bar down its edge.",
                         "Delete the bar on {at}. Show the meaning with a tinted ground or an icon.", "No card has a side bar", "Side bars are a stock look, and a tinted ground says the same."),
    ("CRAFT-5", "flat"): ("Make the fills flat", "{n} gradient surfaces stand on the screen, and one is the most allowed.", "Panels, buttons or text carry gradients.",
                          "Fill {at} with one flat colour.", "Fills are flat", "Gradients are a stock look and tire the eye."),
    ("CRAFT-5", "tint"): ("Remove the tint from the tiles", "{n} tiles of figures lie on a tint.", "A panel carries a tint with no state behind it.",
                          "Remove the tint from {at}. Keep a tint only on a notice that asks for an act.", "Only notices carry a tint", "A tint that means nothing makes people look for a meaning."),
    ("CRAFT-6", "move"): ("Name the one move of the page", "The direction shows only as a colour scheme.", "No concrete thing stands out as the idea of the screen.",
                          "Pick one concrete thing, such as stock drawn as a shelf, and draw it.", "One concrete move can be named", "Without an own idea, the screen looks like every other one."),
    ("CRAFT-6", "picture"): ("Draw the figures as small pictures", "{n} of the figure tiles show a bare number.", "Figures people compare stand as bare numbers.",
                             "Add a small bar, ring or line beside the number in {at}.", "Compared figures also show a picture", "People compare a bar faster than two numbers."),
    ("CRAFT-6", "point"): ("Give each picture a point", "A picture makes no point about this product.", "A picture is a stock or generated image.",
                           "Replace the picture with a real part of this product, or remove it.", "Each picture makes one point", "A picture with no point is decoration and takes room."),
    ("CRAFT-6", "diagram"): ("Cut the nodes of the diagram", "The diagram holds {now} nodes.", "The diagram holds many nodes or long labels.",
                             "Keep {want} nodes. Name each in one to three words.", "The diagram holds {want} nodes or fewer", "A diagram with many nodes cannot be read at a glance."),
    ("CRAFT-7", "care"): ("Show care in the empty space", "The calm of the screen could just as well be unfinished work.", "The empty space looks unfinished.",
                          "Space blocks by one gap size. Put content in each empty area, or remove the area.", "The empty space looks planned", "Space left by chance reads as work not done."),
    ("CRAFT-7", "next"): ("Answer the next question in view", "Rows show a few bare values and nothing that answers what comes next.", "Rows hold bare values and nothing more.",
                          "Add the trend beside the figure and the state beside the name.", "Rows answer the next question", "A bare value makes people open each row to learn more."),
    ("CRAFT-7", "room"): ("Use the empty room", "The largest empty area takes {now} of the window.", "A large area of the window is empty.",
                          "Fill the empty area, now {now} of the window, with what a person does next.", "No large area is empty", "An empty third of the window is room the person could use."),
    ("CRAFT-9", "ratio"): ("Crop the pictures to one ratio", "{n} of the pictures in a row have another shape than the rest.", "Pictures in a row have different shapes.",
                           "Crop {at} to the same ratio and size as the rest.", "Pictures of a row share one shape", "A row of mixed shapes looks jagged."),
    ("CRAFT-9", "slots"): ("Fill every picture slot", "A picture slot is empty, grey or broken.", "A picture slot shows no real picture.",
                           "Put a real picture in the slot, or show the person's initials.", "Every slot shows a real picture", "A grey box looks like something failed to load."),
    ("CRAFT-9", "logos"): ("Use the real logo", "A logo is a letter in a circle or a redrawn copy.", "A logo is a stand-in, not the owner's mark.",
                           "Use the owner's own logo file in its own colours.", "Each logo is the real mark", "A fake logo looks careless and costs trust."),
    ("CRAFT-9", "shot"): ("Enlarge the screenshot text", "The smallest text inside a picture is {now}.", "Text inside a screenshot is too small to read.",
                          "Show the screenshot larger, or crop to the part that matters, so its text is {want}.", "Screenshot text is readable", "Text that smears into dots tells the reader nothing."),
    ("CRAFT-9", "words"): ("Make the picture words live text", "A picture holds its headline or buttons in its pixels.", "Words are baked into a picture.",
                           "Set the words as live text beside the picture.", "Words beside pictures are live text", "Baked words blur, cannot be selected and do not resize."),
    ("CRAFT-9", "edges"): ("Match the picture edge to the page", "A picture has a hard edge of another colour.", "A picture edge clashes with the page colour.",
                           "Fade the picture edge into the page colour, or make the colours match.", "Picture edges blend with the page", "A hard foreign edge looks pasted on."),
    ("CRAFT-11", "marks"): ("Remove the default marks", "{n} cards open with an icon tile above the heading.", "Several default marks show, such as a tile over each title.",
                            "Remove the icon tile from {at}. Start with the heading.", "No default marks stand", "Default marks tell people nobody made a choice."),
    ("CRAFT-11", "read"): ("Darken the pale text", "{n} texts are paler than the contrast needed ({want}).", "Some text is too pale against its ground.",
                           "Darken {at} until its contrast reaches {want}.", "All text reads with ease", "Pale text is hard to read, most of all for older eyes."),
    ("CRAFT-11", "dash"): ("Remove the long dash", "{n} texts hold a long dash.", "A long dash stands in the words.",
                           "Rewrite {at} with a comma, a colon or two sentences.", "No long dash in the words", "A long dash is a sign of text that no one wrote."),
    ("CRAFT-11", "filler"): ("Replace the filler and emoji", "{n} emoji stand where an icon belongs.", "Filler text or an emoji stands in for real content.",
                             "Replace {at} with a real icon or real words.", "All words and icons are real", "Filler and emoji make the product look unfinished."),
    ("CRAFT-12", "copy"): ("Redesign the copied page", "The page layout and parts follow one reference product.", "The screen looks like another product's page in new colours.",
                           "Take each part from a different example, and add one move of this product.", "The screen is a new design", "A copy gives people no reason to choose this product."),
    ("CRAFT-12", "own"): ("Show the product's own subject", "A generic dashboard, chat or figure card stands in place of this product's subject.", "Content could belong to any product.",
                          "Show real content of this product's subject in the main area.", "The screen shows its own subject", "Generic content does not say what the product is for."),
    ("CRAFT-12", "swap"): ("Make the first screen unmistakable", "The first screen would fit any other company's name.", "Another company's logo would fit this screen unchanged.",
                           "Add content and a move that only this product has.", "Another name would look wrong here", "A page that fits anyone is remembered by no one."),
    ("CRAFT-13", "set"): ("Use one icon family", "Icons come in more than one style, or filled icons stand beside outline ones.", "Outline and filled icons stand together.",
                          "Draw all icons from one family. Fill an icon only for the active item.", "All icons are one family", "Mixed icon styles look like parts from different products."),
    ("CRAFT-13", "emoji"): ("Replace the emoji icons", "{n} emoji stand where an icon belongs.", "An emoji stands in place of an icon.",
                            "Replace {at} with an icon in the style of {main}.", "Each emoji is replaced by an icon like {main}", "Emoji change look on each phone and clash with the set."),
    ("CRAFT-13", "ground"): ("Remove the tile behind icons", "{n} icons sit on a tile or disc of their own.", "Icons sit on squares or discs.",
                             "Draw {at} with no tile behind it.", "Icons stand free", "Tiles add weight and no meaning."),
    ("CRAFT-13", "size"): ("Size icons to their text", "An icon is {now} the size of the text beside it. {n} are out of range.", "Icons are much larger or smaller than their text.",
                           "Resize the icon next to {at} so it is {want} the text size.", "Icons match their text size", "A too large icon pulls the eye from the word."),
}

SAY = {
    "CRAFT-1": "Gaps between elements come from a few repeated steps.",
    "CRAFT-3": "Cards, buttons and fields share one corner radius, and one voice runs through the screen.",
    "CRAFT-5": "Cards have no coloured side bar, and fills are flat.",
    "CRAFT-6": "Each part says more than its shape, and compared figures also show a picture.",
    "CRAFT-7": "A calm screen shows care: its space is planned and it answers the next question.",
    "CRAFT-9": "Pictures are filled, share one shape per row, and carry no baked-in words.",
    "CRAFT-11": "No default look shows that nobody chose.",
    "CRAFT-12": "The screen is a new design that shows this product's own subject.",
    "CRAFT-13": "All icons come from one family, stand free, and match the size of their text.",
}
_merge(RULES, TEXT, SAY)

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'CRAFT-2': 'A design is judged by how fast and how well people finish a task.',
    'CRAFT-4': 'Sizes come from one short fixed list, not from the eye.',
    'CRAFT-8': 'A celebration comes only after the main task works well, and it stays short.',
    'CRAFT-10': 'When you admire a design, you write down what it did that you would not.',
}.items():
    RULES[_id]["say"] = _say

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('CRAFT-3', 'voice'), ('CRAFT-6', 'move'), ('CRAFT-6', 'point'), ('CRAFT-7', 'care'), ('CRAFT-7', 'next'), ('CRAFT-9', 'slots'), ('CRAFT-9', 'logos'), ('CRAFT-9', 'words'), ('CRAFT-9', 'edges'), ('CRAFT-12', 'copy'), ('CRAFT-12', 'own'), ('CRAFT-12', 'swap'), ('CRAFT-13', 'set')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False

for _sid, _skey in [('CRAFT-9', 'ratio')]:  # the usual value of the others is not named by the fact: only possible
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
