"""A measured number over its rule's limit makes a sure change, one rule at a time: TYPE-5, COLOR-6, SPACE-6, AFFORD-6.
TYPE-1 stays off (its figure has no value on a part). The measure never changes which of two rules that charge one fact stays."""
from engine import consolidate, decide
from engine.tagged import Element, Ink, Screen


def ink(**k):
    return Ink(**{"size": 14, "colour": "#222222", "ground": "#ffffff", "contrast": 16, **k})


def screen(elements, device="desktop"):
    s = Screen(width=1000, height=600, unit=1.0)
    s.sure, s.device, s.elements = {}, device, elements
    return s


def text(n, **k):
    ik = ink(**k)
    return Element(id="page.body-%d" % n, kind="body", name="Text", level="atom", box=(10, 10 + 40 * n, 400, 30 + 40 * n), text="Some words here", ink=ik)


def read(s, rules, model=None):
    """Build with the saved verdicts `model` (rule -> {question: p}) and the rule's own facts, as a rebuilt reading does."""
    entries = decide.all_rules()
    verdicts = {}
    for r in rules:
        real = (model or {}).get(r, {})
        verdicts[r] = {"v": "broken" if any(p >= 0.7 for p in real.values()) else "kept", "p": max(real.values(), default=0.9), "yes": {}, "cut": {}, "real": dict(real),
                       "facts": decide.facts_text(entries[r], s)[1]}
    decision = decide.Decision(verdicts=verdicts, places={})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    return {i["ask"]: i for i in improvements}, decision


def test_the_measured_rules_that_are_switched_on():
    assert consolidate.MEASURED_RULES == ("TYPE-4", "TYPE-5", "COLOR-6", "SPACE-6", "AFFORD-6", "DENS-3", "LAY-5")        # DENS-3: lists nested N deep; LAY-5: a float of 12 px or more
    assert "TYPE-1" not in consolidate.MEASURED_RULES


def test_a_smallest_text_under_the_floor_is_a_sure_change_whatever_the_model_said():
    s = screen([text(0, size=9.5), text(1)])
    sure, decision = read(s, ["TYPE-5"], {"TYPE-5": {"size": 0.1}})
    assert "TYPE-5.size" in sure and "9.5" in sure["TYPE-5.size"]["now"] and decision.verdicts["TYPE-5"]["v"] == "broken"


def test_a_text_at_the_floor_is_no_change():
    s = screen([text(0, size=12), text(1)])
    sure, decision = read(s, ["TYPE-5"], {"TYPE-5": {"size": 0.1}})
    assert not any(a.startswith("TYPE-5") for a in sure)


def test_a_text_contrast_under_the_limit_is_a_sure_change():
    s = screen([text(0, contrast=2.0), text(1)])
    sure, _ = read(s, ["TYPE-5"], {"TYPE-5": {"contrast": 0.1}})
    assert "TYPE-5.contrast" in sure


def test_one_fact_of_two_rules_is_charged_once_and_the_rule_the_model_judged_stays():
    s = screen([text(0, contrast=2.0), text(1)])
    both = {"COLOR-6": {"floor": 0.8}, "TYPE-5": {"contrast": 0.1}}
    sure, decision = read(s, ["COLOR-6", "TYPE-5"], both)
    assert "COLOR-6.floor" in sure and "TYPE-5.contrast" not in sure and decision.verdicts["TYPE-5"]["v"] == "not_visible"
    flipped = {"COLOR-6": {"floor": 0.1}, "TYPE-5": {"contrast": 0.75}}          # the model judged the other rule: that one stays
    sure, decision = read(s, ["COLOR-6", "TYPE-5"], flipped)
    assert "TYPE-5.contrast" in sure and "COLOR-6.floor" not in sure


def test_the_measure_never_outranks_the_model_even_with_a_higher_p():
    s = screen([text(0, contrast=2.0), text(1)])              # 2:1 against 4.5 gives the measure a p of about 0.87; the model said 0.72 for TYPE-5 and 0.71 for COLOR-6
    sure, _ = read(s, ["COLOR-6", "TYPE-5"], {"COLOR-6": {"floor": 0.72}, "TYPE-5": {"contrast": 0.71}})
    assert "COLOR-6.floor" in sure and "TYPE-5.contrast" not in sure


def test_a_verdict_in_the_old_form_keeps_its_other_failed_questions():
    s = screen([text(0, size=9.5), text(1)])
    entries = decide.all_rules()
    v = {"v": "broken", "p": 0.8, "yes": {"size": 0.9, "contrast": 0.2, "ground": 0.9}, "cut": {"size": 0.7, "contrast": 0.7, "ground": 0.7}, "real": {},
         "facts": decide.facts_text(entries["TYPE-5"], s)[1]}
    d = decide.Decision(verdicts={"TYPE-5": v}, places={})
    consolidate.measured_decides(d, entries, s)
    assert set(decide.failed_questions(v)) >= {"size", "contrast"}


def test_a_low_contrast_is_a_sure_change_of_the_contrast_rule():
    s = screen([text(0, contrast=2.0), text(1)])
    sure, decision = read(s, ["COLOR-6"], {"COLOR-6": {"floor": 0.1}})
    assert "COLOR-6.floor" in sure and "4.5" in sure["COLOR-6.floor"]["now"] and decision.verdicts["COLOR-6"]["v"] == "broken"


def control(n, hit=(), level="atom", w=80, h=12, kind="button"):
    return Element(id="bar.%s-%d" % (kind, n), kind=kind, name="Button", level=level, box=(10 + 100 * n, 10, 10 + 100 * n + w, 10 + h), parent="", text="Go %d" % n, hit=hit, ink=ink())


def test_a_control_on_its_own_box_under_the_floor_is_a_sure_change_of_space_6():
    s = screen([control(0, hit=(10, 10, 90, 34)), control(1, hit=(110, 10, 190, 34)), text(5)])        # 24 px high on its holder's box, floor 32 on a desktop
    sure, _ = read(s, ["SPACE-6"], {"SPACE-6": {"size": 0.1}})
    assert "SPACE-6.size" in sure and "24" in sure["SPACE-6.size"]["now"]


def test_the_box_of_a_text_is_no_size_of_a_control_for_space_6():
    s = screen([control(0), control(1), text(5)])                 # 12 px high atoms with no holder box: the size of the control is not known
    sure, decision = read(s, ["SPACE-6"], {"SPACE-6": {"size": 0.1}})
    assert not any(a.startswith("SPACE-6") for a in sure) and decision.verdicts["SPACE-6"]["v"] != "broken"


def test_a_control_big_enough_is_no_change_of_space_6():
    s = screen([control(0, hit=(10, 10, 90, 50)), control(1, hit=(110, 10, 190, 50)), text(5)])
    sure, _ = read(s, ["SPACE-6"], {"SPACE-6": {"size": 0.1}})
    assert not sure


def test_a_control_on_its_own_box_under_the_floor_is_a_sure_change_of_afford_6():
    s = screen([control(0, hit=(10, 10, 90, 34)), control(1, hit=(110, 10, 190, 34)), text(5)])        # 24 px high on its holder's box, floor 32 on a desktop
    sure, _ = read(s, ["AFFORD-6"], {"AFFORD-6": {"size": 0.1}})
    assert "AFFORD-6.size" in sure and "24" in sure["AFFORD-6.size"]["now"]


def test_the_box_of_a_text_is_no_size_of_a_control_for_afford_6():
    s = screen([control(0), control(1), text(5)])                 # 12 px high atoms with no holder box: the size of the control is not known
    sure, decision = read(s, ["AFFORD-6"], {"AFFORD-6": {"size": 0.1}})
    assert not any(a.startswith("AFFORD-6") for a in sure) and decision.verdicts["AFFORD-6"]["v"] != "broken"


def test_a_control_big_enough_is_no_change_of_afford_6():
    s = screen([control(0, hit=(10, 10, 90, 50)), control(1, hit=(110, 10, 190, 50)), text(5)])
    sure, _ = read(s, ["AFFORD-6"], {"AFFORD-6": {"size": 0.1}})
    assert not sure


def test_two_size_rules_charge_a_small_control_once():
    s = screen([control(0, hit=(10, 10, 90, 34)), control(1, hit=(110, 10, 190, 34)), text(5)])
    sure, _ = read(s, ["SPACE-6", "AFFORD-6"], {"SPACE-6": {"size": 0.1}, "AFFORD-6": {"size": 0.1}})
    assert len([a for a in sure if a.endswith(".size")]) == 1


def test_the_weights_fact_of_type_1_has_no_figure_on_a_part_so_it_stays_off():
    from engine import consolidate as c
    s = screen([text(0, size=9, weight=700), text(1)])
    facts = [f for f in decide.facts_text(decide.all_rules()["TYPE-1"], s)[1] if f.says.startswith("Weights in use") and f.holds is False]
    assert facts and c.value_on(s, s.get(facts[0].at[0]), facts[0]) is None
