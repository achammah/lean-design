"""engine/taste.py: the loss and the score under a profile, and the fit of a profile on picks. Only made-up picks and readings here; the real
readings table is read when it exists."""
import json
import os
import random
import re
from pathlib import Path

import numpy as np
import pytest

from engine import data, score as scoring, taste

RULES = sorted(data.rules())[:6]
# The saved table of readings: the file LEAN_TASTE_TABLE names. Unset: the test is skipped.
TABLE = Path(os.environ["LEAN_TASTE_TABLE"]) if os.environ.get("LEAN_TASTE_TABLE") else None


def reading(seed, rules=None):
    rnd = random.Random(seed)
    return {"verdicts": {r: {"v": rnd.choice(["broken", "partly", "unsure", "kept", "kept", "not_visible"]), "p": round(rnd.uniform(0.5, 1.0), 3)} for r in (rules or RULES)}}


def pool(n=60):
    return {"d%d" % i: reading(i) for i in range(n)}


def planted(readings, weights, gains=None, n=400, seed=3):
    """Picks that a person with these weights would make: the winner has the lower loss."""
    rnd = random.Random(seed)
    ids, out = sorted(readings), []
    while len(out) < n:
        a, b = rnd.sample(ids, 2)
        la, lb = taste.loss(readings[a], weights, gains), taste.loss(readings[b], weights, gains)
        if la != lb:
            out.append({"a": a, "b": b, "winner": a if la < lb else b, "ms": 1000, "at": "t"})
    return out


def test_default_weights_and_no_gains_equal_the_score_of_engine_score():
    weights = taste.default_weights()
    for seed in range(40):
        r = reading(seed)
        assert taste.score(r) == scoring.score(r["verdicts"], weights)
        assert abs(taste.loss(r, weights, {}) - scoring.totals(r["verdicts"], weights)[0]) < 1e-9        # fails if a cost or a weight differs


@pytest.mark.skipif(TABLE is None or not TABLE.exists(), reason="no readings table: set LEAN_TASTE_TABLE to the file of the saved table")
def test_loss_and_score_equal_engine_score_on_every_real_reading_and_the_table_holds_the_first_scale():
    rows = json.loads(TABLE.read_text())["rows"]
    weights = taste.default_weights()
    assert len(rows) > 100
    for row in rows:
        r = {"verdicts": row["verdicts"]}
        assert taste.score(r) == scoring.score(row["verdicts"], weights)
        old = round(100.0 / (1.0 + (scoring.totals(row["verdicts"], weights)[0] / 58.855) ** 3.548))          # the table stores the score on the scale (58.855, 3.548)
        assert old == row["score"]
        assert abs(taste.loss(r, weights, {}) - scoring.totals(row["verdicts"], weights)[0]) < 1e-9


def test_a_strength_is_a_kept_rule_with_p_of_090_or_more_and_nothing_else():
    r = {"verdicts": {"A": {"v": "kept", "p": 0.95}, "B": {"v": "kept", "p": 0.89}, "C": {"v": "broken", "p": 0.99}, "D": {"v": "not_visible", "p": 1.0}}}
    faults, strengths = taste.features(r)
    assert strengths == {"A": 0.95, "B": 0.0, "C": 0.0, "D": 0.0} and faults["C"] == 0.99 and faults["A"] == 0.0


def test_a_gain_lowers_the_loss_a_heavier_weight_raises_it_and_the_loss_is_never_negative():
    r = {"verdicts": {"A": {"v": "kept", "p": 0.95}, "C": {"v": "broken", "p": 0.8}}}
    base = taste.loss(r, {"A": 1, "C": 2}, {})
    assert taste.loss(r, {"A": 1, "C": 2}, {"A": 0.5}) == pytest.approx(base - 0.5 * 0.95)
    assert taste.loss(r, {"A": 1, "C": 4}, {}) == pytest.approx(2 * base)
    assert taste.loss(r, {"A": 1, "C": 2}, {"A": 50}) == pytest.approx(0.5 * 2 * 0.8)          # the strengths take away at most half of the fault loss


def test_a_profile_moves_the_score_the_way_the_weights_say():
    r = reading(5, sorted(data.rules()))
    heavy = {"weights": {k: 3 * v for k, v in taste.default_weights().items()}, "gains": {}}
    light = {"weights": {k: 0.2 * v for k, v in taste.default_weights().items()}, "gains": {}}
    assert taste.score(r, light) >= taste.score(r) >= taste.score(r, heavy) and taste.score(r, light) > taste.score(r, heavy)
    assert taste.score(r, {"weights": taste.default_weights(), "gains": {}}) == taste.score(r)         # the default profile is today's score


def test_score_plus_the_points_of_all_the_changes_is_100_under_a_profile():
    weights = {k: 0.5 + (i % 4) for i, k in enumerate(sorted(data.rules()))}
    profile = {"weights": weights, "gains": {RULES[0]: 0.4, RULES[1]: 1.0}}
    checked = 0
    for seed in range(30):
        r = reading(seed)
        faulty = [k for k, v in r["verdicts"].items() if scoring.COST.get(v["v"], 0) > 0]
        value = taste.exact(r, profile)
        if value is None or not faulty:
            continue
        assert value + sum(taste.points(r, [k], profile) for k in faulty) == pytest.approx(100.0)
        assert taste.points(r, faulty, profile) == pytest.approx(100.0 - value)
        checked += 1
    assert checked > 10


def test_gain_follows_the_profile():
    r = {"verdicts": {"A": {"v": "broken", "p": 1.0}, "B": {"v": "broken", "p": 1.0}}}
    heavy = {"weights": {"A": 40, "B": 10}, "gains": {}}
    assert taste.gain(r, ["A"], heavy) >= taste.gain(r, ["B"], heavy) and taste.gain(r, ["A"], heavy) > 0


def test_under_30_standing_picks_the_prior_stays_and_says_so():
    readings = pool()
    prior = taste.default_weights()
    out = taste.fit(planted(readings, prior, n=29), readings, prior)
    assert out["weights"] == prior and out["gains"] == {} and out["picks"] == 29 and out["fitted"] is False and out["agreement"]["n"] == 0
    twice = taste.fit(planted(readings, prior, n=31), readings, prior)             # 31 picks: the fit runs
    assert twice["fitted"] is True


def test_an_undo_line_and_a_skip_take_a_pick_out():
    readings = pool()
    prior = taste.default_weights()
    picks = planted(readings, prior, n=30)
    assert taste.fit(picks, readings, prior)["fitted"] is True
    assert taste.fit(picks + [{"undo": True, "at": "t"}], readings, prior)["fitted"] is False     # 29 stand
    skipped = picks[:-1] + [dict(picks[-1], winner=None)]
    assert taste.fit(skipped, readings, prior)["fitted"] is False


def test_the_fit_finds_a_planted_taste_and_picks_better_than_the_prior_on_designs_it_did_not_see():
    readings = pool(80)
    prior = {r: 2.0 for r in data.rules()}
    truth = dict(prior, **{RULES[0]: 9.0, RULES[1]: 0.0, RULES[2]: 6.0})
    out = taste.fit(planted(readings, truth, n=500), readings, prior)
    assert out["agreement"]["n"] > 100 and out["agreement"]["mine"] > out["agreement"]["prior"] + 0.1 and out["agreement"]["mine"] > 0.8
    assert out["weights"][RULES[0]] > out["weights"][RULES[1]] and out["weights"][RULES[2]] > out["weights"][RULES[1]]


def test_weights_and_gains_stay_0_or_more_even_when_the_picks_prefer_faults():
    readings = pool(60)
    prior = taste.default_weights()
    wrong = [dict(p, winner=p["b"] if p["winner"] == p["a"] else p["a"]) for p in planted(readings, prior, n=300)]
    out = taste.fit(wrong, readings, prior)
    assert min(out["weights"].values()) >= 0.0 and all(g >= 0.0 for g in out["gains"].values())
    assert out["agreement"]["mine"] is not None


def full(n=60):
    return {"d%d" % i: reading(i, sorted(data.rules())) for i in range(n)}


def test_a_profile_carries_a_curve_that_keeps_the_median_and_the_top_share_of_the_default_scores():
    readings = full(80)
    prior = taste.default_weights()
    few = dict(prior, **{r: (4.0 * v if r.split("-")[0] in ("COLOR", "TYPE") else 0.25 * v) for r, v in prior.items()})        # a person who cares about few faults
    curve = taste.curve_for(readings, few, {})
    profile = {"weights": few, "gains": {}, "curve": curve}
    base = np.array([taste.score(r) for r in readings.values()])
    mine = np.array([taste.score(r, profile) for r in readings.values()])
    assert abs(np.median(mine) - np.median(base)) <= 2 and abs(np.mean(mine >= 99) - np.mean(base >= 99)) <= 0.01
    without = np.array([taste.score(r, {"weights": few, "gains": {}}) for r in readings.values()])
    assert np.median(without) - np.median(base) > 10 or np.mean(without >= 99) - np.mean(base >= 99) > 0.05      # on the default curve the same weights break the scale
    assert taste.exact(next(iter(readings.values())), {"weights": prior, "gains": {}}) == taste.exact(next(iter(readings.values())))            # no curve: today's curve


def test_points_follow_the_curve_of_the_profile():
    readings = full(40)
    prior = taste.default_weights()
    few = dict(prior, **{r: 0.25 * v for r, v in prior.items()})
    profile = {"weights": few, "gains": {}, "curve": taste.curve_for(readings, few, {})}
    for r in list(readings.values())[:10]:
        faulty = [k for k, v in r["verdicts"].items() if scoring.COST.get(v["v"], 0) > 0]
        value = taste.exact(r, profile)
        assert value is not None and value + taste.points(r, faulty, profile) == pytest.approx(100.0)


def test_a_fitted_taste_of_few_faults_keeps_the_scale_and_no_scale_reason_is_given():
    readings = full(80)
    prior = taste.default_weights()
    few = dict(prior, **{r: (4.0 * v if r.split("-")[0] in ("COLOR", "TYPE") else 0.25 * v) for r, v in prior.items()})
    out = taste.fit(planted(readings, few, n=300), readings, prior)
    assert out["curve"] and all("rank agreement" in w for w in out["why"]), out["why"]          # the scale checks hold; only the order may differ (made-up readings, a very different taste)
    base = np.array([taste.score(r) for r in readings.values()])
    mine = np.array([taste.score(r, out) for r in readings.values()])
    assert abs(np.median(mine) - np.median(base)) <= 2 and abs(np.mean(mine >= 99) - np.mean(base >= 99)) <= 0.01


def test_the_coin_check_needs_one_standard_error_above_half_and_the_house_check_stays_steady():
    readings = full(30)
    default = {"weights": taste.default_weights(), "gains": {}}
    need = lambda n: 0.5 + 0.5 / np.sqrt(n)
    assert taste.usable(default, readings, {"mine": need(100) + 0.001, "prior": 0.3, "n": 100}) == (True, [])
    ok, why = taste.usable(default, readings, {"mine": need(100) - 0.011, "prior": 0.3, "n": 100})              # 0.54 of 100: a coin could do it
    assert ok is False and why == ["your weights predict 54 of your 100 picks; at this count the site needs 55. Keep picking."]
    assert taste.usable(default, readings, {"mine": 0.7, "prior": 0.7, "n": 40}) == (True, [])                  # equal to the house weights: no flip
    assert taste.usable(default, readings, {"mine": 0.7, "prior": 0.75, "n": 40}) == (True, [])                  # under one standard error (0.08): noise
    ok, why = taste.usable(default, readings, {"mine": 0.6, "prior": 0.8, "n": 40})
    assert ok is False and any("worse than the house weights (60 against 80 of 100)" in w for w in why)


def test_every_reason_speaks_to_a_person_who_reads_the_page():
    readings = {i: reading(i, sorted(data.rules())) for i in range(40)}
    flat = {"weights": {k: 0.25 * v for k, v in taste.default_weights().items()}, "gains": {}}
    ok, why = taste.usable(flat, readings, {"mine": 0.2, "prior": 0.6, "n": 40})
    assert not ok and len(why) >= 3
    for w in why + taste.fit([], readings, taste.default_weights())["why"]:
        assert "profile" not in w.lower() and "prior" not in w.lower(), w


def test_the_same_picks_give_the_same_weights_and_a_pick_of_an_unknown_design_is_ignored():
    readings = pool(40)
    prior = taste.default_weights()
    picks = planted(readings, dict(prior, **{RULES[1]: 7.0}), n=200)
    assert taste.fit(picks, readings, prior) == taste.fit(picks, readings, prior)
    extra = picks + [{"a": "ghost", "b": "d1", "winner": "ghost"}]
    assert taste.fit(extra, readings, prior)["picks"] == taste.fit(picks, readings, prior)["picks"]


def test_a_prior_may_be_given_as_weights_in_a_dict():
    readings = pool(40)
    prior = taste.default_weights()
    picks = planted(readings, prior, n=60)
    assert taste.fit(picks, readings, {"weights": prior})["picks"] == taste.fit(picks, readings, prior)["picks"]


def test_a_fitted_weight_stays_within_a_quarter_and_four_times_its_default_and_a_gain_within_3():
    readings = pool(80)
    prior = taste.default_weights()
    extreme = dict(prior, **{RULES[0]: 40.0, RULES[1]: 0.0, RULES[2]: 0.0, RULES[3]: 30.0})
    out = taste.fit(planted(readings, extreme, n=500), readings, prior)
    for rule, default in prior.items():
        assert 0.25 * default - 1e-6 <= out["weights"][rule] <= 4 * default + 1e-6, (rule, default, out["weights"][rule])        # a fault stays a fault
    assert all(0 < g <= taste.GAIN_MAX + 1e-9 for g in out["gains"].values())
    assert out["weights"][RULES[1]] > 0


def test_the_gains_of_a_design_take_away_at_most_half_of_its_fault_loss():
    readings = pool(40)
    gains = {r: 3.0 for r in RULES}
    for r in readings.values():
        assert taste.loss(r, taste.default_weights(), gains) >= 0.5 * taste.loss(r, taste.default_weights(), {}) - 1e-9
    out = taste.fit(planted(readings, taste.default_weights(), n=200), readings, taste.default_weights())
    for r in readings.values():
        assert taste.loss(r, out["weights"], out["gains"]) >= 0.5 * taste.loss(r, out["weights"], {}) - 1e-9


def test_the_penalty_comes_from_the_grid_and_is_chosen_on_held_out_designs():
    readings = pool(60)
    prior = taste.default_weights()
    out = taste.fit(planted(readings, dict(prior, **{RULES[0]: 8.0}), n=300), readings, prior)
    assert out["penalty"] in taste.PENALTIES and out["agreement"]["n"] > 0


def test_the_gate_refuses_a_profile_that_lifts_every_score_and_a_different_order_is_no_reason():
    readings = {i: reading(i, sorted(data.rules())) for i in range(40)}
    good = {"mine": 0.8, "prior": 0.5, "n": 100}
    flat = {"weights": {k: 0.25 * v for k, v in taste.default_weights().items()}, "gains": {}}
    ok, why = taste.usable(flat, readings, good)
    assert ok is False and any("99 or more" in w or "usual score" in w for w in why)
    ok, why = taste.usable({"weights": taste.default_weights(), "gains": {}}, readings, good)
    assert ok is True and why == []
    rng = random.Random(1)
    scrambled = {"weights": {k: rng.choice([0.25, 4.0]) * v for k, v in taste.default_weights().items()}, "gains": {}}
    scrambled["curve"] = taste.curve_for(readings, scrambled["weights"], {})                 # the curve holds the scale; the order may differ: that is a taste
    assert taste.usable(scrambled, readings, good) == (True, [])


def test_fit_says_whether_the_profile_is_usable():
    readings = pool(40)
    prior = taste.default_weights()
    few = taste.fit(planted(readings, prior, n=10), readings, prior)
    assert few["usable"] is False and few["why"]
    out = taste.fit(planted(readings, prior, n=200), readings, prior)
    assert isinstance(out["usable"], bool) and isinstance(out["why"], list) and (out["usable"] or out["why"])


def picks_of(readings, key, n, seed=8):
    """Picks of a person who takes the design with the higher `key`."""
    rnd = random.Random(seed)
    out = []
    while len(out) < n:
        a, b = rnd.sample(sorted(readings), 2)
        if key(readings[a]) != key(readings[b]):
            out.append({"a": a, "b": b, "winner": a if key(readings[a]) > key(readings[b]) else b})
    return out


def test_a_person_who_always_picks_the_lower_tool_score_is_refused_at_every_count():
    readings = full(80)
    for n in (30, 60, 150, 400):
        out = taste.fit(picks_of(readings, lambda r: -taste.exact(r), n), readings, taste.default_weights())
        assert out["usable"] is False and out["why"] and out["agreement"]["mine"] < 0.5 + 0.5 / np.sqrt(out["agreement"]["n"]), (n, out["agreement"], out["why"])
        assert any("Keep picking" in w for w in out["why"])


def test_a_person_who_likes_what_the_tool_punishes_for_density_is_usable_by_60_picks():
    readings = full(80)
    prior = taste.default_weights()
    taste_ = {"weights": {k: (0.25 * v if k.split("-")[0] in ("DENS", "SPACE", "LAY") else v) for k, v in prior.items()}, "gains": {}}
    out = taste.fit(picks_of(readings, lambda r: -taste.loss(r, taste_["weights"], {}), 60), readings, prior)
    assert out["usable"] is True, (out["agreement"], out["why"])
    assert abs(out["agreement"]["mine"] - 0.5) > 0.1 and out["agreement"]["n"] > 0


def test_a_different_order_from_the_tool_is_no_reason_to_refuse():
    readings = full(80)
    prior = taste.default_weights()
    few = {k: (4.0 * v if k.split("-")[0] in ("COLOR", "TYPE") else 0.25 * v) for k, v in prior.items()}
    out = taste.fit(picks_of(readings, lambda r: -taste.loss(r, few, {}), 80), readings, prior)
    assert out["usable"] is True, (out["agreement"], out["why"])


def test_no_reason_speaks_of_rank_profile_or_prior_and_each_says_what_to_do():
    readings = full(40)
    prior = taste.default_weights()
    reasons = taste.fit([], readings, prior)["why"]
    reasons += taste.fit(picks_of(readings, lambda r: -taste.exact(r), 60), readings, prior)["why"]
    flat = {"weights": {k: 0.25 * v for k, v in prior.items()}, "gains": {}}
    reasons += taste.usable(flat, readings, {"mine": 0.4, "prior": 0.8, "n": 50})[1] + taste.usable(flat, readings, {"mine": None, "prior": None, "n": 0})[1]
    assert len(reasons) >= 5
    for w in reasons:
        assert not re.search(r"rank|profile|prior", w, re.I) and w.endswith("Keep picking.") or w.endswith("yet."), w


HOUSE = Path(__file__).resolve().parents[2] / "data" / "tune"


@pytest.mark.skipif(not (HOUSE / "house" / "picks.jsonl").exists(), reason="needs the house picks, which are not in the repository")
def test_the_house_picks_stay_usable_at_054_or_more():
    readings = json.loads((HOUSE / "readings.json").read_text())
    picks = [json.loads(line) for line in (HOUSE / "house" / "picks.jsonl").read_text().splitlines() if line.strip()]
    out = taste.fit(picks, readings, taste.default_weights())
    assert out["usable"] is True and out["agreement"]["mine"] >= 0.54, (out["agreement"], out["why"])


def test_the_pooling_and_the_gain_pull_are_chosen_on_held_out_designs_like_the_temperature(monkeypatch):
    readings = pool(40)
    prior = taste.default_weights()
    picks = planted(readings, prior, n=60)
    seen = []

    def judge(best):
        def fake(F, S, win, lose, touch, w0, lo, hi, groups, family, penalty, boost, pool_, gain_pull):
            seen.append((family is not None, pool_, gain_pull))
            return (-(0.9 if (family is not None, pool_, gain_pull) == best else 0.5), 0.0)      # the held-out share of right picks of that setting
        return fake
    for best in ((False, 1.0, 1.0), (True, 10.0, 1000.0), (True, 1.0, 100.0)):
        monkeypatch.setattr(taste, "_held_out", judge(best))
        out = taste.fit(picks, readings, prior)
        assert (out["pooling"] is not None, out["pooling"] or 1.0, out["gain_pull"]) == best, (best, out["pooling"], out["gain_pull"])
    tried = set(seen)
    assert (False, 1.0, 1.0) in tried and (True, 1.0, 100.0) in tried and (True, 10.0, 1000.0) in tried          # none, two strengths, three gain pulls
    assert {gp for _, _, gp in tried} >= {1.0, 100.0, 1000.0}
