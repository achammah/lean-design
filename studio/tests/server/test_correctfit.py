"""A person's corrections tune that person's weights only (W1 to W5), and the rule in correctfit.tune is pure."""
import pytest

from conftest import png_bytes
from server import accountrules, correctfit, service, taste

ANN, BOB = "A" * 40, "B" * 40
RID = "TYPE-1"


def room(client, below=False):
    """A rule of the studio's set whose weight has a step to go up (or down, with below=True)."""
    cards = service.rules_list()
    top, low = max(float(c.get("weight") or 2) for c in cards), min(float(c.get("weight") or 2) for c in cards)
    return next(c["id"] for c in cards if (float(c.get("weight") or 2) > low if below else float(c.get("weight") or 2) < top))


def pid_of(c):
    import hashlib
    return hashlib.sha256(c.encode()).hexdigest()


TOKEN = "t" * 24


@pytest.fixture(autouse=True)
def shared(monkeypatch):
    monkeypatch.setenv("LEAN_TOKEN", TOKEN)  # a shared server: the persons are kept apart by their cookie


def cookie(c):
    return {"Authorization": "Bearer " + TOKEN, "Cookie": "lean_person=" + c}


@pytest.fixture
def aid(client):
    return client.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")}, headers={"Authorization": "Bearer " + TOKEN}).json()["id"]


def fault(client, aid, cookie_, weight, rule=RID):
    return client.post(f"/api/assessments/{aid}/corrections/faults", json={"boxes": [[100, 100, 400, 200]], "words": "x", "rules": [{"id": rule, "weight": weight}]}, headers=cookie(cookie_))


def studio_weight(rule=RID):
    return float(taste.prior()["weights"][rule])


def weight_of(c, rule=RID):
    p = taste.person_profile(pid_of(c))
    return None if p is None else p["weights"].get(rule)


def test_tune_is_pure_and_bounded():
    studio = {"A": 2.0, "B": 3.0, "C": 1.0, "D": 2.0}
    rows = correctfit.tune({"A": 2.0, "B": 4.0, "D": 0.5}, {"C": 3, "D": 0}, studio, 1.0, 3.0)
    got = {r["id"]: (r["from"], r["to"]) for r in rows}
    assert got == {"A": (2.0, 3.0)}  # B is at the highest weight, C at the lowest (never off), D under 2 points
    assert correctfit.tune({"A": 2.0}, {}, studio, 1.0, 3.0) == correctfit.tune({"A": 2.0}, {}, studio, 1.0, 3.0)
    assert correctfit.tune({}, {"A": 2}, studio, 1.0, 3.0)[0]["to"] == 1.0 and correctfit.tune({}, {"A": 5}, {"A": 1.0}, 1.0, 3.0) == []


def test_W1_two_heavy_faults_on_one_rule_raise_its_weight_by_one_step_for_that_person(client, aid):
    rid = room(client)
    base = studio_weight(rid)
    assert weight_of(ANN, rid) in (None, base)
    fault(client, aid, ANN, "heavy", rid)
    fault(client, aid, ANN, "heavy", rid)
    assert weight_of(ANN, rid) == base + 1
    got = client.get(f"/api/assessments/{aid}/corrections", headers=cookie(ANN)).json()["tuned"]
    assert [(t["id"], t["from"], t["to"]) for t in got] == [(rid, base, base + 1)] and got[0]["because"]


def test_W2_two_changes_marked_wrong_lower_it(client, aid):
    second = client.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")}, headers={"Authorization": "Bearer " + TOKEN}).json()["id"]
    cards = {c["id"]: float(c.get("weight") or 2) for c in service.rules_list()}
    low = min(cards.values())
    a = client.get(f"/api/assessments/{aid}", headers=cookie(ANN)).json()
    pick = next((m, r) for m in a["improvements"] for r in (m.get("rules") or []) if cards.get(r, low) > low)
    change, rid = pick[0]["id"], pick[1]
    base = studio_weight(rid)
    for one in (aid, second):  # the same change of two readings: two changes of that rule marked wrong
        assert client.put(f"/api/assessments/{one}/corrections/verdicts/{change}", json={"verdict": "wrong"}, headers=cookie(ANN)).status_code == 200
    assert weight_of(ANN, rid) == base - 1


def test_W3_one_light_fault_changes_nothing(client, aid):
    base = studio_weight()
    fault(client, aid, ANN, "light")
    assert weight_of(ANN) in (None, base) and correctfit.tuned(pid_of(ANN)) == []


def test_W4_a_second_persons_weights_do_not_move(client, aid):
    rid = room(client)
    fault(client, aid, ANN, "heavy", rid)
    fault(client, aid, ANN, "heavy", rid)
    assert correctfit.tuned(pid_of(ANN)) and weight_of(BOB, rid) in (None, studio_weight(rid)) and correctfit.tuned(pid_of(BOB)) == []
    assert client.get(f"/api/assessments/{aid}/corrections", headers=cookie(BOB)).json()["tuned"] == []


def test_W5_an_explicit_copy_of_the_rule_in_the_account_wins(client, aid):
    rid = room(client)
    fault(client, aid, ANN, "heavy", rid)
    fault(client, aid, ANN, "heavy", rid)
    tuned = studio_weight(rid) + 1
    copy = tuned + 5  # a weight the tuning cannot give
    assert accountrules._profile(pid_of(ANN), {rid: {"weight": copy}})["weights"][rid] == copy
    assert accountrules._profile(pid_of(ANN), {})["weights"][rid] == tuned


def test_W6_after_five_corrections_on_one_rule_a_new_reading_with_that_fault_scores_lower_for_that_person_only(client, aid):
    """After five corrections on one rule the model is tuned: measured on a test copy."""
    cards = {c["id"]: float(c.get("weight") or 2) for c in service.rules_list()}
    top = max(cards.values())
    first = client.get(f"/api/assessments/{aid}", headers=cookie(ANN)).json()
    rid = next(r for m in first["improvements"] for r in (m.get("rules") or []) if cards.get(r, top) < top)  # a rule this reading is charged for, with a step to go up
    for _ in range(5):
        assert fault(client, aid, ANN, "heavy", rid).status_code < 300
    new = client.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")}, headers={"Authorization": "Bearer " + TOKEN}).json()["id"]
    ann = client.get(f"/api/assessments/{new}", headers=cookie(ANN)).json()
    bob = client.get(f"/api/assessments/{new}", headers=cookie(BOB)).json()
    assert any(rid in (m.get("rules") or []) for m in ann["improvements"])  # the new reading carries that fault
    assert ann["score"] < bob["score"]  # lower for the person who corrected
    assert bob["score"] == service.get_assessment(new)["score"]  # another person's score does not move

