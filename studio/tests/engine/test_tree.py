"""The clean tree of boxes (engine/tree.py): each test is one fact of every screen."""
from engine import tree

W, H = 1000, 800


def box(kind, b, p=0.6, by="a"):
    return {"kind": kind, "box": b, "p": p, "by": by}


def crossing(parts):
    return [(a, b) for i, a in enumerate(parts) for b in parts[i + 1:]
            if 0.12 * min(tree.area(a["box"]), tree.area(b["box"])) < tree.common(a["box"], b["box"]) < 0.86 * min(tree.area(a["box"]), tree.area(b["box"]))]


def test_an_edge_moves_off_a_word():
    words = [[100, 100, 300, 120], [100, 130, 300, 150]]
    out = tree.clean([box("card", [80, 110, 320, 170])], words, W, H)
    assert len(out) == 1 and not tree.held(out[0]["box"], words)[1]


def test_two_boxes_of_one_part_are_one_and_agree_more():
    words = [[100, 100, 300, 120]]
    out = tree.clean([box("card", [90, 90, 320, 140], 0.5, "a"), box("list-item", [92, 91, 318, 139], 0.4, "b")], words, W, H)
    assert len(out) == 1 and out[0]["kind"] == "card" and out[0]["p"] > 0.6


def test_parts_are_nested_or_apart():
    words = [[60, 60, 200, 80], [60, 300, 200, 320], [400, 60, 560, 80]]
    out = tree.clean([box("card", [50, 50, 300, 340], 0.9), box("table", [250, 40, 700, 200], 0.6)], words, W, H)
    assert len(out) >= 2 and not crossing(out)


def test_repeated_rows_complete_each_other():
    words = [[40, 20 + 40 * i, 200, 34 + 40 * i] for i in range(10)]
    rows = [box("list-item", [20, 12 + 40 * i, 320, 46 + 40 * i], 0.5) for i in range(10) if i not in (3, 7)]
    out = tree.clean(rows, words, W, H)
    tops = sorted(round(p["box"][1]) for p in out if p["kind"] == "list-item")
    assert len(tops) == 10 and all(abs(t - (12 + 40 * i)) <= 2 for i, t in enumerate(tops))


def test_every_word_belongs_to_a_part():
    words = [[60, 60, 200, 80], [500, 600, 760, 620], [500, 626, 740, 646]]
    out = tree.clean([box("card", [50, 50, 300, 120], 0.9)], words, W, H)
    assert all(any(tree.common(p["box"], w) > 0.9 * tree.area(w) for p in out) for w in words)
    assert [p for p in out if p.get("by") == "words"]


def test_an_empty_box_needs_a_reason():
    assert tree.clean([box("top-bar", [0, 0, 900, 30], 0.4)], [[60, 60, 200, 80], [60, 90, 240, 110]], W, H)[0]["kind"] != "top-bar"
    assert tree.clean([box("image", [300, 300, 600, 600], 0.4)], [], W, H)[0]["kind"] == "image"


def test_twins_are_named_and_a_list_may_hold_a_list():
    parts = [box("top-bar", [0, 0, 1000, 60]), box("top-bar", [500, 5, 990, 55]), box("list", [0, 100, 400, 700]), box("list", [10, 200, 390, 400])]
    assert tree.twins(parts) == [(0, 1)]


def test_nothing_in_nothing_out():
    assert tree.clean([], [], W, H) == []
