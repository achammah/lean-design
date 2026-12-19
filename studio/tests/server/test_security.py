import pytest

TOKEN = "tok-abcdefghijklmnop"
BEARER = {"Authorization": f"Bearer {TOKEN}"}


def test_foreign_origin_refused(client):
    r = client.get("/api/assessments", headers={"Origin": "https://evil.example"})
    assert r.status_code == 403 and "another site" in r.json()["error"]
    r = client.post("/api/assess", content=b"x", headers={"Origin": "http://127.0.0.1:9999"})  # another local page is foreign too
    assert r.status_code == 403
    assert client.get("/api/health", headers={"Origin": "http://127.0.0.1:8620"}).status_code == 200  # the studio's own page
    assert client.get("/api/health", headers={"Origin": "null"}).status_code == 403


def test_dns_rebinding_host_refused(client):
    for host in ("evil.example", "evil.example:8620", "127.0.0.1.evil.example", "10.0.0.5:8620"):
        assert client.get("/api/health", headers={"Host": host}).status_code == 403, host
    assert client.get("/api/health", headers={"Host": "localhost:8620"}).status_code == 200
    assert client.get("/api/health", headers={"Host": "[::1]:8620"}).status_code == 200


def test_host_check_covers_mcp_and_static(client):
    assert client.post("/mcp", headers={"Host": "evil.example"}, json={}).status_code == 403
    assert client.get("/", headers={"Host": "evil.example"}).status_code == 403


def test_token_mode(make_client, monkeypatch, png):
    monkeypatch.setenv("LEAN_TOKEN", TOKEN)
    c = make_client()
    assert c.get("/api/assessments").status_code == 401
    assert c.get("/api/assessments", headers={"Authorization": "Bearer wrong"}).status_code == 401
    assert c.get("/api/assessments", headers={"Authorization": TOKEN}).status_code == 401
    r = c.get("/api/assessments", headers=BEARER)
    assert r.status_code == 200
    assert c.post("/api/assess", content=png).status_code == 401
    assert c.post("/api/assess", content=png, headers=BEARER).status_code == 200
    assert c.post("/mcp", json={}).status_code == 401
    h = c.get("/api/health").json()  # open, so a container health check works
    assert h["token_required"] is True and TOKEN not in str(h)
    # a deployed studio answers on its own domain
    assert c.get("/api/assessments", headers={**BEARER, "Host": "studio.example.com"}).status_code == 200


def test_token_never_in_a_log(make_client, monkeypatch, caplog, png):
    monkeypatch.setenv("LEAN_TOKEN", TOKEN)
    c = make_client()
    import logging
    with caplog.at_level(logging.DEBUG):
        c.get("/api/assessments", headers=BEARER)
        c.get("/api/assessments", headers={"Authorization": "Bearer nope-nope-nope"})
        logging.getLogger("server").warning("call with %s and key=%s", f"Bearer {TOKEN}", "AIzaSyZZZZZZZZZZZZZZZZZZZZZZZZZZZZ")
    from server.secrets import redact
    assert TOKEN not in redact(f"x {TOKEN} y")
    assert "AIzaSyZZZ" not in redact("failed key=AIzaSyZZZZZZZZZZZZZZZZZZZZZZZZZZZZ")
    assert all(TOKEN not in rec.getMessage() and "AIzaSyZZZ" not in rec.getMessage() for rec in caplog.records)
