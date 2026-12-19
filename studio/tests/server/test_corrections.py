"""A person corrects a reading: faults on boxes of the picture, verdicts on the listed changes, the score the design should get.
Everything is kept in the person's own folder, one file per reading; the reading's own record is never written."""
import hashlib
import json

import pytest

from conftest import png_bytes
from server import config

TOKEN = "t" * 24
ANN = {"Authorization": "Bearer " + TOKEN, "Cookie": "lean_person=" + "A" * 40}
BOB = {"Authorization": "Bearer " + TOKEN, "Cookie": "lean_person=" + "B" * 40}


@pytest.fixture
def aid(client):
    return client.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")}).json()["id"]


def base(a):
    return f"/api/assessments/{a}/corrections"


def fault(client, a, rule="TYPE-1", weight="clear", boxes=None, words="too much text", **kw):
    return client.post(base(a) + "/faults", json={"boxes": [[100, 100, 400, 200]] if boxes is None else boxes, "words": words, "rules": [{"id": rule, "weight": weight}]}, **kw)


def test_a_fault_is_saved_and_read_back(client, aid):
    r = fault(client, aid, boxes=[[100, 100, 400, 200], [500, 300, 700, 360]])
    assert r.status_code == 200, r.text
    got = client.get(base(aid)).json()
    assert len(got["faults"]) == 1
    f = got["faults"][0]
    assert f["words"] == "too much text" and f["boxes"] == [[100, 100, 400, 200], [500, 300, 700, 360]]
    assert f["rules"][0]["id"] == "TYPE-1" and f["rules"][0]["weight"] == "clear" and f["rules"][0]["points"] > 0
    assert f["id"] and f["day"] and f["parts"] and f["points"] > 0
    assert got["person"] < got["tool"] and got["typed"] is None and got["verdicts"] == {}


def test_a_heavy_fault_costs_more_than_a_light_one(client, aid):
    tool = client.get(base(aid)).json()["tool"]
    fault(client, aid, weight="light")
    light = client.get(base(aid)).json()
    fault(client, aid, weight="heavy", rule="TYPE-1")
    both = client.get(base(aid)).json()
    heavy = both["faults"][1]["points"]
    assert heavy > light["faults"][0]["points"] > 0
    assert light["person"] == pytest.approx(tool - light["faults"][0]["points"], abs=0.11)
    assert both["person"] < light["person"]


def test_wrong_on_a_change_gives_its_points_back(client, aid):
    a = client.get(f"/api/assessments/{aid}").json()
    ch = a["improvements"][0]
    tool = client.get(base(aid)).json()["tool"]
    assert client.put(base(aid) + f"/verdicts/{ch['id']}", json={"verdict": "wrong"}).status_code == 200
    got = client.get(base(aid)).json()
    assert got["person"] == pytest.approx(tool + ch["points"], abs=0.11) and got["verdicts"][str(ch["id"])] == "wrong"
    client.put(base(aid) + f"/verdicts/{ch['id']}", json={"verdict": "right"})
    got = client.get(base(aid)).json()
    assert got["person"] == tool and got["verdicts"][str(ch["id"])] == "right"
    client.put(base(aid) + f"/verdicts/{ch['id']}", json={"verdict": None})
    assert client.get(base(aid)).json()["verdicts"] == {}


def test_removing_the_fault_restores_the_tools_score(client, aid):
    tool = client.get(base(aid)).json()["tool"]
    fid = fault(client, aid, weight="heavy").json()["id"]
    assert client.get(base(aid)).json()["person"] < tool
    assert client.delete(base(aid) + f"/faults/{fid}").status_code == 200
    got = client.get(base(aid)).json()
    assert got["person"] == tool and got["faults"] == []
    assert client.delete(base(aid) + f"/faults/{fid}").status_code == 404


def test_the_typed_score(client, aid):
    assert client.put(base(aid) + "/score", json={"score": 40}).status_code == 200
    assert client.get(base(aid)).json()["typed"] == 40
    assert client.put(base(aid) + "/score", json={"score": None}).status_code == 200
    assert client.get(base(aid)).json()["typed"] is None
    for bad in (101, -1, "abc", True, [1]):
        r = client.put(base(aid) + "/score", json={"score": bad})
        assert r.status_code == 400 and r.json()["error"].endswith(".") and "0 to 100" in r.json()["error"], bad
        assert r.json()["error"].count(". ") == 0
    assert client.get(base(aid)).json()["typed"] is None


def test_unknown_things_are_refused(client, aid):
    assert fault(client, aid, rule="NOPE-9").status_code == 400
    assert client.get("/api/assessments/1218-000000-0000/corrections").status_code == 404
    assert client.post("/api/assessments/1218-000000-0000/corrections/faults", json={"boxes": [[1, 1, 5, 5]], "rules": []}).status_code == 404
    assert fault(client, aid, boxes=[[100, 100, 5000, 200]]).status_code == 400
    assert fault(client, aid, boxes=[[-5, 100, 50, 200]]).status_code == 400
    assert fault(client, aid, boxes=[]).status_code == 400
    assert fault(client, aid, boxes=[[300, 300, 200, 400]]).status_code == 400
    assert fault(client, aid, weight="huge").status_code == 400
    assert client.put(base(aid) + "/verdicts/9999", json={"verdict": "wrong"}).status_code == 404
    assert client.put(base(aid) + "/verdicts/1", json={"verdict": "maybe"}).status_code == 400
    assert client.get(base(aid)).json()["faults"] == []


def test_propose_answers_an_empty_list_for_now(client, aid):
    r = client.post(base(aid) + "/propose", json={"boxes": [[100, 100, 400, 200]], "words": "too much text"})
    assert r.status_code == 200 and r.json() == {"rules": []}


def test_price_of_a_rule_at_each_weight(client, aid):
    p = [client.post(base(aid) + "/price", json={"rules": [{"id": "TYPE-1", "weight": w}]}).json()["rules"][0]["points"] for w in ("light", "clear", "heavy")]
    assert 0 < p[0] < p[1] < p[2]


def test_a_second_person_sees_no_correction(make_client, monkeypatch, png):
    monkeypatch.setenv("LEAN_TOKEN", TOKEN)
    c = make_client()
    a = c.post("/api/assess", content=png, headers={**ANN, "content-type": "image/png"}).json()["id"]
    assert fault(c, a, headers=ANN, weight="heavy").status_code == 200
    c.put(base(a) + "/score", json={"score": 30}, headers=ANN)
    mine, his = c.get(base(a), headers=ANN).json(), c.get(base(a), headers=BOB).json()
    assert mine["person"] < mine["tool"] and len(mine["faults"]) == 1 and mine["typed"] == 30
    assert his["faults"] == [] and his["typed"] is None and his["person"] == his["tool"] == mine["tool"]
    files = list((config.data_dir() / "tune" / "people").glob(f"*/corrections/{a}.json"))
    assert len(files) == 1 and len(files[0].parent.parent.name) == 64


def test_the_readings_own_record_is_unchanged(client, aid):
    from server import store
    d = store._dir(aid)
    before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in d.iterdir()}
    fid = fault(client, aid, weight="heavy").json()["id"]
    client.put(base(aid) + "/verdicts/1", json={"verdict": "wrong"})
    client.put(base(aid) + "/score", json={"score": 55})
    client.get(base(aid))
    client.delete(base(aid) + f"/faults/{fid}")
    after = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in d.iterdir()}
    assert before == after


def _high(aid):
    """Setup: a reading whose tool score is 80 or more (the fake engine reads 65.9)."""
    from server import store
    f = store._dir(aid) / "result.json"
    a = json.loads(f.read_text())
    a["score"] = 88.0
    f.write_text(json.dumps(a))


def test_a_disqualifying_fault_puts_a_ceiling_of_79(client, aid):
    _high(aid)
    assert client.get(base(aid)).json()["tool"] >= 80
    fault(client, aid, weight="heavy")
    after_heavy = client.get(base(aid)).json()["person"]
    d1 = fault(client, aid, weight="disqualifying", rule="TYPE-1").json()
    got = client.get(base(aid)).json()
    assert got["person"] <= 79 and got["ceiling"] == 79 and got["faults"][1]["disqualifying"] is True
    assert got["faults"][1]["points"] == got["faults"][0]["points"]  # it costs as heavy
    d2 = fault(client, aid, weight="disqualifying", rule="A11Y-2").json()
    assert client.get(base(aid)).json()["person"] <= 79
    client.delete(base(aid) + f"/faults/{d1['id']}")
    assert client.get(base(aid)).json()["person"] <= 79  # the second one still stands
    client.delete(base(aid) + f"/faults/{d2['id']}")
    back = client.get(base(aid)).json()
    assert back["person"] == after_heavy and back["ceiling"] is None


def test_the_ceiling_is_the_persons_own(make_client, monkeypatch, png):
    monkeypatch.setenv("LEAN_TOKEN", TOKEN)
    c = make_client()
    a = c.post("/api/assess", content=png, headers={**ANN, "content-type": "image/png"}).json()["id"]
    _high(a)
    fault(c, a, weight="disqualifying", headers=ANN)
    assert c.get(base(a), headers=ANN).json()["person"] <= 79
    his = c.get(base(a), headers=BOB).json()
    assert his["person"] == his["tool"] == 88.0


# ---------------------------------------------------------------- written feedback on a score
WORDS_A, WORDS_B = "too kind, the band of filters is cluttered", "fair, but the table header is too faint"


def test_the_words_on_the_score_are_saved_and_read_back(client, aid):
    assert client.get(base(aid)).json()["why"] is None
    r = client.put(base(aid) + "/score", json={"score": 40, "why": WORDS_A})
    assert r.status_code == 200 and r.json() == {"typed": 40, "why": WORDS_A}
    got = client.get(base(aid)).json()
    assert got["typed"] == 40 and got["why"] == WORDS_A
    client.put(base(aid) + "/score", json={"why": ""})
    got = client.get(base(aid)).json()
    assert got["why"] is None and got["typed"] == 40  # the words alone leave the score as it was


def test_words_over_a_thousand_characters_are_refused(client, aid):
    assert client.put(base(aid) + "/score", json={"why": "x" * 1000}).status_code == 200
    r = client.put(base(aid) + "/score", json={"why": "x" * 1001})
    assert r.status_code == 400 and "1,000" in r.json()["error"] and r.json()["error"].count(". ") == 0
    assert client.put(base(aid) + "/score", json={"why": 5}).status_code == 400
    assert client.get(base(aid)).json()["why"] == "x" * 1000


def _two_persons(make_client, monkeypatch, png):
    monkeypatch.setenv("LEAN_TOKEN", TOKEN)
    c = make_client()
    a = c.post("/api/assess", content=png, headers={**ANN, "content-type": "image/png"}).json()["id"]
    c.put(base(a) + "/score", json={"score": 40, "why": WORDS_A}, headers=ANN)
    fault(c, a, headers=ANN, weight="heavy", words="filters band")
    c.put(base(a) + "/verdicts/1", json={"verdict": "wrong"}, headers=ANN)
    c.put(base(a) + "/score", json={"score": 55, "why": WORDS_B}, headers=BOB)
    return c, a


def test_a_second_person_keeps_separate_words(make_client, monkeypatch, png):
    c, a = _two_persons(make_client, monkeypatch, png)
    assert c.get(base(a), headers=ANN).json()["why"] == WORDS_A
    assert c.get(base(a), headers=BOB).json()["why"] == WORDS_B


def test_the_export_holds_one_line_for_each_reading_and_person(make_client, monkeypatch, png):
    from server import __version__
    c, a = _two_persons(make_client, monkeypatch, png)
    lines = c.get("/api/feedback", headers=ANN).json()["feedback"]
    assert len(lines) == 2 and {x["why"] for x in lines} == {WORDS_A, WORDS_B}
    tool = c.get(base(a), headers=ANN).json()["tool"]
    for x in lines:
        assert x["reading"] == a and x["tool"] == tool and x["version"] == __version__ and len(x["person"]) == 64 and x["day"]
    ann = next(x for x in lines if x["why"] == WORDS_A)
    assert ann["typed"] == 40 and ann["faults"][0]["words"] == "filters band" and ann["faults"][0]["rules"][0]["weight"] == "heavy" and ann["verdicts"] == {"1": "wrong"}
    assert "A" * 40 not in json.dumps(lines)  # the cookie is never in it

    def keys(o):
        if isinstance(o, dict):
            for k, v in o.items():
                yield k
                yield from keys(v)
        elif isinstance(o, list):
            for v in o:
                yield from keys(v)
    bad = [k for k in keys(lines) if any(w in k.lower() for w in ("box", "pic", "image", "crop", "base64"))]
    assert bad == []


def test_the_export_needs_the_token_when_one_is_set(make_client, monkeypatch, png):
    c, a = _two_persons(make_client, monkeypatch, png)
    assert c.get("/api/feedback").status_code == 401


def test_the_export_is_open_on_a_private_machine(client, aid):
    client.put(base(aid) + "/score", json={"score": 40, "why": WORDS_A})
    assert [x["why"] for x in client.get("/api/feedback").json()["feedback"]] == [WORDS_A]
