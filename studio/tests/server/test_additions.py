import asyncio
import base64
import json

from conftest import png_bytes

TOKEN = "tok-abcdefghijklmnop"


def test_points_add_up_to_100(client, png):
    a = client.post("/api/assess", content=png).json()
    assert abs(a["score"] + sum(i["points"] for i in a["improvements"]) - 100) <= 0.5
    pts = [i["points"] for i in a["improvements"]]
    assert pts == sorted(pts, reverse=True)
    assert all("svg" in f for f in a["frames"]) and "svg" in a["screen"] and "svg" in a["frame"] and "svg" in a["arrangement"]


def test_types_have_svg_count_paging_search_and_levels(client):
    r = client.get("/api/systems/lean/types?limit=5").json()
    assert r["total"] > 100 and len(r["types"]) == 5
    t = r["types"][0]
    assert t["svg"].startswith("<svg") and isinstance(t["count"], int)
    page2 = client.get("/api/systems/lean/types?limit=5&offset=5").json()["types"]
    assert [x["id"] for x in page2] != [x["id"] for x in r["types"]]
    q = client.get("/api/systems/lean/types?q=stat&limit=50").json()
    assert 0 < q["total"] < r["total"] and all("stat" in (x["name"] + x["id"] + x["kind"] + x["note"]).lower() for x in q["types"])
    only = client.get("/api/systems/lean/types?level=atom&limit=1000").json()
    assert only["total"] == len(only["types"]) and all(x["level"] == "atom" for x in only["types"])
    info = client.get("/api/systems/lean").json()
    assert [l["level"] for l in info["levels"]] == ["atom", "molecule", "organism", "template", "page"]
    assert sum(l["count"] for l in info["levels"]) == info["total"] == r["total"]
    assert client.get("/api/systems/ghost").status_code == 404
    client.post("/api/systems", json={"name": "Mine"})
    mine = client.post("/api/systems/mine/types", json={"name": "Row", "level": "atom", "line": "r(a, b)"}).json()
    assert mine["svg"].startswith("<svg") and mine["count"] == 0
    got = client.get("/api/systems/mine/types").json()
    assert got["total"] == 1 and got["types"][0]["svg"] and got["types"][0]["count"] == 0


def test_scenes_mount_and_index(client):
    names = client.get("/scenes/index.json").json()
    assert "accessibility" in names and names == sorted(names)
    assert client.get("/scenes/accessibility.js").status_code == 200
    assert client.get("/scenes/accessibility.css").status_code == 200
    assert client.get("/scenes/nope.js").status_code == 404
    assert client.get("/scenes/../../etc/passwd").status_code in (404, 400)


def test_ignore_returns_points_to_the_score_and_back(client, png):
    a = client.post("/api/assess", content=png).json()
    first = a["improvements"][0]
    r = client.post(f"/api/assessments/{a['id']}/ignore", json={"improvement": first["id"], "on": True}).json()
    assert r["improvements"][0]["ignored"] is True and len(r["improvements"]) == len(a["improvements"])
    assert abs(r["score"] - (a["score"] + first["points"])) < 0.11
    assert client.get(f"/api/assessments/{a['id']}").json()["improvements"][0]["ignored"] is True
    assert client.get("/api/assessments").json()["assessments"][0]["score"] == r["score"]
    back = client.post(f"/api/assessments/{a['id']}/ignore", json={"improvement": first["id"], "on": False}).json()
    assert "ignored" not in back["improvements"][0] and abs(back["score"] - a["score"]) < 0.11
    assert client.post(f"/api/assessments/{a['id']}/ignore", json={"improvement": 999}).status_code == 404
    assert client.post(f"/api/assessments/{a['id']}/ignore", json={}).status_code == 400
    assert client.post("/api/assessments/nope/ignore", json={"improvement": 1}).status_code == 404


def test_after_names_the_previous_assessment(client, png):
    a = client.post("/api/assess", content=png).json()
    b = client.post(f"/api/assess?after={a['id']}", content=png).json()
    assert b["after"] == {"id": a["id"], "score": a["score"]}
    assert "after" not in a
    r = client.post("/api/assess?after=ghost", content=png)
    assert r.status_code == 404 and "ghost" in r.json()["error"]
    ev = [json.loads(l) for l in client.post(f"/api/assess?stream=1&after={a['id']}", content=png).text.splitlines()]
    assert ev[-1]["done"]["after"]["id"] == a["id"]


def test_mcp_says_ignored_and_after():
    from mcp.shared.memory import create_connected_server_and_client_session
    from server import service
    from server.mcp import build_server

    async def go():
        async with create_connected_server_and_client_session(build_server()._mcp_server) as s:
            b64 = base64.b64encode(png_bytes()).decode()
            a = (await s.call_tool("assess_screen", {"image_base64": b64})).structuredContent
            service.ignore(a["id"], 1, True)
            r = await s.call_tool("get_assessment", {"assessment_id": a["id"]})
            assert r.structuredContent["improvements"][0]["ignored"] is True
            assert "set aside" in r.content[0].text and "ignored" in r.content[0].text
            b = (await s.call_tool("assess_screen", {"image_base64": b64, "after": a["id"]})).structuredContent
            assert b["after"]["id"] == a["id"]
            t = await s.call_tool("list_types", {"limit": 3, "q": "stat"})
            assert t.structuredContent["total"] > 0 and len(t.structuredContent["types"]) <= 3

    asyncio.run(go())


def test_session_cookie_counts_as_the_bearer(make_client, monkeypatch):
    monkeypatch.setenv("LEAN_TOKEN", TOKEN)
    c = make_client()
    assert c.get("/api/health").json()["locked"] is True
    assert c.get("/api/assessments").status_code == 401
    r = c.post("/api/session", json={"token": "wrong"})
    assert r.status_code == 401 and TOKEN not in r.text
    r = c.post("/api/session", json={"token": TOKEN})
    assert r.status_code == 200
    sc = r.headers["set-cookie"].lower()
    assert "httponly" in sc and "samesite=strict" in sc and TOKEN not in r.headers["set-cookie"]
    assert c.get("/api/assessments").status_code == 200  # the cookie jar sends it
    # a page on another site that rides the cookie is refused for a call that changes things
    assert c.post("/api/assess", content=b"x", headers={"Origin": "https://evil.example"}).status_code == 403
    assert c.delete("/api/session").status_code == 200
    c.cookies.clear()
    assert c.get("/api/assessments").status_code == 401


def test_unlocked_health_and_session(client):
    assert client.get("/api/health").json()["locked"] is False
    assert client.post("/api/session", json={}).json() == {"ok": True, "locked": False}


def test_log_has_calls_of_programs_not_of_screens(client, png):
    a = client.post("/api/assess", content=png).json()
    client.get(f"/api/assessments/{a['id']}")
    client.get("/api/assessments", headers={"Sec-Fetch-Site": "same-origin"})  # the screens' own call
    client.get("/api/health")
    log = client.get("/api/log").json()
    calls = [(r["who"], r["call"]) for r in log["calls"]]
    assert ("api", "assess") in calls and ("api", "assessment") in calls
    assert ("api", "assessments") not in calls and all(c[1] not in ("health", "calls_log") for c in calls)
    row = next(r for r in log["calls"] if r["call"] == "assess")
    assert row["what"] == a["id"] and set(row) == {"n", "at", "who", "call", "what", "ms"}
    assert client.get(f"/api/log?after={log['n']}").json()["calls"] == []
    assert len(json.dumps(log)) < 5000 and "png" not in json.dumps(log).lower()


def test_log_has_mcp_calls():
    from mcp.shared.memory import create_connected_server_and_client_session
    from server import calllog
    from server.mcp import build_server

    async def go():
        n0 = calllog.latest()
        async with create_connected_server_and_client_session(build_server()._mcp_server) as s:
            a = (await s.call_tool("assess_screen", {"image_base64": base64.b64encode(png_bytes()).decode()})).structuredContent
        rows = calllog.since(n0)
        assert [(r["who"], r["call"], r["what"]) for r in rows] == [("mcp", "assess_screen", a["id"])]

    asyncio.run(go())


def test_rules_are_kept_in_memory_until_a_file_changes(client, tmp_path, monkeypatch):
    import time
    from server import service
    client.get("/api/rules")  # the first read may take seconds
    t0 = time.time()
    r = client.get("/api/rules")
    assert r.status_code == 200 and time.time() - t0 < 0.25
    t0 = time.time()
    client.get("/api/rules/COPY-4")
    first = time.time() - t0
    t0 = time.time()
    client.get("/api/rules/COPY-4")
    assert time.time() - t0 < 0.3 and first >= 0
    # a change of a file of the rules empties it
    calls = []
    real = service.ports.rules().list_rules
    monkeypatch.setattr(service.ports.rules(), "list_rules", lambda: (calls.append(1), real())[1])
    service.rules_list()
    n = len(calls)
    service.rules_list()
    assert len(calls) == n
    monkeypatch.setattr(service, "_rules_stamp", lambda: time.time() + 5)
    service.rules_list()
    assert len(calls) == n + 1


def test_page_width_goes_through_http_and_mcp(client, png):
    a = client.post("/api/assess?page_width=1440", content=png).json()
    assert a["page_width"] == 1440
    assert "page_width" not in client.post("/api/assess", content=png).json()
    assert client.post("/api/assess?page_width=abc", content=png).status_code == 400
    assert client.post("/api/assess?page_width=50", content=png).status_code == 400
    import base64
    b = client.post("/api/assess", json={"image_base64": base64.b64encode(png).decode(), "page_width": 390}).json()
    assert b["page_width"] == 390
    from mcp.shared.memory import create_connected_server_and_client_session
    from server.mcp import build_server

    async def go():
        async with create_connected_server_and_client_session(build_server()._mcp_server) as s:
            r = await s.call_tool("assess_screen", {"image_base64": base64.b64encode(png).decode(), "page_width": 1280})
            assert r.structuredContent["page_width"] == 1280
            bad = await s.call_tool("assess_screen", {"image_base64": base64.b64encode(png).decode(), "page_width": 5})
            assert bad.isError and "CSS pixels" in bad.content[0].text
    asyncio.run(go())


def test_rule_cards_carry_the_plain_sentence(client, monkeypatch):
    from server import service
    cards = client.get("/api/rules").json()["rules"]
    assert all(c["say"] for c in cards)
    a11y = next(c for c in cards if c["id"] == "A11Y-1")
    assert a11y["say"] == "Every control and field shows a name that people can read."  # from engine.rules, not the card sentence
    assert a11y["say"] != a11y["sentence"]
    one = client.get("/api/rules/A11Y-1").json()
    assert one["say"] == a11y["say"]
    # a rule the engine has no sentence for shows the sentence of the card
    monkeypatch.setattr(service, "_say_map", lambda: {})
    service._rules_cache().update(list=None, body=None, rules={})
    one = client.get("/api/rules/A11Y-1").json()
    assert one["say"] == one["sentence"]


def test_mcp_gives_each_change_with_its_parts_and_the_say_of_rules(png):
    from mcp.shared.memory import create_connected_server_and_client_session
    from server.mcp import build_server

    async def go():
        async with create_connected_server_and_client_session(build_server()._mcp_server) as s:
            r = await s.call_tool("assess_screen", {"image_base64": base64.b64encode(png).decode()})
            a = r.structuredContent
            for im in a["improvements"]:
                assert {"name", "now", "do", "done", "why", "points", "where"} <= set(im)
                assert set(im["rule"]) == {"id", "say"}
            text = r.content[0].text
            assert "   now: " in text and "   do: " in text and "   done: " in text and "   rule: " in text and "points)" in text
            rid = a["improvements"][0]["rule"]["id"]
            lr = await s.call_tool("list_rules", {"query": rid})
            assert all(c["say"] for c in lr.structuredContent["rules"])
            assert (await s.call_tool("get_rule", {"rule_id": rid})).structuredContent["say"]
            g = await s.call_tool("get_assessment", {"assessment_id": a["id"]})
            assert "   now: " in g.content[0].text
    asyncio.run(go())


def test_page_files_are_revalidated_each_time(client):
    for path in ("/", "/js/stage.js"):
        r = client.get(path)
        assert r.status_code == 200 and r.headers["cache-control"] == "no-cache", path
        etag = r.headers["etag"]
        r2 = client.get(path, headers={"If-None-Match": etag})
        assert r2.status_code == 304 and r2.headers["cache-control"] == "no-cache", path
    assert "max-age=86400" in client.get("/api/examples/nope.jpg").headers.get("cache-control", "max-age=86400")  # API headers are left alone
