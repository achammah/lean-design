"""POST /api/assessments/{aid}/corrections/propose: the tool's model proposes the rules a marked part may break.
The model client is a stand-in here: no test calls a real model."""
import logging

import pytest

from conftest import png_bytes
from server import corrections

KEY = {"X-Gemini-Key": "AIzaSyOWNkeyOWNkeyOWNkeyOWNkey0123456789"}
BODY = {"boxes": [[100, 100, 400, 200]], "words": "the text is too small"}
NOTE = "Add a model key to get proposed rules."


@pytest.fixture
def aid(client):
    return client.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")}).json()["id"]


@pytest.fixture
def model(monkeypatch):
    """The stand-in: records each call, answers what the test sets in `m.say` (a dict, or an exception to raise)."""
    class M:
        calls = []
        say = {"rules": []}

    def fake(prompt, image):
        M.calls.append((prompt, image))
        if isinstance(M.say, Exception):
            raise M.say
        return M.say
    monkeypatch.setattr(corrections, "model_json", fake)
    M.calls = []
    return M


def ids(client, n=3):
    return [r["id"] for r in client.get("/api/rules").json()["rules"]][:n]


def post(client, aid, body=BODY, **kw):
    return client.post(f"/api/assessments/{aid}/corrections/propose", json=body, **kw)


def test_P1_a_proposal_comes_back_ranked_with_valid_ids_and_sentences(client, aid, model):
    a, b, c = ids(client)
    model.say = {"rules": [{"id": b, "why": "The body text is set too small to read."}, {"id": a, "why": "Two sizes sit close together."}, {"id": c, "why": "x"}]}
    r = post(client, aid, headers=KEY)
    assert r.status_code == 200, r.text
    got = r.json()["rules"]
    assert [x["id"] for x in got] == [b, a, c]
    assert got[0]["why"] == "The body text is set too small to read." and all(x["why"] for x in got)
    assert len(model.calls) == 1
    prompt, image = model.calls[0]
    assert a in prompt and b in prompt and "the text is too small" in prompt and image is not None


def test_P1b_at_most_five_rules_and_at_most_twenty_words(client, aid, model):
    many = ids(client, 8)
    long = " ".join(["word"] * 40)
    model.say = {"rules": [{"id": i, "why": long} for i in many]}
    got = post(client, aid, headers=KEY).json()["rules"]
    assert len(got) <= 5 and all(len(x["why"].split()) <= 20 for x in got)


def test_P2_an_invented_id_is_dropped(client, aid, model):
    a = ids(client)[0]
    model.say = {"rules": [{"id": "NOPE-99", "why": "made up"}, {"id": a, "why": "Real."}, {"id": a, "why": "Twice."}]}
    got = post(client, aid, headers=KEY).json()["rules"]
    assert [x["id"] for x in got] == [a]


def test_P3_with_no_key_the_answer_is_an_empty_list_and_a_note_and_no_model_call(client, aid, model, monkeypatch):
    monkeypatch.setattr("server.config.gemini_key_present", lambda: False)
    monkeypatch.setattr("server.ports.status", lambda: {"engine": "real", "rules": "demo"})
    r = post(client, aid)
    assert r.status_code == 200 and r.json() == {"rules": [], "note": NOTE}
    assert model.calls == []


def test_P3b_the_demo_engine_with_no_key_answers_the_plain_empty_list(client, aid, model, monkeypatch):
    monkeypatch.setattr("server.config.gemini_key_present", lambda: False)
    assert post(client, aid).json() == {"rules": []} and model.calls == []


@pytest.mark.parametrize("say", [RuntimeError("the model stopped"), {"nothing": 1}, {"rules": "no"}, ["a", "list"]])
def test_P4_a_model_error_or_a_broken_answer_is_an_empty_list_and_one_log_line(client, aid, model, caplog, say):
    model.say = say
    with caplog.at_level(logging.INFO):
        r = post(client, aid, headers=KEY)
    assert r.status_code == 200 and r.json()["rules"] == []
    lines = [x for x in caplog.records if x.name == "server.corrections"]
    assert len(lines) == 1 and "AIza" not in lines[0].getMessage()


def test_P4b_a_box_outside_the_picture_is_refused_and_no_model_call(client, aid, model):
    r = post(client, aid, {"boxes": [[0, 0, 99999, 10]], "words": ""}, headers=KEY)
    assert r.status_code == 400 and model.calls == []


def test_P5_another_persons_reading_answers_404_in_public_mode(make_client, monkeypatch, model):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", "operator-secret-for-tests")
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    from server import public
    public.reset_limits()
    ann, bob = make_client(), make_client()
    ann.headers.update({"x-forwarded-for": "10.0.0.1"}), bob.headers.update({"x-forwarded-for": "10.0.0.2"})
    a = ann.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")}, headers=KEY).json()["id"]
    assert post(bob, a, headers=KEY).status_code == 404
    assert post(ann, a, headers=KEY).status_code == 200
    public.reset_limits()


def test_P6_in_public_mode_a_call_on_the_studio_key_counts_per_minute_and_not_as_a_free_reading(make_client, monkeypatch, model):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", "operator-secret-for-tests")
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    monkeypatch.setattr("server.config.gemini_key_present", lambda: True)
    from server import public
    public.reset_limits()
    v = make_client()
    v.headers.update({"x-forwarded-for": "10.0.0.7"})
    a = v.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")}).json()["id"]  # one free reading, on the studio key
    me = next(iter(public._free_load()["people"]))
    free_before, minute_before = public._free_load()["people"][me], len(public._minute[public._addr_hash("10.0.0.7")])
    model.say = {"rules": []}
    for _ in range(public.PER_MINUTE - minute_before):
        assert post(v, a).status_code == 200
    assert public._free_load()["people"][me] == free_before
    r = post(v, a)
    assert r.status_code == 429 and r.json()["error"].startswith("Too many readings from your address. Wait ")
    assert len(model.calls) == public.PER_MINUTE - minute_before
    public.reset_limits()
