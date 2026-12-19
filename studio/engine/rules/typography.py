"""Subject: typography-systems. Also holds the small helpers that the other subject files of this group share.

Code measures: every function here returns figures (`Fact`) and never a verdict. The decision model decides."""
import colorsys
import re
from collections import Counter

from ..tagged import Fact, Screen

TOL = 1.0   # px: a measure from pixels is off by about 1 px, so a difference of 1 px is never a fault


# ---------------------------------------------------------------- shared helpers (used by the other subject files)
def limit(rule, name, stand_in, side=None):
    """A typed value of a rule from engine/limits.py (value id `name`). side: "lo" or "hi" of its (low, high), "set" for a list.
    The stand-in holds where the Lean source cites no such value, or has none on that side."""
    try:
        from ..overrides import limits   # the studio's limits with the figures of a signed-in person for this reading only (engine/overrides.py)
        v = limits(rule)[name]
    except (ImportError, KeyError, TypeError, AttributeError, OSError, ValueError):
        return stand_in
    if side in ("lo", "hi") and isinstance(v, (tuple, list)) and len(v) == 2:
        x = v[0] if side == "lo" else v[1]
        return stand_in if x is None else x
    if side == "set" and isinstance(v, (tuple, list)):
        return tuple(v)
    return v if side is None else stand_in


def fmt(x):
    if isinstance(x, str):
        return x
    x = round(float(x), 1)
    return str(int(x)) if x == int(x) else str(x)


def fmt2(x):
    """A limit, written to two decimals when it has them (1.75), unlike a measure."""
    x = round(float(x), 2)
    return str(int(x)) if x == int(x) else str(x)


def fact(says, limit_="", holds=None, at=(), prop="", now=None, want=None, unit=""):
    at = [] if holds is True else at          # `at` holds only what breaks the rule
    return Fact(says=says[:90], limit=limit_, holds=holds, at=list(dict.fromkeys(at))[:12],
                prop=prop, now=now, want=want, unit=unit)


def at_least(n, unit=""):
    return "at least %s%s" % (fmt2(n), (" " + unit) if unit else "")


def at_most(n, unit=""):
    return "at most %s%s" % (fmt2(n), (" " + unit) if unit else "")


def between(a, b, unit=""):
    return "%s to %s%s" % (fmt2(a), fmt2(b), (" " + unit) if unit else "")


def texts(s, *kinds):
    """Atoms with words and ink, optionally of some kinds."""
    return [e for e in s.texts() if not kinds or e.kind in kinds]


def clusters(values, tol=TOL):
    """Values that differ by no more than the tolerance count as one. Returns the sorted means."""
    out = []
    for v in sorted(values):
        if out and v - out[-1][-1] <= tol:
            out[-1].append(v)
        else:
            out.append([v])
    return [sum(c) / len(c) for c in out]


def body_size(s):
    """The size that carries most characters of the screen: the body text."""
    weight = Counter()
    for e in texts(s):
        if e.ink.size:
            weight[round(e.ink.size)] += len(e.text)
    return weight.most_common(1)[0][0] if weight else 0


def ancestors(s, e):
    out, seen = [], set()
    cur = s.get(e.parent) if e.parent else None
    while cur is not None and cur.id not in seen:
        out.append(cur)
        seen.add(cur.id)
        cur = s.get(cur.parent) if cur.parent else None
    if not out and "." in e.id:
        parts = e.id.split(".")
        out = [x for x in (s.get(".".join(parts[:i])) for i in range(len(parts) - 1, 0, -1)) if x]
    return out


def within(s, e, *kinds):
    return any(a.kind in kinds for a in ancestors(s, e))


def contains(outer, inner, slack=TOL):
    return (outer[0] - slack <= inner[0] and outer[1] - slack <= inner[1]
            and inner[2] <= outer[2] + slack and inner[3] <= outer[3] + slack)


def rgb(hexcolour):
    h = (hexcolour or "").lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


def tone_eq(a, b, tol=14):
    """Two fills or borders ("#e7e7e7", "#dddddd 1px") are one when each channel differs by at most the tolerance: a measure from pixels is off."""
    a, b = (a or "").strip().lower(), (b or "").strip().lower()
    if not a or not b:
        return a == b
    (ca, _, ra), (cb, _, rb) = a.partition(" "), b.partition(" ")
    xa, xb = rgb(ca), rgb(cb)
    if xa is None or xb is None:
        return a == b
    return ra == rb and max(abs(p - q) for p, q in zip(xa, xb)) <= tol


def cluster_by(items, same):
    """Greedy groups of items that the `same` test joins; the first group is the largest."""
    groups = []
    for x in items:
        for g in groups:
            if same(g[0], x):
                g.append(x)
                break
        else:
            groups.append([x])
    return sorted(groups, key=len, reverse=True)


def hls(hexcolour):
    """(hue 0..1, lightness 0..1, saturation 0..1) or None."""
    c = rgb(hexcolour)
    return colorsys.rgb_to_hls(*(x / 255 for x in c)) if c else None


def saturation(hexcolour):
    v = hls(hexcolour)
    return v[2] if v else 0.0


def lightness(hexcolour):
    v = hls(hexcolour)
    return v[1] if v else None


def words(text):
    return re.findall(r"[^\W\d_]+(?:['’-][^\W\d_]+)*", text or "")


def sentences(text):
    return [x for x in re.split(r"(?<=[.!?])\s+", (text or "").strip()) if x]


NUMBER = re.compile(r"^[\s+\-−–]*[$€£¥]?\s*\d[\d.,\s’']*\s*(?:[%$€£¥]|k|K|m|M|bn|ms|px|kg|km|GB|MB|KB)?\s*$")


def is_number(text):
    return bool(NUMBER.match(text or ""))


def worst_first(pairs, reverse=False):
    return [e.id for _, e in sorted(pairs, key=lambda p: p[0], reverse=reverse)]


# ---------------------------------------------------------------- TYPE-1
def sizes_of(s):
    return [e.ink.size for e in texts(s) if e.ink.size]


def facts_type_1(s: Screen):
    T = [e for e in texts(s) if e.ink.size]
    if not T:
        return []
    least, most = limit("TYPE-1", "typoSizeCountApp", 4, "lo"), limit("TYPE-1", "typoSizeCountApp", 6, "hi")
    floor = limit("TYPE-1", "typoTextFloor", 12, "lo")
    twin = limit("TYPE-1", "typoNearDupGap", 10, "hi") / 100
    weights_ok = limit("TYPE-1", "typoFontWeightsApp", (400, 500, 600), "set")
    out = []
    cl = clusters([e.ink.size for e in T])
    nearest = lambda e: min(range(len(cl)), key=lambda i: abs(cl[i] - e.ink.size))
    use = Counter(nearest(e) for e in T)
    keep = {i for i, _ in use.most_common(int(most))}
    out.append(fact("Text sizes in use: %d" % len(cl), at_most(most, "sizes"), len(cl) <= most,
                    [e.id for e in sorted(T, key=lambda e: use[nearest(e)]) if nearest(e) not in keep], "count", len(cl), (None, most), "sizes"))
    small = [(e.ink.size, e) for e in T if e.ink.size < floor - TOL]
    low = min(e.ink.size for e in T)
    out.append(fact("Smallest text: %s px" % fmt(low), at_least(floor, "px"), not small,
                    worst_first(small), "size", round(low, 1), (floor, None), "px"))
    twins = [(a, b) for a, b in zip(cl, cl[1:]) if (b - a) / a < twin and b - a > TOL]      # a gap under TOL px is the noise of a scaled picture: one size
    out.append(fact("Near-equal sizes: " + (", ".join("%s and %s px" % (fmt(a), fmt(b)) for a, b in twins[:3]) or "none"),
                    "no pair closer than %d percent" % round(twin * 100), not twins,
                    [e.id for e in T if any(abs(e.ink.size - min(p, key=lambda v: sum(1 for x in T if abs(x.ink.size - v) <= TOL))) <= TOL for p in twins)],
                    "size", fmt(twins[0][0]) if twins else None, None, "px"))
    ws = Counter(min((400, 500, 600, 700, 800), key=lambda w: abs(w - e.ink.weight)) for e in T)
    odd = [e for e in T if min((400, 500, 600, 700, 800), key=lambda w: abs(w - e.ink.weight)) not in weights_ok
           and e.kind != "logo" and not within(s, e, "logo")]            # a wordmark is a picture of a name, not set text
    out.append(fact("Weights in use: " + ", ".join(str(w) for w in sorted(ws)),
                    "only " + ", ".join(fmt(w) for w in weights_ok), not odd, [e.id for e in odd],
                    "weight", max(ws), (None, int(max(weights_ok))), ""))
    return out


# ---------------------------------------------------------------- TYPE-2
def ratio(e):
    return e.ink.leading / e.ink.size if e.ink.size and e.ink.leading else 0.0


def facts_type_2(s):
    T = [e for e in texts(s) if e.ink.lines >= 2 and ratio(e)]
    body_least = limit("TYPE-2", "typoBodyLeadingFloor", 1.3, "lo")
    head_size = limit("TYPE-2", "typoHeadlineMinSize", 30, "lo")
    head_most = limit("TYPE-2", "typoHeadlineLeadingMax", 1.2, "hi")
    wide_ch = limit("TYPE-2", "typoWideMeasure", 75, "hi")
    wide_least = limit("TYPE-2", "wideLeadingLeast", 1.75, "lo")
    out = []
    body = [e for e in T if e.ink.size < head_size]
    if body:
        low = min(body, key=ratio)
        out.append(fact("Body text of 2 lines or more: lowest leading %s times its size" % fmt(ratio(low)),
                        at_least(body_least, "times the size"), ratio(low) >= body_least - 0.02,
                        worst_first([(ratio(e), e) for e in body if ratio(e) < body_least - 0.02] or [(ratio(low), low)]),
                        "leading", round(ratio(low), 2), (body_least, None), "times the size"))
    heads = [e for e in T if e.ink.size >= head_size]
    if heads:
        high = max(heads, key=ratio)
        out.append(fact("Headlines: highest leading %s times their size" % fmt(ratio(high)),
                        at_most(head_most, "times the size"), ratio(high) <= head_most + 0.02,
                        worst_first([(ratio(e), e) for e in heads if ratio(e) > head_most + 0.02], True), "leading", round(ratio(high), 2),
                        (None, head_most), "times the size"))
    wide = [e for e in T if len(e.text) / e.ink.lines > wide_ch and e.ink.size < head_size]
    if wide:
        low = min(wide, key=ratio)
        out.append(fact("Lines over %s characters: lowest leading %s times" % (fmt(wide_ch), fmt(ratio(low))),
                        at_least(wide_least, "times the size"), ratio(low) >= wide_least - 0.02,
                        worst_first([(ratio(e), e) for e in wide if ratio(e) < wide_least - 0.02]), "leading", round(ratio(low), 2),
                        (wide_least, None), "times the size"))
    return out


# ---------------------------------------------------------------- TYPE-3
CONTROLS = ("button", "button-primary", "tag", "tab", "segment", "badge", "select", "input")


def column_groups(els):
    """Elements that stand in one column: by the set they repeat in, else by the middle of the box."""
    groups = {}
    for e in els:
        key = e.like or ""
        groups.setdefault(key, []).append(e)
    out = []
    for key, L in groups.items():
        L = sorted(L, key=lambda e: (e.box[0] + e.box[2]) / 2)
        cur = []
        for e in L:
            if cur and (e.box[0] + e.box[2]) / 2 - (cur[-1].box[0] + cur[-1].box[2]) / 2 > 24:
                out.append(cur)
                cur = []
            cur.append(e)
        if cur:
            out.append(cur)
    return out


def facts_type_3(s):
    T = texts(s)
    out = []
    lines_most = limit("TYPE-3", "centredLinesMost", 3, "hi")
    centred = [e for e in T if e.ink.align == "centre" and e.ink.lines > 1]
    if centred:
        long_ = [e for e in centred if e.ink.lines > lines_most]
        top = max(centred, key=lambda e: e.ink.lines)
        out.append(fact("Centred text: longest block has %d lines" % top.ink.lines, at_most(lines_most, "lines"),
                        not long_, worst_first([(-e.ink.lines, e) for e in long_]), "align", top.ink.lines, (None, lines_most), "lines"))
    spread = limit("TYPE-3", "edgeSpread", 1, "hi")
    nums = [e for e in T if is_number(e.text) and not e.ink.align == "centre"]
    cols = [c for c in column_groups(nums) if len(c) >= 3]
    if cols:
        rows = []
        for c in cols:
            r = max(e.box[2] for e in c) - min(e.box[2] for e in c)
            l = max(e.box[0] for e in c) - min(e.box[0] for e in c)
            rows.append((r, l, c))
        worst = max(rows, key=lambda r: r[0])
        bad = [r for r in rows if r[0] > spread]
        out.append(fact("Number columns: right edges differ by up to %s px" % fmt(worst[0]),
                        at_most(spread, "px"), not bad,
                        [e.id for r in sorted(rows, key=lambda r: -r[0]) if r[0] > spread for e in r[2]], "align",
                        round(worst[0], 1), (None, spread), "px"))
    rowsets = {}
    for e in T:
        rowsets.setdefault(e.parent, []).append(e)
    mixed, based = [], 0
    for P, L in rowsets.items():
        for i, a in enumerate(L):
            for b in L[i + 1:]:
                if a.ink.size and b.ink.size and max(a.ink.size, b.ink.size) / min(a.ink.size, b.ink.size) >= 1.5:
                    overlap = min(a.box[3], b.box[3]) - max(a.box[1], b.box[1])
                    if overlap > 0.5 * min(a.h, b.h) and (a.box[2] <= b.box[0] or b.box[2] <= a.box[0]):
                        d_base = abs(a.box[3] - b.box[3])
                        d_mid = abs((a.box[1] + a.box[3]) / 2 - (b.box[1] + b.box[3]) / 2)
                        if d_mid <= TOL and d_base > 2 * TOL:
                            mixed.append((d_base, a if a.ink.size < b.ink.size else b))
                        else:
                            based += 1
    if mixed or based:
        out.append(fact("Mixed-size lines: %d centred, %d on a common base" % (len(mixed), based),
                        "none centred", not mixed, worst_first(mixed, True), "align", "centre", ("baseline",), ""))
    offs = []
    for e in T:
        ctl = [c for c in s.elements if c.kind in CONTROLS and c.kind not in ("input", "select") and c is not e and contains(c.box, e.box)
               and c.h < 3 * e.h + 8 and sum(1 for t in T if contains(c.box, t.box)) == 1]
        if ctl:
            c = min(ctl, key=lambda c: c.w * c.h)
            offs.append((abs((e.box[1] + e.box[3]) / 2 - (c.box[1] + c.box[3]) / 2), e))
    if offs:
        worst = max(offs, key=lambda p: p[0])
        off_most = limit("TYPE-3", "typoLabelCentreOffset", 1, "hi")
        out.append(fact("Labels off the middle of their control: up to %s px" % fmt(worst[0]), at_most(off_most, "px"),
                        worst[0] <= off_most, worst_first([o for o in offs if o[0] > off_most], True), "place", round(worst[0], 1), (None, off_most), "px"))
    return out


# ---------------------------------------------------------------- TYPE-4
def facts_type_4(s):
    least, most = limit("TYPE-4", "typoLineLength", 45, "lo"), limit("TYPE-4", "typoLineLength", 75, "hi")
    P = [e for e in texts(s) if e.ink.lines >= 2 and len(e.text) >= 40 and not within(s, e, "table")]
    if not P:
        return []
    per = [(len(e.text) / e.ink.lines, e) for e in P]
    out_of = [(v, e) for v, e in per if v < least or v > most]
    far = max(per, key=lambda p: max(p[0] - most, least - p[0]))
    return [fact("Line length of paragraphs: %s characters at the furthest" % fmt(far[0]),
                 between(least, most, "characters"), not out_of,
                 [e.id for _, e in sorted(out_of or per, key=lambda p: -max(p[0] - most, least - p[0]))],
                 "measure", round(far[0]), (least, most), "characters")]


# ---------------------------------------------------------------- TYPE-5
def facts_type_5(s):
    T = [e for e in texts(s) if e.ink.size]
    if not T:
        return []
    floor, c_least = limit("TYPE-5", "typoTextFloor", 12, "lo"), limit("TYPE-5", "colorTextContrastNormal", 4.5, "lo")
    prose_size = limit("TYPE-5", "typoProseMinSize", 16, "lo")
    out = []
    small = [(e.ink.size, e) for e in T if e.ink.size < floor - TOL]
    low = min(e.ink.size for e in T)
    out.append(fact("Smallest text: %s px" % fmt(low), at_least(floor, "px"), not small, worst_first(small), "size",
                    round(low, 1), (floor, None), "px"))
    C = [e for e in T if e.ink.contrast]
    if C:
        weak = [(e.ink.contrast, e) for e in C if e.ink.contrast < c_least]
        lowc = min(e.ink.contrast for e in C)
        out.append(fact("Lowest text contrast: %s to 1" % fmt(lowc), at_least(c_least, "to 1"), not weak,
                        worst_first(weak), "contrast", round(lowc, 1), (c_least, None), "to 1"))
    chars = sum(len(e.text) for e in T)
    prose = [e for e in T if e.ink.lines >= 3]
    if prose and sum(len(e.text) for e in prose) > chars / 2:
        small_p = [(e.ink.size, e) for e in prose if e.ink.size < prose_size - TOL]
        low_p = min(e.ink.size for e in prose)
        out.append(fact("Reading text: smallest paragraph at %s px" % fmt(low_p), at_least(prose_size, "px"),
                        not small_p, worst_first(small_p), "size", round(low_p, 1), (prose_size, None), "px"))
    return out


# ---------------------------------------------------------------- TYPE-6
def facts_type_6(s):
    L = [e for e in texts(s, "link") if e.ink.colour]
    if not L:
        return []
    most, sat = limit("TYPE-6", "typoLoudLinksMax", 4, "hi"), limit("TYPE-6", "loudSaturation", 0.4, "lo")
    loud = [e for e in L if saturation(e.ink.colour) >= sat]
    return [fact("Links drawn loud: %d of %d" % (len(loud), len(L)), at_most(most, "links"), len(loud) <= most,
                 [e.id for e in loud] or [e.id for e in L], "colour", len(loud), (None, most), "links")]


# ---------------------------------------------------------------- TYPE-7
def facts_type_7(s):
    P = [e for e in texts(s, "body", "subtitle", "help", "error") if len(words(e.text)) >= 6]
    if not P:
        return []
    lens = [(len(words(x)), e) for e in P for x in sentences(e.text)]
    avg = sum(n for n, _ in lens) / len(lens)
    top = max(lens, key=lambda p: p[0])
    return [fact("Words per sentence: %s on average, %d at the longest" % (fmt(avg), top[0]), "", None,
                 worst_first(lens, True), "words", round(top[0]), None, "words")]


# ---------------------------------------------------------------- TYPE-8
def facts_type_8(s):
    T = [e for e in texts(s) if e.ink.size]
    if not T:
        return []
    ws = sorted({min((400, 500, 600, 700, 800), key=lambda w: abs(w - e.ink.weight)) for e in T})
    least = limit("TYPE-8", "typoFontWeightCount", 2, "lo")
    return [fact("Weights in use: %s" % ", ".join(map(str, ws)), at_least(least, "weights"), len(ws) >= least,
                 [e.id for e in T][:12], "weight", len(ws), (least, 3), "weights")]


# ---------------------------------------------------------------- entries
def not_still(reason):
    return {"seen": reason, "about": (), "ask": [], "facts": None, "fix": "", "kept": "", "say": ""}


def A(key, q, yes, no, name, now, now0, do, done, why, frm=()):
    """One question with the five parts of the text of its change (DECIDE.md, "The text of a change").
    Slots: {at} the elements that break it, {now} the figure now, {want} the target, {n} how many. `frm`: starts of the
    `says` of the facts that fill the slots; with none, `now` has no slot."""
    return {"key": key, "q": q, "yes": yes, "no": no, "name": name, "now": now, "now0": now0, "do": do, "done": done,
            "why": why, "from": tuple(frm)}


RULES = {
    "TYPE-1": {
        "seen": "still", "about": (), "say": "A screen uses few text sizes and three weights, each clearly different from the next.",
        "ask": [
            A("count", "Does the screen use only a few text sizes?", "A few sizes cover all the text.", "Many different sizes are in use.",
              "Cut the number of text sizes", "{now} are in use. The least used are {at}.",
              "The screen uses more text sizes than it needs.", "Give {at} one of the main sizes. Keep {want} on the screen.",
              "A few text sizes, each used often", "Each extra size looks random. People cannot tell which text matters most.",
              ("Text sizes in use",)),
            A("twins", "Is every text size clearly different from the next size?", "No two sizes are almost the same.",
              "Two sizes are so close that they look like a mistake.", "Merge text sizes that look alike",
              "Two sizes are almost the same, near {now}. They show on {at}.", "Two text sizes are almost the same.",
              "Set {at} to the size of the text beside it, or to a clearly different size.",
              "Each size differs clearly from the next", "Two near sizes look like a slip and make the screen feel unplanned.",
              ("Near-equal sizes",)),
            A("figure", "Does at most one figure stand far larger than the body text?", "One large figure at most, for the one fact.",
              "Several figures are far larger than the body text.", "Keep one very large figure",
              "More than one figure is far larger than the body text.", "More than one figure is far larger than the body text.",
              "Keep the one figure that matters large. Set the other figures to about twice the body size.",
              "One very large figure at most", "When several figures shout, none of them reads as the main one."),
            A("weights", "Does the screen use only regular, medium and semibold weights?", "Text is in three plain weights at most.",
              "Some text is very heavy or very light.", "Use three plain weights",
              "At {at}, the weight is outside regular, medium and semibold.", "Some text is set very heavy or very light.",
              "Set {at} to regular, medium or semibold.", "Only regular, medium and semibold",
              "Very heavy or very light text clashes with the rest and is harder to read.", ("Weights in use",))],
        "facts": facts_type_1, "fix": "Bring the text of {at} onto the main sizes", "kept": "Few sizes in clear steps"},
    "TYPE-2": {
        "seen": "still", "about": (), "say": "Lines of text have room between them, and big headlines sit tighter than paragraphs.",
        "ask": [
            A("body", "Do paragraphs of two lines or more have enough room between their lines?",
              "Paragraph lines stand clearly apart.", "Paragraph lines are packed so tightly that the eye loses its place.",
              "Open up the lines of paragraphs", "At {at}, the line spacing is {now}. Paragraphs need {want}.",
              "The lines of some paragraphs are packed too tightly.", "Set the line spacing of {at} to {want}.",
              "Paragraph lines have room to breathe", "Packed lines make people lose their place and read slowly.",
              ("Body text of 2 lines",)),
            A("head", "Do large headlines sit tighter between their lines than paragraphs do?",
              "A large headline reads as one block.", "A large headline has the same loose gaps as body text.",
              "Tighten the lines of big headlines", "At {at}, the line spacing is {now}. Headlines need {want}.",
              "Some large headlines have loose gaps between their lines.", "Set the line spacing of {at} to {want}.",
              "Headlines read as one block", "Loose headline lines split one thought into separate pieces.",
              ("Headlines:",)),
            A("wide", "Do wide paragraphs get more room between lines than narrow ones?", "Wide paragraphs have airier lines.",
              "A wide paragraph is as tight as a narrow one.", "Open up the lines of wide paragraphs",
              "At {at}, the line spacing is {now}. Long lines need {want}.", "Some long lines are packed too tightly.",
              "Set the line spacing of {at} to {want}.", "Long lines have extra room between them",
              "On a long line, the eye needs room to find the next line.", ("Lines over",))],
        "facts": facts_type_2, "fix": "Set the line gap of {at} to {want}", "kept": "Line gaps fit the size and width"},
    "TYPE-3": {
        "seen": "still", "about": (), "say": "Text is aligned by its job: long text left, figures right, mixed sizes on one base.",
        "ask": [
            A("centre", "Is every centred text short, never a long block?", "Centred text stays to a few lines.",
              "A long block of text is centred, so its left edge is ragged.", "Left-align long centred text",
              "At {at}, the text is centred over {now}.", "A long block of text is centred.",
              "Align {at} to the left, or cut it to three lines or less.", "Only short text is centred",
              "A ragged left edge makes long text hard to follow.", ("Centred text",)),
            A("figures", "Do the figures of each column end on the same right edge?",
              "Every amount, count or share ends on one right edge, so digits line up.",
              "Figures start on the left or are centred, so digits do not line up.",
              "Align figures on the right", "At {at}, the figures do not end on one edge. They differ by {now}.",
              "The figures of a column do not end on one right edge.", "Align the figures of {at} to the right.",
              "Figures end on one right edge", "Digits that do not line up cannot be compared at a glance.", ("Number columns",)),
            A("base", "Do texts of different sizes on one line share a base line?", "The small text sits on the base line of the large text.",
              "The small text floats at mid height beside the large text.", "Put small text on the base line",
              "At {at}, the small text floats at mid height beside larger text.", "Small text floats beside larger text on one line.",
              "Move {at} down so the letters sit on the same line as the large text.", "Small and large text share one base line",
              "Text that floats beside larger text looks misplaced.", ("Mixed-size lines",)),
            A("label", "Does the label of each button or chip look centred in it?", "Labels sit in the middle of their control.",
              "A label sits visibly high or low in its control.", "Centre labels in their buttons",
              "At {at}, the label sits {now} off the middle of its button.", "A label sits high or low in its button.",
              "Move the label of {at} to the middle of its button.", "Every label sits in the middle of its button",
              "A label that sits off centre looks like a slip.", ("Labels off the middle",)),
            A("ends", "Does every heading and paragraph end on more than one word?", "No last line holds a single stray word.",
              "A heading or paragraph ends on one word alone.", "Remove one-word last lines",
              "A heading or paragraph ends on a single word.", "A heading or paragraph ends on a single word.",
              "Narrow the text box or reword it, so the last line holds two words or more.", "No line ends on one lone word",
              "A single word on the last line looks like a leftover.")],
        "facts": facts_type_3, "fix": "Line the figures of {at} up on the right", "kept": "Text is aligned by its job"},
    "TYPE-4": {
        "seen": "still", "about": (), "say": "A paragraph is neither very wide nor cut into very short lines.",
        "ask": [A("measure", "Are the paragraphs set at a comfortable line length?", "Paragraph lines hold a comfortable number of characters.",
                  "A paragraph runs far too wide, or is cut into very short lines.", "Set paragraphs to a readable width",
                  "At {at}, a line holds {now}. A comfortable line holds {want}.", "A paragraph is much too wide or too narrow.",
                  "Set the width of {at} so a line holds {want}.", "Lines hold a comfortable number of characters",
                  "Very long lines lose the reader on the way back to the next line.", ("Line length",))],
        "facts": facts_type_4, "fix": "Set the width of {at} to {want} per line", "kept": "Paragraphs keep a readable width"},
    "TYPE-5": {
        "seen": "still", "about": (), "say": "Every text is big enough, dark enough and on a plain ground to read at once.",
        "ask": [
            A("size", "Is every text, the small notes included, big enough to read at once?", "The smallest text is still easy to read.",
              "Some labels or notes are too small to read comfortably.", "Enlarge the smallest text",
              "At {at}, the text is set at {now}. Text needs {want}.", "Some labels or notes are too small to read.",
              "Set {at} to {want}.", "All text is easy to read", "Small text makes people lean in, or skip it.", ("Smallest text",)),
            A("contrast", "Does every text stand out clearly from the ground behind it?", "Even grey text reads clearly.",
              "Some text is faint against its ground.", "Darken the faint text",
              "At {at}, the text is faint: contrast {now}. It needs {want}.", "Some text is faint against its ground.",
              "Darken the colour of {at}, or lighten its ground, to reach {want}.", "All text stands out from its ground",
              "Faint text cannot be read in daylight or by tired eyes.", ("Lowest text contrast",)),
            A("ground", "Does text stand on a plain ground, never over a texture or a busy picture?", "Text sits on a plain colour.",
              "Text sits over a texture, a gradient or a picture.", "Put text on a plain ground",
              "Some text sits over a texture, a gradient or a picture.", "Some text sits over a texture, a gradient or a picture.",
              "Put a plain colour behind the text, or move it off the picture.", "All text sits on a plain colour",
              "A busy ground makes letters blur into it, even when the colours pass.")],
        "facts": facts_type_5, "fix": "Raise the text of {at} to {want}", "kept": "Text is large and clear enough"},
    "TYPE-6": {
        "seen": "still", "about": ("link", "list", "card-grid"), "say": "When many links stand alone, only the main ones look like links.",
        "ask": [A("loud", "Where many links stand alone, are only the main ones in link colour?",
                  "Only the main links are in link colour.", "Every link is in the bright link colour.",
                  "Keep link colour for main links", "{now} are in the bright link colour, among them {at}.",
                  "Too many links are in the bright link colour.", "Set {at} in dark text. Keep link colour for the main links only.",
                  "Only the main links are in link colour", "When every link shouts, none of them stands out.", ("Links drawn loud",))],
        "facts": facts_type_6, "fix": "Set the links of {at} in dark text", "kept": "Only main links are in link colour"},
    "TYPE-7": {
        "seen": "still", "about": (), "say": "The wording is plain, short and fits the people who read it.",
        "ask": [A("plain", "Is the wording plain and in the active voice, neither childish nor full of jargon?",
                  "Short, direct wording that says what it means.", "Wording is wordy, childish, or too technical for its reader.",
                  "Rewrite the wording in plain words", "At {at}, a sentence runs to {now}.", "Some wording is wordy, childish or too technical.",
                  "Rewrite {at} in short sentences that name who does what.", "Short sentences in plain words",
                  "Long or odd wording slows people down and hides what to do.", ("Words per sentence",))],
        "facts": facts_type_7, "fix": "Rewrite {at} in plain words", "kept": "Plain, precise wording"},
    "TYPE-8": {
        "seen": "still", "about": (), "say": "Weights give titles, labels and body text their own looks, with no tricks.",
        "ask": [
            A("roles", "Do weights set titles, labels and body text apart?", "Two or three weights, each with a job.",
              "One weight everywhere.", "Give titles and labels their own weight",
              "All text uses one weight, such as {at}.", "All text uses one weight.",
              "On {at}: set titles in semibold and labels in medium. Keep body text regular.", "Titles, labels and body differ in weight",
              "With one weight, nothing tells a title from a label.", ("Weights in use",)),
            A("gradient", "Is every text filled with one flat colour, never a gradient?", "All text has one flat colour.",
              "Some text is filled with a gradient.", "Fill text with one flat colour",
              "Some text is filled with a gradient.", "Some text is filled with a gradient.",
              "Set the gradient text to one flat colour.", "All text has one flat colour", "Gradient text looks like decoration and is harder to read."),
            A("title", "Is each title set in one face, one style and one colour?", "Each title is in one face, one style, one colour.",
              "A title has an italic word, a coloured word or a second face.", "Set each title in one style",
              "A title mixes faces, styles or colours.", "A title mixes faces, styles or colours.",
              "Set the whole title in one face, one style and one colour.", "Each title looks like one piece",
              "A word in another style in a title looks like a mistake.")],
        "facts": facts_type_8, "fix": "Give the text of {at} its own weight", "kept": "Weights give text its roles"},
    "TYPE-9": {
        "seen": "still", "about": (), "say": "When two faces are used, they look clearly different and have letters of the same height.",
        "ask": [A("pair", "If two faces are used, do they differ clearly and share a similar letter height?",
                  "A serif over a sans, or another clear pair.", "Two near-identical faces, or one that looks visibly smaller.",
                  "Pair faces that differ clearly", "Two typefaces on the screen look almost the same.", "Two typefaces on the screen look almost the same.",
                  "Keep one of the two faces, or swap one for a clearly different shape.", "Two faces that clearly differ, or one face",
                  "Two near-twin faces look like a mistake, not a choice.")],
        "facts": None, "fix": "Pair the faces of {at} by shape", "kept": "Face pairs clearly differ"},
}

# a judgement of the whole page: no variable to compare with, so the change is only possible, never sure
for _sid, _skey in [('TYPE-1', 'figure'), ('TYPE-3', 'ends'), ('TYPE-5', 'ground'), ('TYPE-8', 'gradient'), ('TYPE-8', 'title'), ('TYPE-9', 'pair')]:
    for _sq in RULES[_sid]["ask"]:
        if _sq["key"] == _skey:
            _sq["sure"] = False
