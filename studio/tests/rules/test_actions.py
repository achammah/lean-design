"""Action rules: the entry of every rule of the subject, and each fact function on a hand-made screen with the fault and one without it."""
from engine.rules import actions
from test_colour import E, SC, fact_shape, no_raise_on_empty, pick, shape, subject_ids

R = actions.RULES


def test_entries_are_the_rules_of_the_subject():
    assert set(R) == subject_ids("action-model-and-affordances.md")
    assert len(R) == 17


def test_shape_and_empty_screen():
    shape(R)
    no_raise_on_empty(R)
    still = {r for r, v in R.items() if v["seen"] == "still"}
    assert still == {"AFFORD-%d" % i for i in range(2, 16)}


def test_afford_2():
    bad = SC(E("p", "body", (0, 0, 200, 10), "see", colour_="#333333"), E("l", "link", (0, 20, 60, 30), "View report", colour_="#333333"),
             E("b", "button", (0, 40, 60, 60), "Go", colour_="#333333"), E("s", "badge", (0, 70, 50, 90), "Open", fill="#eef", border="#99f 1px"))
    good = SC(E("p", "body", (0, 0, 200, 10), "see", colour_="#333333"), E("l", "link", (0, 20, 60, 30), "View report", colour_="#2255dd"),
              E("b", "button", (0, 40, 60, 60), "Go", fill="#2255dd"), E("s", "badge", (0, 70, 50, 90), "Open", colour_="#555555"))
    fb = R["AFFORD-2"]["facts"](bad)
    assert pick(fb, "Fewest signs").now == 0 and pick(fb, "Fewest signs").holds is False and "2 of 2 have none" in pick(fb, "Fewest signs").says and pick(fb, "Status marks").now == 1
    fg = R["AFFORD-2"]["facts"](good)
    assert pick(fg, "Fewest signs").now == 1 and pick(fg, "Fewest signs").holds is True and not [f for f in fg if f.says.startswith("Status marks")]


def test_afford_3():
    same = dict(colour_="#555555")
    bad = SC(E("b", "button", (0, 0, 60, 20), "Go", **same), E("t", "title", (0, 30, 60, 50), "Head", **same),
             E("d", "button", (0, 60, 60, 80), "Off", state="disabled", **same))
    good = SC(E("b", "button", (0, 0, 60, 20), "Go", fill="#2255dd", radius=6, colour_="#ffffff", ground="#2255dd"),
              E("t", "title", (0, 30, 60, 50), "Head", weight=700, size=20, colour_="#111111"),
              E("d", "button", (0, 60, 60, 80), "Off", state="disabled", colour_="#bbbbbb"))
    fb = pick(R["AFFORD-3"]["facts"](bad), "Fewest differences")
    assert fb.now == 0 and fb.holds is False
    fg = pick(R["AFFORD-3"]["facts"](good), "Fewest differences")
    assert fg.now >= 1 and fg.holds is True
    dis = pick(R["AFFORD-3"]["facts"](good), "Disabled text strength")
    assert dis.now < 50 and dis.limit == "about 50 %"


def test_afford_4():
    bad = SC(E("t1", "tab", (0, 0, 50, 20), "A", parent="tabs-1"), E("t2", "tab", (60, 0, 110, 20), "B", parent="tabs-1"))
    good = SC(E("t1", "tab", (0, 0, 50, 20), "A", parent="tabs-1", state="active"), E("t2", "tab", (60, 0, 110, 20), "B", parent="tabs-1"))
    assert pick(R["AFFORD-4"]["facts"](bad), "Sets of tabs").now == 1
    assert pick(R["AFFORD-4"]["facts"](good), "Sets of tabs").now == 0


def test_afford_5():
    bad = SC(E("p", "play", (0, 0, 30, 30), parent="player-1"))
    good = SC(E("p", "play", (0, 0, 30, 30), parent="player-1"), E("l", "label", (40, 0, 90, 20), "Paused", parent="player-1"))
    assert pick(R["AFFORD-5"]["facts"](bad), "Flip buttons").now == 1
    assert pick(R["AFFORD-5"]["facts"](good), "Flip buttons").now == 0
    assert R["AFFORD-5"]["facts"](SC(E("b", "button", (0, 0, 9, 9), "x"))) == []


def test_afford_6_desktop_and_phone():
    small = lambda: SC(E("a", "icon-button", (0, 0, 20, 20)), E("b", "icon-button", (24, 0, 44, 20)))
    f = R["AFFORD-6"]["facts"](small())
    assert pick(f, "Smallest control").holds is False and pick(f, "Smallest control").now == 20
    assert pick(f, "Smallest control").at == ["a", "b"]
    assert pick(f, "Tightest gap").now == 4 and pick(f, "Tightest gap").holds is False
    ok = SC(E("a", "icon-button", (0, 0, 33, 33)), E("b", "icon-button", (45, 0, 78, 33)))
    g = R["AFFORD-6"]["facts"](ok)
    assert pick(g, "Smallest control").holds is True and pick(g, "Smallest control").at == [] and pick(g, "Tightest gap").holds is True
    ph = SC(E("a", "icon-button", (0, 0, 33, 33)), device="phone")
    assert pick(R["AFFORD-6"]["facts"](ph), "Smallest control").holds is False
    one_px = SC(E("a", "icon-button", (0, 0, 31, 31)))
    assert pick(R["AFFORD-6"]["facts"](one_px), "Smallest control").holds is True


def test_afford_6_opposite_acts():
    s = SC(E("a", "button-primary", (0, 0, 80, 36), "Accept", fill="#2255dd"), E("b", "button", (84, 0, 160, 36), "Deny"))
    f = pick(R["AFFORD-6"]["facts"](s), "Gap between a solid")
    assert f.holds is None and f.now == 4 and "if the acts are opposite" in f.says and f.at == ["a", "b"]


def test_afford_8():
    bad = SC(E("k", "button-primary", (0, 0, 200, 44), "Keep my plan", fill="#2255dd", parent="row-1"),
             E("c", "link", (0, 50, 80, 62), "Cancel anyway", colour_="#bbbbbb", parent="row-1"))
    good = SC(E("k", "button", (0, 0, 120, 40), "Keep my plan", fill="#2255dd", parent="row-1"),
              E("c", "button", (130, 0, 250, 40), "Cancel my plan", fill="#2255dd", parent="row-1"))
    fb = R["AFFORD-8"]["facts"](bad)
    assert pick(fb, "Choices").now == 1 and pick(fb, "Link is").now < 15
    assert R["AFFORD-8"]["facts"](good) == []


def test_afford_9():
    bad = SC(*[E("i%d" % i, "icon-button", (i * 40, 0, i * 40 + 30, 30)) for i in range(4)],
             E("b", "button", (0, 50, 300, 80), "Remove this item from this photograph now"), E("c", "button", (0, 90, 40, 110), "OK"))
    good = SC(E("i", "icon-button", (0, 0, 30, 30), "Share"), E("b", "button", (0, 50, 100, 80), "Delete file"))
    fb = R["AFFORD-9"]["facts"](bad)
    assert pick(fb, "Icon-only").now == 4 and pick(fb, "Longest button label").holds is False and pick(fb, "Buttons with a one word").now == 1
    fg = R["AFFORD-9"]["facts"](good)
    assert pick(fg, "Icon-only").now == 0 and pick(fg, "Longest button label").holds is True


def test_afford_10():
    solid = lambda i, c: E("b%d" % i, "button", (i * 90, 0, i * 90 + 80, 36), "Act", fill=c, radius=6, colour_="#ffffff")
    bad = SC(solid(0, "#dd2222"), solid(1, "#2255dd"), solid(2, "#22aa44"))
    good = SC(solid(0, "#2255dd"), E("b1", "button", (90, 0, 170, 36), "Edit", border="#2255dd 1px", radius=6, colour_="#2255dd"))
    fb = R["AFFORD-10"]["facts"](bad)
    assert pick(fb, "Solid buttons").now == 3 and pick(fb, "Solid buttons").holds is False
    assert pick(fb, "Button looks").now == 3 and pick(fb, "Quieter buttons").now == 0
    fg = R["AFFORD-10"]["facts"](good)
    assert pick(fg, "Solid buttons").holds is True and pick(fg, "Quieter buttons").holds is True and pick(fg, "Button heights").holds is False


def test_afford_10_height_scale():
    s = SC(E("a", "button", (0, 0, 80, 40), "A"), E("b", "button", (90, 0, 170, 52), "B"))
    f = pick(R["AFFORD-10"]["facts"](s), "Button heights")
    assert f.holds is False and f.at == ["b"]
    assert pick(R["AFFORD-10"]["facts"](SC(E("a", "button", (0, 0, 80, 40), "A"))), "Button heights").holds is True


def test_afford_11():
    bad = SC(E("p", "popover", (0, 0, 200, 100)), E("p.b", "button", (10, 60, 190, 90), "Close"))
    good = SC(E("p", "popover", (0, 0, 200, 100)), E("p.t", "body", (10, 10, 190, 30), "Only text"))
    assert pick(R["AFFORD-11"]["facts"](bad), "Popovers").now == 1
    assert pick(R["AFFORD-11"]["facts"](good), "Popovers").now == 0


def _rows(with_buttons):
    out = []
    for i in range(3):
        out.append(E("list-1.item-%d" % i, "list-item", (0, i * 40, 400, i * 40 + 36), like="list-1.item", level="molecule"))
        if with_buttons:
            out.append(E("list-1.item-%d.button-1" % i, "icon-button", (360, i * 40, 390, i * 40 + 30), parent="list-1.item-%d" % i))
    return out


def test_afford_12():
    assert pick(R["AFFORD-12"]["facts"](SC(*_rows(True))), "Items with their own").now == 3
    assert pick(R["AFFORD-12"]["facts"](SC(*_rows(False))), "Items with their own").now == 0


def test_afford_13():
    menu = [E("menu-1", "menu", (0, 0, 100, 100), level="organism"), E("menu-1.item-1", "body", (0, 0, 90, 20), "Rename", parent="menu-1")]
    bare = R["AFFORD-13"]["facts"](SC(*_rows(True), *menu))
    assert pick(bare, "Menus with no divider").now == 1 and pick(bare, "Items with").now == 3
    ok = R["AFFORD-13"]["facts"](SC(*menu, E("menu-1.divider-1", "divider", (0, 30, 100, 31), parent="menu-1")))
    assert pick(ok, "Menus with no divider").now == 0


def test_afford_14():
    f = R["AFFORD-14"]["facts"](SC(E("i", "input", (0, 0, 100, 30)), E("s", "select", (0, 40, 100, 70))))
    assert f[0].now == 1 and "lists or pickers: 1" in f[0].says


def test_afford_15():
    bad = SC(E("b", "button", (0, 900, 100, 940), "Next"))
    f = R["AFFORD-15"]["facts"](bad)
    assert pick(f, "Close marks").now == 0 and pick(f, "Buttons that start below").now == 1
    good = SC(E("x", "close", (0, 0, 20, 20)), E("c", "breadcrumb", (30, 0, 200, 20), level="molecule"))
    g = R["AFFORD-15"]["facts"](good)
    assert pick(g, "Close marks").now == 2 and not [x for x in g if x.says.startswith("Buttons that start")]


def test_fact_shape():
    s = SC(E("a", "icon-button", (0, 0, 20, 20)), E("b", "button", (24, 0, 64, 30), "Go", fill="#2255dd"), E("t", "tab", (0, 40, 30, 60)))
    fact_shape(R, [s])


def test_text_of_the_changes():
    from test_colour import text_shape
    text_shape(R)


def test_afford_10_names_the_main_button_and_leaves_it_out_of_the_offenders():
    from engine.rules import actions as A
    from engine.tagged import Element, Ink, Screen
    def b(id, kind, box, fill, parent=""):
        return Element(id=id, kind=kind, name=kind, level="atom", box=box, parent=parent, text="Go", fill=fill, ink=Ink(size=14, colour="#ffffff", contrast=7))
    row = Element(id="row", kind="button-row", name="row", level="molecule", box=(0, 0, 400, 40))
    s = Screen(width=1000, height=800, elements=[row, b("a", "button", (0, 0, 80, 40), "#2255dd", "row"), b("p", "button-primary", (100, 0, 180, 40), "#2255dd", "row"), b("c", "button", (200, 0, 280, 40), "#dd2222", "row")])
    f = [x for x in A.facts_afford_10(s) if x.says.startswith("Solid buttons")][0]
    assert f.main == ["p"] and "p" not in f.at and set(f.at) == {"a", "c"}


def test_afford_10_main_is_never_one_of_a_set_of_identical_row_buttons():
    from engine.rules import actions as A
    from engine.tagged import Element, Ink, Screen
    def b(id, text, box, fill):
        return Element(id=id, kind="button", name="button", level="atom", box=box, text=text, fill=fill, ink=Ink(size=14, colour="#ffffff", ground="#ffffff", contrast=7))
    rows = [b("table-1.list-item-%d.button-1" % i, "Checkout", (0, 50 * i, 80, 50 * i + 30), "#c7025c") for i in range(4)]
    s = Screen(width=1000, height=800, elements=rows + [b("bar.button-1", "Create New", (500, 0, 600, 30), "#91bfc9")])
    f = [x for x in A.facts_afford_10(s) if x.says.startswith("Solid")][0]
    assert f.main == ["bar.button-1"] and len(f.at) == 4


def test_afford_10_a_pale_tint_is_no_solid_fill():
    from engine.rules import actions as A
    from engine.tagged import Element, Ink, Screen
    def b(id, fill, colour):
        return Element(id=id, kind="button", name="button", level="atom", box=(0, 0, 80, 30), text="Go", fill=fill, border="#c6323c 2px", ink=Ink(size=14, colour=colour, ground="#ffffff", contrast=5))
    s = Screen(width=1000, height=800, elements=[b("cancel", "#f8ccd2", "#c6323c"), b("save", "#f8e3e3", "#222222"), b("ok", "#2255dd", "#ffffff")])
    f = [x for x in A.facts_afford_10(s) if x.says.startswith("Solid")][0]
    assert f.now == 1 and f.main == ["ok"]
