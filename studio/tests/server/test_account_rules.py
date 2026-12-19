"""Rules per account: a signed-in person edits a copy of a rule (kept in their account); the studio's rule source never changes."""
import hashlib
import json
from pathlib import Path

import pytest

from PIL import Image
import io

STUDIO = Path(__file__).resolve().parents[2]
REPO = STUDIO.parent
RID = "TYPE-5"
FLOOR = {"id": "typoTextFloor", "op": "≥", "n": [14], "unit": "px"}
PROOF_SENTENCE = "This check runs when the studio's proof tool is online."
SIGN_IN = "Sign in to do this."


def png_bytes(w=1200, h=800, color=(240, 240, 250)) -> bytes:
    b = io.BytesIO()
    Image.new("RGB", (w, h), color).save(b, "PNG")
    return b.getvalue()


@pytest.fixture(autouse=True)
def accounts_env(monkeypatch):
    """Two people (header x-test-user) and an account store in a dict, standing in for the database."""
    from server import accountdb, accounts, service
    monkeypatch.setattr(service, "lean_available", lambda: False)      # these tests are about the copy; the Lean check has its own file (test_account_proof.py)
    store: dict = {}
    monkeypatch.setattr(accounts, "current", lambda request: {"id": request.headers["x-test-user"], "email": "", "name": ""} if request.headers.get("x-test-user") else None)
    monkeypatch.setattr(accountdb, "get", lambda request, kind, key: store.get((accounts.need(request)["id"], kind, key)))
    monkeypatch.setattr(accountdb, "list", lambda request, kind: [{"key": k[2], "value": v, "updated_at": ""} for k, v in store.items() if k[0] == accounts.need(request)["id"] and k[1] == kind])
    monkeypatch.setattr(accountdb, "put", lambda request, kind, key, value: store.__setitem__((accounts.need(request)["id"], kind, key), value) or value)
    monkeypatch.setattr(accountdb, "delete", lambda request, kind, key: store.pop((accounts.need(request)["id"], kind, key), None) is not None)
    return store


def person(make_client, who):
    c = make_client()
    c.headers.update({"x-test-user": who})
    return c


def tree_hash(env) -> str:
    h = hashlib.sha256()
    for base in (REPO / "rules", REPO / "lean" / "DesignRules", STUDIO / "engine" / "data", Path(env)):
        for p in sorted(base.rglob("*")) if base.exists() else []:
            if p.is_file() and "__pycache__" not in p.parts:
                h.update(str(p).encode())
                h.update(p.read_bytes())
    return h.hexdigest()


def last(resp) -> dict:
    return json.loads([ln for ln in resp.text.splitlines() if ln.strip()][-1])


def card(c, rid=RID):
    return next(r for r in c.get("/api/rules").json()["rules"] if r["id"] == rid)


# ---------------------------------------------------------------- R1
def test_r1_a_copy_is_kept_in_the_account_and_the_studio_source_stays(make_client, env, accounts_env):
    a, b = person(make_client, "ann"), person(make_client, "bob")
    studio_weight = card(a)["weight"]
    w = 1 if studio_weight != 1 else 2
    before = tree_hash(env)
    r = a.put(f"/api/rules/{RID}", json={"id": RID, "weight": w, "values": [FLOOR]})
    assert r.status_code == 200 and last(r)["done"]["saved"] is True
    held = accounts_env[("ann", "rule", RID)]
    assert held["weight"] == w and held["values"]["typoTextFloor"]["n"] == [14]
    assert tree_hash(env) == before                      # the rule source and the data folder are byte for byte the same
    mine = card(a)
    assert mine["weight"] == w and mine["yours"] is True and mine["values_yours"]["typoTextFloor"]["n"] == [14]
    other = card(b)
    assert other["weight"] == studio_weight and not other.get("yours")      # a second person sees the studio's values
    assert card(make_client())["weight"] == studio_weight and not card(make_client()).get("yours")


def test_r1_use_the_studios_rule_removes_the_copy(make_client, accounts_env):
    a = person(make_client, "ann")
    studio_weight = card(a)["weight"]
    a.put(f"/api/rules/{RID}", json={"id": RID, "weight": 1 if studio_weight != 1 else 2, "values": [FLOOR]})
    r = a.delete(f"/api/rules/{RID}")
    assert r.status_code == 200 and r.json()["deleted"] == RID
    assert ("ann", "rule", RID) not in accounts_env
    assert card(a)["weight"] == studio_weight and not card(a).get("yours")


def test_r1_the_check_that_needs_lean_says_one_sentence_and_does_not_block_the_save(make_client):
    a = person(make_client, "ann")
    r = a.post("/api/rules/check", json={"id": RID, "values": [FLOOR]})
    done = last(r)["done"]
    assert done["proof"]["ok"] is True
    assert PROOF_SENTENCE in json.dumps(done)
    assert last(a.put(f"/api/rules/{RID}", json={"id": RID, "values": [FLOOR]}))["done"]["saved"] is True


def test_r1_a_value_outside_what_the_rule_allows_is_refused_and_not_saved(make_client, accounts_env):
    a = person(make_client, "ann")
    for bad in ({"id": "typoTextFloor", "op": "≥", "n": [-4], "unit": "px"}, {"id": "typoTextFloor", "op": "≥", "n": [], "unit": "px"},
                {"id": "noSuchValue", "op": "≥", "n": [3], "unit": "px"}):
        r = a.put(f"/api/rules/{RID}", json={"id": RID, "values": [bad]})
        assert r.status_code == 400 and r.json()["error"]
    assert not accounts_env


def test_r1_a_rule_that_does_not_exist_is_404(make_client):
    assert person(make_client, "ann").put("/api/rules/NOPE-9", json={"weight": 3}).status_code == 404


def test_r1_nobody_signed_in_behaves_as_today(make_client, accounts_env):
    c = make_client()
    r = c.put(f"/api/rules/{RID}", json={"id": RID, "weight": 3, "values": [FLOOR]})
    assert r.status_code == 200 and "demo" in r.text           # the old route: the demo rules service answers
    assert not accounts_env and not any("yours" in r for r in c.get("/api/rules").json()["rules"])


@pytest.fixture
def public(monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("NEON_AUTH_BASE_URL", "https://auth.example.test")
    from server import public as pub
    pub.reset_limits()
    yield
    pub.reset_limits()


def test_r1_in_public_mode_a_visitor_is_asked_to_sign_in_and_a_signed_in_person_gets_through(make_client, public, accounts_env):
    v = make_client()
    for method, path in (("PUT", f"/api/rules/{RID}"), ("DELETE", f"/api/rules/{RID}"), ("POST", "/api/rules")):
        r = v.request(method, path, json={"weight": 3})
        assert r.status_code == 401 and r.json() == {"error": SIGN_IN}
    assert not accounts_env
    a = person(make_client, "ann")
    assert a.put(f"/api/rules/{RID}", json={"id": RID, "weight": 1}).status_code == 200
    assert accounts_env[("ann", "rule", RID)]["weight"] == 1
    assert v.post("/api/rules/draft", json={"sentence": "x"}).status_code in (401, 403)       # the model draft stays closed


def test_r1_public_mode_without_a_sign_in_service_keeps_the_old_refusal(make_client, monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.delenv("NEON_AUTH_BASE_URL", raising=False)
    r = make_client().put(f"/api/rules/{RID}", json={"weight": 3})
    assert r.status_code == 403 and r.json() == {"error": "This studio is read-only for visitors."}


# ---------------------------------------------------------------- R2
def reading(c):
    return c.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")}).json()


def test_r2_a_rule_switched_off_costs_nothing_and_is_not_listed_for_that_person_only(make_client):
    import engine.taste as taste
    a, b = person(make_client, "ann"), person(make_client, "bob")
    saved = reading(a)
    aid = saved["id"]
    off_rule = saved["improvements"][0]["rules"][0]
    a.put(f"/api/rules/{off_rule}", json={"id": off_rule, "off": True})
    base = taste.score(saved)
    mine = a.get(f"/api/assessments/{aid}").json()
    assert mine["score"] > base and mine.get("score_mine") is True
    assert all(off_rule not in i["rules"] for i in mine["improvements"]) and off_rule not in mine["verdicts"]
    assert any(off_rule in i["rules"] for i in saved["improvements"])          # the change of that rule was there for everybody else
    theirs = b.get(f"/api/assessments/{aid}").json()
    assert theirs["score"] == saved["score"] and len(theirs["improvements"]) == len(saved["improvements"]) and off_rule in theirs["verdicts"]


def test_r2_a_weight_of_the_copy_moves_the_score_through_the_tune_path(make_client):
    a = person(make_client, "ann")
    saved = reading(a)
    rid = saved["improvements"][0]["rules"][0]
    s = card(a, rid)["weight"]
    heavy_w, light_w = (3 if s != 3 else 2), 1                 # both differ from the studio's weight: each is a change
    a.put(f"/api/rules/{rid}", json={"id": rid, "weight": heavy_w})
    heavy = a.get(f"/api/assessments/{saved['id']}").json()["score"]
    a.put(f"/api/rules/{rid}", json={"id": rid, "weight": light_w})
    light = a.get(f"/api/assessments/{saved['id']}").json()["score"]
    import engine.taste as taste
    assert light >= heavy and (s == 1 or light > taste.score(saved))      # a lighter weight than the studio's costs less


def test_r2_the_reading_of_a_person_runs_under_their_limits_and_clears_them_after(make_client, monkeypatch):
    from engine import overrides
    from server import service
    seen = []

    async def spy(im, **kw):
        seen.append(overrides.lookup(RID, "typoTextFloor"))
        return {"id": "x", "score": 50, "verdicts": {}, "improvements": []}
    monkeypatch.setattr(service, "assess", spy)
    a, b = person(make_client, "ann"), person(make_client, "bob")
    a.put(f"/api/rules/{RID}", json={"id": RID, "values": [FLOOR]})
    a.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")})
    b.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")})
    make_client().post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")})
    assert seen == [(14.0, None), None, None]
    assert overrides.lookup(RID, "typoTextFloor") is None


# ---------------------------------------------------------------- R3
def test_r3_a_new_own_rule_is_saved_listed_with_its_mark_and_not_read_by_the_tool(make_client, accounts_env):
    a, b = person(make_client, "ann"), person(make_client, "bob")
    body = {"title": "Quiet footers", "rule": "A footer stays quiet.", "ask": "Is the footer quieter than the content above it?", "weight": 2, "subject": "typography"}
    r = a.post("/api/rules", json=body)
    done = last(r)["done"]
    assert done["saved"] is True and done["rule"]["id"].startswith("MY-")
    mid = done["rule"]["id"]
    assert accounts_env[("ann", "rule", mid)]["ask"] == body["ask"]
    mine = card(a, mid)
    assert mine["yours"] is True and mine["not_read"] == "Not yet read by the tool"
    assert a.get(f"/api/rules/{mid}").json()["title"] == "Quiet footers"
    assert all(x["id"] != mid for x in b.get("/api/rules").json()["rules"])
    assert a.delete(f"/api/rules/{mid}").status_code == 200
    assert all(x["id"] != mid for x in a.get("/api/rules").json()["rules"])


def test_r1_the_rule_page_reads_the_figures_of_the_copy_from_the_source_of_the_rule():
    from server import accountrules
    card = {"id": RID, "weight": 3, "values": [], "source": {"rule": "x", "values": [{"id": "typoTextFloor", "op": "≥", "n": [12], "unit": "px"}, {"id": "other", "op": "≥", "n": [1], "unit": ""}]}}
    out = accountrules._overlay(card, {"values": {"typoTextFloor": {"op": "≥", "n": [14], "unit": "px"}}}, full=True)
    assert out["source"]["values"][0]["n"] == [14] and out["source"]["values"][0]["yours"] is True and out["source"]["values"][1]["n"] == [1]
    assert card["source"]["values"][0]["n"] == [12]


# ---------------------------------------------------------------- the weight alone, and the switch "Use this rule"
def test_r1_a_weight_alone_passes_the_check_and_is_saved_through_every_step(make_client, accounts_env):
    a = person(make_client, "ann")
    s = card(a)["weight"]
    other = 1 if s != 1 else 2
    body = {"id": RID, "subject": "x", "title": "x", "weight": other, "refs": [], "values": []}
    assert last(a.post("/api/rules/check", json=body))["done"]["proof"]["ok"] is True
    assert last(a.put(f"/api/rules/{RID}", json=body))["done"]["saved"] is True and accounts_env[("ann", "rule", RID)]["weight"] == other
    back = {**body, "weight": s}                        # back to the studio's own weight: a change from the copy's, and the copy goes back to it
    assert last(a.post("/api/rules/check", json=back))["done"]["proof"]["ok"] is True
    assert last(a.put(f"/api/rules/{RID}", json=back))["done"]["saved"] is True and card(a)["weight"] == s
    same = {**back, "weight": s}
    assert a.put(f"/api/rules/{RID}", json={"id": RID, "values": []}).status_code == 400      # a draft with nothing in it is still no change


def test_r1_the_switch_use_this_rule_sends_off_and_on_again_removes_it(make_client, accounts_env):
    a, b = person(make_client, "ann"), person(make_client, "bob")
    assert card(a)["account"] is True and not card(make_client()).get("account")             # the page shows the switch for a signed-in person only
    r = a.put(f"/api/rules/{RID}", json={"id": RID, "off": True})
    assert last(r)["done"]["saved"] is True and accounts_env[("ann", "rule", RID)]["off"] is True
    assert card(a)["off"] is True and card(a)["yours"] is True and not card(b).get("off")
    assert a.get(f"/api/rules/{RID}").json()["off"] is True
    r = a.put(f"/api/rules/{RID}", json={"id": RID, "off": False})
    assert last(r)["done"]["saved"] is True
    assert ("ann", "rule", RID) not in accounts_env or "off" not in accounts_env[("ann", "rule", RID)]
    assert not card(a).get("off")


def test_r1_a_copy_that_is_back_to_the_studios_rule_in_every_part_is_removed(make_client, accounts_env):
    a = person(make_client, "ann")
    a.put(f"/api/rules/{RID}", json={"id": RID, "off": True})
    a.put(f"/api/rules/{RID}", json={"id": RID, "off": False})
    assert ("ann", "rule", RID) not in accounts_env and not card(a).get("yours")
