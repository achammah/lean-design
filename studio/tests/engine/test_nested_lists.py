"""Lists nested N deep: a measured fact of DENS-3 (question `nest`, `NEST_MOST` 2). From depth 3 the number decides, as for the other measured rules."""
from engine import consolidate, decide
from engine.rules import density
from engine.tagged import Element, Ink, Screen


def lists(depth):
    s = Screen(width=1000, height=600, unit=1.0)
    s.sure, s.device = {}, "desktop"
    els, parent, ident = [], "", ""
    for d in range(depth):
        ident = (ident + "." if ident else "section-1.") + "list-1"
        els.append(Element(id=ident, kind="list", name="List", level="organism", box=(10 + 20 * d, 10, 900 - 20 * d, 500), parent=parent))
        parent = ident
    els.append(Element(id=ident + ".body-1", kind="body", name="Text", level="atom", box=(80, 20, 300, 40), parent=ident, text="An item", ink=Ink(size=14, colour="#222222", ground="#ffffff", contrast=16)))
    els.insert(0, Element(id="section-1", kind="section", name="Section", level="organism", box=(0, 0, 1000, 600)))
    for e in els[1:-1]:
        e.parent = e.id.rsplit(".", 1)[0]
    s.elements = els
    return s


def build(s):
    verdicts = {"DENS-3": {"v": "kept", "p": 0.9, "yes": {}, "cut": {}, "real": {"nest": 0.05}, "facts": density.facts_dens_3(s)}}
    decision = decide.Decision(verdicts=verdicts, places={})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    return {i["ask"]: i for i in improvements}, verdicts["DENS-3"]


def test_depth_is_the_number_of_lists_on_the_chain_of_parents():
    assert density.list_depth(lists(3))[1] == 3 and density.list_depth(lists(2))[1] == 2 and density.list_depth(lists(0))[1] == 0
    assert density.NEST_MOST == 2


def test_lists_nested_three_deep_are_a_sure_change_with_a_plain_sentence_and_its_figure():
    sure, v = build(lists(3))
    change = sure["DENS-3.nest"]
    assert change["title"] == "Flatten the nested lists" and change["now"] == "Lists are nested 3 deep; 2 is the most."
    assert change["done"] == "Lists are nested 2 deep at most." and "Merge" in change["do"]
    assert change["figure"]["now"] == 3 and change["figure"]["want"] == (None, 2) and v["v"] == "broken"
    assert [e["part"] for e in change["evidence"]] == ["section-1.list-1.list-1.list-1"] and change["evidence"][0]["value"] == 3


def test_lists_nested_two_deep_are_no_change_even_when_the_model_said_nothing():
    sure, v = build(lists(2))
    assert "DENS-3.nest" not in sure and v["v"] == "kept"


def test_the_measured_rules_hold_dens_3_and_its_other_questions_are_not_decided_by_it():
    assert "DENS-3" in consolidate.MEASURED_RULES
    s = lists(1)
    sure, v = build(s)
    assert not any(a.startswith("DENS-3") for a in sure)
