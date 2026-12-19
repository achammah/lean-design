"""Overlay rules: the entry of every rule of the subject, and each fact function on a hand-made screen with the fault and one without it."""
from engine.rules import overlays
from test_colour import E, SC, fact_shape, no_raise_on_empty, pick, shape, subject_ids

R = overlays.RULES


def test_entries_are_the_rules_of_the_subject():
    assert set(R) == subject_ids("dialogs-popovers-overlays.md")
    assert len(R) == 10


def test_shape_and_empty_screen():
    shape(R)
    no_raise_on_empty(R)
    assert {r for r, v in R.items() if v["seen"] != "still"} == {"DLG-9", "DLG-10"}


def test_dlg_1():
    dlg = E("dialog-1", "dialog", (200, 100, 1000, 700), level="organism")
    over = SC(E("table-1", "table", (0, 0, 1200, 800), level="organism"), dlg)
    f = R["DLG-1"]["facts"](over)
    assert pick(f, "Dialog covers").now == 47 and pick(f, "Lists or tables under").now == 1
    alone = R["DLG-1"]["facts"](SC(dlg))
    assert not [x for x in alone if x.says.startswith("Lists or tables")]


def test_dlg_2():
    d = E("dialog-1", "dialog", (0, 0, 400, 300), level="organism")
    bad = SC(d, E("dialog-1.title-1", "title", (10, 10, 100, 30), "Settings"))
    good = SC(d, E("dialog-1.title-1", "title", (10, 10, 200, 30), "Export report to PDF"), E("dialog-1.tab-1", "tab", (10, 40, 60, 60), "Info"))
    assert pick(R["DLG-2"]["facts"](bad), "Dialog title").now == 1
    fg = R["DLG-2"]["facts"](good)
    assert pick(fg, "Dialog title").now == 4 and pick(fg, "Tabs or sections").now == 1
    assert pick(R["DLG-2"]["facts"](SC(d)), "Dialog with no title").now == 0


def test_dlg_3():
    d = E("dialog-1", "dialog", (0, 0, 400, 300), level="organism")
    bad = SC(d, E("dialog-1.close-1", "close", (370, 5, 390, 25)), E("dialog-1.button-1", "button", (10, 20, 80, 40), "OK"),
             E("popover-1", "popover", (500, 0, 700, 100), level="organism"), E("popover-1.button-1", "button", (510, 60, 690, 90), "Close"))
    good = SC(d, E("dialog-1.button-1", "button", (10, 250, 80, 280), "OK"))
    fb = R["DLG-3"]["facts"](bad)
    assert pick(fb, "Fewest buttons").now == 0 and pick(fb, "Fewest buttons").holds is False and pick(fb, "Dialogs with a close").now == 1 and pick(fb, "Popovers").now == 1
    fg = R["DLG-3"]["facts"](good)
    assert pick(fg, "Fewest buttons").now == 1 and pick(fg, "Fewest buttons").holds is True and pick(fg, "Dialogs with a close").now == 0


def test_dlg_4():
    p = E("popover-1", "popover", (0, 0, 300, 400), level="organism")
    solid = lambda i: E("popover-1.button-%d" % i, "button", (10, 10 + i * 40, 290, 40 + i * 40), "Go", fill="#2255dd", parent="popover-1")
    bad = SC(p, solid(0), solid(1), *[E("popover-1.b-%d" % i, "body", (10, 100 + i * 12, 290, 110 + i * 12), "x", parent="popover-1") for i in range(60)])
    good = SC(p, solid(0), E("popover-1.a", "body", (10, 60, 290, 80), "a", parent="popover-1"), E("popover-1.b", "body", (10, 130, 290, 150), "b", parent="popover-1"))
    fb = R["DLG-4"]["facts"](bad)
    assert pick(fb, "Solid buttons").holds is False and pick(fb, "Parts in the panel").holds is False
    flat = SC(p, *[E("popover-1.r%d" % i, "body", (10, 10 + i * 30, 290, 30 + i * 30), "x", parent="popover-1") for i in range(5)])
    assert pick(R["DLG-4"]["facts"](flat), "Gap sizes").now == 1
    fg = R["DLG-4"]["facts"](good)
    assert pick(fg, "Solid buttons").holds is True and pick(fg, "Parts in the panel").holds is True and pick(fg, "Gap sizes").now == 2


def test_dlg_5():
    tabs = lambda n, rows: [E("t%d" % i, "tab", (i % (n // rows) * 70, (i // (n // rows)) * 30, i % (n // rows) * 70 + 60, (i // (n // rows)) * 30 + 26), "T", parent="tabs-1") for i in range(n)]
    bad = SC(*tabs(12, 2))
    good = SC(*tabs(5, 1))
    fb = R["DLG-5"]["facts"](bad)
    assert pick(fb, "Rows of tabs").now == 2 and pick(fb, "Tabs in the set").now == 12
    fg = R["DLG-5"]["facts"](good)
    assert pick(fg, "Rows of tabs").now == 1 and pick(fg, "Tabs in the set").now == 5


def test_dlg_6():
    a = E("dialog-1", "dialog", (100, 100, 700, 600), level="organism")
    b = E("dialog-2", "dialog", (200, 200, 500, 450), level="organism")
    fb = R["DLG-6"]["facts"](SC(a, b))
    assert pick(fb, "Dialogs open").now == 2 and pick(fb, "Dialogs standing over").holds is False and pick(fb, "Dialogs standing over").at == ["dialog-2"]
    assert pick(R["DLG-6"]["facts"](SC(a)), "Dialogs standing over").holds is True


def test_dlg_7():
    anchor = E("marker-1", "badge", (300, 300, 340, 320), "3")
    over = SC(anchor, E("popover-1", "popover", (290, 290, 560, 420), level="organism"))
    free = SC(anchor, E("popover-1", "popover", (350, 290, 620, 420), level="organism"))
    f = pick(R["DLG-7"]["facts"](over), "Most of another")
    assert f.now == 100 and f.holds is False and f.at[0] == "marker-1"
    assert pick(R["DLG-7"]["facts"](free), "Most of another").holds is True
    two = SC(E("popover-1", "popover", (0, 0, 200, 100), level="organism"), E("popover-2", "popover", (100, 50, 300, 150), level="organism"))
    assert pick(R["DLG-7"]["facts"](two), "Overlays that overlap").now == 1
    cut = SC(E("menu-1", "menu", (1200, 700, 1380, 850), level="organism"))
    assert pick(R["DLG-7"]["facts"](cut), "Overlays cut off").now == 1


def test_dlg_8():
    d = E("dialog-1", "dialog", (0, 0, 400, 300), level="organism")
    bad = SC(d, E("dialog-1.progress-bar-1", "progress-bar", (10, 100, 300, 110), parent="dialog-1"))
    good = SC(d, E("dialog-1.progress-bar-1", "progress-bar", (10, 100, 300, 110), parent="dialog-1"),
              E("dialog-1.button-1", "button", (310, 95, 390, 115), "Cancel", parent="dialog-1"), E("dialog-1.breadcrumb-1", "breadcrumb", (10, 10, 200, 30)))
    fb = R["DLG-8"]["facts"](bad)
    assert pick(fb, "Dialogs with no close").now == 1 and pick(fb, "Progress bars").now == 1 and pick(fb, "Trails").now == 0
    fg = R["DLG-8"]["facts"](good)
    assert pick(fg, "Dialogs with no close").now == 0 and pick(fg, "Progress bars").now == 0 and pick(fg, "Trails").now == 1


def test_fact_shape():
    fact_shape(R, [SC(E("dialog-1", "dialog", (0, 0, 400, 300), level="organism"), E("popover-1", "popover", (50, 50, 450, 350), level="organism"))])


def test_text_of_the_changes():
    from test_colour import text_shape
    text_shape(R)
