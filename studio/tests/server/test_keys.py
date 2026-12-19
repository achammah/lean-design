"""Each person's own Gemini key. No test uses a real key: the call to the model is replaced."""
import asyncio
import base64
import json
import os
import stat
import time
from concurrent.futures import ThreadPoolExecutor

import httpx
import pytest

from conftest import png_bytes

KEY_A = "AIzaSyAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA1"
KEY_B = "AIzaSyBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB2"
KEY_H = "AIzaSyHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHHH3"
TOKEN = "tok-abcdefghijklmnop"
BEARER = {"Authorization": f"Bearer {TOKEN}"}


@pytest.fixture(autouse=True)
def model_accepts(monkeypatch):
    from server import keycheck
    monkeypatch.setenv("LEAN_KEYCHECK", "model")  # the demo engine would accept any key without asking; here the model call is the stub below
    seen = []
    monkeypatch.setattr(keycheck, "ask_model", lambda key: (seen.append(key), key != "AIzaSyREFUSEDREFUSEDREFUSEDREFUSEDREFUSE")[1])
    return seen


class Spy:
    """A reading engine that is not the demo: it records the key it sees in the thread, in a pool of its own, and later."""
    is_demo = False

    def __init__(self, wait=0.15):
        self.seen = []
        self.wait = wait

    def assess(self, image, emit=lambda e: None, *, system="lean", writer=None, **k):
        from engine import paths
        from server import fake
        me = paths.gemini_key()
        time.sleep(self.wait)
        with ThreadPoolExecutor(2) as pool:  # the second request of one reading runs in a pool
            inner = pool.submit(paths.gemini_key).result()
        time.sleep(self.wait)
        self.seen.append((me, inner, paths.gemini_key()))
        return fake.build_assessment(image.size)

    def draw(self, line, width=320):
        return "<svg></svg>"


@pytest.fixture
def real_engine(monkeypatch):
    from server import ports
    spy = Spy()
    monkeypatch.setattr(ports, "engine", lambda: spy)
    monkeypatch.setattr(ports, "status", lambda: {"engine": "real", "rules": "demo"})
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    return spy


def test_no_key_anywhere_is_402_with_need_key(client, png, real_engine):
    r = client.post("/api/assess", content=png)
    assert r.status_code == 402 and r.json()["need"] == "key" and "X-Gemini-Key" in r.json()["error"]
    r = client.post("/api/assess?stream=1", content=png)
    assert r.status_code == 402 and r.headers["content-type"].startswith("application/json")
    assert client.post("/api/layout/read", content=png).status_code == 402
    assert real_engine.seen == []  # no work was done


def test_the_header_is_the_key_of_one_call(client, png, real_engine):
    r = client.post("/api/assess", content=png, headers={"X-Gemini-Key": KEY_H})
    assert r.status_code == 200 and KEY_H not in r.text
    assert real_engine.seen == [(KEY_H, KEY_H, KEY_H)]
    assert client.post("/api/assess", content=png).status_code == 402  # not kept


def test_studio_key_counts_as_a_key(client, png, real_engine, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", KEY_A)
    assert client.post("/api/assess", content=png).status_code == 200
    assert real_engine.seen[0][0] == KEY_A  # the engine itself falls back to the studio key


def test_key_routes_on_an_own_machine_keep_one_file(client, env, png, real_engine, model_accepts):
    assert client.get("/api/key").json() == {"own": False, "studio": False, "since": None}
    for bad in ("short", 5, None, "has space in it which is long enough to pass the length"):
        assert client.put("/api/key", json={"key": bad}).status_code == 400
    r = client.put("/api/key", json={"key": "AIzaSyREFUSEDREFUSEDREFUSEDREFUSEDREFUSE"})
    assert r.status_code == 400 and "REFUSED" not in r.text and client.get("/api/key").json()["own"] is False
    r = client.put("/api/key", json={"key": KEY_A})
    assert r.status_code == 200 and KEY_A not in r.text
    st = r.json()
    assert st["own"] is True and st["since"] and set(st) == {"own", "studio", "since"}
    d = env / "data" / "keys"
    assert stat.S_IMODE(d.stat().st_mode) == 0o700
    files = list(d.glob("*.key"))
    assert [f.name for f in files] == ["own.key"] and stat.S_IMODE(files[0].stat().st_mode) == 0o600
    assert client.post("/api/assess", content=png).status_code == 200
    assert real_engine.seen[-1] == (KEY_A, KEY_A, KEY_A)
    assert KEY_A not in client.get("/api/key").text and KEY_A not in client.get("/api/health").text
    assert client.delete("/api/key").json()["own"] is False and not list(d.glob("*.key"))
    assert client.post("/api/assess", content=png).status_code == 402


def test_a_shared_server_gives_each_browser_its_own_file(make_client, env, monkeypatch, real_engine):
    monkeypatch.setenv("LEAN_TOKEN", TOKEN)
    a, b = make_client(), make_client()
    for c in (a, b):
        c.headers.update(BEARER)
    ra = a.put("/api/key", json={"key": KEY_A})
    sc = ra.headers["set-cookie"].lower()
    assert "lean_person=" in sc and "httponly" in sc and "samesite=strict" in sc and KEY_A not in ra.headers["set-cookie"]
    b.put("/api/key", json={"key": KEY_B})
    cookie_a, cookie_b = a.cookies["lean_person"], b.cookies["lean_person"]
    assert cookie_a != cookie_b
    files = sorted((env / "data" / "keys").glob("*.key"))
    assert len(files) == 2
    for f in files:  # named by a hash, never by the cookie or the key; the cookie is not written down
        assert cookie_a not in f.name and cookie_b not in f.name and len(f.stem) == 64
        assert cookie_a not in f.read_text() and cookie_b not in f.read_text()
    assert a.get("/api/key").json()["own"] and b.get("/api/key").json()["own"]
    anon = make_client()
    anon.headers.update(BEARER)
    assert anon.get("/api/key").json()["own"] is False  # a browser that saved nothing has no key
    a.delete("/api/key")
    assert a.get("/api/key").json()["own"] is False and b.get("/api/key").json()["own"] is True


def test_two_people_at_the_same_time_never_use_each_others_key(env, monkeypatch, real_engine):
    monkeypatch.setenv("LEAN_TOKEN", TOKEN)
    from server.app import build_app
    app = build_app()
    png = png_bytes()

    async def go():
        t = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=t, base_url="http://127.0.0.1:8620", headers=BEARER) as a, \
                   httpx.AsyncClient(transport=t, base_url="http://127.0.0.1:8620", headers=BEARER) as b:
            assert (await a.put("/api/key", json={"key": KEY_A})).status_code == 200
            assert (await b.put("/api/key", json={"key": KEY_B})).status_code == 200
            real_engine.seen.clear()

            async def read(c, n):
                outs = []
                for _ in range(n):
                    r = await c.post("/api/assess", content=png)
                    assert r.status_code == 200
                    outs.append(r.text)
                return outs
            res = await asyncio.gather(read(a, 3), read(b, 3), read(a, 3), read(b, 3))
            # streamed readings too, with a header key of a third person, at the same moment
            h = httpx.AsyncClient(transport=t, base_url="http://127.0.0.1:8620", headers={**BEARER, "X-Gemini-Key": KEY_H})
            streams = await asyncio.gather(a.post("/api/assess?stream=1", content=png), b.post("/api/assess?stream=1", content=png), h.post("/api/assess?stream=1", content=png))
            await h.aclose()
            return res, streams
    res, streams = asyncio.run(go())
    seen = real_engine.seen
    assert len(seen) == 12 + 3
    ours = {KEY_A: 0, KEY_B: 0, KEY_H: 0}
    for me, inner, again in seen:
        assert me == inner == again, "the key changed inside one reading"
        ours[me] += 1
    assert ours == {KEY_A: 6 + 1, KEY_B: 6 + 1, KEY_H: 1}
    for text in sum(res, []) + [s.text for s in streams]:
        assert "AIzaSy" not in text


def test_redact_removes_a_persons_key_and_errors_never_carry_it(client, real_engine, monkeypatch, png):
    from server import ports
    from server.secrets import redact
    client.put("/api/key", json={"key": KEY_A})
    odd = "Z" * 30  # a key that does not look like a Google key
    monkeypatch.setattr("server.keys.all_saved", lambda: [odd, KEY_A])
    assert KEY_A not in redact(f"failed with {KEY_A} here") and odd not in redact(f"x {odd} y")
    assert "[key removed]" in redact("X-Gemini-Key: whatever-the-value-is")

    class Boom(Spy):
        def assess(self, *a, **k):
            from engine import paths
            raise RuntimeError(f"401 from the model for {paths.gemini_key()}")
    monkeypatch.setattr(ports, "engine", lambda: Boom())
    r = client.post("/api/assess", content=png)
    assert r.status_code == 502 and KEY_A not in r.text
    r = client.post("/api/assess?stream=1", content=png)
    assert KEY_A not in r.text and "error" in r.text


def test_mcp_reads_the_same_header_and_a_missing_key_names_it(make_client, monkeypatch, real_engine):
    c = make_client()
    h = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}
    b64 = base64.b64encode(png_bytes()).decode()

    def call(extra):
        body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "assess_screen", "arguments": {"image_base64": b64}}}
        r = c.post("/mcp", json=body, headers={**h, **extra})
        assert r.status_code == 200
        line = next(l for l in r.text.splitlines() if l.startswith("data:"))
        return json.loads(line[5:])["result"]
    res = call({})
    assert res["isError"] and "X-Gemini-Key" in res["content"][0]["text"]
    res = call({"X-Gemini-Key": KEY_H})
    assert not res.get("isError") and KEY_H not in json.dumps(res)
    assert real_engine.seen[-1] == (KEY_H, KEY_H, KEY_H)


ODD_KEY = "k9Zq.7Tr-M2xP_w4Lc8Vb3Nd6Hj1Fs5Yg0Ae.Ut-Ro_Ik2CmXy7Qa"  # made up: 53 characters, does not start with AIza, has dots and dashes


def test_a_key_of_another_form_is_accepted_and_cleaned_from_every_text(client, env, png, real_engine, monkeypatch, model_accepts):
    assert len(ODD_KEY) == 53 and not ODD_KEY.startswith("AIza")
    for bad in ("has a space in it but is long enough", "short.key", "x" * 201, "weird/key+chars=======================",):
        assert client.put("/api/key", json={"key": bad}).status_code == 400
    r = client.put("/api/key", json={"key": ODD_KEY})
    assert r.status_code == 200 and ODD_KEY not in r.text and r.json()["own"] is True
    assert model_accepts[-1] == ODD_KEY  # the model decided
    from server.secrets import redact
    assert ODD_KEY not in redact(f"401 for {ODD_KEY} and part {ODD_KEY[:30]}x")  # a saved key, by its exact value
    assert client.post("/api/assess", content=png).status_code == 200
    assert real_engine.seen[-1] == (ODD_KEY, ODD_KEY, ODD_KEY)
    # the key of the present call, whatever its form, even when nothing was saved
    client.delete("/api/key")
    from server import ports

    class Boom(Spy):
        def assess(self, *a, **k):
            from engine import paths
            raise RuntimeError(f"model said no to {paths.gemini_key()}")
    monkeypatch.setattr(ports, "engine", lambda: Boom())
    odd2 = "Q" * 10 + ".z-9_" + "m" * 20
    r = client.post("/api/assess", content=png, headers={"X-Gemini-Key": odd2})
    assert r.status_code == 502 and odd2 not in r.text
    ev = client.post("/api/assess?stream=1", content=png, headers={"X-Gemini-Key": odd2}).text
    assert odd2 not in ev and "error" in ev


def test_a_refused_key_never_appears_in_the_answer(client, monkeypatch):
    from server import keycheck

    def boom(key):
        raise OSError(f"cannot reach with {key}")
    monkeypatch.setattr(keycheck, "ask_model", boom)
    r = client.put("/api/key", json={"key": ODD_KEY})
    assert r.status_code == 502 and ODD_KEY not in r.text
