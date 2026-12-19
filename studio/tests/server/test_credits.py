"""Credits bought through Stripe at cost: with a stand-in Stripe (a small local server) and a fake sign-in."""
import json
import logging
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from conftest import png_bytes

SECRET = "sk_test_FAKEsecretFAKEsecret0123456789"


class AsUser:
    """Pure ASGI test middleware: the header x-test-user names the signed-in account; none means nobody is signed in."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            who = dict(scope["headers"]).get(b"x-test-user", b"").decode()
            if who:
                scope.setdefault("state", {})["account"] = {"id": who, "email": who + "@x.test", "name": who}
        await self.app(scope, receive, send)


class Stripe:
    """The stand-in: records each call, answers create with a url, and answers retrieve with what the test put in `sessions`."""

    def __init__(self):
        self.calls, self.sessions = [], {}
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, status, body):
                data = json.dumps(body).encode()
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_POST(self):
                form = urllib.parse.parse_qs(self.rfile.read(int(self.headers.get("content-length", 0))).decode())
                outer.calls.append({"method": "POST", "path": self.path, "auth": self.headers.get("authorization"), "form": {k: v[0] for k, v in form.items()}})
                self._send(200, {"id": "cs_test_new1", "url": "http://127.0.0.1:1/pay/cs_test_new1"})

            def do_GET(self):
                outer.calls.append({"method": "GET", "path": self.path, "auth": self.headers.get("authorization"), "form": {}})
                s = outer.sessions.get(self.path.rsplit("/", 1)[-1])
                self._send(200, s) if s else self._send(404, {"error": {"message": "No such session"}})

        self.server = HTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()


@pytest.fixture
def stripe(monkeypatch):
    s = Stripe()
    monkeypatch.setenv("STRIPE_API_BASE", s.url)
    monkeypatch.setenv("STRIPE_SECRET_KEY", SECRET)
    yield s
    s.stop()


@pytest.fixture(autouse=True)
def world(monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    monkeypatch.delenv("STRIPE_SECRET_KEY", raising=False)
    monkeypatch.delenv("STRIPE_KEY_FILE", raising=False)
    from server import accountdb, public
    accountdb._memory.clear()
    public.reset_limits()
    yield
    accountdb._memory.clear()
    public.reset_limits()


@pytest.fixture
def make(monkeypatch):
    from fastapi.testclient import TestClient
    from server.app import build_app
    made = []

    def go(user=None, ip="10.0.0.1"):
        app = build_app()
        app.add_middleware(AsUser)
        c = TestClient(app, base_url="http://127.0.0.1:8620")
        c.__enter__()
        made.append(c)
        c.headers.update({"x-forwarded-for": ip})
        if user:
            c.headers.update({"x-test-user": user})
        return c
    yield go
    for c in made:
        c.__exit__(None, None, None)


def read(c, **kw):
    return c.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")}, **kw)


def micro_events(user):
    from server import accountdb
    return {k[1]: v for k, v in accountdb._memory.get(user, {}).items() if k[0] == "credits"}


def balance(c):
    return c.get("/api/credits").json()["balance"]


def paid(pack=10, account="ann", total=None, status="paid"):
    cents = {5: 546, 10: 1061, 20: 2091}
    return {"id": "cs_test_ok1", "payment_status": status, "amount_total": total if total is not None else cents[pack],
            "currency": "usd", "client_reference_id": account, "metadata": {"account": account, "pack": str(pack)}}


def costly(monkeypatch, cost):
    """The fake engine answers cost 0; a reading here costs `cost` dollars, as a real record would say."""
    from server import service
    orig = service.assess

    async def assess(*a, **k):
        r = await orig(*a, **k)
        r["cost"] = cost
        return r
    monkeypatch.setattr(service, "assess", assess)


@pytest.fixture
def no_free(monkeypatch):
    from server import public
    monkeypatch.setattr(public, "FREE_READINGS", 0)
    monkeypatch.setattr(public, "PER_MINUTE", 100)


# ---------------------------------------------------------------- P1 the price
@pytest.mark.parametrize("pack,credits,fee,total", [(5, "5.00", "0.46", "5.46"), (10, "10.00", "0.61", "10.61"), (20, "20.00", "0.91", "20.91")])
def test_p1_each_pack_is_itemised_and_the_fee_formula_holds_to_the_cent(make, pack, credits, fee, total):
    r = make("ann").get("/api/credits")
    assert r.status_code == 200
    p = [x for x in r.json()["packs"] if x["pack"] == pack][0]
    assert (p["credits_usd"], p["fee_usd"], p["total_usd"]) == (credits, fee, total)
    from decimal import Decimal
    t = Decimal(total)
    assert t * Decimal("0.971") - Decimal("0.30") >= Decimal(pack)          # after the fee the studio receives at least the credits
    assert (t - Decimal("0.01")) * Decimal("0.971") - Decimal("0.30") < Decimal(pack)   # and one cent less would not be enough
    assert r.json()["no_fee"] == "The studio adds nothing: credits pay the model at its own price."


def test_p1_the_fee_settings_change_the_price(make, monkeypatch):
    monkeypatch.setenv("STRIPE_FEE_PERCENT", "0")
    monkeypatch.setenv("STRIPE_FEE_FIXED_USD", "0")
    assert [p["total_usd"] for p in make("ann").get("/api/credits").json()["packs"]] == ["5.00", "10.00", "20.00"]


# ---------------------------------------------------------------- P2 checkout
def test_p2_checkout_sends_the_right_amount_metadata_and_addresses_and_returns_the_url(make, stripe, caplog):
    caplog.set_level(logging.DEBUG)
    r = make("ann").post("/api/credits/checkout", json={"pack": 10})
    assert r.status_code == 200 and r.json() == {"url": "http://127.0.0.1:1/pay/cs_test_new1"}
    assert SECRET not in r.text and SECRET not in caplog.text
    (call,) = stripe.calls
    assert call["method"] == "POST" and call["path"] == "/v1/checkout/sessions" and call["auth"] == "Bearer " + SECRET
    f = call["form"]
    assert f["mode"] == "payment" and f["client_reference_id"] == "ann"
    assert f["metadata[account]"] == "ann" and f["metadata[pack]"] == "10"
    assert f["line_items[0][price_data][unit_amount]"] == "1061" and f["line_items[0][quantity]"] == "1"
    assert f["line_items[0][price_data][currency]"] == "usd"
    assert f["success_url"] == "http://127.0.0.1:8620/#/credits?paid={CHECKOUT_SESSION_ID}"
    assert f["cancel_url"] == "http://127.0.0.1:8620/#/credits"


def test_p2_a_public_name_gets_https_addresses(make, stripe, monkeypatch):
    monkeypatch.setenv("LEAN_ALLOWED_HOSTS", "studio.example.com")
    c = make("ann")
    c.post("/api/credits/checkout", json={"pack": 5}, headers={"host": "studio.example.com"})
    assert stripe.calls[0]["form"]["success_url"].startswith("https://studio.example.com/#/credits?paid=")


def test_p2_the_key_is_read_from_the_key_file_at_call_time(make, stripe, monkeypatch, tmp_path):
    monkeypatch.delenv("STRIPE_SECRET_KEY")
    f = tmp_path / "k.key"
    monkeypatch.setenv("STRIPE_KEY_FILE", str(f))
    c = make("ann")
    assert c.post("/api/credits/checkout", json={"pack": 5}).status_code == 503  # no file yet
    f.write_text(SECRET + "\n")
    assert c.post("/api/credits/checkout", json={"pack": 5}).status_code == 200  # the file appeared: no restart
    assert stripe.calls[0]["auth"] == "Bearer " + SECRET


def test_p2_a_pack_that_does_not_exist_and_a_stripe_failure_answer_one_sentence(make, stripe, caplog):
    c = make("ann")
    assert c.post("/api/credits/checkout", json={"pack": 7}).json() == {"error": "Choose a pack of 5, 10 or 20 dollars."}
    stripe.server.shutdown()
    stripe.server.server_close()
    r = c.post("/api/credits/checkout", json={"pack": 5})
    assert r.status_code == 502 and r.json() == {"error": "The payment page could not be opened. Try again."}
    assert SECRET not in r.text and SECRET not in caplog.text


# ---------------------------------------------------------------- P3 confirm
def test_p3_confirm_of_a_paid_session_adds_the_credits_once(make, stripe):
    stripe.sessions["cs_test_ok1"] = paid(10)
    c = make("ann")
    r = c.post("/api/credits/confirm", json={"session": "cs_test_ok1"})
    assert r.status_code == 200 and r.json()["balance"] == 10_000_000 and r.json()["added"] is True
    r2 = c.post("/api/credits/confirm", json={"session": "cs_test_ok1"})
    assert r2.status_code == 200 and r2.json()["balance"] == 10_000_000 and r2.json()["added"] is False
    assert list(micro_events("ann")) == ["buy-cs_test_ok1"]
    assert micro_events("ann")["buy-cs_test_ok1"]["micro"] == 10_000_000
    assert stripe.calls[0]["method"] == "GET" and stripe.calls[0]["path"] == "/v1/checkout/sessions/cs_test_ok1"


def test_accountdb_create_saves_once_and_answers_whether_it_did(make):
    from server import accountdb
    from starlette.requests import Request
    rq = Request({"type": "http", "method": "GET", "path": "/", "headers": [], "state": {"account": {"id": "bob", "email": "", "name": ""}}})
    assert accountdb.create(rq, "credits", "k", {"micro": 1}) is True
    assert accountdb.create(rq, "credits", "k", {"micro": 2}) is False
    assert accountdb.get(rq, "credits", "k") == {"micro": 1}


def test_accountdb_create_over_the_data_api_ignores_a_duplicate(monkeypatch):
    from server import accountdb, accounts
    from starlette.requests import Request
    monkeypatch.setenv("NEON_DATA_API_URL", "http://data.test")
    seen = []

    def http(method, url, body=None, headers=None, timeout=15.0):
        seen.append((method, url, headers))
        return 201, {}, json.dumps([{"value": body["value"]}] if len(seen) == 1 else [])
    monkeypatch.setattr(accounts, "http", http)
    rq = Request({"type": "http", "method": "GET", "path": "/", "headers": [], "state": {"account": {"id": "bob"}, "account_token": "t"}})
    assert accountdb.create(rq, "credits", "k", {"micro": 1}) is True
    assert accountdb.create(rq, "credits", "k", {"micro": 1}) is False
    assert "ignore-duplicates" in seen[0][2]["Prefer"] and "on_conflict=user_id,kind,key" in seen[0][1]


# ---------------------------------------------------------------- P4 confirm that must add nothing
@pytest.mark.parametrize("session,who", [
    (paid(10, status="unpaid"), "ann"),
    (paid(10, account="bob"), "ann"),
    (paid(10, total=1000), "ann"),
    ({**paid(10), "metadata": {"account": "ann", "pack": "3"}}, "ann"),
    ({**paid(10), "currency": "eur"}, "ann"),
])
def test_p4_an_unpaid_foreign_or_wrong_amount_session_adds_nothing(make, stripe, session, who):
    stripe.sessions["cs_test_ok1"] = session
    c = make(who)
    r = c.post("/api/credits/confirm", json={"session": "cs_test_ok1"})
    assert r.status_code in (400, 402) and list(r.json()) == ["error"] and r.json()["error"].endswith("Nothing was added.")
    assert micro_events(who) == {} and balance(c) == 0


def test_p4_an_unknown_session_and_a_bad_id_add_nothing(make, stripe):
    c = make("ann")
    assert c.post("/api/credits/confirm", json={"session": "cs_test_none"}).status_code == 400
    assert c.post("/api/credits/confirm", json={"session": "../../x"}).status_code == 400
    assert c.post("/api/credits/confirm", json={}).status_code == 400
    assert micro_events("ann") == {}


# ---------------------------------------------------------------- P5 a reading paid by credits
def add_credits(user, micro):
    from server import accountdb
    accountdb._memory.setdefault(user, {})[("credits", "buy-cs_x")] = {"micro": micro, "day": "2026-12-18", "what": "t", "at": "2026-12-18T09:00:00+00:00"}


def test_p5_the_eleventh_reading_writes_one_use_event_equal_to_the_records_cost(make, monkeypatch, no_free):
    costly(monkeypatch, 0.0123)
    c = make("ann")
    add_credits("ann", 1_000_000)
    r = read(c)
    assert r.status_code == 200
    aid = r.json()["id"]
    uses = {k: v for k, v in micro_events("ann").items() if k.startswith("use-")}
    assert list(uses) == ["use-" + aid] and uses["use-" + aid]["micro"] == -12300
    assert balance(c) == 1_000_000 - 12_300


def test_p5_a_streamed_reading_is_charged_from_its_done_line(make, monkeypatch, no_free):
    costly(monkeypatch, 0.02)
    c = make("ann")
    add_credits("ann", 1_000_000)
    r = c.post("/api/assess?stream=1", files={"file": ("s.png", png_bytes(), "image/png")})
    assert r.status_code == 200
    done = json.loads(r.text.strip().splitlines()[-1])["done"]
    assert done["cost"] == 0.02 and micro_events("ann")["use-" + done["id"]]["micro"] == -20000


def test_p5_the_free_readings_come_first_and_charge_nothing(make, monkeypatch):
    from server import public
    monkeypatch.setattr(public, "PER_MINUTE", 100)
    costly(monkeypatch, 0.0123)
    c = make("ann")
    add_credits("ann", 1_000_000)
    for _ in range(10):
        assert read(c).status_code == 200
    assert not [k for k in micro_events("ann") if k.startswith("use-")]
    assert balance(c) == 1_000_000
    assert read(c).status_code == 200  # the 11th is paid by credits
    assert len([k for k in micro_events("ann") if k.startswith("use-")]) == 1


# ---------------------------------------------------------------- P6 not enough
def test_p6_under_005_dollars_and_no_key_is_402_with_the_sentence(make, no_free):
    c = make("ann")
    add_credits("ann", 49_999)
    r = read(c)
    assert r.status_code == 402 and r.json()["error"] == "Add credits or your own model key to read more screens."
    assert micro_events("ann") == {"buy-cs_x": micro_events("ann")["buy-cs_x"]}


def test_p6_with_no_credits_at_all_it_is_the_same(make, no_free):
    assert read(make("ann")).status_code == 402


def test_p6_exactly_005_dollars_is_enough(make, no_free):
    add_credits("ann", 50_000)
    assert read(make("ann")).status_code == 200


def test_p6_a_visitor_keeps_the_old_sentence(make, no_free):
    r = read(make())
    assert r.status_code == 402 and r.json()["error"] == "You have used your 10 free readings. Add your own Gemini key to go on."


# ---------------------------------------------------------------- P7 the person's own key
def test_p7_with_their_own_key_nothing_is_charged_and_no_free_reading_is_used(make, monkeypatch, no_free):
    from server import public
    costly(monkeypatch, 0.5)
    c = make("ann")
    add_credits("ann", 1_000_000)
    r = read(c, headers={"x-gemini-key": "AIzaSyOWNkeyOWNkeyOWNkeyOWNkey0123456789"})
    assert r.status_code == 200
    assert not [k for k in micro_events("ann") if k.startswith("use-")] and balance(c) == 1_000_000
    free = public._free_load()
    assert free["people"] == {} or all(v == 0 for v in free["people"].values())


# ---------------------------------------------------------------- P8 a failed reading
def test_p8_a_reading_that_fails_charges_nothing(make, monkeypatch, no_free):
    from server import service
    from server.errors import StudioError
    add_credits("ann", 1_000_000)

    async def boom(*a, **k):
        raise StudioError("The engine stopped.", 502)
    monkeypatch.setattr(service, "assess", boom)
    c = make("ann")
    r = read(c)
    assert r.status_code == 502
    assert not [k for k in micro_events("ann") if k.startswith("use-")] and balance(c) == 1_000_000


def test_p8_a_stream_that_ends_in_an_error_charges_nothing(make, monkeypatch, no_free):
    from server import service
    from server.errors import StudioError
    add_credits("ann", 1_000_000)

    async def boom(*a, **k):
        raise StudioError("The engine stopped.", 502)
    monkeypatch.setattr(service, "assess", boom)
    c = make("ann")
    r = c.post("/api/assess?stream=1", files={"file": ("s.png", png_bytes(), "image/png")})
    assert "error" in r.text.strip().splitlines()[-1]
    assert not [k for k in micro_events("ann") if k.startswith("use-")]


# ---------------------------------------------------------------- P9 no Stripe key, and a visitor
def test_p9_with_no_stripe_key_payments_are_off_and_nothing_else_breaks(make, tmp_path):
    c = make("ann")
    j = c.get("/api/credits").json()
    assert j["payments"] is False and j["notice"] == "Payments are not set up on this studio yet." and len(j["packs"]) == 3
    r = c.post("/api/credits/checkout", json={"pack": 5})
    assert r.status_code == 503 and r.json() == {"error": "Payments are not set up on this studio yet."}
    assert c.get("/api/health").status_code == 200 and read(c).status_code == 200


def test_p9_a_visitor_is_told_to_sign_in(make):
    c = make()
    for method, path, body in [("GET", "/api/credits", None), ("POST", "/api/credits/checkout", {"pack": 5}), ("POST", "/api/credits/confirm", {"session": "cs_x1234"})]:
        r = c.request(method, path, json=body)
        assert r.status_code == 401 and r.json() == {"error": "Sign in to do this."}, (method, path, r.status_code, r.text)


def test_the_events_list_holds_the_last_20_newest_first(make):
    from server import accountdb
    mem = accountdb._memory.setdefault("ann", {})
    for i in range(25):
        mem[("credits", f"use-r{i}")] = {"micro": -1, "day": "d", "what": "w", "at": f"2026-12-18T10:00:{i:02d}+00:00"}
    ev = make("ann").get("/api/credits").json()["events"]
    assert len(ev) == 20 and ev[0]["key"] == "use-r24" and ev[-1]["key"] == "use-r5"
