"""A wall of media is read as a wall of media (engine/wall.py, docs/ENGINE.md "A wall of media").

M1 a grid of 12 photos with words and marks inside them: one wall of 12 tiles, nothing inside a tile.
M2 a masonry of 8 photos in 3 columns is a wall. M3 a row of 3 pictures in an article is not.
M5 the layout name of the wall's part is the wall-of-media one."""
import json

from PIL import Image

from engine import scope, tagging, wall

W, H = 2000, 1500


def part(pid, kind, box, parent=None, atoms=(), set_=None, layout=""):
    return {"id": pid, "k": kind, "b": [float(v) for v in box], "parent": parent, "atoms": list(atoms), "set": set_, "name": kind.title(),
            "layout_name": layout, "p": 0.9, "level": "organism", "ln": "", "type": None, "found": 0.8}


def atom(kind, text, box):
    return {"a": kind, "b": [float(v) for v in box], "i": [float(v) for v in box], "t": text, "p": 0.8}


def grid(cols=4, rows=3, left=100, top=100, cell=250, gap=10):
    """12 photos, each with a mark (icon) read on it; a gallery holder round all."""
    parts = [part(0, "gallery", (left - 5, top - 5, left + cols * (cell + gap), top + rows * (cell + gap)), layout="Images in a grid")]
    n = 1
    boxes = []
    for r in range(rows):
        for c in range(cols):
            b = (left + c * (cell + gap), top + r * (cell + gap), left + c * (cell + gap) + cell, top + r * (cell + gap) + cell)
            boxes.append(b)
            parts.append(part(n, "media", b, parent=0, layout="Image, words middle",
                              atoms=[atom("icon", "", (b[0] + 10, b[1] + 10, b[0] + 30, b[1] + 30))]))
            n += 1
    return parts, boxes


def with_things_inside(parts, boxes):
    """9 text pieces (a text-block frame with words on a sign) and 4 icon frames, each inside one photo."""
    n = 100
    for k in range(9):
        b = boxes[k]
        parts.append(part(n, "text-block", (b[0] + 40, b[1] + 100, b[0] + 160, b[1] + 130), parent=0,
                          atoms=[atom("body", "STOP %d" % k, (b[0] + 40, b[1] + 100, b[0] + 160, b[1] + 130))]))
        n += 1
    for k in range(4):
        b = boxes[k + 4]
        parts.append(part(n, "button-row", (b[0] + 200, b[1] + 10, b[0] + 240, b[1] + 40), parent=0,
                          atoms=[atom("icon", "", (b[0] + 205, b[1] + 12, b[0] + 235, b[1] + 38))]))
        n += 1
    return parts


def inside(b, o, s=2.0):
    return b[0] >= o[0] - s and b[1] >= o[1] - s and b[2] <= o[2] + s and b[3] <= o[3] + s


def run(parts, width=W, height=H):
    return wall.fix(parts, lambda p: ("", ""), width, height)


def test_m1_a_grid_of_12_photos_is_one_wall_of_12_tiles_and_nothing_stays_inside_a_tile():
    parts, boxes = grid()
    parts = with_things_inside(parts, boxes)
    out = run(parts)
    tiles = [p for p in parts if p["k"] == "media"]
    assert out["wall"] and len(tiles) == 12 and len(out["tiles"]) == 12 and {p["set"] for p in tiles} == {wall.WALL_SET}
    assert [p["id"] for p in parts if p["k"] != "media" and any(inside(p["b"], t["b"]) for t in tiles) and p["k"] != "gallery"] == []     # no frame inside a photo
    assert all(not t["atoms"] for t in tiles)                                                                                            # no text or icon in a photo
    assert [a for p in parts for a in p["atoms"] if any(inside(a["b"], t["b"]) for t in tiles)] == []


def test_m1_through_tagging_no_element_sits_inside_a_tile():
    parts, boxes = grid()
    parts = with_things_inside(parts, boxes)
    layout = {"device": ("desktop", 1.0), "screen": [], "frame": [], "arrangement": []}
    words = [{"t": a["t"], "c": 1.0, "box": a["i"]} for p in parts for a in p["atoms"] if a["t"]]
    screen = tagging.tag(Image.new("RGB", (W, H), "white"), parts, words, {"images": [], "signs": [], "boxes": [], "bars": []}, layout)
    tiles = [e for e in screen.elements if e.kind == "media"]
    assert screen.wall and len(tiles) == 12
    ids = {t.id for t in tiles}
    assert [e.id for e in screen.elements if e.kind not in ("media", "gallery") and (e.parent in ids or any(inside(e.box, t.box, 2) for t in tiles))] == []
    assert scope.skip_reason("COPY-4", screen) == "a wall of media has its own rules"


def test_m2_a_masonry_of_8_photos_in_3_columns_is_a_wall():
    cols = [(100, [(100, 400), (410, 520), (530, 780)]), (360, [(100, 300), (310, 600)]), (620, [(100, 330), (340, 500), (510, 700)])]
    parts = [part(0, "gallery", (95, 95, 875, 790), layout="Images in columns")]
    n = 1
    for left, rows in cols:
        for top, bottom in rows:
            parts.append(part(n, "media", (left, top, left + 250, bottom), parent=0))
            n += 1
    assert len([p for p in parts if p["k"] == "media"]) == 8
    out = run(parts, 1600, 1600)                  # the 8 photos cover 17 percent of the picture: the share rule alone does not see a wall
    assert out["wall"] and len(out["tiles"]) == 8


def test_m3_a_row_of_3_pictures_in_an_article_is_not_a_wall():
    parts = [part(0, "text-block", (100, 50, 900, 300), atoms=[atom("body", "An article", (100, 50, 900, 300))])]
    parts += [part(1 + n, "media", (100 + n * 270, 320, 100 + n * 270 + 250, 520)) for n in range(3)]
    before = json.dumps(parts, sort_keys=True)
    out = run(parts, 1000, 1000)
    assert not out["wall"] and "tiles" not in out and json.dumps(parts, sort_keys=True) == before


def test_a_row_of_6_small_logos_is_no_wall():
    parts = [part(n, "media", (50 + n * 60, 800, 90 + n * 60, 830)) for n in range(6)]
    assert not run(parts, 1000, 1000)["wall"]


def test_m5_the_layout_of_the_wall_is_named_a_wall_of_media():
    parts, boxes = grid()
    run(parts)
    tiles = [p for p in parts if p["k"] == "media"]
    assert wall.WALL_NAME == "Wall of media"
    assert {p["layout_name"] for p in tiles} == {"Wall of media"} and parts[0]["layout_name"] == "Wall of media"
