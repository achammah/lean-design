"""A signed-in person's Tune picks, tunings and corrections are kept in their account (U1 to U7), against the fake sign-in service
and the fake Data API of test_accounts. The folder on disk stays the working copy; personstore mirrors it into the account."""
import hashlib
import shutil

import pytest

from conftest import png_bytes
from server import accountdb, config, personstore, taste, taste_seed
from test_accounts import fake, sign_up  # noqa: F401 (the fixture and the helper of the account tests)
from test_taste_server import make_source


@pytest.fixture(autouse=True)
def public_env(env, monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", "operator-secret-for-tests")
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    from server import public
    public.reset_limits()
    taste_seed.seed(*make_source(env))
    personstore.reset()
    yield
    personstore.reset()
    public.reset_limits()


PAIRS = [("s0-d00", "s0-d01"), ("s0-d02", "s0-d03"), ("s0-d04", "s0-d05"), ("s0-d06", "s0-d07")]


def pick(c, n=0):
    a, b = PAIRS[n]
    r = c.post("/api/tune/pick", json={"a": a, "b": b, "winner": a, "ms": 500})
    assert r.status_code == 200, r.text
    return r


def count(c):
    r = c.get("/api/tune/state")
    assert r.status_code == 200, r.text
    return r.json()["picks"] if "picks" in r.json() else r.json().get("counted")


def people_dir():
    return config.data_dir() / "tune" / "people"


def folder_of(pid):
    return people_dir() / pid


def files_of(pid):
    d = folder_of(pid)
    return {str(p.relative_to(d)): p.read_bytes() for p in sorted(d.rglob("*")) if p.is_file()} if d.is_dir() else {}


def docs(fake, uid):  # noqa: F811
    return {k: r["value"] for (u, kind, k), r in fake.rows.items() if u == uid and kind == "person"}


def cookie_person(c):
    return hashlib.sha256(c.cookies["lean_person"].encode()).hexdigest()


def sign_in(c, email="ada@example.com", password="longenough1"):
    return c.post("/api/account/sign-in", json={"email": email, "password": password})


def settle():
    personstore.wait()


def test_u1_a_pick_lands_on_disk_and_in_the_account(fake, client):  # noqa: F811
    r = sign_up(client)
    uid = r.json()["account"]["id"]
    pick(client)
    settle()
    pid = personstore.person_of(uid)
    assert folder_of(pid).is_dir() and "picks.jsonl" in files_of(pid)
    d = docs(fake, uid)
    assert set(d) == set(files_of(pid)) and "picks.jsonl" in d
    for k, raw in files_of(pid).items():
        assert d[k]["text"] == raw.decode("utf-8") and d[k]["sha"] == hashlib.sha256(raw).hexdigest()
    assert not any(p.name.endswith(".tmp") for p in folder_of(pid).rglob("*"))
    # the person is not the cookie's person
    assert not folder_of(cookie_person(client)).exists() or "picks.jsonl" not in files_of(cookie_person(client))


def test_u2_the_same_account_from_a_second_client_sees_the_picks(fake, make_client):  # noqa: F811
    one = make_client()
    sign_up(one)
    for n in range(3):
        pick(one, n)
    settle()
    two = make_client()
    assert sign_in(two).status_code == 200
    assert count(two) == count(one) == 3


def test_u3_a_new_deploy_restores_every_file_byte_for_byte(fake, client):  # noqa: F811
    uid = sign_up(client).json()["account"]["id"]
    for n in range(3):
        pick(client, n)
    client.put("/api/tune/use", json={"on": False})
    settle()
    pid = personstore.person_of(uid)
    before = files_of(pid)
    assert len(before) >= 1 and count(client) == 3
    shutil.rmtree(people_dir())
    personstore.reset()  # a new process
    assert count(client) == 3  # the first request rebuilds the folder
    assert files_of(pid) == before


def test_u3_restore_with_a_failing_store_does_not_fail_the_request_and_is_tried_again(fake, client, monkeypatch):  # noqa: F811
    import time
    from types import SimpleNamespace
    off = [0.0]
    real = time.time
    monkeypatch.setattr(personstore, "time", SimpleNamespace(time=lambda: real() + off[0], sleep=time.sleep))
    uid = sign_up(client).json()["account"]["id"]
    pick(client)
    settle()
    pid = personstore.person_of(uid)
    before = files_of(pid)
    shutil.rmtree(people_dir())
    personstore.reset()
    fake.fail_data = True
    assert client.get("/api/tune/state").status_code == 200
    fake.fail_data = False
    off[0] = personstore.QUICK_PAUSE + 1  # a store that refused at once is asked again after QUICK_PAUSE seconds
    assert count(client) == 1 and files_of(pid) == before


def test_u4_a_visitors_work_is_adopted_at_sign_up_and_not_merged_into_an_account_with_work(fake, make_client):  # noqa: F811
    v = make_client()
    for n in range(3):
        pick(v, n)
    aid = v.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")}).json()["id"]
    r = v.post(f"/api/assessments/{aid}/corrections/faults", json={"boxes": [[100, 100, 400, 200]], "words": "too much text", "rules": [{"id": "TYPE-1", "weight": "clear"}]})
    assert r.status_code == 200, r.text
    vp = cookie_person(v)
    seen = files_of(vp)
    assert f"corrections/{aid}.json" in seen and "picks.jsonl" in seen
    uid = sign_up(v).json()["account"]["id"]
    settle()
    pid = personstore.person_of(uid)
    assert files_of(pid) == seen
    assert set(docs(fake, uid)) == set(seen)
    assert count(v) == 3
    from server import corrections
    assert len(corrections._load(pid, aid)["faults"]) == 1  # the correction is the account's now
    assert files_of(vp) == seen  # the visitor's own folder stays as it was
    # a second visitor with 2 picks signs in to the account that has work: nothing is adopted
    w = make_client()
    pick(w, 0)
    pick(w, 1)
    wp = cookie_person(w)
    wseen = files_of(wp)
    assert sign_in(w).status_code == 200
    settle()
    assert count(w) == 3 and files_of(pid) == seen and set(docs(fake, uid)) == set(seen)
    assert files_of(wp) == wseen


def test_u5_a_failing_store_does_not_fail_the_pick_and_the_next_write_sends_both(fake, client, caplog):  # noqa: F811
    uid = sign_up(client).json()["account"]["id"]
    pick(client, 0)
    settle()
    pid = personstore.person_of(uid)
    fake.fail_data = True
    n0 = personstore.failures()
    assert pick(client, 1).status_code == 200
    settle()
    assert personstore.failures() > n0
    assert files_of(pid)["picks.jsonl"].decode().count("\n") == 2
    assert docs(fake, uid)["picks.jsonl"]["text"].count("\n") == 1  # the account still has the first pick only
    fake.fail_data = False
    pick(client, 2)
    settle()
    assert docs(fake, uid)["picks.jsonl"]["text"] == files_of(pid)["picks.jsonl"].decode()
    assert docs(fake, uid)["picks.jsonl"]["text"].count("\n") == 3


def test_u6_two_accounts_never_see_each_others_documents_or_folders(fake, make_client):  # noqa: F811
    a, b = make_client(), make_client()
    ua = sign_up(a, "ada@example.com", "Ada").json()["account"]["id"]
    ub = sign_up(b, "bob@example.com", "Bob").json()["account"]["id"]
    pick(a, 0)
    pick(a, 1)
    pick(b, 2)
    settle()
    assert count(a) == 2 and count(b) == 1
    pa, pb = personstore.person_of(ua), personstore.person_of(ub)
    assert pa != pb and folder_of(pa).is_dir() and folder_of(pb).is_dir()
    da, db = docs(fake, ua), docs(fake, ub)
    assert da["picks.jsonl"]["text"].count("\n") == 2 and db["picks.jsonl"]["text"].count("\n") == 1
    shutil.rmtree(people_dir())
    personstore.reset()
    assert count(b) == 1 and count(a) == 2
    assert files_of(pb)["picks.jsonl"].decode() == db["picks.jsonl"]["text"]
    assert files_of(pa)["picks.jsonl"].decode() == da["picks.jsonl"]["text"]


def test_u7_a_visitor_behaves_as_before_and_calls_no_account_store(fake, client, monkeypatch):  # noqa: F811
    calls = []
    for name in ("get", "list", "put", "delete"):
        monkeypatch.setattr(accountdb, name, lambda *a, _n=name, **k: calls.append(_n))
    for n in range(3):
        pick(client, n)
    assert count(client) == 3
    client.post("/api/tune/undo")
    client.post("/api/tune/reset")
    settle()
    assert calls == []
    assert folder_of(cookie_person(client)).is_dir()


def test_a_file_over_the_limit_is_split_and_restored(fake, client, monkeypatch):  # noqa: F811
    monkeypatch.setattr(personstore, "MAX_CHARS", 40)
    uid = sign_up(client).json()["account"]["id"]
    for n in range(3):
        pick(client, n)
    settle()
    pid = personstore.person_of(uid)
    before = files_of(pid)
    assert any("#" in k for k in docs(fake, uid))
    shutil.rmtree(people_dir())
    personstore.reset()
    assert count(client) == 3 and files_of(pid) == before


def test_a_deleted_or_renamed_file_deletes_its_document(fake, client):  # noqa: F811
    uid = sign_up(client).json()["account"]["id"]
    pick(client, 0)
    assert client.post("/api/tune/reset").status_code == 200
    settle()
    pid = personstore.person_of(uid)
    assert set(docs(fake, uid)) == set(files_of(pid))
    assert "picks.jsonl" not in docs(fake, uid) and any(k.startswith("picks-") for k in docs(fake, uid))


def test_a_reading_made_as_a_visitor_stays_visible_to_the_browser_after_sign_in(fake, client):  # noqa: F811
    aid = client.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")}).json()["id"]
    assert client.get(f"/api/assessments/{aid}").status_code == 200
    sign_up(client)
    assert client.get(f"/api/assessments/{aid}").status_code == 200
