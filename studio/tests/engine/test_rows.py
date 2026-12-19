"""Rows, cells, tabs and completeness read from the structure (engine/rows.py), on drawn pictures."""
import numpy as np
from PIL import Image

from engine import rows, tree
from engine.tree import overlap

W, H = 1200, 900


def picture(gray):
    return Image.fromarray(gray.astype(np.uint8)).convert("RGB")


def table(n=12, top=200, pitch=40, x0=100, x1=1100, header=True):
    """A drawn table: a rule under each row over its whole width, a grey header row, three columns of words."""
    gray = np.full((H, W), 250, dtype=np.uint8)
    lines = []
    if header:
        gray[top:top + pitch, x0:x1] = 238
    for i in range(n + 1):
        gray[top + i * pitch, x0:x1] = 200
    for i in range(n):
        y = top + i * pitch + 13
        for x, w in ((130, 140), (420, 200), (760, 90)):
            gray[y:y + 14, x:x + w] = 40
            lines.append([float(x), float(y), float(x + w), float(y + 14)])
    return gray, lines


def roles(parts, role):
    return sorted([p for p in parts if p.get("role") == role], key=lambda p: (p["box"][1], p["box"][0]))


def test_rules_at_one_distance_give_rows_of_one_width_and_a_header():
    gray, lines = table()
    out = rows.read(picture(gray), [], lines, W, H)
    body, head = roles(out, "row"), roles(out, "header")
    assert len(head) == 1 and len(body) == 11
    assert {(round(p["box"][0]), round(p["box"][2])) for p in body + head} == {(100, 1100)}
    assert [round(p["box"][1]) for p in body] == [240 + 40 * i for i in range(11)]
    assert len(roles(out, "table")) == 1


def test_word_starts_cut_the_rows_into_cells():
    gray, lines = table()
    out = rows.read(picture(gray), [], lines, W, H, cells=True)
    cells = roles(out, "cell")
    assert len(cells) == 12 * 3
    assert all(any(tree.common(c["box"], l) >= 0.99 * tree.area(l) for c in cells) for l in lines)
    assert not any(tree.held(c["box"], lines)[1] for c in cells)


def test_the_finders_pieces_of_rows_give_way():
    gray, lines = table()
    pieces = [{"kind": "list-item", "box": [100, 241, 400, 279], "p": 0.9},          # half a row
              {"kind": "list-item", "box": [20, 281, 900, 319], "p": 0.6},          # starts in the side menu, ends early
              {"kind": "list-item", "box": [100, 321, 1100, 359], "p": 0.4}]
    out = rows.read(picture(gray), pieces, lines, W, H)
    assert not [p for p in out if p.get("role") is None and p["kind"] == "list-item"]
    assert not any(rows._cross(a["box"], b["box"]) for i, a in enumerate(out) for b in out[i + 1:])


def test_a_sure_part_that_says_otherwise_keeps_the_structure_out():
    gray, lines = table()
    sure = [{"kind": "card", "box": [60, 150, 600, 420], "p": 0.9}]
    assert rows.structure(np.asarray(gray, dtype=np.int16), picture(gray), lines, sure, W, H)
    out = rows.read(picture(gray), sure, lines, W, H)
    assert not roles(out, "row") and out[0] == sure[0]


def test_lines_at_one_distance_in_two_columns_are_a_table_without_rules():
    gray = np.full((H, W), 10, dtype=np.uint8)
    lines = []
    for i in range(6):
        y = 300 + 25 * i
        for x, w in ((100, 150), (400, 300), (1000, 80)):
            lines.append([float(x), float(y), float(x + w), float(y + 15)])
    out = rows.read(picture(gray), [], lines, W, H)
    body = roles(out, "row")
    assert len(body) == 6 and len({(round(p["box"][0]), round(p["box"][2])) for p in body}) == 1


def test_a_paragraph_is_no_table():
    gray = np.full((H, W), 10, dtype=np.uint8)
    lines = [[100.0, 300.0 + 25 * i, 900.0 - (300 if i == 5 else 0), 315.0 + 25 * i] for i in range(6)]
    assert not roles(rows.read(picture(gray), [], lines, W, H), "row")


def strip(sides=False):
    """A bar with words cut by short vertical rules; with sides=True the words stand in outlined boxes instead."""
    gray = np.full((H, W), 20, dtype=np.uint8)
    lines = []
    for i in range(5):
        x = 100 + 200 * i
        lines.append([float(x + 30), 52.0, float(x + 150), 66.0])
        if sides:
            gray[44, x + 20:x + 160] = 120
            gray[74, x + 20:x + 160] = 120
            gray[44:75, x + 20] = 120
            gray[44:75, x + 160] = 120
        elif i:
            gray[40:80, x] = 120
    return gray, lines


def test_short_rules_side_by_side_cut_a_strip_into_tabs():
    gray, lines = strip()
    out = rows.read(picture(gray), [], lines, W, H)
    assert len(roles(out, "strip")) == 1 and len(roles(out, "tab")) == 5


def test_the_sides_of_boxes_are_no_tabs():
    gray, lines = strip(sides=True)
    assert not roles(rows.read(picture(gray), [], lines, W, H), "tab")


def test_every_line_and_icon_lies_in_a_part():
    gray = np.full((H, W), 250, dtype=np.uint8)
    # the icon stands 45 px left of a word on its line: an icon (a mark in no part and far from every word is a speck)
    lines = [[100.0, 100.0, 300.0, 116.0], [100.0, 122.0, 260.0, 138.0], [700.0, 600.0, 900.0, 616.0], [565.0, 402.0, 700.0, 418.0]]
    for l in lines:
        gray[int(l[1]):int(l[3]), int(l[0]):int(l[2])] = 30
    gray[400:420, 500:520] = 30                                          # an icon alone
    parts = [{"kind": "card", "box": [80, 80, 320, 160], "p": 0.8}]
    marks = rows.icons(picture(gray), lines)
    assert any(tree.common(m, [500, 400, 520, 420]) > 0 for m in marks)
    assert rows.coverage(parts, lines, marks, W, H) < 1
    out = rows.read(picture(gray), parts, lines, W, H)
    assert rows.coverage(out, lines, marks, W, H) == 1.0
    assert roles(out, "icon") and (roles(out, "text") or roles(out, "button"))      # a drawn word is a filled box: it reads as a button
    assert not any(rows._cross(a["box"], b["box"]) for i, a in enumerate(out) for b in out[i + 1:])


def test_tiles_cover_the_picture_with_overlap():
    for w, h in ((2000, 1300), (2000, 900), (800, 2000)):
        ts = rows.tiles(w, h)
        assert 4 <= len(ts) <= 6
        grid = np.zeros((h, w), bool)
        for t in ts:
            grid[t[1]:t[3], t[0]:t[2]] = True
            assert t[2] - t[0] < w and t[3] - t[1] < h
        assert grid.all()


def test_a_box_cut_by_the_edge_of_its_tile_goes():
    image = Image.new("RGB", (2000, 1300))

    def find(im):
        if im.size == (2000, 1300):
            return [{"kind": "card", "box": [10, 10, 100, 100], "p": 0.5}]
        return [{"kind": "list-item", "box": [1, 1, 50, 40], "p": 0.4}, {"kind": "list-item", "box": [10, 10, im.size[0] - 1, 40], "p": 0.4}]
    out = rows.find_tiled(image, find)
    # the first box stays in the first tile only, the second only where the tile ends at the picture's right side
    assert len(out) == 1 + 1 + sum(t[2] == 2000 for t in rows.tiles(2000, 1300))
    small = Image.new("RGB", (1000, 700))
    assert rows.find_tiled(small, find) == find(small)


def test_nothing_in_nothing_out():
    gray = np.full((100, 100), 250, dtype=np.uint8)
    assert rows.read(picture(gray), [], [], 100, 100) == []


def test_a_table_is_one_group_with_a_kind_for_the_header_and_one_for_a_row_on_its_own_ground():
    gray, lines = table()
    gray[320:360, 100:1100] = 225                                   # the third row on another ground
    image = picture(gray)
    parts = rows.read(image, [], lines, W, H)
    found = rows.groups(parts, lines, rows.icons(image, lines), image)
    assert len(found) == 1
    g = found[0]
    assert g["axis"] == "down" and len(g["items"]) == 12
    kinds = sorted(g["kinds"], key=lambda k: -len(k["items"]))
    assert [len(k["items"]) for k in kinds] == [10, 1, 1]
    assert any(k["differs"].startswith("a header") for k in kinds[1:])
    assert any(k["differs"].startswith("own ground") for k in kinds[1:])
    usual = kinds[0]
    assert usual["example"] in usual["items"] and parts[usual["example"]]["box"][1] == min(parts[i]["box"][1] for i in usual["items"])


def test_a_line_of_one_and_of_four_lines_of_one_speaker_are_one_kind():
    gray = np.full((H, W), 10, dtype=np.uint8)
    lines, parts = [], []
    y = 100
    for n in (1, 4, 1, 2, 1):
        for i in range(n):
            gray[y + 22 * i:y + 22 * i + 14, 120:700] = 160
            lines.append([120.0, float(y + 22 * i), 700.0, float(y + 22 * i + 14)])
        parts.append({"kind": "message", "box": [100.0, y - 4.0, 900.0, y + 22.0 * n], "p": 0.6})
        y += 22 * n + 20
    image = picture(gray)
    found = rows.groups(parts, lines, [], image)
    assert len(found) == 1 and len(found[0]["items"]) == 5 and len(found[0]["kinds"]) == 1


def page_with_a_screen(inner_text=8):
    """An outer page with 16 px lines, and a framed screen in it whose lines are inner_text px high, with its own top bar."""
    gray = np.full((H, W), 245, dtype=np.uint8)
    lines = []

    def line(x, y, w, h, ink=40):
        gray[y:y + h, x:x + w] = ink
        lines.append([float(x), float(y), float(x + w), float(y + h)])
    for i in range(8):                                                # the outer page: a menu at the left
        line(30, 60 + 40 * i, 140, 16)
    for i in range(4):
        line(300 + 200 * i, 30, 120, 16)
    for i in range(10):                                               # the page goes on at the right of the screen
        line(1110, 150 + 60 * i, 80, 16)
    x0, y0, x1, y1 = 300, 150, 1100, 800                               # the frame: a ground of its own and an edge
    gray[y0:y1, x0:x1] = 200
    gray[y0, x0:x1] = gray[y1 - 1, x0:x1] = 90
    gray[y0:y1, x0] = gray[y0:y1, x1 - 1] = 90
    for i in range(5):                                                 # its own bar
        line(x0 + 20 + 120 * i, y0 + 12, 80, inner_text)
    for r in range(20):
        line(x0 + 40, y0 + 70 + r * (inner_text + 18), 500, inner_text)
    return gray, lines, [x0, y0, x1, y1]


def test_a_screen_in_the_picture_is_one_media_part_and_nothing_inside_it_is_a_part():
    gray, lines, frame = page_with_a_screen(8)
    image = picture(gray)
    found = rows.screens(image, lines)
    assert len(found) == 1 and overlap(found[0]["box"], frame) > 0.95 and "screen" in found[0]["reason"]
    inside = [{"kind": "list-item", "box": [frame[0] + 30, frame[1] + 60, frame[0] + 600, frame[1] + 100], "p": 0.8},
              {"kind": "top-bar", "box": [frame[0] + 5, frame[1] + 5, frame[2] - 5, frame[1] + 40], "p": 0.9}]
    tag = {"kind": "button-row", "box": [frame[2] - 60, frame[1] - 15, frame[2] + 40, frame[1] + 15], "p": 0.7}   # the page's tag over its edge
    out = rows.read(image, inside + [tag], lines, W, H)
    media = [p for p in out if p.get("role") == "screen"]
    assert len(media) == 1 and media[0]["kind"] == "media"
    assert not [p for p in out if p is not media[0] and tree.common(p["box"], frame) >= 0.86 * tree.area(p["box"])]
    assert any(p["box"] == tag["box"] for p in out)


def test_a_table_with_the_text_of_its_page_is_no_screen():
    gray, lines, frame = page_with_a_screen(16)
    assert rows.screens(picture(gray), lines) == []
