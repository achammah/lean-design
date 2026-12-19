"""From the boxes that the finders propose to the parts of the screen: one clean tree.

A finder answers each place on its own, so on a dense screen it proposes the same part several times, at several sizes,
and boxes that run through a line of text. A screen is not like that. Four facts of every screen do the work here:
  1. the edge of a part never runs through a word
  2. two parts are nested or they are apart
  3. two boxes that hold the same words and signs are one part
  4. a part holds no part of its own kind (a list may hold lists, a card cards); `twins` applies it, after the names
  5. every word belongs to a part: words that no part holds make a part of their own, named later
The boxes that agree with each other, with the words and with their like neighbours stay.

Measured on the 199 screens held out from training, against their hand-read parts (a hand-read check): see docs/ENGINE.md."""
import math
from collections import defaultdict

HOLDS_OWN_KIND = {"list", "section", "card", "panel", "layers", "bento", "tree", "conversation", "feed"}
ROWS = {"list-item", "field", "stat", "post", "message", "event", "progress", "card", "button-row", "section-header"}
BARS = {"top-bar", "toolbar", "status-bar", "page-header", "filter-bar", "tabs", "breadcrumb"}
PICTURES = {"image", "chart", "map", "media", "avatar-row", "canvas", "hero", "gallery", "video", "diagram", "progress", "skeleton", "calendar"}
IN, OUT = 0.82, 0.12          # a line is inside a box when this share of it is, outside under the second
FLOOR = 0.1                   # a lone box under this score goes
SAME, NEAR, ANY = 0.65, 0.8, 0.85   # two boxes are one part from this overlap: same words, nearly the same words, any words
FLOOR_ROW = 0.1               # a box with three like neighbours stays from here


def area(b):
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def common(a, b):
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def overlap(a, b):
    c = common(a, b)
    return c / max(area(a) + area(b) - c, 1e-9)


def held(box, lines):
    """(lines inside, lines that the edge cuts)"""
    inside, cut = [], []
    for i, l in enumerate(lines):
        share = common(box, l) / max(area(l), 1e-9)
        if share >= IN:
            inside.append(i)
        elif share > OUT:
            cut.append(i)
    return inside, cut


def mend(box, lines, width, height):
    """Moves each edge that runs through a line to the nearer side of it, when the move is small for the box."""
    b = list(box)
    for _ in range(3):
        _, cut = held(b, lines)
        if not cut:
            break
        for i in cut:
            l = lines[i]
            w, h = b[2] - b[0], b[3] - b[1]
            share = common(b, l) / max(area(l), 1e-9)
            take = share >= 0.45
            pad = 2
            if l[1] < b[1] < l[3]:                                     # the upper edge
                to = l[1] - pad if take else l[3] + pad
                if abs(to - b[1]) < max(14, 0.3 * h): b[1] = to
            if l[1] < b[3] < l[3]:                                     # the lower edge
                to = l[3] + pad if take else l[1] - pad
                if abs(to - b[3]) < max(14, 0.3 * h): b[3] = to
            if l[0] < b[0] < l[2] and min(b[3], l[3]) - max(b[1], l[1]) > 0.5 * (l[3] - l[1]):      # the left edge
                to = l[0] - pad if take else l[2] + pad
                if abs(to - b[0]) < max(24, 0.2 * w): b[0] = to
            if l[0] < b[2] < l[2] and min(b[3], l[3]) - max(b[1], l[1]) > 0.5 * (l[3] - l[1]):      # the right edge
                to = l[2] + pad if take else l[0] - pad
                if abs(to - b[2]) < max(24, 0.35 * w): b[2] = to
        if b[2] - b[0] < 8 or b[3] - b[1] < 8:
            return list(box)
    return [max(0, b[0]), max(0, b[1]), min(width, b[2]), min(height, b[3])]


def one_for_each(boxes):
    """Boxes with the same words inside and nearly the same place are one part: scores join, the kind is voted, the best box stays."""
    out = []
    for c in sorted(boxes, key=lambda c: -c["p"]):
        for k in out:
            o = overlap(c["box"], k["box"])
            same = c["holds"] == k["holds"] and c["holds"]
            near = len(c["holds"] & k["holds"]) >= 0.85 * len(c["holds"] | k["holds"]) if c["holds"] and k["holds"] else False
            if (same and o > SAME) or (near and o > NEAR) or o > ANY or (c["kind"] == k["kind"] and o > 0.6):
                k["vote"][c["kind"]] += c["p"]
                if c.get("by") != k.get("by"):
                    k["p"] = 1 - (1 - k["p"]) * (1 - c["p"])
                break
        else:
            c["vote"] = defaultdict(float, {c["kind"]: c["p"]})
            out.append(c)
    for k in out:
        k["kind"] = max(k["vote"], key=k["vote"].get)
    return out


def like(a, b):
    """Two members of one set: same width and edges, near the same height, or the same size in one row."""
    wa, ha, wb, hb = a[2] - a[0], a[3] - a[1], b[2] - b[0], b[3] - b[1]
    if common(a, b) > 0.1 * min(area(a), area(b)):
        return False
    column = abs(a[0] - b[0]) < 0.06 * wa + 4 and abs(a[2] - b[2]) < 0.08 * wa + 6 and abs(ha - hb) < 0.3 * max(ha, hb)
    row = abs(a[1] - b[1]) < 0.15 * ha + 3 and abs(ha - hb) < 0.15 * max(ha, hb) + 2 and abs(wa - wb) < 0.35 * max(wa, wb)
    return column or row


def crosses(a, b):
    """Neither nested nor apart."""
    if a["holds"] and b["holds"]:
        both = a["holds"] & b["holds"]
        if both and not (both == a["holds"] or both == b["holds"]):
            small = min(len(a["holds"]), len(b["holds"]))
            if len(both) < 0.9 * small:
                return True
    c = common(a["box"], b["box"])
    small = min(area(a["box"]), area(b["box"]))
    return 0.12 * small < c < 0.86 * small


def settle(c, kept, lines, least=0.4):
    """A box that crosses a kept one moves to the nearest place where it does not: beside it, around it or inside it.
    None when every such place is far from what the finder saw."""
    first = list(c["box"])
    for _ in range(6):
        k = next((k for k in kept if crosses(c, k)), None)
        if k is None:
            return c
        b, r = c["box"], k["box"]
        ways = [[min(b[0], r[0]), min(b[1], r[1]), max(b[2], r[2]), max(b[3], r[3])],              # around it
                [max(b[0], r[0]), max(b[1], r[1]), min(b[2], r[2]), min(b[3], r[3])],              # inside it
                [b[0], b[1], min(b[2], r[0]), b[3]], [max(b[0], r[2]), b[1], b[2], b[3]],          # beside it
                [b[0], b[1], b[2], min(b[3], r[1])], [b[0], max(b[1], r[3]), b[2], b[3]]]
        best, score = None, least
        for w in ways:
            if w[2] - w[0] < 6 or w[3] - w[1] < 6:
                continue
            o = overlap(w, first)
            inside, cut = held(w, lines)
            o -= 0.08 * min(3, len(cut))
            if o > score and not crosses({"box": w, "holds": frozenset(inside)}, k):
                best, score = {**c, "box": w, "holds": frozenset(inside)}, o
        if best is None:
            return None
        c = best
    return None


def median(L):
    L = sorted(L)
    return L[len(L) // 2]


def complete(kept, lines):
    """Rows that repeat at one distance complete each other: a place in the run with words and no whole row gets its row,
    and the pieces that stood there go."""
    rows = [k for k in kept if k["kind"] in ROWS]
    used = set()
    for a in sorted(rows, key=lambda k: -k["p"]):
        if id(a) in used:
            continue
        w = a["box"][2] - a["box"][0]
        run = [b for b in rows if id(b) not in used and abs(b["box"][0] - a["box"][0]) < 0.05 * w + 5 and abs(b["box"][2] - a["box"][2]) < 0.06 * w + 6]
        if len(run) < 5:
            continue
        tall = median([b["box"][3] - b["box"][1] for b in run])
        run = sorted([b for b in run if abs(b["box"][3] - b["box"][1] - tall) < 0.3 * tall], key=lambda b: b["box"][1])
        steps = [c["box"][1] - b["box"][1] for b, c in zip(run, run[1:])]
        if len(run) < 5 or not steps:
            continue
        pitch = median([s for s in steps if s > 0.7 * tall] or [0])
        if pitch < 0.8 * tall or pitch > 2.2 * tall:
            continue
        used.update(id(b) for b in run)
        x0, x1, kind = median([b["box"][0] for b in run]), median([b["box"][2] for b in run]), max({b["kind"] for b in run}, key=[b["kind"] for b in run].count)
        new = []
        for b, c in zip(run, run[1:]):
            gap = (c["box"][1] - b["box"][1]) / pitch
            n = round(gap)
            if 2 <= n <= 5 and abs(gap - n) < 0.2:
                for i in range(1, n):
                    y = b["box"][1] + i * (c["box"][1] - b["box"][1]) / n
                    box = [x0, y, x1, y + tall]
                    inside, cut = held(box, lines)
                    if inside and len(cut) <= 1:
                        new.append({"kind": kind, "box": box, "p": 0.5, "holds": frozenset(inside), "mates": len(run), "weight": 0.5})
        for row in new:
            kept = [k for k in kept if not (k["kind"] in ROWS and k not in run and common(k["box"], row["box"]) > 0.5 * area(k["box"]) and (k["box"][2] - k["box"][0]) > 0.45 * (x1 - x0))]
        kept += new
        # one width for the whole run
        for b in run:
            b["box"] = [min(b["box"][0], x0) if abs(b["box"][0] - x0) < 8 else b["box"][0], b["box"][1], x1 if abs(b["box"][2] - x1) < 0.06 * w + 6 else b["box"][2], b["box"][3]]
    return kept


def pieces_of_rows(kept):
    """A row-like part inside a row of the same width is a piece of it."""
    rows = [k for k in kept if k["kind"] in ROWS and k.get("mates", 0) >= 3]
    return [k for k in kept if not any(r is not k and k["kind"] in ROWS and common(k["box"], r["box"]) > 0.8 * area(k["box"]) and area(k["box"]) < 0.9 * area(r["box"])
                                       and k["box"][2] - k["box"][0] > 0.6 * (r["box"][2] - r["box"][0]) for r in rows)]


def bars(kept, width, height):
    """Pieces of one bar, side by side at one height near the top or the foot, are one bar over their whole width."""
    L = [k for k in kept if k["kind"] in BARS or k.get("by") == "words"]
    for a in sorted([k for k in L if k["kind"] in BARS and k["box"][2] - k["box"][0] > 0.3 * width], key=lambda k: -k["p"]):
        if a not in kept or not (a["box"][1] < 0.12 * height or a["box"][3] > 0.9 * height):
            continue
        tall = a["box"][3] - a["box"][1]
        grew = True
        while grew:
            grew = False
            for b in L:
                if b is a or b not in kept:
                    continue
                y = min(a["box"][3], b["box"][3]) - max(a["box"][1], b["box"][1])
                gap = max(a["box"][0], b["box"][0]) - min(a["box"][2], b["box"][2])
                if y > 0.7 * min(tall, b["box"][3] - b["box"][1]) and b["box"][3] - b["box"][1] < 1.3 * tall and -4 <= gap < 0.04 * width:
                    u = [min(a["box"][0], b["box"][0]), min(a["box"][1], b["box"][1]), max(a["box"][2], b["box"][2]), max(a["box"][3], b["box"][3])]
                    if any(k is not a and k is not b and crosses({"box": u, "holds": frozenset()}, k) for k in kept):
                        continue
                    a["box"], a["holds"] = u, a["holds"] | b["holds"]
                    kept = [k for k in kept if k is not b]
                    grew = True
    return kept


def orphans(kept, lines, width, height):
    """Parts for the words that only a large part, or none, holds: lines that stand close together are one part."""
    small = [k for k in kept if area(k["box"]) < 0.12 * width * height]
    big = [k for k in kept if area(k["box"]) >= 0.12 * width * height]
    free = [l for l in lines if not any(common(k["box"], l) > 0.5 * area(l) for k in small)]
    home = [min([b for b in big if common(b["box"], l) > 0.8 * area(l)], key=lambda b: area(b["box"]), default=None) for l in free]
    parent = list(range(len(free)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i, a in enumerate(free):
        for j in range(i):
            b = free[j]
            if home[i] is not home[j]:
                continue
            h = max(min(a[3] - a[1], b[3] - b[1]), 6)
            beside = min(a[3], b[3]) - max(a[1], b[1]) > 0.5 * h and max(a[0], b[0]) - min(a[2], b[2]) < 6 * h
            under = min(a[2], b[2]) - max(a[0], b[0]) > 0 and 0 <= max(a[1], b[1]) - min(a[3], b[3]) < 0.95 * h
            if beside or under:
                parent[root(i)] = root(j)
    groups = defaultdict(list)
    for i, l in enumerate(free):
        groups[root(i)].append(l)
    out = []
    for g in groups.values():
        box = [min(l[0] for l in g) - 6, min(l[1] for l in g) - 5, max(l[2] for l in g) + 6, max(l[3] for l in g) + 5]
        box = [max(0, box[0]), max(0, box[1]), min(width, box[2]), min(height, box[3])]
        wide, tall = box[2] - box[0], box[3] - box[1]
        if len(g) < 2 and wide < 0.08 * width:
            continue                                                    # one short word alone: it stays a piece of the part around it
        if any(0.12 * min(area(box), area(k["box"])) < common(box, k["box"]) < 0.86 * min(area(box), area(k["box"])) for k in kept):
            continue
        kind = "toolbar" if tall < 0.05 * height and wide > 0.2 * width else "text-block"
        out.append({"kind": kind, "box": box, "p": 0.3, "holds": frozenset(), "mates": 0, "weight": 0.3, "by": "words"})
    return out


def twins(parts):
    """[(outer index, inner index)] of nested parts with one kind that cannot hold its own: one of the two is wrong.
    Asked after the names, because the decision model, not the finder, says the kind and which of the two is the whole part."""
    out = []
    for i, a in enumerate(parts):
        for j, b in enumerate(parts):
            if i != j and a["kind"] == b["kind"] and a["kind"] not in HOLDS_OWN_KIND and area(a["box"]) >= area(b["box"]) \
                    and common(a["box"], b["box"]) > 0.86 * area(b["box"]):
                out.append((i, j))
    return out


def clean(found, words, width, height):
    """found: [{"kind", "box", "p", "by"?}] in pixels; words: [box] of the lines of text. Returns the same shape, fewer and whole."""
    lines = [w for w in words if w[2] - w[0] > 3 and w[3] - w[1] > 3]
    boxes = []
    for f in found:
        box = mend(f["box"], lines, width, height)
        inside, cut = held(box, lines)
        p = f["p"] * 0.45 ** min(3, len(cut)) if len(cut) < 0.5 * len(inside) + 2 else 0.0
        if cut and f.get("tile"):
            p = 0.0                                                     # a box of a tile (rows.find_tiled) adds a part only when it is clean
        if p < 0.04 or area(box) > 0.97 * width * height:
            continue
        for i in inside:
            l = lines[i]
            box = [min(box[0], l[0] - 1), min(box[1], l[1] - 1), max(box[2], l[2] + 1), max(box[3], l[3] + 1)]
        boxes.append({**f, "box": [max(0, box[0]), max(0, box[1]), min(width, box[2]), min(height, box[3])], "p": p, "holds": frozenset(inside)})
    boxes = one_for_each(boxes)
    for a in boxes:
        a["mates"] = sum(1 for b in boxes if b is not a and (b["kind"] == a["kind"] or {a["kind"], b["kind"]} <= ROWS) and like(a["box"], b["box"]))
        a["weight"] = a["p"] + 0.12 * math.log1p(a["mates"]) + 0.015 * min(8, len(a["holds"]))
    kept = []
    for c in sorted(boxes, key=lambda c: -c["weight"]):
        if not c["holds"] and c["kind"] not in PICTURES and c["p"] < 0.5 and c["mates"] < 3:
            continue                                                    # nothing in it, and nothing says that it is a picture
        if c["p"] < (FLOOR_ROW if c["mates"] >= 3 else FLOOR):
            continue
        c = settle(c, kept, lines)
        if c is None:
            continue
        kept.append(c)
    kept = pieces_of_rows(complete(kept, lines))
    kept += orphans(kept, lines, width, height)
    kept = bars(kept, width, height)
    return [{"kind": k["kind"], "box": [float(v) for v in k["box"]], "p": float(min(0.99, k["p"])), **({"by": k["by"]} if k.get("by") else {})} for k in sorted(kept, key=lambda k: -k["p"])]
