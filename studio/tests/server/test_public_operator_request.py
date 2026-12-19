"""GET /api/operator/request: the operator sees which address headers the app really receives. Public mode only, operator token only.
All values here are made up."""
import pytest

OP = "operator-secret-for-tests"
PATH = "/api/operator/request"
SECRETS = {
    "authorization": "Bearer made-up-bearer-value",
    "cookie": "sid=made-up-cookie-value",
    "x-operator-token": OP,
    "x-api-token": "made-up-token-value",
    "x-goog-api-key": "made-up-key-value",
    "x-client-secret": "made-up-secret-value",
    "x-oauth-author": "made-up-auth-value",
}


@pytest.fixture(autouse=True)
def public_env(monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", OP)
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    monkeypatch.delenv("STUDIO_CLIENT_ADDRESS_HEADER", raising=False)
    monkeypatch.setenv("LEAN_ALLOWED_HOSTS", "design.example.test")
    from server import public
    public.reset_limits()
    yield
    public.reset_limits()


def test_o1_without_the_operator_token_it_does_not_exist(make_client, monkeypatch):
    c = make_client()
    assert c.get(PATH).status_code == 404
    assert c.get(PATH, headers={"authorization": "Bearer wrong"}).status_code == 404
    assert c.get(PATH, headers={"x-operator-token": "wrong"}).status_code == 404
    assert c.get(PATH).json() == c.get("/api/log").json()  # the same answer as the other operator paths
    monkeypatch.delenv("STUDIO_OPERATOR_TOKEN")
    assert c.get(PATH, headers={"authorization": f"Bearer {OP}"}).status_code == 404


def test_o2_with_the_token_it_answers_the_headers(make_client):
    c = make_client()
    r = c.get(PATH, headers={
        "authorization": f"Bearer {OP}", "host": "design.example.test", "x-forwarded-for": "198.51.100.7, 203.0.113.9",
        "x-forwarded-host": "design.example.test", "x-forwarded-proto": "https", "x-real-ip": "198.51.100.8",
        "forwarded": "for=198.51.100.9", "via": "2.0 Caddy", "cf-connecting-ip": "192.0.2.55", "true-client-ip": "192.0.2.56",
        "cf-ray": "made-up-ray"})
    assert r.status_code == 200 and r.headers["content-type"].startswith("application/json")
    j = r.json()
    assert set(j) == {"names", "address_headers", "peer", "caller_address", "address_believed", "public"}
    assert j["names"] == sorted(j["names"]) and all(n == n.lower() for n in j["names"]) and "cf-ray" in j["names"]
    ah = j["address_headers"]
    assert set(ah) == {"host", "x-forwarded-for", "x-forwarded-host", "x-forwarded-proto", "x-real-ip", "forwarded", "via",
                       "cf-connecting-ip", "true-client-ip", "cf-ray"}
    assert ah["host"] == "design.example.test" and ah["x-forwarded-for"] == "198.51.100.7, 203.0.113.9"
    assert ah["x-forwarded-host"] == "design.example.test" and ah["x-forwarded-proto"] == "https"
    assert ah["x-real-ip"] == "198.51.100.8" and ah["forwarded"] == "for=198.51.100.9" and ah["via"] == "2.0 Caddy"
    assert ah["cf-connecting-ip"] == "192.0.2.55" and ah["true-client-ip"] == "192.0.2.56"
    assert ah["cf-ray"] is True and "made-up-ray" not in r.text
    assert isinstance(j["peer"], str) and j["peer"]
    assert j["caller_address"] == "203.0.113.9"  # STUDIO_TRUST_PROXY=1: the last x-forwarded-for entry
    assert j["public"] is True


def test_o2b_absent_headers_are_null_and_cf_ray_false(make_client):
    j = make_client().get(PATH, headers={"authorization": f"Bearer {OP}"}).json()
    assert j["address_headers"]["via"] is None and j["address_headers"]["cf-ray"] is False


def test_o3_no_secret_value_is_in_the_answer(make_client):
    r = make_client().get(PATH, headers={**SECRETS, "authorization": f"Bearer {OP}"})
    assert r.status_code == 200
    for name, value in {**SECRETS, "authorization": f"Bearer {OP}"}.items():
        assert value not in r.text, name
    assert OP not in r.text and "made-up" not in r.text


def test_o4_it_counts_as_no_reading(make_client):
    from server import public
    c = make_client()
    for _ in range(public.PER_MINUTE + 3):
        assert c.get(PATH, headers={"authorization": f"Bearer {OP}", "x-forwarded-for": "10.9.9.9"}).status_code == 200
    assert public.used("nobody", public._addr_hash("10.9.9.9")) == 0
    assert not public._minute


def test_o5_outside_public_mode_it_does_not_exist(make_client, monkeypatch):
    monkeypatch.delenv("STUDIO_PUBLIC")
    r = make_client().get(PATH, headers={"authorization": f"Bearer {OP}"})
    assert r.status_code == 404
