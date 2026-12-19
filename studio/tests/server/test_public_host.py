"""Public mode on a hosting platform: the platform probes the app under its own internal Host name.
The page and the health answer hold nothing private, so they answer under any name; every other call keeps the list of
allowed names (LEAN_ALLOWED_HOSTS). Outside public mode nothing changes: an unknown name gets nothing."""
import pytest

PROBE = {"host": "10.42.0.17:8080"}  # the kind of name a platform's health probe calls the container by
PUBLIC_NAME = {"host": "design.example.test"}
REFUSAL = {"error": "This studio answers only on 127.0.0.1 or localhost. The Host name of this call is not allowed."}


@pytest.fixture(autouse=True)
def public_env(monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    monkeypatch.setenv("LEAN_ALLOWED_HOSTS", "design.example.test")
    monkeypatch.delenv("LEAN_TOKEN", raising=False)
    monkeypatch.delenv("NEON_AUTH_BASE_URL", raising=False)
    from server import public
    public.reset_limits()
    yield
    public.reset_limits()


def test_h1_the_page_answers_a_probe_under_an_unknown_host_name(make_client):
    r = make_client().get("/", headers=PROBE)
    assert r.status_code == 200


def test_h2_the_health_answer_is_open_under_an_unknown_host_name(make_client):
    r = make_client().get("/api/health", headers=PROBE)
    assert r.status_code == 200 and "engine" in r.json()


def test_h3_an_api_read_under_an_unknown_host_name_is_refused(make_client):
    r = make_client().get("/api/assessments", headers=PROBE)
    assert r.status_code == 403 and r.json() == REFUSAL


def test_h4_a_call_that_changes_things_under_an_unknown_host_name_is_refused(make_client):
    c = make_client()
    for method, path in (("POST", "/"), ("POST", "/api/assess"), ("POST", "/api/health"), ("GET", "/mcp")):
        r = c.request(method, path, headers=PROBE)
        assert r.status_code == 403 and r.json() == REFUSAL, (method, path)


def test_h5_the_allowed_public_name_reaches_the_page_and_the_api(make_client):
    c = make_client()
    assert c.get("/", headers=PUBLIC_NAME).status_code == 200
    assert c.get("/api/assessments", headers=PUBLIC_NAME).status_code == 200


def test_h6_outside_public_mode_an_unknown_host_name_gets_nothing(make_client, monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "0")
    c = make_client()
    for path in ("/", "/api/health"):
        r = c.get(path, headers=PROBE)
        assert r.status_code == 403 and r.json() == REFUSAL, path


# ---- the visitor's address behind an edge that writes its own header (the limits per address depend on it)
def _addr(headers, client=("10.0.132.128", 4000)):
    from server import public
    return public.caller_address({"client": client}, headers)


def test_h7_the_named_edge_header_gives_the_visitors_address(monkeypatch):
    monkeypatch.setenv("STUDIO_CLIENT_ADDRESS_HEADER", "CF-Connecting-IP")
    assert _addr({"cf-connecting-ip": "203.0.113.7", "x-forwarded-for": "10.0.36.2"}) == "203.0.113.7"
    assert _addr({"cf-connecting-ip": "2001:db8::1", "x-forwarded-for": "10.0.36.2"}) == "2001:db8::1"


def test_h8_a_value_that_is_no_address_is_not_taken(monkeypatch):
    monkeypatch.setenv("STUDIO_CLIENT_ADDRESS_HEADER", "cf-connecting-ip")
    assert _addr({"cf-connecting-ip": "203.0.113.7, 198.51.100.1", "x-forwarded-for": "10.0.36.2"}) == "10.0.36.2"  # falls back to the proxy header (STUDIO_TRUST_PROXY=1 here)
    assert _addr({"cf-connecting-ip": "not an address"}) == "10.0.132.128"
    assert _addr({}) == "10.0.132.128"


def test_h9_without_the_setting_a_caller_cannot_name_their_own_address(monkeypatch):
    monkeypatch.delenv("STUDIO_CLIENT_ADDRESS_HEADER", raising=False)
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "0")
    assert _addr({"cf-connecting-ip": "203.0.113.7"}) == "10.0.132.128"
