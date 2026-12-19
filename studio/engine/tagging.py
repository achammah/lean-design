"""The tagged screen: every part and atom of a picture with one name of its own, its box and what was measured on it.

    tag(picture, parts, words, pieces, layout, page_width=None) -> Screen        (the dataclasses are in tagged.py)

Names go by atomic level: a part is `table-1`, a part inside it `table-1.line-3`, an atom inside that `table-1.line-3.value-2`;
the number counts the elements of that kind inside the same holder, in reading order.
All measures are CSS px: picture px divided by `unit`. `unit` is told by the sender (`page_width`) or estimated; the
estimate comes with a figure for how sure it is (`estimate_unit`)."""
import re
import statistics as st

import cv2
import numpy as np

from .boxes import area, inside
from . import atomclean, wall
from .pixels import findings
from .tagged import Element, Ink, Screen

PAGE_WIDTHS = {"desktop": (1280, 1366, 1440, 1512, 1536, 1600, 1680, 1728, 1920, 2560),
               "tablet": (744, 768, 810, 820, 834, 1024, 1194),
               "phone": (360, 375, 390, 393, 402, 412, 414, 428, 430)}
SURE_READ = 0.8              # a line of words read with at least this confidence is quoted by its words
BODY = (13.0, 17.0)               # the body text of a screen is 13 to 17 px
ICONS = ("icon", "avatar", "logo", "image", "illustration", "more", "map", "video")
WEIGHTS = ((0.100, 400), (0.125, 500), (0.150, 600))      # stroke width / font size: below the first figure 400, ..., else 700


# ---------------------------------------------------------------- unit
def text_sizes(words):
    return [findings.em(w) for w in words if len(w["t"]) >= 2 and w["box"][3] - w["box"][1] >= 5]


def unit_score(sizes, unit):
    """How well the sizes fall on whole px at this unit, and on a body size of 13 to 17 px."""
    css = np.array(sizes) / unit
    whole = float(np.mean(1 - np.minimum(1, np.abs(css - np.round(css)) / 0.35)))
    middle = float(np.median(css))
    body = 1.0 if BODY[0] <= middle <= BODY[1] else max(0.0, 1 - min(abs(middle - BODY[0]), abs(middle - BODY[1])) / 6)
    return 0.65 * body + 0.35 * whole


def estimate_unit(words, width, device="desktop", page_width=None):
    """(unit, sure 0..1, how). unit = picture px per CSS px.
    Told by the sender: sure 1. Else the usual page widths (and a scan of units for a picture with a frame round the page)
    are tried; the one where the text sizes fall on whole px and the body text on 13 to 17 wins. `sure` is the lead of the
    best over the best that differs by more than 8 % in unit, scaled; low when the text sizes cannot tell."""
    if page_width:
        return width / float(page_width), 1.0, "page width told by the sender: %s px" % page_width
    sizes = text_sizes(words)
    if len(sizes) < 5:
        return 1.0, 0.0, "too few texts to estimate; 1 px of picture is 1 CSS px"
    tries = {round(width / pw, 4): "page width %d" % pw for pw in PAGE_WIDTHS.get(device, PAGE_WIDTHS["desktop"])}
    for unit in np.arange(0.5, 4.01, 0.05):
        tries.setdefault(round(float(unit), 4), "scan")
    scored = sorted(((unit_score(sizes, u) + (0.05 if how != "scan" else 0.0), u, how) for u, how in tries.items()), reverse=True)
    best = scored[0]
    rival = next((s for s in scored[1:] if abs(s[1] - best[1]) / best[1] > 0.08), scored[1])
    sure = max(0.0, min(1.0, (best[0] - rival[0]) * 8 + (0.2 if BODY[0] <= np.median(sizes) / best[1] <= BODY[1] else 0)))
    return float(best[1]), round(sure, 2), "%s (score %.2f)" % (best[2], best[0])


# ---------------------------------------------------------------- measures on pixels
def hexa(colour):
    return "#%02x%02x%02x" % tuple(int(max(0, min(255, round(v)))) for v in colour)


def distance(a, b):
    return float(np.max(np.abs(np.asarray(a, float) - np.asarray(b, float))))


def stroke_weight(gray, box, size, ground_grey):
    """The nearest weight 400 to 700 from the stroke width of the letters: 2 * ink area / outline length."""
    x0, y0, x1, y1 = [int(v) for v in box]
    crop = gray[max(0, y0):y1, max(0, x0):x1].astype(int)
    if crop.size < 20 or size < 4:
        return 400
    mask = (np.abs(crop - ground_grey) > 0.4 * max(1, np.abs(crop - ground_grey).max())).astype(np.uint8)
    contours, _ = cv2.findContours(mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    perimeter = sum(cv2.arcLength(c, True) for c in contours)
    if perimeter < 8:
        return 400
    ratio = (2 * mask.sum() / perimeter) / size
    for limit, weight in WEIGHTS:
        if ratio < limit:
            return weight
    return 700


def measure_ink(rgb, gray, atom, word, unit):
    """The Ink of one atom, in CSS px. word: the line of words (or None for an icon)."""
    box = atom.get("i") or atom["b"]
    seen = findings.ink(rgb, box)
    colour, ground = ("", "") if seen is None else (hexa(seen[0]), hexa(seen[1]))
    contrast = 0.0 if seen is None else round(findings.ratio(seen[0], seen[1]), 2)
    if word is None:
        return Ink(size=round(max(box[2] - box[0], box[3] - box[1]) / unit, 1), colour=colour, ground=ground, contrast=contrast)
    size = findings.em(word)
    ground_grey = int(np.dot(seen[1], [0.299, 0.587, 0.114])) if seen is not None else 255
    return Ink(size=round(size / unit, 1), weight=stroke_weight(gray, box, size, ground_grey), colour=colour,
               ground=ground, contrast=contrast, lines=1, leading=0.0, align="")


def strip(rgb, x0, y0, x1, y1):
    h, w = rgb.shape[:2]
    x0, x1, y0, y1 = max(0, int(x0)), min(w, int(x1)), max(0, int(y0)), min(h, int(y1))
    if x1 <= x0 or y1 <= y0:
        return None
    return np.median(rgb[y0:y1, x0:x1].reshape(-1, 3), axis=0)


def ring(rgb, b, d0, d1):
    """Median colour of the four strips between d0 and d1 px from the edge (negative: outside)."""
    x0, y0, x1, y1 = b
    m = max(4, 0.08 * (x1 - x0))
    parts = [strip(rgb, x0 + m, y0 + d0, x1 - m, y0 + d1), strip(rgb, x0 + m, y1 - d1, x1 - m, y1 - d0),
             strip(rgb, x0 + d0, y0 + m, x0 + d1, y1 - m), strip(rgb, x1 - d1, y0 + m, x1 - d0, y1 - m)]
    parts = [p for p in parts if p is not None]
    return np.median(parts, axis=0) if parts else None


def side_profile(rgb, b, side):
    """Colours of the rows (or columns) from 4 px outside to 5 px inside one side of the box."""
    x0, y0, x1, y1 = b
    m = max(4, 0.15 * (x1 - x0 if side in "tb" else y1 - y0))
    out = []
    for k in range(-4, 6):
        if side == "t":
            out.append(strip(rgb, x0 + m, y0 + k, x1 - m, y0 + k + 1))
        elif side == "b":
            out.append(strip(rgb, x0 + m, y1 - k - 1, x1 - m, y1 - k))
        elif side == "l":
            out.append(strip(rgb, x0 + k, y0 + m, x0 + k + 1, y1 - m))
        else:
            out.append(strip(rgb, x1 - k - 1, y0 + m, x1 - k, y1 - m))
    return out


def find_border(rgb, b, unit):
    """'#hex 1px' when a thin line of its own colour runs along at least 3 of the 4 sides, else ''."""
    found = []
    for side in "tblr":
        prof = side_profile(rgb, b, side)
        if any(p is None for p in prof):
            continue
        outer, inner = np.mean(prof[:2], axis=0), np.mean(prof[-2:], axis=0)
        best = None
        for k in range(2, 8):
            d = min(distance(prof[k], outer), distance(prof[k], inner))
            if d >= 6 and (best is None or d > best[0]):
                best = (d, k)
        if best:
            run = 1
            for step in (1, -1):
                j = best[1] + step
                while 0 <= j < len(prof) and min(distance(prof[j], outer), distance(prof[j], inner)) >= 6 and run < 4:
                    run += 1
                    j += step
            found.append((hexa(prof[best[1]]), run))
    if len(found) >= 3:
        colour = max(sorted(set(c for c, _ in found)), key=[c for c, _ in found].count)   # sorted: a tie between two colours must not depend on the hash order of a set
        width = max(1, round(st.median(r for _, r in found) / unit))
        return "%s %dpx" % (colour, width)
    return ""


def find_radius(rgb, b, inner, outer, unit):
    """The corner radius in CSS px from how far the shape is cut off at the first rows of the top left corner."""
    if inner is None or outer is None or distance(inner, outer) < 6:
        return None
    x0, y0 = int(b[0]), int(b[1])
    row = rgb[min(rgb.shape[0] - 1, y0 + 1), x0:x0 + 40].astype(float)
    if len(row) < 8:
        return None
    nearer_outer = [distance(p, outer) < distance(p, inner) for p in row]
    offset = next((i for i, o in enumerate(nearer_outer) if not o), len(row))
    if offset > 24:
        return None
    radius = 0.0 if offset < 1 else offset + (2 * offset) ** 0.5
    return round(min(radius, 60) / unit, 1)


def has_shadow(rgb, b, inner):
    """A soft shade below the bottom edge: the grey rises over 3 to 12 px from darker to the ground."""
    x0, y0, x1, y1 = b
    m = 0.2 * (x1 - x0)
    column = [strip(rgb, x0 + m, y1 + k, x1 - m, y1 + k + 1) for k in range(1, 14)]
    if any(c is None for c in column):
        return False
    grey = [float(np.dot(c, [0.299, 0.587, 0.114])) for c in column]
    return grey[-1] - grey[0] >= 3 and all(grey[i + 1] >= grey[i] - 1 for i in range(len(grey) - 1))


def own_look(rgb, part_box, unit):
    """(fill, border, radius, shadow) of one box."""
    b = [int(v) for v in part_box]
    inner, outer = ring(rgb, b, 3, 6), ring(rgb, b, -6, -3)
    fill = hexa(inner) if inner is not None and outer is not None and distance(inner, outer) >= 8 else ""
    border = find_border(rgb, b, unit)
    radius = find_radius(rgb, b, inner, outer, unit) if (fill or border) else None
    return fill, border, radius, bool(fill or border) and has_shadow(rgb, b, inner)


# ---------------------------------------------------------------- names
def token(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "part"


class Namer:
    """Gives `kind-n` names, counting inside a holder."""

    def __init__(self):
        self.count = {}

    def name(self, holder, kind):
        key = (holder, token(kind))
        self.count[key] = self.count.get(key, 0) + 1
        return "%s%s-%d" % (holder + "." if holder else "", token(kind), self.count[key])


def sort_reading(items, box):
    return sorted(items, key=lambda i: (round(box(i)[1] / 8), box(i)[0]))


def tag(picture, parts, words, pieces, layout, page_width=None):
    """The tagged screen. Also leaves `screen.unit_info = (unit, sure, how)` for the sidecar of the CLI."""
    width, height = picture.size
    rgb = np.array(picture.convert("RGB"))
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    device = layout["device"][0] if layout and layout.get("device") else "desktop"
    atomclean.clean(gray, parts, words)                       # two labels, glyphs that are icons, paragraphs of one part
    seen_look = {}

    def look(p):                                              # the own fill and border of a part, measured once
        if p["id"] not in seen_look:
            fill, border, _, _ = own_look(rgb, p["b"], 1.0)
            seen_look[p["id"]] = (fill, border)
        return seen_look[p["id"]]
    structure = wall.fix(parts, look, width, height)          # no card round cards, no half a set, a wall of media is one layout
    unit, sure, how = estimate_unit(words, width, device, page_width)
    css = lambda b: tuple(round(v / unit, 1) for v in b)
    screen = Screen(width=round(width / unit, 1), height=round(height / unit, 1), unit=round(unit, 4), device=device,
                    kind=layout["screen"][0][1] if layout and layout.get("screen") else "",
                    frame=layout["frame"][0][1] if layout and layout.get("frame") else "",
                    arrangement=layout["arrangement"][0][1] if layout and layout.get("arrangement") else "")
    by_part, namer, ids = {}, Namer(), {}
    media_boxes = [p["b"] for p in parts if p["k"] == "media"]
    on_media = lambda b: any(inside(b, m, 0.9) for m in media_boxes)
    word_of = {id(w["box"]): w for w in words}
    # frames, outermost first, so that the holder has its name before the parts inside it
    order = sorted(parts, key=lambda p: (chain(p, parts), round(p["b"][1] / 8), p["b"][0]))
    set_names = {}
    for p in order:
        holder = ids.get(p.get("parent"), "") if p.get("parent") is not None else ""
        name = namer.name(holder, p["k"])
        ids[p["id"]] = name
        fill, border, radius, shadow = own_look(rgb, p["b"], unit) if p["k"] != "media" and not on_media(p["b"]) else ("", "", None, False)
        like = ""
        if p.get("set"):
            key = (holder, p["k"], p["set"])
            if key not in set_names:
                n_before = sum(1 for k in set_names if k[0] == holder and k[1] == p["k"])
                set_names[key] = "%s%s.%s%s" % (holder or "screen", "", token(p["k"]), "" if n_before == 0 else "-%d" % (n_before + 1))
            like = set_names[key]
        text = " ".join(a["t"] for a in p["atoms"] if a["t"])[:200]
        el = Element(id=name, kind=p["k"], name=p["name"], level=p["level"] if p.get("level") in ("atom", "molecule", "organism") else "organism",
                     box=css(p["b"]), parent=holder, p=float(p["p"]), layout=p.get("layout_name") or p.get("ln") or "",
                     like=like, text=text, fill=fill, border=border, radius=radius, shadow=shadow)
        screen.elements.append(el)
        by_part[p["id"]] = el
    # atoms
    screen.wall = structure["wall"]
    screen.sure = {}              # element id -> True when the words on it were read surely (the reader's own confidence)
    for p in order:
        el = by_part[p["id"]]
        local = Namer()
        ordinal = {}
        for a in sort_reading(p["atoms"], lambda z: z["b"]):
            kind = a["a"]
            aid = "%s.%s-%d" % (el.id, token(kind), local.count.setdefault((el.id, token(kind)), 0) + 1)
            local.count[(el.id, token(kind))] += 1
            ordinal[kind] = ordinal.get(kind, 0) + 1
            word = word_of.get(id(a.get("i"))) if a["t"] else None
            surely = bool(word) and word.get("c", 0) >= SURE_READ and len(a["t"].strip()) >= 2
            if a["t"] and word is None:
                word = {"t": a["t"], "box": a.get("i") or a["b"]}
            if word is not None and a.get("line_h"):                       # lines of one paragraph: the size is read on one line
                word = {**word, "box": [a["b"][0], a["b"][1], a["b"][2], a["b"][1] + a["line_h"]]}
            ink = measure_ink(rgb, gray, a, word if kind not in ICONS else None, unit) if (a["t"] or kind in ICONS) else None
            if ink is not None and a.get("lines"):
                ink.lines = a["lines"]
            fill, border, radius, shadow = own_look(rgb, a["b"], unit) if kind in ("button", "button-primary", "tag", "select", "tab", "input", "search-field") \
                and (kind in ("button", "button-primary") or not on_media(a["b"])) else ("", "", None, False)
            like = "%s.%s-%d" % (el.like, token(kind), ordinal[kind]) if el.like else ""
            screen.sure[aid] = surely
            screen.elements.append(Element(id=aid, kind=kind, name=kind.replace("-", " ").capitalize(), level="atom", box=css(a["b"]),
                                           parent=el.id, p=float(a["p"] or 0.5), layout="", like=like, text=a["t"], ink=ink,
                                           fill=fill, border=border, radius=radius, shadow=shadow, tail=a.get("tail", "")))
    mark_hits(screen)
    mark_overlaps(screen)
    align_and_state(screen)
    screen.unit_info = (unit, sure, how)
    screen.screen_id = layout["screen"][0][0] if layout and layout.get("screen") else ""
    screen.element_of = {p_id: e.id for p_id, e in by_part.items()}      # part id -> element name
    screen.part_of = {e.id: p_id for p_id, e in by_part.items()}
    for e in screen.elements:
        if e.level == "atom":
            screen.part_of[e.id] = screen.part_of.get(e.parent)
    return screen


CONTROL_ATOMS = ("button", "button-primary", "select", "input", "search-field", "tab", "segment", "checkbox", "radio", "switch")
CONTROL_HOLDERS = ("field", "search-field", "input", "select", "button", "button-primary", "input-group", "combobox")


def mark_hits(screen):
    """A control atom that is only the text of its holder (a select inside a field, a label inside a button) is pressed on the holder's box: `hit` (a control is measured on its own box, never on its text)."""
    for e in screen.elements:
        holder = screen.get(e.parent) if e.parent else None
        if e.level != "atom" or e.kind not in CONTROL_ATOMS or holder is None or holder.kind not in CONTROL_HOLDERS:
            continue
        inside_box = holder.box[0] <= e.box[0] + 1 and holder.box[1] <= e.box[1] + 1 and holder.box[2] >= e.box[2] - 1 and holder.box[3] >= e.box[3] - 1
        alone = sum(1 for o in screen.children(holder.id) if o.kind in CONTROL_ATOMS) == 1
        if inside_box and alone and (holder.box[2] - holder.box[0]) * (holder.box[3] - holder.box[1]) > (e.w * e.h) * 1.05:
            e.hit = holder.box


def mark_overlaps(screen):
    """Two texts of one holder on one place: the weaker is told by `under` and feeds no other rule (LAY-9 still finds the pair)."""
    for holder in {e.parent for e in screen.elements if e.level == "atom"}:
        mine = [e for e in screen.children(holder) if e.ink and e.text]
        for i, j in atomclean.overlapped([{"t": e.text, "b": e.box, "p": e.p} for e in mine]).items():
            mine[i].under = mine[j].id


def chain(part, parts):
    """How deep the frame stands: the number of frames that hold it."""
    by_id = {p["id"]: p for p in parts}
    depth, cur = 0, part
    while cur.get("parent") is not None and cur["parent"] in by_id and depth < 12:
        cur = by_id[cur["parent"]]
        depth += 1
    return depth


def align_and_state(screen):
    """align of text atoms that stand in a column of like atoms; state `active` of the odd one out of a set."""
    for holder in {e.parent for e in screen.elements if e.level == "atom"}:
        texts = [e for e in screen.children(holder) if e.ink and e.text]
        for e in texts:
            same = [o for o in texts if o is not e and o.kind == e.kind]
            if same:
                if all(abs(o.box[0] - e.box[0]) <= 1.5 for o in same):
                    e.ink.align = "left"
                elif all(abs(o.box[2] - e.box[2]) <= 1.5 for o in same):
                    e.ink.align = "right"
                elif all(abs((o.box[0] + o.box[2]) / 2 - (e.box[0] + e.box[2]) / 2) <= 1.5 for o in same):
                    e.ink.align = "centre"
    for like, members in screen.sets().items():
        if len(members) < 3:
            continue
        fills = [m.fill for m in members]
        odd = [m for m in members if fills.count(m.fill) == 1]
        if len(odd) == 1 and fills.count("") == len(members) - 1 and odd[0].fill:
            odd[0].state = "active"
    for e in screen.elements:
        if e.kind == "tab" and e.ink:
            weights = [o.ink.weight for o in screen.of("tab") if o.ink and o.parent == e.parent]
            if len(weights) >= 3 and weights.count(e.ink.weight) == 1 and not e.state:
                e.state = "active"
