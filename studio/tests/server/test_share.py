"""Share the score of a site on X. The engine is the fake one; a site reading is a reading whose record holds a site address, as the site route writes it."""
import io
import re
import threading
import time

import pytest
from PIL import Image

from conftest import png_bytes

HOST = "studio.example.org"
ADDRESS = "https://www.example.com/pricing"


@pytest.fixture(autouse=True)
def public_env(monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    monkeypatch.setenv("LEAN_ALLOWED_HOSTS", HOST)
    monkeypatch.setenv("STUDIO_SHARE_SECRET", "test-share-secret-one")
    from server import public
    public.reset_limits()
    yield
    public.reset_limits()


def person(make_client, ip):
    c = make_client()
    c.headers.update({"x-forwarded-for": ip, "host": HOST})
    return c


def reading(c, site=True):
    r = c.post("/api/assess", files={"file": ("s.png", png_bytes(1440, 2400, (30, 60, 120)), "image/png")})
    assert r.status_code == 200, r.text
    a = r.json()
    if site:  # what /api/assess/site writes after the reading: the address the reading came from
        import json
        from server import config
        f = config.data_dir() / "assessments" / a["id"] / "result.json"
        d = json.loads(f.read_text())
        d["address"] = ADDRESS
        f.write_text(json.dumps(d))
    return a


def share(c, aid):
    return c.post(f"/api/assessments/{aid}/share")


def test_x1_owner_makes_a_share(make_client):
    c = person(make_client, "10.0.0.1")
    a = reading(c)
    r = share(c, a["id"])
    assert r.status_code == 200, r.text
    j = r.json()
    assert set(j) >= {"slug", "link", "post", "card"}
    assert re.fullmatch(r"[A-Za-z0-9_-]+\.[A-Za-z0-9_-]{22}", j["slug"])  # the token: payload, a dot, 16 bytes of signature
    assert j["link"] == f"https://{HOST}/s/{j['slug']}"
    assert j["card"] == f"https://{HOST}/s/{j['slug']}/card.png"
    score = round(a["score"])
    assert j["post"] == f"www.example.com scores {score} of 100 on Lean Design. Score your site:"
    assert c.get(f"/api/assessments/{a['id']}/share").json() == {"can": True}


def test_x2_second_post_gives_same_share(make_client):
    c = person(make_client, "10.0.0.1")
    a = reading(c)
    assert share(c, a["id"]).json()["slug"] == share(c, a["id"]).json()["slug"]


def test_x3_other_person_and_not_a_site(make_client):
    c, d = person(make_client, "10.0.0.1"), person(make_client, "10.0.0.2")
    a = reading(c)
    assert share(d, a["id"]).status_code == 404
    assert d.get(f"/api/assessments/{a['id']}/share").status_code == 404
    p = reading(c, site=False)
    r = share(c, p["id"])
    assert r.status_code == 400
    assert re.fullmatch(r"[^.]+\.", r.json()["error"]), r.json()
    assert c.get(f"/api/assessments/{p['id']}/share").json() == {"can": False}


def test_x4_share_page_has_tags_and_no_cookie(make_client):
    c = person(make_client, "10.0.0.1")
    a = reading(c)
    slug = share(c, a["id"]).json()["slug"]
    v = make_client()  # a stranger, no cookie
    r = v.get(f"/s/{slug}", headers={"host": HOST})
    assert r.status_code == 200
    assert "set-cookie" not in r.headers and not v.cookies
    h = r.text
    for p in ("og:title", "og:description", "og:image", "og:url", "twitter:title", "twitter:image"):
        assert re.search(rf'<meta (?:property|name)="{p}" content="[^"]+"', h), p
    assert 'name="twitter:card" content="summary_large_image"' in h
    assert f'property="og:image" content="https://{HOST}/s/{slug}/card.png"' in h
    assert f'property="og:url" content="https://{HOST}/s/{slug}"' in h
    assert "www.example.com" in h and "Score your site" in h
    assert ADDRESS not in h and a["id"] not in h  # nothing else of the reading


def test_x5_card_is_a_1200_by_630_png(make_client):
    c = person(make_client, "10.0.0.1")
    slug = share(c, reading(c)["id"]).json()["slug"]
    r = make_client().get(f"/s/{slug}/card.png", headers={"host": HOST})
    assert r.status_code == 200 and r.headers["content-type"] == "image/png"
    assert "set-cookie" not in r.headers
    assert Image.open(io.BytesIO(r.content)).size == (1200, 630)


def test_x6_a_signed_link_cannot_be_withdrawn(make_client):
    c = person(make_client, "10.0.0.1")
    a = reading(c)
    slug = share(c, a["id"]).json()["slug"]
    assert c.delete(f"/api/assessments/{a['id']}/share").status_code in (403, 405)  # no DELETE any more (public mode: read-only 403)
    v = make_client()
    assert v.get(f"/s/{slug}", headers={"host": HOST}).status_code == 200
    assert v.get(f"/s/{slug}/card.png", headers={"host": HOST}).status_code == 200


def test_x7_public_mode_visitor_and_unknown_host(make_client):
    c = person(make_client, "10.0.0.1")
    slug = share(c, reading(c)["id"]).json()["slug"]
    v = make_client()
    r = v.get(f"/s/{slug}", headers={"host": "internal-probe.local"})
    assert r.status_code == 200 and "set-cookie" not in r.headers
    assert v.get(f"/s/{slug}/card.png", headers={"host": "internal-probe.local"}).status_code == 200
    n = v.get("/s/ZZZZZZZZZZ", headers={"host": "internal-probe.local"})
    assert n.status_code == 404 and "set-cookie" not in n.headers
    assert v.get("/s/../x", headers={"host": HOST}).status_code == 404
    assert v.get("/s/ZZZZZZZZZZ/card.png", headers={"host": HOST}).status_code == 404


# ---------------------------------------------------------------- the link carries its own data
class FakeShot(bytes):
    cut = False
    page_height = 900


def site_png():
    return FakeShot(png_bytes(1440, 900, (200, 220, 255)))


def new_process(monkeypatch, tmp_path_factory):
    """A new server process: an empty data folder; nothing in memory."""
    monkeypatch.setenv("STUDIO_HOME", str(tmp_path_factory.mktemp("fresh")))
    from server import share
    share._locks.clear()


def test_x9_a_token_opens_on_a_new_process_with_an_empty_data_folder(make_client, monkeypatch, tmp_path_factory):
    c = person(make_client, "10.0.0.1")
    slug = share(c, reading(c)["id"]).json()["slug"]
    new_process(monkeypatch, tmp_path_factory)
    from server import shots
    calls = []
    monkeypatch.setattr(shots, "take", lambda address, **kw: calls.append(address) or site_png())
    v = make_client()
    r = v.get(f"/s/{slug}", headers={"host": HOST})
    assert r.status_code == 200 and "set-cookie" not in r.headers
    assert 'name="twitter:card" content="summary_large_image"' in r.text and f'content="https://{HOST}/s/{slug}/card.png"' in r.text
    assert "www.example.com" in r.text and calls == []  # the page needs no file and no fetch
    k = v.get(f"/s/{slug}/card.png", headers={"host": HOST})
    assert k.status_code == 200 and k.headers["content-type"] == "image/png"
    assert Image.open(io.BytesIO(k.content)).size == (1200, 630)
    assert calls == [ADDRESS]  # the site's first screen was taken again, through shots.take
    assert v.get(f"/s/{slug}/card.png", headers={"host": HOST}).status_code == 200 and calls == [ADDRESS]  # now cached


def test_x10_a_changed_or_cut_token_is_404(make_client):
    c = person(make_client, "10.0.0.1")
    slug = share(c, reading(c)["id"]).json()["slug"]
    v = make_client()
    body, mac = slug.split(".")
    flip = lambda t, k: t[:k] + ("A" if t[k] != "A" else "B") + t[k + 1:]  # noqa: E731
    for bad in (flip(body, 5) + "." + mac, body + "." + flip(mac, 3), body + "." + mac[:-1], body, body[:-2] + "." + mac, "." + mac, body + "."):
        assert v.get(f"/s/{bad}", headers={"host": HOST}).status_code == 404, bad
        assert v.get(f"/s/{bad}/card.png", headers={"host": HOST}).status_code == 404, bad


def test_x11_a_token_signed_with_another_key_is_404(make_client, monkeypatch):
    c = person(make_client, "10.0.0.1")
    slug = share(c, reading(c)["id"]).json()["slug"]
    monkeypatch.setenv("STUDIO_SHARE_SECRET", "another-key")
    v = make_client()
    assert v.get(f"/s/{slug}", headers={"host": HOST}).status_code == 404
    assert v.get(f"/s/{slug}/card.png", headers={"host": HOST}).status_code == 404


def test_x12_the_card_of_an_unreachable_site_is_still_a_picture(make_client, monkeypatch, tmp_path_factory):
    c = person(make_client, "10.0.0.1")
    slug = share(c, reading(c)["id"]).json()["slug"]
    new_process(monkeypatch, tmp_path_factory)
    from server import shots

    def down(address, **kw):
        raise shots.ShotError("The site did not answer in 20 seconds.", 504)
    monkeypatch.setattr(shots, "take", down)
    k = make_client().get(f"/s/{slug}/card.png", headers={"host": HOST})
    assert k.status_code == 200 and Image.open(io.BytesIO(k.content)).size == (1200, 630)


def test_x13_two_requests_for_one_card_make_one_redraw(make_client, monkeypatch, tmp_path_factory):
    c = person(make_client, "10.0.0.1")
    slug = share(c, reading(c)["id"]).json()["slug"]
    new_process(monkeypatch, tmp_path_factory)
    from server import share as sh, shots
    calls = []

    def slow(address, **kw):
        calls.append(address)
        time.sleep(0.6)
        return site_png()
    monkeypatch.setattr(shots, "take", slow)
    out = []
    ts = [threading.Thread(target=lambda: out.append(sh.card_bytes(slug))) for _ in range(2)]
    [t.start() for t in ts]
    [t.join(10) for t in ts]
    assert len(out) == 2 and out[0] == out[1] and len(calls) == 1


def test_x14_the_share_key(monkeypatch, tmp_path):
    from server import share as sh
    for k in ("STUDIO_SHARE_SECRET", "STUDIO_OPERATOR_TOKEN"):
        monkeypatch.delenv(k, raising=False)
    local = sh._key()  # a local studio: a random key kept in a file of the data folder
    assert len(local) >= 32 and sh._key() == local and list((tmp_path / "data" / "shares").glob("key*"))
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", "operator-one")
    derived = sh._key()
    assert derived != local and sh._key() == derived and b"operator-one" not in derived
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", "operator-two")
    assert sh._key() != derived
    monkeypatch.setenv("STUDIO_SHARE_SECRET", "set-key")
    assert sh._key() not in (derived, local)
