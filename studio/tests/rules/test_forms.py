"""Form rules: the entry of every rule of the subject, and each fact function on a hand-made screen with the fault and one without it."""
from engine.rules import forms
from test_colour import E, SC, fact_shape, no_raise_on_empty, pick, shape, subject_ids

R = forms.RULES


def test_entries_are_the_rules_of_the_subject():
    assert set(R) == subject_ids("forms-and-controls.md")
    assert len(R) == 17


def test_shape_and_empty_screen():
    shape(R)
    no_raise_on_empty(R)
    assert {r for r, v in R.items() if v["seen"] != "still"} == {"FORM-10", "FORM-11", "FORM-16"}


def test_form_1():
    bad = SC(E("l1", "label", (0, 0, 80, 14), "Street", parent="g1"), E("i1", "input", (0, 16, 200, 40), parent="g1"),
             E("l2", "label", (0, 60, 80, 74), "Street", parent="g2"), E("i2", "input", (0, 76, 200, 100), parent="g2"))
    good = SC(E("l1", "label", (0, 0, 80, 14), "Email", parent="g1"), E("i1", "input", (0, 16, 200, 40), parent="g1"))
    fb = R["FORM-1"]["facts"](bad)
    assert pick(fb, "Fields in the form").now == 2 and pick(fb, "Labels that appear more").now == 2
    assert pick(R["FORM-1"]["facts"](good), "Labels that appear more").now == 0


def test_form_2():
    code = SC(*[E("i%d" % i, "input", (i * 50, 0, i * 50 + 40, 44)) for i in range(4)])
    f = R["FORM-2"]["facts"](code)
    assert pick(f, "Rows of one-sign").now == 1 and "longest of 4" in pick(f, "Rows of one-sign").says and pick(f, "Single free").now == 0
    name = SC(E("n", "input", (0, 0, 300, 40)))
    g = R["FORM-2"]["facts"](name)
    assert pick(g, "Single free").now == 1 and not [x for x in g if x.says.startswith("Rows")]


def test_form_3():
    bad = SC(E("e1", "error", (0, 0, 100, 14), "Invalid name"))
    good = SC(E("e1", "error", (0, 0, 300, 14), "Enter a phone number with 10 digits, for example 0612345678"))
    assert pick(R["FORM-3"]["facts"](bad), "Error messages").now == 2
    assert pick(R["FORM-3"]["facts"](good), "Error messages").now > 6


def _field(label_size, hint_size, hint_inside=False):
    box = (0, 20, 300, 50)
    hint = (10, 25, 200, 40) if hint_inside else (0, 54, 200, 66)
    return SC(E("f.label-1", "label", (0, 0, 80, 16), "Phone", size=label_size, parent="f"), E("f.input-1", "input", box, parent="f"),
              E("f.hint-1", "hint", hint, "e.g. 0612345678", size=hint_size, parent="f"))


def test_form_4():
    bad = R["FORM-4"]["facts"](_field(14, 14, True))
    assert pick(bad, "Hint is smaller").holds is False and pick(bad, "Hints drawn inside").now == 1
    good = R["FORM-4"]["facts"](_field(14, 11))
    assert pick(good, "Hint is smaller").holds is True and pick(good, "Fields with no label").now == 0
    assert not [x for x in good if x.says.startswith("Hints drawn")]
    only_placeholder = SC(E("i", "input", (0, 0, 300, 30)))
    assert pick(R["FORM-4"]["facts"](only_placeholder), "Fields with no label").now == 1
    half_px = R["FORM-4"]["facts"](_field(14, 11.4))
    assert pick(half_px, "Hint is smaller").holds is True


def test_form_5():
    bad = SC(E("s1", "switch", (0, 0, 40, 20), state="active"), E("s2", "switch", (0, 30, 40, 50), state="active"))
    good = SC(E("s1", "switch", (0, 0, 40, 20)), E("c", "checkbox", (0, 30, 20, 50)))
    assert pick(R["FORM-5"]["facts"](bad), "Switches").now == 2
    assert pick(R["FORM-5"]["facts"](good), "Switches").now == 0


def test_form_6():
    bad = SC(E("i", "input", (0, 0, 300, 30)))
    good = SC(E("i", "input", (0, 0, 300, 30)), E("m", "progress-bar", (0, 36, 300, 42)))
    assert pick(R["FORM-6"]["facts"](bad), "Fields with a meter").now == 0
    assert pick(R["FORM-6"]["facts"](good), "Fields with a meter").now == 1


def test_form_7():
    bad = SC(E("r", "radio", (0, 0, 16, 16), radius=2), E("c", "checkbox", (0, 30, 16, 46), radius=8),
             E("l1", "label", (0, 60, 80, 74), "Name *"), E("l2", "label", (0, 80, 80, 94), "Phone (optional)"))
    good = SC(E("r", "radio", (0, 0, 16, 16), radius=8), E("c", "checkbox", (0, 30, 16, 46), radius=3),
              E("l1", "label", (0, 60, 80, 74), "Name"), E("l2", "label", (0, 80, 80, 94), "Phone (optional)"))
    fb = R["FORM-7"]["facts"](bad)
    assert pick(fb, "Radios drawn square").now == 2 and pick(fb, "Ways of marking").now == 2
    fg = R["FORM-7"]["facts"](good)
    assert pick(fg, "Radios drawn square").now == 0 and pick(fg, "Ways of marking").now == 1


def test_form_8():
    radios = SC(*[E("r%d" % i, "radio", (0, i * 30, 16, i * 30 + 16), parent="group-1") for i in range(4)])
    cards = SC(*[E("r%d" % i, "radio", (i * 120 + 5, 5, i * 120 + 21, 21), parent="group-1") for i in range(4)],
               *[E("c%d" % i, "card", (i * 120, 0, i * 120 + 110, 80), level="molecule") for i in range(4)])
    assert pick(R["FORM-8"]["facts"](radios), "Bare stacks").now == 1
    assert pick(R["FORM-8"]["facts"](cards), "Bare stacks").now == 0


def test_form_12():
    bad = SC(E("a", "input", (0, 0, 150, 40), size=13), E("b", "input", (160, 0, 300, 40), size=13), E("c", "checkbox", (0, 60, 20, 80)),
             E("l", "label", (36, 60, 100, 80), "Remember me"), w=360, device="phone")
    good = SC(E("a", "input", (0, 0, 300, 40), size=16), E("b", "input", (0, 50, 300, 90), size=16), E("c", "checkbox", (0, 100, 20, 120)),
              E("l", "label", (22, 100, 100, 120), "Remember me"), w=360, device="phone")
    fb = R["FORM-12"]["facts"](bad)
    assert pick(fb, "Smallest text").holds is False and pick(fb, "Columns").now == 2 and pick(fb, "Columns").holds is False
    assert pick(fb, "Widest gap").now == 16
    fg = R["FORM-12"]["facts"](good)
    assert pick(fg, "Smallest text").holds is True and pick(fg, "Columns").holds is True and pick(fg, "Widest gap").now == 2
    desktop = R["FORM-12"]["facts"](SC(E("a", "input", (0, 0, 300, 40), size=13)))
    assert not [x for x in desktop if x.says.startswith("Smallest text")]


def test_form_13():
    bad = SC(E("b", "button-primary", (0, 0, 100, 36), "Submit", state="disabled"))
    good = SC(E("b", "button-primary", (0, 0, 100, 36), "Send request"))
    assert pick(R["FORM-13"]["facts"](bad), "Buttons greyed").now == 1
    assert pick(R["FORM-13"]["facts"](good), "Buttons greyed").now == 0


def test_form_14():
    kb = E("kb", "keyboard", (0, 500, 390, 844), level="organism")
    bad = SC(kb, E("i", "input", (10, 520, 380, 560)), E("b", "button", (10, 600, 380, 640), "Pay"), w=390, h=844, device="phone")
    good = SC(kb, E("i", "input", (10, 300, 380, 340)), E("b", "button", (10, 440, 380, 480), "Pay"), w=390, h=844, device="phone")
    assert pick(R["FORM-14"]["facts"](bad), "Fields, buttons").now == 2
    assert pick(R["FORM-14"]["facts"](good), "Fields, buttons").now == 0
    assert R["FORM-14"]["facts"](SC(E("i", "input", (0, 0, 9, 9)))) == []


def test_form_15():
    bad = SC(*[E("i%d" % i, "input", (i * 50, 0, i * 50 + 40, 44)) for i in range(6)])
    good = SC(E("i", "input", (0, 0, 300, 40), parent="f"), E("eye", "icon-button", (260, 8, 290, 32), parent="f"))
    assert pick(R["FORM-15"]["facts"](bad), "Rows of one-sign").now == 1
    fg = R["FORM-15"]["facts"](good)
    assert pick(fg, "Fields with a control").now == 1 and not [x for x in fg if x.says.startswith("Rows")]


def test_form_17():
    bad = SC(E("c", "composer", (0, 20, 600, 60), level="molecule"), w=600, h=800)
    good = SC(E("c", "composer", (0, 740, 600, 790), level="molecule"), E("c.b", "icon-button", (560, 745, 590, 785), parent="c"), w=600, h=800)
    fb = R["FORM-17"]["facts"](bad)
    assert pick(fb, "Space under").now == 740
    fg = R["FORM-17"]["facts"](good)
    assert pick(fg, "Space under").now == 10 and "icon-button" in pick(fg, "Last part").says


def test_fact_shape():
    fact_shape(R, [_field(14, 14, True), SC(E("a", "input", (0, 0, 150, 40), size=13), w=360, device="phone")])


def test_text_of_the_changes():
    from test_colour import text_shape
    text_shape(R)
