"""Each repair is a general rule, with its test."""
from engine import consolidate, decide, scope
from engine.tagged import Element, Fact, Ink, Screen


def screen():
    s = Screen(width=1000, height=600, unit=1.0)
    s.sure = {}
    s.elements = [Element(id="bar", kind="top-bar", name="Top bar", level="organism", box=(0, 0, 1000, 60)),
                  Element(id="bar.icon-1", kind="icon-button", name="Icon button", level="atom", box=(10, 10, 40, 40), parent="bar", ink=Ink(size=14)),
                  Element(id="bar.label-1", kind="label", name="Label", level="atom", box=(60, 10, 140, 30), parent="bar", text="Search", ink=Ink(size=14, colour="#222222", ground="#ffffff", contrast=16))]
    s.sure = {"bar.label-1": True}
    return s


def verdict(real, v="unsure", facts=()):
    return {"v": v, "p": 0.8, "yes": {}, "cut": {}, "real": real, "facts": list(facts)}


def test_a_question_that_a_picture_cannot_judge_is_never_asked_and_costs_nothing():
    assert {"A11Y-1.icon", "A11Y-1.label", "AFFORD-9.icons", "CRAFT-6.move", "LAY-10.home", "CRAFT-12.swap", "COLOR-2.few"} <= scope.blind_keys()
    s = screen()
    assert scope.skip_reason("A11Y-1", s, "icon") == "a picture cannot show it" and scope.skip_reason("CRAFT-6", s, "move")
    questions, index, facts, skipped = decide.build_real_questions(s)
    assert not any(index[k] in {("A11Y-1", "icon"), ("CRAFT-12", "swap"), ("COLOR-2", "few")} for k in questions)


def test_a_rule_whose_failed_questions_are_all_blind_gets_no_change_and_is_not_charged():
    s = screen()
    verdicts = {"A11Y-1": verdict({"icon": 0.9, "label": 0.7}), "CRAFT-12": verdict({"swap": 0.8}), "COLOR-2": verdict({"few": 0.8})}
    decision = decide.Decision(verdicts=verdicts, places={})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    assert improvements == [] and decision.possible == []
    assert all(v["v"] == "not_visible" for v in verdicts.values())


def test_a_rule_with_one_blind_and_one_other_failed_question_keeps_the_other():
    s = screen()
    fact = Fact(says="Smallest text: 11 px", limit="at least 12 px", holds=False, at=["bar.label-1"], prop="size", now=11, want=(12, None), unit="px")
    verdicts = {"AFFORD-9": verdict({"icons": 0.9, "verbs": 0.9}, v="broken", facts=[fact])}
    decision = decide.Decision(verdicts=verdicts, places={})
    consolidate.build((1000, 600), s, decision, {})
    asked = {i["ask"] for i in decision.possible} | {i["ask"] for i in consolidate.build((1000, 600), s, decision, {})[0]}
    assert "AFFORD-9.icons" not in asked and verdicts["AFFORD-9"]["v"] != "not_visible"


def test_a_sentence_with_an_empty_slot_a_doubled_word_or_contradicting_figures_is_broken():
    for bad in ("On : write the name under each icon.", "Darken this composer until its contrast reaches .", "Write the action as a short word beside each of .",
                "Change this part to , a dark grey.", "1 1 part look unlike the others.", "The largest text is only 21.9 times the body. A clear first text needs 9 times."):
        assert consolidate.broken_text(bad), bad
    for good in ("Enlarge this text to 9 times the body.", "The largest text is only 4 times the body. A clear first text needs 9 times.",
                 "Text is 11 px (2 texts, such as “Sent”).", "Sizes 8.6 and 9.0 px."):
        assert not consolidate.broken_text(good), good
    assert not consolidate.broken_text("Raise the small text", "Text is 11 px")          # the end of one field and the start of the next are no doubled word


def test_a_change_with_a_broken_sentence_is_never_shown_and_its_rule_costs_nothing():
    s = screen()
    fact = Fact(says="Smallest text: 11 px", limit="at least 12 px", holds=False, at=["bar.label-1"], prop="size", now=11, want=(12, None), unit="px")
    verdicts = {"TYPE-5": verdict({"size": 0.9}, v="broken", facts=[fact])}
    ask = [{"key": "size", "q": "q", "yes": "y", "no": "n", "name": "Raise it", "now": "On : the text is small.", "do": "Set {at} to {want} px.", "done": "Done.", "why": "w"}]
    entries = {"TYPE-5": {"seen": "still", "ask": ask, "kept": "k", "fix": "x"}}
    original = (consolidate.all_rules, decide.all_rules)
    consolidate.all_rules = decide.all_rules = lambda: entries
    try:
        decision = decide.Decision(verdicts=verdicts, places={})
        improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    finally:
        consolidate.all_rules, decide.all_rules = original
    assert improvements == [] and decision.possible == [] and verdicts["TYPE-5"]["v"] == "not_visible"


def unit(rule, key, at, sure=False, qp=0.6, lead=True):
    return {"rule": rule, "key": key, "at": at, "sure": sure, "qp": qp, "lead": object() if lead else None}


def test_two_rules_that_charge_one_fact_are_one_change_and_the_other_rule_counts_nothing():
    decision = decide.Decision(verdicts={"SPACE-6": verdict({"size": 0.7}), "AFFORD-6": verdict({"size": 0.8}), "TYPE-5": verdict({"size": 0.8})}, places={})
    weights = {"SPACE-6": 2, "AFFORD-6": 3, "TYPE-5": 2}
    a, b, c = unit("SPACE-6", "size", ["t.button-1.label-1"]), unit("AFFORD-6", "size", ["t.button-1"], qp=0.8), unit("TYPE-5", "size", ["t.button-1"])
    kept = consolidate.merge_twins([a, b, c], decision, weights)
    assert kept == [b, c]                                                   # the surer of the pair stays; an unrelated rule is not touched
    assert decision.verdicts["SPACE-6"]["v"] == "not_visible" and decision.verdicts["AFFORD-6"]["v"] == "unsure" and decision.verdicts["TYPE-5"]["v"] == "unsure"
    # a sure change beats a doubtful one, whatever the probabilities
    decision = decide.Decision(verdicts={"CRAFT-11": verdict({"read": 0.9}), "COLOR-6": verdict({"floor": 0.75})}, places={})
    sure, doubtful = unit("COLOR-6", "floor", ["h"], sure=True, qp=0.75), unit("CRAFT-11", "read", ["h"], qp=0.9)
    assert consolidate.merge_twins([doubtful, sure], decision, {}) == [sure]


def test_twins_on_other_parts_are_two_changes_and_a_pair_that_is_not_a_twin_stays_two():
    decision = decide.Decision(verdicts={"SPACE-6": verdict({"size": 0.7}), "AFFORD-6": verdict({"size": 0.8})}, places={})
    a, b = unit("SPACE-6", "size", ["x.button-1"]), unit("AFFORD-6", "size", ["y.button-2"])
    assert consolidate.merge_twins([a, b], decision, {}) == [a, b]
    decision = decide.Decision(verdicts={"TYPE-5": verdict({"size": 0.7}), "AFFORD-6": verdict({"size": 0.8})}, places={})
    a, b = unit("TYPE-5", "size", ["x"]), unit("AFFORD-6", "size", ["x"])
    assert consolidate.merge_twins([a, b], decision, {}) == [a, b]


# ---------------------------------------------------------------- measures
def text_screen(sizes_colours):
    s = Screen(width=1000, height=600, unit=1.0)
    s.elements = [Element(id="p", kind="panel", name="Panel", level="organism", box=(0, 0, 1000, 600))]
    for k, (size, colour, weight) in enumerate(sizes_colours, 1):
        s.elements.append(Element(id="p.t%d" % k, kind="body", name="Body", level="atom", box=(10, 30 * k, 200, 30 * k + size), parent="p", text="Some words %d" % k,
                                  ink=Ink(size=size, weight=weight, colour=colour, ground="#ffffff", contrast=12)))
    s.sure = {e.id: True for e in s.elements if e.level == "atom"}
    return s


def test_sizes_less_than_a_pixel_apart_are_one_size_not_near_twins():
    from engine.rules import typography
    s = text_screen([(8.6, "#222222", 400), (9.0, "#222222", 400), (14.0, "#222222", 400), (16.0, "#222222", 400), (24.0, "#222222", 400), (32.0, "#222222", 400)])
    twins = [f for f in typography.facts_type_1(s) if f.says.startswith("Near-equal sizes")]
    assert twins and "8.6" not in twins[0].says and twins[0].holds is not False, twins[0].says
    s = text_screen([(14.0, "#222222", 400), (15.2, "#222222", 400), (24.0, "#222222", 400), (32.0, "#222222", 400), (11.0, "#222222", 400), (48.0, "#222222", 400)])
    twins = [f for f in typography.facts_type_1(s) if f.says.startswith("Near-equal sizes")]
    assert twins and "14" in twins[0].says and twins[0].holds is False                     # 1.2 px apart and 8.6 percent: still near twins


def test_a_navy_ink_is_no_accent_colour_and_a_real_accent_still_counts():
    from engine.rules import hierarchy
    s = text_screen([(14, "#04142c", 400), (14, "#0a7cff", 400), (14, "#222222", 700), (14, "#444444", 500)])
    flags = [hierarchy.emphasised(e) for e in s.elements if e.level == "atom"]
    assert flags == [False, True, True, False]          # navy: no; blue: yes; bold 700: yes; weight 500: no


def test_of_two_twins_the_one_with_a_measured_fact_stays_even_when_the_other_is_surer():
    decision = decide.Decision(verdicts={"CRAFT-11": verdict({"read": 0.95}), "COLOR-6": verdict({"floor": 0.75})}, places={})
    measured = unit("COLOR-6", "floor", ["h"], sure=True, qp=0.75)
    unmeasured = unit("CRAFT-11", "read", ["h"], sure=True, qp=0.95, lead=False)
    assert consolidate.merge_twins([unmeasured, measured], decision, {}) == [measured]
    assert decision.verdicts["CRAFT-11"]["v"] == "not_visible" and decision.verdicts["COLOR-6"]["v"] == "unsure"
