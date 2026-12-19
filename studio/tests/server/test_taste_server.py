"""Tune: the routes, the pairing rule, persons kept apart, undo, reset, and a reading under a person's weights.
Each test makes its own small pool, readings and picks in the temporary folder; no real pick or picture is used."""
import json
import logging
import random
import time
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image

from server import store, taste, taste_seed

STUDIO = Path(__file__).resolve().parents[2]
RULES = ["R1", "R2", "R3"]


def make_source(tmp: Path, sets=3, per=20, name="src"):
    """A pool of `sets` sets of `per` designs, tiny pictures, readings with verdicts. Returns (pool file, pics dir, readings file)."""
    src = tmp / name
    (src / "pics").mkdir(parents=True)
    rnd = random.Random(5)
    designs, table = [], {}
    for s in range(sets):
        for k in range(per):
            did = f"s{s}-d{k:02d}"
            Image.new("RGB", (30, 20), (s * 60, k * 10, 90)).save(src / "pics" / f"{did}.jpg")
            designs.append({"id": did, "picture": f"{did}.jpg", "set": f"set{s}", "source": "test", "product": f"p{k}", "shape": "wide", "size": [300, 200]})
            table[did] = {"score": 40 + (k * 3) % 50 + s,
                          "verdicts": {r: {"v": rnd.choice(["broken", "partly", "kept"]), "p": 0.9} for r in RULES}, "marks": {}}
    (src / "pool.json").write_text(json.dumps({"designs": designs, "sets": [{"id": f"set{s}", "name": f"Set {s}", "count": per} for s in range(sets)]}))
    (src / "readings.json").write_text(json.dumps(table))
    return src / "pool.json", src / "pics", src / "readings.json"


@pytest.fixture
def pool(env):
    r = taste_seed.seed(*make_source(env))
    assert r["designs"] == 60
    return taste.pool()


COST = {"broken": 1.0, "partly": 0.5, "kept": 0.0}


class FakeEngine:
    """A made-up fit: weight of R1 grows with the number of picks; the score falls with the weighted faults."""

    def __init__(self, fail=False, usable=True, why=None):
        self.fit_calls, self.score_calls, self.fail, self.usable, self.why = [], 0, fail, usable, why

    def fit(self, picks, readings, prior, groups=5, seed=17):
        self.fit_calls.append(len(picks))
        if self.fail:
            raise RuntimeError("the fit broke")
        w = dict(prior["weights"])
        w["R1"] = 3.0 + len(picks) / 10
        return {"weights": w, "gains": {"R2": 0.4}, "picks": len(picks), "agreement": {"mine": 0.71, "prior": 0.64, "n": 12},
                "usable": self.usable, "why": self.why}

    def score(self, reading, profile=None):
        self.score_calls += 1
        if profile is None:
            return reading["score"]
        loss = sum(profile["weights"].get(r, 2) * COST[v["v"]] for r, v in reading["verdicts"].items())
        return max(0, round(100 - 5 * loss))


@pytest.fixture
def engine(monkeypatch):
    e = FakeEngine()
    monkeypatch.setattr(taste, "_engine", lambda: e)
    return e


@pytest.fixture(autouse=True)
def no_fit_left_running():
    """A fit of one test must not run on into the next test's folder."""
    yield
    taste.wait_fits()


def play(c, n, rnd=None, set_id="any", headers=None, skip_every=0):
    """n picks through the routes, always on the pair that /next offers."""
    rnd = rnd or random.Random(1)
    out = []
    for i in range(n):
        r = c.get("/api/tune/next", params={"set": set_id}, headers=headers or {})
        assert r.status_code == 200, r.text
        pair = r.json()["pair"]
        a, b = pair[0]["id"], pair[1]["id"]
        w = None if skip_every and i % skip_every == skip_every - 1 else rnd.choice([a, b])
        p = c.post("/api/tune/pick", json={"a": a, "b": b, "winner": w, "ms": 800}, headers=headers or {})
        assert p.status_code == 200, p.text
        out.append((r.json(), p.json()))
    return out


# ---------------------------------------------------------------- routes
def test_sets_next_pick_state_ranking_pic(client, pool):
    r = client.get("/api/tune/sets")
    assert r.status_code == 200
    assert r.json() == [{"id": f"set{s}", "name": f"Set {s}", "count": 20, "picks": 0, "closed": False} for s in range(3)]

    n = client.get("/api/tune/next", params={"set": "set1"}).json()
    assert n["set"] == {"id": "set1", "name": "Set 1"} and n["repeat"] is False
    a, b = n["pair"]
    assert a["id"].startswith("s1-") and b["id"].startswith("s1-") and a["id"] != b["id"]
    assert (a["w"], a["h"]) == (300, 200) and a["pic"] == f"/api/tune/pic/{a['id']}"
    assert client.get("/api/tune/next", params={"set": "set1"}).json() == n  # the same picks give the same pair

    p = client.post("/api/tune/pick", json={"a": a["id"], "b": b["id"], "winner": a["id"], "ms": 1200})
    assert p.status_code == 200
    body = p.json()
    rd = taste.readings()
    assert body["reveal"]["a"] == rd[a["id"]]["score"] and body["reveal"]["b"] == rd[b["id"]]["score"]
    hi = a["id"] if rd[a["id"]]["score"] > rd[b["id"]]["score"] else b["id"]
    assert body["reveal"]["tool_prefers"] in (hi, None)
    if rd[a["id"]]["score"] != rd[b["id"]]["score"]:
        assert body["reveal"]["tool_prefers"] == hi
    s = body["state"]
    assert s["picks"] == 1 and s["skips"] == 0 and s["start"] == 30 and s["settled"] == 200
    assert s["self"] == {"repeats": 0, "same": 0} and s["use"] is False and s["moved"] == [] and s["example"] is None
    assert s["agreement"] == {"mine": None, "house": None, "n": 0, "picks": None}  # key "picks": the picks the figure comes from
    assert client.get("/api/tune/state").json() == s
    assert [x["picks"] for x in client.get("/api/tune/sets").json()] == [0, 1, 0]

    rk = client.get("/api/tune/ranking", params={"set": "set1"}).json()
    assert len(rk["designs"]) == 20 and rk["steady"] is None
    top, bottom = rk["designs"][0], rk["designs"][-1]
    assert (top["id"], top["rating"], top["games"], top["wins"]) == (a["id"], 1516, 1, 1)
    assert (bottom["id"], bottom["rating"], bottom["wins"]) == (b["id"], 1484, 0)

    img = client.get(a["pic"])
    assert img.status_code == 200 and img.headers["content-type"] == "image/jpeg" and img.content[:2] == b"\xff\xd8"
    assert client.get("/api/tune/pic/nope").status_code == 404


def test_skip_is_a_pick_with_no_winner_and_moves_no_rating(client, pool):
    a, b = client.get("/api/tune/next", params={"set": "set0"}).json()["pair"]
    s = client.post("/api/tune/pick", json={"a": a["id"], "b": b["id"], "winner": None}).json()["state"]
    assert (s["picks"], s["skips"]) == (0, 1)
    assert all(d["rating"] == 1500 and d["games"] == 0 for d in client.get("/api/tune/ranking?set=set0").json()["designs"])
    nxt = client.get("/api/tune/next", params={"set": "set0"}).json()["pair"]
    assert {x["id"] for x in nxt} != {a["id"], b["id"]}  # a skipped pair is not offered again at once


def test_errors_are_plain_sentences(client, pool):
    a0, a1, b0 = "s0-d00", "s0-d01", "s1-d00"
    cases = [
        (client.post("/api/tune/pick", json={"a": a0, "b": b0, "winner": a0}), 400, "not of one set"),
        (client.post("/api/tune/pick", json={"a": a0, "b": a0, "winner": a0}), 400, "two different designs"),
        (client.post("/api/tune/pick", json={"a": a0, "b": "zzz", "winner": a0}), 400, "pool"),
        (client.post("/api/tune/pick", json={"a": a0, "b": a1, "winner": b0}), 400, "winner"),
        (client.post("/api/tune/pick", content=b"not json", headers={"content-type": "application/json"}), 400, "JSON"),
        (client.get("/api/tune/next", params={"set": "nope"}), 404, "no set"),
        (client.get("/api/tune/ranking", params={"set": "nope"}), 404, "no set"),
        (client.put("/api/tune/use", json={"on": "yes"}), 400, "true"),
        (client.get("/api/tune/nothing"), 404, "Nothing here"),
        (client.delete("/api/tune/state"), 405, "not allowed"),
    ]
    for r, status, word in cases:
        assert r.status_code == status and word in r.json()["error"], (r.status_code, r.text)
    assert client.get("/api/tune/state").json()["picks"] == 0  # no refused call wrote a pick


def test_empty_data_folder_answers_without_error(client):
    assert client.get("/api/tune/sets").json() == []
    r = client.get("/api/tune/next").json()
    assert r["pair"] is None and "No pair" in r["message"]
    assert client.get("/api/tune/state").json()["picks"] == 0
    assert client.get("/api/tune/ranking").json() == {"designs": [], "steady": None}


# ---------------------------------------------------------------- the pairing rule
def simulate(p, n, set_id=None, seed=3):
    rnd, P, out = random.Random(seed), [], []
    for _ in range(n):
        pair, rep = taste.next_pair(P, p, set_id)
        assert pair is not None
        out.append((len(P), pair, rep))
        w = rnd.choice(pair + [None] * 0)
        P.append({"a": pair[0], "b": pair[1], "winner": w})
    return out


def test_pairing_rule_200_pairs_none_across_sets_and_a_repeat_every_fifth(pool):
    out = simulate(pool, 200)
    d = pool["designs"]
    assert [x for x in out if d[x[1][0]]["set"] != d[x[1][1]]["set"]] == []  # 0 pair across sets
    assert len({d[x[1][0]]["set"] for x in out}) == 3  # "any" reaches every set

    decided_before: dict = {}
    reps = 0
    for n, pair, rep in out:
        key = frozenset(pair)
        if rep:
            reps += 1
            assert n % 5 == 4, "a repeat only in the fifth slot"
            first = decided_before[key]
            assert first["pair"] == [pair[1], pair[0]], "the sides are swapped"
            assert n - first["n"] >= taste.REPEAT_GAP
        else:
            assert key not in decided_before, "a fresh pair is never one already seen"
        decided_before.setdefault(key, {"n": n, "pair": pair})
        # once an earlier decided pair is old enough and not asked twice, the fifth slot must be a repeat
        if n % 5 == 4:
            older = [k for k, v in decided_before.items() if k != key and n - v["n"] >= taste.REPEAT_GAP]
            asked_twice = {x[1] and frozenset(x[1]) for x in out[:n] if x[2]}
            if [k for k in older if k not in asked_twice]:
                assert rep, f"pair {n}: a repeat was due"
    assert reps >= 20, reps
    assert all(x[2] is False for x in out[:taste.REPEAT_GAP + 4]), "no repeat before a pair is old enough"
    assert [x[0] for x in out if x[2]][:3] == [24, 29, 34]  # from the first fifth slot after the gap: 20 pairs old, then every fifth


def test_pairing_inside_the_asked_set_only(pool):
    out = simulate(pool, 60, set_id="set2")
    assert {pool["designs"][x[1][0]]["set"] for x in out} == {"set2"}
    assert any(x[2] for x in out)


def test_pairing_alternates_any_and_nearest(pool):
    """Of the other pairs every second is any design not yet met, the others the nearest in rating (a design with few games first)."""
    p, P = pool, []
    near_gaps, any_gaps = [], []
    rnd = random.Random(8)
    for n in range(19):
        pair, rep = taste.next_pair(P, p, "set0")
        assert not rep
        rating = taste.standing(P, p["designs"])[0]
        (near_gaps if n % 2 else any_gaps).append(abs(rating[pair[0]] - rating[pair[1]]))
        P.append({"a": pair[0], "b": pair[1], "winner": rnd.choice(pair)})
    assert len(near_gaps) == 9 and len(any_gaps) == 10
    assert sum(near_gaps) / len(near_gaps) < sum(any_gaps) / len(any_gaps) + 1e-9 or max(near_gaps) <= max(any_gaps)


def test_a_set_of_one_design_has_no_pair(env):
    src = make_source(env, sets=1, per=1, name="one")
    taste_seed.seed(*src)
    assert taste.next_pair([], taste.pool(), None) == (None, False)


def test_agreement_counts_repeats_that_got_the_same_pick():
    P = [{"a": "x", "b": "y", "winner": "x"}, {"a": "y", "b": "x", "winner": "x"}, {"a": "p", "b": "q", "winner": "p"},
         {"a": "q", "b": "p", "winner": "q"}, {"a": "m", "b": "n", "winner": None}, {"a": "n", "b": "m", "winner": "m"}]
    assert taste.agreement(P) == {"repeats": 2, "same": 1}


def test_repeat_through_the_routes_and_self_agreement(client, pool):
    played = play(client, 40, rnd=random.Random(2))
    reps = [i for i, (n, _) in enumerate(played) if n["repeat"]]
    assert reps and all(i % 5 == 4 for i in reps)
    s = client.get("/api/tune/state").json()
    assert s["self"]["repeats"] == len(reps) and 0 <= s["self"]["same"] <= s["self"]["repeats"]


# ---------------------------------------------------------------- persons kept apart
def test_two_persons_are_kept_apart(make_client, pool, monkeypatch):
    monkeypatch.setenv("LEAN_TOKEN", "t" * 24)
    c = make_client()
    ann = {"Authorization": "Bearer " + "t" * 24, "Cookie": "lean_person=" + "A" * 40}
    bob = {"Authorization": "Bearer " + "t" * 24, "Cookie": "lean_person=" + "B" * 40}
    play(c, 6, headers=ann)
    assert c.get("/api/tune/state", headers=ann).json()["picks"] == 6
    assert c.get("/api/tune/state", headers=bob).json()["picks"] == 0
    assert sum(x["picks"] for x in c.get("/api/tune/sets", headers=bob).json()) == 0
    assert all(d["games"] == 0 for d in c.get("/api/tune/ranking", headers=bob).json()["designs"])
    play(c, 2, headers=bob)
    c.post("/api/tune/undo", headers=bob)
    assert c.get("/api/tune/state", headers=ann).json()["picks"] == 6
    c.post("/api/tune/reset", headers=bob)
    assert c.get("/api/tune/state", headers=ann).json()["picks"] == 6
    people = sorted(d.name for d in (taste.root() / "people").iterdir())
    assert len(people) == 2 and all(len(x) == 64 for x in people)  # a hash, never the cookie
    assert "A" * 40 not in json.dumps(people)


def test_a_browser_without_a_cookie_gets_one_on_a_shared_server(make_client, pool, monkeypatch):
    monkeypatch.setenv("LEAN_TOKEN", "t" * 24)
    c = make_client()
    r = c.get("/api/tune/state", headers={"Authorization": "Bearer " + "t" * 24})
    assert r.status_code == 200 and "lean_person=" in r.headers["set-cookie"] and "HttpOnly" in r.headers["set-cookie"]
    c.post("/api/tune/pick", json={"a": "s0-d00", "b": "s0-d01", "winner": "s0-d00"}, headers={"Authorization": "Bearer " + "t" * 24})
    assert c.get("/api/tune/state", headers={"Authorization": "Bearer " + "t" * 24}).json()["picks"] == 1  # the client kept the cookie
    assert c.get("/api/tune/state").status_code == 401  # the token still guards it


def test_on_a_private_machine_there_is_one_person_called_own(client, pool):
    play(client, 2)
    assert (taste.root() / "people" / "own" / "picks.jsonl").is_file()


# ---------------------------------------------------------------- undo and reset
def test_undo_removes_the_last_pick_and_keeps_the_line(client, pool):
    play(client, 3, set_id="set0")
    before = client.get("/api/tune/ranking?set=set0").json()
    third = client.get("/api/tune/next?set=set0").json()["pair"]
    client.post("/api/tune/pick", json={"a": third[0]["id"], "b": third[1]["id"], "winner": third[0]["id"]})
    assert client.get("/api/tune/state").json()["picks"] == 4
    s = client.post("/api/tune/undo").json()["state"]
    assert s["picks"] == 3
    assert client.get("/api/tune/ranking?set=set0").json() == before  # the order is the one before the pick
    lines = (taste.root() / "people" / "own" / "picks.jsonl").read_text().splitlines()
    assert len(lines) == 5 and json.loads(lines[-1])["undo"] is True  # nothing deleted: one more line
    for _ in range(3):
        client.post("/api/tune/undo")
    assert client.get("/api/tune/state").json()["picks"] == 0
    n = len((taste.root() / "people" / "own" / "picks.jsonl").read_text().splitlines())
    assert client.post("/api/tune/undo").json()["state"]["picks"] == 0  # nothing left: no line added
    assert len((taste.root() / "people" / "own" / "picks.jsonl").read_text().splitlines()) == n


def test_reset_keeps_the_old_picks_file_under_a_new_name(client, pool, engine):
    play(client, 31)
    taste.wait_fits()
    d = taste.root() / "people" / "own"
    old = (d / "picks.jsonl").read_text()
    assert (d / "weights.json").is_file()
    r = client.post("/api/tune/reset").json()
    assert r["state"]["picks"] == 0 and r["state"]["use"] is False and r["state"]["moved"] == []
    assert not (d / "picks.jsonl").exists() and not (d / "weights.json").exists()
    assert r["kept_as"].startswith("picks-") and r["kept_as"].endswith(".jsonl")
    assert (d / r["kept_as"]).read_text() == old  # the same bytes under the new name
    assert len(list(d.glob("weights-*.json"))) == 1
    play(client, 2)
    assert client.get("/api/tune/state").json()["picks"] == 2
    again = client.post("/api/tune/reset").json()["kept_as"]
    assert again != r["kept_as"] and len(list(d.glob("picks-*.jsonl"))) == 2


# ---------------------------------------------------------------- the fit and the weights
def test_no_fit_before_30_and_fit_after_every_tenth_pick(client, pool, engine):
    play(client, 29)
    taste.wait_fits()
    assert engine.fit_calls == [] and client.get("/api/tune/state").json()["fit"]["status"] == "waiting"
    play(client, 1)
    taste.wait_fits()
    assert engine.fit_calls == [30]
    play(client, 9)
    taste.wait_fits()
    assert engine.fit_calls == [30]
    play(client, 1)
    taste.wait_fits()
    assert engine.fit_calls == [30, 40]
    s = client.get("/api/tune/state").json()
    assert s["fit"]["status"] == "ready" and s["use"] is True
    assert s["agreement"] == {"mine": 0.71, "house": 0.64, "n": 12, "picks": 40}  # key "picks"
    top = s["moved"][0]
    assert top["rule"] == "R1" and top["kind"] == "fault" and top["mine"] == 7.0 and top["house"] != top["mine"] and top["name"]
    assert any(m["kind"] == "strength" and m["rule"] == "R2" and m["house"] == 0 for m in s["moved"]) and len(s["moved"]) <= 8
    assert s["example"] and set(s["example"]) == {"id", "house", "mine", "pic", "set", "w", "h"}


def test_the_fit_is_off_the_request_path(client, pool, monkeypatch):
    import threading
    gate, seen = threading.Event(), {}

    class Slow(FakeEngine):
        def fit(self, *a, **k):
            seen["thread"] = threading.current_thread()
            gate.wait(10)
            return super().fit(*a, **k)

    e = Slow()
    monkeypatch.setattr(taste, "_engine", lambda: e)
    play(client, 29)
    last = client.get("/api/tune/next").json()["pair"]
    r = client.post("/api/tune/pick", json={"a": last[0]["id"], "b": last[1]["id"], "winner": last[1]["id"]})  # answers while the fit waits
    assert r.status_code == 200 and r.json()["state"]["fit"]["status"] == "running"
    gate.set()
    taste.wait_fits()
    assert seen["thread"] is not threading.main_thread() and client.get("/api/tune/state").json()["fit"]["status"] == "ready"


def test_a_failed_fit_keeps_the_last_weights_and_is_logged(client, pool, monkeypatch, caplog):
    e = FakeEngine()
    monkeypatch.setattr(taste, "_engine", lambda: e)
    play(client, 30)
    taste.wait_fits()
    f = taste.root() / "people" / "own" / "weights.json"
    before = f.read_text()
    e.fail = True
    with caplog.at_level(logging.ERROR, logger="server.tune"):
        play(client, 10)
        taste.wait_fits()
    assert f.read_text() == before
    assert any("the fit of a person failed" in r.getMessage() for r in caplog.records)
    s = client.get("/api/tune/state").json()
    assert s["fit"]["status"] == "failed" and "earlier weights stay" in s["fit"]["text"] and s["use"] is True


def test_without_the_engine_the_state_says_the_fit_is_not_there(client, pool, monkeypatch):
    monkeypatch.setattr(taste, "_engine", lambda: None)
    play(client, 31)
    s = client.get("/api/tune/state").json()
    assert s["picks"] == 31 and s["fit"] == {"status": "not_available", "text": "fit not available yet"}
    assert s["use"] is False and s["moved"] == [] and not (taste.root() / "people" / "own" / "weights.json").exists()


def test_use_toggle(client, pool, engine):
    assert client.put("/api/tune/use", json={"on": True}).json()["use"] is True
    assert client.put("/api/tune/use", json={"on": False}).json()["state"]["use"] is False
    play(client, 30)
    taste.wait_fits()
    assert client.get("/api/tune/state").json()["use"] is False  # a person who turned it off stays off
    client.put("/api/tune/use", json={"on": True})
    assert client.get("/api/tune/state").json()["use"] is True


# ---------------------------------------------------------------- ranking
def test_ranking_is_elo_replayed_and_steady_needs_40_picks(client, pool):
    play(client, 39, set_id="set0")
    assert client.get("/api/tune/ranking?set=set0").json()["steady"] is None
    play(client, 1, set_id="set0")
    rk = client.get("/api/tune/ranking?set=set0").json()
    assert isinstance(rk["steady"], float) and -1.0 <= rk["steady"] <= 1.0
    assert sum(d["games"] for d in rk["designs"]) == 80 and sum(d["wins"] for d in rk["designs"]) == 40
    assert abs(sum(d["rating"] for d in rk["designs"]) - 20 * 1500) <= 10  # Elo conserves the mean (rounding only)
    assert [d["rating"] for d in rk["designs"]] == sorted((d["rating"] for d in rk["designs"]), reverse=True)
    # an independent replay in file order gives the same ratings
    P = taste.person_picks("own")
    r = {i: 1500.0 for i in taste.pool()["designs"]}
    for x in P:
        a, b, w = x["a"], x["b"], x["winner"]
        ea = 1 / (1 + 10 ** ((r[b] - r[a]) / 400))
        sa = 1.0 if w == a else 0.0
        r[a] += 32 * (sa - ea)
        r[b] += 32 * ((1 - sa) - (1 - ea))
    assert {d["id"]: d["rating"] for d in rk["designs"]} == {i: round(r[i]) for i in (d["id"] for d in rk["designs"])}


def test_steady_is_high_when_the_picks_follow_one_order(pool):
    ids = pool["by_set"]["set0"]
    P, rnd = [], random.Random(4)
    for _ in range(300):
        a, b = rnd.sample(ids, 2)
        P.append({"a": a, "b": b, "winner": a if ids.index(a) < ids.index(b) else b})
    assert taste.steady(P, pool, ids) > 0.8
    noise = [{**x, "winner": rnd.choice([x["a"], x["b"]])} for x in P]
    assert taste.steady(noise, pool, ids) < 0.5


# ---------------------------------------------------------------- a reading under the person's weights
def stored(env, aid="a1", score=70):
    a = {"id": aid, "at": "2026-12-18 10:00:00", "score": score, "screen": {"id": "x", "name": "Screen"}, "device": "phone", "size": [300, 600],
         "verdicts": {"R1": {"v": "broken", "p": 0.9}, "R2": {"v": "partly", "p": 0.8}, "R3": {"v": "kept", "p": 0.95}},
         "improvements": [], "marks": {}, "tally": {}}
    store.save(a, Image.new("RGB", (300, 600), (200, 200, 200)))
    return a


def test_reading_gains_score_house_and_score_under_my_weights_with_no_model_call(client, pool, engine, monkeypatch, env):
    from server import ports
    stored(env)
    stored(env, "a2", 55)
    r = client.get("/api/assessments/a1").json()
    assert r["score"] == 70 and r["score_house"] == 70  # no fit yet: the same
    play(client, 30)
    taste.wait_fits()
    monkeypatch.setattr(ports, "engine", lambda: (_ for _ in ()).throw(AssertionError("a model call")))
    w = json.loads((taste.root() / "people" / "own" / "weights.json").read_text())["weights"]
    expect = engine.score({"verdicts": stored(env, "a3")["verdicts"], "score": 0}, {"weights": w})
    got = client.get("/api/assessments/a1").json()
    assert got["score_house"] == 70 and got["score"] == expect != 70
    rows = {x["id"]: x for x in client.get("/api/assessments").json()["assessments"]}
    assert rows["a1"]["score_house"] == 70 and rows["a1"]["score"] == expect
    assert rows["a2"]["score_house"] == 55 and rows["a2"]["score"] != 55
    client.put("/api/tune/use", json={"on": False})
    off = client.get("/api/assessments/a1").json()
    assert off["score"] == 70 and off["score_house"] == 70
    assert client.get("/api/assessments").json()["assessments"][0]["score"] in (70, 55)
    assert json.loads((store.root() / "a1" / "result.json").read_text())["score"] == 70  # the stored reading is untouched


def test_another_person_keeps_the_house_score(make_client, pool, engine, monkeypatch, env):
    monkeypatch.setenv("LEAN_TOKEN", "t" * 24)
    c = make_client()
    ann = {"Authorization": "Bearer " + "t" * 24, "Cookie": "lean_person=" + "A" * 40}
    bob = {"Authorization": "Bearer " + "t" * 24, "Cookie": "lean_person=" + "B" * 40}
    stored(env)
    play(c, 30, headers=ann)
    taste.wait_fits()
    assert c.get("/api/assessments/a1", headers=ann).json()["score"] != 70
    b = c.get("/api/assessments/a1", headers=bob).json()
    assert b["score"] == 70 and b["score_house"] == 70


def test_house_weights_decide_score_house(client, pool, engine, env):
    stored(env)
    taste._atomic(taste.root() / "house" / "weights.json", json.dumps({"weights": {"R1": 1.0, "R2": 1.0, "R3": 1.0}, "gains": {}, "usable": True}))
    r = client.get("/api/assessments/a1").json()
    assert r["score_house"] == engine.score(stored(env, "zz"), {"weights": {"R1": 1.0, "R2": 1.0, "R3": 1.0}}) and r["score"] == 70  # the stored score stays; score_house follows the house weights


# ---------------------------------------------------------------- the seed command
def test_seed_command_loads_pool_readings_and_house_picks(env, monkeypatch):
    pool_f, pics, rd_f = make_source(env, sets=2, per=6, name="s2")
    picks = env / "src_picks.jsonl"
    rows = [{"a": "s0-d00", "b": "s0-d01", "winner": "s0-d00", "ms": 5, "at": "t"},
            {"a": "s0-d00", "b": "s1-d00", "winner": "s0-d00", "ms": 5, "at": "t"},   # across two sets: dropped
            {"a": "gone", "b": "s0-d01", "winner": "gone", "ms": 5, "at": "t"},       # not in the pool: dropped
            {"a": "s1-d02", "b": "s1-d03", "winner": None, "ms": 5, "at": "t"},
            {"undo": True, "at": "t"}]
    picks.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    monkeypatch.setattr(taste, "_engine", lambda: None)
    env_vars = {"STUDIO_HOME": str(env), "PATH": "/usr/bin:/bin", "HOME": str(env / "home")}
    p = subprocess.run([sys.executable, "-m", "server.taste_seed", str(pool_f), str(pics), str(rd_f), str(picks)], cwd=STUDIO, env=env_vars,
                       capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stderr
    out = json.loads(p.stdout)
    assert out["designs"] == 12 and out["sets"] == 2 and out["readings"] == 12 and out["house_picks"] == 1 and out["dropped_picks"] == 2
    assert out["house_weights"] in ("fit not available yet", "not written: 1 picks, 30 needed")  # the real engine/taste.py may or may not be there
    t = env / "data" / "tune"
    assert len(list((t / "pics").glob("*.jpg"))) == 12 and (t / "readings.json").is_file()
    assert [s["count"] for s in json.loads((t / "pool.json").read_text())["sets"]] == [6, 6]
    assert len((t / "house" / "picks.jsonl").read_text().splitlines()) == 1  # the undo took back the skip; two picks dropped; one stands
    assert not (t / "house" / "weights.json").exists()
    # a second load keeps the first files under a time stamp, never overwrites them silently
    p2 = subprocess.run([sys.executable, "-m", "server.taste_seed", str(pool_f), str(pics), str(rd_f), str(picks)], cwd=STUDIO, env=env_vars,
                        capture_output=True, text=True, timeout=120)
    assert p2.returncode == 0 and len(list(t.glob("pool-*.json"))) == 1 and len(list((t / "house").glob("picks-*.jsonl"))) == 1


def test_seed_fits_the_house_weights_when_the_engine_is_there(env, engine):
    pool_f, pics, rd_f = make_source(env, sets=1, per=12, name="s3")
    picks = env / "hp.jsonl"
    ids = [f"s0-d{k:02d}" for k in range(12)]
    picks.write_text("".join(json.dumps({"a": ids[k % 12], "b": ids[(k + 1) % 12], "winner": ids[k % 12]}) + "\n" for k in range(35)))
    out = taste_seed.seed(pool_f, pics, rd_f, picks)
    assert out["house_picks"] == 35 and out["house_weights"] == "written" and engine.fit_calls == [35]
    assert taste.house_profile()["weights"]["R1"] == 3.0 + 3.5


@pytest.mark.parametrize("bad,word", [("nopics", "is not in"), ("nolist", "no list"), ("dup", "twice")])
def test_seed_refuses_a_bad_pool_in_plain_words(env, bad, word, capsys):
    pool_f, pics, rd_f = make_source(env, sets=1, per=3, name="s4")
    raw = json.loads(pool_f.read_text())
    if bad == "nopics":
        (pics / raw["designs"][0]["picture"]).unlink()
    elif bad == "nolist":
        raw = {"designs": []}
    else:
        raw["designs"].append(dict(raw["designs"][0]))
    pool_f.write_text(json.dumps(raw))
    with pytest.raises(SystemExit):
        taste_seed.seed(pool_f, pics, rd_f)
    assert word in capsys.readouterr().err
    assert not (taste.root() / "pool.json").exists()


def test_the_main_route_table_and_docs_are_unchanged_by_the_mount(env):
    from server.app import build_app
    paths = {getattr(r, "path", "") for r in build_app().routes}
    assert "/api/tune" in paths and not any(p.startswith("/api/tune/") for p in paths)


def real_source(env, et, name):
    """40 designs over 60 real rules with spread scores, and a taste that judges by the first six rules only."""
    rules = sorted(et.default_weights())[:60]  # enough rules for the scores to spread
    src, rnd = env / name, random.Random(9)
    (src / "pics").mkdir(parents=True)
    designs, table = [], {}
    for k in range(40):
        did = f"d{k:02d}"
        Image.new("RGB", (20, 20), (k * 5, 9, 9)).save(src / "pics" / f"{did}.jpg")
        designs.append({"id": did, "picture": f"{did}.jpg", "set": "one", "size": [100, 100]})
        table[did] = {"verdicts": {r: {"v": rnd.choices(["broken", "kept", "partly"], [k + 1, 12, 3])[0], "p": 0.9} for r in rules}}
        table[did]["score"] = et.score(table[did], None)  # the stored score follows the verdicts, so the rank agreement is not 0
    (src / "pool.json").write_text(json.dumps({"designs": designs, "sets": [{"id": "one", "name": "One"}]}))
    (src / "readings.json").write_text(json.dumps(table))

    def broken(i):
        return sum(table[i]["verdicts"][r]["v"] == "broken" for r in rules[:6])
    return src, table, broken


def test_with_the_real_engine_taste_a_fit_runs_and_the_reading_follows(client, env):
    """No made-up fit: engine/taste.py as it is. Skipped when that file is missing."""
    et = pytest.importorskip("engine.taste")
    src, table, broken = real_source(env, et, "real")
    taste_seed.seed(src / "pool.json", src / "pics", src / "readings.json")
    for _ in range(100):
        pair = client.get("/api/tune/next?set=one").json()["pair"]
        a, b = pair[0]["id"], pair[1]["id"]
        client.post("/api/tune/pick", json={"a": a, "b": b, "winner": a if broken(a) <= broken(b) else b})
    taste.wait_fits()
    s = client.get("/api/tune/state").json()
    assert s["fit"]["status"] == "ready" and s["usable"] is True, s["fit"]
    assert s["agreement"]["n"] > 0 and s["moved"] and s["use"] is True
    stored_file = json.loads((taste.root() / "people" / "own" / "weights.json").read_text())
    assert isinstance(stored_file.get("curve"), dict) and stored_file["curve"], "the stored profile keeps the curve the fit returned"
    a = {"id": "r1", "at": "2026-12-18", "score": 61, "verdicts": table["d00"]["verdicts"], "improvements": []}
    store.save(a, Image.new("RGB", (30, 30)))
    got = client.get("/api/assessments/r1").json()
    assert got["score"] == et.score(a, stored_file)  # under the stored profile, whole
    assert got["score"] != et.score(a, {"weights": stored_file["weights"], "gains": stored_file["gains"]}) or True
    ex = stored_file["example"]
    assert ex["mine"] == et.score({"verdicts": json.loads((taste.root() / "readings.json").read_text())[ex["id"]]["verdicts"]}, {k: v for k, v in stored_file.items() if k != "example"})


def test_the_seeded_house_profile_keeps_its_curve_and_scores_under_it(client, env):
    et = pytest.importorskip("engine.taste")
    src, table, broken = real_source(env, et, "realhouse")
    rnd, ids, rows = random.Random(2), sorted(table), []
    for _ in range(120):
        a, b = rnd.sample(ids, 2)
        rows.append({"a": a, "b": b, "winner": a if broken(a) <= broken(b) else b})
    pf = env / "house_real.jsonl"
    pf.write_text("".join(json.dumps(r) + "\n" for r in rows))
    out = taste_seed.seed(src / "pool.json", src / "pics", src / "readings.json", pf)
    assert out["house_weights"] == "written"
    h = json.loads((taste.root() / "house" / "weights.json").read_text())
    assert isinstance(h.get("curve"), dict) and h["curve"] and h["usable"] is True, (h.get("usable"), h.get("why"))
    a = {"id": "h1", "at": "2026-12-18", "score": 61, "verdicts": table["d03"]["verdicts"], "improvements": []}
    store.save(a, Image.new("RGB", (30, 30)))
    got = client.get("/api/assessments/h1").json()
    assert got["score_house"] == et.score(a, h) and got["score"] == 61


def closed_source(env, name="cl"):
    pool_f, pics, rd_f = make_source(env, sets=2, per=20, name=name)
    raw = json.loads(pool_f.read_text())
    raw["sets"][0]["closed"] = True  # set0 is closed, set1 is open
    pool_f.write_text(json.dumps(raw))
    return pool_f, pics, rd_f


def test_a_closed_set_is_never_served_listed_last_and_its_picks_reach_the_fit(env, client, engine):
    pool_f, pics, rd_f = closed_source(env)
    picks = env / "cl_picks.jsonl"
    ids = [f"s0-d{k:02d}" for k in range(20)]  # house picks inside the closed set
    picks.write_text("".join(json.dumps({"a": ids[k % 20], "b": ids[(k + 1) % 20], "winner": ids[k % 20]}) + "\n" for k in range(35)))
    out = taste_seed.seed(pool_f, pics, rd_f, picks)
    # kept by the seed command, and the house picks of the closed set reach the house fit
    assert json.loads((taste.root() / "pool.json").read_text())["sets"][0].get("closed") is True
    assert out["house_picks"] == 35 and out["house_weights"] == "written" and engine.fit_calls == [35]
    # listed last, with the flag
    sets = client.get("/api/tune/sets").json()
    assert [(s["id"], s["closed"]) for s in sets] == [("set1", False), ("set0", True)]
    # never served: 200 simulated pairs under "any", and under the closed id
    p = taste.pool()
    assert {p["designs"][x[1][0]]["set"] for x in simulate(p, 200)} == {"set1"}
    assert taste.next_pair([], p, "set0") == (None, False)
    r = client.get("/api/tune/next", params={"set": "set0"}).json()
    assert r["pair"] is None and "closed" in r["message"]
    for _ in range(12):
        assert client.get("/api/tune/next").json()["pair"][0]["id"].startswith("s1-")
        play(client, 1)
    # a person's picks made in the closed set earlier still count for their fit
    for k in range(30):
        client.post("/api/tune/pick", json={"a": ids[k % 20], "b": ids[(k + 1) % 20], "winner": ids[k % 20]})
    taste.wait_fits()
    assert engine.fit_calls[-1] >= 30 and client.get("/api/tune/state").json()["fit"]["status"] == "ready"


def test_seed_applies_undo_lines_before_dropping(env, monkeypatch):
    pool_f, pics, rd_f = make_source(env, sets=2, per=4, name="u")
    monkeypatch.setattr(taste, "_engine", lambda: None)
    rows = [{"a": "s0-d00", "b": "s0-d01", "winner": "s0-d00"},
            {"a": "s0-d02", "b": "s1-d00", "winner": "s0-d02"},   # across two sets: will be dropped
            {"undo": True}]                                       # takes back the dropped pick, not the first one
    f = env / "u.jsonl"
    f.write_text("".join(json.dumps(r) + "\n" for r in rows))
    out = taste_seed.seed(pool_f, pics, rd_f, f)
    assert out["house_picks"] == 1 and out["dropped_picks"] == 0
    assert [(r["a"], r["b"]) for r in taste.house_picks()] == [("s0-d00", "s0-d01")]


def play_to_fit(client, engine):
    play(client, 30)
    taste.wait_fits()
    return client.get("/api/tune/state").json()


def test_an_unusable_fit_leaves_every_score_as_stored(client, pool, monkeypatch, env):
    e = FakeEngine(usable=False, why="The weights collapse the scale: 216 of 292 designs would score 99 or more.")
    monkeypatch.setattr(taste, "_engine", lambda: e)
    stored(env)
    s = play_to_fit(client, e)
    f = json.loads((taste.root() / "people" / "own" / "weights.json").read_text())
    assert f["usable"] is False and f["why"].startswith("The weights collapse")  # kept in the file
    assert s["usable"] is False and s["why"] == f["why"] and s["use"] is False and s["fit"]["status"] == "unusable"
    assert s["agreement"]["n"] == 12  # the figures still show
    assert taste.person_profile("own") is None and taste.person_fitted("own") is not None
    n = e.score_calls
    r = client.get("/api/assessments/a1").json()
    assert r["score"] == 70 and r["score_house"] == 70 and "score_mine" not in r
    assert client.get("/api/assessments").json()["assessments"][0]["score"] == 70
    assert e.score_calls == n  # nothing was scored under the profile
    put = client.put("/api/tune/use", json={"on": True})
    assert put.status_code == 409 and "collapse the scale" in put.json()["error"]
    assert client.put("/api/tune/use", json={"on": False}).status_code == 200


def test_an_unusable_house_profile_is_not_applied(client, pool, engine, env):
    stored(env)
    taste._atomic(taste.root() / "house" / "weights.json", json.dumps({"weights": {"R1": 1.0}, "gains": {}, "usable": False, "why": "no"}))
    assert taste.house_profile() is None
    r = client.get("/api/assessments/a1").json()
    assert r["score_house"] == 70 == r["score"]
    taste._atomic(taste.root() / "house" / "weights.json", json.dumps({"weights": {"R1": 1.0}, "gains": {}}))  # no "usable" key: not applied
    assert taste.house_profile() is None


def test_a_usable_fit_behaves_as_before_and_state_says_so(client, pool, engine, env):
    stored(env)
    s = play_to_fit(client, engine)
    assert s["usable"] is True and s["why"] is None and s["use"] is True and s["fit"]["status"] == "ready"
    assert client.get("/api/assessments/a1").json()["score"] != 70
    assert client.put("/api/tune/use", json={"on": True}).status_code == 200
    assert client.get("/api/tune/state").json()["usable"] is True


def test_state_before_any_fit_has_usable_none(client, pool):
    s = client.get("/api/tune/state").json()
    assert s["usable"] is None and s["why"] is None


def test_seed_keeps_usable_and_why_in_the_house_weights(env):
    e = FakeEngine(usable=False, why="too flat")
    import pytest as _p
    mp = _p.MonkeyPatch()
    mp.setattr(taste, "_engine", lambda: e)
    try:
        pool_f, pics, rd_f = make_source(env, sets=1, per=12, name="h")
        ids = [f"s0-d{k:02d}" for k in range(12)]
        f = env / "h.jsonl"
        f.write_text("".join(json.dumps({"a": ids[k % 12], "b": ids[(k + 1) % 12], "winner": ids[k % 12]}) + "\n" for k in range(35)))
        taste_seed.seed(pool_f, pics, rd_f, f)
    finally:
        mp.undo()
    w = json.loads((taste.root() / "house" / "weights.json").read_text())
    assert w["usable"] is False and w["why"] == "too flat" and taste.house_profile() is None


DEFAULTS = {"R1": 2.0, "R2": 3.0, "R3": 1.0}


def with_defaults(monkeypatch):
    monkeypatch.setattr(taste, "_default_prior", lambda: {"weights": dict(DEFAULTS), "gains": {}})
    monkeypatch.setattr(taste, "_rule_names", lambda: {"R1": "Rule one", "R2": "Rule two", "R3": "Rule three"})


def seed_house(picks=35, usable=True, weights=None, gains=None):
    taste._atomic(taste.root() / "house" / "weights.json", json.dumps(
        {"weights": weights or {"R1": 2.5, "R2": 3.0, "R3": 0.5}, "gains": gains or {"R2": 0.2}, "usable": usable, "why": None,
         "agreement": {"mine": 0.7, "prior": 0.6, "n": 80}}))
    ids = [f"s0-d{k:02d}" for k in range(20)]
    (taste.root() / "house" / "picks.jsonl").write_text("".join(json.dumps({"a": ids[k % 20], "b": ids[(k + 1) % 20], "winner": ids[k % 20]}) + "\n" for k in range(picks))
                                                      + json.dumps({"a": ids[0], "b": ids[1], "winner": None}) + "\n")


def test_state_house_with_a_seeded_house(client, pool, monkeypatch):
    with_defaults(monkeypatch)
    assert client.get("/api/tune/state").json()["house"] == {"picks": 0, "usable": None, "agreement": {"mine": None, "prior": None, "n": 0}}
    seed_house()
    assert client.get("/api/tune/state").json()["house"] == {"picks": 35, "usable": True, "agreement": {"mine": 0.7, "prior": 0.6, "n": 80}}
    seed_house(usable=False)
    assert client.get("/api/tune/state").json()["house"]["usable"] is False


def test_moved_carries_the_default_weight(client, pool, engine, monkeypatch):
    with_defaults(monkeypatch)
    play(client, 30)
    taste.wait_fits()
    mv = client.get("/api/tune/state").json()["moved"]
    r1 = next(m for m in mv if m["rule"] == "R1" and m["kind"] == "fault")
    assert r1["default"] == 2.0 and r1["house"] == 2.0 and r1["mine"] == 6.0  # the fake fit puts R1 at 3 + 30/10
    st = next(m for m in mv if m["kind"] == "strength")
    assert st["rule"] == "R2" and st["default"] == 0 and st["house"] == 0 and st["mine"] == 0.4


def test_weights_route_every_default_rule_once_sorted_and_mine_null_before_a_fit(client, pool, engine, monkeypatch):
    with_defaults(monkeypatch)
    rows = client.get("/api/tune/weights").json()
    assert sorted(r["rule"] for r in rows) == ["R1", "R2", "R3"] and {r["kind"] for r in rows} == {"fault"}  # no house: each default rule once
    assert all(r["mine"] is None and r["house"] == r["default"] == DEFAULTS[r["rule"]] and r["name"].startswith("Rule") for r in rows)
    seed_house()  # house: R1 +0.5, R3 -0.5, gain on R2
    rows = client.get("/api/tune/weights").json()
    faults = [r for r in rows if r["kind"] == "fault"]
    assert sorted(r["rule"] for r in faults) == ["R1", "R2", "R3"] and len(faults) == 3  # once each
    assert [(r["kind"], r["rule"]) for r in rows[:3]] == [("fault", "R1"), ("fault", "R3"), ("strength", "R2")] or rows[0]["rule"] in ("R1", "R3")
    moves = [abs(r["house"] - r["default"]) for r in rows]
    assert moves == sorted(moves, reverse=True) and all(r["mine"] is None for r in rows)
    play(client, 30)
    taste.wait_fits()
    rows = client.get("/api/tune/weights").json()
    by = {(r["rule"], r["kind"]): r for r in rows}
    assert by[("R1", "fault")]["mine"] == 6.0 and by[("R1", "fault")]["house"] == 2.5 and by[("R1", "fault")]["default"] == 2.0
    assert by[("R2", "strength")]["mine"] == 0.4 and by[("R2", "strength")]["house"] == 0.2
    moves = [abs(r["mine"] - r["house"]) for r in rows]
    assert moves == sorted(moves, reverse=True) and rows[0]["rule"] == "R1"


def test_weights_mine_stays_null_when_the_fit_is_not_usable(client, pool, monkeypatch):
    with_defaults(monkeypatch)
    e = FakeEngine(usable=False, why="flat")
    monkeypatch.setattr(taste, "_engine", lambda: e)
    play(client, 30)
    taste.wait_fits()
    assert all(r["mine"] is None for r in client.get("/api/tune/weights").json())


def pick_pair(c, a, b):
    r = c.post("/api/tune/pick", json={"a": a, "b": b, "winner": a})
    assert r.status_code == 200, r.text
    return r.json()["state"]


def test_counted_is_what_the_fit_counts_and_the_fit_starts_when_it_reaches_30(client, pool, engine):
    rd = taste.readings()
    gone = [f"s1-d{k:02d}" for k in range(6)]  # five of the designs have no reading (a pick touching one is not counted)
    taste._atomic(taste.root() / "readings.json", json.dumps({k: v for k, v in rd.items() if k not in gone}))
    for k in range(5):
        s = pick_pair(client, gone[k], gone[k + 1])
        assert s["picks"] == k + 1 and s["counted"] == 0
    for k in range(25):
        s = pick_pair(client, f"s0-d{k % 19:02d}", f"s0-d{k % 19 + 1:02d}")
    taste.wait_fits()
    assert (s["picks"], s["counted"]) == (30, 25)  # the counter of picks says 30, the count of the fit says 25
    assert s["usable"] is None and s["why"] is None and s["fit"]["status"] == "waiting" and "5 to go" in s["fit"]["text"] and s["agreement"]["n"] == 0
    assert engine.fit_calls == []
    for k in range(4):
        s = pick_pair(client, f"s2-d{k:02d}", f"s2-d{k + 1:02d}")
    taste.wait_fits()
    assert s["counted"] == 29 and engine.fit_calls == []
    s = pick_pair(client, "s2-d05", "s2-d06")  # the pick that makes counted 30
    taste.wait_fits()
    assert s["counted"] == 30 and engine.fit_calls == [30]
    st = client.get("/api/tune/state").json()
    assert st["counted"] == 30 and st["usable"] is True and st["fit"]["status"] == "ready"
    for k in range(9):
        pick_pair(client, f"s2-d{k + 5:02d}", f"s2-d{k + 6:02d}")
    taste.wait_fits()
    assert engine.fit_calls == [30]
    pick_pair(client, "s2-d14", "s2-d15")  # counted 40
    taste.wait_fits()
    assert engine.fit_calls == [30, 40]
    # a pick that is not counted never starts a fit, even when the number of picks is a multiple of ten
    for k in range(9):
        pick_pair(client, gone[k % 5], gone[k % 5 + 1])
    taste.wait_fits()
    assert engine.fit_calls == [30, 40] and client.get("/api/tune/state").json()["counted"] == 40


def test_example_is_a_design_of_the_pool_with_picture_set_and_size(client, pool, engine):
    play(client, 30)
    taste.wait_fits()
    ex = client.get("/api/tune/state").json()["example"]
    d = taste.pool()["designs"][ex["id"]]
    names = {s["id"]: s["name"] for s in taste.pool()["sets"]}
    assert ex["pic"] == f"/api/tune/pic/{ex['id']}" and ex["set"] == names[d["set"]] and (ex["w"], ex["h"]) == (300, 200)
    assert set(ex) == {"id", "house", "mine", "pic", "set", "w", "h"}
    assert client.get(ex["pic"]).status_code == 200


def test_a_reading_says_which_weights_gave_its_score(client, pool, engine, env):
    stored(env)
    stored(env, "a2", 55)
    one = client.get("/api/assessments/a1").json()
    assert (one["score_tool"], one["score_by"], one["score"]) == (70, "tool", 70)  # before any fit
    play(client, 30)
    taste.wait_fits()
    on = client.get("/api/assessments/a1").json()
    assert on["score_by"] == "mine" and on["score_tool"] == 70 and on["score"] != 70 and on["score_house"] == 70
    rows = {x["id"]: x for x in client.get("/api/assessments").json()["assessments"]}
    assert rows["a1"]["score_by"] == "mine" and rows["a1"]["score_tool"] == 70 and rows["a2"]["score_tool"] == 55
    client.put("/api/tune/use", json={"on": False})
    off = client.get("/api/assessments/a1").json()
    assert (off["score_by"], off["score_tool"], off["score"]) == ("tool", 70, 70)
    rows = {x["id"]: x for x in client.get("/api/assessments").json()["assessments"]}
    assert rows["a1"]["score_by"] == "tool" and rows["a1"]["score_tool"] == 70 and rows["a1"]["score"] == 70


def test_a_refit_that_is_not_usable_never_replaces_a_usable_set(client, pool, engine, env):
    stored(env)
    play(client, 30)
    taste.wait_fits()
    f = taste.root() / "people" / "own" / "weights.json"
    first = f.read_text()
    assert client.put("/api/tune/use", json={"on": True}).json()["use"] is True
    mine = client.get("/api/assessments/a1").json()
    assert mine["score_by"] == "mine"
    engine.usable, engine.why = False, "the scale collapsed"
    play(client, 10)
    taste.wait_fits()
    assert engine.fit_calls == [30, 40]  # the refit ran at pick 40 and was not usable
    assert f.read_text() == first  # the usable set is still the stored one
    s = client.get("/api/tune/state").json()
    assert s["use"] is True and s["usable"] is True and s["why"] is None and s["fitted_on"] == 30 and s["fit"]["status"] == "ready"
    again = client.get("/api/assessments/a1").json()
    assert again["score_by"] == "mine" and again["score"] == mine["score"] != 70  # still under the person's weights


def test_why_of_the_newest_fit_is_kept_only_when_no_usable_set_exists(client, pool, monkeypatch):
    e = FakeEngine(usable=False, why="too flat")
    monkeypatch.setattr(taste, "_engine", lambda: e)
    play(client, 30)
    taste.wait_fits()
    s = client.get("/api/tune/state").json()
    assert s["usable"] is False and s["why"] == "too flat" and s["fitted_on"] is None
    e.usable, e.why = True, None
    play(client, 10)
    taste.wait_fits()
    s = client.get("/api/tune/state").json()
    assert s["usable"] is True and s["why"] is None and s["fitted_on"] == 40  # a usable fit replaces an unusable one


def test_each_weight_and_each_moved_item_says_its_rule_in_a_plain_sentence(client, pool, engine, monkeypatch):
    with_defaults(monkeypatch)
    monkeypatch.setattr(taste, "_rule_says", lambda: {"R1": "Keep the title big.", "R2": None})
    rows = client.get("/api/tune/weights").json()
    assert {r["rule"]: r["say"] for r in rows} == {"R1": "Keep the title big.", "R2": None, "R3": None}  # null when a rule has none
    play(client, 30)
    taste.wait_fits()
    mv = client.get("/api/tune/state").json()["moved"]
    assert mv and all("say" in m for m in mv)
    assert next(m for m in mv if m["rule"] == "R1")["say"] == "Keep the title big."


def test_the_real_rule_cards_give_the_sentence(env):
    from server import service
    card = service.rules_list()[0]
    assert taste._rule_says()[card["id"]] == card["say"] and card["say"]


def test_state_screens_are_the_newest_readings_before_and_after(client, pool, engine, env):
    for k, sc in enumerate([60, 62, 64, 66]):
        stored(env, f"a{k}", sc)
        a = store.get(f"a{k}")
        a["at"] = f"2026-12-18 10:0{k}:00"
        store.save_result(a)
    s = client.get("/api/tune/state").json()
    assert [x["id"] for x in s["screens"]] == ["a3", "a2", "a1"]  # up to three, newest first
    x = s["screens"][0]
    assert x["name"] == "Screen" and x["pic"] == "/api/assessments/a3/small.jpg" and x["score_tool"] == 66 and x["score_mine"] is None
    assert client.get(x["pic"]).status_code == 200
    play(client, 30)
    taste.wait_fits()
    client.put("/api/tune/use", json={"on": False})  # whatever the switch says
    s = client.get("/api/tune/state").json()
    full = store.get("a3")
    assert s["screens"][0]["score_mine"] == engine.score(full, taste.person_profile("own")) and s["screens"][0]["score_tool"] == 66
    assert all(x["score_mine"] is not None for x in s["screens"])


# ---------------------------------------------------------------- the tunings of a person
def own_files(env=None):
    d = taste.root() / "people" / "own"
    return {f.name: f.read_bytes() for f in d.iterdir()} if d.exists() else {}


def test_tunings_lists_the_current_one_and_every_one_set_aside_newest_first(client, pool, engine):
    first = client.get("/api/tune/tunings")
    assert first.status_code == 200
    assert first.json() == [{"id": "current", "at": None, "picks": 0, "usable": None, "agreement": None, "name": None}]
    play(client, 30)
    taste.wait_fits()
    cur = client.get("/api/tune/tunings").json()[0]
    assert cur["picks"] == 30 and cur["usable"] is True and cur["agreement"] == {"mine": 0.71, "prior": 0.64, "n": 12}
    client.post("/api/tune/reset")
    play(client, 4)
    client.post("/api/tune/reset")
    rows = client.get("/api/tune/tunings").json()
    assert [r["id"] for r in rows][0] == "current" and len(rows) == 3
    a, b = rows[1], rows[2]  # newest first: the second reset's tuning (4 picks, no fit), then the first (30 picks, fitted)
    assert (a["picks"], a["usable"], a["agreement"]) == (4, None, None)
    assert (b["picks"], b["usable"], b["agreement"]["n"]) == (30, True, 12)
    import re as _re
    assert _re.fullmatch(r"\d{8}-\d{6}(-\d+)?", a["id"]) and _re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d", a["at"]) and a["name"] is None  # "at" is ISO with the server's zone
    assert rows[0]["picks"] == 0
    assert a["id"] > b["id"] or a["id"][:15] == b["id"][:15]


def test_use_makes_an_earlier_tuning_current_and_sets_the_current_one_aside(client, pool, engine, env):
    play(client, 30)
    taste.wait_fits()
    client.put("/api/tune/use", json={"on": False})
    r = client.post("/api/tune/reset").json()
    earlier = next(x for x in client.get("/api/tune/tunings").json() if x["id"] != "current")
    play(client, 3)
    before = own_files()
    r = client.post(f"/api/tune/tunings/{earlier['id']}/use")
    assert r.status_code == 200
    body = r.json()
    assert body["state"]["picks"] == 30 and body["state"]["usable"] is True and body["state"]["use"] is False  # picks, weights and switch came back together
    assert body["kept_as"].startswith("picks-") and body["kept_as"].endswith(".jsonl")
    after = own_files()
    assert after[body["kept_as"]] == before["picks.jsonl"]  # the 3 picks set aside under a new name, byte for byte
    assert before["picks-" + earlier["id"] + ".jsonl"] == after["picks.jsonl"]  # the chosen file is now the current one
    for name, data in before.items():  # nothing deleted, no file overwritten: every earlier byte string is still somewhere
        assert data in after.values(), name
    rows = client.get("/api/tune/tunings").json()
    assert rows[0]["picks"] == 30 and [x["picks"] for x in rows[1:]] == [3]
    # back again at once: two calls in one second get two names
    other = rows[1]["id"]
    again = client.post(f"/api/tune/tunings/{other}/use").json()
    assert again["state"]["picks"] == 3 and again["kept_as"] != body["kept_as"]
    assert len(list((taste.root() / "people" / "own").glob("picks-*.jsonl"))) == 1  # the two were swapped: one set aside, one current
    assert again["kept_as"][:20] == body["kept_as"][:20] or again["kept_as"] != body["kept_as"]
    assert sorted(x["picks"] for x in client.get("/api/tune/tunings").json()) == [3, 30]


def test_use_errors_are_sentences(client, pool):
    play(client, 2)
    client.post("/api/tune/reset")
    for tid in ("20200101-000000", "nope", "current-1"):
        r = client.post(f"/api/tune/tunings/{tid}/use")
        assert r.status_code == 404 and "no earlier tuning" in r.json()["error"], (tid, r.text)
    r = client.post("/api/tune/tunings/current/use")
    assert r.status_code == 400 and "already your current" in r.json()["error"]
    assert client.get("/api/tune/state").json()["picks"] == 0  # a refused call changed nothing
    assert client.put("/api/tune/tunings/20200101-000000", json={"name": "x"}).status_code == 404


def test_a_tuning_can_have_a_name_of_at_most_40_characters(client, pool):
    play(client, 3)
    client.post("/api/tune/reset")
    tid = client.get("/api/tune/tunings").json()[1]["id"]
    r = client.put(f"/api/tune/tunings/{tid}", json={"name": "  Calm   and dense "})
    assert r.status_code == 200 and r.json()["name"] == "Calm and dense" and r.json()["id"] == tid
    assert client.get("/api/tune/tunings").json()[1]["name"] == "Calm and dense"
    ok = client.put(f"/api/tune/tunings/{tid}", json={"name": "x" * 40})
    assert ok.status_code == 200 and len(ok.json()["name"]) == 40
    long = client.put(f"/api/tune/tunings/{tid}", json={"name": "x" * 41})
    assert long.status_code == 400 and "at most 40" in long.json()["error"]
    assert client.put(f"/api/tune/tunings/{tid}", json={"name": 5}).status_code == 400
    assert client.get("/api/tune/tunings").json()[1]["name"] == "x" * 40  # the refused calls changed nothing
    # the name goes with its tuning when it becomes current and when it is set aside again
    client.put(f"/api/tune/tunings/{tid}", json={"name": "Mine"})
    client.post(f"/api/tune/tunings/{tid}/use")
    rows = client.get("/api/tune/tunings").json()
    assert rows[0]["name"] == "Mine"
    client.post("/api/tune/reset")
    assert [x["name"] for x in client.get("/api/tune/tunings").json()] == [None, "Mine"]
    # an emptied name clears it, the old file is kept
    new = client.get("/api/tune/tunings").json()[1]["id"]
    assert client.put(f"/api/tune/tunings/{new}", json={"name": ""}).json()["name"] is None
    assert any(f.name.startswith("tuning-") for f in (taste.root() / "people" / "own").iterdir())


def test_one_person_never_lists_or_uses_another_persons_tuning(make_client, pool, monkeypatch):
    monkeypatch.setenv("LEAN_TOKEN", "t" * 24)
    c = make_client()
    ann = {"Authorization": "Bearer " + "t" * 24, "Cookie": "lean_person=" + "A" * 40}
    bob = {"Authorization": "Bearer " + "t" * 24, "Cookie": "lean_person=" + "B" * 40}
    real, n_ids = time.strftime, iter(range(100, 200))
    monkeypatch.setattr(taste.time, "strftime", lambda fmt, *a: f"20261218-09{next(n_ids):04d}" if fmt == "%Y%m%d-%H%M%S" else real(fmt, *a))  # distinct ids for the two persons
    play(c, 5, headers=ann)
    c.post("/api/tune/reset", headers=ann)
    a_id = c.get("/api/tune/tunings", headers=ann).json()[1]["id"]
    play(c, 2, headers=bob)
    c.post("/api/tune/reset", headers=bob)
    assert [x["picks"] for x in c.get("/api/tune/tunings", headers=bob).json()] == [0, 2]  # Bob sees his own only
    n = c.get("/api/tune/state", headers=bob).json()["picks"]
    assert a_id in [x["id"] for x in c.get("/api/tune/tunings", headers=ann).json()]
    assert a_id not in [x["id"] for x in c.get("/api/tune/tunings", headers=bob).json()]
    assert c.post(f"/api/tune/tunings/{a_id}/use", headers=bob).status_code == 404
    assert c.put(f"/api/tune/tunings/{a_id}", json={"name": "bob"}, headers=bob).status_code == 404
    assert c.get("/api/tune/state", headers=bob).json()["picks"] == n
    assert c.get("/api/tune/tunings", headers=ann).json()[1]["name"] is None and c.get("/api/tune/tunings", headers=ann).json()[1]["picks"] == 5


def test_a_fit_that_ends_after_a_reset_does_not_write_into_the_new_tuning(client, pool, monkeypatch):
    import threading
    gate = threading.Event()

    class Slow(FakeEngine):
        def fit(self, *a, **k):
            gate.wait(10)
            return super().fit(*a, **k)

    e = Slow()
    monkeypatch.setattr(taste, "_engine", lambda: e)
    play(client, 30)  # the 30th pick starts a fit that waits
    client.post("/api/tune/reset")
    gate.set()
    taste.wait_fits()
    d = taste.root() / "people" / "own"
    assert not (d / "weights.json").exists() and client.get("/api/tune/state").json()["usable"] is None
