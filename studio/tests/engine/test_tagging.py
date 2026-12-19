import json
from pathlib import Path

from PIL import Image, ImageDraw

from engine import limits as lim, tagging
from engine.tagged import Screen

TAGGED = Path(__file__).resolve().parents[2] / "data" / "tagged"


def test_the_sender_tells_the_page_width():
    unit, sure, how = tagging.estimate_unit([], 2000, "desktop", page_width=1440)
    assert abs(unit - 2000 / 1440) < 1e-9 and sure == 1.0 and "1440" in how


def test_unit_is_guessed_from_text_sizes():
    words = [{"t": "Invoices", "box": [10 * i, 10, 10 * i + 40, 10 + 15 * 0.72 * 1.389]} for i in range(1, 12)]
    unit, sure, how = tagging.estimate_unit(words, 2000, "desktop")
    assert 0.5 <= unit <= 4 and 0 <= sure <= 1 and how
    assert tagging.estimate_unit([], 2000)[1] == 0.0            # no text: it says it does not know


def test_names_count_inside_the_holder_in_reading_order():
    n = tagging.Namer()
    assert n.name("", "table") == "table-1" and n.name("table-1", "list-item") == "table-1.list-item-1"
    assert n.name("table-1", "list-item") == "table-1.list-item-2" and n.name("", "table") == "table-2"
    assert n.name("table-1.list-item-2", "value") == "table-1.list-item-2.value-1"


def synthetic():
    picture = Image.new("RGB", (800, 500), "#f4f5f7")
    pen = ImageDraw.Draw(picture)
    pen.rectangle([40, 40, 760, 300], fill="white", outline="#dddddd")
    pen.text((60, 60), "Invoices", fill="#111111")
    parts = [{"id": 0, "k": "card", "name": "Card", "b": [40.0, 40.0, 760.0, 300.0], "p": 0.9, "set": None, "type": None, "level": "molecule",
              "parent": None, "layout": "", "layout_name": "", "ln": "",
              "atoms": [{"a": "title", "b": [60, 55, 130, 70], "i": [60, 55, 130, 70], "t": "Invoices", "p": 0.9}]}]
    words = [{"t": "Invoices", "c": 0.9, "box": [60, 55, 130, 70]}]
    layout = {"device": ("desktop", 0.9), "whole": ("screen", 0.9), "screen": [["p", "Invoices list", "", 0.8]],
              "frame": [["f", "Top bar", "", 0.8]], "arrangement": [["a", "One column", "", 0.8]]}
    return picture, parts, words, layout


def test_tag_a_synthetic_screen():
    picture, parts, words, layout = synthetic()
    s = tagging.tag(picture, parts, words, {"images": [], "signs": [], "boxes": []}, layout, page_width=800)
    assert s.unit == 1.0 and s.width == 800 and s.kind == "Invoices list"
    card = s.get("card-1")
    assert card and card.level == "molecule" and card.fill == "#ffffff" and card.border.endswith("1px")
    title = s.get("card-1.title-1")
    assert title and title.text == "Invoices" and title.ink.contrast > 10 and title.parent == "card-1"
    assert Screen.from_dict(s.as_dict()).get("card-1.title-1").text == "Invoices"      # the frozen shape survives JSON


def test_limits_have_one_shape():
    assert lim.limits("COLOR-6")["colorTextContrastNormal"] == (4.5, None)
    assert lim.limits("TYPE-5")["typoTextFloor"] == (12.0, None)
    assert lim.limit_text("COLOR-6", "colorTextContrastNormal") == "at least 4.5:1"
    assert lim.limit_info("COLOR-6")["colorTextContrastNormal"]["rel"] == "atLeast"


def test_the_tagged_screens_of_real_pictures_load():
    files = sorted(TAGGED.glob("*.json"))
    files = [f for f in files if not f.name.endswith(".meta.json")]
    if not files:
        return
    for f in files:
        s = Screen.from_dict(json.loads(f.read_text()))
        ids = [e.id for e in s.elements]
        assert len(ids) == len(set(ids)), f.name
        assert all(e.parent == "" or e.parent in ids for e in s.elements), f.name
        assert all(e.id.startswith(e.parent + ".") for e in s.elements if e.parent), f.name
