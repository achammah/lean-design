"""Empty state rules: the entry of every rule of the subject, and each fact function on a hand-made screen with the fault and one without it."""
from engine.rules import empty
from test_colour import E, SC, fact_shape, no_raise_on_empty, pick, shape, subject_ids

R = empty.RULES


def test_entries_are_the_rules_of_the_subject():
    assert set(R) == subject_ids("empty-states-and-onboarding.md")
    assert len(R) == 5


def test_shape_and_empty_screen():
    shape(R)
    no_raise_on_empty(R)
    assert {r for r, v in R.items() if v["seen"] != "still"} == {"EMPTY-3", "EMPTY-4"}


def test_empty_1():
    es = E("empty-state-1", "empty-state", (100, 200, 700, 500), level="molecule", parent="page")
    bad = SC(E("filter-bar-1", "filter-bar", (100, 100, 700, 140), level="molecule", parent="page"), es,
             E("empty-state-1.body-1", "body", (200, 300, 600, 320), "No contacts found.", parent="empty-state-1"))
    good = SC(es, E("empty-state-1.illustration-1", "illustration", (350, 210, 450, 290), parent="empty-state-1"),
              E("empty-state-1.title-1", "title", (200, 300, 600, 320), "Add a new contact", parent="empty-state-1"),
              E("empty-state-1.button-1", "button-primary", (330, 340, 470, 376), "Add contact", parent="empty-state-1"))
    fb = R["EMPTY-1"]["facts"](bad)
    assert pick(fb, "Pictures in").now == 0 and pick(fb, "Buttons in the empty view").now == 0 and pick(fb, "Filters, search").now == 1
    fg = R["EMPTY-1"]["facts"](good)
    assert pick(fg, "Pictures in").now == 1 and pick(fg, "Buttons in the empty view").now == 1 and pick(fg, "Filters, search").now == 0
    assert R["EMPTY-1"]["facts"](SC(E("b", "button", (0, 0, 9, 9), "x"))) == []


def test_empty_2():
    bad = SC(E("i", "input", (0, 0, 300, 30), parent="f"),
             E("h", "hint", (0, 40, 300, 54), "Use field:value pairs. Join them with AND or OR. Wrap a phrase in quotes.", parent="g"))
    good = SC(E("i", "input", (0, 0, 300, 30), parent="f"), E("h", "hint", (0, 40, 300, 54), "Try status:open", parent="f"))
    fb = R["EMPTY-2"]["facts"](bad)
    assert pick(fb, "Most sentences").holds is False and pick(fb, "Controls with a hint").now == 0
    fg = R["EMPTY-2"]["facts"](good)
    assert pick(fg, "Most sentences").holds is True and pick(fg, "Controls with a hint").now == 1


def test_empty_5():
    d = E("dialog-1", "dialog", (0, 0, 400, 300), level="organism")
    bare = SC(d, E("dialog-1.button-1", "button", (10, 250, 100, 280), "Allow", parent="dialog-1"))
    said = SC(d, E("dialog-1.body-1", "body", (10, 20, 390, 60), "We use the camera to scan your receipt.", parent="dialog-1"),
              E("dialog-1.button-1", "button", (10, 250, 100, 280), "Allow", parent="dialog-1"))
    assert pick(R["EMPTY-5"]["facts"](bare), "Words of explanation").now == 0
    assert pick(R["EMPTY-5"]["facts"](said), "Words of explanation").now == 8


def test_fact_shape():
    fact_shape(R, [SC(E("empty-state-1", "empty-state", (0, 0, 100, 100), level="molecule"), E("h", "hint", (0, 0, 9, 9), "a"))])


def test_text_of_the_changes():
    from test_colour import text_shape
    text_shape(R)
