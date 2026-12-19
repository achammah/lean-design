"""Subject: hierarchy-and-focal-order. Code measures figures; the decision model gives the verdict."""
import re
from collections import Counter

from .typography import (A, TOL, at_least, at_most, body_size, cluster_by, fact, fmt, hls, limit, not_still, saturation, texts,
                         tone_eq, worst_first)

DATA_KINDS = ("value", "price", "count", "total", "delta", "name", "time")
CARDS = ("card", "stat", "pricing-card", "panel", "list-item")
WEIGHTS = (400, 500, 600, 700, 800)


def weight_of(e):
    return min(WEIGHTS, key=lambda w: abs(w - e.ink.weight))


def ink_of(s, e):
    """The ink of an element: its own, or that of the first text inside it."""
    if e.ink:
        return e.ink
    for x in s.inside(e.id):
        if x.ink and x.text:
            return x.ink
    return None


def look(e):
    return (round(e.ink.size), weight_of(e), (e.ink.colour or "").lower())


# ---------------------------------------------------------------- HIER-1
def text_size(e):
    """The size of the type of one text: never more than one line box allows (box height over lines), and for a
    long line never more than its width allows (an average letter is 0.44 of the size wide, with room for a wide font)."""
    size = e.ink.size
    lines = max(e.ink.lines, 1)
    if e.h > 0:
        size = min(size, e.h / lines)
    if len(e.text) >= 20 and e.w > 0:
        size = min(size, 1.25 * e.w * lines / (len(e.text) * 0.44))
    return size


def facts_hier_1(s):
    T = [e for e in texts(s) if e.ink.size]
    body = body_size(s)
    if not T or not body:
        return []
    out = []
    least = limit("TYPE-1", "typoTopTextRatioMin", 1.9, "lo")
    big_least, big_most = limit("TYPE-1", "typoHeroFigureRatio", 4, "lo"), limit("HIER-1", "figuresMost", 1, "hi")
    top = max(T, key=text_size)
    r = text_size(top) / body
    out.append(fact("Largest text is %s times the body size" % fmt(r), at_least(least, "times the body"), r >= least,
                    [top.id], "size", round(r, 1), (least, None), "times the body"))
    figs = [e for e in T if text_size(e) / body >= big_least]
    if figs:
        lead = max(figs, key=text_size)  # the largest figure keeps the hero size
        f1 = fact("Figures at %s times the body or more: %d" % (fmt(big_least), len(figs)),
                  at_most(big_most, "figures"), len(figs) <= big_most, [e.id for e in figs if e is not lead],
                  "size", len(figs), (None, big_most), "figures")
        f1.main = [lead.id]
        out.append(f1)
    data = [e for e in T if e.kind in DATA_KINDS]
    groups = Counter(look(e) for e in data)
    if groups:
        same_most = limit("HIER-1", "hierIdenticalDataPointsFail", 5, "lo") - 1
        key, n = groups.most_common(1)[0]
        out.append(fact("Data points in one identical look: %d" % n, at_most(same_most, "points"), n <= same_most,
                        [e.id for e in data if look(e) == key], "weight", n, (None, same_most), "points"))
    return out


# ---------------------------------------------------------------- HIER-2
def facts_hier_2(s):
    out = []
    ratio_most = limit("HIER-2", "hierFontSizeRatioFlag", 2.1, "hi")
    weights_most = len(limit("TYPE-1", "typoFontWeightsApp", (400, 500, 600), "set"))
    greys_most = limit("HIER-2", "hierGreyShadesMax", 2, "hi")
    worst = None
    for card in [e for e in s.elements if e.kind in CARDS]:
        T = [e for e in s.inside(card.id) if e.level == "atom" and e.text and e.ink and e.ink.size]
        if len(T) < 3:
            continue
        r = max(e.ink.size for e in T) / min(e.ink.size for e in T)
        if worst is None or r > worst[0]:
            worst = (r, card, T)
    if worst is None:
        return out
    r, card, T = worst
    one_weight = len({weight_of(e) for e in T}) == 1
    out.append(fact("Largest to smallest text on one card: %s to 1%s" % (fmt(r), ", all at one weight" if one_weight else ""),
                    at_most(ratio_most, "to 1") + " by size alone", not (r > ratio_most and one_weight), [card.id],
                    "size", round(r, 1), (None, ratio_most), "to 1"))
    nw = len({weight_of(e) for e in T})
    out.append(fact("Weights on that card: %d" % nw, at_most(weights_most, "weights"), nw <= weights_most, [card.id],
                    "weight", nw, (None, weights_most), "weights"))
    greys = {(e.ink.colour or "").lower() for e in T if e.ink.colour and saturation(e.ink.colour) < 0.12}
    out.append(fact("Grey shades of text on that card: %d" % len(greys), at_most(greys_most, "shades"),
                    len(greys) <= greys_most, [card.id], "colour", len(greys), (None, greys_most), "shades"))
    return out


# ---------------------------------------------------------------- HIER-3
def facts_hier_3(s):
    out = []
    gap_least = limit("HIER-3", "hierContrastGapSiblingsFlag", 1.0, "hi")
    for a in [e for e in s.elements if e.state == "active"]:
        sibs = [e for e in s.elements if e is not a and e.kind == a.kind and e.parent == a.parent and e.state != "active"]
        if any(e.state == "active" for e in s.elements if e is not a and e.kind == a.kind and e.parent == a.parent):
            continue  # two chosen items in one set: the chosen one is not found, so the fact says nothing
        ia = ink_of(s, a)
        cs = [(ink_of(s, e).contrast, e) for e in sibs if ink_of(s, e) and ink_of(s, e).contrast]
        if not ia or not ia.contrast or not cs:
            continue
        top = max(cs, key=lambda p: p[0])
        gap = ia.contrast - top[0]
        full = [e.id for c, e in cs if c >= ia.contrast - TOL / 2]
        out.append(fact("Chosen item at %s to 1, its siblings up to %s to 1" % (fmt(ia.contrast), fmt(top[0])),
                        "chosen item above every sibling by more than %s" % fmt(gap_least), gap > gap_least,
                        [top[1].id], "contrast", round(top[0], 1), (None, round(ia.contrast - gap_least, 1)), "to 1"))
        out.append(fact("Siblings as strong as the chosen item: %d" % len(full), "none", not full, full,
                        "colour", len(full), (None, 0), "items"))
        break
    return out


# ---------------------------------------------------------------- HIER-4
PAIR = re.compile(r"^[^\W\d_][^:\n]{1,24}:\s+\S")


def facts_hier_4(s):
    pairs_most = limit("HIER-4", "hierLabelValueFieldsMin", 3, "lo") - 1
    by = {}
    for e in texts(s):
        if PAIR.match(e.text):
            by.setdefault(e.parent, []).append(e)
    out = []
    if by:
        parent, L = max(by.items(), key=lambda kv: len(kv[1]))
        out.append(fact("Lines written as Label: value in one block: %d" % len(L), at_most(pairs_most, "lines"),
                        len(L) <= pairs_most, [e.id for e in L], "words", len(L), (None, pairs_most), "lines"))
    labels = [e for e in texts(s, "label") if e.parent]
    flat = []
    for lab in labels:
        vals = [v for v in texts(s, "value", "price", "count", "total", "name", "time")
                if v.parent == lab.parent and v.ink.size and lab.ink.size
                and max(v.box[0] - lab.box[2], lab.box[0] - v.box[2], v.box[1] - lab.box[3], lab.box[1] - v.box[3]) <= 2 * lab.h + 8]
        if vals:
            v = vals[0]
            if v.ink.size * weight_of(v) <= lab.ink.size * weight_of(lab) * 1.05:
                flat.append(lab)
    if labels:
        out.append(fact("Labels that weigh as much as their value: %d of %d" % (len(flat), len(labels)),
                        "the value weighs more than its label", not flat, [e.id for e in flat], "weight", len(flat), (None, 0), "labels"))
    return out


# ---------------------------------------------------------------- HIER-5
def facts_hier_5(s):
    T = [e for e in texts(s) if e.ink.size]
    body = body_size(s)
    if not T or not body or s.height <= 0:
        return []
    top = max(T, key=lambda e: (e.ink.size, -e.box[1]))
    n = len(re.findall(r"\w+", top.text))
    return [fact("Largest text: a %s of %d words at %s times the body, %d percent down the screen"
                 % (top.kind, n, fmt(top.ink.size / body), round(100 * top.box[1] / s.height)), "", None, [top.id],
                 "size", round(top.ink.size / body, 1), None, "times the body")]


# ---------------------------------------------------------------- HIER-6
def facts_hier_6(s):
    gap = limit("HIER-6", "iconGapMost", 24, "hi")
    slack = limit("HIER-6", "iconContrastSlack", 0.3, "hi")
    icons = [e for e in s.of("icon", "icon-button") if e.ink and e.ink.contrast]
    heavy, n = [], 0
    for ic in icons:
        near = [t for t in texts(s) if t.ink.contrast and t.box[0] >= ic.box[2] - TOL and t.box[0] - ic.box[2] <= gap
                and min(t.box[3], ic.box[3]) - max(t.box[1], ic.box[1]) > 0.5 * min(t.h, ic.h)]
        if near:
            n += 1
            t = min(near, key=lambda t: t.box[0])
            if ic.ink.contrast > t.ink.contrast + slack:
                heavy.append((ic.ink.contrast - t.ink.contrast, ic))
    if not n:
        return []
    return [fact("Icons drawn stronger than their label: %d of %d" % (len(heavy), n), "icon no stronger than its label",
                 not heavy, worst_first(heavy, True), "contrast", len(heavy), (None, 0), "icons")]


# ---------------------------------------------------------------- HIER-7
def facts_hier_7(s):
    out = []
    for d in s.of("dialog", "alert"):
        B = [e for e in s.inside(d.id) if e.kind in ("button", "button-primary")]
        if len(B) < 2:
            continue
        twins = [(a, b) for i, a in enumerate(B) for b in B[i + 1:]
                 if tone_eq(a.fill, b.fill) and tone_eq(a.border, b.border) and (a.ink and weight_of(a)) == (b.ink and weight_of(b)) and a.kind == b.kind]
        out.append(fact("Answers of one dialog that look the same: %d of %d pairs" % (len(twins), len(B) * (len(B) - 1) // 2),
                        "every pair differs in fill, border or weight", not twins,
                        [x.id for p in twins for x in p] or [x.id for x in B], "fill", len(twins), (None, 0), "pairs"))
    return out


# ---------------------------------------------------------------- HIER-8
INK_LIGHTNESS = 0.2      # a colour darker than this is the ink of the text (a navy, a charcoal), not an accent: its saturation says nothing


JOB_KINDS = ("link", "button", "button-primary", "icon-button", "tab", "segment", "select")


def colour_has_a_job(screen, e):
    """Colour on a link, a control or the chosen item of a set is what colour is for: a text that is the only coloured one of its set is the chosen item."""
    if e.kind in JOB_KINDS or e.state == "active":
        return True
    holder = screen.get(e.parent) if e.parent else None
    if holder is not None and holder.like:
        others = [o for o in screen.elements if o.like == holder.like and o is not holder]
        coloured = [o for o in others if any(c.ink and c.ink.colour and emphasised(c) for c in screen.elements if c.id == o.id or c.id.startswith(o.id + "."))]
        return len(others) >= 2 and not coloured
    return False


def emphasised(e):
    from .typography import lightness
    ink = lightness(e.ink.colour)
    return weight_of(e) >= 600 or (saturation(e.ink.colour) >= limit("HIER-8", "strongSaturation", 0.4, "lo") and (ink is None or ink >= INK_LIGHTNESS))


def facts_hier_8(s):
    T = [e for e in texts(s) if e.ink.colour]
    if not T:
        return []
    share_most = limit("HIER-8", "hierEmphasisShareMax", 20, "hi") / 100
    strong_most = limit("HIER-8", "strongColourMost", 3, "hi")
    sat = limit("HIER-8", "strongSaturation", 0.4, "lo")
    em = [e for e in T if emphasised(e)]
    top_most = int(limit("HIER-8", "hierTopEmphasisElementsMax", 2, "hi"))
    first = sorted(em, key=lambda e: (-e.ink.size, e.box[1]))[:top_most]  # the largest emphasised texts stay emphasised
    f0 = fact("Texts carrying emphasis: %d of %d, %d percent" % (len(em), len(T), round(100 * len(em) / len(T))),
              at_most(round(share_most * 100), "percent"), len(em) / len(T) <= share_most, [e.id for e in em if e not in first],
              "weight", round(100 * len(em) / len(T)), (None, round(share_most * 100)), "percent")
    f0.main = [e.id for e in first]
    out = [f0]
    from .typography import lightness
    strong = [e for e in T if saturation(e.ink.colour) >= sat and (lightness(e.ink.colour) is None or lightness(e.ink.colour) >= INK_LIGHTNESS) and not colour_has_a_job(s, e)]   # a navy or charcoal ink is no strong colour
    out.append(fact("Texts in a strong colour: %d" % len(strong), at_most(strong_most, "texts"), len(strong) <= strong_most,
                    [e.id for e in strong], "colour", len(strong), (None, strong_most), "texts"))
    stacked = [e for e in T if e in strong and weight_of(e) >= 600 and (e.fill or (s.get(e.parent) and s.get(e.parent).fill))]
    out.append(fact("Items stacking colour, weight and a fill: %d" % len(stacked), "none", not stacked,
                    [e.id for e in stacked], "weight", len(stacked), (None, 0), "items"))
    return out


# ---------------------------------------------------------------- HIER-9
def facts_hier_9(s):
    least = limit("HIER-9", "hierPeerOptionsMin", 10, "lo")
    out = []
    for like, L in sorted(s.sets().items(), key=lambda kv: -len(kv[1])):
        if len(L) < least:
            continue
        groups = cluster_by(L, lambda a, b: tone_eq(a.fill, b.fill) and tone_eq(a.border, b.border) and a.state == b.state)
        marked = [e for g in groups[1:] for e in g]
        out.append(fact("Set of %d peers: %d marked as different" % (len(L), len(marked)), "at least 1 marked", bool(marked),
                        [e.id for e in marked] or [e.id for e in L], "add", len(marked), (1, None), "marked"))
        break
    return out


# ---------------------------------------------------------------- HIER-11
def facts_hier_11(s):
    if not s.elements:
        return []
    most = limit("HIER-11", "hierFocalPointsOutsidePathMax", 3, "hi")
    sat = limit("HIER-11", "focalSaturation", 0.5, "lo")
    focal = [e for e in s.elements if (e.fill and saturation(e.fill) >= sat) or
             (e.ink and e.ink.colour and e.level == "atom" and saturation(e.ink.colour) >= sat and e.ink.size >= 14)]
    focal = [e for e in focal if not any(o is not e and o.id.startswith(e.id + ".") for o in focal)]
    stay = sorted(focal, key=lambda e: (e.box[1], e.box[0]))[:int(most)]  # the ones highest on the page stay strong
    f0 = fact("Strong focal points: %d" % len(focal), at_most(most, "points"), len(focal) <= most,
              [e.id for e in focal if e not in stay], "count", len(focal), (None, most), "points")
    f0.main = [e.id for e in stay]
    out = [f0]
    cta = s.of("button-primary")
    T = [e for e in texts(s) if e.kind not in ("button", "button-primary")]
    if cta and T:
        c = cta[0]
        below = [e for e in T if e.box[1] >= c.box[3] - TOL and e.ink.size >= 12 and e.ink.lines >= 1 and e.kind in ("title", "body", "subtitle")]
        out.append(fact("Main action stands at %d percent of the height, %d text blocks below it"
                        % (round(100 * c.box[1] / max(s.height, 1)), len(below)), "", None, [c.id] + [e.id for e in below][:6],
                        "order", len(below), None, "blocks"))
    return out


# ---------------------------------------------------------------- HIER-12
def facts_hier_12(s):
    most = limit("HIER-12", "kickersMost", 2, "hi")
    gap_most = limit("HIER-12", "kickerGapMost", 1.2, "hi")
    heads = texts(s, "title", "section-header")
    kick = []
    for h in heads:
        above = [e for e in texts(s) if e is not h and e.ink.size and h.ink.size and e.ink.size < h.ink.size
                 and 0 <= h.box[1] - e.box[3] <= gap_most * e.h and abs(e.box[0] - h.box[0]) <= 2 * TOL + 4
                 and e.kind in ("eyebrow", "caption", "label", "subtitle", "tag")]
        if above:
            kick.append((h, above[0]))
    if not heads:
        return []
    return [fact("Headings with a small line above them: %d of %d" % (len(kick), len(heads)), at_most(most, "headings"),
                 len(kick) <= most, [k.id for _, k in kick], "remove", len(kick), (None, most), "headings")]


# ---------------------------------------------------------------- HIER-13
def facts_hier_13(s):
    blocks = [b for b in s.of("chart", "table", "list", "stat-row", "card", "panel") if b.level in ("organism", "molecule")]
    seen, told = [], []
    for b in blocks:
        titles = [e for e in s.inside(b.id) if e.kind == "title" and e.ink and e.text]
        if not titles:
            continue
        t = min(titles, key=lambda e: (e.box[1], e.box[0]))
        seen.append(b)
        beside = [e for e in s.inside(b.id) if e is not t and e.text and e.ink and e.box[0] >= t.box[2] - TOL
                  and min(e.box[3], t.box[3]) - max(e.box[1], t.box[1]) > 0.5 * min(e.h, t.h)
                  and (e.kind == "scope" or e.kind in ("caption", "subtitle", "label", "time"))]
        if beside:
            told.append(b)
    if not seen:
        return []
    return [fact("Blocks whose title line tells its scope: %d of %d" % (len(told), len(seen)), "every block with a title",
                 len(told) == len(seen), [b.id for b in seen if b not in told] or [b.id for b in seen],
                 "add", len(seen) - len(told), (None, 0), "blocks")]


RULES = {
    "HIER-1": {
        "seen": "still", "about": (), "say": "One text is clearly the biggest, and the most important facts look different from minor ones.",
        "ask": [
            A("first", "Is there one clearly first thing to read?", "One element is plainly the largest and strongest.",
              "Nothing leads, or a banner, a picture or decoration wins the eye.", "Make one text clearly first",
              "The largest text, {at}, is only {now}. A clear first text needs {want}.", "No text stands clearly above the others.",
              "Enlarge {at} to {want}, or make the other text smaller.", "One text is clearly the biggest",
              "When nothing leads, people do not know where to start reading.", ("Largest text is",)),
            A("hero", "Is only one figure set at hero size?", "One figure is set at hero size; the others are smaller.",
              "Several figures are set at hero size and compete.", "Keep one hero figure",
              "Figures at hero size: {now}. Only {want} is allowed: {at}.", "Several figures are set at hero size.",
              "Make {at} smaller. Keep {main} at hero size.", "Only {main} is at hero size",
              "Two hero figures split the eye, so neither leads.", ("Figures at",)),
            A("unequal", "Do the most important facts look different from the minor ones?",
              "Important numbers differ from minor ones in size, weight or colour.", "Many facts of different weight look exactly alike.",
              "Set the key fact apart", "{now} share one look: {at}.", "Many facts of different importance look exactly alike.",
              "Make the most important of {at} larger or heavier. Set the others in grey.", "The key fact looks different from the rest",
              "When every number looks the same, people cannot find the one that matters.", ("Data points in one",))],
        "facts": facts_hier_1, "fix": "Make {at} the one clear first thing", "kept": "One clear first thing to read"},
    "HIER-2": {
        "seen": "still", "about": ("card", "stat", "pricing-card", "panel", "list-item"),
        "say": "On a card, weight and grey set main text apart from minor text, not size.",
        "ask": [
            A("size", "Does each card keep its text sizes close together?", "Text sizes on a card stay within a small range.",
              "A card mixes very large and very small text in one weight.", "Close the size gap on cards",
              "On {at}, the largest text is {now} the smallest, all in one weight.", "A card mixes very large and very small text.",
              "On {at}, make the large text smaller and heavier. Set the small text in grey, at a readable size.",
              "Sizes stay close; weight and grey do the work", "Big size jumps leave the small print too small to read.",
              ("Largest to smallest",)),
            A("greys", "Does each card use at most two grey shades for its text?", "Two greys at most carry the order of the text.",
              "Three or more greys on one card make it look patchy.", "Cut the greys on a card",
              "At {at}, the text uses {now} of grey.", "A card uses too many shades of grey for its text.",
              "Set the text of {at} in dark ink or in one grey.", "Two greys at most on a card",
              "Too many greys look patchy and hide which text matters.", ("Grey shades",))],
        "facts": facts_hier_2, "fix": "Separate {at} by weight and grey", "kept": "Weight and grey set text apart"},
    "HIER-3": {
        "seen": "still", "about": ("tabs", "side-nav", "list", "menu", "tab", "list-item"),
        "say": "The chosen item is the only one at full strength; its neighbours are softer.",
        "ask": [A("soft", "Is the chosen item the only one at full strength?", "The chosen item leads because its siblings are softer.",
                  "Chosen and unchosen items are equally strong, so nothing leads.", "Soften the unchosen items",
                  "At {at}, the text is as strong as the chosen item: {now}.", "Unchosen items are as strong as the chosen one.",
                  "Set the text of {at} in grey, lighter than the chosen item.", "Only the chosen item is at full strength",
                  "If every item looks the same, people cannot see which one is chosen.", ("Chosen item at", "Siblings as strong"))],
        "facts": facts_hier_3, "fix": "Lighten the unchosen items of {at}", "kept": "The chosen item leads"},
    "HIER-4": {
        "seen": "still", "about": ("card", "panel", "list", "description-list", "stat", "profile"),
        "say": "A block does not repeat Label: value on every line; labels are dropped, merged or softer.",
        "ask": [
            A("lines", "Is the block free of lines that repeat Label: value in one weight?", "Labels are dropped or folded into the value.",
              "Several lines read Label: value in one weight, like a database dump.", "Drop the Label: value lines",
              "{now} read as Label: value in one weight: {at}.", "Several lines read Label: value in one weight.",
              "Drop the label words from {at}, or fold them into the value: 12 left in stock.", "No Label: value lines in one weight",
              "A list of labels and values looks like raw data and is slow to scan.", ("Lines written as",)),
            A("weigh", "Is every value larger or heavier than its label?", "Values lead; labels are small and grey.",
              "A label weighs as much as its value.", "Make values stronger than labels",
              "The labels of {at} weigh as much as their values.", "Some labels weigh as much as their values.",
              "Set the labels of {at} smaller and grey. Keep the values dark.", "Values lead over their labels",
              "When label and value look alike, the figure that matters is hard to find.", ("Labels that weigh",))],
        "facts": facts_hier_4, "fix": "Soften the labels of {at}", "kept": "Values lead over labels"},
    "HIER-5": {
        "seen": "still", "about": (), "say": "The screen opens on its content, not on a welcome line, a slogan or a banner.",
        "ask": [A("opens", "Does the screen open on its content, not on a welcome line or a slogan?",
                  "The most prominent text is the page name or the main fact.", "The biggest text is a welcome, a slogan or a summary banner.",
                  "Open the page on its facts", "The largest text on the screen is {at}, at {now}.",
                  "The biggest text is a welcome, a slogan or a banner.", "Set {at} as a small page label. Put the facts and figures first.",
                  "The screen opens on its facts", "A welcome line pushes the facts down and tells people nothing.", ("Largest text:",))],
        "facts": facts_hier_5, "fix": "Shrink {at} to a plain page label", "kept": "The page opens on its content"},
    "HIER-6": {
        "seen": "still", "about": (), "say": "An icon beside a label is as light as the label, or lighter.",
        "ask": [A("icons", "Are the icons beside labels as light as their labels, or lighter?", "Icons are a grey step lighter than their labels.",
                  "Solid dark icons out-shout the text they support.", "Lighten icons beside labels",
                  "At {at}, the icon is drawn darker than its label.", "Some icons are darker than the labels beside them.",
                  "Set the icons of {at} in grey, one step lighter than their labels.", "Icons are no darker than their labels",
                  "Dark icons pull the eye away from the words that tell what to do.", ("Icons drawn stronger",))],
        "facts": facts_hier_6, "fix": "Lighten the icons of {at}", "kept": "Icons support their labels"},
    "HIER-7": {
        "seen": "still", "about": ("dialog", "alert", "menu", "list"),
        "say": "Safe and risky answers look different, and a risky item stands at a list end.",
        "ask": [
            A("answers", "In a confirm dialog, do the safe answer and the risky answer look clearly different?",
              "The two answers differ in fill, colour or outline.", "Both answers are twin buttons of the same look.",
              "Make the two answers look different", "At {at}, the two answers look the same.", "The two answers of a dialog look the same.",
              "On {at}: keep one answer filled. Draw the other as an outline.", "The two answers look clearly different",
              "When both answers look alike, people press the wrong one.", ("Answers of one dialog",)),
            A("buried", "In a menu of seven or more, does the risky item stand first, last or apart?",
              "The risky item is at an end or in its own block.", "The risky item sits mid-list and looks like its neighbours.",
              "Move the risky item to an end", "A risky item sits in the middle of a long list.", "A risky item sits in the middle of a long list.",
              "Move the risky item to the first or last place, or into its own block.", "The risky item stands at an end",
              "A risky item lost in the middle gets pressed by mistake.")],
        "facts": facts_hier_7, "fix": "Make the two answers of {at} look different", "kept": "Safe and risky answers differ"},
    "HIER-8": {
        "seen": "still", "about": (), "say": "Bold and colour are kept for one or two items, so those items stand out.",
        "ask": [
            A("budget", "Are bold and colour kept for one or two things?", "Most text is plain ink and grey; a few items carry bold or colour.",
              "Many items are bold, coloured or badged, so nothing stands out.", "Keep bold and colour for few items",
              "{now} of the texts are bold or coloured, among them {at}.", "Too many items are bold, coloured or badged.",
              "Set {at} in regular dark text. Keep bold or colour only on {main}.",
              "Only {main} stand out", "When many items shout, none of them stands out.",
              ("Texts carrying",)),
            A("stack", "Does each highlighted item use only one of colour, bold or a fill?", "Each highlighted item has a single added mark.",
              "An item is coloured, bold and on a fill at once.", "Use one mark per highlighted item",
              "At {at}, the text is coloured, bold and on a fill at once.", "An item is coloured, bold and on a fill at once.",
              "Keep one of colour, bold or fill on {at}. Remove the others.", "Each highlighted item has one mark",
              "Stacked marks look like an advert and make the text harder to read.", ("Items stacking",))],
        "facts": facts_hier_8, "fix": "Return {at} to plain ink and grey", "kept": "Highlights are kept for few items"},
    "HIER-9": {
        "seen": "still", "about": ("list", "card-grid", "menu", "tabs"),
        "say": "Among many alike options, one is marked as recommended, popular or chosen by default.",
        "ask": [A("pick", "Among many alike options, does one show as recommended or chosen?", "One option carries a visible marker.",
                  "All options look alike, with no sign of which suits most people.", "Mark the recommended option",
                  "The options all look alike. None is marked as recommended.", "The options all look alike. None is marked as recommended.",
                  "Mark the best choice with a badge such as Popular, or select it by default.", "One option is marked as recommended",
                  "With many equal options, people hesitate or pick at random.", ("Set of",))],
        "facts": facts_hier_9, "fix": "Mark the recommended option of {at}", "kept": "A recommended option is marked"},
    "HIER-10": not_still("needs the stated tone and motion"),
    "HIER-11": {
        "seen": "still", "about": (), "say": "A few strong points lead the eye, and the main button comes after its content.",
        "ask": [
            A("order", "Do only a few strong points lead the eye, in a clear order?", "A few strong points lead the eye in one path.",
              "Many strong points compete, so no order shows.", "Cut the competing strong points",
              "{now} compete for the eye: {at}.", "Many strong points compete for the eye.",
              "Set {at} in plain grey or ink. Keep {main} strong.", "Only {main} stay strong",
              "When many things shout, the eye jumps around and nothing is read.", ("Strong focal",)),
            A("cta", "Does the main button come after the content that explains it?", "The button comes at the end of the reading path.",
              "The button stands before or beside content that has not been read.", "Put the main button after its content",
              "The main button stands before the text that explains it.", "The main button stands before the text that explains it.",
              "Move the main button below the text that explains it.", "The main button follows its content",
              "A button above its explanation is pressed before it is understood.")],
        "facts": facts_hier_11, "fix": "Tone down the strong points of {at}", "kept": "A clear first, second, third"},
    "HIER-12": {
        "seen": "still", "about": ("title", "section-header", "eyebrow"),
        "say": "A heading stands alone, unless a line above it adds a fact.",
        "ask": [A("kicker", "Does each heading stand alone, or carry above it only a line with a new fact?",
                  "Headings stand alone, or the line above gives a date, a count or a state.", "Several headings carry a small category word above them.",
                  "Remove small labels above headings", "{now} have a small label above them: {at}.", "Several headings have a small label above them.",
                  "Delete {at}, or change it into a fact the heading lacks, such as a date.", "Headings stand alone",
                  "A category word above a heading repeats it and adds noise.", ("Headings with a small",))],
        "facts": facts_hier_12, "fix": "Remove the small label above {at}", "kept": "Headings stand alone"},
    "HIER-13": {
        "seen": "still", "about": ("chart", "table", "list", "stat-row", "card", "panel"),
        "say": "A block title is followed, on its line, by the period, place or part it shows.",
        "ask": [A("scope", "Does the title line of each block say which period, place or part it shows?", "Each title is followed by a paler scope.",
                  "The scope is missing from the title line, or sits far away in a filter.", "Add the scope beside the title",
                  "At {at}, the title does not say which period, place or part it shows.", "A block does not say which period or part it shows.",
                  "On the title line of {at}, add the period, place or part, in grey.", "Each title says what it shows",
                  "Without a scope, people read the figures for the wrong period or place.", ("Blocks whose title",))],
        "facts": facts_hier_13, "fix": "Add the scope beside the title of {at}", "kept": "Titles carry their scope"},
}

# the plain sentence of each rule that one picture cannot show
for _id, _say in {
    'HIER-10': 'An alert matches the real danger: routine reminders are calm, only a critical problem is loud.',
}.items():
    RULES[_id]["say"] = _say

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('HIER-7', 'buried'), ('HIER-9', 'pick'), ('HIER-11', 'cta')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False

for _sid, _skey in [('HIER-1', 'unequal'), ('HIER-8', 'stack')]:  # no value or named part to give: the change stays possible
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
