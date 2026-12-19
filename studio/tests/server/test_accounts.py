"""Accounts and the account database, against a fake sign-in service and a fake Data API (one local server, one test Ed25519 key)."""
import base64
import json
import logging
import secrets
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import jwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

SVC_COOKIE = "__Secure-neon-auth.session_token"


def _b64(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


class Fake:
    def __init__(self):
        self.key = Ed25519PrivateKey.generate()
        self.other = Ed25519PrivateKey.generate()
        self.kid = "test-kid"
        raw = self.key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        self.jwks = {"keys": [{"alg": "EdDSA", "crv": "Ed25519", "kty": "OKP", "x": _b64(raw), "kid": self.kid}]}
        self.users, self.sessions, self.rows = {}, {}, {}
        self.mode = "good"  # good | wrongkey | expired | audience
        self.session_calls = 0
        self.fail_data = False
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        self.origin = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    base = property(lambda s: s.origin + "/auth")
    data = property(lambda s: s.origin + "/rest/v1")

    def token(self, user):
        now = int(time.time())
        claims = {"sub": user["id"], "id": user["id"], "email": user["email"], "name": user["name"], "iat": now,
                  "exp": now + 900, "iss": self.origin, "aud": self.origin}
        key = self.key
        if self.mode == "wrongkey":
            key = self.other
        if self.mode == "expired":
            claims["exp"] = now - 60
        if self.mode == "audience":
            claims["aud"] = "https://elsewhere.example"
        return jwt.encode(claims, key, algorithm="EdDSA", headers={"kid": self.kid})

    def user_of_bearer(self, h):
        try:
            t = h.headers.get("Authorization", "")[7:]
            return jwt.decode(t, self.key.public_key(), algorithms=["EdDSA"], audience=self.origin, issuer=self.origin)["sub"]
        except Exception:
            return None

    def _handler(self):
        fake = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def send(self, status, body, headers=()):
                data = json.dumps(body).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                for k, v in headers:
                    self.send_header(k, v)
                self.end_headers()
                self.wfile.write(data)

            def body(self):
                n = int(self.headers.get("Content-Length") or 0)
                return json.loads(self.rfile.read(n) or b"{}")

            def cookie(self):
                for part in self.headers.get("Cookie", "").split(";"):
                    n, _, v = part.strip().partition("=")
                    if n == SVC_COOKIE:
                        return v
                return ""

            def do_GET(self):
                u = urllib.parse.urlsplit(self.path)
                if u.path == "/auth/.well-known/jwks.json":
                    return self.send(200, fake.jwks)
                if u.path == "/auth/get-session":
                    fake.session_calls += 1
                    user = fake.sessions.get(self.cookie())
                    if not user:
                        return self.send(200, None)
                    return self.send(200, {"user": user}, [("set-auth-jwt", fake.token(user))])
                if u.path == "/rest/v1/studio_state":
                    return self.data("GET", u)
                self.send(404, {})

            def do_DELETE(self):
                self.data("DELETE", urllib.parse.urlsplit(self.path))

            def do_POST(self):
                u = urllib.parse.urlsplit(self.path)
                if u.path in ("/auth/sign-up/email", "/auth/sign-in/email"):
                    b = self.body()
                    if u.path.endswith("sign-up/email"):
                        if len(b["password"]) < 8:
                            return self.send(400, {"message": "Password too short", "code": "PASSWORD_TOO_SHORT"})
                        if b["email"] in fake.users:
                            return self.send(422, {"message": "User already exists.", "code": "USER_ALREADY_EXISTS_USE_ANOTHER_EMAIL"})
                        fake.users[b["email"]] = {"id": secrets.token_hex(8), "email": b["email"], "name": b["name"], "password": b["password"]}
                    user = fake.users.get(b["email"])
                    if not user or user["password"] != b["password"]:
                        return self.send(401, {"message": "Invalid email or password", "code": "INVALID_EMAIL_OR_PASSWORD"})
                    sid = secrets.token_urlsafe(24)
                    fake.sessions[sid] = {k: user[k] for k in ("id", "email", "name")}
                    return self.send(200, {"token": sid, "user": fake.sessions[sid]},
                                     [("Set-Cookie", f"{SVC_COOKIE}={sid}; Max-Age=604800; Path=/; HttpOnly; Secure; SameSite=None")])
                if u.path == "/auth/sign-out":
                    fake.sessions.pop(self.cookie(), None)
                    return self.send(200, {"success": True})
                if u.path == "/rest/v1/studio_state":
                    return self.data("POST", u)
                self.send(404, {})

            def data(self, method, u):
                uid = fake.user_of_bearer(self)
                if fake.fail_data:
                    return self.send(500, {"message": "db exploded: secret detail"})
                if not uid:
                    return self.send(401, {"code": "PGRST302", "message": "missing authentication credentials"})
                q = urllib.parse.parse_qs(u.query)
                eq = lambda n: q[n][0][3:] if n in q else None  # noqa: E731
                if method == "POST":
                    b = self.body()
                    fake.rows[(uid, b["kind"], b["key"])] = {"user_id": uid, **b}
                    return self.send(201, [fake.rows[(uid, b["kind"], b["key"])]])
                mine = [r for (u_, k, _), r in fake.rows.items() if u_ == uid and (eq("kind") in (None, k))]
                if eq("key") is not None:
                    mine = [r for r in mine if r["key"] == eq("key")]
                if method == "DELETE":
                    for r in mine:
                        fake.rows.pop((uid, r["kind"], r["key"]))
                    return self.send(200, mine)
                mine.sort(key=lambda r: r["updated_at"], reverse=True)
                return self.send(200, mine)

        return H

    def close(self):
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture
def fake(monkeypatch):
    from server import accounts, accountdb
    f = Fake()
    monkeypatch.setenv("NEON_AUTH_BASE_URL", f.base)
    monkeypatch.setenv("NEON_DATA_API_URL", f.data)
    accounts.reset()
    accountdb._memory.clear()
    yield f
    f.close()
    accounts.reset()


@pytest.fixture
def off(monkeypatch):
    monkeypatch.delenv("NEON_AUTH_BASE_URL", raising=False)
    monkeypatch.delenv("NEON_DATA_API_URL", raising=False)


def sign_up(c, email="ada@example.com", name="Ada", password="longenough1"):
    return c.post("/api/account/sign-up", json={"name": name, "email": email, "password": password})


# ---- A1: both names unset, the tool behaves as before
def test_a1_unset_names(off, client):
    r = client.get("/api/account")
    assert r.status_code == 200 and r.json() == {"account": None}
    for route, body in (("sign-up", {"name": "A", "email": "a@b.co", "password": "x" * 9}), ("sign-in", {"email": "a@b.co", "password": "x" * 9}), ("sign-out", {})):
        r = client.post(f"/api/account/{route}", json=body)
        if route == "sign-out":
            assert r.status_code == 200 and r.json() == {"account": None}
        else:
            assert r.status_code == 503 and r.json() == {"error": "Accounts are not set up on this studio."}


def test_a1_memory_store_still_stands_in(off):
    from server import accountdb, accounts

    class R:
        class state:
            account = {"id": "u1", "email": "a@b.co", "name": "A"}
    accountdb._memory.clear()
    assert accountdb.put(R, "k", "x", {"n": 1}) == {"n": 1}
    assert accountdb.get(R, "k", "x") == {"n": 1}
    assert [r["key"] for r in accountdb.list(R, "k")] == ["x"]
    assert accountdb.delete(R, "k", "x") is True and accountdb.get(R, "k", "x") is None

    class Nobody:
        class state:
            pass
    with pytest.raises(accounts.SignInNeeded):
        accountdb.get(Nobody, "k", "x")


# ---- A2: the four routes
def test_a2_sign_up_then_who(fake, client):
    r = sign_up(client)
    assert r.status_code == 200 and r.json()["account"]["email"] == "ada@example.com" and r.json()["account"]["name"] == "Ada"
    sc = r.headers["set-cookie"]
    assert "studio_account=" in sc and "HttpOnly" in sc and "SameSite=lax" in sc and "Secure" not in sc
    who = client.get("/api/account")
    assert who.json()["account"] == r.json()["account"] and set(who.json()["account"]) == {"id", "email", "name"}
    tokens = [t for t in (fake.token(u) for u in fake.sessions.values())]
    seen = r.text + sc + who.text + "".join(who.headers.values())
    assert not any(t[:40] in seen for t in tokens)
    assert "set-auth-jwt" not in {k.lower() for k in who.headers} and "eyJ" not in seen


def test_a2_secure_on_https(fake, make_client):
    c = make_client()
    r = c.post("/api/account/sign-up", json={"name": "A", "email": "s@example.com", "password": "longenough1"}, headers={"x-forwarded-proto": "https"})
    assert "Secure" in r.headers["set-cookie"]


def test_a2_sign_in_after_sign_up(fake, make_client):
    c1 = make_client()
    sign_up(c1)
    c2 = make_client()
    r = c2.post("/api/account/sign-in", json={"email": "ada@example.com", "password": "longenough1"})
    assert r.status_code == 200 and c2.get("/api/account").json()["account"]["name"] == "Ada"


def test_a2_plain_sentences(fake, client):
    sign_up(client)
    r = client.post("/api/account/sign-in", json={"email": "ada@example.com", "password": "wrongwrong1"})
    assert r.status_code == 400 and r.json() == {"error": "That email or password is not right."}
    r = sign_up(client)
    assert r.status_code == 409 and r.json() == {"error": "An account with this email exists already. Sign in instead."}
    r = sign_up(client, email="new@example.com", password="abc")
    assert r.status_code == 400 and r.json() == {"error": "The password is too short. Use a longer one."}
    assert client.post("/api/account/sign-in", json={"email": "", "password": "x"}).json() == {"error": "Enter your email."}
    assert client.post("/api/account/sign-in", json={"email": "a@b.co"}).json() == {"error": "Enter your password."}
    assert client.post("/api/account/sign-up", json={"email": "a@b.co", "password": "x"}).json() == {"error": "Enter your name."}


def test_a2_service_down(monkeypatch, client):
    monkeypatch.setenv("NEON_AUTH_BASE_URL", "http://127.0.0.1:9/auth")
    r = client.post("/api/account/sign-in", json={"email": "a@b.co", "password": "longenough1"})
    assert r.status_code == 503 and r.json() == {"error": "The sign-in service did not answer. Try again."}
    assert client.get("/api/account").json() == {"account": None, "enabled": True}


def test_signed_out_and_unknown_cookie(fake, client):
    assert client.get("/api/account").json() == {"account": None, "enabled": True}
    client.cookies.set("studio_account", "not-a-session")
    assert client.get("/api/account").json() == {"account": None, "enabled": True}


def test_token_cached_for_a_session(fake, client):
    sign_up(client)
    for _ in range(3):
        client.get("/api/account")
    assert fake.session_calls == 1


def test_cache_ends_after_ten_minutes(fake, client, monkeypatch):
    from server import accounts
    sign_up(client)
    client.get("/api/account")
    real = time.time
    monkeypatch.setattr(accounts.time, "time", lambda: real() + accounts.CACHE_SECONDS + 1)
    client.get("/api/account")
    assert fake.session_calls == 2


# ---- A3: tokens that must be refused
@pytest.mark.parametrize("mode", ["wrongkey", "expired", "audience"])
def test_a3_bad_tokens_refused(fake, client, mode):
    sign_up(client)
    fake.mode = mode
    from server import accounts
    accounts.reset()
    assert client.get("/api/account").json() == {"account": None, "enabled": True}


def test_a3_good_token_accepted(fake, client):
    sign_up(client)
    assert client.get("/api/account").json()["account"]["email"] == "ada@example.com"


# ---- A4: sign-out
def test_a4_sign_out(fake, client):
    from server import accounts
    r = sign_up(client)
    client.get("/api/account")
    assert accounts._cache
    out = client.post("/api/account/sign-out")
    assert out.status_code == 200 and out.json() == {"account": None}
    assert "studio_account=" in out.headers["set-cookie"] and ("Max-Age=0" in out.headers["set-cookie"] or "expires" in out.headers["set-cookie"].lower())
    assert not accounts._cache and not fake.sessions
    assert client.get("/api/account").json() == {"account": None, "enabled": True}


# ---- A5: the database through the Data API
def _req(account, token):
    class R:
        class state:
            pass
    R.state.account, R.state.account_token = account, token
    return R


def test_a5_database(fake, make_client):
    from server import accountdb
    ca, cb = make_client(), make_client()
    sign_up(ca, "a@example.com", "A")
    sign_up(cb, "b@example.com", "B")
    from server import accounts
    ids = {}
    for name, c in (("a", ca), ("b", cb)):
        ck = c.cookies.get("studio_account")
        acc, tok = accounts.resolve(ck)
        ids[name] = _req(acc, tok)
    A, B = ids["a"], ids["b"]
    assert accountdb.get(A, "probe", "x") is None
    assert accountdb.put(A, "probe", "x", {"n": 1}) == {"n": 1}
    assert accountdb.put(A, "probe", "x", {"n": 2}) == {"n": 2}
    accountdb.put(A, "probe", "y", {"n": 3})
    assert accountdb.get(A, "probe", "x") == {"n": 2}
    assert {r["key"] for r in accountdb.list(A, "probe")} == {"x", "y"}
    assert accountdb.list(A, "other") == []
    assert accountdb.get(B, "probe", "x") is None and accountdb.list(B, "probe") == []
    assert accountdb.delete(B, "probe", "x") is False and accountdb.get(A, "probe", "x") == {"n": 2}
    assert accountdb.delete(A, "probe", "x") is True and accountdb.delete(A, "probe", "x") is False
    assert [r["key"] for r in accountdb.list(A, "probe")] == ["y"]
    assert accountdb.put(A, "layout", "sys/one thing, (odd)", {"n": 4}) and accountdb.get(A, "layout", "sys/one thing, (odd)") == {"n": 4}


def test_a5_needs_sign_in(fake):
    from server import accountdb, accounts

    class Nobody:
        class state:
            pass
    for call in (lambda: accountdb.get(Nobody, "k", "x"), lambda: accountdb.put(Nobody, "k", "x", {}), lambda: accountdb.list(Nobody, "k"), lambda: accountdb.delete(Nobody, "k", "x")):
        with pytest.raises(accounts.SignInNeeded):
            call()


def test_a5_database_error_sentence_and_log(fake, make_client, caplog):
    from server import accountdb, accounts
    c = make_client()
    sign_up(c)
    acc, tok = accounts.resolve(c.cookies.get("studio_account"))
    fake.fail_data = True
    with caplog.at_level(logging.ERROR, logger="studio.accountdb"):
        with pytest.raises(accountdb.SaveFailed) as e:
            accountdb.put(_req(acc, tok), "probe", "x", {})
    assert e.value.sentence == "Your changes could not be saved. Try again." and e.value.status == 502
    assert "db exploded" in caplog.text and tok not in caplog.text


def mini(make_routes):
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from server import accounts
    app = FastAPI()
    accounts.mount(app)
    make_routes(app)
    app.add_middleware(accounts.AccountMiddleware)
    return TestClient(app, base_url="http://127.0.0.1:8620")


def test_a5_error_answers_through_the_app(fake):
    from fastapi import Request
    from server import accountdb

    def routes(app):
        @app.get("/api/_probe_db")
        def probe(request: Request):
            return accountdb.list(request, "probe")
    with mini(routes) as c:
        sign_up(c)
        fake.fail_data = True
        r = c.get("/api/_probe_db")
        assert r.status_code == 502 and r.json() == {"error": "Your changes could not be saved. Try again."}
        fake.fail_data = False
        assert c.get("/api/_probe_db").json() == []


def test_need_answers_401(fake):
    from fastapi import Request
    from server import accounts

    def routes(app):
        @app.get("/api/_probe_need")
        def probe(request: Request):
            return accounts.need(request)
    with mini(routes) as c:
        r = c.get("/api/_probe_need")
        assert r.status_code == 401 and r.json() == {"error": "Sign in to do this."}
        sign_up(c)
        assert c.get("/api/_probe_need").json()["email"] == "ada@example.com"


# ---- order with the public mode: the sign-in layer runs outside it
def test_public_mode_signed_in_person_writes_visitor_does_not(fake, make_client, monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    visitor, person = make_client(), make_client()
    monkeypatch.delenv("STUDIO_PUBLIC")
    assert sign_up(person).status_code == 200  # signed up before the switch, see the next test
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    r = visitor.post("/api/systems", json={"name": "Mine"})
    assert r.status_code in (401, 403), r.text
    r = person.post("/api/systems", json={"name": "Mine"})
    assert r.status_code not in (401, 403), r.text
    r = visitor.post("/api/systems", json={"name": "Mine"})
    assert r.status_code in (401, 403), r.text


def test_public_mode_visitor_can_sign_up(fake, client, monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    assert sign_up(client).status_code == 200


def test_public_mode_a_visitor_reaches_sign_in_and_sign_out_and_no_other_account_write(fake, client, monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    for path in ("/api/account/sign-in", "/api/account/sign-out"):
        r = client.post(path, json={"email": "nobody@example.com", "password": "not-the-password"})
        assert not (r.status_code == 403 and r.json() == {"error": "This studio is read-only for visitors."}), path
    r = client.post("/api/account/anything-else", json={})
    assert r.status_code == 403 and r.json() == {"error": "This studio is read-only for visitors."}


# ---- behind a hosting edge the request reaches the studio as http although the person uses https
class _Req:
    def __init__(self, host, scheme="http", proto=""):
        from types import SimpleNamespace
        self.url = SimpleNamespace(scheme=scheme, netloc=host)
        self.headers = {"host": host, **({"x-forwarded-proto": proto} if proto else {})}


def test_the_origin_sent_to_the_service_is_https_for_a_public_name():
    from server import accounts
    r = _Req("design.example.test", "http", "http")
    assert accounts._origin(r) == "https://design.example.test"
    assert accounts._secure(r) is True


def test_the_origin_stays_http_on_this_machine_and_on_a_private_address():
    from server import accounts
    for host in ("127.0.0.1:8620", "localhost:8620", "[::1]:8620", "192.168.1.20:8620"):
        r = _Req(host, "http")
        assert accounts._origin(r) == "http://" + host, host
        assert accounts._secure(r) is False, host
    assert accounts._origin(_Req("127.0.0.1:8620", "https")) == "https://127.0.0.1:8620"
