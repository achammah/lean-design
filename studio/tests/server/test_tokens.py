"""Tokens for MCP clients and the API: a signed-in person makes a token and every call with it acts on their account.
The sign-in service is the fake of test_accounts.py. Keys and tokens here are fakes."""
import hashlib
import json
from pathlib import Path

import pytest

from conftest import png_bytes
from test_accounts import fake, sign_up  # noqa: F401 (the fixture and the helper of the accounts tests)

STUDIO = Path(__file__).resolve().parents[2]
REPO = STUDIO.parent
OWN_KEY = "AIzaSyOWNkeyOWNkeyOWNkeyOWNkey0123456789"
STUDIO_KEY = "AIzaSyFAKEstudioKEYfakeSTUDIOkey0123456"
ENDED = "This token has ended. Sign in and create a new one."
UNKNOWN = "This token is not known."
CLOSED = "Sign in and create a token on the Connect page to use the tools."
HDR = {"Accept": "application/json, text/event-stream", "Content-Type": "application/json"}


@pytest.fixture
def public(monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    from server import public as pub
    pub.reset_limits()
    yield
    pub.reset_limits()


def signed(make_client, fake, email="ada@example.com"):  # noqa: F811
    c = make_client()
    c.headers.update({"x-forwarded-for": "10.0.0.7"})
    assert sign_up(c, email=email).status_code == 200
    return c


def make_token(c, name="Claude Code"):
    r = c.post("/api/account/tokens", json={"name": name})
    assert r.status_code == 200, r.text
    return r.json()["token"], r.json()


def bearer(make_client, token):
    c = make_client()
    c.headers.update({"Authorization": f"Bearer {token}", "x-forwarded-for": "10.0.0.7"})
    return c


def rpc(c, method, params=None, i=1):
    r = c.post("/mcp", json={"jsonrpc": "2.0", "id": i, "method": method, "params": params or {}}, headers=HDR)
    if r.status_code != 200:
        return r, None
    text = r.text
    if r.headers.get("content-type", "").startswith("text/event-stream"):
        text = [ln[6:] for ln in text.splitlines() if ln.startswith("data: ")][-1]
    return r, json.loads(text)


def call(c, name, args, i=2):
    r, j = rpc(c, "tools/call", {"name": name, "arguments": args}, i)
    assert r.status_code == 200, r.text
    return j["result"]


# ---- C1 create, list, remove
def test_c1_create_list_remove(fake, make_client):  # noqa: F811
    c = signed(make_client, fake)
    token, made = make_token(c)
    assert token.startswith("ld_") and "." in token and len(token) > 100 and set(made) >= {"token", "id", "name"}  # the token carries its sealed session, so it is long
    assert token[3:].split(".")[0] == made["id"]
    listed = c.get("/api/account/tokens")
    assert listed.status_code == 200
    assert token not in listed.text and "ld_" not in listed.text
    rows = listed.json()["tokens"]
    assert len(rows) == 1 and rows[0]["name"] == "Claude Code" and rows[0]["id"] == made["id"] and rows[0]["day"] and "last" in rows[0]
    assert "help" in listed.json() and "sign" in listed.json()["help"].lower() and "characters" in listed.json()["help"]
    assert c.delete(f"/api/account/tokens/{made['id']}").status_code == 200
    assert c.get("/api/account/tokens").json()["tokens"] == []
    assert c.delete(f"/api/account/tokens/{made['id']}").status_code == 404


def test_c1_a_visitor_cannot_make_one_and_a_name_is_needed(fake, make_client):  # noqa: F811
    v = make_client()
    r = v.post("/api/account/tokens", json={"name": "x"})
    assert r.status_code == 401 and r.json() == {"error": "Sign in to do this."}
    c = signed(make_client, fake)
    assert c.post("/api/account/tokens", json={"name": " "}).status_code == 400


# ---- C2 a call with the token carries the account
def test_c2_a_call_with_the_token_is_that_account(fake, make_client):  # noqa: F811
    c = signed(make_client, fake)
    token, _ = make_token(c)
    t = bearer(make_client, token)
    r = t.get("/api/account")
    assert r.json()["account"]["email"] == "ada@example.com"
    assert "set-cookie" not in r.headers
    assert c.get("/api/account/tokens").json()["tokens"][0]["last"]  # the use was counted


# ---- C3 unknown, removed
def test_c3_unknown_and_removed_tokens_are_401(fake, make_client):  # noqa: F811
    c = signed(make_client, fake)
    r = bearer(make_client, "ld_" + "x" * 32).get("/api/account")
    assert r.status_code == 401 and r.json() == {"error": UNKNOWN}
    token, made = make_token(c)
    assert bearer(make_client, token).get("/api/account").status_code == 200
    c.delete(f"/api/account/tokens/{made['id']}")
    r = bearer(make_client, token).get("/api/account")
    assert r.status_code == 401 and r.json() == {"error": UNKNOWN}


# ---- C4 the list is kept in the account, no tokens file: nothing stored holds the token or the session
def test_c4_nothing_stored_holds_a_token_or_a_session(fake, make_client, env):  # noqa: F811
    c = signed(make_client, fake)
    token, made = make_token(c)
    cookie = c.cookies.get("studio_account")
    assert cookie and len(cookie) > 10
    assert not list(Path(env).rglob("tokens.json"))
    stored = json.dumps(list(fake.rows.values())).encode()  # what the account database holds
    assert b'"token"' in stored and made["id"].encode() in stored
    sess = list(fake.sessions)[0]
    sealed = token.split(".", 1)[1]
    for needle in (token, cookie, sess, sealed):
        assert needle.encode() not in stored
    for p in Path(env).rglob("*"):  # nor any file of the data folder
        if p.is_file():
            raw = p.read_bytes()
            for needle in (token, cookie, sess, sealed):
                assert needle.encode() not in raw
    key = [p for p in Path(env).rglob("token.key")]  # no setting: a random key in a file, mode 600
    assert len(key) == 1 and (key[0].stat().st_mode & 0o777) == 0o600


# ---- C5 public mode: /mcp is for a call with a token only
def test_c5_public_mcp_needs_a_token(fake, make_client, public):  # noqa: F811
    v = make_client()
    r = v.post("/mcp", json={}, headers=HDR)
    assert r.status_code == 403 and CLOSED in r.json()["error"] and "read-only" in r.json()["error"]
    c = signed(make_client, fake)
    assert c.post("/mcp", json={}, headers=HDR).status_code == 403  # the page's own session is not a token
    token, _ = make_token(c)
    t = bearer(make_client, token)
    r, j = rpc(t, "tools/list")
    assert r.status_code == 200, r.text
    assert {x["name"] for x in j["result"]["tools"]} >= {"assess_screen", "save_rule", "add_type", "list_rules"}
    assert bearer(make_client, "ld_" + "y" * 32).post("/mcp", json={}, headers=HDR).status_code == 401


# ---- C6 a rule write through the tool lands in the account's copy
def tree_hash() -> str:
    h = hashlib.sha256()
    for base in (REPO / "rules", REPO / "lean" / "DesignRules", STUDIO / "engine" / "data"):
        for p in sorted(base.rglob("*")) if base.exists() else []:
            if p.is_file() and "__pycache__" not in p.parts:
                h.update(str(p).encode())
                h.update(p.read_bytes())
    return h.hexdigest()


def test_c6_a_rule_tool_writes_the_account_copy(fake, make_client, public):  # noqa: F811
    c = signed(make_client, fake)
    token, _ = make_token(c)
    t = bearer(make_client, token)
    rid = "TYPE-5"
    before = tree_hash()
    res = call(t, "save_rule", {"draft": {"id": rid, "weight": 1 if c.get(f"/api/rules/{rid}").json()["weight"] != 1 else 2}})
    assert not res.get("isError"), res
    assert res["structuredContent"]["result"]["saved"] is True
    assert [r for r in fake.rows if r[1] == "rule" and r[2] == rid], fake.rows
    assert c.get(f"/api/rules/{rid}").json().get("yours") is True
    assert tree_hash() == before
    # a layout tool writes the account's systems, never lean
    res = call(t, "add_type", {"system": "lean", "name": "Thing", "level": "atom", "line": "r(a, b)"})
    assert "error" in json.dumps(res).lower() or res.get("isError")
    assert tree_hash() == before


# ---- C7 the account's model key
class Spy:
    is_demo = False

    def __init__(self):
        self.seen = []

    def assess(self, image, emit=lambda e: None, *, system="lean", writer=None, **k):
        from engine import paths
        from server import fake as fk
        self.seen.append(paths.gemini_key())
        return fk.build_assessment(image.size)

    def draw(self, line, width=320):
        return "<svg></svg>"


def test_c7_the_account_key_is_used_by_a_reading_with_the_token(fake, make_client, public, monkeypatch, caplog):  # noqa: F811
    from server import ports, keycheck
    spy = Spy()
    monkeypatch.setattr(ports, "engine", lambda: spy)
    monkeypatch.setattr(ports, "status", lambda: {"engine": "real", "rules": "demo"})
    monkeypatch.setenv("GEMINI_API_KEY", STUDIO_KEY)
    monkeypatch.setenv("LEAN_KEYCHECK", "model")
    monkeypatch.setattr(keycheck, "ask_model", lambda key: True)
    caplog.set_level("DEBUG")
    c = signed(make_client, fake)
    token, _ = make_token(c)
    t = bearer(make_client, token)
    r = t.put("/api/key", json={"key": OWN_KEY})  # a call with the token saves it for the account
    assert r.status_code == 200 and r.json()["own"] is True and OWN_KEY not in r.text
    assert c.get("/api/key").json()["own"] is True  # the page of the same account sees it
    r = t.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")})
    assert r.status_code == 200 and spy.seen == [OWN_KEY] and OWN_KEY not in r.text
    import base64
    res = call(t, "assess_screen", {"image_base64": base64.b64encode(png_bytes()).decode()})
    assert not res.get("isError") and spy.seen == [OWN_KEY, OWN_KEY] and OWN_KEY not in json.dumps(res)
    assert OWN_KEY not in caplog.text
    assert t.delete("/api/key").json()["own"] is False
    res = call(t, "assess_screen", {"image_base64": base64.b64encode(png_bytes()).decode()})
    assert spy.seen[-1] == STUDIO_KEY  # no key of the account: the free readings on the studio's key
    from server import public as pub
    assert pub.used(__import__("server.keys", fromlist=["x"]).for_account(c.get("/api/account").json()["account"]["id"]), "none") == 1


# ---- C8 the session ended at the service
def test_c8_an_ended_session_ends_the_token(fake, make_client):  # noqa: F811
    from server import accounts
    c = signed(make_client, fake)
    token, _ = make_token(c)
    t = bearer(make_client, token)
    assert t.get("/api/account").status_code == 200
    fake.sessions.clear()
    accounts.reset()
    r = t.get("/api/account")
    assert r.status_code == 401 and r.json() == {"error": ENDED}


# ---- C10 a token outlives a restart: a new process, an empty data folder, the same token key
def restart(monkeypatch, tmp_path, name, secret="one-secret-of-the-studio"):
    from server import accounts, tokens
    monkeypatch.setenv("STUDIO_HOME", str(tmp_path / name))
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", secret)
    tokens.reset()
    accounts.reset()


def test_c10_a_token_works_on_a_new_process_with_an_empty_data_folder(fake, make_client, monkeypatch, tmp_path):  # noqa: F811
    restart(monkeypatch, tmp_path, "one")
    c = signed(make_client, fake)
    token, made = make_token(c)
    assert bearer(make_client, token).get("/api/account").status_code == 200
    restart(monkeypatch, tmp_path, "two")
    assert not list((tmp_path / "two").rglob("*token*"))
    r = bearer(make_client, token).get("/api/account")
    assert r.status_code == 200 and r.json()["account"]["email"] == "ada@example.com"
    # the person's page still lists it, with its use
    c2 = make_client()
    c2.cookies.set("studio_account", c.cookies.get("studio_account"))
    assert [t["id"] for t in c2.get("/api/account/tokens").json()["tokens"]] == [made["id"]]


def test_c10_a_removed_token_is_refused_on_the_new_process_too(fake, make_client, monkeypatch, tmp_path):  # noqa: F811
    restart(monkeypatch, tmp_path, "one")
    c = signed(make_client, fake)
    token, made = make_token(c)
    assert bearer(make_client, token).get("/api/account").status_code == 200
    assert c.delete(f"/api/account/tokens/{made['id']}").status_code == 200
    assert bearer(make_client, token).get("/api/account").status_code == 401  # at once, on this server
    restart(monkeypatch, tmp_path, "two")
    r = bearer(make_client, token).get("/api/account")
    assert r.status_code == 401 and r.json() == {"error": UNKNOWN}


def test_c10_a_token_sealed_under_another_key_or_changed_by_one_character_is_401(fake, make_client, monkeypatch, tmp_path):  # noqa: F811
    restart(monkeypatch, tmp_path, "one")
    c = signed(make_client, fake)
    token, _ = make_token(c)
    restart(monkeypatch, tmp_path, "two", secret="another-secret")
    r = bearer(make_client, token).get("/api/account")
    assert r.status_code == 401 and r.json() == {"error": UNKNOWN}
    restart(monkeypatch, tmp_path, "three")
    assert bearer(make_client, token).get("/api/account").status_code == 200
    for at in (4, 14, 40, len(token) - 3):  # in the id, in the seal, near the end
        bad = token[:at] + ("B" if token[at] != "B" else "C") + token[at + 1:]
        restart(monkeypatch, tmp_path, f"x{at}")
        r = bearer(make_client, bad).get("/api/account")
        assert r.status_code == 401 and r.json() == {"error": UNKNOWN}, at


def test_c10_the_key_comes_from_the_setting_first(fake, make_client, monkeypatch, tmp_path):  # noqa: F811
    monkeypatch.setenv("STUDIO_TOKEN_SECRET", "the-setting")
    restart(monkeypatch, tmp_path, "one", secret="the-operator-token")
    c = signed(make_client, fake)
    token, _ = make_token(c)
    restart(monkeypatch, tmp_path, "two", secret="a-different-operator-token")  # the setting wins: the operator token may change
    assert bearer(make_client, token).get("/api/account").status_code == 200
    assert not list((tmp_path / "two").rglob("token.key"))
