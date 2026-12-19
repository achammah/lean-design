"""Tests of consolidate: sentence case, clean names of parts, style changes, and the names and colour targets of kept buttons."""
import re
from types import SimpleNamespace

from engine import consolidate
from engine.tagged import Element, Ink, Screen


def test_sentence_case_leaves_symbols_out_keeps_names_and_skips_non_words():
    assert consolidate.core_words("• My Inbox") == "My Inbox" and consolidate.sentence_case("• My Inbox") == "My inbox"
    assert consolidate.sentence_case("Create New -") == "Create new"
    assert consolidate.sentence_case("• Used SendMessage") == "Used SendMessage"            # a capital inside a word: a name
    assert consolidate.sentence_case("Open iPhone Settings") == "Open iPhone settings"
    assert not consolidate.is_words("E AIL") and consolidate.is_words("All") and consolidate.is_words("A new idea")




def test_a_fragment_read_from_a_picture_is_no_name():
    for bad in ("ops", "O bot", "SEND abc ttttt", "x ops: K7 (Draft versio"):
        assert consolidate.clean_name(bad) == "", bad
    for good in ("Save", "Previous", "Later This Week", "bypass permissions on", "MISSIONS"):
        assert consolidate.clean_name(good) == good, good


def test_a_bold_text_changes_its_weight_a_coloured_one_its_colour_a_plain_grey_one_nothing():
    grey = "#989ca6"
    mk = lambda w, c: SimpleNamespace(ink=SimpleNamespace(weight=w, colour=c))
    assert consolidate.style_change(mk(400, "#d33f49"), grey) == (None, grey)
    assert consolidate.style_change(mk(700, "#989ca6"), grey) == (400, None)
    assert consolidate.style_change(mk(700, "#d33f49"), grey) == (400, grey)
    assert consolidate.style_change(mk(400, "#989ca6"), grey) is None


def screen_of(buttons):
    s = Screen(width=1000, height=600, unit=1.0)
    s.sure = {}
    s.elements = [Element(id="bar", kind="button-row", name="Button row", level="molecule", box=(0, 500, 400, 540))]
    for k, (kind, fill, text) in enumerate(buttons, 1):
        s.elements.append(Element(id="bar.b%d" % k, kind=kind, name="Button", level="atom", box=(10 + 110 * k, 505, 100 + 110 * k, 535), parent="bar", text=text,
                                  ink=Ink(size=14), fill=fill))
    return s


def test_the_main_button_has_a_reason_or_the_engine_cannot_tell():
    one = screen_of([("button-primary", "#111111", "Save"), ("button", "#222222", "Send")])
    assert "main button of a row" in consolidate.main_reason(one, "bar.b1", ["bar.b1", "bar.b2"])
    tie = screen_of([("button", "#222222", "Save"), ("button", "#222222", "Send")])
    assert consolidate.main_reason(tie, "bar.b1", ["bar.b1", "bar.b2"]) is None
    two = screen_of([("button-primary", "#111111", "Save"), ("button-primary", "#222222", "Send")])
    assert consolidate.main_reason(two, "bar.b1", ["bar.b1", "bar.b2"]) is None
    strongest = screen_of([("button", "#111111", "Save"), ("button", "#999999", "Send")])
    assert "strongest fill" in consolidate.main_reason(strongest, "bar.b1", ["bar.b1", "bar.b2"])


# ---------------------------------------------------------------- the crowded rows name the texts to take out; the outline is computed
def test_the_texts_to_take_out_come_by_one_rule_and_a_part_with_no_order_gives_none():
    s = Screen(width=1000, height=600, unit=1.0)
    s.elements = [Element(id="p", kind="panel", name="Panel", level="organism", box=(0, 0, 500, 500))]
    sizes = [(14, 9.0), (10, 9.0), (10, 3.0), (12, 5.0)]
    for k, (size, contrast) in enumerate(sizes, 1):
        s.elements.append(Element(id="p.t%d" % k, kind="label", name="Label", level="atom", box=(10, 20 * k, 90, 20 * k + 12), parent="p", text="Word%d" % k,
                                  ink=Ink(size=size, colour="#222222", ground="#ffffff", contrast=contrast)))
    order = [t.id for t in consolidate.cut_order(s, s.get("p"))]
    assert order == ["p.t3", "p.t2", "p.t4", "p.t1"]                       # smallest first, then the palest
    for t in s.elements[1:]:
        t.ink = Ink(size=12, colour="#222222", ground="#ffffff", contrast=7.0)
    assert consolidate.cut_order(s, s.get("p")) == []                      # one size and one contrast: nothing orders them


def test_the_outline_keeps_the_fill_colour_when_it_reaches_3_to_1_else_the_text_colour():
    s = screen_of([("button", "#1a56db", "Save"), ("button", "#e8e8e8", "Send")])
    s.elements.append(Element(id="t", kind="body", name="Body", level="atom", box=(0, 0, 50, 12), text="Hello world", ink=Ink(size=14, colour="#202020", ground="#ffffff", contrast=16.0)))
    assert consolidate.outline_of(s, s.get("bar.b1")) == "no fill, 1 px line and label in #1a56db"
    assert consolidate.outline_of(s, s.get("bar.b2")) == "no fill, 1 px line and label in #202020"


def test_a_kept_button_with_no_words_is_named_by_kind_and_place():
    s = screen_of([("button", "#111111", "")])
    s.elements[1].box = (900, 560, 990, 590)
    assert consolidate.place_words(s, s.get("bar.b1")) == "at the bottom right"
    assert consolidate.main_words(s, ["bar.b1"]) == "the button at the bottom right"


def test_two_kept_texts_never_get_the_same_name():
    s = Screen(width=1000, height=600, unit=1.0)
    s.elements = [Element(id="m", kind="message", name="Message", level="molecule", box=(0, 0, 400, 80))]
    for k in (1, 2):
        s.elements.append(Element(id="m.t%d" % k, kind="body", name="Body", level="atom", box=(10, 10 + 30 * k - 30, 200, 30 * k), parent="m", text="",
                                  ink=Ink(size=12, colour="#222222", ground="#ffffff", contrast=9.0)))
    said = consolidate.main_words(s, ["m.t1", "m.t2"])
    first, second = said.split(" and ")
    assert first != second and "1st" in first and "2nd" in second


def test_in_one_change_no_two_rows_share_a_name_changed_or_kept():
    s = Screen(width=1000, height=800, unit=1.0)
    s.elements = [Element(id="table-1", kind="table", name="Table", level="organism", box=(0, 0, 900, 600))]
    for k in range(1, 6):
        row = Element(id="table-1.list-item-%d" % k, kind="list-item", name="List item", level="molecule", box=(0, 100 * k - 90, 900, 100 * k), parent="table-1")
        s.elements.append(row)
        s.elements.append(Element(id=row.id + ".button-1", kind="button", name="Button", level="atom", box=(700, 100 * k - 70, 800, 100 * k - 30), parent=row.id, text="Checkout",
                                  ink=Ink(size=14), fill="#c026d3"))
    s.sure = {e.id: True for e in s.elements if e.level == "atom"}
    changed = ["table-1.list-item-%d.button-1" % k for k in (2, 3, 4, 5)]
    kept = ["table-1.list-item-1.button-1"]
    rows, held = consolidate.parts_of(s, changed, kept), consolidate.parts_of(s, kept, changed)
    names = [q["name"] for q in rows + held]
    assert len(names) == 5 and len(set(names)) == 5, names
    assert all(re.fullmatch(r"Checkout, row \d of the table", n) for n in names), names             # each told by its row, no "(1 of 4)"
    assert held[0]["name"] == "Checkout, row 1 of the table" and rows[0]["name"] == "Checkout, row 2 of the table"


def test_a_table_of_nine_rows_names_its_buttons_by_their_row():
    s = Screen(width=1000, height=1000, unit=1.0)
    s.elements = [Element(id="table-1", kind="table", name="Table", level="organism", box=(0, 0, 900, 900))]
    for k in range(1, 10):
        row = Element(id="table-1.list-item-%d" % k, kind="list-item", name="List item", level="molecule", box=(0, 100 * k - 90, 900, 100 * k), parent="table-1")
        block = Element(id=row.id + ".text-block-1", kind="text-block", name="Text block", level="molecule", box=(600, 100 * k - 80, 880, 100 * k - 10), parent=row.id)
        s.elements += [row, block]
        if k in (2, 4, 8, 9):
            s.elements.append(Element(id=block.id + ".button-1", kind="button", name="Button", level="atom", box=(700, 100 * k - 60, 800, 100 * k - 30), parent=block.id,
                                      text="Checkout", ink=Ink(size=14), fill="#c026d3"))
    s.sure = {e.id: True for e in s.elements if e.level == "atom"}
    ids = [e.id for e in s.elements if e.kind == "button"]
    names = [q["name"] for q in consolidate.parts_of(s, ids)]
    assert names == ["Checkout, row %d of the table" % k for k in (2, 4, 8, 9)], names


def test_two_buttons_in_one_row_are_told_by_their_order_in_it():
    s = Screen(width=1000, height=1000, unit=1.0)
    s.elements = [Element(id="table-1", kind="table", name="Table", level="organism", box=(0, 0, 900, 300))]
    for k in (1, 2, 3):
        s.elements.append(Element(id="table-1.list-item-%d" % k, kind="list-item", name="List item", level="molecule", box=(0, 100 * k - 90, 900, 100 * k), parent="table-1"))
    for j, x in enumerate((600, 750), 1):
        s.elements.append(Element(id="table-1.list-item-2.button-%d" % j, kind="button", name="Button", level="atom", box=(x, 130, x + 100, 160), parent="table-1.list-item-2",
                                  text="Edit", ink=Ink(size=14)))
    s.sure = {e.id: True for e in s.elements if e.level == "atom"}
    names = [q["name"] for q in consolidate.parts_of(s, ["table-1.list-item-2.button-1", "table-1.list-item-2.button-2"])]
    assert names == ["Edit, row 2 of the table, 1st button", "Edit, row 2 of the table, 2nd button"]


def filled_button_screen():
    s = Screen(width=1000, height=600, unit=1.0)
    s.elements = [Element(id="bar", kind="button-row", name="Button row", level="molecule", box=(0, 500, 400, 540), fill="#ffffff"),
                  Element(id="bar.save", kind="button", name="Button", level="atom", box=(10, 505, 110, 535), parent="bar", text="Save", fill="#7a1f2b",
                          ink=Ink(size=14, colour="#c9a0a8", ground="#7a1f2b", contrast=3.1))]
    s.sure = {"bar.save": True}
    return s


def change(ask, rule, target, measure, want=None):
    row = {"part": "bar.save", "name": "Save", "kind": "button", "measure": measure, "value": 3.1, "unit": ":1", "target": dict(target)}
    return {"ask": ask, "rule": {"id": rule}, "figure": {"now": 3.1, "want": want}, "evidence": [row]}


def test_a_part_that_two_sure_changes_recolour_gets_one_colour_target():
    s = filled_button_screen()
    outline = change("AFFORD-10.one", "AFFORD-10", {"kind": "outline", "value": "no fill, 1 px line and label in #181619"}, "fill")
    contrast = change("COLOR-6.floor", "COLOR-6", {"kind": "colour", "value": "#ac5c68", "reaches": 4.55}, "contrast", (4.5, None))
    consolidate.one_colour_per_part(s, [outline, contrast])
    first, second = outline["evidence"][0]["target"]["value"], contrast["evidence"][0]["target"]["value"]
    assert consolidate.HEX.search(first).group(0) == consolidate.HEX.search(second).group(0) == "#181619"        # the label is dark on the white behind it: it already meets 4.5:1
    assert contrast["evidence"][0]["target"]["reaches"] >= 4.5
    # the earlier colour fails the later rule on the new ground: one nearby colour of the same hue meets both
    outline = change("AFFORD-10.one", "AFFORD-10", {"kind": "outline", "value": "no fill, 1 px line and label in #b0b0b0"}, "fill")
    contrast = change("COLOR-6.floor", "COLOR-6", {"kind": "colour", "value": "#ac5c68", "reaches": 4.55}, "contrast", (4.5, None))
    consolidate.one_colour_per_part(s, [outline, contrast])
    one = consolidate.HEX.search(outline["evidence"][0]["target"]["value"]).group(0)
    assert one == consolidate.HEX.search(contrast["evidence"][0]["target"]["value"]).group(0) and one != "#b0b0b0"
    assert consolidate.contrast_of(consolidate._rgb(one), consolidate._rgb("#ffffff")) >= 4.5
    assert outline["evidence"][0]["target"]["value"].startswith("no fill, 1 px line and label in ")


def test_a_part_with_one_colour_change_keeps_its_target():
    s = filled_button_screen()
    only = change("COLOR-6.floor", "COLOR-6", {"kind": "colour", "value": "#ac5c68", "reaches": 4.55}, "contrast", (4.5, None))
    consolidate.one_colour_per_part(s, [only])
    assert only["evidence"][0]["target"]["value"] == "#ac5c68"
