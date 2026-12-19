"""Rows, columns, cells and tabs read from the pixels and the words, after the finders.

A finder boxes each row of a dense table on its own, so the rows come out cut in two, with five right ends, or missing.
The structure of such a screen is exact all the same:
  1. long horizontal rules at one steady distance cut a table into rows; the rule's own length is the width of every row
  2. vertical rules that run through the rows, and the starts of the words that line up from row to row, cut the rows into cells
  3. a row at the top of the table with another ground, or with smaller words, is its header
  4. lines of words at one steady distance whose pieces line up in two or more columns are the rows of a table without rules
  5. short vertical rules of one height side by side cut a strip into tabs
A finder's box then gives the kind; the structure gives the edges. Where no structure is found, the finders stand.
Then every line of words and every icon must lie in a part: what is left over is grouped by nearness into parts.

    read(picture, parts, lines, width, height) -> parts      picture: PIL image; parts: tree.clean's shape; lines: word boxes
    coverage(parts, lines, icons, width, height) -> share of the lines and icons that lie in a small part

Each part made here carries "by": "words" with p 0.55 (framing.protected keeps its edges), and "role":
table, header, row, cell, strip, tab, line, bar, text, icon. Tiles: find_tiled runs the finders on the whole picture and on tiles."""
import os

import cv2
import numpy as np

from .regions import TEXT_LIKE
from .tree import BARS, ROWS, area, common, crosses, held, overlap

STEP = 6                  # a rule: the grey changes by more than this from one pixel to the next
CONTAINERS = {"side-nav", "list", "table", "panel", "conversation", "feed", "section", "card-grid", "form", "page-header",
              "top-bar", "site-footer", "kanban", "document", "dialog", "tree", "card"}
MADE = 0.55               # the score of a part made from the structure


def _runs(mask, least, gap=3):
    """(index of the row of the mask, first, last) of each run of True at least `least` long; holes up to `gap` are closed."""
    out = []
    for i in np.flatnonzero(mask.sum(axis=1) >= least):
        idx = np.flatnonzero(mask[i])
        cut = np.flatnonzero(np.diff(idx) > gap + 1)
        for a, b in zip(np.r_[idx[0], idx[cut + 1]], np.r_[idx[cut], idx[-1]]):
            if b - a + 1 >= least:
                out.append((int(i), int(a), int(b) + 1))
    return out


def _merge(segments, near=4, tol=10):
    """Edges on neighbouring pixel rows with the same ends are one rule (a rule of 1 px has an edge above and one below)."""
    out = []
    for i, a, b in sorted(segments):
        last = next((s for s in reversed(out) if i - s[3] <= near and abs(s[1] - a) <= tol and abs(s[2] - b) <= tol), None)
        if last:
            last[1], last[2], last[3] = min(last[1], a), max(last[2], b), i
        else:
            out.append([i, a, b, i])
    return [[int((s[0] + s[3]) / 2 + 1), s[1], s[2]] for s in out]           # the middle of the rule, in pixel rows


def hrules(gray, least):
    """[[y, x0, x1]] of the horizontal rules and ground edges at least `least` px long."""
    return _merge(_runs(np.abs(np.diff(gray, axis=0)) > STEP, least))


def vrules(gray, least):
    """[[x, y0, y1]] of the vertical rules at least `least` px long."""
    return _merge(_runs((np.abs(np.diff(gray, axis=1)) > STEP).T, least))


def _tall(lines):
    return float(np.median([l[3] - l[1] for l in lines])) if lines else 14.0


def _in(box, b, share=0.8):
    return common(box, b) >= share * max(area(b), 1e-9)


def _cluster(values, tol):
    """Groups of values that lie within tol of the previous one: [(centre, members)]."""
    out = []
    for v in sorted(values):
        if out and v - out[-1][-1] <= tol:
            out[-1].append(v)
        else:
            out.append([v])
    return [(float(np.median(g)), g) for g in out]


def _steady(ys, tall):
    """The longest runs of at least 4 rules at one distance: [[y, ...]]."""
    runs, best = [], []
    ys = sorted(ys)
    i = 0
    while i < len(ys) - 1:
        run = [ys[i], ys[i + 1]]
        pitch = ys[i + 1] - ys[i]
        j = i + 2
        while j < len(ys):
            gap = ys[j] - run[-1]
            if abs(gap - pitch) <= max(2.0, 0.035 * pitch):
                run.append(ys[j])
                j += 1
            else:
                break
        if len(run) >= 4 and 1.3 * tall <= pitch <= 8 * tall:
            runs.append(run)
            i = j - 1
        else:
            i += 1
    return runs


def _columns(rows, lines, x0, x1, verticals, header):
    """The column edges [x0, c1, ..., x1] of rows from vertical rules that run through them and from aligned word starts."""
    top, foot = rows[0][0], rows[-1][1]
    cuts = [v[0] for v in verticals if x0 + 4 < v[0] < x1 - 4 and min(v[2], foot) - max(v[1], top) > 0.6 * (foot - top)]
    body = rows[1:] if header else rows
    starts, count = [], 0
    for y0, y1 in body:
        mine = [l for l in lines if _in([x0, y0, x1, y1], l)]
        starts += sorted({round(l[0]) for l in mine})
        count += 1
    tall = _tall(lines)
    found = [c for c, g in _cluster(starts, 6) if len(g) >= max(2, 0.4 * count)]
    if header:
        found += [round(l[0]) for l in lines if _in([x0, rows[0][0], x1, rows[0][1]], l)]
    edges = sorted(set([x0, x1] + [int(c) for c in cuts]))
    for s in sorted(found):
        if all(abs(s - e) > 1.5 * tall for e in edges):
            edges.append(int(s - 0.6 * tall))
            edges.sort()
    return edges


def _ink(gray, box):
    """True when the box holds a mark: some pixels far from its usual grey, away from its edges."""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    g = gray[y0 + 3:y1 - 2, x0 + 3:x1 - 2]
    return g.size > 0 and int((np.abs(g - np.median(g)) > 40).sum()) >= 6


def _ground(gray, box, lines):
    """The usual grey of a box where there are no words."""
    x0, y0, x1, y1 = [int(v) for v in box]
    g = gray[y0 + 2:max(y0 + 3, y1 - 2), x0 + 2:max(x0 + 3, x1 - 2)]
    return float(np.median(g)) if g.size else 0.0


def grids(gray, lines, verticals, width, height):
    """Tables cut by rules: [{"box", "rows": [[y0, y1]], "cols": [x...], "header": bool}]."""
    tall = _tall(lines)
    rules = hrules(gray, max(80, int(0.12 * width)))
    families = []
    for r in sorted(rules, key=lambda r: -(r[2] - r[1])):
        f = next((f for f in families if abs(f[0][1] - r[1]) <= 4 and abs(f[0][2] - r[2]) <= 4), None)
        (f.append(r) if f else families.append([r]))
    out = []
    for f in families:
        for run in _steady([r[0] for r in f], tall):
            x0, x1 = min(r[1] for r in f), max(r[2] for r in f)
            rows = [[a, b] for a, b in zip(run, run[1:])]
            grounds = [_ground(gray, [x0, a, x1, b], lines) for a, b in rows]
            body = float(np.median(grounds))
            # a row of another ground near the top, with the rows of the body under it, is the header: the table starts there
            start = next((i for i in range(min(3, len(rows) - 3)) if abs(grounds[i] - body) >= 3
                          and all(abs(g - body) < 3 for g in grounds[i + 1:i + 4])), 0)
            rows, grounds = rows[start:], grounds[start:]
            inside = [[l for l in lines if _in([x0, a, x1, b], l)] for a, b in rows]
            if len(rows) < 3 or sum(bool(i) for i in inside) < 0.6 * len(rows):
                continue                                         # stripes of an empty ground, not rows
            heights = [np.median([l[3] - l[1] for l in i]) for i in inside if i]
            header = bool(inside[0]) and (abs(grounds[0] - body) >= 3 or
                                         np.median([l[3] - l[1] for l in inside[0]]) < 0.9 * np.median(heights[1:] or heights))
            run = [rows[0][0]] + [b for _, b in rows]
            cols = _columns(rows, lines, x0, x1, verticals, header)
            out.append({"box": [x0, run[0], x1, run[-1]], "rows": rows, "cols": cols, "header": header, "by": "rules"})
    return out


def _text_rows(lines):
    """Lines of words that stand at one height: [[box, pieces]] top to bottom."""
    out = []
    for l in sorted(lines, key=lambda l: (l[1], l[0])):
        h = l[3] - l[1]
        row = next((r for r in out if abs((r[0][1] + r[0][3]) / 2 - (l[1] + l[3]) / 2) < 0.4 * h), None)
        if row:
            row[1].append(l)
            row[0] = [min(row[0][0], l[0]), min(row[0][1], l[1]), max(row[0][2], l[2]), max(row[0][3], l[3])]
        else:
            out.append([list(l), [l]])
    return out


def line_tables(lines, parts, width, height):
    """Tables without rules: at least 3 lines at one steady distance that start at one x, whose pieces line up in a second column."""
    tall = _tall(lines)
    holders = [p for p in parts if p["kind"] not in ROWS | {"list", "table", "description-list"} and p.get("role") not in ("row", "cell", "header", "tab")]
    entries = [p["box"] for p in parts if p["kind"] in ("message", "post", "event", "conversation") and p.get("by") == "words"]
    lines = [l for l in lines if not any(_in(e, l, 0.5) for e in entries)]

    def home(l):
        h = [p for p in holders if _in(p["box"], l, 0.9)]
        return id(min(h, key=lambda p: area(p["box"]))) if h else None

    def within(l, first):
        h = [p for p in holders if _in(p["box"], first, 0.9)]
        return not h or _in(min(h, key=lambda p: area(p["box"]))["box"], l, 0.9)
    out, used = [], set()
    for x, group in _cluster([l[0] for l in lines], 4):
        firsts = sorted([l for l in lines if abs(l[0] - x) <= 4 and id(l) not in used], key=lambda l: l[1])
        if len(firsts) < 3:
            continue
        runs, run = [], [firsts[0]]
        for l in firsts[1:]:
            pitch = run[1][1] - run[0][1] if len(run) > 1 else l[1] - run[-1][1]
            gap = l[1] - run[-1][1]
            between = [m for m in lines if m[0] < x - 4 and run[-1][3] < m[1] < l[1] and m[0] > x - 8 * tall]
            if 1.2 * tall <= gap <= 4 * tall and abs(gap - pitch) <= max(2.0, 0.07 * pitch) and home(l) == home(run[0]) and not between:
                run.append(l)
            else:
                runs.append(run)
                run = [l]
        runs.append(run)
        for run in runs:
            if len(run) < 3:
                continue
            pitch = float(np.median([b[1] - a[1] for a, b in zip(run, run[1:])]))
            hold = home(run[0])
            pieces = []
            for first in run:
                mid = (first[1] + first[3]) / 2
                pieces.append([l for l in lines if l is not first and abs((l[1] + l[3]) / 2 - mid) < 0.4 * (first[3] - first[1])
                               and l[0] > first[2] and within(l, first)])
            if sum(bool(p) for p in pieces) < 0.7 * len(run):
                continue
            lefts = [c for c, g in _cluster([round(l[0]) for p in pieces for l in p], 6) if len(g) >= 0.6 * len(run)]
            rights = [c for c, g in _cluster([round(l[2]) for p in pieces for l in p], 6) if len(g) >= 0.6 * len(run)]
            if not lefts and not rights:
                continue
            every = run + [l for p in pieces for l in p]
            x0, x1 = min(l[0] for l in every) - 6, max(l[2] for l in every) + 6
            lead = max(2.0, (pitch - tall) / 2)
            ys = [l[1] - lead for l in run] + [run[-1][1] - lead + pitch]
            rows = [[a, b] for a, b in zip(ys, ys[1:])]
            # the last row ends under its own words
            last = [l for l in every if l[1] >= rows[-1][0]]
            rows[-1][1] = max(l[3] for l in last) + lead
            flat = [l for p in pieces for l in p]
            starts = [c for c in lefts if c > run[0][2]]
            for c in rights:                                     # a column set to the right: it starts at its widest piece
                s0 = min(l[0] for l in flat if abs(l[2] - c) <= 6)
                if all(abs(s0 - s) > 2 * tall and not (min(l[0] for l in flat if abs(l[0] - s) <= 6) <= s0 <= max(l[2] for l in flat if abs(l[0] - s) <= 6)) for s in starts):
                    starts.append(s0)
            cols = sorted(set([int(x0), int(x1)] + [int(c - 0.6 * tall) for c in starts]))
            used.update(id(l) for l in every)
            out.append({"box": [x0, rows[0][0], x1, rows[-1][1]], "rows": rows, "cols": cols, "header": not pieces[0], "by": "words"})
    return out


def strips(gray, lines, width, height):
    """Strips cut by short vertical rules of one height side by side (tabs, a bar of counts): [{"box", "cuts"}]."""
    tall = _tall(lines)
    rules = [v for v in vrules(gray, max(16, int(1.6 * tall))) if v[2] - v[1] < 4 * tall]
    edge = np.abs(np.diff(gray, axis=0)) > STEP

    def corner(x, y):
        """A horizontal edge runs off from this end to one side only: the corner of a box, so its side, no cut.
        (A cut between two rules of a bar meets them in a T: the rule runs on to both sides.)"""
        y0, y1 = max(0, y - 2), min(edge.shape[0], y + 3)
        left = edge[y0:y1, max(0, x - 12):max(0, x - 3)].any(axis=0).mean() if x > 12 else 0
        right = edge[y0:y1, x + 3:x + 12].any(axis=0).mean() if x + 12 < edge.shape[1] else 0
        return (left > 0.7) != (right > 0.7)
    rules = [v for v in rules if not (corner(v[0], v[1]) and corner(v[0], v[2]))]
    # a stroke of a letter or the side of a box around a word is no cut
    rules = [v for v in rules if not any(l[0] - 2 <= v[0] <= l[2] + 2 and min(l[3], v[2]) - max(l[1], v[1]) > 0.5 * (l[3] - l[1]) for l in lines)]
    out = []
    for v in sorted(rules, key=lambda v: (v[1], v[0])):
        s = next((s for s in out if abs(s["y"][0] - v[1]) <= 4 and abs(s["y"][1] - v[2]) <= 4), None)
        if s:
            s["xs"].append(v[0])
        else:
            out.append({"y": [v[1], v[2]], "xs": [v[0]]})
    found = []
    for s in out:
        xs = [c for c, _ in _cluster(s["xs"], 8)]
        if len(xs) < 2:
            continue
        y0, y1 = s["y"]
        reach = 1.3 * max(np.diff(xs)) if len(xs) > 2 else 0.25 * width
        inner = [l for l in lines if l[1] >= y0 - 2 and l[3] <= y1 + 2 and xs[0] - reach <= l[0] and l[2] <= xs[-1] + reach]
        if len(inner) < 2:
            continue
        x0 = min([l[0] for l in inner] + xs) - 4
        x1 = max([l[2] for l in inner] + xs) + 4
        cuts = [x0] + xs + [x1]
        cells = [[a, b] for a, b in zip(cuts, cuts[1:]) if any(_in([a, y0, b, y1], l, 0.6) for l in inner) or (b - a > tall and _ink(gray, [a, y0, b, y1]))]
        if len(cells) >= 3:
            found.append({"box": [x0, y0, x1, y1], "cells": cells})
    return found


def icons(picture, lines):
    """Small marks that are no words (pixels/parse.signs), as large as a letter or larger."""
    from .pixels import parse
    tall = _tall(lines)
    return [[float(v) for v in q] for q in parse.signs(picture, [list(l) for l in lines]) if max(q[2] - q[0], q[3] - q[1]) >= 0.6 * tall]


def _vote(parts, box, default, share=0.5):
    votes = {}
    for p in parts:
        if common(p["box"], box) > share * min(area(p["box"]), area(box)):
            votes[p["kind"]] = votes.get(p["kind"], 0) + p["p"]
    return max(votes, key=votes.get) if votes else default


def _part(kind, box, role, **extra):
    return {"kind": kind, "box": [float(v) for v in box], "p": MADE, "by": "words", "role": role, **extra}


def _uncut(cols, lines, y0, y1):
    """Column edges that run through no word of the rows: an edge that cuts a word goes."""
    inner = [l for l in lines if l[1] >= y0 - 2 and l[3] <= y1 + 2]
    return [c for i, c in enumerate(cols) if i in (0, len(cols) - 1) or not any(l[0] + 1 < c < l[2] - 1 for l in inner)]


def structure(gray, picture, lines, parts, width, height, cells=True):
    """Groups of parts that the structure gives: [[holder, row or tab, cell, ...]], one group for each table or strip."""
    tall = _tall(lines)
    verticals = vrules(gray, max(40, int(3 * tall)))
    tables = grids(gray, lines, verticals, width, height)
    taken = [t["box"] for t in tables]
    tables += [t for t in line_tables(lines, parts, width, height)
               if not any(common(t["box"], b) > 0.3 * area(t["box"]) for b in taken)]
    groups = []
    for t in tables:
        x0, x1 = t["box"][0], t["box"][2]
        kind = _vote([p for p in parts if p["kind"] in ("table", "list", "description-list")], t["box"], "table" if len(t["cols"]) > 2 else "list")
        group = [_part(kind, t["box"], "table")]
        cols = _uncut(t["cols"], lines, t["box"][1], t["box"][3])
        for i, (y0, y1) in enumerate(t["rows"]):
            row = [x0, y0, x1, y1]
            if not any(_in(row, l) for l in lines) and not _ink(gray, row):
                continue
            head = t["header"] and i == 0
            group.append(_part("list-item", row, "header" if head else "row", row=i))
            if cells and len(cols) > 2:
                for j, (a, b) in enumerate(zip(cols, cols[1:])):
                    cell = [a, y0, b, y1]
                    if any(_in(cell, l) for l in lines) or _ink(gray, cell):
                        group.append(_part("text-block", cell, "cell", row=i, col=j))
        groups.append(group)
    for s in strips(gray, lines, width, height):
        if any(common(s["box"], g[0]["box"]) > 0.3 * area(s["box"]) for g in groups):
            continue
        kind = _vote([p for p in parts if p["kind"] in BARS], s["box"], "tabs")
        groups.append([_part(kind, s["box"], "strip")] + [_part("button-row", [a, s["box"][1], b, s["box"][3]], "tab") for a, b in s["cells"]])
    return groups


def _fits(p, holder):
    return common(p["box"], holder["box"]) >= 0.86 * area(p["box"])


def _cross(a, b):
    return crosses({"box": a, "holds": frozenset()}, {"box": b, "holds": frozenset()})


TABLES = {"table", "list", "description-list"}


def merge(parts, groups):
    """The finders' parts with the structure in their place, one table or strip at a time:
    - the finder's box of the same table (a table or a list over most of it) or the same bar stands for it, grown to hold it;
    - a part that holds the table, or lies beside it, stays;
    - a row-like part inside one row, as tall as most of it, is a piece of that row: it goes and gives its kind to the row;
    - a part inside the table that crosses no row nor cell stays (a button, a picture in a cell); a sure one that lies in one
      row and crosses cells stays, and those cells go; an unsure one goes;
    - a row-like or text-like part that crosses the table, a row or a cell goes, and so does an unsure one that crosses two rows,
      or a list inside the table across two rows (a finder that saw one column as a list), or a piece of a bar across its tabs.
    Any other part that the structure would cross is a sure finder's box that says otherwise: the structure is not taken."""
    out = list(parts)
    for group in groups:
        h, units = group[0], [m for m in group if m["role"] in ("row", "header", "tab")]
        leaves = [m for m in group if m["role"] in ("cell", "tab")]
        keep, conflict, votes, outer, gone = [], False, {}, None, set()

        def crossing(p, loose):
            return conflict or not loose
        for p in out:
            loose = (p["kind"] in ROWS | BARS | TEXT_LIKE and area(p["box"]) < 1.2 * area(h["box"]) and p["p"] < 0.7) or p["p"] < 0.3
            inside = common(p["box"], h["box"])
            hit = [m for m in group[1:] if _cross(p["box"], m["box"])]
            same = (h["role"] == "table" and p["kind"] in TABLES) or (h["role"] == "strip" and p["kind"] in BARS)
            if same and outer is None and (overlap(p["box"], h["box"]) > 0.4 or inside >= 0.86 * area(h["box"])):
                grown = [min(p["box"][0], h["box"][0]), min(p["box"][1], h["box"][1]), max(p["box"][2], h["box"][2]), max(p["box"][3], h["box"][3])]
                if not any(_cross(grown, m["box"]) for m in group[1:]):
                    outer = (p, grown)                                  # the finder's table holds the header and the title too, its bar the ends
                    keep.append(p)
                    continue
            if inside <= 0.12 * min(area(p["box"]), area(h["box"])) or inside >= 0.86 * area(h["box"]):
                if hit:
                    conflict = crossing(p, loose)
                else:
                    keep.append(p)
            elif _fits(p, h):
                u = max(units, key=lambda u: common(u["box"], p["box"]), default=None)
                if u is not None and p["kind"] in ROWS | BARS | TEXT_LIKE and common(u["box"], p["box"]) > 0.6 * area(p["box"]) \
                        and (p["box"][3] - p["box"][1]) > 0.5 * (u["box"][3] - u["box"][1]):
                    if u["role"] == "row" and p["kind"] in ROWS:        # a piece of the row
                        votes.setdefault(id(u), {}).setdefault(p["kind"], 0)
                        votes[id(u)][p["kind"]] += p["p"]
                elif not hit:
                    keep.append(p)
                elif h["role"] == "strip" and p["kind"] in BARS:          # a piece of the bar
                    pass
                elif all(m["role"] == "cell" for m in hit) and p["p"] < 0.85:
                    pass                                                # an unsure part across cells of one row goes
                elif all(m["role"] == "cell" for m in hit):            # a sure one stays, and those cells go
                    gone.update(id(m) for m in hit)
                    keep.append(p)
                elif not (sum(m["role"] in ("row", "header") for m in hit) >= 2 and (p["p"] < 0.5 or p["kind"] in TABLES)):
                    conflict = crossing(p, loose)
            else:
                conflict = crossing(p, loose)
        if conflict:
            continue
        for u in units:
            if votes.get(id(u)):
                u["kind"] = max(votes[id(u)], key=votes[id(u)].get)
        if outer is not None:
            outer[0]["box"] = outer[1]
        out = keep + [m for m in (group[1:] if outer is not None else group) if id(m) not in gone]
    return out


def widths(parts, lines=()):
    """Rows of one column are of one width: the rows that a finder boxed beside rows of the structure, with nearly the same
    left and right ends and height, take the ends of the structure, when no box is crossed by it."""
    rows = [p for p in parts if p["kind"] in ROWS and p.get("role") not in ("cell", "tab", "text", "icon", "header", "line")]
    done = set()
    for a in sorted(rows, key=lambda p: (p.get("role") != "row", -p["p"])):
        if id(a) in done:
            continue
        w, h = a["box"][2] - a["box"][0], a["box"][3] - a["box"][1]
        run = [b for b in rows if id(b) not in done and abs(b["box"][0] - a["box"][0]) < 0.06 * w + 5
               and abs(b["box"][2] - a["box"][2]) < 0.08 * w + 6 and abs((b["box"][3] - b["box"][1]) - h) < 0.45 * h]
        made = [b for b in run if b.get("role") == "row"]
        if len(run) < 3 or not made or len(made) == len(run):
            continue
        x0 = float(np.median([b["box"][0] for b in made or run]))
        x1 = float(np.median([b["box"][2] for b in made or run]))
        for b in run:
            done.add(id(b))
            box = [x0, b["box"][1], x1, b["box"][3]]
            if not any(o is not b and _cross(box, o["box"]) for o in parts) and not held(box, lines)[1]:
                b["box"] = box
    return parts


LINED = {"text-block", "status-bar", "site-footer", "toolbar", "page-header"}


def fact_lines(parts, lines):
    """A text block whose lines are each made of separate pieces (a name, a figure, a state, side by side with gaps) is a stack
    of status lines, not a paragraph: each line gets a part of its own, of the block's width. A line just under the block, at
    its distance and its left edge, that a finder boxed alone, belongs to the block too. Returns all the parts."""
    out, gone = list(parts), set()
    every = _text_rows(lines)

    def loose(q):
        return q["kind"] in ROWS | TEXT_LIKE and not q.get("role") and q["p"] < 0.3
    for p in parts:
        if p["kind"] not in LINED or p.get("role") or id(p) in gone:
            continue
        if any(q is not p and _fits(q, p) and area(q["box"]) < area(p["box"]) for q in parts):
            continue                                                    # it holds parts: no block of lines
        rows = _text_rows([l for l in lines if _in(p["box"], l, 0.9)])
        if len(rows) < 2:
            continue
        split = 0
        for box, pieces in rows:
            pieces = sorted(pieces)
            h = box[3] - box[1]
            split += any(b[0] - a[2] > 0.8 * h for a, b in zip(pieces, pieces[1:]))
        if split < max(2, 0.66 * len(rows)):
            continue
        block = list(p["box"])
        pitch = float(np.median([b[0][1] - a[0][1] for a, b in zip(rows, rows[1:])]))
        absorbed = []
        while True:                                                     # the next line under the block, boxed alone
            last = rows[-1][0]
            nxt = next((r for r in every if abs(r[0][1] - last[1] - pitch) < 0.25 * pitch and abs(r[0][0] - rows[0][0][0]) < 2 * (last[3] - last[1])), None)
            if nxt is None:
                break
            holders = [q for q in out if q is not p and id(q) not in gone and any(_in(q["box"], l, 0.5) for l in nxt[1])]
            wide = [q for q in holders if any(_in(q["box"], l, 0.5) for r in every if r is not nxt for l in r[1])]
            if any(not loose(q) for q in holders if q not in wide) or len(holders) == len(wide):
                break
            if any(not loose(q) for q in wide if not _in(q["box"], block, 0.86)):
                break
            gone.update(id(q) for q in wide if not _in(q["box"], block, 0.86))
            holders = [q for q in holders if q not in wide]
            gone.update(id(q) for q in holders)
            absorbed += holders
            rows.append(nxt)
            block = [min(block[0], nxt[0][0] - 4), block[1], max(block[2], nxt[0][2] + 4), max(block[3], nxt[0][3] + 4)]
        made = []
        for i, (box, _) in enumerate(rows):
            up = (box[1] - rows[i - 1][0][3]) / 2 if i else min(4.0, box[1] - block[1])
            down = (rows[i + 1][0][1] - box[3]) / 2 if i + 1 < len(rows) else min(4.0, block[3] - box[3])
            made.append(_part("list-item", [block[0], box[1] - max(0.0, up), block[2], box[3] + max(0.0, down)], "line"))
        rest = [q for q in out if q is not p and id(q) not in gone]
        hit = [q for q in rest if any(_cross(m["box"], q["box"]) for m in made + [{"box": block}])]
        grow = {}
        for q in hit:                                                   # a part that held the block grows to hold it still
            if not loose(q) and common(q["box"], p["box"]) >= 0.86 * area(p["box"]):
                u = [min(q["box"][0], block[0]), min(q["box"][1], block[1]), max(q["box"][2], block[2]), max(q["box"][3], block[3])]
                if not any(_cross(u, o["box"]) for o in rest if o is not q):
                    grow[id(q)] = u
        hit = [q for q in hit if id(q) not in grow]
        if any(not loose(q) for q in hit):
            gone.difference_update(id(q) for q in absorbed)
            continue
        gone.update(id(q) for q in hit)                                  # unsure boxes across the block give way
        for q in rest:
            if id(q) in grow:
                q["box"] = [float(v) for v in grow[id(q)]]
        p["box"] = [float(v) for v in block]
        out = [q for q in out if id(q) not in gone] + made
    return out


def foot_bar(parts, lines, width, height, picture=None):
    """The last one or two lines of words of the screen, across more than half its width in its last tenth, each made of
    separate pieces: a bar at the foot. The finders often box it in halves that cut its lines; the bar is one part over the
    whole band, with a part for each of its lines. Returns the parts without the halves, and with the bar."""
    rows = sorted(_text_rows(lines), key=lambda r: r[0][1])
    band = []
    for box, pieces in reversed(rows):
        if box[1] < 0.88 * height or len(band) == 2:
            break
        if band and band[-1][0][1] - box[3] > 0.8 * (box[3] - box[1]):
            break
        band.append((box, pieces))
    band = band[::-1]
    if not band or not all(len(p) >= 2 for _, p in band):
        return parts
    x0, x1 = min(b[0] for b, _ in band), max(b[2] for b, _ in band)
    if x1 - x0 < 0.5 * width:
        return parts
    bar = [x0 - 4, max(0.0, band[0][0][1] - 4), min(float(width), x1 + 4), min(float(height), band[-1][0][3] + 4)]
    keep = []
    for p in parts:
        inside = common(p["box"], bar)
        if inside <= 0.12 * area(p["box"]) or (inside >= 0.86 * area(bar) and not _cross(p["box"], bar)):
            keep.append(p)
        elif inside >= 0.6 * area(p["box"]) and (p["kind"] in ROWS | BARS | TEXT_LIKE or p["p"] < 0.35):
            continue                                                   # a half of the bar
        elif _cross(p["box"], bar):
            return parts                                               # a sure part says otherwise
        else:
            keep.append(p)
    made = [_part(_vote([p for p in parts if p["kind"] in BARS], bar, "status-bar"), bar, "bar")]
    if len(band) == 2:
        mid = (band[0][0][3] + band[1][0][1]) / 2
        made += [_part("list-item", [bar[0], bar[1], bar[2], mid], "line"), _part("list-item", [bar[0], mid, bar[2], bar[3]], "line")]
    if any(held(m["box"], lines)[1] for m in made[1:]) and picture is not None:
        g = np.asarray(picture.convert("L"), dtype=np.int16)[int(bar[1]):int(bar[3]), int(bar[0]):int(bar[2])]
        ink = (np.abs(g - np.median(g)) > 40).sum(axis=1)
        mid_rows = range(len(ink) // 4, 3 * len(ink) // 4)
        y = min(mid_rows, key=lambda i: ink[i], default=None)            # the emptiest pixel row between the two lines
        if y is not None:
            cut = bar[1] + y
            made = made[:1] + [_part("list-item", [bar[0], bar[1], bar[2], cut], "line"), _part("list-item", [bar[0], cut, bar[2], bar[3]], "line")]
    def cuts(box):                                                      # a word box that reaches over the cut by a few pixels only is no cut
        return [l for l in lines if 0.25 < common(box, l) / max(area(l), 1e-9) < 0.75]
    if any(cuts(m["box"]) for m in made[1:]):
        made = made[:1]                                                # its lines overlap: the bar alone
    if held(made[0]["box"], lines)[1] or any(any(_cross(m["box"], k["box"]) for k in keep) for m in made):
        return parts
    return keep + made


def _small(p, width, height):
    return area(p["box"]) < 0.12 * width * height or p["kind"] not in CONTAINERS


def real_marks(marks, parts, lines, width, height):
    """The marks that are icons: in a part smaller than half the screen, or beside a word. The rest are specks of a picture
    or of the ground around the page (pixel art, the edge of a window)."""
    tall = _tall(lines)
    return [m for m in marks if any(_in(p["box"], m, 0.8) and area(p["box"]) < 0.5 * width * height for p in parts)
            or any(abs((l[1] + l[3]) / 2 - (m[1] + m[3]) / 2) < tall and min(abs(l[0] - m[2]), abs(m[0] - l[2])) < 3 * tall for l in lines)]


def coverage(parts, lines, marks, width, height):
    """The share of the lines of words and the icons that lie in a part that is small or no container."""
    items = list(lines) + list(marks)
    if not items:
        return 1.0
    small = [p for p in parts if _small(p, width, height) or p["kind"] == "media"]     # a mark on a film is a piece of it
    return sum(any(_in(p["box"], i, 0.8) for p in small) for i in items) / len(items)


def leftovers(parts, lines, marks, width, height):
    """Parts for the lines and icons that no small part holds: those that stand close together are one part (text-block),
    icons alone are a part of their own; a group that would cross a part is cut back to its items."""
    tall = _tall(lines)
    small = [p for p in parts if _small(p, width, height)]
    free = [("w", l) for l in lines if not any(_in(p["box"], l, 0.8) for p in small)]
    # a mark in no part at all, far from any word, is a speck of a picture or a ground (pixel art, a wallpaper): no icon
    free += [("i", m) for m in marks if not any(_in(p["box"], m, 0.8) for p in small)
             and any(m is r for r in real_marks([m], parts, lines, width, height))]
    if not free:
        return []
    holders = [p for p in parts if not _small(p, width, height)]
    home = [id(min([h for h in holders if _in(h["box"], b)], key=lambda h: area(h["box"]), default=None)) for _, b in free]
    parent = list(range(len(free)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    tall = _tall(lines)
    for i, (_, a) in enumerate(free):
        for j in range(i):
            b = free[j][1]
            if home[i] != home[j]:
                continue
            h = max(min(a[3] - a[1], b[3] - b[1]), 0.6 * tall)
            beside = min(a[3], b[3]) - max(a[1], b[1]) > 0.4 * h and max(a[0], b[0]) - min(a[2], b[2]) < 2.5 * h
            under = min(a[2], b[2]) - max(a[0], b[0]) > 0 and 0 <= max(a[1], b[1]) - min(a[3], b[3]) < 0.95 * h
            if beside or under:
                parent[root(i)] = root(j)
    groups = {}
    for i, item in enumerate(free):
        groups.setdefault(root(i), []).append(item)
    out = []

    def place(chunk, depth=0):
        """One part for the chunk; where it would cross a part, the chunk is cut along that part's edge."""
        box = [min(b[0] for _, b in chunk) - 3, min(b[1] for _, b in chunk) - 3, max(b[2] for _, b in chunk) + 3, max(b[3] for _, b in chunk) + 3]
        box = [max(0.0, box[0]), max(0.0, box[1]), min(float(width), box[2]), min(float(height), box[3])]
        other = next((p for p in parts + out if _cross(box, p["box"])), None)
        if other is None:
            words = any(t == "w" for t, _ in chunk)
            out.append(_part("text-block" if words else "button-row", box, "text" if words else "icon"))
            return
        if len(chunk) == 1 or depth > 8:
            tight = [float(v) for v in chunk[0][1]]
            if len(chunk) == 1:                                         # an icon on the edge of a bar or a menu: the bar grows to hold it
                for q in [q for q in parts if _cross(tight, q["box"]) and q["kind"] in CONTAINERS | BARS and common(q["box"], tight) > 0.4 * area(tight)]:
                    u = [min(q["box"][0], tight[0]), min(q["box"][1], tight[1]), max(q["box"][2], tight[2]), max(q["box"][3], tight[3])]
                    if not any(o is not q and _cross(u, o["box"]) for o in parts + out):
                        q["box"] = u
            if len(chunk) == 1 and not any(_cross(tight, p["box"]) for p in parts + out):
                out.append(_part("text-block" if chunk[0][0] == "w" else "button-row", tight, "text" if chunk[0][0] == "w" else "icon"))
            elif len(chunk) > 1:
                for c in chunk:
                    place([c], depth + 1)
            return
        bands = []                                                      # first along its lines: a line the reader missed stays one part
        for c in sorted(chunk, key=lambda c: (c[1][1] + c[1][3]) / 2):
            mid = (c[1][1] + c[1][3]) / 2
            if bands and abs(mid - bands[-1][-1][0]) < 0.6 * tall:
                bands[-1].append((mid, c))
            else:
                bands.append([(mid, c)])
        if len(bands) > 1:
            for band in bands:
                place([c for _, c in band], depth + 1)
            return
        within = [c for c in chunk if common(other["box"], c[1]) > 0.5 * area(c[1])]
        rest = [c for c in chunk if c not in within]
        for part in ([within, rest] if within and rest else [[c] for c in chunk]):
            place(part, depth + 1)
    for g in groups.values():
        place(g)
    return out


def icon_runs(parts, marks, lines):
    """Icons of one size in a column or a row at a steady distance (a side menu, a bar of icons) are repeated items: each gets
    a part of its own, when it lies in no part other than a bar or a side menu and its box crosses nothing."""
    tall = _tall(lines)
    out, used = [], set()
    made = [q["box"] for q in parts if q.get("role") in ("row", "header", "cell", "tab", "line")]
    marks = [m for m in marks if not any(_in(b, m, 0.8) for b in made)]          # a mark in a cell is a piece of the cell
    all_marks = list(marks)
    for axis in (0, 1):                                   # 0: a column (same x), 1: a row (same y)
        for a in sorted(marks, key=lambda m: (m[axis], m[1 - axis])):
            if id(a) in used:
                continue
            c = (a[axis] + a[axis + 2]) / 2
            size = max(a[2] - a[0], a[3] - a[1])
            run = sorted([m for m in marks if id(m) not in used and abs((m[axis] + m[axis + 2]) / 2 - c) < 0.25 * size
                          and 0.6 * size < max(m[2] - m[0], m[3] - m[1]) < 1.6 * size], key=lambda m: m[1 - axis])
            if len(run) < 3:
                continue
            unit = float(np.median(np.diff([m[1 - axis] for m in run])))
            if unit < size or unit > 5 * size + 2 * tall:
                continue
            # the longest stretch at the unit distance; a place left free (a selected item) is a step of two
            best, cur = [], [run[0]]
            for prev, m in zip(run, run[1:]):
                r = (m[1 - axis] - prev[1 - axis]) / unit
                if abs(r - round(r)) <= 0.2 and 1 <= round(r) <= 3:
                    cur.append(m)
                else:
                    best, cur = max(best, cur, key=len), [m]
            run = max(best, cur, key=len)
            if len(run) < 3:
                continue
            ws = [m[2] - m[0] for m in run]
            if max(ws) > 1.6 * min(ws):
                continue                                                # marks of other widths: pieces of unread words, no icons
            used.update(id(m) for m in run)
            # the places of the run that hold another mark: the selected icon on its own ground, an icon at either end
            unit = float(np.median(np.diff([m[1 - axis] for m in run]))) if len(run) > 1 else unit
            c = float(np.median([(m[axis] + m[axis + 2]) / 2 for m in run]))
            extra = []
            for m in all_marks:
                if id(m) in used or abs((m[axis] + m[axis + 2]) / 2 - c) > 0.5 * size or max(m[2] - m[0], m[3] - m[1]) > 5 * size:
                    continue
                k = ((m[1 - axis] + m[3 - axis]) / 2 - (run[0][1 - axis] + run[0][3 - axis]) / 2) / unit
                if abs(k - round(k)) < 0.3 and -2 <= round(k) <= len(run) + 2 and not any(abs((q[1 - axis] + q[3 - axis]) / 2 - (m[1 - axis] + m[3 - axis]) / 2) < 0.5 * unit for q in run + extra):
                    extra.append(m)
            used.update(id(m) for m in extra)
            for m in run + extra:
                big = max(m[2] - m[0], m[3] - m[1]) > 1.6 * size
                box = [float(v) for v in m] if big else [m[0] - 4, m[1] - 4, m[2] + 4, m[3] + 4]
                if any(common(q["box"], m) > 0.8 * area(m) and q["kind"] not in BARS | {"side-nav", "bottom-nav"} for q in parts + out):
                    continue                                   # it lies in a part already that is no bar
                if not any(_cross(box, q["box"]) for q in parts + out) and not held(box, lines)[1]:
                    out.append(_part("button-row", box, "icon"))
    return out


def _look(arr, box, lines):
    """(ground, ink) of a box: its most common colour, and the median colour of the pixels far from it in its lines of words."""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    c = arr[max(0, y0):max(y0 + 1, y1), max(0, x0):max(x0 + 1, x1)].reshape(-1, 3)
    if not len(c):
        return np.zeros(3), np.zeros(3)
    q, n = np.unique(c // 4, axis=0, return_counts=True)
    ground = q[n.argmax()] * 4 + 2
    ink = []
    for l in lines:
        a = arr[int(l[1]):int(l[3]) + 1, int(l[0]):int(l[2]) + 1].reshape(-1, 3)
        ink.append(a[np.abs(a - ground).sum(1) > 90])
    ink = np.concatenate(ink) if ink else np.zeros((0, 3))
    return ground.astype(float), (np.median(ink, 0) if len(ink) > 8 else ground.astype(float))


def _far(a, b, d=45):
    return float(np.abs(np.asarray(a) - np.asarray(b)).sum()) > d


def split_entries(parts, lines, arr):
    """An entry of a conversation whose last lines look different (another ground, or a dimmer or other colour of text, as
    the line of a tool under a message) is two items: the lines of the other look get a part of their own (kind event).
    A finder's post or message is cut only where the ground changes (a filled message with plain lines under it)."""
    entries = sorted([p for p in parts if p["kind"] == "message" and p.get("by") == "words"], key=lambda p: p["box"][1])
    for a, b in zip(entries, entries[1:]):                              # two entries that overlap: the upper one ends where the lower begins
        if a["box"][1] < b["box"][1] < a["box"][3]:
            a["box"] = [a["box"][0], a["box"][1], a["box"][2], b["box"][1] - 1.0]
    out = []
    for p in parts:
        mine = p["kind"] == "message" and p.get("by") == "words"
        if not (mine or (p["kind"] in ("post", "message", "event") and not p.get("role"))):
            out.append(p)
            continue
        rows = sorted(_text_rows([l for l in lines if _in(p["box"], l, 0.8)]), key=lambda r: r[0][1])
        tall = _tall(lines)

        def text(r):                                                    # the label at the left of a line ("bot", "you") is left out
            r = sorted(r[1])
            return r[1:] if len(r) > 1 and r[0][2] - r[0][0] < 4 * tall and r[1][0] - r[0][2] > tall else r
        looks = [_look(arr, [p["box"][0], r[0][1], p["box"][2], r[0][3]], text(r)) for r in rows]
        if mine:
            k = next((i for i in range(1, len(rows)) if all(_far(g, looks[0][0], 30) or _far(i_, looks[0][1], 90) for g, i_ in looks[i:])), None)
        else:                                                           # a finder's entry: only another ground cuts it
            k = next((i for i in range(1, len(rows)) if all(_far(g, looks[0][0], 30) for g, _ in looks[i:])
                      and not any(_far(g, looks[0][0], 30) for g, _ in looks[:i])), None)
        if k is None:
            out.append(p)
            continue
        cut = (rows[k - 1][0][3] + rows[k][0][1]) / 2
        out.append(dict(p, box=[p["box"][0], p["box"][1], p["box"][2], cut]))
        out.append(dict(p, kind="event", box=[p["box"][0], cut, p["box"][2], p["box"][3]], role="line"))
    return out


ENTRIES = {"post", "message", "event"}


def feed_edges(parts, lines, width, height):
    """The entries of one feed have one left and one right edge, with the label column ("sys", "ops") inside: entries that a
    finder boxed one under the other in one lane, with words standing just left of them, all take the lane's edges."""
    tall = _tall(lines)
    cand = [p for p in parts if p["kind"] in ENTRIES | {"toolbar", "text-block", "list-item"} and not p.get("role")
            and area(p["box"]) < 0.25 * width * height]
    for s in _stacks(cand, width, tall):
        items = [cand[i] for i in s]
        if sum(p["kind"] in ENTRIES for p in items) < 0.5 * len(items):
            continue
        x0, x1 = min(p["box"][0] for p in items), max(p["box"][2] for p in items)
        labels = [l for l in lines if x0 - 6 * tall <= l[2] <= x0 + 2 and l[2] - l[0] < 5 * tall
                  and any(p["box"][1] - 0.5 * tall <= (l[1] + l[3]) / 2 <= p["box"][3] for p in items)]
        nx0 = min([l[0] - 4 for l in labels] + [x0])
        new = [[nx0, p["box"][1], x1, p["box"][3]] for p in items]
        others = [q for q in parts if not any(q is p for p in items)]
        if any(_cross(b, q["box"]) or held(b, lines)[1] for b in new for q in others):
            continue
        for p, b in zip(items, new):
            p["box"] = [float(v) for v in b]
    return parts


TOP_BARS = {"top-bar", "toolbar", "page-header", "tabs", "filter-bar"}


def bar_reach(parts, lines, width, height):
    """A bar at the top of the screen holds everything in its band: the logo, the links and the buttons at both ends. A part
    of a bar kind there grows over the words and parts at its height that stick out of it, when it then crosses nothing."""
    for p in sorted([p for p in parts if p["kind"] in TOP_BARS and p["box"][1] < 0.15 * height and p["box"][2] - p["box"][0] > 0.4 * width
                     and not p.get("role")], key=lambda p: -(p["box"][2] - p["box"][0])):
        b = p["box"]
        h = b[3] - b[1]
        level = lambda q: min(q[3], b[3]) - max(q[1], b[1]) > 0.6 * min(q[3] - q[1], h) and q[3] - q[1] < 1.3 * h
        out = [q["box"] for q in parts if q is not p and level(q["box"]) and not _in(b, q["box"], 0.95)] + [l for l in lines if level(l) and not _in(b, l, 0.95)]
        if not out:
            continue
        u = [min([b[0]] + [q[0] - 2 for q in out]), b[1], max([b[2]] + [q[2] + 2 for q in out]), b[3]]
        u = [max(0.0, u[0]), u[1], min(float(width), u[2]), u[3]]
        u[1] = min([u[1]] + [q[1] - 2 for q in out]); u[3] = max([u[3]] + [q[3] + 2 for q in out])
        if not any(q is not p and _cross(u, q["box"]) for q in parts) and not held(u, lines)[1]:
            p["box"] = [float(v) for v in u]
    return parts


def item_row(parts, lines, marks, width, height):
    """A row of seven items or more side by side at one height and a steady distance, across more than half the screen and in
    no bar (the logos of the customers): one part over the row, and one part for each item. The finders' boxes that cut the
    row into pieces go."""
    tall = _tall(lines)
    items = [list(map(float, l)) for l in lines] + [list(map(float, m)) for m in marks if not any(_in(l, m, 0.5) for l in lines)]
    out = list(parts)
    for a in sorted(items, key=lambda q: q[0]):
        c = (a[1] + a[3]) / 2
        row = []
        for q in sorted([q for q in items if abs((q[1] + q[3]) / 2 - c) < 0.6 * tall], key=lambda q: q[0]):
            if row and q[0] < row[-1][2]:                               # two lines of one item (a name on two lines)
                row[-1] = [row[-1][0], min(row[-1][1], q[1]), max(row[-1][2], q[2]), max(row[-1][3], q[3])]
            else:
                row.append(list(q))
        if len(row) < 7 or row[-1][2] - row[0][0] < 0.5 * width:
            continue
        gaps = np.diff([(q[0] + q[2]) / 2 for q in row])
        if gaps.min() < 1.5 * tall or gaps.std() > 0.5 * gaps.mean():
            continue
        box = [row[0][0] - 6, min(q[1] for q in row) - 6, row[-1][2] + 6, max(q[3] for q in row) + 6]
        if any(q.get("role") in ("strip", "tab", "row", "header", "table", "line", "cell", "bar") and common(q["box"], box) > 0 for q in out):
            continue
        if any(q["kind"] in TABLES and _in(q["box"], box, 0.8) for q in out):
            continue                                                    # the header of a table
        if any(q["kind"] in BARS and _in(q["box"], box, 0.8) for q in out):
            continue                                                    # links in a bar
        keep = []
        for q in out:
            inside = common(q["box"], box)
            if inside > 0.3 * area(q["box"]) and not _in(q["box"], box, 0.95) and (q["kind"] in ROWS | BARS | TEXT_LIKE | {"logo-row", "site-footer"} or q["p"] < 0.5):
                continue                                                # a piece of the row
            keep.append(q)
        made = [_part("logo-row", box, "items")] + [_part("text-block", [q[0] - 3, q[1] - 3, q[2] + 3, q[3] + 3], "item") for q in row]
        if any(_cross(m["box"], q["box"]) for m in made for q in keep):
            continue
        return keep + made
    return out


def buttons(parts, lines, picture):
    """A pixel outline or fill that holds one line of words close around it is a button: it gets a part when none has it."""
    from .pixels import seg
    tall = _tall(lines)
    out = []
    for o in seg.outlines(picture):
        o = [float(v) for v in o]
        inner = [l for l in lines if _in(o, l, 0.9)]
        if len(inner) != 1:
            continue
        l = inner[0]
        if not (l[0] - o[0] < 3 * tall and o[2] - l[2] < 3 * tall and l[1] - o[1] < 1.5 * tall and o[3] - l[3] < 1.5 * tall and o[3] - o[1] < 3.5 * tall):
            continue
        if min(l[0] - o[0], o[2] - l[2]) < 0.3 * tall or min(l[1] - o[1], o[3] - l[3]) < 0.15 * tall:
            continue                                                    # the outline of the word's own ink: no button around it
        if any(overlap(o, q["box"]) > 0.6 for q in parts + out) or any(_cross(o, q["box"]) for q in parts + out):
            continue
        out.append(_part("button-row", o, "button"))
    # chips: three or more outlined boxes of one height side by side, with ink inside (their words may be unread)
    gray = np.asarray(picture.convert("L"), dtype=np.int16)
    small = [[float(v) for v in o] for o in seg.outlines(picture) if 0.9 * tall < o[3] - o[1] < 2.5 * tall and 1.5 * tall < o[2] - o[0] < 15 * tall]
    small = [o for o in small if not any(q is not o and _in(o, q, 0.9) and area(q) < 0.9 * area(o) for q in small)]   # a box around chips is none
    for a in small:
        run = sorted([o for o in small if abs(o[1] - a[1]) <= 2 and abs(o[3] - a[3]) <= 2], key=lambda o: o[0])
        run = [o for i, o in enumerate(run) if i == 0 or o[0] >= run[i - 1][2] - 1]
        near = [o for o in run if abs(o[0] - a[0]) < 60 * tall]
        part_of = []                                                    # the stretch around a with chips close together
        for o in near:
            if part_of and o[0] - part_of[-1][2] > 2 * tall:
                if any(q is a for q in part_of):
                    break
                part_of = []
            part_of.append(o)
        run = part_of
        if len(run) < 3:
            continue
        for o in run:
            if _ink(gray, o) and not any(overlap(o, q["box"]) > 0.6 for q in parts + out) and not any(_cross(o, q["box"]) for q in parts + out) \
                    and not held(o, lines)[1]:
                out.append(_part("button-row", o, "button"))
    arr = np.asarray(picture.convert("RGB"), dtype=np.int16)
    H, W = arr.shape[:2]
    for l in lines:                                                     # a fill around one line that ends close to it: a filled button
        if any(_in(q["box"], l, 0.9) and q.get("role") == "button" for q in out):
            continue
        x0, y0, x1, y1 = int(l[0]), int(l[1]), int(l[2]), int(l[3])
        cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
        if x0 < 6 or y0 < 6 or x1 > W - 6 or y1 > H - 6:
            continue
        fill = arr[y0 - 3, x0:x1]
        if fill.std(axis=0).mean() > 10:
            continue
        c0 = np.median(fill, axis=0)

        def reach(ys, xs):
            for k, (y, x) in enumerate(zip(ys, xs)):
                if not (0 <= y < H and 0 <= x < W) or np.abs(arr[y, x] - c0).sum() > 60:
                    return k
            return None
        lim = int(3 * tall)
        up = reach(range(y0 - 3, y0 - 3 - lim, -1), [cx] * lim)
        down = reach(range(y1 + 3, y1 + 3 + lim), [cx] * lim)
        left = reach([cy] * lim, range(x0 - 3, x0 - 3 - lim, -1))
        right = reach([cy] * lim, range(x1 + 3, x1 + 3 + lim))
        if None in (up, down, left, right) or min(up, down) < 1:
            continue
        o = [float(x0 - 3 - left), float(y0 - 3 - up), float(x1 + 3 + right), float(y1 + 3 + down)]
        # the fill ends on all four sides against another colour: a ground around a word that runs into a line or a rule
        # on one side only is no button
        ring = [arr[min(H - 1, int(o[3]) + 3), cx], arr[max(0, int(o[1]) - 3), cx], arr[cy, max(0, int(o[0]) - 3)], arr[cy, min(W - 1, int(o[2]) + 3)]]
        if any(np.abs(r - c0).sum() < 60 for r in ring) or o[3] - o[1] > 3.5 * tall or min(left, right) < 0.3 * tall:
            continue
        if any(overlap(o, q["box"]) > 0.6 for q in parts + out) or any(_cross(o, q["box"]) for q in parts + out) or held(o, lines)[1]:
            continue
        out.append(_part("button-row", o, "button"))
    return out


import re

HEADER = re.compile(r"^[^A-Za-z0-9]*[A-Z][A-Z0-9 &/+-]{2,}(\s+\d+)?$")   # "ASLEEP 2", "▼ CRITICAL 15": a word in capitals, its count
                                                                          # (the reader may miss a dim count: "CRITICAL")
BULLET = ("•", "●", "◦", "○")


def list_items(parts, words, marks, width, height):
    """The items of a side list told by their words, not by their marks: a header is a word in capitals and a count on its
    line ("ASLEEP 2"); an item starts with a dot (a bullet in its words, or a small mark at the list's left) and runs to the
    next item or header, however many lines it has. The finders' row boxes inside the list give way."""
    if not words:
        return parts
    lines = [list(map(float, w["box"])) for w in words]
    tall = _tall(lines)
    out = list(parts)
    for h in sorted([p for p in parts if p["kind"] in TABLES | {"panel", "side-nav"} and not p.get("role")], key=lambda p: -area(p["box"])):
        if not any(h is q for q in out):
            continue
        b = h["box"]
        mine = [w for w in words if _in(b, w["box"], 0.9)]
        dots = [m for m in marks if _in(b, m, 0.9) and max(m[2] - m[0], m[3] - m[1]) < 1.2 * tall and m[0] - b[0] < 2.5 * tall]
        if len(mine) < 8 or len(dots) < 3:
            continue
        xdot = float(np.median([m[0] for m in dots]))
        rows = sorted(_text_rows([list(map(float, w["box"])) for w in mine]), key=lambda r: r[0][1])
        text = {tuple(w["box"]): w["t"] for w in mine}
        marks_rows = []
        for box, pieces in rows:
            first = min(pieces, key=lambda l: l[0])
            t = text.get(tuple(first), "").strip()
            dot = any(abs(m[0] - xdot) <= 4 and min(m[3], box[3]) - max(m[1], box[1]) > 0.3 * (m[3] - m[1]) for m in dots)
            if any(q["kind"] in BARS and _in(q["box"], box, 0.6) for q in parts):
                continue                                                # a bar at the head of the list (filters, a title): no item
            if t.startswith(BULLET) or dot or (first[0] <= xdot + 8 and not HEADER.match(t)):     # a dot makes an item, whatever its words
                marks_rows.append(("item", box, pieces))
            elif HEADER.match(t) and first[0] < b[0] + 0.25 * (b[2] - b[0]) \
                    and not any(q["kind"] in BARS | {"button-row"} and _in(q["box"], first, 0.8) for q in parts):   # a chip or a button in capitals is none
                marks_rows.append(("header", box, pieces))
            else:
                marks_rows.append(("line", box, pieces))
        while marks_rows and marks_rows[0][0] == "line":
            marks_rows = marks_rows[1:]
        # an item runs over the lines under it; an item twice as tall as the usual one holds two items (a dot the reader missed)
        starts = [i for i, r in enumerate(marks_rows) if r[0] != "line"]
        spans = [(i, (starts[n + 1] if n + 1 < len(starts) else len(marks_rows))) for n, i in enumerate(starts)]
        lens = sorted(e - i for i, e in spans if marks_rows[i][0] == "item")
        usual = lens[len(lens) // 2] if lens else 2
        split = []
        for i, e in spans:
            if marks_rows[i][0] == "item" and usual >= 2 and e - i >= 2 * usual:
                split += list(range(i, e, usual))
            else:
                split.append(i)
        marks_rows = [(("item" if j in split and marks_rows[j][0] == "line" else marks_rows[j][0]), marks_rows[j][1]) for j in range(len(marks_rows))]
        marks_rows = [r for j, r in enumerate(marks_rows) if j in split]
        if sum(k == "item" for k, _ in marks_rows) < 5:
            continue
        made = []
        for i, (k, box) in enumerate(marks_rows):
            y0 = box[1] - 0.4 * tall
            nxt = marks_rows[i + 1][1][1] - 0.4 * tall if i + 1 < len(marks_rows) else max(l[3] for l in lines if _in(b, l, 0.9)) + 0.4 * tall
            if k == "header":
                nxt = min(nxt, box[3] + 0.4 * tall)
            if nxt - y0 > 6 * tall:
                nxt = max([l[3] for l in lines if _in(b, l, 0.9) and y0 <= l[1] < y0 + 6 * tall] + [box[3]]) + 0.4 * tall
            made.append(_part("section-header" if k == "header" else "list-item", [b[0] + 2, y0, b[2] - 2, nxt], "header" if k == "header" else "entry"))
        for a, c in zip(made, made[1:]):                                # no two items overlap
            if a["box"][3] > c["box"][1]:
                a["box"][3] = c["box"][1]
        if any(0.25 < common(m["box"], l) / max(area(l), 1e-9) < 0.75 for m in made for l in lines):
            continue                                                    # an item would cut a line in two
        keep, ok = [], True
        for q in out:
            if q is h or not any(_cross(q["box"], m["box"]) or overlap(q["box"], m["box"]) > 0.6 for m in made):
                keep.append(q)
            elif q.get("role") not in ("entry", "header") and (q["kind"] in ROWS | TEXT_LIKE | {"choice", "progress", "user", "section-header", "table", "list"} or q["p"] < 0.5):
                continue                                                # a finder's piece of an item
            else:
                ok = False
                break
        if ok:
            out = keep + made
    return out


def mark_lines(marks, lines):
    """Lines of words that the reader missed (dim text): two or more marks of letter size on one baseline with gaps like
    letters and words are one line, and so are a read word and the unread letters beside it on its baseline.
    Returns (the lines found, the marks that are left)."""
    tall = _tall(lines)
    free = sorted([m for m in marks if not any(_in(l, m, 0.5) for l in lines) and 0.5 * tall <= m[3] - m[1] <= 1.6 * tall], key=lambda m: m[0])
    found, used = [], set()
    for l in lines:                                                     # a read word with unread letters beside it on its baseline
        grown = list(l)
        for m in free:
            if id(m) not in used and abs(m[3] - l[3]) <= 0.35 * tall and (0 <= l[0] - m[2] < 1.4 * tall or 0 <= m[0] - l[2] < 1.4 * tall):
                used.add(id(m))
                grown = [min(grown[0], m[0]), min(grown[1], m[1]), max(grown[2], m[2]), max(grown[3], m[3])]
        if grown != list(l):
            found.append(grown)
    for a in free:
        if id(a) in used:
            continue
        run = [a]
        for m in free:
            if id(m) in used or m is a or m[0] < run[-1][0]:
                continue
            if abs(m[3] - run[-1][3]) <= 0.3 * tall and 0 <= m[0] - run[-1][2] < 2.2 * tall:          # a space or a " · " between words
                run.append(m)
        if len(run) >= 2:
            used.update(id(m) for m in run)
            found.append([min(m[0] for m in run), min(m[1] for m in run), max(m[2] for m in run), max(m[3] for m in run)])
    return found, [m for m in marks if id(m) not in used]


def bar_links(parts, lines, width, height):
    """Links side by side in a bar at the top of the screen (Products, Pricing, Blog): each gets a part, when three or more
    stand on one line in the bar and none has a part of its own."""
    out = []
    for p in [p for p in parts if p["kind"] in TOP_BARS and p["box"][1] < 0.15 * height
              and not any(q.get("role") in ("tab", "strip") and common(q["box"], p["box"]) > 0 for q in parts)]:
        inner = [l for l in lines if _in(p["box"], l, 0.9) and not any(q is not p and _in(q["box"], l, 0.9) and area(q["box"]) < 3 * area(l) for q in parts + out)]
        for box, row in _text_rows(inner):
            if len(row) < 3:
                continue
            made = [_part("button-row", [l[0] - 4, l[1] - 4, l[2] + 4, l[3] + 4], "link") for l in sorted(row)]
            if not any(_cross(m["box"], q["box"]) for m in made for q in parts + out) and not any(_cross(a["box"], b["box"]) for a in made for b in made if a is not b):
                out += made
    return out


def read(picture, parts, lines, width, height, cells=False, words=None):
    """The parts with tables, rows, cells and tabs from the structure, and a part for every line and icon left over.
    words: the word reader's lines with their text ([{"t", "box"}]); they tell the header of a side list from its items.
    cells: a part for each cell of a table. Off by default: the naming step (names.name_frames) asks one call for each box,
    and a table of 25 rows gives some 150 cells."""
    lines = [list(map(float, l)) for l in lines if l[2] - l[0] > 3 and l[3] - l[1] > 3]
    if not lines:
        return parts
    gray = np.asarray(picture.convert("L"), dtype=np.int16)
    # a picture that shows another screen is one media part: nothing inside it is a part, the page around it is read.
    # A part over its edge (a tag, a button of the page) stays; its lines and marks are left to it.
    shown = screens(picture, lines, parts)
    if shown:
        boxes = [x["box"] for x in shown]
        parts = [p for p in parts if not any(common(p["box"], b) >= 0.86 * area(p["box"]) for b in boxes)]
        parts = parts + [_part("media", x["box"], "screen", reason=x["reason"]) for x in shown]
        lines = [l for l in lines if not any(_in(b, l, 0.5) for b in boxes)]
        if words:
            words = [w for w in words if not any(_in(b, w["box"], 0.5) for b in boxes)]
    # a large film or photo (a tenth of the screen or more: a page over a film) is one part; inside it only what lies on it.
    # Smaller photos stay with the finders, which box them well; on 199 hand-read screens a stricter filter lost parts.
    films = [f for f in media(picture, lines) if area(f) >= 0.1 * width * height]
    if films:
        tone = photo_tone(picture)
        # the finders' parts stay here: keep_outside filters them (on 199 hand-read screens, dropping the
        # wordless parts inside a photo cost 0.5 of 100 named parts); only the film's own box is added, and the pieces of
        # pixels (icons) inside it are left out below
        for p in parts:                                                 # a finder's box on the film: the pixels say it is a film
            if p["kind"] in {"canvas", "media"} and any(overlap(p["box"], f) > 0.8 and area(f) > 0.5 * width * height for f in films):
                p["kind"], p["role"] = "media", "media"
        for f in [f for f in films if not any(overlap(p["box"], f) > 0.8 for p in parts)]:   # else a finder's box has it already
            for p in parts:                                             # what lies on its edge belongs to it, when the edge moves little
                if _cross(f, p["box"]) and any(_in(p["box"], l, 0.8) for l in lines):
                    u = [min(f[0], p["box"][0]), min(f[1], p["box"][1]), max(f[2], p["box"][2]), max(f[3], p["box"][3])]
                    if (u[3] - u[1]) < 1.1 * (f[3] - f[1]) and (u[2] - u[0]) < 1.1 * (f[2] - f[0]):
                        f[:] = u
            hit = [p for p in parts if _cross(f, p["box"])]
            if all(tone(p["box"]) >= 0.5 for p in hit):
                parts = [p for p in parts if not any(p is q for q in hit)] + [_part("media", f, "media")]
    parts = split_entries(parts, lines, np.asarray(picture.convert("RGB"), dtype=np.int16))
    groups = structure(gray, picture, lines, parts, width, height, cells)
    groups = [g for g in groups if not any(held(m["box"], lines)[1] for m in g if m["role"] != "cell")]
    out = widths(merge(parts, groups) if groups else list(parts), lines)
    out = fact_lines(out, lines)
    out = feed_edges(out, lines, width, height)
    out = bar_reach(out, lines, width, height)
    out += bar_links(out, lines, width, height)
    out = foot_bar(out, lines, width, height, picture)
    marks = keep_outside(films, icons(picture, lines), lines) if films else icons(picture, lines)
    if shown:
        marks = [m for m in marks if not any(_in(x["box"], m, 0.5) for x in shown)]
    out = list_items(out, words, marks, width, height)
    out = item_row(out, lines, marks, width, height)
    out += buttons(out, lines, picture)
    # specks of a picture or of a ground around the page (pixel art) are no letters and no icons: a mark counts in a part
    # smaller than half the screen, or beside a word
    marks = real_marks(marks, out, lines, width, height)
    out += icon_runs(out, marks, lines)
    unread, rest = mark_lines(marks, lines)
    out = out + leftovers(out, [l for l in lines if not any(_in(u, l, 0.95) for u in unread)] + unread, rest, width, height)
    # an unsure finder's box that crosses a part read from the words (a feed, its entries) goes: nothing later can settle it
    made = [q for q in out if q.get("by") == "words"]
    return [q for q in out if q.get("by") == "words" or q["p"] >= 0.3 or not any(_cross(q["box"], m["box"]) for m in made)]


TILE_SIDE = 1600          # a picture with a longer side than this, or with more lines of words, is also read in tiles
TILE_LINES = 120
TILES_ON = os.environ.get("STUDIO_TILES", "1") != "0"


def tiles(width, height, overlap=0.12):
    """4 to 6 windows that cover the picture with some overlap: [x0, y0, x1, y1]."""
    cols, rows_ = (3, 2) if width > 1.6 * height else (2, 3) if height > 1.6 * width else (2, 2)
    w, h = width / (cols - (cols - 1) * overlap), height / (rows_ - (rows_ - 1) * overlap)
    out = []
    for r in range(rows_):
        for c in range(cols):
            x0, y0 = c * w * (1 - overlap), r * h * (1 - overlap)
            out.append([int(x0), int(y0), int(min(width, x0 + w)), int(min(height, y0 + h))])
    return out


def find_tiled(image, find, lines=0):
    """The finders on the whole picture and, when it is large or dense, on tiles at their own size: all their boxes in one list
    (tree.clean makes one part of a part found twice). A box that touches the inner edge of its tile is cut there and goes."""
    found = find(image)
    width, height = image.size
    if not TILES_ON or (max(width, height) <= TILE_SIDE and lines <= TILE_LINES):
        return found
    for t in tiles(width, height):
        for f in find(image.crop(t)):
            b = [f["box"][0] + t[0], f["box"][1] + t[1], f["box"][2] + t[0], f["box"][3] + t[1]]
            edge = (t[0] > 0 and b[0] <= t[0] + 3) or (t[1] > 0 and b[1] <= t[1] + 3) or \
                   (t[2] < width and b[2] >= t[2] - 3) or (t[3] < height and b[3] >= t[3] - 3)
            if not edge:
                found.append(dict(f, box=[float(v) for v in b], tile=True))
    return found


# ---- groups and the kinds of their items (CONTRACT.md "E. Groups and their kinds of items") -------------------------------

ITEMS = ROWS | TEXT_LIKE | {"choice", "user", "stat", "progress"}
FEEDS = {"conversation", "feed"}


def _box(p):
    return p["box"] if "box" in p else p["b"]


def _kind(p):
    return p["kind"] if "kind" in p else p["k"]


def _id(p, i):
    return p.get("id", i)


def _outlines(picture):
    from .pixels import seg
    return seg.outlines(picture)


def _features(arr, item, lines, marks, boxes, ground, tall):
    """How an item is built, never what it says: its ground, the colour of its text, an icon at its start, a label column,
    columns of text, a box inside it, a header."""
    b = item["box"]
    mine = [l for l in lines if _in(b, l, 0.8)]
    rows = sorted(_text_rows(mine), key=lambda r: r[0][1])
    first = sorted(rows[0][1]) if rows else []
    label = len(first) > 1 and first[0][2] - first[0][0] < 4 * tall and first[1][0] - first[0][2] > tall and first[0][0] - b[0] < 3 * tall
    text = [l for l in mine if not (label and l is first[0])]
    g, ink = _look(arr, b, text)
    start = min([l[0] for l in text], default=b[2])
    icon = any(m[0] >= b[0] - 2 and m[2] <= start + 2 and m[1] >= b[1] - 2 and m[3] <= b[3] + 2 and m[0] - b[0] < 4 * tall for m in marks)
    cols = 1 + sum(1 for a, c in zip(first, first[1:]) if c[0] - a[2] > 1.5 * tall) - (1 if label else 0)
    w, h = b[2] - b[0], b[3] - b[1]
    inner = any(_in(b, o, 0.98) and 1.1 * tall < o[3] - o[1] < min(3.5 * tall, 0.9 * h) and 2 * tall < o[2] - o[0] < 0.6 * w
                and o[0] > b[0] + 0.5 * w for o in boxes)                     # a button in the right half (a chip in the text is none)
    lum = float(np.mean(ink))
    return {"header": item.get("role") == "header", "ground": g, "ink": ink, "lum": lum, "icon": icon, "label": label,
            "cols": min(cols, 3), "inner": inner, "own_ground": _far(g, ground, 8), "lines": len(rows)}


def _flat(arr, box):
    """The share of the box at its most common colour: a flat ground is high, a photo low."""
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    c = arr[max(0, y0):max(y0 + 1, y1), max(0, x0):max(x0 + 1, x1)].reshape(-1, 3)
    if not len(c):
        return 0.0
    _, n = np.unique(c // 4, axis=0, return_counts=True)
    return float(n.max() / len(c))


def _sort_kinds(feats, feed=True, across=False, flat=True):
    """Kinds of items from their features: one kind for one build (a header, its own ground, the colour of its text, a label
    column, a box inside). Grounds and text colours join when they are near. An icon at the start and the count of text
    columns only say how a kind differs: on the test screens every item starts with some mark, and the word reader splits
    columns unevenly. feed: in a conversation the colour of the text and a label make kinds (the person, the agent, a tool);
    in a list, a bar or a row of logos only the build does: the count of lines, a fill, a button, a header."""
    kinds = []
    for i, f in enumerate(feats):
        for k in kinds:
            r = feats[k[0]]
            text = not _far(f["ink"], r["ink"], 90) and f["label"] == r["label"] if feed else \
                True if across else (f["lines"] >= 3) == (r["lines"] >= 3)      # an item with a note under it; one line or two is one build
            ground = not flat or (f["own_ground"] == r["own_ground"] and not _far(f["ground"], r["ground"], 8))
            if f["header"] == r["header"] and ground and text and f["inner"] == r["inner"] and f.get("framed") == r.get("framed"):
                k.append(i)
                break
        else:
            kinds.append([i])
    return kinds


def _differs(f, base):
    says = []
    if f["header"]:
        says.append("a header")
    if f.get("framed") and not base.get("framed"):
        says.append("in a frame")
    if f["own_ground"] and (not base["own_ground"] or _far(f["ground"], base["ground"], 8)):
        says.append("own ground")
    if _far(f["ink"], base["ink"], 90):
        says.append("dimmer text" if f["lum"] < base["lum"] - 25 else "brighter text" if f["lum"] > base["lum"] + 25 else "other text colour")
    if f["icon"] != base["icon"]:
        says.append("starts with an icon" if f["icon"] else "no icon at the start")
    if f["label"] != base["label"]:
        says.append("a label column" if f["label"] else "no label column")
    if f["inner"] != base["inner"]:
        says.append("a box inside" if f["inner"] else "no box inside")
    if f["cols"] != base["cols"]:
        says.append("%d columns of text" % f["cols"])
    return " | ".join(says) or "the usual one"


def _stacks(cands, width, tall):
    """Items stacked down one lane: left edges near, each close under the one before. [[index, ...]]"""
    out = []
    for i in sorted(range(len(cands)), key=lambda i: (cands[i]["box"][1], cands[i]["box"][0])):
        b = cands[i]["box"]
        for s in out:
            last = cands[s[-1]]["box"]
            lane = [min(cands[j]["box"][0] for j in s), max(cands[j]["box"][2] for j in s)]
            if abs(b[0] - lane[0]) < max(12, 0.025 * width) and min(b[2], lane[1]) - max(b[0], lane[0]) > 0.5 * min(b[2] - b[0], lane[1] - lane[0]) \
                    and -0.3 * (b[3] - b[1]) <= b[1] - last[3] < 4 * tall:
                s.append(i)
                break
        else:
            out.append([i])
    return [s for s in out if len(s) >= 3]


def groups(parts, lines, icons, picture):
    """The groups of repeated items of a screen, each with its items in order and the kinds of its items:
    [{"id", "box", "items": [ids], "axis": "down|across|grid", "pitch", "columns", "kinds": [{"id", "items", "example", "differs"}]}].
    Parts in the shape of tree/rows ("kind", "box") or of framing ("k", "b", "id"); an item id is the part's "id", else its index.
    Groups: a table (its header and rows), a strip (its tabs), a block of status lines, a conversation (its entries), and
    items that a finder boxed one under the other in one lane (a feed, a side list). One group for one feed: a group in a group
    only for a strip in a bar."""
    width, height = picture.size
    arr = np.asarray(picture.convert("RGB"), dtype=np.int16)
    lines = [list(map(float, l)) for l in lines]
    tall = _tall(lines)
    P = [dict(p, box=[float(v) for v in _box(p)], kind=_kind(p), _id=_id(p, i)) for i, p in enumerate(parts)]
    found, used = [], set()

    def add(holder, items, axis, columns=None):
        items = sorted([i for i in items if i not in used], key=lambda i: (P[i]["box"][1], P[i]["box"][0]) if axis == "down" else (P[i]["box"][0], P[i]["box"][1]))
        if len(items) < 2:
            return
        used.update(items)
        box = holder or [min(P[i]["box"][0] for i in items), min(P[i]["box"][1] for i in items), max(P[i]["box"][2] for i in items), max(P[i]["box"][3] for i in items)]
        starts = [P[i]["box"][1] if axis == "down" else P[i]["box"][0] for i in items]
        found.append({"box": [float(v) for v in box], "items": items, "axis": axis, "feed": False, "pitch": float(np.median(np.diff(starts))) if len(starts) > 1 else 0.0, "columns": columns})

    # structure first: tables, strips, blocks of lines, conversations
    for i, p in enumerate(P):
        if p.get("role") == "table" or (p["kind"] in TABLES and any(q.get("role") == "row" and _fits(q, p) for q in P)):
            rows_ = [j for j, q in enumerate(P) if q.get("role") in ("row", "header") and _fits(q, p)]
            cells = sorted({(round(q["box"][0]), round(q["box"][2])) for q in P if q.get("role") == "cell" and _fits(q, p)})
            add(p["box"], rows_, "down", [list(c) for c in cells] or None)
    for i, p in enumerate(P):
        if p.get("role") == "strip" or (p["kind"] in BARS and any(q.get("role") == "tab" and _fits(q, p) for q in P)):
            add(p["box"], [j for j, q in enumerate(P) if q.get("role") == "tab" and _fits(q, p)], "across")
    for i, p in enumerate(P):
        if p.get("role") == "items":                                    # a row of items side by side (logos)
            add(p["box"], [j for j, q in enumerate(P) if q.get("role") == "item" and _fits(q, p)], "across")
    for i, p in enumerate(P):
        if p["kind"] in FEEDS:
            inner = [j for j, q in enumerate(P) if j != i and _fits(q, p) and q["kind"] not in CONTAINERS and q.get("role") not in ("cell", "tab", "icon", "button")]
            top = [j for j in inner if not any(k != j and k in inner and _fits(P[j], P[k]) and area(P[k]["box"]) > area(P[j]["box"]) for k in inner)]
            add(p["box"], top, "down")
            if found and found[-1]["items"] and set(found[-1]["items"]) <= set(top):
                g = found[-1]
                g["feed"] = True
                while True:                                             # what follows the feed in its lane belongs to it (the task list)
                    b = g["box"]
                    nxt = [j for j, q in enumerate(P) if j not in used and q["kind"] in ITEMS | {"section-header", "list", "section"}
                           and 0 <= q["box"][1] - b[3] < 3 * tall and abs(q["box"][0] - b[0]) < 0.05 * width
                           and min(q["box"][2], b[2]) - max(q["box"][0], b[0]) > 0.5 * (q["box"][2] - q["box"][0])]
                    if not nxt:
                        break
                    j = min(nxt, key=lambda j: P[j]["box"][1])
                    used.add(j)
                    g["items"].append(j)
                    g["box"] = [min(b[0], P[j]["box"][0]), b[1], max(b[2], P[j]["box"][2]), P[j]["box"][3]]
    # icons in a column or a row (a side menu): one group, the selected icon is one of its items
    icon = [i for i, p in enumerate(P) if p.get("role") == "icon" and i not in used]
    for axis in (0, 1):
        for i in icon:
            if i in used:
                continue
            c = (P[i]["box"][axis] + P[i]["box"][axis + 2]) / 2
            run = [j for j in icon if j not in used and abs((P[j]["box"][axis] + P[j]["box"][axis + 2]) / 2 - c) < max(0.5 * tall, 0.5 * (P[i]["box"][2 - axis * 0] - P[i]["box"][0]) if axis == 0 else 0.5 * tall) + 0.5 * tall]
            ws = [P[j]["box"][2] - P[j]["box"][0] for j in run]
            mid = float(np.median(ws))
            if len(run) >= 4 and sum(0.6 * mid <= x <= 1.6 * mid for x in ws) >= 0.8 * len(ws):   # icons of one size (the selected one aside)
                add(None, run, "down" if axis == 0 else "across")
    # links side by side in a bar
    links = [i for i, p in enumerate(P) if p.get("role") == "link" and i not in used]
    if len(links) >= 3:
        add(None, links, "across")
    lined = [i for i, p in enumerate(P) if p.get("role") == "line" and i not in used]
    for s in _stacks([P[i] for i in lined], width, tall):
        add(None, [lined[j] for j in s], "down")
    # then the items that the finders boxed one under the other
    cand = [i for i, p in enumerate(P) if i not in used and p["kind"] in ITEMS and p.get("role") not in ("cell", "tab", "icon", "strip", "table", "bar")
            and area(p["box"]) < 0.25 * width * height and not any(_fits(P[j], p) for j in used)
            and not any(j != i and j not in used and P[j]["kind"] in ITEMS and _fits(P[j], p) and area(P[j]["box"]) < 0.9 * area(p["box"]) and P[j]["box"][3] - P[j]["box"][1] > 0.5 * (p["box"][3] - p["box"][1]) for j in range(len(P)))]
    for s in _stacks([P[i] for i in cand], width, tall):
        idx = [cand[j] for j in s]
        holder = min([q["box"] for q in P if q["kind"] in CONTAINERS and all(_fits(P[i], q) for i in idx)], key=area, default=None)
        feed = sum(P[i]["kind"] in ENTRIES for i in idx) >= 0.5 * len(idx)
        add(None if holder is None or area(holder) > 2.5 * area([min(P[i]["box"][0] for i in idx), min(P[i]["box"][1] for i in idx), max(P[i]["box"][2] for i in idx), max(P[i]["box"][3] for i in idx)]) else holder, idx, "down")
        if feed and found and set(found[-1]["items"]) <= set(idx):
            found[-1]["feed"] = True
    # a group that lies inside another, other than a strip, joins it
    found.sort(key=lambda g: -area(g["box"]))
    kept = []
    for g in found:
        outer = next((o for o in kept if common(o["box"], g["box"]) > 0.86 * area(g["box"]) and o["axis"] == g["axis"] == "down"), None)
        if outer is not None:
            if not any(_fits(P[i], P[j]) for i in g["items"] for j in outer["items"]):
                outer["items"] = sorted(outer["items"] + g["items"], key=lambda i: P[i]["box"][1])
            continue                                                    # pieces inside the outer group's items: no group
        kept.append(g)
    # the kinds of the items of each group
    marks = [list(map(float, m)) for m in icons]
    boxes = [b for b in _outlines(picture) if (b[3] - b[1]) < 4 * tall]
    out = []
    for n, g in enumerate(sorted(kept, key=lambda g: (g["box"][1], g["box"][0]))):
        ground, _ = _look(arr, g["box"], [])
        feats = [_features(arr, P[i], lines, marks, boxes, ground, tall) for i in g["items"]]
        sizes = [max(P[i]["box"][2] - P[i]["box"][0], P[i]["box"][3] - P[i]["box"][1]) for i in g["items"]]
        for f, z in zip(feats, sizes):                                  # an icon in a frame (the selected one) is larger than the others
            f["framed"] = all(P[i].get("role") == "icon" for i in g["items"]) and z > 1.6 * float(np.median(sizes))
        kinds = sorted(_sort_kinds(feats, g.get("feed", False), g["axis"] == "across", _flat(arr, g["box"]) > 0.4), key=lambda k: -len(k))
        base = feats[kinds[0][0]]
        kout = []
        for m, k in enumerate(kinds):
            hs = sorted(P[g["items"][i]]["box"][3] - P[g["items"][i]]["box"][1] for i in k)
            mid = hs[len(hs) // 2]
            whole = [i for i in k if P[g["items"][i]]["box"][1] > 2 and P[g["items"][i]]["box"][3] < height - 2 and
                     0.6 * mid <= P[g["items"][i]]["box"][3] - P[g["items"][i]]["box"][1] <= 1.6 * mid] or k
            example = min(whole, key=lambda i: P[g["items"][i]]["box"][1])
            kout.append({"id": "%d.%d" % (n + 1, m + 1), "items": [P[g["items"][i]]["_id"] for i in k],
                         "example": P[g["items"][example]]["_id"], "differs": _differs(feats[k[0]], base) if m else "the usual one"})
        out.append({"id": n + 1, "box": [float(v) for v in g["box"]], "items": [P[i]["_id"] for i in g["items"]], "axis": g["axis"], "pitch": g["pitch"],
                    "columns": g["columns"], "kinds": kout})
    return out


# ---- films, photos and illustrations --------------------------------------------------------------------------------------

TONE_SPREAD = int(os.environ.get("STUDIO_TONE_SPREAD", "1"))
PHOTO_MODE = float(os.environ.get("STUDIO_PHOTO_MODE", "0.4"))


def _tone(picture, size):
    """For each block of size x size px: the share of its pixels at its most common grey. A flat fill or a fill with words
    has one grey for most of its pixels; a film or a photo, even a dark one, has none (noise, light, soft edges)."""
    g = np.asarray(picture.convert("L"), dtype=np.uint8)
    hb, wb = g.shape[0] // size, g.shape[1] // size
    t = g[:hb * size, :wb * size].reshape(hb, size, wb, size).transpose(0, 2, 1, 3).reshape(hb * wb, size * size)
    counts = np.zeros((hb * wb, 256), np.int32)
    np.add.at(counts, (np.repeat(np.arange(hb * wb), size * size), t.ravel()), 1)
    if TONE_SPREAD:                                                       # a compressed picture: a flat fill varies by a level or two
        k = 2 * TONE_SPREAD + 1
        counts = np.stack([np.convolve(c, np.ones(k, np.int32), "same") for c in counts]) if False else \
            sum(np.roll(counts, d, axis=1) for d in range(-TONE_SPREAD, TONE_SPREAD + 1))
    mode = (counts.max(axis=1) / (size * size)).reshape(hb, wb)
    # a gradient fill (a bar, a button, a soft ground) changes in one direction only: each row, or each column, is even
    b = t.reshape(hb * wb, size, size).astype(np.float32)
    even = np.minimum(b.std(axis=2).mean(axis=1), b.std(axis=1).mean(axis=1)).reshape(hb, wb) < 1.2
    return mode, even


def media(picture, lines=()):
    """The areas that are a film, a photo or an illustration, one box each: [[x0, y0, x1, y1]].
    Blocks with no common grey (continuous tone) that hold together over at least 1 of 100 of the screen are the seed; the
    box then grows over the soft gradient at its edge (blocks without a flat fill) and stops at a flat fill. A chart, a map,
    a product screenshot and a logo are flat fills with lines and words: no seed."""
    width, height = picture.size
    size = max(8, int(round(max(width, height) / 125)))
    mode, even = _tone(picture, size)
    seed = (mode < PHOTO_MODE).astype(np.uint8)
    seed = cv2.morphologyEx(seed, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, labels, stats, _ = cv2.connectedComponentsWithStats(seed, 4)
    hb, wb = mode.shape
    out = []
    for c in range(1, n):
        x, y, w, h, a = stats[c]
        if a * size * size < 0.01 * width * height or w < 4 or h < 4 or a < 0.35 * w * h:
            continue
        if a * size * size < 0.1 * width * height and even[labels == c].mean() > 0.6:
            continue                                                    # a small gradient fill: a bar or a button, no photo
        x0, y0, x1, y1 = x, y, x + w, y + h

        def soft(strip):
            return strip.size and float(np.median(strip)) < 0.75 and float((strip >= 0.9).mean()) < 0.2
        grew = True
        while grew:
            grew = False
            if y0 > 0 and soft(mode[y0 - 1, x0:x1]):
                y0 -= 1; grew = True
            if y1 < hb and soft(mode[y1, x0:x1]):
                y1 += 1; grew = True
            if x0 > 0 and soft(mode[y0:y1, x0 - 1]):
                x0 -= 1; grew = True
            if x1 < wb and soft(mode[y0:y1, x1]):
                x1 += 1; grew = True
        box = [float(x0 * size), float(y0 * size), float(min(width, x1 * size if x1 < wb else width)), float(min(height, y1 * size if y1 < hb else height))]
        seedbox = [float(x * size), float(y * size), float((x + w) * size), float((y + h) * size)]
        if sum(common(seedbox, l) for l in lines) > 0.12 * area(seedbox):
            continue                                                    # dense with words: a page on a noisy ground, no photo
        if sum(common(box, l) for l in lines) > 0.06 * area(box):
            continue                                                    # words all over it: an interface on a noisy ground
        if not any(_in(o, box, 0.8) for o in out):
            out = [o for o in out if not _in(box, o, 0.8)] + [box]
    # a smooth wallpaper or illustration (soft gradients, no flat fill): the colour changes a little from block to block
    # everywhere, over a quarter of the screen or more, and spans a wide range; a page's ground does not change at all
    rgb = np.asarray(picture.convert("RGB"), dtype=np.float32)
    mean = rgb[:hb * size, :wb * size].reshape(hb, size, wb, size, 3).mean(axis=(1, 3))
    soft = even & (mode < 0.9)                                          # inside the block a slope, no flat fill, no word
    dx = np.where(soft[:, :-1] & soft[:, 1:], np.abs(np.diff(mean, axis=1)).sum(axis=2), 0)
    dy = np.where(soft[:-1, :] & soft[1:, :], np.abs(np.diff(mean, axis=0)).sum(axis=2), 0)
    step = np.zeros((hb, wb))
    step[:, :-1] = np.maximum(step[:, :-1], dx)
    step[:-1, :] = np.maximum(step[:-1, :], dy)
    smooth = ((step > 1.0) & (step < 24) & soft).astype(np.uint8)
    smooth = cv2.morphologyEx(smooth, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    n, labels, stats, _ = cv2.connectedComponentsWithStats(smooth, 4)
    for c in range(1, n):
        x, y, w, h, a = stats[c]
        if a * size * size < 0.25 * width * height:
            continue
        cols = mean[labels == c]
        if float(np.ptp(cols, axis=0).sum()) < 80:
            continue
        box = [float(x * size), float(y * size), float(min(width, (x + w) * size)), float(min(height, (y + h) * size))]
        if not any(_in(o, box, 0.8) for o in out):
            out = [o for o in out if not _in(box, o, 0.8)] + [box]
    return out


def photo_tone(picture):
    """A function: box -> the share of the box that is of continuous tone (the blocks that seed a film or a photo)."""
    width, height = picture.size
    size = max(8, int(round(max(width, height) / 125)))
    mode, _ = _tone(picture, size)
    seed = mode < PHOTO_MODE

    def share(b):
        x0, y0 = int(b[0] // size), int(b[1] // size)
        x1, y1 = max(x0 + 1, int(-(-b[2] // size))), max(y0 + 1, int(-(-b[3] // size)))
        s = seed[y0:y1, x0:x1]
        return float(s.mean()) if s.size else 0.0
    return share


def screens(picture, lines, parts=()):
    """Pictures that show another screen (a screenshot inside the page): [{"box", "reason"}]. No model, picture measures only:
    - a framed rectangle: a closed outline, or two long rules of one span facing each other (the sides of the frame);
    - at least a sixth of the picture;
    - a smaller world: the median height of its lines of words under 0.7 of the median height of the lines outside;
    - its own bar or menu at its own edges: two lines or more in its top eighth, or a long rule near one of its sides.
    - a working page around it: 20 lines or more outside. A poster that shows a phone with a headline is about that phone:
      its screen is read as the subject (the 199 hand-read test screens label the parts inside such phones).
    A table or a dense card has the text size of its page: it is no screen."""
    from .pixels import seg
    width, height = picture.size
    lines = [list(map(float, l)) for l in lines]
    if len(lines) < 10:
        return []
    gray = np.asarray(picture.convert("L"), dtype=np.int16)
    least = width * height / 6.0
    cands = [[float(v) for v in o] for o in seg.outlines(picture) if area(o) >= least and area(o) < 0.95 * width * height]
    vr = [v for v in vrules(gray, int(0.25 * height)) if 4 < v[0] < width - 4]
    hr = [h for h in hrules(gray, int(0.25 * width)) if 4 < h[0] < height - 4]
    for i, a in enumerate(vr):
        for b in vr[i + 1:]:
            if abs(a[1] - b[1]) <= 12 and abs(a[2] - b[2]) <= 12 and abs(b[0] - a[0]) >= 0.25 * width:
                cands.append([float(min(a[0], b[0])), float(min(a[1], b[1])), float(max(a[0], b[0])), float(max(a[2], b[2]))])
    for i, a in enumerate(hr):
        for b in hr[i + 1:]:
            if abs(a[1] - b[1]) <= 12 and abs(a[2] - b[2]) <= 12 and abs(b[0] - a[0]) >= 0.25 * height:
                cands.append([float(min(a[1], b[1])), float(min(a[0], b[0])), float(max(a[2], b[2])), float(max(a[0], b[0]))])
    out = []
    for b in sorted(cands, key=area, reverse=True):
        if area(b) < least or any(overlap(b, o["box"]) > 0.7 or common(b, o["box"]) > 0.5 * area(b) for o in out):
            continue                                                    # one screen once; a box inside it is a piece of it
        inner = [l for l in lines if _in(b, l, 0.9)]
        outer = [l for l in lines if common(b, l) == 0]
        if len(inner) < 6 or len(outer) < 20:
            continue                                                    # no working page around it (a poster with a headline and a
                                                                        # phone): the screen shown is the subject, it is read
        hin, hout = float(np.median([l[3] - l[1] for l in inner])), float(np.median([l[3] - l[1] for l in outer]))
        # labels drawn on the inner screen (as in a screenshot of this tool) raise its median: then its smallest text decides,
        # the lowest tenth of its lines against the lowest tenth outside (a scaled-down world goes below the page's smallest text:
        # 0.70 on one picture; a dashboard card, a table, a panel does not: 0.78 to 1.0 on the test screens)
        p10_in = float(np.percentile([l[3] - l[1] for l in inner], 10))
        p10_out = float(np.percentile([l[3] - l[1] for l in outer], 10))
        if not (p10_in <= 0.75 * p10_out and hin < 0.85 * hout):
            continue                                                    # both its usual and its smallest text are smaller
        top = [l for l in inner if l[1] < b[1] + 0.125 * (b[3] - b[1])]
        side = [v for v in vr if b[0] < v[0] < b[2] and (v[0] - b[0] < 0.3 * (b[2] - b[0]) or b[2] - v[0] < 0.3 * (b[2] - b[0]))
                and v[2] - v[1] >= 0.5 * (b[3] - b[1]) and min(abs(v[0] - b[0]), abs(v[0] - b[2])) > 8]
        if len(top) < 2 and not side:
            continue
        out.append({"box": b, "reason": "a screen in the picture: its lines are %.1f px high in the middle against %.1f px outside, "
                                        "its smallest %.1f px against %.1f px, with its own %s"
                    % (hin, hout, p10_in, p10_out, "bar at its top" if len(top) >= 2 else "menu at its side")})
    return out


def keep_outside(areas, pieces, lines=()):
    """The pieces (boxes, or parts with "box"/"b") that count once the films and photos are known: those outside every area,
    and inside one only what lies ON it: a line of words, a box that holds words (a button with a word), or a small flat
    mark near words (a play control). Windows, people, light and shadow inside a film give nothing."""
    out = []
    for q in pieces:
        b = q if isinstance(q, (list, tuple)) else (q["box"] if "box" in q else q["b"])
        a = next((m for m in areas if common(m, b) > 0.6 * area(b)), None)
        if a is None or area(b) > 0.8 * area(a):
            out.append(q)
            continue
        words = [l for l in lines if _in(b, l, 0.8)]
        if words or any(_in(l, b, 0.8) for l in lines):
            out.append(q)
    return out
