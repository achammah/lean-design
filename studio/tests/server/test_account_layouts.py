"""Layouts per account. The in-memory stand-in of accountdb is the store; a small middleware sets the account."""
import pytest

LINE = "r(icon, c(title!, body), button)"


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


@pytest.fixture(autouse=True)
def fresh_store():
    from server import accountdb
    accountdb._memory.clear()
    yield
    accountdb._memory.clear()


@pytest.fixture
def make(make_client, monkeypatch):
    from fastapi.testclient import TestClient
    from server.app import build_app
    made = []

    def go(user=None):
        app = build_app()
        app.add_middleware(AsUser)
        c = TestClient(app, base_url="http://127.0.0.1:8620")
        c.__enter__()
        made.append(c)
        if user:
            c.headers.update({"x-test-user": user})
        return c
    yield go
    for c in made:
        c.__exit__(None, None, None)


def files(root):
    return sorted(str(p.relative_to(root)) for p in root.rglob("*") if p.is_file())


def mk(c, name="Mine", slug=None, extends=None):
    return c.post("/api/systems", json={"name": name, "slug": slug, "extends": extends})


def add(c, slug="mine", name="Row", level="molecule"):
    return c.post(f"/api/systems/{slug}/types", json={"name": name, "level": level, "line": LINE})


def test_l1_signed_in_create_system_and_layout_live_in_accountdb_not_on_disk(make, env):
    from server import accountdb
    c = make("ann")
    before = files(env)
    assert mk(c).status_code == 201
    r = add(c)
    assert r.status_code == 201
    mem = accountdb._memory["ann"]
    assert ("system", "mine") in mem and ("layout", "mine/row") in mem
    assert mem[("layout", "mine/row")]["line"] == LINE and "svg" not in mem[("layout", "mine/row")]
    after = [f for f in files(env) if f not in before]
    assert not [f for f in after if f.startswith("data/systems")], after


def test_l2_layouts_list_has_the_shape_of_a_disk_layout(make, client):
    d = client  # nobody signed in: disk
    assert mk(d).status_code == 201 and add(d).status_code == 201
    disk = d.get("/api/systems/mine/types").json()
    c = make("ann")
    assert mk(c).status_code == 201 and add(c).status_code == 201
    mine = c.get("/api/systems/mine/types").json()
    assert set(mine) == set(disk) and mine["total"] == disk["total"] == 1
    a, b = mine["types"][0], disk["types"][0]
    assert set(a) == set(b)
    assert a["svg"] and a["svg"] == b["svg"] and a["system"] == "mine" and a["line"] == LINE
    assert c.get("/api/systems/mine").json() == d.get("/api/systems/mine").json()
    assert [s["slug"] for s in c.get("/api/systems").json()["systems"]] == ["lean", "mine"]


def test_l3_change_then_delete_the_layout(make):
    from server import accountdb
    c = make("ann")
    mk(c)
    add(c)
    r = c.put("/api/systems/mine/types/row", json={"name": "Row two"})
    assert r.status_code == 200 and r.json()["name"] == "Row two"
    assert accountdb._memory["ann"][("layout", "mine/row")]["name"] == "Row two"
    r = c.delete("/api/systems/mine/types/row")
    assert r.status_code == 200 and r.json() == {"deleted": "row"}
    assert ("layout", "mine/row") not in accountdb._memory["ann"]
    assert c.delete("/api/systems/mine/types/row").status_code == 404
    assert c.get("/api/systems/mine/types").json()["total"] == 0


def test_l4_a_second_person_sees_nothing_of_the_first(make):
    a, b = make("ann"), make("bob")
    mk(a)
    add(a)
    assert [s["slug"] for s in b.get("/api/systems").json()["systems"]] == ["lean"]
    assert b.get("/api/systems/mine").status_code == 404
    assert b.get("/api/systems/mine/types").status_code == 404
    assert add(b).status_code == 404
    assert b.put("/api/systems/mine/types/row", json={"name": "x"}).status_code == 404
    assert b.delete("/api/systems/mine/types/row").status_code == 404
    assert a.get("/api/systems/mine/types").json()["total"] == 1


def test_l5_the_built_in_system_refuses_a_write_even_signed_in(make):
    c = make("ann")
    assert add(c, "lean").status_code == 403
    assert c.put("/api/systems/lean/types/button", json={"name": "x"}).status_code == 403
    assert c.delete("/api/systems/lean/types/button").status_code == 403
    assert mk(c, "Lean", slug="lean").status_code == 409
    assert c.get("/api/systems/lean/types").status_code == 200


def test_l6_public_mode_visitor_refused_signed_in_passes(make, monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    from server import public
    public.reset_limits()
    v = make()
    monkeypatch.delenv("NEON_AUTH_BASE_URL", raising=False)
    r = mk(v)
    assert r.status_code == 403 and r.json() == {"error": "This studio is read-only for visitors."}
    assert v.get("/api/systems/lean/types").status_code == 200  # visitors still read the built-in layouts
    c = make("ann")
    assert mk(c).status_code == 201
    assert add(c).status_code == 201
    assert c.put("/api/systems/mine/types/row", json={"name": "Two"}).status_code == 200
    assert c.delete("/api/systems/mine/types/row").status_code == 200
    assert c.put("/api/settings", json={"system": "lean"}).status_code == 403  # other writes stay shut
    public.reset_limits()


def test_l7_nobody_signed_in_switch_off_stays_on_disk(make, env):
    from server import accountdb
    c = make()
    assert mk(c).status_code == 201 and add(c).status_code == 201
    assert any(f.startswith("data/systems") for f in files(env))
    assert accountdb._memory == {}


def test_l8_routes_call_accountdb_off_the_event_loop(make, monkeypatch):
    import threading
    from server import accountdb
    seen = []
    for name in ("get", "list", "put", "delete"):
        real = getattr(accountdb, name)

        def wrap(*a, _real=real, **k):
            seen.append(threading.current_thread())
            return _real(*a, **k)
        monkeypatch.setattr(accountdb, name, wrap)
    c = make("ann")
    mk(c)
    add(c)
    c.get("/api/systems")
    c.get("/api/systems/mine")
    c.get("/api/systems/mine/types")
    c.put("/api/systems/mine/types/row", json={"name": "Two"})
    c.delete("/api/systems/mine/types/row")
    assert len(seen) >= 10
    # asyncio.to_thread runs its work in the loop's executor, whose threads are named asyncio_N; the loop's own thread has another name
    on_loop = {t.name for t in seen if not t.name.startswith("asyncio_")}
    assert not on_loop, on_loop
