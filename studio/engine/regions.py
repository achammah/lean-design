"""The main area of a screen, read from its own structure when the finders leave it in pieces.

Finders learn from cards, tables and forms. A log, a conversation or a terminal has no such outline, so they box single lines.
Its structure is plain all the same: long rules cut the area into bands, and in a band a narrow column at the left (a name, a time,
a number) starts each entry. An entry runs from its start to the next one."""
import numpy as np

from .tree import BARS, area, common, crosses

TEXT_LIKE = {"post", "message", "event", "text-block", "toolbar", "section-header", "list-item", "button-row", "breadcrumb", "field", "filter-bar", "alert", "page-header", "status-bar"}
SIDE = {"side-nav", "list", "table", "tree", "panel", "conversation", "feed"}


def labels_only(box, lines):
    """A finder's tall narrow box over the label column of a log ("sys", "ops"): the words it holds each have text just right
    of it, at their height. Such a box is no side panel."""
    inside = [l for l in lines if common(box, l) > 0.8 * area(l)]
    if len(inside) < 3:
        return False
    tall = sorted(l[3] - l[1] for l in inside)[len(inside) // 2]
    beside = [l for l in inside if any(m[0] >= box[2] - 2 and m[0] - l[2] < 4 * tall and min(m[3], l[3]) - max(m[1], l[1]) > 0.3 * (l[3] - l[1]) for m in lines)]
    return len(beside) >= 0.7 * len(inside)


def main_area(parts, width, height, lines=()):
    """The screen without its bars and side panels: [x0, y0, x1, y1]."""
    x0, y0, x1, y1 = 0.0, 0.0, float(width), float(height)
    for _ in range(3):
        for p in parts:
            if p.get("by") == "words" or labels_only(p["box"], lines) or \
                    (lines and p["p"] < 0.3 and sum(common(p["box"], l) > 0.8 * area(l) for l in lines) < 3):
                continue                                         # a label column, or an unsure panel with nearly no words
            b = p["box"]
            w, h = b[2] - b[0], b[3] - b[1]
            if p["kind"] in SIDE and h > 0.45 * height and w < 0.42 * width:
                if b[0] <= x0 + 0.03 * width and b[2] > x0:
                    x0 = b[2]
                elif b[2] >= x1 - 0.03 * width and b[0] < x1:
                    x1 = b[0]
            elif p["kind"] in BARS and h < 0.1 * height and w > 0.45 * (x1 - x0):
                if b[1] <= y0 + 0.05 * height and b[3] > y0:
                    y0 = b[3]
                elif b[3] >= y1 - 0.03 * height and b[1] < y1:
                    y1 = b[1]
    return [x0, y0, x1, y1]


def rules(gray, box):
    """The y of each horizontal line that runs over nearly the whole width of the box."""
    x0, y0, x1, y1 = [int(v) for v in box]
    g = gray[y0:y1, x0 + 4:x1 - 4].astype(int)
    if g.shape[0] < 4 or g.shape[1] < 40:
        return []
    step = (np.abs(np.diff(g, axis=0)) > 7).mean(axis=1)
    out = []
    for y in np.where(step > 0.95)[0]:
        if not out or y + y0 - out[-1] > 6:
            out.append(int(y + y0))
    return out


def marks(gray, best, band):
    """Every mark of the column, read from the ink: the word reader misses some short ones."""
    x0, x1 = int(min(l[0] for l in best)) - 2, int(max(l[2] for l in best)) + 2
    y0, y1 = int(band[1]) + 2, int(band[3]) - 2
    g = gray[y0:y1, max(0, x0):x1].astype(int)
    if g.size < 50:
        return best
    ink = (np.abs(g - np.median(g)) > 40).sum(axis=1) > 1
    size = sorted(l[3] - l[1] for l in best)[len(best) // 2]
    out, start = [], None
    for i, on in enumerate(list(ink) + [False]):
        if on and start is None:
            start = i
        elif not on and start is not None:
            if 0.55 * size <= i - start <= 2.1 * size:
                out.append([float(x0 + 2), float(start + y0), float(x1 - 2), float(i + y0)])
            start = None
    return out if len(out) >= len(best) else best


def ink_starts(lines, band, gray, tall):
    """Starts that the word reader missed (a label of two letters): marks of ink in a narrow strip at the left of the band,
    left of all its text, each with text just right of it at its height."""
    first = float(np.percentile([l[0] for l in lines], 20))          # where the text starts; a few labels lie left of it
    x0, x1 = int(band[0]) + 2, int(min(first - 2, band[0] + 0.06 * (band[2] - band[0])))
    if x1 - x0 < tall:
        return []
    g = gray[int(band[1]):int(band[3]), x0:x1].astype(int)
    if g.size < 50:
        return []
    ink = (np.abs(g - np.median(g)) > 40).sum(axis=1) > 1
    out, start = [], None
    for i, on in enumerate(list(ink) + [False]):
        if on and start is None:
            start = i
        elif not on and start is not None:
            if 0.45 * tall <= i - start <= 2.1 * tall:
                cols = np.flatnonzero((np.abs(g[start:i] - np.median(g)) > 40).any(axis=0))
                m = [float(x0 + cols[0]), float(start + band[1]), float(x0 + cols[-1] + 1), float(i + band[1])]
                if m[2] - m[0] >= tall and any(l[0] > m[2] and l[0] - m[2] < 4 * tall and min(l[3], m[3]) - max(l[1], m[1]) > 0.3 * (m[3] - m[1]) for l in lines):
                    out.append(m)
            start = None
    return out


def starts(lines, band, gray):
    """The lines of a narrow column at the left that start the entries of a band, top to bottom; [] when there is none."""
    wide = band[2] - band[0]
    tall = sorted(l[3] - l[1] for l in lines)[len(lines) // 2]
    narrow = [l for l in lines if l[2] - l[0] < 0.09 * wide and l[3] - l[1] < 2.2 * tall and l[0] < band[0] + 0.15 * wide]
    best = []
    for a in narrow:
        same = [l for l in narrow if abs(l[0] - a[0]) < 5]
        # a start has text beside it, at a distance, and is about as wide as the other starts
        same = [l for l in same if any(m[0] > l[2] + 0.6 * tall and min(m[3], l[3]) - max(m[1], l[1]) > 0.3 * (l[3] - l[1]) for m in lines)]
        if same:
            typical = sorted(l[2] - l[0] for l in same)[len(same) // 2]
            same = [l for l in same if l[2] - l[0] <= 2.2 * typical]
        if len(same) > len(best):
            best = same
    ink = ink_starts(lines, band, gray, tall)
    if len(ink) >= 3 and (len(best) < 3 or min(l[0] for l in ink) < min(l[0] for l in best) - tall):
        best = ink                                         # labels left of the text that the word reader missed
    if len(best) < 3:
        return []
    left = min(l[0] for l in best)
    right = max(l[2] for l in best)
    first, last = min(l[1] for l in best), max(l[3] for l in best)
    others = [l for l in lines if l not in best and first - tall <= l[1] <= last]
    beside = [l for l in others if l[0] > right - 2]
    if len(beside) < 0.85 * len(others) or len(others) < 1.5 * len(best):
        return []                                      # the column is not at the left of the text
    best = sorted(best, key=lambda l: l[1])
    gaps = [b[1] - a[1] for a, b in zip(best, best[1:])]
    if min(gaps) < 1.2 * tall or left > band[0] + 0.15 * wide or len(best) < 3:
        return []
    if max(gaps) < 2.6 * tall:
        return []                                      # a plain table: one line for each start
    seen = [m for m in marks(gray, best, band) if first - tall <= m[1] <= last + tall]
    return seen if len(seen) >= len(best) else best


def read(gray, parts, lines, width, height):
    """The parts with the entries of the main area in place of its pieces. gray: the picture as a 2-D array."""
    area_box = main_area(parts, width, height, lines)
    if (area_box[2] - area_box[0]) < 0.35 * width or (area_box[3] - area_box[1]) < 0.3 * height:
        return parts
    cuts = [area_box[1]] + rules(gray, area_box) + [area_box[3]]
    out, inputs, read_one = list(parts), [], False
    for top, foot in zip(cuts, cuts[1:]):
        band = [area_box[0], top, area_box[2], foot]
        if foot - top < 14:
            continue
        inside = [l for l in lines if common(band, l) > 0.8 * area(l)]
        if not inside:
            if 18 < foot - top < 0.09 * height and len(cuts) > 2:
                inputs.append({"kind": "field", "box": [band[0] + 2, top + 2, band[2] - 2, foot - 2], "p": 0.4, "by": "words"})
            continue
        firsts = starts(inside, band, gray)
        if not firsts:
            continue
        # cards, tables, charts, a calendar: the finders read this band, leave it to them
        if any(p["kind"] not in TEXT_LIKE | {"conversation", "feed", "list", "section"} and p["p"] >= 0.35 and
               (common(p["box"], band) > 0.1 * area(band) or common(p["box"], band) > 0.8 * area(p["box"]) > 0.01 * area(band)) for p in out):
            continue
        entries = []
        ends = [f[1] for f in firsts[1:]] + [foot]
        tall = firsts[0][3] - firsts[0][1]
        for first, end in zip(firsts, ends):
            mine = [l for l in inside if first[1] - 0.5 * tall <= l[1] < end - 0.5 * tall]
            # the last entry stops at a blank space of more than three lines, or where text starts left of the column's end
            if end == foot:
                mine.sort(key=lambda l: l[1])
                run = [first]
                for l in mine:
                    if l[1] - max(r[3] for r in run) > 3 * tall or (l[0] < first[2] and l[1] > first[3]):
                        break
                    run.append(l)
                mine = run
            mine = mine + [first]
            entries.append([min(l[0] for l in mine) - 5, min(l[1] for l in mine) - 4, max(l[2] for l in mine) + 5, max(l[3] for l in mine) + 4])
        x0, x1 = max(band[0], min(e[0] for e in entries)), min(band[2], max(e[2] for e in entries))
        hull = [x0, entries[0][1], x1, entries[-1][3]]
        out = [p for p in out if not (p["kind"] in TEXT_LIKE and common(p["box"], hull) > 0.5 * area(p["box"]) and area(p["box"]) < 0.9 * area(band))]
        out = [p for p in out if not (0.1 * area(hull) < common(p["box"], hull) < 0.9 * area(hull) and area(p["box"]) > 0.3 * area(hull))]
        read_one = True
        out.append({"kind": "conversation", "box": hull, "p": 0.55, "by": "words"})
        out += [{"kind": "message", "box": [x0 + 1, e[1], x1 - 1, e[3]], "p": 0.55, "by": "words"} for e in entries]
    return out + [i for i in inputs if not any(crosses({"box": i["box"], "holds": frozenset()}, {"box": p["box"], "holds": frozenset()}) for p in out)] if read_one else parts
