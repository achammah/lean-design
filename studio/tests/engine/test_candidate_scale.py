"""The candidate scale `unmeasured_free` (calibration.json candidates): a remark of the model that carries no measured figure costs nothing;
measured facts and measured losses cost as today. It is not live: score.score and the live constants do not change."""
import pytest

from engine import score as scoring

W = {"A": 3, "B": 2, "C": 2, "D": 1}


def v(kind, p, **k):
    return {"v": kind, "p": p, **k}


def test_the_live_constants_and_the_live_score_are_not_touched():
    assert scoring.CALIBRATION["loss_half"] == 64.75 and scoring.CALIBRATION["steepness"] == 2.32
    verdicts = {"A": v("broken", 0.9, improvement=1), "B": v("unsure", 0.7)}
    before = scoring.exact(verdicts, W)
    scoring.candidate_exact(verdicts, W)
    assert scoring.exact(verdicts, W) == before == pytest.approx(scoring.curve(3 * 0.9 + 2 * 0.7 * scoring.CALIBRATION["unsure_cost"]))


def test_a_remark_with_no_measured_figure_costs_nothing_in_the_candidate():
    verdicts = {"A": v("broken", 0.9, improvement=1), "B": v("unsure", 0.7), "C": v("broken", 0.8)}
    loss, applying = scoring.candidate_loss(verdicts, W)
    assert loss == pytest.approx(3 * 0.9) and applying == 3
    assert scoring.candidate_exact(verdicts, W) > scoring.exact(verdicts, W)


def test_a_measured_fact_and_a_measured_loss_cost_as_today():
    verdicts = {"A": v("broken", 0.9, improvement=2), "D": v("broken", 1.0, loss=18.0), "B": v("kept", 0.9)}
    assert scoring.candidate_loss(verdicts, W)[0] == pytest.approx(scoring.totals(verdicts, W)[0]) == pytest.approx(3 * 0.9 + 18.0)


def test_a_saved_change_that_is_measured_names_its_rules_and_a_judged_one_does_not():
    verdicts = {"A": v("broken", 0.9), "B": v("broken", 0.9), "C": v("broken", 0.9)}
    changes = [{"from": "measured", "rules": ["A", "B"]}, {"from": "judged", "rules": ["C"]}]
    assert scoring.measured_rules(verdicts, changes) == {"A", "B"}
    assert scoring.candidate_loss(verdicts, W, changes)[0] == pytest.approx(3 * 0.9 + 2 * 0.9)


def test_a_screen_whose_every_remark_is_unmeasured_scores_100_and_one_with_no_rule_scores_none():
    verdicts = {"B": v("broken", 0.9), "C": v("unsure", 0.8)}
    assert scoring.candidate_exact(verdicts, W) == 100.0 and scoring.exact(verdicts, W) < 100.0
    assert scoring.candidate_exact({"B": v("not_visible", 1.0)}, W) is None


def test_the_candidate_names_its_own_constants_and_an_unknown_candidate_is_refused():
    assert scoring.CANDIDATES["unmeasured_free"]["unmeasured_cost"] == 0.0
    own = {"loss_half": 30.0, "steepness": 2.0}
    verdicts = {"A": v("broken", 1.0, improvement=1)}
    assert scoring.candidate_exact(verdicts, W, constants=own) == pytest.approx(scoring.curve(3.0, own))
    with pytest.raises(KeyError):
        scoring.candidate_loss(verdicts, W, name="nothing")


def test_the_live_scale_is_64_75_and_2_32_and_the_earlier_scale_stays_under_candidates():
    # the live constants are (64.75, 2.32); the earlier scale stays under candidates
    old = scoring.CANDIDATES["earlier_scale"]
    assert (old["loss_half"], old["steepness"]) == (58.855, 3.548)
    assert scoring.curve(20.0) < 95 and scoring.curve(20.0, old) > 97          # a loss of 20 gives 98 on the earlier scale
    assert scoring.curve(0.0) == 100.0 and scoring.curve(64.75) == pytest.approx(50.0)
    other = scoring.CANDIDATES["targets_1_to_4"]
    assert (other["loss_half"], other["steepness"]) == (62.0, 2.1)


def test_the_measured_only_switch_is_off_and_when_set_only_a_measured_rule_costs_points(monkeypatch):
    assert "cost_rule" not in scoring.CALIBRATION and scoring.counted({"A": v("broken", 0.9)}) is None
    verdicts = {"A": v("broken", 1.0, improvement=1), "B": v("broken", 1.0)}
    both = scoring.totals(verdicts, {"A": 3, "B": 3})[0]
    monkeypatch.setitem(scoring.CALIBRATION, "cost_rule", "measured_only")
    assert both == 6.0 and scoring.totals(verdicts, {"A": 3, "B": 3})[0] == 3.0
    assert scoring.points(verdicts, {"A": 3, "B": 3}, ["B"]) == 0.0 and scoring.points(verdicts, {"A": 3, "B": 3}, ["A"]) > 0
    other = scoring.CANDIDATES["measured_only"]
    assert (other["loss_half"], other["steepness"], other["cost_rule"]) == (9.5, 3.1, "measured_only")
