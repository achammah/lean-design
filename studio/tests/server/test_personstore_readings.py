"""A signed-in person's readings survive a deploy (R1 to R7): each reading is mirrored into the account as two documents
("reading", "reading-picture") and written back on demand. Fake sign-in service and fake Data API of test_accounts."""
import base64
import io
import json
import shutil

import pytest
from PIL import Image

from conftest import png_bytes
from server import config, personstore, public
from test_accounts import fake, sign_up  # noqa: F401


@pytest.fixture(autouse=True)
def public_env(env, monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", "operator-secret-for-tests")
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    monkeypatch.setattr(public, "FREE_READINGS", 1000)
    monkeypatch.setattr(public, "PER_MINUTE", 1000)
    public.reset_limits()
    personstore.reset()
    yield
    personstore.reset()
    public.reset_limits()


def docs(fake, uid, kind):  # noqa: F811
    return {k: r["value"] for (u, kd, k), r in fake.rows.items() if u == uid and kd == kind}


def read(c, w=3000, h=2000, color=(240, 240, 250)):
    r = c.post("/api/assess", files={"file": ("s.png", png_bytes(w, h, color), "image/png")})
    assert r.status_code == 200, r.text
    return r.json()["id"]


def stored(aid):
    return json.loads((config.data_dir() / "assessments" / aid / "result.json").read_text())


def deploy():
    """A new deploy: the readings folder, the owners and the free count are gone; the process is new."""
    shutil.rmtree(config.data_dir() / "assessments", ignore_errors=True)
    shutil.rmtree(config.data_dir() / "public", ignore_errors=True)
    public.reset_limits()
    personstore.reset()


def test_r1_a_reading_lands_in_the_account_as_two_documents(fake, client):  # noqa: F811
    uid = sign_up(client).json()["account"]["id"]
    aid = read(client)
    personstore.wait()
    rd, pic = docs(fake, uid, "reading"), docs(fake, uid, "reading-picture")
    assert set(rd) == {aid} and set(pic) == {aid}
    assert rd[aid]["record"] == stored(aid)
    assert rd[aid]["score"] == stored(aid)["score"] and rd[aid]["day"] and "screen" in rd[aid]
    assert len(json.dumps(pic[aid])) < 350_000
    im = Image.open(io.BytesIO(base64.b64decode(pic[aid]["jpeg"])))
    assert im.format == "JPEG" and max(im.size) <= 1600 and im.size[0] / im.size[1] == pytest.approx(1.5, abs=0.01)


def test_r2_after_a_deploy_the_record_the_picture_and_the_list_answer_as_before(fake, client):  # noqa: F811
    uid = sign_up(client).json()["account"]["id"]
    aid = read(client)
    personstore.wait()
    before = stored(aid)
    for route in (f"/api/assessments/{aid}", f"/api/assessments/{aid}/picture.jpg", f"/api/assessments/{aid}/small.jpg", "/api/assessments"):
        deploy()
        r = client.get(route)
        assert r.status_code == 200, (route, r.text[:200])
        if route.endswith("jpg"):
            assert Image.open(io.BytesIO(r.content)).format == "JPEG"
        elif route == "/api/assessments":
            assert [x["id"] for x in r.json()["assessments"]] == [aid]
        else:
            assert r.json()["id"] == aid
        assert stored(aid) == before
    deploy()
    assert client.get(f"/api/assessments/{aid}/corrections").status_code == 200  # the corrections route restores too
    assert client.get(f"/api/assessments/{aid}/attest").status_code == 200


def test_r3_a_13th_reading_removes_the_oldest_pair(fake, client):  # noqa: F811
    uid = sign_up(client).json()["account"]["id"]
    ids = [read(client, 400, 300, (i * 10, 50, 50)) for i in range(13)]
    personstore.wait()
    rd, pic = docs(fake, uid, "reading"), docs(fake, uid, "reading-picture")
    assert len(rd) == len(pic) == 12 and set(rd) == set(pic)
    assert ids[0] not in rd and all(i in rd for i in ids[1:])


def test_r4_another_account_gets_404_before_and_after_a_restore(fake, make_client):  # noqa: F811
    a, b = make_client(), make_client()
    sign_up(a, "ada@example.com", "Ada")
    sign_up(b, "bob@example.com", "Bob")
    aid = read(a)
    personstore.wait()
    assert b.get(f"/api/assessments/{aid}").status_code == 404
    deploy()
    assert b.get(f"/api/assessments/{aid}").status_code == 404
    assert a.get(f"/api/assessments/{aid}").status_code == 200
    assert b.get(f"/api/assessments/{aid}").status_code == 404
    assert b.get(f"/api/assessments/{aid}/picture.jpg").status_code == 404
    assert b.get("/api/assessments").json()["assessments"] == []


def test_r5_a_failing_account_store_does_not_fail_the_reading_and_the_next_sends_both(fake, client, monkeypatch):  # noqa: F811
    """The store fails for the two reading kinds (the whole store down also stops the credits check of server/credits.py)."""
    from server import accountdb
    uid = sign_up(client).json()["account"]["id"]
    real, down = accountdb.put, {"on": True}

    def put(request, kind, key, value):
        if down["on"] and kind in ("reading", "reading-picture"):
            raise accountdb.SaveFailed()
        return real(request, kind, key, value)
    monkeypatch.setattr(accountdb, "put", put)
    n0 = personstore.failures()
    first = read(client)
    personstore.wait()
    assert personstore.failures() > n0 and docs(fake, uid, "reading") == {}
    down["on"] = False
    second = read(client)
    personstore.wait()
    assert set(docs(fake, uid, "reading")) == {first, second} == set(docs(fake, uid, "reading-picture"))


def test_r6_a_visitors_reading_makes_no_account_call(fake, client, monkeypatch):  # noqa: F811
    from server import accountdb
    calls = []
    for name in ("get", "list", "put", "delete"):
        monkeypatch.setattr(accountdb, name, lambda *a, _n=name, **k: calls.append(_n))
    aid = read(client)
    assert client.get(f"/api/assessments/{aid}").status_code == 200
    assert client.get("/api/assessments").status_code == 200
    personstore.wait()
    assert calls == []


def test_r7_a_correction_made_after_a_restore_lands_on_the_restored_reading(fake, client):  # noqa: F811
    from server import taste
    uid = sign_up(client).json()["account"]["id"]
    aid = read(client)
    personstore.wait()
    deploy()
    r = client.post(f"/api/assessments/{aid}/corrections/faults", json={"boxes": [[100, 100, 400, 200]], "words": "too much text", "rules": [{"id": "TYPE-1", "weight": "clear"}]})
    assert r.status_code == 200, r.text
    got = client.get(f"/api/assessments/{aid}/corrections")
    assert got.status_code == 200 and len(got.json()["faults"]) == 1
    personstore.wait()
    pid = personstore.person_of(uid)
    assert (taste.root() / "people" / pid / "corrections" / f"{aid}.json").is_file()


def test_a_deleted_reading_leaves_the_account(fake, client):  # noqa: F811
    uid = sign_up(client).json()["account"]["id"]
    aid = read(client)
    personstore.wait()
    assert client.delete(f"/api/assessments/{aid}").status_code == 200
    personstore.wait()
    assert docs(fake, uid, "reading") == {} and docs(fake, uid, "reading-picture") == {}
