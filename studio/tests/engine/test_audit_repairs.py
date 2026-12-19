"""A repair reaches a change made by the rule's own fact, on a reading rebuilt with no model call."""
from engine import consolidate, decide, placecheck
from engine.tagged import Element, Fact, Ink, Screen


def ink(**k):
    return Ink(**{"size": 14, "colour": "#222222", "ground": "#ffffff", "contrast": 16, **k})


def base():
    s = Screen(width=1000, height=600, unit=1.0)
    s.sure = {}
    return s


def run(s, rule_id, key, fact, ids):
    verdicts = {rule_id: {"v": "broken", "p": 0.85, "yes": {}, "cut": {}, "real": {key: 0.9}, "facts": [fact]}}
    decision = decide.Decision(verdicts=verdicts, places={"%s.%s" % (rule_id, key): [(i, 1.0) for i in ids]})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    return improvements + decision.possible, verdicts[rule_id]


def test_a_prompt_hint_that_speaks_in_the_persons_voice_is_no_source_of_my_when_the_rules_own_fact_lists_it():
    s = base()
    s.elements = [Element(id="h", kind="hint", name="Hint", level="atom", box=(10, 10, 300, 24), text="Ask about my transactions", ink=ink()),
                  Element(id="t", kind="title", name="Title", level="atom", box=(10, 40, 300, 60), text="Your overview", ink=ink())]
    fact = Fact(says="Both my and your", holds=False, at=["h", "t"], prop="words", now=1, want=(None, 0), unit="texts")
    fact.ask = "person"
    changes, verdict = run(s, "COPY-4", "person", fact, ["h", "t"])
    assert [c for c in changes if c["ask"] == "COPY-4.person"] == [] and verdict["v"] == "not_visible"


def test_one_advice_about_the_same_small_texts_is_charged_once_under_text_size_and_size_twins():
    decision = decide.Decision(verdicts={"TYPE-5": {"v": "broken", "p": 0.8, "yes": {}, "cut": {}, "real": {"size": 0.9}, "facts": []},
                                         "TYPE-1": {"v": "unsure", "p": 0.6, "yes": {}, "cut": {}, "real": {"twins": 0.7}, "facts": []}}, places={})
    a = {"rule": "TYPE-5", "key": "size", "at": ["a", "b"], "sure": True, "qp": 0.9, "lead": object()}
    b = {"rule": "TYPE-1", "key": "twins", "at": ["a", "b"], "sure": False, "qp": 0.7, "lead": object()}
    assert consolidate.merge_twins([a, b], decision, {"TYPE-5": 2, "TYPE-1": 2}) == [a]
    decision.verdicts["TYPE-5"]["by_measure"] = ["size"]                     # the measure made TYPE-5 fail, the model judged TYPE-1: the plain measured advice still stays
    assert consolidate.merge_twins([a, b], decision, {"TYPE-5": 2, "TYPE-1": 2}) == [a]


def test_a_button_whose_height_is_the_height_of_its_text_box_is_no_small_control_unless_its_own_box_is_known():
    s = base()
    e = Element(id="f.select-1", kind="select", name="Select", level="atom", box=(10, 10, 100, 20), text="Daily", ink=ink())
    s.elements = [e]
    fact = Fact(says="Smallest control: 10 px", holds=False, at=["f.select-1"], prop="height", now=10.0, want=(32.0, None), unit="px")
    fact.ask = "size"
    changes, verdict = run(s, "SPACE-6", "size", fact, ["f.select-1"])
    assert [c for c in changes if c["ask"] == "SPACE-6.size"] == [] and verdict["v"] == "not_visible"
    e.hit = (10, 10, 100, 40)                                                # its own box is known: 30 px, a real small control
    s.elements = [e]
    fact.now = 30.0
    fact.at = ["f.select-1"]
    changes, _ = run(s, "SPACE-6", "size", fact, ["f.select-1"])
    assert [c for c in changes if c["ask"] == "SPACE-6.size"]


def test_a_figure_with_its_comparison_beside_it_is_not_listed_as_a_figure_with_nothing_to_compare():
    s = base()
    s.elements = [Element(id="s1", kind="stat", name="Stat", level="atom", box=(10, 10, 200, 80), text="MRR $57,794.19 +9.07% $52,990.15 previous", ink=ink()),
                  Element(id="s2", kind="stat", name="Stat", level="atom", box=(210, 10, 400, 80), text="Account balance View $13,338.01", ink=ink())]
    fact = Fact(says="Figures with nothing to compare", holds=False, at=["s1", "s2"], prop="add", now=2, want=("comparison",))
    fact.ask = "compare"
    changes, _ = run(s, "DATA-3", "compare", fact, ["s1", "s2"])
    got = [c for c in changes if c["ask"] == "DATA-3.compare"]
    assert got and got[0]["at"] == ["s2"]


def test_a_kind_with_one_member_on_the_screen_cannot_look_unlike_its_kind():
    s = base()
    s.elements = [Element(id="c", kind="composer", name="Composer", level="atom", box=(10, 10, 400, 50), text="Ask the assistant", ink=ink())]
    for rule, key in (("GEST-2", "alike"), ("XCON-1", "alike")):
        fact = Fact(says="One composer", holds=False, at=["c"], prop="kind", now=1, want=(None, 0))
        fact.ask = key
        changes, verdict = run(s, rule, key, fact, ["c"])
        assert [c for c in changes if c["ask"] == "%s.%s" % (rule, key)] == [] and verdict["v"] == "not_visible", rule
    s.elements.append(Element(id="d", kind="composer", name="Composer", level="atom", box=(10, 60, 400, 100), text="Search the help pages", ink=ink()))
    fact = Fact(says="Two composers", holds=False, at=["c"], prop="kind", now=1, want=(None, 0))
    fact.ask = "alike"
    changes, _ = run(s, "GEST-2", "alike", fact, ["c"])
    assert [c for c in changes if c["ask"] == "GEST-2.alike"]
