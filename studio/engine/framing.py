"""From the boxes of the frame finder to the frames of a screen: exact edges, repeats, side bars, parents, levels.

A part is a dict: id, k (kind), g (the finder's kind), b (pixel box), p, found, set, type, atoms, layout."""
import collections

from . import data
from .boxes import area, inside, iou
from .pixels import parse, seg

BIG_SHARE = 0.8        # a frame that fills more of the picture than this is the picture itself
SAME_BOX = 0.85


def edges_of(image):
    """The exact edges that the pixels show, largest first: closed outlines and the stacks of outlines."""
    width, height = image.size
    outlines = seg.outlines(image)
    stacks = [b for b in parse.stacks(outlines, max(3, width // 500)) if area(b) < 0.6 * width * height]
    return parse.uniq(sorted(stacks, key=lambda b: -area(b)) + outlines)


def cuts_a_word(box, lines):
    from .tree import held
    return bool(lines) and bool(held(box, lines)[1])


def protected(part):
    """A box that a reader made from the structure of the words (regions.read, p 0.55) is neither snapped, mended, merged nor dropped."""
    return part.get("by") == "words" and part.get("found", 0) >= 0.5


def snap(box, edges, lines=()):
    """The real edge that fits a found frame, when one fits well and does not run through a word the frame did not cut."""
    best = max(edges, key=lambda e: iou(e, box), default=None)
    if best and iou(best, box) > 0.78 and not (cuts_a_word(best, lines) and not cuts_a_word(box, lines)):
        return [float(v) for v in best]
    return [float(v) for v in box]


def make_parts(found, edges, width, height, lines=()):
    """One part for each found frame, snapped to the pixel edge. Frames on one box count once."""
    parts = []
    for item in sorted(found, key=lambda f: f.get("role") != "screen"):          # a picture of a screen is found first: its box is the part
        box = snap(item["box"], edges, lines) if not (item.get("by") == "words" and item["p"] >= 0.5) else [float(v) for v in item["box"]]
        if area(box) > BIG_SHARE * width * height and item["kind"] != "media":      # a film behind the page stays: the ground of the text on it
            continue
        if any(iou(p["b"], box) > SAME_BOX for p in parts):
            continue
        if item["kind"] in ("card-grid", "list") and any(p["g"] == item["kind"] and iou(p["b"], box) > 0.6 for p in parts):
            continue
        parts.append({"id": len(parts), "was": len(parts), "k": item["kind"], "g": item["kind"], "b": box, "p": item["p"],
                      "found": round(item["p"], 3), "by": item.get("by", "a"), "set": None, "type": None, "atoms": [], "layout": "", "ln": "", "screen": item.get("role") == "screen"})
    return parts


def group_repeats(parts):
    """Marks the same thing again and again: one kind, one size, in a row or a column. Sets p['set'] and
    returns the boxes of each set (the `big` list that the counted findings read)."""
    left = sorted(parts, key=lambda p: -area(p["b"]))
    boxes_of_sets = []
    set_id = 0
    while left:
        first = left.pop(0)
        w, h = first["b"][2] - first["b"][0], first["b"][3] - first["b"][1]
        members = [first]
        for p in list(left):
            b = p["b"]
            same_size = abs(b[2] - b[0] - w) <= max(6, 0.1 * w) and abs(b[3] - b[1] - h) <= max(6, 0.16 * h)
            aligned = any(abs(b[0] - m["b"][0]) <= max(5, 0.05 * w) or abs(b[1] - m["b"][1]) <= max(5, 0.12 * h) for m in members)
            apart = not any(iou(b, m["b"]) > 0.2 for m in members)
            if same_size and aligned and apart and (p["k"] == first["k"] or p["g"] == first["g"]):
                members.append(p)
                left.remove(p)
        if len(members) >= 2:
            set_id += 1
            kind = collections.Counter(m["k"] for m in members).most_common(1)[0][0]
            boxes_of_sets.append([m["b"] for m in members])
            for m in members:
                m["set"] = set_id
                m["k"] = kind
    return boxes_of_sets


def side_bars(parts, width, height):
    """[(side, box)] of the menu at the left, the bar at the top and the panel at the right."""
    out = []
    for p in parts:
        b = p["b"]
        w, h = b[2] - b[0], b[3] - b[1]
        if p["k"] in ("side-nav", "toolbar", "tree") and b[0] < 0.12 * width and h > 0.3 * height and w < 0.36 * width:
            out.append(("left", b))
        elif p["k"] in ("top-bar", "page-header", "status-bar", "tabs", "breadcrumb", "filter-bar") \
                and b[1] < 0.16 * height and h < 0.16 * height and w > 0.4 * width:
            out.append(("top", b))
        elif p["k"] in ("panel", "description-list", "conversation", "feed", "form", "list") \
                and b[2] > 0.97 * width and h > 0.6 * height and w < 0.42 * width:
            out.append(("right", b))
    return out


def level_of(part):
    """The atomic level of a frame: atom, molecule, organism (from its kind) or the level of its system type."""
    if part.get("type") and part["type"].get("level"):
        return part["type"]["level"]
    comp = data.atlas()["comp"].get(part["k"])
    return comp["l"] if comp else "organism"


def is_ground(part, width, height):
    """A film or photo that fills much of the screen is the ground of what lies on it, not the holder of parts."""
    return part["k"] == "media" and area(part["b"]) > 0.4 * width * height


def link_parents(parts, width=None, height=None):
    """Sets p['parent'] to the id of the smallest frame that holds the frame, or None. A ground media holds nobody."""
    for p in parts:
        holders = [q for q in parts if q is not p and area(q["b"]) > 1.05 * area(p["b"]) and inside(p["b"], q["b"], 0.9)
                   and not (width and is_ground(q, width, height))]
        p["parent"] = min(holders, key=lambda q: area(q["b"]))["id"] if holders else None
        p["level"] = level_of(p)


def reading_order(parts, height):
    """Top to bottom, then left to right, and new ids in that order."""
    parts.sort(key=lambda p: (round(p["b"][1] / height, 2), p["b"][0]))
    old_to_new = {p["id"]: i for i, p in enumerate(parts)}
    for p in parts:
        p["id"] = old_to_new[p["id"]]
        if p.get("parent") is not None:
            p["parent"] = old_to_new.get(p["parent"])


def merge_nested_same_kind(parts):
    """Two nested parts of one kind are one part (the surer stays), except kinds that may hold their own (tree.HOLDS_OWN_KIND)."""
    from .tree import HOLDS_OWN_KIND
    drop = set()
    for a in parts:
        for b in parts:
            if a is b or a["id"] in drop or b["id"] in drop or a["k"] != b["k"] or a["k"] in HOLDS_OWN_KIND or protected(a) or protected(b):
                continue
            if area(a["b"]) >= area(b["b"]) and inside(b["b"], a["b"], 0.9):
                drop.add(b["id"] if b["p"] <= a["p"] else a["id"])       # the surer stays; on a tie the outer one
    return [p for p in parts if p["id"] not in drop]


def settle(parts, lines, width, height):
    """The last guard on the boxes: no edge runs through a word, and no two boxes cross (neither nested nor apart).
    An edge that cuts a word moves to the nearer side of it (tree.mend). Of two boxes that cross, the smaller joins the larger
    when most of it lies inside it (the larger grows to hold it), else the less sure one goes."""
    from .tree import common, crosses, mend
    for p in parts:
        if not protected(p):
            p["b"] = [float(v) for v in mend(p["b"], lines, width, height)]
    for a in parts:                       # two entries that overlap in height (regions.read): the upper one ends where the lower begins
        for b in parts:
            if a is not b and protected(a) and protected(b) and a["b"][1] < b["b"][1] < a["b"][3] < b["b"][3] \
                    and min(a["b"][2], b["b"][2]) - max(a["b"][0], b["b"][0]) > 0.5 * (a["b"][2] - a["b"][0]):
                a["b"][3] = b["b"][1] - 1.0
    drop = set()
    for _ in range(3):
        changed = False
        for a in parts:
            for b in parts:
                if a["id"] >= b["id"] or a["id"] in drop or b["id"] in drop or protected(a) or protected(b):
                    continue
                if a["k"] == "media" or b["k"] == "media" or not crosses({"box": a["b"], "holds": frozenset()}, {"box": b["b"], "holds": frozenset()}):
                    continue
                big, small = (a, b) if area(a["b"]) >= area(b["b"]) else (b, a)
                if common(big["b"], small["b"]) >= 0.5 * area(small["b"]):
                    union = [min(big["b"][0], small["b"][0]), min(big["b"][1], small["b"][1]), max(big["b"][2], small["b"][2]), max(big["b"][3], small["b"][3])]
                    big["b"] = [float(v) for v in mend(union, lines, width, height)]
                else:
                    drop.add((a if a["p"] < b["p"] else b)["id"])
                changed = True
        if not changed:
            break
    return [p for p in parts if p["id"] not in drop]


def join_bars(parts, width):
    """A bar is one box: two boxes of one bar kind that stand in one row and touch (or nearly) are the two halves of one bar."""
    from .tree import BARS
    out = []
    for p in sorted(parts, key=lambda p: p["b"][0]):
        twin = next((q for q in out if q["k"] == p["k"] and p["k"] in BARS and not protected(q) and not protected(p)
                     and min(q["b"][3], p["b"][3]) - max(q["b"][1], p["b"][1]) > 0.8 * min(q["b"][3] - q["b"][1], p["b"][3] - p["b"][1])
                     and abs(p["b"][0] - q["b"][2]) < 0.01 * width + 4), None)
        if twin:
            twin["b"] = [min(twin["b"][0], p["b"][0]), min(twin["b"][1], p["b"][1]), max(twin["b"][2], p["b"][2]), max(twin["b"][3], p["b"][3])]
            twin["p"] = max(twin["p"], p["p"])
        else:
            out.append(p)
    return out


KEEP_ON_MEDIA = {"text-block", "button-row", "toolbar", "top-bar", "page-header", "hero", "site-footer", "section-header", "alert",
                 "status-bar", "breadcrumb", "filter-bar", "tabs"}


def screen_boxes(parts):
    return [p["b"] for p in parts if p.get("screen")]


def mask_screens(boxes, words, lines, pieces):
    """What lies inside a picture of a screen is not the page: its words, lines and pieces are left out (what crosses its edge stays)."""
    if not boxes:
        return words, lines, pieces
    within = lambda b: any(inside(b, k, 0.6) for k in boxes)
    words = [w for w in words if not within(w["box"])]
    lines = [l for l in lines if not within(l)]
    pieces = dict(pieces, **{key: [b for b in pieces.get(key, []) if not within(b)] for key in ("images", "signs", "boxes")})
    return words, lines, pieces


def mask_media(parts, pieces, lines=()):
    """Nothing is measured from inside a film or a photo: the parts that the finder saw in it (a chart, a table, a card in the picture),
    and the icons, outlines and boxes that the pixels show in it, are left out. Words and the parts that hold only words and buttons stay.
    Returns the parts."""
    media = [p for p in parts if p["k"] == "media"]
    if not media:
        return parts
    inside_media = lambda b: any(inside(b, m["b"], 0.9) for m in media)
    holds_words = lambda b: any(inside(l, b, 0.8) for l in lines)           # a widget over a wallpaper holds words: it stays a part
    parts = [p for p in parts if p["k"] == "media" or not inside_media(p["b"]) or p["k"] in KEEP_ON_MEDIA or holds_words(p["b"])]
    kept = [p["b"] for p in parts if p["k"] != "media" and inside_media(p["b"])]
    for key in ("images", "signs", "boxes"):
        pieces[key] = [b for b in pieces.get(key, []) if not inside_media(b) or any(inside(b, k, 0.9) for k in kept)]
    return parts
