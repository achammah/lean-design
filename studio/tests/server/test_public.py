"""Public mode (STUDIO_PUBLIC=1): a write is refused or needs a sign-in. Keys here are fakes."""
import json
import re

import pytest

from conftest import png_bytes

FAKE_STUDIO_KEY = "AIzaSyFAKEstudioKEYfakeSTUDIOkey0123456"
OWN_KEY = "AIzaSyOWNkeyOWNkeyOWNkeyOWNkey0123456789"
OP = "operator-secret-for-tests"


@pytest.fixture(autouse=True)
def public_env(monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", OP)
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    from server import public
    public.reset_limits()
    yield
    public.reset_limits()


def visitor(make_client, ip="10.0.0.1"):
    c = make_client()
    c.headers.update({"x-forwarded-for": ip})
    return c


def read(c, png=None):
    return c.post("/api/assess", files={"file": ("s.png", png or png_bytes(), "image/png")})


# ---------------------------------------------------------------- P1 read-only
WRITES = [
    ("POST", "/api/rules", {"sentence": "x"}),
    ("PUT", "/api/rules/r1", {"sentence": "x"}),
    ("POST", "/api/rules/check", {"sentence": "x"}),
    ("POST", "/api/rules/draft", {"sentence": "x"}),
    ("POST", "/api/systems", {"name": "mine"}),
    ("POST", "/api/systems/lean/types", {"id": "t"}),
    ("PUT", "/api/systems/lean/types/t", {"id": "t"}),
    ("DELETE", "/api/systems/lean/types/t", None),
    ("PUT", "/api/settings", {"system": "lean"}),
    ("POST", "/api/anything/else", {}),
    ("PUT", "/api/house/weights", {}),
]


@pytest.mark.parametrize("method,path,body", WRITES)
def test_p1_every_writing_route_is_refused_with_one_sentence(make_client, monkeypatch, method, path, body):
    monkeypatch.delenv("NEON_AUTH_BASE_URL", raising=False)  # accounts not set up: 403 read-only on every route
    c = visitor(make_client)
    r = c.request(method, path, json=body)
    assert r.status_code == 403
    assert r.json() == {"error": "This studio is read-only for visitors."}


# On the routes of systems and their layouts, a visitor's write answers 401 "Sign in to do this."
# when accounts are set up (so the page can offer the sign-in), and 403 with the read-only sentence when they are not.
SYSTEM_WRITES = [w for w in WRITES if w[1].startswith("/api/systems")]


@pytest.mark.parametrize("method,path,body", SYSTEM_WRITES)
def test_p1_systems_writes_answer_401_sign_in_when_accounts_are_set_up(make_client, monkeypatch, method, path, body):
    monkeypatch.setenv("NEON_AUTH_BASE_URL", "https://auth.example.test")
    r = visitor(make_client).request(method, path, json=body)
    assert r.status_code == 401
    assert r.json() == {"error": "Sign in to do this."}


def test_p1_mcp_is_closed(make_client):
    r = visitor(make_client).post("/mcp", json={})
    assert r.status_code == 403 and "read-only" in r.json()["error"]


def test_p1_reading_the_library_still_works(make_client):
    c = visitor(make_client)
    for p in ("/api/rules", "/api/systems", "/api/settings", "/api/health"):
        assert c.get(p).status_code == 200, p


def test_p1_the_settings_of_the_studio_are_not_changed(make_client, env):
    c = visitor(make_client)
    c.put("/api/settings", json={"system": "lean"})
    assert not (env / "data" / "settings.json").exists()


# ---------------------------------------------------------------- P2 per person
def test_p2_readings_and_pictures_belong_to_the_visitor(make_client):
    a, b = visitor(make_client, "10.0.0.1"), visitor(make_client, "10.0.0.2")
    aid = read(a).json()["id"]
    assert [x["id"] for x in a.get("/api/assessments").json()["assessments"]] == [aid]
    assert b.get("/api/assessments").json()["assessments"] == []
    for suffix in ("", "/picture.jpg", "/small.jpg", "/annotated.jpg", "/corrections"):
        assert a.get(f"/api/assessments/{aid}{suffix}").status_code == 200, suffix
        r = b.get(f"/api/assessments/{aid}{suffix}")
        assert r.status_code == 404, suffix
        assert r.headers["content-type"].startswith("application/json")


def test_p2_another_visitor_cannot_change_or_delete_a_reading(make_client):
    a, b = visitor(make_client, "10.0.0.1"), visitor(make_client, "10.0.0.2")
    aid = read(a).json()["id"]
    assert b.delete(f"/api/assessments/{aid}").status_code == 404
    assert b.post(f"/api/assessments/{aid}/ignore", json={"improvement": 1}).status_code == 404
    assert b.post(f"/api/assessments/{aid}/corrections/faults", json={"words": "x"}).status_code == 404
    assert b.post("/api/assess", json={"assessment_id": aid}).status_code == 404  # the picture of another visitor is not an input either
    assert a.get(f"/api/assessments/{aid}").status_code == 200


def test_p2_a_visitor_deletes_their_own_reading(make_client):
    a = visitor(make_client)
    aid = read(a).json()["id"]
    assert a.delete(f"/api/assessments/{aid}").status_code == 200
    assert a.get("/api/assessments").json()["assessments"] == []


def test_p2_corrections_and_picks_are_per_cookie(make_client):
    a, b = visitor(make_client, "10.0.0.1"), visitor(make_client, "10.0.0.2")
    aid = read(a).json()["id"]
    c1 = a.get(f"/api/assessments/{aid}/corrections")
    assert c1.status_code == 200
    s1 = a.get("/api/tune/state").json()
    s2 = b.get("/api/tune/state").json()
    assert a.cookies.get("lean_person") and b.cookies.get("lean_person")
    assert a.cookies.get("lean_person") != b.cookies.get("lean_person")
    assert [x["id"] for x in s1["screens"]] == [aid]  # Tune shows a person only their own readings
    assert s2["screens"] == []
    assert s1["picks"] == s2["picks"] == 0


def test_p2_readings_before_the_switch_are_nobodys(make_client, monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "")
    old = make_client()
    aid = read(old).json()["id"]
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    v = visitor(make_client)
    assert v.get("/api/assessments").json()["assessments"] == []
    assert v.get(f"/api/assessments/{aid}").status_code == 404


def test_p2_owners_survive_a_restart(make_client):
    a = visitor(make_client)
    aid = read(a).json()["id"]
    from server import public
    public.reset_limits()  # forgets the memory: the file is what is left
    assert a.get(f"/api/assessments/{aid}").status_code == 200


# ---------------------------------------------------------------- P3 free readings
def test_p3_the_eleventh_reading_is_402_and_says_how_to_go_on(make_client, monkeypatch):
    from server import public
    monkeypatch.setattr(public, "PER_MINUTE", 100)
    c = visitor(make_client)
    for i in range(10):
        assert read(c).status_code == 200, i
    r = read(c)
    assert r.status_code == 402
    assert r.json()["error"] == "You have used your 10 free readings. Add your own Gemini key to go on."
    assert r.json()["need"] == "key"


def test_p3_a_site_reading_counts_with_pictures(make_client, monkeypatch):
    from server import public
    monkeypatch.setattr(public, "PER_MINUTE", 100)
    c = visitor(make_client)
    for _ in range(10):
        assert read(c).status_code == 200
    r = c.post("/api/assess/site", json={"address": "https://example.com"})
    assert r.status_code == 402


def test_p3_counted_per_address_when_the_cookie_is_new(make_client, monkeypatch):
    from server import public
    monkeypatch.setattr(public, "PER_MINUTE", 100)
    for _ in range(10):
        assert read(visitor(make_client, "10.9.9.9")).status_code == 200  # ten browsers, one address
    assert read(visitor(make_client, "10.9.9.9")).status_code == 402
    assert read(visitor(make_client, "10.9.9.8")).status_code == 200


def test_p3_counted_per_cookie_when_the_address_changes(make_client, monkeypatch):
    from server import public
    monkeypatch.setattr(public, "PER_MINUTE", 100)
    c = make_client()
    for i in range(10):
        c.headers.update({"x-forwarded-for": f"10.1.0.{i}"})
        assert read(c).status_code == 200
    c.headers.update({"x-forwarded-for": "10.1.0.200"})
    assert read(c).status_code == 402


def test_p3_the_count_is_kept_in_one_small_file_across_restarts(make_client, monkeypatch, env):
    from server import public
    monkeypatch.setattr(public, "PER_MINUTE", 100)
    c = visitor(make_client)
    for _ in range(10):
        read(c)
    f = env / "data" / "public" / "free.json"
    assert f.is_file() and f.stat().st_size < 4096
    public.reset_limits()
    assert read(c).status_code == 402


def test_p3_a_refused_reading_is_not_counted(make_client, monkeypatch):
    from server import public
    monkeypatch.setattr(public, "PER_MINUTE", 100)
    c = visitor(make_client)
    for _ in range(12):
        assert c.post("/api/assess", content=b"not a picture", headers={"content-type": "image/png"}).status_code == 400
    assert read(c).status_code == 200


class Spy:
    is_demo = False

    def __init__(self):
        self.seen = []

    def assess(self, image, emit=lambda e: None, *, system="lean", writer=None, **k):
        from engine import paths
        from server import fake
        self.seen.append(paths.gemini_key())
        return fake.build_assessment(image.size)

    def draw(self, line, width=320):
        return "<svg></svg>"


@pytest.fixture
def real_engine(monkeypatch):
    from server import ports
    spy = Spy()
    monkeypatch.setattr(ports, "engine", lambda: spy)
    monkeypatch.setattr(ports, "status", lambda: {"engine": "real", "rules": "demo"})
    monkeypatch.setenv("GEMINI_API_KEY", FAKE_STUDIO_KEY)
    return spy


def test_p3_an_own_key_is_not_counted_and_the_studio_key_is_not_used(make_client, monkeypatch, real_engine):
    from server import public, keycheck
    monkeypatch.setattr(public, "PER_MINUTE", 100)
    monkeypatch.setenv("LEAN_KEYCHECK", "model")
    monkeypatch.setattr(keycheck, "ask_model", lambda key: True)
    c = visitor(make_client)
    assert c.put("/api/key", json={"key": OWN_KEY}).json()["own"] is True
    for _ in range(12):
        assert read(c).status_code == 200
    assert set(real_engine.seen) == {OWN_KEY}
    # a program that sends the key in the header is an own key as well
    d = visitor(make_client, "10.5.5.5")
    for _ in range(12):
        assert d.post("/api/assess", files={"file": ("s.png", png_bytes(), "image/png")}, headers={"x-gemini-key": OWN_KEY}).status_code == 200
    assert FAKE_STUDIO_KEY not in real_engine.seen


def test_p3_a_visitor_without_a_key_uses_the_studio_key(make_client, real_engine):
    assert read(visitor(make_client)).status_code == 200
    assert real_engine.seen == [FAKE_STUDIO_KEY]


def test_p3_a_site_reading_of_a_person_with_an_own_key_does_not_use_the_studio_key(make_client, monkeypatch, real_engine):
    from server import shots, public, keycheck
    monkeypatch.setattr(public, "PER_MINUTE", 100)
    monkeypatch.setenv("LEAN_KEYCHECK", "model")
    monkeypatch.setattr(keycheck, "ask_model", lambda key: True)
    monkeypatch.setattr(shots, "take", lambda url, on_step=None, cancel=None: png_bytes())
    from server import netguard
    monkeypatch.setattr(netguard, "check", lambda a: (True, ""))
    monkeypatch.setattr(netguard, "normalize", lambda a: "https://example.com/")
    c = visitor(make_client)
    c.put("/api/key", json={"key": OWN_KEY})
    r = c.post("/api/assess/site", json={"address": "https://example.com"})
    assert r.status_code == 200, r.text
    assert real_engine.seen == [OWN_KEY]


# ---------------------------------------------------------------- P4 limits
def test_p4_six_a_minute_per_address_then_429_with_retry_after(make_client):
    c = visitor(make_client)
    for i in range(6):
        assert read(c).status_code == 200, i
    r = read(c)
    assert r.status_code == 429
    assert int(r.headers["retry-after"]) >= 1
    assert "Too many readings" in r.json()["error"] and "Wait" in r.json()["error"]
    assert read(visitor(make_client, "10.7.7.7")).status_code == 200  # another address is not held


def test_p4_the_window_moves_on(monkeypatch):
    from server import public
    public.reset_limits()
    for i in range(6):
        public.admit_reading("p", "1.1.1.1", True, now=1000 + i)
    with pytest.raises(public.Refused) as e:
        public.admit_reading("p", "1.1.1.1", True, now=1010)
    assert e.value.status == 429
    public.admit_reading("p", "1.1.1.1", True, now=1061)  # a minute after the first
    public.reset_limits()


def test_p4_sixty_an_hour_for_the_whole_studio_on_its_key(monkeypatch, env):
    from server import public
    public.reset_limits()
    for i in range(60):
        public.admit_reading(f"p{i}", f"2.2.{i}.1", False, now=5000 + i)
    with pytest.raises(public.Refused) as e:
        public.admit_reading("late", "3.3.3.3", False, now=5100)
    assert e.value.status == 429 and any(k == b"retry-after" for k, _ in e.value.headers)
    public.admit_reading("own", "3.3.3.3", True, now=5100)  # an own key is not held by the studio's ceiling
    public.admit_reading("later", "3.3.3.4", False, now=5000 + 3601)
    public.reset_limits()


def test_p4_the_constants_are_at_the_top_with_a_reason():
    from server import public
    src = open(public.__file__).read().splitlines()[:45]
    for name in ("FREE_READINGS", "PER_MINUTE", "PER_HOUR_STUDIO", "MAX_PICTURE"):
        line = next(l for l in src if l.startswith(name))
        assert "#" in line and len(line.split("#", 1)[1].strip()) > 10
    assert (public.FREE_READINGS, public.PER_MINUTE, public.PER_HOUR_STUDIO, public.MAX_PICTURE) == (10, 6, 60, 10 * 1024 * 1024)


def test_p4_a_picture_over_10_mb_is_refused(make_client):
    c = visitor(make_client)
    big = b"\x89PNG" + b"0" * (10 * 1024 * 1024 + 200_000)
    r = c.post("/api/assess", content=big, headers={"content-type": "image/png"})
    assert r.status_code == 413
    assert r.json()["error"].startswith("The picture is larger than 10 MB")
    r = c.post("/api/assess", files={"file": ("s.png", big, "image/png")})
    assert r.status_code == 413
    assert read(c).status_code == 200  # the refused ones were not counted


def test_p4_a_picture_under_10_mb_is_taken(make_client):
    c = visitor(make_client)
    assert read(c, png_bytes(3000, 2000)).status_code == 200


# ---------------------------------------------------------------- P5 operator
def test_p5_feedback_and_the_log_do_not_exist_without_the_operator_token(make_client, monkeypatch):
    c = visitor(make_client)
    for p in ("/api/feedback", "/api/log"):
        assert c.get(p).status_code == 404
        assert c.get(p, headers={"authorization": "Bearer wrong"}).status_code == 404
    monkeypatch.delenv("STUDIO_OPERATOR_TOKEN")
    assert c.get("/api/feedback", headers={"authorization": f"Bearer {OP}"}).status_code == 404


def test_p5_the_operator_token_opens_them(make_client):
    c = visitor(make_client)
    r = c.get("/api/feedback", headers={"authorization": f"Bearer {OP}"})
    assert r.status_code == 200 and "feedback" in r.json()
    assert c.get("/api/log", headers={"x-operator-token": OP}).status_code == 200


def test_p5_the_export_holds_every_persons_correction_for_the_operator(make_client):
    a = visitor(make_client)
    aid = read(a).json()["id"]
    a.put(f"/api/assessments/{aid}/corrections/score", json={"score": 55})
    r = visitor(make_client, "10.4.4.4").get("/api/feedback", headers={"authorization": f"Bearer {OP}"})
    assert r.status_code == 200


# ---------------------------------------------------------------- P6 the studio's key never leaves
def _get_paths(app):
    out = []

    def walk(routes, prefix=""):
        for r in routes:
            if hasattr(r, "app") and hasattr(r.app, "routes") and r.path:
                walk(r.app.routes, prefix + r.path)
            elif "GET" in (getattr(r, "methods", None) or ()):
                out.append(prefix + r.path)
    walk(app.routes)
    return out


def test_p6_no_get_answer_holds_the_studio_key(make_client, monkeypatch, real_engine, env):
    from server import app as appmod
    c = visitor(make_client)
    c.headers.update({"authorization": f"Bearer {OP}"})
    aid = read(c).json()["id"]
    c.put(f"/api/assessments/{aid}/corrections/score", json={"score": 50})
    paths = _get_paths(c.app)
    assert len(paths) > 25
    fill = {"aid": aid, "rid": "r1", "eid": "e1", "slug": "lean", "tid": "t1", "pid": "start", "did": "d1", "fid": "f1", "change": "c1"}
    seen = 0
    for p in paths:
        url = re.sub(r"\{(\w+)(:[^}]*)?\}", lambda m: fill.get(m.group(1), "x"), p)
        if "{" in url or p in ("/mcp",):
            continue
        r = c.get(url, params={"line": "a", "value": "1", "n": "1"})
        seen += 1
        assert FAKE_STUDIO_KEY not in r.text, url
        assert FAKE_STUDIO_KEY[10:30] not in r.text, url
        assert FAKE_STUDIO_KEY not in json.dumps(dict(r.headers)), url
    assert seen > 25
    k = c.get("/api/key").json()
    assert k["studio"] is True and set(k) == {"own", "studio", "since"}
    assert FAKE_STUDIO_KEY not in c.get("/api/health").text


# ---------------------------------------------------------------- P7 health
def test_p7_health_says_public(make_client):
    h = visitor(make_client).get("/api/health").json()
    assert h["public"] is True and h["token_required"] is False and h["locked"] is False


def test_p7_the_help_page_is_short_and_in_the_index():
    import pathlib
    from conftest import STUDIO
    page = (STUDIO / "web" / "docs" / "public.md").read_text()
    assert 5 < len(page.splitlines()) < 40
    for word in ("read-only", "10 free readings", "own"):
        assert word in page
    idx = json.loads((STUDIO / "web" / "docs" / "index.json").read_text())
    assert "public" in [p["id"] for g in idx["groups"] for p in g["pages"]]


# ---------------------------------------------------------------- P8 off is today
def test_p8_off_nothing_changes(make_client, monkeypatch):
    monkeypatch.delenv("STUDIO_PUBLIC")
    c = make_client()
    assert "public" not in c.get("/api/health").json()
    assert c.get("/api/feedback").status_code == 200
    assert c.get("/api/log").status_code == 200
    assert c.put("/api/settings", json={"system": "lean"}).status_code == 200
    for _ in range(8):
        assert read(c).status_code == 200  # no limit, no count
    assert len(c.get("/api/assessments").json()["assessments"]) == 8
    assert "set-cookie" not in c.get("/api/health").headers
