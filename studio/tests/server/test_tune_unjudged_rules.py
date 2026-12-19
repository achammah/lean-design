"""A rule of the library that the engine cannot judge (no entry in engine/data/rules.json, so no verdict in any engine reading) has no effect on a
fitted weight or on a score, house or personal, and no list of weights shows it. The engine here is the real one, the library list is made up."""
import json
import random

import pytest

from engine import taste as et
from server import service, taste

EXTRA = {f"XTRA-{i}": 3.0 for i in range(1, 14)}      # 13 library rules with weight 3 (the engine counts an unknown rule at 2) and no engine data


def library(with_extra):
    cards = [{"id": r, "title": f"Rule {r}", "say": f"Say {r}", "weight": w} for r, w in sorted(et.default_weights().items())]
    cards += [{"id": r, "title": f"Rule {r}", "say": f"Say {r}", "weight": w} for r, w in EXTRA.items()] if with_extra else []
    return cards


def world():
    """40 designs with verdicts on the first 60 rules of the engine, 100 picks, and one more reading that also holds a verdict on each extra rule."""
    rnd, rules = random.Random(9), sorted(et.default_weights())[:60]
    readings = {f"d{k:02d}": {"verdicts": {r: {"v": rnd.choices(["broken", "kept", "partly"], [k % 20 + 1, 12, 3])[0], "p": 0.9} for r in rules}} for k in range(40)}
    stray = {"verdicts": {**readings["d00"]["verdicts"], **{r: {"v": "broken", "p": 0.9} for r in EXTRA}}}
    broken = lambda i: sum(readings[i]["verdicts"][r]["v"] == "broken" for r in rules[:6])
    ids = sorted(readings)
    picks = []
    for _ in range(100):
        a, b = rnd.sample(ids, 2)
        picks.append({"a": a, "b": b, "winner": a if broken(a) <= broken(b) else b})
    return readings, picks, stray


def fitted(monkeypatch, with_extra):
    monkeypatch.setattr(service, "rules_list", lambda: library(with_extra))
    readings, picks, stray = world()
    profile = et.fit(picks, readings, taste._default_prior())
    return profile, [et.score(r, profile) for r in list(readings.values())[:10] + [stray]], et.exact(stray, profile)


def test_thirteen_extra_library_rules_change_no_fitted_weight_and_no_score(env, monkeypatch):
    with_x, scores_x, exact_x = fitted(monkeypatch, True)
    without, scores_0, exact_0 = fitted(monkeypatch, False)
    assert scores_x == scores_0 and exact_x == exact_0, (scores_x, scores_0, exact_x, exact_0)
    assert with_x["usable"] == without["usable"] and with_x["agreement"] == without["agreement"] and with_x["curve"] == without["curve"]
    assert {r: w for r, w in with_x["weights"].items() if r not in EXTRA} == without["weights"]
    assert not set(with_x["weights"]) & set(EXTRA), "a rule the engine cannot judge stands among the fitted weights"
    assert with_x["gains"] == without["gains"]


def test_the_list_of_weights_names_no_rule_without_engine_data(env, monkeypatch):
    monkeypatch.setattr(service, "rules_list", lambda: library(True))
    pid = "own"
    person = taste._person_dir(pid)
    person.mkdir(parents=True, exist_ok=True)
    weights = {**et.default_weights(), **EXTRA}
    (person / "weights.json").write_text(json.dumps({"weights": weights, "gains": {"XTRA-1": 0.3}, "usable": True, "why": None, "picks": 100,
                                                      "agreement": {"mine": 0.7, "prior": 0.6, "n": 80}}))
    rows = taste.weights_table(pid)
    known = set(et.default_weights())
    assert rows and {r["rule"] for r in rows if r["kind"] == "fault"} == known
    assert [r["rule"] for r in rows if r["rule"] not in known] == []
    moved = taste.moved({"weights": {**weights, "XTRA-2": 9.0}, "gains": {"XTRA-1": 0.3}}, {"weights": weights, "gains": {}})
    assert [m["rule"] for m in moved if m["rule"] not in known] == []
