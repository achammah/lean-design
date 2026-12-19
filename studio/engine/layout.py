"""Layout lines: draw one as an SVG, and read the line of a new type from a picture.

A line is the grammar of the atlas: r(...) a row, c(...) a column, a piece name for each atom, `!` after the
strongest piece, `*3` for a part that repeats 3 times, `spacer` for the free space between two groups.
Example: r(icon, c(title!, body), spacer, button)."""
import re
from functools import lru_cache

from . import data
from .atlas import anat, parts as grammar, wire
from .atoms import read_picture_atoms
from .boxes import area, to_share
from .vision import Decider, top

LEVELS = ("atom", "molecule", "organism", "template", "page")
GAP_SHARE = 0.18          # a gap wider than this share of the row puts a spacer in the line
WIRE_LEAF = {"side-nav": "rail", "top-bar": "bar", "page-header": "head", "card-grid": "cards", "list": "list",
              "table": "rows", "chart": "graph", "form": "field", "media": "pic", "toolbar": "bar", "status-bar": "foot"}
STRONG_WORDS = ("title", "name", "value", "price")


def draw(line, width=320, kind="card"):
    """The SVG of one line. Raises ValueError with the reason when the line cannot be read."""
    text = re.sub(r"\*(?!\d)", "*2", (line or "").strip())
    if not text:
        raise ValueError("the line is empty")
    try:
        return anat.svg(text, kind, width=width)
    except grammar.Bad as piece_error:
        try:
            return wire.svg("desktop", text, scale=width / 176)
        except ValueError:
            raise ValueError(str(piece_error)) from None


@lru_cache(maxsize=4096)
def line_svg(line, kind="card", width=320):
    """The drawing of a line, or "" when the line cannot be drawn."""
    try:
        return draw(line, width, kind)
    except (ValueError, grammar.Bad, KeyError, IndexError):
        return ""


# ---- reading a line from a picture -------------------------------------------------------------

def leaf_name(atom_kind):
    """The piece name of the grammar for an atom kind the reader found."""
    if atom_kind in grammar.PIECES:
        return atom_kind
    return "image" if atom_kind in ("illustration", "map", "video") else "label"


def split(items, box):
    """Splits items into groups: a column when a horizontal gap cuts them, else a row when a vertical gap does."""
    for axis, kind in ((1, "c"), (0, "r")):
        ordered = sorted(items, key=lambda i: i["b"][axis])
        groups, edge = [[ordered[0]]], ordered[0]["b"][axis + 2]
        for item in ordered[1:]:
            if item["b"][axis] >= edge - 1:
                groups.append([item])
            else:
                groups[-1].append(item)
            edge = max(edge, item["b"][axis + 2])
        if len(groups) > 1:
            return kind, groups
    return None, [[i] for i in sorted(items, key=lambda i: i["b"][0])]


def arrange(items, box, strong):
    """The line of a group of atoms: recursive cuts, repeats folded, spacers where the gap is wide."""
    if len(items) == 1:
        name = leaf_name(items[0]["a"])
        return name + ("!" if items[0] is strong else "")
    kind, groups = split(items, box)
    if kind is None:
        kind = "r"
    axis = 0 if kind == "r" else 1
    span = max(1, box[axis + 2] - box[axis])
    lines, boxes = [], []
    for group in groups:
        group_box = [min(i["b"][0] for i in group), min(i["b"][1] for i in group), max(i["b"][2] for i in group), max(i["b"][3] for i in group)]
        lines.append(arrange(group, group_box, strong))
        boxes.append(group_box)
    if kind == "r":
        lines = put_spacer(lines, boxes, span)
    return "%s(%s)" % (kind, ", ".join(fold_repeats(lines)))


def put_spacer(lines, boxes, span):
    """One `spacer` at the widest gap of a row, when that gap is wide and clearly wider than the others."""
    gaps = [boxes[i + 1][0] - boxes[i][2] for i in range(len(boxes) - 1)]
    if not gaps:
        return lines
    widest = max(range(len(gaps)), key=lambda i: gaps[i])
    others = sorted(gaps, reverse=True)[1:]
    if gaps[widest] / span > GAP_SHARE and (not others or gaps[widest] >= 2.5 * others[0]):
        return lines[:widest + 1] + ["spacer"] + lines[widest + 1:]
    return lines


def fold_repeats(lines):
    """['icon', 'icon', 'icon'] becomes ['icon*3']; a run of equal groups gets the same treatment."""
    out, i = [], 0
    while i < len(lines):
        j = i
        while j + 1 < len(lines) and lines[j + 1] == lines[i] and lines[i] != "spacer":
            j += 1
        count = j - i + 1
        text = lines[i].rstrip("!")
        out.append(lines[i] if count == 1 else "%s*%d" % (text, count))
        i = j + 1
    return out


def strongest(items):
    """The atom that leads: the tallest title, name or value; else the tallest line of words."""
    texts = [i for i in items if i["t"]]
    leaders = [i for i in texts if i["a"] in STRONG_WORDS] or texts
    if not leaders:
        return None
    return max(leaders, key=lambda i: (i.get("i") or i["b"])[3] - (i.get("i") or i["b"])[1])


def wire_line(frames, width, height):
    """A line in the grammar of whole screens, from the frames: each frame at its place, in per cent."""
    pieces = []
    for f in frames:
        x0, y0, x1, y1 = to_share(f["b"], width, height)
        pieces.append("at[%d %d %d %d](%s)" % (x0 * 100, y0 * 100, max(1, (x1 - x0) * 100), max(1, (y1 - y0) * 100),
                                              WIRE_LEAF.get(f["k"], "block")))
    return "z(%s)" % ", ".join(pieces) if pieces else ""


def read_layout(image, level, decider=None, finder=None):
    """{"line", "kind", "name", "p"}: the line and the kind of a new type, proposed from a picture."""
    if level not in LEVELS:
        raise ValueError("level must be one of %s" % ", ".join(LEVELS))
    decider = decider or Decider()
    picture = image.convert("RGB")
    if level in ("template", "page"):
        return read_screen_layout(picture, level, decider, finder)
    if level == "atom":
        kinds = {k: (a["n"], a["w"]) for k, a in data.atlas()["atom"].items()}
    else:
        kinds = {k: (c["n"], c["w"]) for k, c in data.atlas()["comp"].items() if c["l"] == level}
    question = {"type": "choice", "criteria": {k: "%s. %s" % nw for k, nw in kinds.items()},
                "instructions": "The picture shows one part of a user interface. Which %s is it, taken as a whole?" % level}
    best = top(decider.ask(picture, {"kind": question}).get("kind"), 1)
    if not best:
        raise RuntimeError("Decision 2 gave no answer: %s" % (decider.errors[:1] or ["no reason"])[0])
    kind, p = best[0]
    result = {"kind": kind, "name": kinds[kind][0], "p": round(p, 3)}
    if level == "atom":
        return {"line": kind, **result}
    items, _ = read_picture_atoms(decider, picture, kind)
    line = arrange(items, [0, 0, *picture.size], strongest(items)) if items else ""
    if line and not line.startswith(("r(", "c(")):
        line = "c(%s)" % line
    try:
        grammar.parse(line)
    except grammar.Bad:   # the nesting is not readable: a flat column of the pieces still draws
        line = "c(%s)" % ", ".join(leaf_name(i["a"]) for i in items[:12]) if items else ""
    return {"line": line, **result}


def read_screen_layout(picture, level, decider, finder):
    from .framefinder import find_frames
    from .screen import named
    group = ("frames", "arrangements") if level == "template" else ("pages", "sites", "special")
    question = {"type": "choice", "instructions": "What is this screen or page for? Choose its kind.",
                "criteria": data.choice_options(data.templates(*group))}
    answer = decider.ask(picture, {"kind": question}).get("kind")
    entries = named(answer)
    if not entries:
        raise RuntimeError("Decision 2 gave no answer: %s" % (decider.errors[:1] or ["no reason"])[0])
    found = (finder or find_frames)(picture)
    frames = [{"k": f["kind"], "b": f["box"]} for f in found if area(f["box"]) < 0.8 * picture.size[0] * picture.size[1]][:24]
    return {"line": wire_line(frames, *picture.size), "kind": entries[0][0], "name": entries[0][1], "p": entries[0][3]}
