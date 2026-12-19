"""Grouping repairs on the parts, before the screen is tagged (thresholds in docs/ENGINE.md, "Grouping").

    fix(parts, rgb) -> {"wall": bool, "dissolved": [ids], "unset": [set ids]}        edits the parts in place

1. No card is made around cards that already stand alone: a card or panel with no atoms and no border of its own, that holds `ALONE_MIN` parts or
   more that stand alone (own fill or border: card, stat, chart, panel, list, table), is a section, not a card.
2. Every member of a set is found or none is: a set whose row of like parts has a hole (a step between two members over `HOLE` times the pitch)
   is missing a member; the set is not claimed (`set` None on every member) rather than shown with a member missing.
3. A wall of media: `WALL_MIN` media parts or more that cover `WALL_SHARE` of the picture, or a group of `WALL_MIN` or more media frames of like width
   (`LIKE_WIDTH`) that tile a region in rows and columns (`grid_group`: a masonry of unequal heights is one, with shared column edges), are one layout
   (one set of tiles, each photo one tile). What the finder or the reader found inside a photo is noise: no frame, text or icon inside a tile, except a
   part of `KEEP_ON_PHOTO` (a status bar or floating button that the finder found on the photo, with its own words). No model call."""
import numpy as np

ALONE_MIN = 2
STAND_ALONE = ("card", "stat", "chart", "panel", "list", "table", "media", "pricing-card")
HOLE = 1.7
WALL_MIN = 6
WALL_SHARE = 0.4
WALL_SET = "wall"
WALL_NAME = "Wall of media"
LIKE_WIDTH = 1.4             # frames of like size: the widths of two tiles differ by less than this factor
COLUMN_EDGE = 0.25           # left edges within this share of a tile's width are one column (a masonry shares its column edges)
REGION_SHARE = 0.08          # the tiles' region covers this share of the picture or more (a row of logos is no wall)
FILL_SHARE = 0.5             # the tiles cover this share of their region or more: they tile it
TILE_OVERLAP = 0.2           # two tiles overlap by less than this share of the smaller
INSIDE = 0.8                 # a frame is inside a photo when this share of it lies on the photo; a text or icon, 0.6 (`INSIDE_ATOM`)
INSIDE_ATOM = 0.6
TWIN = 0.3                   # a media frame that lies this share on a tile is the same photo found twice: it goes
KEEP_ON_PHOTO = ("status-bar", "floating-button")


def area(b):
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def holds(outer, inner, slack=2.0):
    return inner[0] >= outer[0] - slack and inner[1] >= outer[1] - slack and inner[2] <= outer[2] + slack and inner[3] <= outer[3] + slack


def children_of(parts, p):
    return [c for c in parts if c.get("parent") == p["id"]]


def reach(parts, p, depth=2):
    """The parts below p, two levels down (a card holds a row that holds the stats)."""
    out, level = [], children_of(parts, p)
    for _ in range(depth):
        out += level
        level = [g for c in level for g in children_of(parts, c)]
    return out


def dissolve_false_cards(parts, look):
    """Cards with nothing of their own around parts that stand alone become sections. look(part) -> (fill, border)."""
    done = []
    for p in parts:
        if p["k"] not in ("card", "panel") or p["atoms"] or p.get("screen"):
            continue
        fill, border = look(p)
        if border:
            continue
        alone = [c for c in reach(parts, p) if c["k"] in STAND_ALONE and any(look(c))]
        if len(alone) >= ALONE_MIN:
            p["k"], p["name"] = "section", "Section"
            done.append(p["id"])
    return done


def drop_incomplete_sets(parts):
    """The sets whose row of like parts has a hole: `set` None on every member."""
    by_set = {}
    for p in parts:
        if p.get("set") is not None:
            by_set.setdefault((p.get("parent"), p["k"], p["set"]), []).append(p)
    gone = []
    for key, members in by_set.items():
        if len(members) < 2:
            continue
        for axis in (0, 1):
            ordered = sorted(members, key=lambda m: (m["b"][axis] + m["b"][axis + 2]) / 2)
            centres = [(m["b"][axis] + m["b"][axis + 2]) / 2 for m in ordered]
            steps = np.diff(centres)
            across = [(m["b"][1 - axis] + m["b"][3 - axis]) / 2 for m in ordered]
            size = np.median([m["b"][3 - axis] - m["b"][1 - axis] for m in ordered]) or 1.0
            if max(across) - min(across) > 0.5 * size:             # not one row (or column) along this axis
                continue
            pitch = float(np.min(steps)) if len(steps) else 0.0
            if pitch > 0 and float(np.max(steps)) > HOLE * pitch:
                for m in members:
                    m["set"] = None
                gone.append(key[2])
                break
    return gone


def media_wall(parts, width, height):
    media = [p for p in parts if p["k"] == "media" and not p.get("screen")]
    return len(media) >= WALL_MIN and sum(area(p["b"]) for p in media) >= WALL_SHARE * width * height


def overlap(a, b):
    return area([max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])])


def tiles_region(group, width, height):
    """Do these media frames tile a region in rows and columns: 2 columns or more, a column of 2 or more, no overlap, the region large, little room between."""
    if len(group) < WALL_MIN:
        return False
    box = [min(p["b"][0] for p in group), min(p["b"][1] for p in group), max(p["b"][2] for p in group), max(p["b"][3] for p in group)]
    if area(box) < REGION_SHARE * width * height or sum(area(p["b"]) for p in group) < FILL_SHARE * area(box):
        return False
    for i, a in enumerate(group):
        if any(overlap(a["b"], b["b"]) > TILE_OVERLAP * min(area(a["b"]), area(b["b"])) for b in group[i + 1:]):
            return False
    wide = float(np.median([p["b"][2] - p["b"][0] for p in group]))
    columns = []
    for p in sorted(group, key=lambda z: z["b"][0]):
        if columns and p["b"][0] - columns[-1][0]["b"][0] <= COLUMN_EDGE * wide:
            columns[-1].append(p)
        else:
            columns.append([p])
    return len(columns) >= 2 and max(len(c) for c in columns) >= 2


def photos(parts):
    """The media frames that are one photo each: a frame round two photos or more is none, a frame inside another is none, and where two finders give one
    photo twice (frames that overlap by more than TILE_OVERLAP) the surer frame stays."""
    media = [p for p in parts if p["k"] == "media" and not p.get("screen")]
    held = lambda o, p: o is not p and area(o["b"]) > area(p["b"]) and overlap(o["b"], p["b"]) >= INSIDE * area(p["b"])
    media = [p for p in media if sum(1 for q in media if held(p, q)) < 2]
    top = [p for p in media if not any(held(o, p) for o in media)]
    kept = []
    for p in sorted(top, key=lambda z: -(z.get("p") or 0)):
        if not any(overlap(p["b"], q["b"]) > TILE_OVERLAP * min(area(p["b"]), area(q["b"])) for q in kept):
            kept.append(p)
    return [p for p in parts if any(p is q for q in kept)]


def grid_group(parts, width, height):
    """The largest group of photos of like width that tile a region, or []. The frames come from the finder; no model is asked."""
    top, best = photos(parts), []
    for pivot in top:
        w = max(1.0, pivot["b"][2] - pivot["b"][0])
        group = [p for p in top if 1 / LIKE_WIDTH <= max(1.0, p["b"][2] - p["b"][0]) / w <= LIKE_WIDTH]
        if len(group) > len(best) and tiles_region(group, width, height):
            best = group
    return best


def drop_inside(parts, tiles):
    """Frames, texts and icons that the finder or the reader put inside a photo are dropped from the parts; a part of KEEP_ON_PHOTO stays with its words."""
    tile_ids = {id(t) for t in tiles}
    on_photo = lambda b, share: area(b) > 0 and any(overlap(b, t["b"]) >= share * area(b) for t in tiles)
    gone = {p["id"] for p in parts if id(p) not in tile_ids and p["k"] not in KEEP_ON_PHOTO and p["k"] != "gallery" and on_photo(p["b"], INSIDE)}
    for p in parts:                                              # a media frame that is a photo's twin, or lies round two photos, is no photo
        if p["k"] == "media" and id(p) not in tile_ids and not p.get("screen") and (on_photo(p["b"], TWIN) or sum(1 for t in tiles if overlap(p["b"], t["b"]) >= INSIDE * area(t["b"])) >= 2):
            gone.add(p["id"])
    grew = True
    while grew:
        more = {p["id"] for p in parts if p.get("parent") in gone and id(p) not in tile_ids and p["id"] not in gone}
        gone |= more
        grew = bool(more)
    parts[:] = [p for p in parts if p["id"] not in gone]
    for p in parts:
        if id(p) not in tile_ids and p["k"] not in KEEP_ON_PHOTO:
            p["atoms"] = [a for a in p["atoms"] if not on_photo(a["b"], INSIDE_ATOM)]
    return sorted(gone, key=str)


def clear_tiles(parts, tiles=None):
    """Every tile is one tile of one set; nothing the reader found inside a tile stays, but the parts the frame finder found on it."""
    media = tiles if tiles is not None else [p for p in parts if p["k"] == "media" and not p.get("screen")]
    for p in media:
        p["atoms"] = []
        p["set"] = WALL_SET
        p["layout_name"] = WALL_NAME
    for p in parts:
        if p["k"] == "gallery" and any(m.get("parent") == p["id"] for m in media):
            p["layout_name"] = WALL_NAME
    return [p["id"] for p in media]


def fix(parts, look, width, height):
    out = {"wall": False, "dissolved": dissolve_false_cards(parts, look), "unset": drop_incomplete_sets(parts)}
    if media_wall(parts, width, height):
        one = photos(parts)
        tiles = one if len(one) >= WALL_MIN else None             # a clean read of the photos is used when it still holds a wall; counting every frame is the fallback
    else:
        tiles = grid_group(parts, width, height)
    if tiles is None or tiles:
        out["wall"] = True
        out["tiles"] = clear_tiles(parts, tiles)
        out["inside"] = drop_inside(parts, [p for p in parts if p["k"] == "media" and p.get("set") == WALL_SET])
    return out
