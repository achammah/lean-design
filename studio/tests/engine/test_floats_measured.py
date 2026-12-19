"""LAY-5 `floats` counts as a measured change only for a float of 12 px or more (a clear case); under that it stays a change to check.
A box on a government page 6 px off an edge stays "To check"."""
from engine import consolidate, decide
from tests.engine.test_floating import header
from tests.engine.test_measured_rules import read


def run(box):
    s = header(box)
    return read(s, ["LAY-5"], {"LAY-5": {"floats": 0.1}})          # the model said the question holds: the measure decides alone


def test_lay_5_is_switched_on_with_its_least_figure():
    assert "LAY-5" in consolidate.MEASURED_RULES and consolidate.LEAST_FIGURE["LAY-5"] == 12 and consolidate.ONLY_KEYS["LAY-5"] == ("floats",)


def test_a_float_of_37_px_is_a_sure_change_whatever_the_model_said():
    sure, decision = run((737, 37, 837, 57))
    assert "LAY-5.floats" in sure and "37" in sure["LAY-5.floats"]["now"] and decision.verdicts["LAY-5"]["v"] == "broken"


def test_a_float_of_12_px_is_sure_and_one_of_8_px_is_not():
    sure, _ = run((312, 136, 650, 147))                            # 12 px from the left edge of the menu
    assert "LAY-5.floats" in sure
    sure, decision = run((308, 136, 650, 147))                     # 8 px: a near miss
    assert "LAY-5.floats" not in sure and decision.verdicts["LAY-5"]["v"] != "broken"


def test_the_other_questions_of_lay_5_are_not_decided_by_the_measure():
    assert set(consolidate.ONLY_KEYS["LAY-5"]) == {"floats"}
