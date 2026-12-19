"""A signed-in person's change of a rule is proved by Lean on a private copy of the Lean project (server/accountrules.py), never in the studio's source.
L1 a contradiction is refused, naming the other rule and both limits, and nothing is saved; L2 a value that holds is saved and marked; L3 the studio's source,
the lean/ folder and the proof receipt do not change; L4 one person's checks do not run at once and the server runs at most 1; L5 without Lean the old
sentence stays and the save works as before; and a check is stopped after its time. L1 to L3 run the real Lean (about a minute); they skip where Lean is absent."""
import hashlib
import io
import json
import os
import tempfile
import threading
import time
from pathlib import Path

import pytest
from PIL import Image

STUDIO = Path(__file__).resolve().parents[2]
REPO = STUDIO.parent
REAL_HOME = os.path.expanduser("~")
LAKE = Path(REAL_HOME) / ".elan" / "bin" / "lake"
PROOF_SENTENCE = "This check runs when the studio's proof tool is online."
CLASH = {"id": "spaceAdjGap", "op": "≥", "n": [10], "unit": "px"}          # SPACE-6 says 10 px; AFFORD-6 says at least 8 px of the same gap
HOLDS = {"id": "typoTextFloor", "op": "≥", "n": [14], "unit": "px"}        # TYPE-5: the floor of a text, no other rule sets it


@pytest.fixture(autouse=True)
def accounts_env(monkeypatch):
    from server import accountdb, accounts
    store: dict = {}
    monkeypatch.setattr(accounts, "current", lambda request: {"id": request.headers["x-test-user"], "email": "", "name": ""} if request.headers.get("x-test-user") else None)
    monkeypatch.setattr(accountdb, "get", lambda request, kind, key: store.get((accounts.need(request)["id"], kind, key)))
    monkeypatch.setattr(accountdb, "list", lambda request, kind: [{"key": k[2], "value": v, "updated_at": ""} for k, v in store.items() if k[0] == accounts.need(request)["id"] and k[1] == kind])
    monkeypatch.setattr(accountdb, "put", lambda request, kind, key, value: store.__setitem__((accounts.need(request)["id"], kind, key), value) or value)
    monkeypatch.setattr(accountdb, "delete", lambda request, kind, key: store.pop((accounts.need(request)["id"], kind, key), None) is not None)
    return store


@pytest.fixture
def real_lean(monkeypatch):
    if not LAKE.exists() or not (REPO / "lean" / ".lake" / "build").is_dir():
        pytest.skip("Lean (~/.elan/bin/lake) and the built lean/.lake are not on this machine")
    monkeypatch.setenv("HOME", REAL_HOME)
    monkeypatch.delenv("LEAN_RULES", raising=False)
    from server import ports
    ports.reset()
    yield
    ports.reset()


def person(make_client, who):
    c = make_client()
    c.headers.update({"x-test-user": who})
    return c


def last(resp) -> dict:
    return json.loads([ln for ln in resp.text.splitlines() if ln.strip()][-1])


def events(resp) -> list:
    return [json.loads(ln) for ln in resp.text.splitlines() if ln.strip()]


def warm_dirs() -> set:
    return {p.name for p in Path(tempfile.gettempdir()).glob("rulesvc-warm-*")}


def source_hash(env) -> str:
    h = hashlib.sha256()
    for base in (REPO / "rules", REPO / "lean", STUDIO / "engine" / "data", Path(env)):
        for p in sorted(base.rglob("*")) if base.exists() else []:
            if p.is_file() and ".lake" not in p.parts and "__pycache__" not in p.parts:
                h.update(str(p).encode())
                h.update(p.read_bytes())
    return h.hexdigest()


# ---------------------------------------------------------------- real Lean
def test_l1_l3_a_contradiction_is_refused_with_both_limits_and_the_source_stays(make_client, env, accounts_env, real_lean):
    a = person(make_client, "ann")
    before = source_hash(env)
    warm_before = warm_dirs()
    r = a.put("/api/rules/SPACE-6", json={"id": "SPACE-6", "values": [CLASH]})
    ev, done = events(r), last(r)["done"]
    assert done["saved"] is False and done["proof"]["ok"] is False
    c = done["proof"]["conflicts"][0]
    assert c["rule"] == "SPACE-6" and c["with"] == "AFFORD-6" and "at least 10 px" in c["why"] and "AFFORD-6 says at least 8 px" in c["why"]
    fail = [e for e in ev if e.get("step") == "contradictions" and e.get("state") == "fail"]
    assert fail and "AFFORD-6" in fail[0]["text"] and "at least 10 px" in fail[0]["text"]       # the step line says it, in the studio's own words
    assert not accounts_env                                                                   # all or none: nothing is saved
    assert source_hash(env) == before                                                         # L3: the source, lean/ and the receipt are byte for byte the same
    # no copy of the library per check: the warm copy of rulesvc is made once (at most one new folder) and the second check adds none
    warm_after_1 = warm_dirs()
    assert len(warm_after_1 - warm_before) <= 1 and not list(Path(tempfile.gettempdir()).glob("acct-proof-*"))
    a.put("/api/rules/SPACE-6", json={"id": "SPACE-6", "values": [{**CLASH, "n": [11]}]})
    assert warm_dirs() == warm_after_1


def test_l2_l3_a_value_that_contradicts_nothing_is_saved_and_marked_yours(make_client, env, accounts_env, real_lean):
    a = person(make_client, "ann")
    before = source_hash(env)
    r = a.put("/api/rules/TYPE-5", json={"id": "TYPE-5", "values": [HOLDS]})
    ev, done = events(r), last(r)["done"]
    assert done["saved"] is True and done["proof"]["ok"] is True
    assert any(e.get("step") == "contradictions" and e.get("state") == "pass" and "contradict" in e["text"] for e in ev)
    assert PROOF_SENTENCE not in json.dumps(ev)
    assert accounts_env[("ann", "rule", "TYPE-5")]["values"]["typoTextFloor"]["n"] == [14]
    card = next(x for x in a.get("/api/rules").json()["rules"] if x["id"] == "TYPE-5")
    assert card["yours"] is True
    assert source_hash(env) == before


# ---------------------------------------------------------------- the waits, with a stand-in for the child (no Lean needed)
@pytest.fixture
def stand_in(monkeypatch):
    """Lean is 'on the machine', the child process is a script that sleeps and says the check passed; the concurrency is counted."""
    from server import accountrules, service
    monkeypatch.setattr(service, "lean_available", lambda: True)
    state = {"now": 0, "max": 0, "runs": 0, "lock": threading.Lock()}
    script = ("import json,sys,time\nsys.stdin.read()\ntime.sleep(%s)\nprint(json.dumps({'ev': {'step': 'contradictions', 'state': 'pass', 'text': 'No two rules contradict each other.', 'with': []}}), flush=True)\n"
              "print(json.dumps({'done': {'ok': True, 'steps': [], 'conflicts': [], 'seconds': 0}}), flush=True)\n")
    orig = accountrules._start

    def counting(cmd_env):
        with state["lock"]:
            state["now"] += 1
            state["runs"] += 1
            state["max"] = max(state["max"], state["now"])
        return orig(cmd_env)

    def make(sleep):
        monkeypatch.setattr(accountrules, "_child_cmd", lambda: [os.sys.executable, "-I", "-c", script % sleep])
        monkeypatch.setattr(accountrules, "_start", counting)
    state["make"] = make
    orig_wait = accountrules._finished

    def done_one(*a, **k):
        with state["lock"]:
            state["now"] -= 1
        return orig_wait(*a, **k)
    monkeypatch.setattr(accountrules, "_finished", done_one)
    return state


def test_l4_two_checks_of_one_person_do_not_run_at_once_and_the_server_runs_one_at_most(make_client, accounts_env, stand_in):
    stand_in["make"](1.0)
    people = ["ann", "ann", "bob", "cat", "dan"]
    clients = [person(make_client, who) for who in people]
    out = []

    def go(c, i):
        out.append((people[i], c.put("/api/rules/TYPE-5", json={"id": "TYPE-5", "values": [HOLDS]})))
    ts = [threading.Thread(target=go, args=(c, i)) for i, c in enumerate(clients)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert stand_in["runs"] == 5 and stand_in["max"] == 1
    assert all(last(r)["done"]["saved"] is True for _, r in out)
    ann = [r for who, r in out if who == "ann"]
    assert any("Waiting for the proof tool" in r.text for _, r in out)
    assert len(ann) == 2


def test_l4_one_person_alone_never_has_two_checks_at_once(make_client, accounts_env, stand_in):
    stand_in["make"](0.6)
    a1, a2 = person(make_client, "ann"), person(make_client, "ann")
    ts = [threading.Thread(target=lambda c=c: c.put("/api/rules/TYPE-5", json={"id": "TYPE-5", "values": [HOLDS]})) for c in (a1, a2)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert stand_in["runs"] == 2 and stand_in["max"] == 1


def test_a_check_is_stopped_after_its_time_with_one_sentence_and_saves_nothing(make_client, accounts_env, stand_in, monkeypatch):
    from server import accountrules
    stand_in["make"](30)
    monkeypatch.setattr(accountrules, "TIMEOUT", 1)
    t0 = time.time()
    r = person(make_client, "ann").put("/api/rules/TYPE-5", json={"id": "TYPE-5", "values": [HOLDS]})
    done = last(r)["done"]
    assert time.time() - t0 < 10 and done["saved"] is False and done["proof"]["ok"] is False
    assert "stopped" in json.dumps(events(r)) and not accounts_env
    leftovers = [p for p in Path(os.environ.get("TMPDIR", "/tmp")).glob("acct-proof-*")]
    assert leftovers == []


# ---------------------------------------------------------------- L5
def test_l5_without_lean_the_old_sentence_shows_and_the_save_works_as_before(make_client, accounts_env, monkeypatch):
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    monkeypatch.setenv("HOME", "/nonexistent-home-for-the-test")
    from server import service
    assert service.lean_available() is False
    r = person(make_client, "ann").put("/api/rules/TYPE-5", json={"id": "TYPE-5", "values": [HOLDS]})
    assert last(r)["done"]["saved"] is True and PROOF_SENTENCE in r.text
    assert accounts_env[("ann", "rule", "TYPE-5")]["values"]["typoTextFloor"]["n"] == [14]
