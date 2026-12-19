import random

from engine import data
from engine.score import CALIBRATION, after_fixing, gain, score, totals

WEIGHTS = {"A": 3, "B": 2, "C": 1, "D": 2}


def test_formula_by_hand():
    verdicts = {"A": {"v": "kept", "p": 1.0}, "B": {"v": "broken", "p": 1.0}, "C": {"v": "partly", "p": 1.0}}
    # the loss is 2*1*1 (broken) + 1*1*0.5 (partly) = 2.5; the kept rule costs nothing
    assert totals(verdicts, WEIGHTS)[0] == 2.5
    assert score(verdicts, WEIGHTS) == round(100 / (1 + (2.5 / CALIBRATION["loss_half"]) ** CALIBRATION["steepness"]))


def test_probability_weighs_the_rule():
    verdicts = {"A": {"v": "kept", "p": 0.5}, "B": {"v": "broken", "p": 1.0}}
    assert totals(verdicts, WEIGHTS)[0] == 2.0            # a broken rule costs weight * p * 1; the kept rule costs nothing
    heavy = {"A": {"v": "kept", "p": 1.0}, "B": {"v": "broken", "p": 0.5}}
    assert totals(heavy, WEIGHTS)[0] == 1.0 and score(heavy, WEIGHTS) >= score(verdicts, WEIGHTS)


def test_not_visible_counts_nowhere_and_unsure_counts_by_weight_p_and_its_cost():
    base = {"A": {"v": "kept", "p": 1.0}, "B": {"v": "broken", "p": 1.0}}
    hidden = dict(base, C={"v": "not_visible", "p": 0.9})
    assert totals(base, WEIGHTS)[0] == totals(hidden, WEIGHTS)[0]
    more = dict(base, D={"v": "unsure", "p": 0.5})                       # weight 2
    assert abs(totals(more, WEIGHTS)[0] - totals(base, WEIGHTS)[0] - 2 * 0.5 * CALIBRATION["unsure_cost"]) < 1e-9


def test_no_applying_rule_gives_no_score():
    assert score({"A": {"v": "not_visible", "p": 1.0}}, WEIGHTS) is None
    assert score({}, WEIGHTS) is None


def test_fixing_a_fault_never_lowers_the_score():
    rng = random.Random(7)
    kinds = ["broken", "partly", "kept", "not_visible", "unsure"]
    for _ in range(2000):
        verdicts = {"R%d" % i: {"v": rng.choice(kinds), "p": rng.uniform(0.05, 1.0)} for i in range(rng.randint(1, 30))}
        weights = {r: rng.choice((1, 2, 3)) for r in verdicts}
        before = score(verdicts, weights)
        for rule_id, verdict in verdicts.items():
            if verdict["v"] in ("broken", "partly"):
                after = score(after_fixing(verdicts, [rule_id]), weights)
                assert after >= before, (rule_id, before, after)
        everything = score(after_fixing(verdicts, list(verdicts)), weights)
        assert before is None or everything >= before


def test_fixing_everything_gives_100():
    verdicts = {"A": {"v": "broken", "p": 0.9}, "B": {"v": "partly", "p": 0.4}}
    assert score(after_fixing(verdicts, ["A", "B"]), WEIGHTS) == 100
    assert gain(verdicts, WEIGHTS, ["A", "B"]) == 100 - score(verdicts, WEIGHTS)


def test_real_rules_have_a_weight():
    assert all(r["weight"] in (1, 2, 3) for r in data.rules().values())
