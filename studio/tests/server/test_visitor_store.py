"""A visitor's work (no account) and the count of free readings survive an update (V1 to V8), and the store never stops the server (V9 to V14).

An update is simulated as the other personstore tests do it: the data folders are deleted and the stores in memory are reset.
Two backends carry the same tests: "memory" (the stand-in of accountdb, turned on by STUDIO_TEST_VISITOR_MEMORY, which only tests set)
and "http" (the calls of accountdb go to a small emulation of the table public.visitor_state, opened only by a token of the service
account, which the fake sign-in service of test_accounts issues; the sign-in service and its table studio_state are that fake).
"""
import hashlib
import json
import logging
import shutil
import threading
import time
from types import SimpleNamespace
from urllib.parse import parse_qs, urlparse

import jwt
import pytest

from conftest import png_bytes
from server import accountdb, accounts, config, personstore, public
from test_accounts import fake, sign_up  # noqa: F401
from test_taste_server import make_source
from server import taste_seed

PAIRS = [("s0-d00", "s0-d01"), ("s0-d02", "s0-d03"), ("s0-d04", "s0-d05"), ("s0-d06", "s0-d07")]
SVC_EMAIL, SVC_PASSWORD = "service-account@example.com", "service-password-for-tests-0451"


class Table:
    """public.visitor_state as the Data API shows it: rows keyed (person, kind, key); every call is recorded.
    Only a valid token of the service account opens it (the policy of the database), anything else answers 401."""

    def __init__(self):
        self.rows, self.calls, self.down = {}, [], False
        self.hang = 0.0            # seconds every call of the table waits before it answers
        self.hang_get = 0.0        # seconds a read of the table waits (writes are fast)
        self.hang_signin = 0.0     # seconds the sign-in of the service account waits
        self.reject_next = False   # answer 401 once to a valid token
        self.signins = 0
        self.lock_check, self.lock_held, self.lock_calls = False, [], 0   # the locks that were held through a call of the table
        self.tokens, self.svc_id, self.fake = [], None, None

    def authorised(self, headers):
        t = (headers or {}).get("Authorization", "")[7:]
        self.tokens.append(t)
        try:
            claims = jwt.decode(t, self.fake.key.public_key(), algorithms=["EdDSA"], audience=self.fake.origin, issuer=self.fake.origin)
        except Exception:
            return False
        return claims["sub"] == self.svc_id

    def http(self, method, url, body=None, headers=None, timeout=15.0):
        u = urlparse(url)
        q = {k: v[0] for k, v in parse_qs(u.query, keep_blank_values=True).items()}
        self.calls.append((method, q["person"][3:] if q.get("person", "").startswith("eq.") else None, dict(headers or {})))
        if self.lock_check:
            self.lock_calls += 1
            self.lock_held += sample_locks()
        if self.hang:
            time.sleep(self.hang)
        if self.hang_get and method == "GET":
            time.sleep(self.hang_get)
        if self.down:
            return 503, {}, "down"
        if self.reject_next and self.authorised(headers):
            self.reject_next = False
            return 401, {}, "expired"
        if not self.authorised(headers):
            return 401, {}, "no"
        eq = lambda k: q[k][3:] if k in q and q[k].startswith("eq.") else None  # noqa: E731
        person = eq("person")
        if not person:
            return 400, {}, "a call with no person"
        if method == "GET":
            rows = [{"key": k, "value": v, "updated_at": ""} for (p, kd, k), v in self.rows.items()
                    if p == person and (eq("kind") is None or kd == eq("kind")) and (eq("key") is None or k == eq("key"))]
            return 200, {}, json.dumps(rows[:1] if q.get("limit") == "1" else rows)
        if method == "POST":
            self.rows[(body["person"], body["kind"], body["key"])] = body["value"]
            return 201, {}, json.dumps([body])
        if method == "DELETE":
            gone = [k for k in self.rows if k[0] == person and k[1] == eq("kind") and k[2] == eq("key")]
            for k in gone:
                del self.rows[k]
            return 200, {}, json.dumps([{"key": k[2]} for k in gone])
        return 405, {}, ""

    def of(self, person, kind=None):
        if getattr(self, "kind", "") == "memory":
            mem = getattr(accountdb, "_visitor_memory", {}).get(str(config.data_dir()), {}).get(person, {})
            return {k: v for (kd, k), v in mem.items() if kind is None or kd == kind}
        return {k: v for (p, kd, k), v in self.rows.items() if p == person and (kind is None or kd == kind)}

    def visitor_calls(self, person=None):
        return [c for c in self.calls if person is None or c[1] == person]


@pytest.fixture(params=["memory", "http"])
def table(request, env, monkeypatch):
    t = Table()
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", "operator-secret-for-tests")
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    monkeypatch.setattr(public, "FREE_READINGS", 1000)
    monkeypatch.setattr(public, "PER_MINUTE", 1000)
    if request.param == "http":
        f = request.getfixturevalue("fake")
        t.fake = f
        t.svc_id = "service-account-id"
        f.users[SVC_EMAIL] = {"id": t.svc_id, "email": SVC_EMAIL, "name": "Service", "password": SVC_PASSWORD}
        monkeypatch.setenv("NEON_VISITOR_EMAIL", SVC_EMAIL)
        monkeypatch.setenv("NEON_VISITOR_PASSWORD", SVC_PASSWORD)
        real = accounts.http

        def routed(method, url, *a, **k):
            if "/visitor_state" in url:
                return t.http(method, url, *a, **k)
            if url.endswith("/sign-in/email") and a and isinstance(a[0], dict) and a[0].get("email") == SVC_EMAIL:
                t.signins += 1
                if t.hang_signin:
                    time.sleep(t.hang_signin)
            return real(method, url, *a, **k)
        monkeypatch.setattr(accounts, "http", routed)
    else:
        monkeypatch.delenv("NEON_DATA_API_URL", raising=False)
        monkeypatch.setenv("STUDIO_TEST_VISITOR_MEMORY", "1")
    getattr(accountdb, "_visitor_memory", {}).clear()
    public.reset_limits()
    personstore.reset()
    taste_seed.seed(*make_source(env))
    t.kind = request.param
    yield t
    t.hang = t.hang_signin = t.hang_get = 0
    personstore.reset()
    public.reset_limits()


def free_wait():
    getattr(public, "free_wait", lambda *a: None)()


def update():
    """A new deploy: the folders of readings, owners, free count and Tune people are gone; the process is new."""
    personstore.wait()
    free_wait()
    for sub in ("assessments", "public", "tune/people"):
        shutil.rmtree(config.data_dir() / sub, ignore_errors=True)
    public.reset_limits()
    personstore.reset()


def open_page(c):
    """The first request of a person after a start: the count is read back in a thread; the page waits for it as a person would."""
    assert c.get("/api/assessments").status_code == 200
    personstore.wait()
    free_wait()


def visitor(make_client, ip):
    c = make_client()
    c.headers.update({"x-forwarded-for": ip})
    return c


def person(c):
    return hashlib.sha256(c.cookies["lean_person"].encode()).hexdigest()


def read(c, w=3000, h=2000, color=(240, 240, 250)):
    return c.post("/api/assess", files={"file": ("s.png", png_bytes(w, h, color), "image/png")})


def read_id(c, *a):
    r = read(c, *a)
    assert r.status_code == 200, r.text
    return r.json()["id"]


def listed(c):
    r = c.get("/api/assessments")
    assert r.status_code == 200, r.text
    return [x["id"] for x in r.json()["assessments"]]


def pick(c, n=0):
    a, b = PAIRS[n]
    r = c.post("/api/tune/pick", json={"a": a, "b": b, "winner": a, "ms": 500})
    assert r.status_code == 200, r.text


def tune_files(pid):
    d = config.data_dir() / "tune" / "people" / pid
    return {str(p.relative_to(d)): p.read_bytes() for p in sorted(d.rglob("*")) if p.is_file()} if d.is_dir() else {}


def count(c):
    r = c.get("/api/tune/state")
    assert r.status_code == 200, r.text
    return r.json().get("picks", r.json().get("counted"))


# ---- V1: readings
def test_v1_a_visitors_readings_are_there_again_at_the_next_request(table, make_client):
    c = visitor(make_client, "10.0.0.1")
    ids = [read_id(c, 400, 300, (i * 40, 50, 50)) for i in range(3)]
    personstore.wait()
    before = {i: json.loads((config.data_dir() / "assessments" / i / "result.json").read_text()) for i in ids}
    assert sorted(listed(c)) == sorted(ids)
    update()
    assert not (config.data_dir() / "assessments").exists()
    assert sorted(listed(c)) == sorted(ids)
    for i in ids:
        assert c.get(f"/api/assessments/{i}").json()["id"] == i
        assert c.get(f"/api/assessments/{i}/picture.jpg").status_code == 200
        assert c.get(f"/api/assessments/{i}/small.jpg").status_code == 200
        assert json.loads((config.data_dir() / "assessments" / i / "result.json").read_text()) == before[i]
    update()
    assert c.get(f"/api/assessments/{ids[0]}").status_code == 200  # one reading asked for directly, the list never asked


def test_v2_the_12_newest_readings_are_kept_as_for_a_signed_in_person(table, make_client):
    c = visitor(make_client, "10.0.0.2")
    ids = [read_id(c, 400, 300, (i * 10, 50, 50)) for i in range(13)]
    personstore.wait()
    assert len(table.of(person(c), "reading")) == 12 and ids[0] not in table.of(person(c), "reading")
    update()
    assert sorted(listed(c)) == sorted(ids[1:])


# ---- V3: picks, tunings, corrections
def test_v3_picks_tunings_and_corrections_are_there_again(table, make_client):
    c = visitor(make_client, "10.0.0.3")
    aid = read_id(c)
    for n in range(3):
        pick(c, n)
    assert c.put("/api/tune/use", json={"on": False}).status_code == 200
    assert c.post("/api/tune/reset").status_code == 200  # the picks and the weights are set aside as a tuning
    pick(c, 3)
    r = c.post(f"/api/assessments/{aid}/corrections/faults", json={"boxes": [[100, 100, 400, 200]], "words": "too much text", "rules": [{"id": "TYPE-1", "weight": "clear"}]})
    assert r.status_code == 200, r.text
    personstore.wait()
    pid = person(c)
    before = tune_files(pid)
    assert any(n.startswith("picks-") for n in before) and f"corrections/{aid}.json" in before and "picks.jsonl" in before
    n_before = count(c)
    update()
    assert count(c) == n_before  # the first request rebuilds the folder
    assert tune_files(pid) == before
    assert c.get(f"/api/assessments/{aid}/corrections").json()  # the correction answers, and the reading it points to is back
    assert c.get(f"/api/assessments/{aid}").status_code == 200


# ---- V4: the free count
def test_v4_the_free_count_of_a_person_and_of_an_address_is_what_it_was(table, make_client, monkeypatch):
    monkeypatch.setattr(public, "FREE_READINGS", 3)
    a = visitor(make_client, "10.0.0.4")
    for _ in range(3):
        read_id(a, 400, 300)
    assert read(a).status_code == 402
    update()
    open_page(a)
    assert read(a).status_code == 402  # the same person
    b = visitor(make_client, "10.0.0.4")  # a new cookie, the same address
    open_page(b)
    assert read(b).status_code == 402
    update()
    d = visitor(make_client, "10.0.0.9")  # nobody known: the 10 free readings of a new person are not touched
    open_page(d)
    assert read(d).status_code == 200


def test_v4_the_count_of_a_signed_in_person_is_what_it_was(table, make_client, monkeypatch):
    if table.kind == "memory":
        pytest.skip("a sign-in needs the fake service, which the http backend carries")
    monkeypatch.setattr(public, "FREE_READINGS", 2)
    c = visitor(make_client, "10.0.0.5")
    sign_up(c)
    read_id(c, 400, 300)
    read_id(c, 400, 300)
    assert read(c).status_code == 402
    update()
    c.headers.update({"x-forwarded-for": "10.0.0.6"})  # another address: the person's own count has to stop it
    open_page(c)
    assert read(c).status_code == 402


def test_v4_a_given_back_reading_is_given_back_in_the_database_too(table, make_client, monkeypatch):
    monkeypatch.setattr(public, "FREE_READINGS", 2)
    a = visitor(make_client, "10.0.0.7")
    read_id(a, 400, 300)
    assert a.post("/api/assess", content=b"not a picture", headers={"content-type": "image/png"}).status_code == 400
    update()
    open_page(a)
    assert read(a).status_code == 200 and read(a).status_code == 402


# ---- V5: nothing of one visitor is given to another
def test_v5_two_visitors_each_see_only_their_own(table, make_client):
    a, b = visitor(make_client, "10.0.1.1"), visitor(make_client, "10.0.1.2")
    ia, ib = read_id(a, 400, 300, (10, 10, 10)), read_id(b, 400, 300, (200, 200, 200))
    pick(a, 0)
    pick(b, 1)
    pick(b, 2)
    personstore.wait()
    pa, pb = person(a), person(b)
    fa, fb = tune_files(pa), tune_files(pb)
    update()
    assert listed(a) == [ia] and listed(b) == [ib]
    assert a.get(f"/api/assessments/{ib}").status_code == 404 and b.get(f"/api/assessments/{ia}").status_code == 404
    assert a.get(f"/api/assessments/{ib}/picture.jpg").status_code == 404
    assert count(a) == 1 and count(b) == 2
    assert tune_files(pa) == fa and tune_files(pb) == fb
    assert table.of(pa, "reading") and set(table.of(pa, "reading")) == {ia} and set(table.of(pb, "reading")) == {ib}
    if table.kind == "http":
        assert all(p for _, p, _ in table.calls), "a call with no person"
        assert {pa, pb} >= {p for _, p, _ in table.calls if p not in (None,) and len(p) == 64}


def test_v5_a_visitor_with_no_cookie_gets_nothing_back(table, make_client):
    a = visitor(make_client, "10.0.1.3")
    read_id(a, 400, 300)
    pick(a, 0)
    personstore.wait()
    update()
    n = visitor(make_client, "10.0.1.3")  # a browser that never had a cookie
    assert listed(n) == [] and count(n) in (0, None)


# ---- V6: the database is not there or fails
def test_v6_a_database_that_fails_never_fails_the_visitors_act(table, make_client, monkeypatch):
    if table.kind == "memory":
        pytest.skip("the stand-in does not fail")
    monkeypatch.setattr(public, "FREE_READINGS", 2)
    table.down = True
    c = visitor(make_client, "10.0.2.1")
    r1 = read(c, 400, 300)
    pick(c, 0)
    assert r1.status_code == 200 and count(c) == 1
    personstore.wait()
    assert personstore.failures() > 0
    read_id(c, 400, 300)
    assert read(c).status_code == 402  # the file still counts while the database is down
    table.down = False


def test_v6_without_the_credential_the_visitor_store_is_off_and_nothing_is_called(make_client, env, monkeypatch, fake):  # noqa: F811
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.delenv("NEON_VISITOR_EMAIL", raising=False)
    monkeypatch.delenv("NEON_VISITOR_PASSWORD", raising=False)
    calls = []
    real = accounts.http
    monkeypatch.setattr(accounts, "http", lambda m, url, *a, **k: (calls.append(url), real(m, url, *a, **k))[1])
    public.reset_limits()
    personstore.reset()
    c = visitor(make_client, "10.0.2.2")
    read_id(c, 400, 300)
    personstore.wait()
    assert not [u for u in calls if "visitor_state" in u or "sign-in" in u]


# ---- V7: the first start after the update, the table is empty
def test_v7_an_empty_table_starts_clean_and_a_surviving_file_teaches_the_database(table, make_client, monkeypatch):
    monkeypatch.setattr(public, "FREE_READINGS", 3)
    c = visitor(make_client, "10.0.3.1")
    read_id(c, 400, 300)
    personstore.wait()
    getattr(accountdb, "_visitor_memory", {}).clear()
    table.rows.clear()  # the table is new and empty; the disk is what it was
    public.reset_limits()
    open_page(c)
    assert read(c).status_code == 200  # the count of the file (1) was kept, and this is the second
    personstore.wait()
    free_wait()
    assert table.of("addr:" + public._addr_hash("10.0.3.1"), "free") == {"count": {"n": 2}}
    public.reset_limits()
    update()
    open_page(c)
    assert read(c).status_code == 200 and read(c).status_code == 402


# ---- V8: sizes
def test_v8_a_visitors_stored_documents_stay_under_the_cap(table, make_client):
    if table.kind == "memory":
        pytest.skip("the size of a document is the same on both backends; measured on the http one")
    c = visitor(make_client, "10.0.4.1")
    import numpy
    from PIL import Image
    import io
    rng = numpy.random.default_rng(1)
    im = Image.fromarray(rng.integers(0, 255, (1800, 2400, 3), dtype="uint8"))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=90)
    assert b.tell() < 9_000_000
    assert c.post("/api/assess", files={"file": ("s.jpg", b.getvalue(), "image/jpeg")}).status_code == 200
    personstore.wait()
    pics = table.of(person(c), "reading-picture")
    assert len(pics) == 1 and all(len(json.dumps(v)) < 350_000 for v in pics.values())


# ================================================================== the store never stops the server (and the service account)
def person_cookie(n):
    return f"visitor{n:02d}-cookie-value-abcdefghij"


def as_person(n, ip="10.9.0.1"):
    return {"cookie": f"lean_person={person_cookie(n)}", "x-forwarded-for": ip}


def pid_of(n):
    return hashlib.sha256(person_cookie(n).encode()).hexdigest()


def timed(fn, *a, **k):
    t0 = time.time()
    r = fn(*a, **k)
    return time.time() - t0, r


def in_thread(fn, *a, **k):
    box = {}
    t = threading.Thread(target=lambda: box.setdefault("r", fn(*a, **k)), daemon=True)
    t.start()
    return t, box


def http_only(table):
    if table.kind == "memory":
        pytest.skip("this needs the Data API and the sign-in service: the http backend")


def test_v9_a_hanging_database_does_not_stop_other_persons_or_the_next_reading_start(table, make_client, monkeypatch):
    http_only(table)
    c = make_client()  # one client: one event loop for every person, as on the server
    monkeypatch.setattr(public, "PER_MINUTE", 1000)
    first = c.post("/api/assess", files={"file": ("s.png", png_bytes(400, 300), "image/png")}, headers=as_person(1))
    assert first.status_code == 200
    personstore.wait()
    free_wait()
    update()
    table.hang = 3.0
    table.calls.clear()
    t, box = in_thread(c.post, "/api/assess", files={"file": ("s.png", png_bytes(400, 300), "image/png")}, headers=as_person(1))
    time.sleep(0.4)
    d_health, r = timed(c.get, "/api/health", headers=as_person(2, "10.9.0.2"))
    assert r.status_code == 200 and d_health < 0.3, d_health  # another person is not kept waiting
    d_admit, _ = timed(public.admit_reading, pid_of(3), "10.9.0.3", False)
    assert d_admit < 0.5, d_admit  # a reading start is decided from what the process holds
    n = len(table.visitor_calls())
    d2, _ = timed(public.admit_reading, pid_of(1), "10.9.0.1", False)
    t2, box2 = in_thread(c.post, "/api/assess", files={"file": ("s.png", png_bytes(400, 300), "image/png")}, headers=as_person(1))
    time.sleep(0.4)
    assert len(table.visitor_calls()) == n, "a second reading start during the hang made a new call"
    t.join(10), t2.join(10)
    assert box["r"].status_code == 200 and box2["r"].status_code == 200


def test_v10_the_restore_of_a_visitors_work_waits_at_most_3_seconds_and_then_goes_on(table, make_client):
    http_only(table)
    c = make_client()
    r = c.post("/api/assess", files={"file": ("s.png", png_bytes(400, 300), "image/png")}, headers=as_person(4))
    assert r.status_code == 200
    personstore.wait()
    free_wait()
    update()
    table.hang = 6.0
    table.calls.clear()
    d, r = timed(c.get, "/api/assessments", headers=as_person(4))
    assert r.status_code == 200 and d < 4.5, d
    n = len(table.visitor_calls())
    d2, r2 = timed(c.get, "/api/assessments", headers=as_person(4))
    assert r2.status_code == 200 and d2 < 0.5, d2  # a restore is running: this request goes on at once
    assert len(table.visitor_calls()) == n, "a second request during the restore made a new call"


def test_v11_a_slow_sign_in_of_the_service_account_does_not_stop_the_server_and_the_count_is_written_later(table, make_client, monkeypatch):
    http_only(table)
    c = make_client()
    table.hang_signin = 2.5
    d0, r = timed(c.post, "/api/assess", files={"file": ("s.png", png_bytes(400, 300), "image/png")}, headers=as_person(5, "10.9.5.5"))
    assert r.status_code == 200
    d_health, h = timed(c.get, "/api/health", headers=as_person(6, "10.9.5.6"))
    assert d_health < 0.3, d_health
    table.hang_signin = 0
    time.sleep(3.2)
    c.get("/api/assessments", headers=as_person(5, "10.9.5.5"))  # a later request of the person
    personstore.wait()
    free_wait()
    assert table.of(pid_of(5), "reading") or table.of(pid_of(5), "free"), "nothing of the person reached the database"


def test_v12_a_database_that_fails_is_not_called_again_for_60_seconds(table, make_client):
    http_only(table)
    c = make_client()
    table.down = True
    for _ in range(3):
        assert c.get("/api/assessments", headers=as_person(7, "10.9.7.7")).status_code == 200
        personstore.wait()
        free_wait()
    mine = table.visitor_calls(pid_of(7))
    assert 1 <= len(mine) <= 3
    kinds_by_call = len(mine)
    for _ in range(3):
        c.get("/api/assessments", headers=as_person(7, "10.9.7.7"))
        personstore.wait()
        free_wait()
    assert len(table.visitor_calls(pid_of(7))) == kinds_by_call, "a person whose call failed was called again within 60 seconds"
    assert len(table.visitor_calls("addr:" + public._addr_hash("10.9.7.7"))) <= 1


def test_v13_the_writer_replaces_a_waiting_write_for_the_same_name_and_drops_the_oldest_over_the_limit(table, caplog, monkeypatch):
    http_only(table)
    assert hasattr(public, "_free_enqueue"), "the background writer is missing"
    monkeypatch.setattr(public, "WRITE_QUEUE_MAX", 3)
    table.hang = 1.0
    public._free_seen.update({f"n{i}" for i in range(10)})
    public._free_enqueue("n0", 1)  # taken by the writer at once, which then waits on the hanging table
    time.sleep(0.3)
    with caplog.at_level(logging.ERROR, logger="studio.public"):
        for i in range(1, 6):
            public._free_enqueue(f"n{i}", i)
        public._free_enqueue("n5", 55)
        public._free_enqueue("n5", 56)
    assert list(public._wq) == ["n3", "n4", "n5"] and public._wq["n5"][0] == 56
    assert len([r for r in caplog.records if "queue" in r.getMessage()]) == 1
    table.hang = 0
    public.free_wait()
    assert table.of("n5", "free") == {"count": {"n": 56}}


def test_v14_in_public_mode_with_no_database_nothing_of_a_visitor_is_kept_in_memory(env, make_client, monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    monkeypatch.delenv("NEON_DATA_API_URL", raising=False)
    monkeypatch.delenv("NEON_VISITOR_EMAIL", raising=False)
    monkeypatch.delenv("NEON_VISITOR_PASSWORD", raising=False)
    monkeypatch.delenv("STUDIO_TEST_VISITOR_MEMORY", raising=False)
    monkeypatch.setattr(public, "PER_MINUTE", 1000)
    public.reset_limits()
    personstore.reset()
    for i, ip in enumerate(("10.8.0.1", "10.8.0.2", "10.8.0.3")):
        c = visitor(make_client, ip)
        read_id(c, 400, 300, (i * 50, 20, 20))
    personstore.wait()
    held = sum(len(rows) for by_person in getattr(accountdb, "_visitor_memory", {}).values() for rows in by_person.values())
    assert held == 0, f"{held} lines of visitors are held in memory"


# ---- the service account: its token
@pytest.fixture
def clock(monkeypatch):
    off = [0.0]
    real = time.time
    monkeypatch.setattr(accountdb, "time", SimpleNamespace(time=lambda: real() + off[0], sleep=time.sleep), raising=False)
    return off


def reset_service():
    getattr(accountdb, "reset_visitor", lambda: None)()


def put_free(n=1):
    """One write through accountdb as the writer does. A refusal is an answer, not a crash: it is the tests that look at what came of it."""
    try:
        return accountdb.put(personstore.visitor_handle("a" * 64), "free", "count", {"n": n})
    except accountdb.SaveFailed:
        return None


def test_v15_the_token_is_kept_and_renewed_2_minutes_before_its_end(table, clock):
    http_only(table)
    put_free()
    assert table.signins == 1
    first = table.tokens[-1]
    clock[0] = 10 * 60
    put_free(2)
    assert table.signins == 1 and table.tokens[-1] == first
    clock[0] = 13 * 60 + 5  # the token ends after 15 minutes: 2 minutes before, it is renewed
    put_free(3)
    assert table.signins == 2  # (a token made in the same second is the same string, so the count of sign-ins is the proof)
    assert table.of("a" * 64, "free") == {"count": {"n": 3}}


def test_v16_an_answer_401_renews_the_token_once(table, clock):
    http_only(table)
    put_free()
    assert table.signins == 1
    table.reject_next = True
    n = len(table.calls)
    put_free(5)
    assert table.signins == 2 and len(table.calls) == n + 2
    assert table.of("a" * 64, "free") == {"count": {"n": 5}}


def test_v17_a_failed_sign_in_is_not_tried_again_for_60_seconds_and_never_fails_a_reading(table, clock, make_client, monkeypatch):
    http_only(table)
    monkeypatch.setenv("NEON_VISITOR_PASSWORD", "wrong-password-for-tests-0451")
    reset_service()
    for _ in range(3):
        try:
            put_free()
        except accountdb.SaveFailed:
            pass
    assert table.signins == 1 and table.visitor_calls() == []
    c = make_client()
    assert c.post("/api/assess", files={"file": ("s.png", png_bytes(400, 300), "image/png")}, headers=as_person(8, "10.9.8.8")).status_code == 200
    clock[0] = 61
    try:
        put_free()
    except accountdb.SaveFailed:
        pass
    assert table.signins == 2


def test_v18_no_secret_reaches_a_log_line_or_an_error(table, clock, caplog, monkeypatch, make_client):
    http_only(table)
    with caplog.at_level(logging.DEBUG):
        try:
            put_free()
        except accountdb.SaveFailed:
            pass
        assert table.signins == 1 and table.of("a" * 64, "free") == {"count": {"n": 1}}
        table.reject_next = True
        put_free(2)
        monkeypatch.setenv("NEON_VISITOR_PASSWORD", "wrong-password-for-tests-0451")
        reset_service()
        try:
            put_free(3)
        except accountdb.SaveFailed as ex:
            assert SVC_PASSWORD not in str(ex) and "wrong-password" not in str(ex)
        table.down = True
        monkeypatch.setenv("NEON_VISITOR_PASSWORD", SVC_PASSWORD)
        reset_service()
        getattr(accountdb, "_vfail", {}).clear()
        try:
            put_free(4)
        except accountdb.SaveFailed:
            pass
    text = "\n".join(r.getMessage() + " " + str(r.args) for r in caplog.records)
    assert caplog.records, "nothing was logged to check"
    for secret in (SVC_PASSWORD, "wrong-password-for-tests-0451", *[t for t in table.tokens if len(t) > 20]):
        assert secret not in text
    assert "Bearer" not in text


# ---- an account's folder is never taken for a visitor's
def test_v19_a_file_of_an_accounts_folder_written_before_a_bind_goes_nowhere_new(table):
    pid = personstore.person_of("account-never-bound")  # 64 hex characters, as a visitor's id
    d = config.data_dir() / "tune" / "people" / pid
    d.mkdir(parents=True)
    (d / "picks.jsonl").write_text('{"a": 1}\n')
    personstore.touched(d / "picks.jsonl", config.data_dir() / "tune" / "people")
    personstore.wait()
    free_wait()
    assert table.of(pid) == {} and not table.visitor_calls(pid), "an account's file went to the visitors' store"


def test_v20_after_a_restart_a_visitors_first_request_makes_the_folder_known_before_the_restore(table, make_client):
    c = visitor(make_client, "10.0.7.1")
    pick(c, 0)
    personstore.wait()
    pid = person(c)
    assert table.of(pid, "person")
    update()
    assert not getattr(personstore, "visitor_is_known", lambda p: True)(pid)  # a new process knows nobody
    assert c.get("/api/tune/state").status_code == 200  # the first request of the visitor
    assert getattr(personstore, "visitor_is_known", lambda p: False)(pid)
    pick(c, 1)
    personstore.wait()
    assert "picks.jsonl" in table.of(pid, "person") and count(c) == 2


# ================================================================== the known set is bounded; a signed-in person's restore never stops the server
def drop_cookie(c):
    c.cookies.clear()


def test_v21_the_set_of_known_visitors_is_bounded_and_a_dropped_visitor_is_known_again(table, make_client, monkeypatch):
    monkeypatch.setattr(personstore, "KNOWN_MAX", 40, raising=False)
    c = make_client()
    a = as_person(31, "10.3.1.1")
    assert c.post("/api/tune/pick", json={"a": PAIRS[0][0], "b": PAIRS[0][1], "winner": PAIRS[0][0], "ms": 500}, headers=a).status_code == 200
    personstore.wait()
    pid = pid_of(31)
    assert table.of(pid, "person")
    for i in range(150):  # requests with no cookie: each one is a new person
        drop_cookie(c)
        assert c.get("/api/health", headers={"x-forwarded-for": f"10.4.{i // 200}.{i % 200 + 1}"}).status_code == 200
    assert len(personstore._known_visitors) <= 40, len(personstore._known_visitors)
    assert not personstore.visitor_is_known(pid)  # the least recently seen went first
    drop_cookie(c)
    assert c.get("/api/tune/state", headers=a).status_code == 200  # the person comes back: known again before anything is written
    assert personstore.visitor_is_known(pid)
    assert c.post("/api/tune/pick", json={"a": PAIRS[1][0], "b": PAIRS[1][1], "winner": PAIRS[1][0], "ms": 500}, headers=a).status_code == 200
    personstore.wait()
    assert len(table.of(pid, "person")["picks.jsonl"]["text"].strip().splitlines()) == 2
    update()
    drop_cookie(c)
    r = c.get("/api/tune/state", headers=a)
    assert r.status_code == 200 and r.json().get("picks", r.json().get("counted")) == 2


@pytest.fixture
def signed(env, monkeypatch, fake):  # noqa: F811
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", "operator-secret-for-tests")
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    monkeypatch.setattr(public, "FREE_READINGS", 1000)
    monkeypatch.setattr(public, "PER_MINUTE", 1000)
    st = SimpleNamespace(hang=0.0, hang_get=0.0, fail_after_hang=False, calls=[], fake=fake, lock_check=False, lock_held=[], fail_gets=0)
    real = accounts.http

    def routed(method, url, *a, **k):
        if "/rest/v1/studio_state" in url:
            st.calls.append((method, url))
            if st.fail_gets > 0 and method == "GET":
                st.fail_gets -= 1
                return 500, {}, "down"
            if st.lock_check:
                st.lock_held += sample_locks()
            if st.hang_get and method == "GET":
                time.sleep(st.hang_get)
            if st.hang:
                time.sleep(st.hang)
                if st.fail_after_hang:
                    return 500, {}, "down"
        return real(method, url, *a, **k)
    monkeypatch.setattr(accounts, "http", routed)
    public.reset_limits()
    personstore.reset()
    taste_seed.seed(*make_source(env))
    yield st
    st.hang = 0
    personstore.reset()
    public.reset_limits()


def signed_in(c, st, email="ada@example.com"):
    """Sign a person up with the client, then keep only the two cookies as headers (one client, one event loop, many persons)."""
    sign_up(c, email)
    jar = dict(c.cookies)
    c.cookies.clear()
    return {"cookie": "; ".join(f"{k}={v}" for k, v in jar.items()), "x-forwarded-for": "10.5.0.1"}


def tune_pick(c, h, n):
    a, b = PAIRS[n]
    return c.post("/api/tune/pick", json={"a": a, "b": b, "winner": a, "ms": 500}, headers=h)


def restart():
    personstore.wait()
    shutil.rmtree(config.data_dir() / "tune" / "people", ignore_errors=True)
    public.reset_limits()
    personstore.reset()


def test_s1_a_signed_in_persons_first_tune_request_never_stops_the_server(signed, make_client):
    c = make_client()
    x = signed_in(c, signed)
    assert tune_pick(c, x, 0).status_code == 200 and tune_pick(c, x, 1).status_code == 200
    personstore.wait()
    restart()
    signed.hang = 3.0
    signed.calls.clear()
    t, box = in_thread(lambda: timed(c.get, "/api/tune/state", headers=x))
    time.sleep(0.4)
    d_health, r = timed(c.get, "/api/health", headers=as_person(2, "10.5.0.2"))
    assert r.status_code == 200 and d_health < 0.3, d_health  # another person is not kept waiting
    n = len(signed.calls)
    d2, r2 = timed(c.get, "/api/tune/state", headers=x)
    assert r2.status_code == 200 and d2 < 0.5, d2
    assert len(signed.calls) == n, "a second request of the person during the restore made a new call"
    t.join(10)
    d1, r1 = box["r"]
    assert r1.status_code == 200 and d1 < 3.5, d1  # it waited for the limit, then went on with what the disk holds
    signed.hang = 0
    personstore.wait()
    r3 = c.get("/api/tune/state", headers=x)
    assert r3.json().get("picks", r3.json().get("counted")) == 2  # after the restore ended: the restored state


def test_s2_a_slow_failure_of_the_restore_is_not_tried_again_for_60_seconds(signed, make_client):
    c = make_client()
    x = signed_in(c, signed, "bob@example.com")
    assert tune_pick(c, x, 0).status_code == 200
    personstore.wait()
    restart()
    signed.hang, signed.fail_after_hang = 1.5, True
    assert c.get("/api/tune/state", headers=x).status_code == 200
    personstore.wait()
    n = len(signed.calls)
    signed.hang = 0
    assert c.get("/api/tune/state", headers=x).status_code == 200
    personstore.wait()
    assert len(signed.calls) == n, "the restore was tried again within 60 seconds of a slow failure"


def test_s3_a_file_written_into_an_account_folder_before_the_restore_is_merged_not_skipped(signed, make_client):
    c = make_client()
    x = signed_in(c, signed, "cy@example.com")
    assert tune_pick(c, x, 0).status_code == 200
    personstore.wait()
    pid = personstore.person_of(signed.fake.users["cy@example.com"]["id"])
    signed.fake.fail_data = True
    assert tune_pick(c, x, 1).status_code == 200  # this pick stays on the disk: the account did not take it
    personstore.wait()
    signed.fake.fail_data = False
    f = config.data_dir() / "tune" / "people" / pid / "picks.jsonl"
    lines = f.read_text().splitlines()
    assert len(lines) == 2
    restart()
    from server import taste
    taste._atomic(f, lines[1] + "\n")  # a write into the folder before the person's first request in the new process
    r = c.get("/api/tune/state", headers=x)
    assert r.json().get("picks", r.json().get("counted")) == 2
    personstore.wait()
    assert sorted(f.read_text().splitlines()) == sorted(lines)  # both lines, each once (the rebuild appends what the file lacks; the order is the disk's lines first)


def test_s4_a_file_written_into_a_visitors_folder_before_the_first_request_is_merged_too(table, make_client):
    http_only(table)
    c = make_client()
    h = as_person(32, "10.6.0.1")
    pid = pid_of(32)
    assert c.post("/api/tune/pick", json={"a": PAIRS[0][0], "b": PAIRS[0][1], "winner": PAIRS[0][0], "ms": 500}, headers=h).status_code == 200
    personstore.wait()
    table.down = True
    assert c.post("/api/tune/pick", json={"a": PAIRS[1][0], "b": PAIRS[1][1], "winner": PAIRS[1][0], "ms": 500}, headers=h).status_code == 200
    personstore.wait()
    table.down = False
    f = config.data_dir() / "tune" / "people" / pid / "picks.jsonl"
    lines = f.read_text().splitlines()
    assert len(lines) == 2
    update()
    getattr(accountdb, "_vfail", {}).clear()
    from server import taste
    taste._atomic(f, lines[1] + "\n")
    r = c.get("/api/tune/state", headers=h)
    assert r.json().get("picks", r.json().get("counted")) == 2


# ================================================================== no pick is lost, no flood, one wait, a pause after a refusal, nothing recorded when no store is set up
def settle_until(cond, seconds=20):
    end = time.time() + seconds
    while time.time() < end:
        if cond():
            return True
        time.sleep(0.1)
    return cond()


def stored_picks(h):
    return accountdb.get(h, "person", "picks.jsonl") or {}


def test_w1_a_signed_in_pick_written_in_the_wait_window_keeps_the_old_picks_on_disk_and_in_the_store(signed, make_client):
    c = make_client()
    x = signed_in(c, signed, "w1@example.com")
    assert tune_pick(c, x, 0).status_code == 200 and tune_pick(c, x, 1).status_code == 200
    personstore.wait()
    pid = personstore.person_of(signed.fake.users["w1@example.com"]["id"])
    f = config.data_dir() / "tune" / "people" / pid / "picks.jsonl"
    old = f.read_text().splitlines()
    restart()
    signed.hang_get = 3.5  # the list of the store is slow, the writes are fast
    t, box = in_thread(lambda: timed(c.get, "/api/tune/state", headers=x))
    time.sleep(3.2)
    assert tune_pick(c, x, 2).status_code == 200
    t.join(20)
    signed.hang_get = 0
    h = personstore._handles.get(pid)
    assert h is not None
    assert settle_until(lambda: len(stored_picks(h).get("text", "").splitlines()) == 3), stored_picks(h)
    on_disk = f.read_text().splitlines()
    held = stored_picks(h)["text"].splitlines()
    assert all(l in on_disk for l in old) and len(on_disk) == 3
    assert all(l in held for l in old) and len(held) == 3


def test_w2_a_visitors_pick_written_in_the_wait_window_keeps_the_old_picks(table, make_client):
    http_only(table)
    c = make_client()
    h = as_person(41, "10.7.1.1")
    pid = pid_of(41)
    for n in (0, 1):
        assert c.post("/api/tune/pick", json={"a": PAIRS[n][0], "b": PAIRS[n][1], "winner": PAIRS[n][0], "ms": 500}, headers=h).status_code == 200
    personstore.wait()
    f = config.data_dir() / "tune" / "people" / pid / "picks.jsonl"
    old = f.read_text().splitlines()
    update()
    table.hang_get = 2.5
    t, box = in_thread(lambda: timed(c.get, "/api/tune/state", headers=h))
    time.sleep(0.5)
    assert c.post("/api/tune/pick", json={"a": PAIRS[2][0], "b": PAIRS[2][1], "winner": PAIRS[2][0], "ms": 500}, headers=h).status_code == 200
    t.join(20)
    table.hang_get = 0
    assert settle_until(lambda: len(table.of(pid, "person").get("picks.jsonl", {}).get("text", "").splitlines()) == 3, 15), table.of(pid, "person")  # within 15 s, with no pause cleared by hand
    held = table.of(pid, "person")["picks.jsonl"]["text"].splitlines()
    assert all(l in f.read_text().splitlines() for l in old) and all(l in held for l in old)


def test_w3_with_every_call_slow_a_visitors_store_ends_with_all_the_picks(table, make_client):
    http_only(table)
    c = make_client()
    h = as_person(42, "10.7.2.1")
    pid = pid_of(42)
    for n in (0, 1):
        assert c.post("/api/tune/pick", json={"a": PAIRS[n][0], "b": PAIRS[n][1], "winner": PAIRS[n][0], "ms": 500}, headers=h).status_code == 200
    personstore.wait()
    update()
    table.hang = 2.5
    t, box = in_thread(lambda: timed(c.get, "/api/tune/state", headers=h))
    time.sleep(0.5)
    assert c.post("/api/tune/pick", json={"a": PAIRS[2][0], "b": PAIRS[2][1], "winner": PAIRS[2][0], "ms": 500}, headers=h).status_code == 200
    t.join(20)
    table.hang = 0
    assert settle_until(lambda: len(table.of(pid, "person").get("picks.jsonl", {}).get("text", "").splitlines()) == 3, 15), table.of(pid, "person")


def test_w4_a_failed_send_of_the_merged_folder_is_not_noted_as_sent_and_is_made_again_later(table, make_client, monkeypatch):
    http_only(table)
    monkeypatch.setattr(personstore, "SEND_RETRY", (0.4,), raising=False)
    c = make_client()
    h = as_person(43, "10.7.3.1")
    pid = pid_of(43)
    for n in (0, 1):
        assert c.post("/api/tune/pick", json={"a": PAIRS[n][0], "b": PAIRS[n][1], "winner": PAIRS[n][0], "ms": 500}, headers=h).status_code == 200
    personstore.wait()
    update()
    assert c.get("/api/tune/state", headers=h).status_code == 200
    personstore.wait()
    table.down = True
    assert c.post("/api/tune/pick", json={"a": PAIRS[2][0], "b": PAIRS[2][1], "winner": PAIRS[2][0], "ms": 500}, headers=h).status_code == 200
    personstore.wait()
    f = config.data_dir() / "tune" / "people" / pid / "picks.jsonl"
    want = personstore._documents({"picks.jsonl": f.read_bytes()})["picks.jsonl"]
    assert personstore._synced.get(pid, {}).get("picks.jsonl") != personstore._digest(want), "a send that failed was noted as sent"
    table.down = False
    getattr(accountdb, "_vfail", {}).clear()
    assert settle_until(lambda: len(table.of(pid, "person").get("picks.jsonl", {}).get("text", "").splitlines()) == 3, 10), table.of(pid, "person")


def _plant(pid, trial, n_remote=5):
    """A person with `n_remote` stored picks and a folder on disk that is not rebuilt yet."""
    h = personstore.visitor_handle(pid)
    remote = [json.dumps({"a": f"r{trial}-{i}", "b": "x", "winner": "x", "ms": 1, "at": "2026-12-19 00:00:0%d" % i}) for i in range(n_remote)]
    accountdb.put(h, "person", "picks.jsonl", {"text": "\n".join(remote) + "\n", "sha": "x"})
    return h, remote, config.data_dir() / "tune" / "people" / pid / "picks.jsonl"


def test_w5_appends_during_the_rebuild_lose_nothing_and_double_nothing_in_20_trials(table):
    from server import taste
    for trial in range(20):
        pid = hashlib.sha256(f"w5-{trial}".encode()).hexdigest()
        h, remote, f = _plant(pid, trial)
        personstore.visitor_known(pid)
        written = []

        def writer():
            for i in range(40):
                row = {"n": i, "trial": trial}
                taste._append(f, row)  # the first write notes the folder and starts its rebuild in a thread
                written.append(json.dumps(row, ensure_ascii=False))
                time.sleep(0.005)
        w = threading.Thread(target=writer)
        w.start()
        w.join()
        personstore.wait()
        lines = f.read_text().splitlines()
        for x in written + remote:
            assert lines.count(x) == 1, (trial, x, lines.count(x))
        assert len(lines) == len(written) + len(remote), (trial, len(lines))


def test_w13b_a_line_that_is_stored_and_on_disk_is_not_doubled_also_when_the_rebuild_runs_twice(table):
    from server import taste
    pid = hashlib.sha256(b"w13b").hexdigest()
    h, remote, f = _plant(pid, 99)
    f.parent.mkdir(parents=True)
    f.write_text(remote[1] + "\n" + json.dumps({"mine": 1}) + "\n")  # one stored line is on the disk already, one line only the disk holds
    assert personstore._restore(pid, f.parent, h) is True
    once = f.read_text()
    assert personstore._restore(pid, f.parent, h) is True
    assert f.read_text() == once
    lines = once.splitlines()
    assert sorted(lines) == sorted(remote + [json.dumps({"mine": 1})]) and len(lines) == 6


def test_w6_a_flood_of_first_requests_does_not_delay_another_signed_in_persons_health(signed, make_client):
    c = make_client()
    hs = [signed_in(c, signed, f"fl{i}@example.com") for i in range(24)]
    y = signed_in(c, signed, "fly@example.com")
    for hd in hs:
        assert tune_pick(c, hd, 0).status_code == 200
    c.get("/api/tune/state", headers=y)
    personstore.wait()
    restart()
    signed.hang = 3.0
    ths = [in_thread(lambda hd=hd: timed(c.get, "/api/tune/state", headers=hd)) for hd in hs]
    time.sleep(0.5)
    d_vis, rv = timed(c.get, "/api/health", headers=as_person(3, "10.5.0.10"))
    d_y, ry = timed(c.get, "/api/health", headers=y)
    for t, _ in ths:
        t.join(90)
    signed.hang = 0
    assert ry.status_code == 200 and d_y < 0.5, d_y
    assert d_vis < 0.5, d_vis


def test_w7_a_persons_first_request_waits_about_3_seconds_in_all_with_every_store_call_hanging(signed, make_client):
    c = make_client()
    x = signed_in(c, signed, "w7@example.com")
    r = c.post("/api/assess", files={"file": ("s.png", png_bytes(400, 300), "image/png")}, headers=x)
    assert r.status_code == 200, r.text
    aid = r.json()["id"]
    assert tune_pick(c, x, 0).status_code == 200
    personstore.wait()
    routes = ["/api/tune/state", "/api/tune/sets", "/api/assessments", f"/api/assessments/{aid}", f"/api/assessments/{aid}/attest", f"/api/assessments/{aid}/corrections"]
    seen = {}
    for route in routes:
        personstore.wait()
        for sub in ("assessments", "public", "tune/people"):
            shutil.rmtree(config.data_dir() / sub, ignore_errors=True)
        public.reset_limits()
        personstore.reset()
        signed.hang = 3.0
        d, r = timed(c.get, route, headers=x)
        signed.hang = 0
        seen[route] = round(d, 2)
        personstore.wait()
    assert all(d < 4.0 for d in seen.values()), seen


def test_w8_a_store_that_refuses_at_once_is_not_asked_again_for_5_seconds_and_logs_once(signed, make_client, monkeypatch, caplog):
    off = [0.0]
    real = time.time
    monkeypatch.setattr(personstore, "time", SimpleNamespace(time=lambda: real() + off[0], sleep=time.sleep))
    c = make_client()
    x = signed_in(c, signed, "w8@example.com")
    assert tune_pick(c, x, 0).status_code == 200
    personstore.wait()
    restart()
    signed.fake.fail_data = True
    signed.calls.clear()
    caplog.clear()
    with caplog.at_level(logging.INFO):
        for _ in range(5):
            assert c.get("/api/tune/state", headers=x).status_code == 200
            personstore.wait()
    gets = [u for m, u in signed.calls if m == "GET"]
    assert len(gets) == 1, len(gets)
    assert len([r for r in caplog.records if r.name == "studio.personstore" and r.levelno >= logging.ERROR]) <= 1
    off[0] = personstore.QUICK_PAUSE + 1
    assert c.get("/api/tune/state", headers=x).status_code == 200
    personstore.wait()
    assert len([u for m, u in signed.calls if m == "GET"]) == 2
    signed.fake.fail_data = False


def test_w9_with_no_store_set_up_nothing_is_recorded_for_a_visitor_and_no_thread_starts(env, monkeypatch, caplog):
    for v in ("NEON_DATA_API_URL", "NEON_AUTH_BASE_URL", "NEON_VISITOR_EMAIL", "NEON_VISITOR_PASSWORD", "STUDIO_TEST_VISITOR_MEMORY"):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    personstore.reset()
    from server import taste
    names = ["_handles", "_restored", "_synced", "_plocks", "_written_early", "_pending", "_running", "_known_visitors", "_unknown_logged",
             "_restore_events", "_sfail", "_vjobs", "_jobs", "_send_tries", "_listed", "_rlocks"]

    def snap():
        return {n: sorted(getattr(personstore, n, {})) for n in names}
    before, threads = snap(), threading.active_count()
    with caplog.at_level(logging.DEBUG, logger="studio.personstore"):
        for i in range(50):
            p = hashlib.sha256(f"visitor-{i}".encode()).hexdigest()
            taste._append(config.data_dir() / "tune" / "people" / p / "picks.jsonl", {"n": i})
            taste._atomic(config.data_dir() / "tune" / "people" / p / "use.json", "{}")
    assert snap() == before
    assert threading.active_count() == threads
    assert not [r for r in caplog.records if r.name == "studio.personstore"]


# ================================================================== no lock is held across a store call; the pause is kept apart for the free count
def sample_locks():
    """Names of the module locks that are held through a whole store call (3 samples over 0.3 s; a lock that is only taken for a moment is not seen).
    The per-person locks of an older design (`_plocks`) are looked at too when the module has them."""
    probes = {"personstore._lock": lambda: personstore._lock.locked(), "public._lock": lambda: public._lock._is_owned(),
              "public._wcv": lambda: public._wcv._is_owned(), "accountdb._vlock": lambda: accountdb._vlock.locked(),
              "personstore._plocks": lambda: any(l._is_owned() for l in list(getattr(personstore, "_plocks", {}).values()))}
    seen = {n: 0 for n in probes}
    for _ in range(3):
        for n, f in probes.items():
            seen[n] += 1 if f() else 0
        time.sleep(0.1)
    return [n for n, c in seen.items() if c == 3]


def test_w10_a_slow_read_back_of_the_free_count_does_not_pause_the_visitors_own_store_calls(table):
    http_only(table)
    pid = pid_of(51)
    free = personstore.visitor_handle(pid, 2.0)
    mine = personstore.visitor_handle(pid)
    table.hang = 2.6  # later than the limit (2 s) plus 0.5 s
    accountdb.get(free, "free", "count")
    table.hang = 0
    n = len(table.visitor_calls(pid))
    accountdb.put(mine, "person", "picks.jsonl", {"text": "x\n", "sha": "x"})
    assert len(table.visitor_calls(pid)) == n + 1, "the person's own call was paused by the late free-count call"
    assert table.of(pid, "person") == {"picks.jsonl": {"text": "x\n", "sha": "x"}}
    with pytest.raises(accountdb.SaveFailed):
        accountdb.get(free, "free", "count")  # the free count itself is paused for its 60 s


def test_w11_a_sign_in_that_adopts_a_visitors_work_does_not_stop_a_pick_of_the_account_or_another_persons_health(signed, make_client):
    c = make_client()
    x = signed_in(c, signed, "w11@example.com")  # device 1
    assert tune_pick(c, x, 0).status_code == 200
    personstore.wait()
    v = {"cookie": "lean_person=device2-visitor-cookie-abcdefghij", "x-forwarded-for": "10.5.9.9"}  # device 2: a visitor with picks
    assert tune_pick(c, v, 1).status_code == 200
    signed.hang = 3.0
    signed.lock_check = True
    t, box = in_thread(lambda: timed(c.post, "/api/account/sign-in", json={"email": "w11@example.com", "password": "longenough1"}, headers=v))
    time.sleep(0.5)  # the sign-in is in its call to the store
    d_pick, r_pick = timed(tune_pick, c, x, 2)
    d_health, r_health = timed(c.get, "/api/health", headers=as_person(7, "10.5.9.10"))
    t.join(20)
    signed.hang = 0
    signed.lock_check = False
    assert r_pick.status_code == 200 and d_pick < 0.5, d_pick
    assert r_health.status_code == 200 and d_health < 0.5, d_health
    assert signed.lock_held == [], signed.lock_held


def test_w14_no_module_lock_is_held_across_a_call_to_the_store_for_a_visitor(table, make_client):
    http_only(table)
    table.lock_check = True
    c = make_client()
    h = as_person(52, "10.7.5.1")
    pid = pid_of(52)
    for n in (0, 1):
        assert c.post("/api/tune/pick", json={"a": PAIRS[n][0], "b": PAIRS[n][1], "winner": PAIRS[n][0], "ms": 500}, headers=h).status_code == 200
    r = c.post("/api/assess", files={"file": ("s.png", png_bytes(400, 300), "image/png")}, headers=h)
    assert r.status_code == 200
    personstore.wait()
    free_wait()
    update()
    assert c.get("/api/assessments", headers=h).status_code == 200  # the rebuild and the restore of the list
    assert c.post("/api/tune/pick", json={"a": PAIRS[2][0], "b": PAIRS[2][1], "winner": PAIRS[2][0], "ms": 500}, headers=h).status_code == 200
    personstore.wait()
    free_wait()
    table.lock_check = False
    assert table.lock_calls > 5, table.lock_calls
    assert table.lock_held == [], table.lock_held


def test_w15_an_adopting_sign_in_holds_no_lock_across_its_call_to_the_store(signed, make_client):
    c = make_client()
    x = signed_in(c, signed, "w15@example.com")
    assert tune_pick(c, x, 0).status_code == 200
    personstore.wait()
    v = {"cookie": "lean_person=device2-visitor-cookie-zyxwvutsrq", "x-forwarded-for": "10.5.8.8"}
    assert tune_pick(c, v, 1).status_code == 200
    signed.lock_check = True
    r = c.post("/api/account/sign-in", json={"email": "w15@example.com", "password": "longenough1"}, headers=v)
    personstore.wait()
    signed.lock_check = False
    assert r.status_code == 200
    assert signed.lock_held == [], signed.lock_held


# ================================================================== the picks are read in the order of their own time
def _pick(n, at):
    return {"a": f"s0-d0{n}", "b": "s0-d09", "winner": f"s0-d0{n}", "ms": 500, "at": at, "set": "set0"}


def _undo(at):
    return {"undo": True, "at": at}


def _old_kept(lines):  # the kept function without the order by time: the lines in the order of the file
    out = []
    for r in lines:
        if r.get("undo"):
            if out:
                out.pop()
        elif "a" in r and "b" in r:
            out.append(r)
    return out


def _write_picks(pid, disk_rows, remote_rows):
    """The disk file as the writers left it, then the rebuild's append of the stored lines it lacked (personstore._append_missing)."""
    from server import taste
    f = taste._person_dir(pid) / "picks.jsonl"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("".join(json.dumps(r) + "\n" for r in disk_rows))
    personstore._append_missing(f, "".join(json.dumps(r) + "\n" for r in remote_rows).encode())
    return f, taste.person_picks(pid)


def test_k1_an_undo_written_before_the_rebuild_removes_the_pick_it_meant_not_a_lost_one(env):
    p1, p2 = _pick(1, "2026-12-19 09:00:00"), _pick(2, "2026-12-19 09:00:01")
    undo = _undo("2026-12-19 10:00:00")  # the person undid their last stored pick while the store was slow
    f, got = _write_picks("a1" * 32, [undo], [p1, p2])
    assert [json.loads(x).get("undo") for x in f.read_text().splitlines()][0] is True  # the file keeps the disk's line first: it is not reordered
    assert [r["a"] for r in got] == ["s0-d01"], got  # the undo removes p2


def test_k2_a_new_pick_then_an_undo_with_two_older_stored_picks_appended_after_them(env):
    new, undo = _pick(3, "2026-12-19 10:00:00"), _undo("2026-12-19 10:00:05")
    p1, p2 = _pick(1, "2026-12-19 09:00:00"), _pick(2, "2026-12-19 09:00:01")
    f, got = _write_picks("a2" * 32, [new, undo], [p1, p2])
    assert [r["a"] for r in got] == ["s0-d01", "s0-d02"]  # the undo removes the NEW pick; the two old picks stand


def test_k3_lines_already_in_time_order_give_the_same_kept_list_as_before_6_picks_2_undos(env):
    from server import taste
    rows = [_pick(0, "2026-12-19 08:00:00"), _pick(1, "2026-12-19 08:00:01"), _undo("2026-12-19 08:00:02"), _pick(2, "2026-12-19 08:00:03"),
            _pick(3, "2026-12-19 08:00:04"), _pick(4, "2026-12-19 08:00:05"), _undo("2026-12-19 08:00:06"), _pick(5, "2026-12-19 08:00:07")]
    assert taste.kept(rows) == _old_kept(rows) and len(taste.kept(rows)) == 4


def test_k4_picks_and_an_undo_of_the_same_second_keep_their_file_order(env):
    from server import taste
    t = "2026-12-19 08:00:00"
    rows = [_pick(0, t), _pick(1, t), _undo(t), _pick(2, t)]
    assert [r["a"] for r in taste.kept(rows)] == ["s0-d00", "s0-d02"]
    assert taste.kept(rows) == _old_kept(rows)


def test_k5_a_line_with_no_time_takes_the_time_of_the_line_before_it(env):
    from server import taste
    a, b = _pick(1, "2026-12-19 09:00:00"), _pick(2, "2026-12-19 09:00:05")
    no_time = {"a": "s0-d03", "b": "s0-d09", "winner": "s0-d03", "ms": 5, "set": "set0"}
    got = taste.kept([b, no_time, a])  # no_time follows b, so it is read at b's time; a is older and comes first
    assert [r["a"] for r in got] == ["s0-d01", "s0-d02", "s0-d03"]
    first = taste.kept([no_time, a])  # the first line with no time: the earliest
    assert [r["a"] for r in first] == ["s0-d03", "s0-d01"]


# ================================================================== the rebuild always reads the store and merges; no note decides it
def _store_lines(h):
    return (accountdb.get(h, "person", "picks.jsonl") or {}).get("text", "").splitlines()


def _three_stored(signed, c, email):
    x = signed_in(c, signed, email)
    for k in range(3):
        assert tune_pick(c, x, k).status_code == 200
    personstore.wait()
    pid = personstore.person_of(signed.fake.users[email]["id"])
    f = config.data_dir() / "tune" / "people" / pid / "picks.jsonl"
    return x, pid, f, f.read_text().splitlines(), personstore._handles[pid]


def test_x1_a_file_written_straight_into_the_folder_is_merged_with_the_stored_picks(signed, make_client):
    c = make_client()
    x, pid, f, stored, h = _three_stored(signed, c, "x1@example.com")
    restart()
    new = json.dumps({"a": "s0-d06", "b": "s0-d07", "winner": "s0-d06", "ms": 5, "at": "2099-01-01 00:00:00", "set": "set0"})
    f.parent.mkdir(parents=True)
    f.write_text(new + "\n")  # written directly: no call of touched, no note of any kind
    assert c.get("/api/tune/state", headers=x).status_code == 200
    personstore.wait()
    assert settle_until(lambda: len(_store_lines(h)) == 4), _store_lines(h)
    for line in stored + [new]:
        assert line in f.read_text().splitlines() and line in _store_lines(h)
    assert len(f.read_text().splitlines()) == 4


def test_x2_a_store_whose_list_fails_twice_gets_no_send_before_a_successful_read(signed, make_client, monkeypatch):
    off = [0.0]
    real = time.time
    monkeypatch.setattr(personstore, "time", SimpleNamespace(time=lambda: real() + off[0], sleep=time.sleep))
    c = make_client()
    x, pid, f, stored, h = _three_stored(signed, c, "x2@example.com")
    restart()
    new = json.dumps({"a": "s0-d06", "b": "s0-d07", "winner": "s0-d06", "ms": 5, "at": "2099-01-01 00:00:00", "set": "set0"})
    f.parent.mkdir(parents=True)
    f.write_text(new + "\n")
    signed.calls.clear()
    signed.fail_gets = 2
    for _ in range(2):
        assert c.get("/api/tune/state", headers=x).status_code == 200
        personstore.wait()
        off[0] += personstore.QUICK_PAUSE + 1
        assert [m for m, u in signed.calls if m != "GET"] == [], "a send was made before the store had been read"
    signed.fail_gets = 0
    assert sorted(_store_lines(h)) == sorted(stored)  # the store lost nothing in between
    assert c.get("/api/tune/state", headers=x).status_code == 200
    personstore.wait()
    assert settle_until(lambda: len(_store_lines(h)) == 4), _store_lines(h)
    assert sorted(f.read_text().splitlines()) == sorted(stored + [new])


def test_x3_the_first_request_after_a_start_makes_one_store_call_when_the_folder_holds_everything_and_the_second_none(signed, make_client):
    c = make_client()
    x, pid, f, stored, h = _three_stored(signed, c, "x3@example.com")
    public.reset_limits()
    personstore.reset()  # a new process on the same disk: the folder holds everything
    signed.calls.clear()
    assert c.get("/api/tune/state", headers=x).status_code == 200
    personstore.wait()
    assert [m for m, u in signed.calls] == ["GET"], signed.calls
    assert f.read_text().splitlines() == stored
    n = len(signed.calls)
    assert c.get("/api/tune/state", headers=x).status_code == 200
    personstore.wait()
    assert len(signed.calls) == n, "a second request made a call"


# ================================================================== the lock of a reading's write-back is bounded by the route's limit
def test_y1_two_requests_for_the_same_missing_reading_wait_at_most_the_route_limit_and_stop_nobody(signed, make_client):
    """Two signed-in persons ask for the same reading, missing from disk, while every call of the store hangs 3 s. The write-back of a reading
    holds the reading's lock across its store call (personstore._rlocks): that must not make a request wait on it for more than the route's limit
    (personstore.ROUTE_LIMIT) plus 0.3 s, and must not stop another person's request."""
    c = make_client()
    a = signed_in(c, signed, "y1a@example.com")
    b = signed_in(c, signed, "y1b@example.com")
    other = signed_in(c, signed, "y1c@example.com")
    r = c.post("/api/assess", files={"file": ("s.png", png_bytes(400, 300), "image/png")}, headers=a)
    assert r.status_code == 200, r.text
    aid = r.json()["id"]
    personstore.wait()
    for sub in ("assessments", "public"):
        shutil.rmtree(config.data_dir() / sub, ignore_errors=True)
    public.reset_limits()
    personstore.reset()
    signed.hang = 3.0
    ta, box_a = in_thread(lambda: timed(c.get, f"/api/assessments/{aid}", headers=a))
    tb, box_b = in_thread(lambda: timed(c.get, f"/api/assessments/{aid}", headers=b))
    time.sleep(0.3)
    d_health, r_health = timed(c.get, "/api/health", headers=other)
    ta.join(15)
    tb.join(15)
    signed.hang = 0
    limit = personstore.ROUTE_LIMIT + 0.3
    assert r_health.status_code == 200 and d_health < 0.5, d_health
    assert box_a["r"][0] < limit, box_a["r"][0]
    assert box_b["r"][0] < limit, box_b["r"][0]
    personstore.wait()
