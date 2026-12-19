import asyncio
import base64
import json
import socket
import threading
import time

import httpx
import pytest

from conftest import png_bytes


def nd(resp):
    return [json.loads(l) for l in resp.text.splitlines() if l.strip()]


# ---------------------------------------------------------------- B: real examples of each rule
ITEM = {"id": "ex1", "v": "broken", "p": 0.9, "pic": "/api/examples/ex1.jpg", "size": [1400, 900], "product": "Acme", "maker": "Acme Inc", "source": "Library",
        "page": "https://example.com/p", "device": "desktop", "where": [[0.1, 0.1, 0.4, 0.2]], "names": ["table-1"], "seen": "Gap is 4 px."}


class FakeExamples:
    is_demo = False

    def __init__(self):
        self.calls = []

    def for_rule(self, rid, v=None, limit=12, offset=0):
        self.calls.append((rid, v, limit, offset))
        return {"kept": 3, "broken": 5, "items": [ITEM]}

    def counts(self):
        return {"COPY-4": {"kept": 3, "broken": 5}}


def test_examples_answer_zeros_until_the_package_exists(client):
    r = client.get("/api/rules/COPY-4/examples").json()
    assert r == {"kept": 0, "broken": 0, "items": []}
    cards = client.get("/api/rules").json()["rules"]
    assert all(c["examples"] == {"kept": 0, "broken": 0} for c in cards)


def test_examples_route_card_counts_and_refusals(client, monkeypatch):
    from server import ports
    fe = FakeExamples()
    monkeypatch.setattr(ports, "examples", lambda: fe)
    r = client.get("/api/rules/COPY-4/examples?v=broken&limit=7&offset=2").json()
    assert r["kept"] == 3 and r["broken"] == 5 and r["items"] == [ITEM]
    assert fe.calls[-1] == ("COPY-4", "broken", 7, 2)
    cards = {c["id"]: c for c in client.get("/api/rules").json()["rules"]}
    assert cards["COPY-4"]["examples"] == {"kept": 3, "broken": 5} and cards["A11Y-1"]["examples"] == {"kept": 0, "broken": 0}
    assert client.get("/api/rules/COPY-4/examples?v=maybe").status_code == 400
    assert client.get("/api/rules/NOPE-9/examples").status_code == 404


def test_example_pictures_only_for_ids_of_the_index(client, env):
    d = env / "data" / "examples"
    (d / "pic").mkdir(parents=True)
    (d / "pic" / "ex1.jpg").write_bytes(b"\xff\xd8\xff\xe0jpg")
    (d / "pic" / "ex2.jpg").write_bytes(b"\xff\xd8\xff\xe0jpg")
    (d / "index.json").write_text(json.dumps({"items": [{"id": "ex1"}]}))
    assert client.get("/api/examples/ex1.jpg").status_code == 200
    assert client.get("/api/examples/ex2.jpg").status_code == 404  # a file on disk, not in the index
    assert client.get("/api/examples/..%2f..%2findex.jpg").status_code == 404
    assert client.get("/api/examples/nope.jpg").status_code == 404
    (d / "index.json").write_text(json.dumps(["ex2"]))  # an index may be a plain list of ids
    assert client.get("/api/examples/ex2.jpg").status_code == 200


def test_mcp_rule_examples(monkeypatch):
    from mcp.shared.memory import create_connected_server_and_client_session
    from server import ports
    from server.mcp import build_server
    fe = FakeExamples()
    monkeypatch.setattr(ports, "examples", lambda: fe)

    async def go():
        async with create_connected_server_and_client_session(build_server()._mcp_server) as s:
            names = {t.name for t in (await s.list_tools()).tools}
            assert "rule_examples" in names
            r = await s.call_tool("rule_examples", {"id": "COPY-4", "v": "kept", "limit": 3})
            assert r.structuredContent["items"] == [ITEM] and fe.calls[-1] == ("COPY-4", "kept", 3, 0)
            assert "error" in (await s.call_tool("rule_examples", {"id": "NOPE-9"})).structuredContent
    asyncio.run(go())


# ---------------------------------------------------------------- C: a rule checked while it is written
def test_draft_streams_the_five_lines(client):
    r = client.post("/api/rules/draft", json={"drafts": [{"rule": "Targets are at least 16 px apart."}]})
    assert r.headers["content-type"].startswith("application/x-ndjson")
    ev = nd(r)
    assert [next(iter(e)) for e in ev] == ["limits", "measures", "near", "lean", "done"]
    assert "seconds" in ev[-1]["done"]


def test_draft_refusals(client):
    for body in ({}, {"drafts": []}, {"drafts": "x"}, {"drafts": [1]}, {"drafts": [{}] * 21}):
        assert client.post("/api/rules/draft", json=body).status_code == 400


def test_check_save_and_change_take_a_list_of_drafts(client, monkeypatch):
    from server import fake
    seen = []
    monkeypatch.setattr(fake.rules, "check", lambda d, emit=lambda e: None: (seen.append(("check", d)), {"ok": True, "written": []})[1])
    monkeypatch.setattr(fake.rules, "save", lambda d, emit=lambda e: None: (seen.append(("save", d)), {"saved": True, "written": ["NEW-1", "NAV-14"]})[1])
    drafts = [{"id": "x", "rule": "A"}, {"id": "NAV-14", "rule": "B"}]
    ev = nd(client.post("/api/rules/check", json={"drafts": drafts}))
    assert ev[-1]["done"]["ok"] is True and seen[-1] == ("check", {"drafts": drafts})
    ev = nd(client.post("/api/rules", json={"drafts": drafts}))
    assert ev[-1]["done"]["written"] == ["NEW-1", "NAV-14"]
    assert seen[-1][1]["drafts"][0]["id"] is None and seen[-1][1]["drafts"][1] == drafts[1]  # the first is new, the others as sent
    nd(client.put("/api/rules/COPY-4", json={"drafts": drafts}))
    assert seen[-1][1]["drafts"][0]["id"] == "COPY-4"
    nd(client.put("/api/rules/COPY-4", json={"title": "t"}))  # one draft works as before
    assert seen[-1][1] == {"title": "t", "id": "COPY-4"}
    assert client.post("/api/rules/check", json={"drafts": []}).status_code == 400
    assert client.put("/api/rules/NOPE-1", json={"drafts": drafts}).status_code == 404


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def live(env):
    import uvicorn
    from server.app import build_app
    port = free_port()
    server = uvicorn.Server(uvicorn.Config(build_app(), host="127.0.0.1", port=port, log_level="warning"))
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    for _ in range(100):
        if server.started:
            break
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    t.join(5)


@pytest.mark.parametrize("with_cancel", [False, True])
def test_a_newer_call_of_the_page_stops_the_older_work(live, monkeypatch, with_cancel):
    from server import ports
    emitted = []

    def slow(drafts, emit=lambda e: None, **kw):
        tag = drafts[0]["rule"]
        for i in range(200):
            if kw.get("cancel") is not None and kw["cancel"].is_set():
                return {"seconds": 0.0}
            emit({"limits": [{"i": i}]})
            emitted.append((tag, i))
            time.sleep(0.02)
        return {"seconds": 4.0}

    if with_cancel:
        monkeypatch.setattr(ports, "draft_fn", lambda: slow)
    else:
        monkeypatch.setattr(ports, "draft_fn", lambda: lambda drafts, emit: slow(drafts, emit))
    with httpx.Client(timeout=10) as c:
        with c.stream("POST", live + "/api/rules/draft", json={"drafts": [{"rule": "old"}]}) as r:
            first = next(r.iter_lines())  # the page has its first line, then it aborts the request
            assert json.loads(first) == {"limits": [{"i": 0}]}
        # the page asks again for the newer text
        r2 = c.post(live + "/api/rules/draft", json={"drafts": [{"rule": "new"}]})
        assert r2.status_code == 200 and json.loads(r2.text.splitlines()[-1]) == {"done": {"seconds": 4.0}}
    time.sleep(0.3)
    old = [i for t, i in emitted if t == "old"]
    n = len(old)
    time.sleep(0.4)
    assert len([1 for t, i in emitted if t == "old"]) == n, "the older work went on after its page left"
    assert n < 30, f"the older work ran {n} steps"


# ---------------------------------------------------------------- D: the first page
def test_walk_and_library_screens(client, env):
    assert client.get("/api/examples/walk").json() == {"items": []}  # no library
    d = env / "data" / "examples"
    (d / "read").mkdir(parents=True)
    (d / "pic").mkdir()
    item = {"id": "x1", "pic": "/api/examples/x1.jpg", "size": [1400, 900], "product": "Acme", "screen": "Table", "score": 68,
            "boxes": [{"name": "table-1", "box": [0, 0, 1, 1]}], "changes": [{"title": "t", "rule": "A-1", "points": 2.5, "where": [[0, 0, 1, 1]]}], "good": []}
    (d / "walk.json").write_text(json.dumps({"items": [item]}))
    assert client.get("/api/examples/walk").json() == {"items": [item]}
    (d / "walk.json").write_text(json.dumps([item]))  # a plain list works too
    assert client.get("/api/examples/walk").json() == {"items": [item]}
    (d / "read" / "x1.json").write_text(json.dumps({"id": "x1", "meta": {}, "assessment": {"id": "1217-1", "score": 68, "frames": [], "improvements": []}}))
    (d / "pic" / "x1.jpg").write_bytes(b"\xff\xd8\xff\xe0jpg")
    (d / "index.json").write_text(json.dumps({"rules": {}, "pictures": {"x1": {"product": "Acme"}}}))
    a = client.get("/api/examples/x1").json()
    assert a["score"] == 68 and a["example"] == "x1" and a["readonly"] is True and a["pic"] == "/api/examples/x1.jpg"
    r = client.get("/api/examples/x1.jpg")
    assert r.status_code == 200 and "max-age=86400" in r.headers["cache-control"]  # the browser may keep it for a day
    assert client.get("/api/examples/nope").status_code == 404
    assert client.get("/api/examples/..%2findex").status_code == 404
    assert client.get("/api/examples/x2.jpg").status_code == 404


def test_whatif_route(client, monkeypatch):
    from server import ports
    fe = FakeExamples()
    fe.whatif = lambda rid, vid, n, limit=None: (_ for _ in ()).throw(KeyError(vid)) if vid == "bad" else {"rule": rid, "value": vid, "n": n, "now": 8, "kept": 251, "broken": 10, "moved": [], "limit": limit}
    monkeypatch.setattr(ports, "examples", lambda: fe)
    r = client.get("/api/rules/COPY-4/examples/whatif?value=gap&n=12&limit=5").json()
    assert r["n"] == 12 and r["kept"] == 251 and r["limit"] == 5
    assert client.get("/api/rules/COPY-4/examples/whatif?value=bad&n=1").status_code == 404
    assert client.get("/api/rules/NOPE-9/examples/whatif?value=gap&n=1").status_code == 404
    assert client.get("/api/rules/COPY-4/examples/whatif?value=gap&n=abc").status_code == 400
    assert client.get("/api/rules/COPY-4/examples/whatif?value=gap&n=nan").status_code == 400
