"""A signed-in person's own designs in Tune (D1 to D6), against the fake sign-in service, the fake Data API of test_accounts and the server's fake engine."""
import base64
import json

import pytest

from conftest import png_bytes
from server import accountdb, personstore, public, taste, taste_seed
from test_accounts import fake, sign_up  # noqa: F401 (the fixture and the helper of the account tests)
from test_taste_server import make_source


def forget():
    try:
        from server import owndesigns
    except ImportError:
        return
    owndesigns.reset()


@pytest.fixture(autouse=True)
def public_env(env, monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    public.reset_limits()
    taste_seed.seed(*make_source(env))
    personstore.reset()
    forget()
    yield
    personstore.reset()
    forget()
    public.reset_limits()


def up(c, name="a.png", data=None):
    return c.post("/api/tune/designs", files={"file": (name, data if data is not None else png_bytes(1800, 1200, (30, 90, 200)), "image/png")})


def account_id(c):
    return c.get("/api/account").json()["account"]["id"]


def rows(fake, uid, kind):  # noqa: F811
    return {k: r["value"] for (u, kd, k), r in fake.rows.items() if u == uid and kd == kind}


def two(c):
    a, b = up(c, "one.png"), up(c, "two.png", png_bytes(1000, 1400, (200, 60, 60)))
    assert a.status_code == 200 and b.status_code == 200, (a.text, b.text)
    return a.json()["id"], b.json()["id"]


def test_d1_an_upload_makes_the_two_documents(fake, client):
    sign_up(client)
    r = up(client)
    assert r.status_code == 200, r.text
    did = r.json()["id"]
    uid = account_id(client)
    d, p = rows(fake, uid, "design"), rows(fake, uid, "design-picture")
    assert list(d) == [did] and list(p) == [did]
    assert len(json.dumps(p[did])) < 300_000
    jpg = base64.b64decode(p[did]["jpeg"])
    from PIL import Image
    import io
    assert jpg[:2] == b"\xff\xd8" and Image.open(io.BytesIO(jpg)).width <= 1700
    v = d[did]
    assert v["name"] == "a" and v["size"][0] <= 1700 and v["day"] and v["reading"]["verdicts"] and v["reading"]["score"] is not None
    lst = client.get("/api/tune/designs").json()
    assert [x["id"] for x in lst["designs"]] == [did] and lst["count"] == 1 and lst["max"] == 24 and lst["signed_in"] is True


def test_d2_two_designs_make_the_set_and_the_picture_is_private(fake, make_client):
    a, b = make_client(), make_client()
    sign_up(a, "a@example.com", "A")
    sign_up(b, "b@example.com", "B")
    visitor = make_client()
    first = up(a).json()["id"]
    assert "Your designs" not in [s["name"] for s in a.get("/api/tune/sets").json()]  # one design makes no pair
    second = up(a, "two.png").json()["id"]
    sets = a.get("/api/tune/sets").json()
    own = [s for s in sets if s["name"] == "Your designs"]
    assert len(own) == 1 and own[0]["count"] == 2 and len(sets) == 4
    pair = a.get("/api/tune/next", params={"set": own[0]["id"]}).json()["pair"]
    assert sorted(x["id"] for x in pair) == sorted([first, second])
    assert a.get(pair[0]["pic"]).status_code == 200 and a.get(pair[0]["pic"]).content[:2] == b"\xff\xd8"
    assert b.get(pair[0]["pic"]).status_code == 404 and visitor.get(pair[0]["pic"]).status_code == 404
    assert "Your designs" not in [s["name"] for s in b.get("/api/tune/sets").json()]
    assert "Your designs" not in [s["name"] for s in visitor.get("/api/tune/sets").json()]
    assert visitor.get("/api/tune/designs").json()["message"] == "Sign in to add your own designs."
    seed = json.loads((taste.source() / "pool.json").read_text())
    assert first not in json.dumps(seed) and not any(first in str(p) for p in taste.root().rglob("pool.json"))


def test_d3_a_pick_on_the_pair_is_saved_and_the_fit_runs(fake, client):
    sign_up(client)
    a, b = two(client)
    r = client.post("/api/tune/pick", json={"a": a, "b": b, "winner": a, "ms": 400})
    assert r.status_code == 200, r.text
    pid = personstore.person_of(account_id(client))
    saved = [json.loads(x) for x in (taste.root() / "people" / pid / "picks.jsonl").read_text().splitlines()]
    assert saved[0]["a"] == a and saved[0]["winner"] == a
    assert client.get("/api/tune/state").json()["counted"] == 1  # the designs' readings count like the seed's
    assert a in taste.readings(pid) and a not in taste.readings(None)
    assert taste.run_fit(pid) is True and pid not in taste._fit_error
    assert (taste.root() / "people" / pid / "weights.json").is_file()


def test_d4_the_limits_and_the_visitor(fake, client, make_client):
    visitor = make_client()
    r = up(visitor)
    assert r.status_code == 401 and r.json()["error"] == "Sign in to do this."
    assert visitor.delete("/api/tune/designs/own-12345678").status_code == 401
    sign_up(client)
    assert up(client, "x.txt", b"this is not a picture").status_code == 400
    assert up(client, "x.png", b"").status_code == 400
    two(client)
    h = personstore._handles[personstore.person_of(account_id(client))]
    base = accountdb.list(h, "design")[0]["value"]
    for n in range(22):
        accountdb.put(h, "design", f"own-{n:08x}", base)
    assert client.get("/api/tune/designs").json()["count"] == 24
    r = up(client)
    assert r.status_code == 409 and "24 designs" in r.json()["error"]
    assert client.get("/api/tune/designs").json()["count"] == 24
    big = up(client, "big.png", b"\x89PNG" + b"0" * 5_100_000)
    assert big.status_code in (400, 413)


def test_d5_a_delete_removes_both_documents_and_the_set(fake, client):
    sign_up(client)
    a, b = two(client)
    uid = account_id(client)
    assert client.delete(f"/api/tune/designs/{a}").json() == {"deleted": a}
    assert list(rows(fake, uid, "design")) == [b] and list(rows(fake, uid, "design-picture")) == [b]
    assert "Your designs" not in [s["name"] for s in client.get("/api/tune/sets").json()]
    assert client.delete(f"/api/tune/designs/{a}").status_code == 404
    assert client.get(f"/api/tune/pic/{a}").status_code == 404


def test_d6_an_upload_uses_one_reading(fake, client):
    sign_up(client)
    uid = account_id(client)
    pid = personstore.person_of(uid)
    assert public._free_load()["people"].get(pid, 0) == 0
    assert up(client).status_code == 200
    assert public._free_load()["people"][pid] == 1
    assert up(client, "b.png").status_code == 200
    assert public._free_load()["people"][pid] == 2
    d = public._free_load()
    d["people"][pid] = public.FREE_READINGS
    public._free_save(d)
    r = up(client, "c.png")
    plain = client.post("/api/assess", files={"file": ("c.png", png_bytes(), "image/png")})  # the reading route's own refusal for this person
    assert r.status_code == 402 == plain.status_code and r.json()["error"] == plain.json()["error"] and r.json()["error"]
    assert len(rows(fake, uid, "design")) == 2 and len(rows(fake, uid, "design-picture")) == 2
    assert public._free_load()["people"][pid] == public.FREE_READINGS


def test_d6b_a_refused_upload_does_not_use_a_reading(fake, client):
    sign_up(client)
    pid = personstore.person_of(account_id(client))
    assert up(client, "x.txt", b"not a picture").status_code == 400
    assert public._free_load()["people"].get(pid, 0) == 0


def test_d7_the_account_store_failing_gives_its_sentence_and_tune_still_works(fake, client, monkeypatch):
    sign_up(client)
    two(client)

    def boom(*a, **k):
        raise accountdb.SaveFailed()
    monkeypatch.setattr(accountdb, "list", boom)
    monkeypatch.setattr(accountdb, "put", boom)
    r = client.get("/api/tune/designs")
    assert r.status_code == 502 and r.json()["error"] == accountdb.SAVE_FAILED
    r = up(client)
    assert r.status_code == 502 and r.json()["error"] == accountdb.SAVE_FAILED
    forget()
    sets = client.get("/api/tune/sets").json()
    assert len(sets) == 3 and client.get("/api/tune/next").json()["pair"]
