import asyncio
import base64
import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

import anyio
import httpx
import pytest

from conftest import STUDIO, png_bytes

TOOLS = {"assess_screen", "get_assessment", "list_assessments", "list_rules", "get_rule", "check_rule", "save_rule", "list_types", "draw_layout", "add_type", "rule_examples"}


def run(coro):
    return asyncio.run(coro)


def test_tools_list_and_one_assess_through_a_real_client_session():
    from mcp.shared.memory import create_connected_server_and_client_session
    from server.mcp import build_server

    async def go():
        async with create_connected_server_and_client_session(build_server()._mcp_server) as s:
            tools = await s.list_tools()
            names = {t.name for t in tools.tools}
            assert names == TOOLS
            for t in tools.tools:
                assert len(t.description) > 200, t.name  # written for an agent that has never seen the product
            assess = next(t for t in tools.tools if t.name == "assess_screen")
            assert "assess_screen again" in assess.description or "call assess_screen again" in assess.description
            assert s.get_server_capabilities() is not None
            b64 = base64.b64encode(png_bytes()).decode()
            r = await s.call_tool("assess_screen", {"image_base64": b64, "with_picture": True})
            assert not r.isError
            a = r.structuredContent
            assert a["demo"] is True and a["improvements"] and a["frames"]
            kinds = [c.type for c in r.content]
            assert kinds == ["text", "image"] and r.content[1].mimeType == "image/jpeg"
            assert a["id"] in r.content[0].text
            r2 = await s.call_tool("assess_screen", {"image_base64": b64})
            assert [c.type for c in r2.content] == ["text"]
            # read the same picture again, and the history
            r3 = await s.call_tool("assess_screen", {"assessment_id": a["id"]})
            assert r3.structuredContent["id"] != a["id"]
            g = await s.call_tool("get_assessment", {"assessment_id": a["id"]})
            assert g.structuredContent["id"] == a["id"]
            lst = await s.call_tool("list_assessments", {})
            assert len(lst.structuredContent["assessments"]) == 3
            # refusals are tool errors with a sentence
            bad = await s.call_tool("assess_screen", {"image_base64": "AAAA"})
            assert bad.isError and "picture" in bad.content[0].text
            none = await s.call_tool("assess_screen", {})
            assert none.isError and "Send a picture" in none.content[0].text
            miss = await s.call_tool("get_assessment", {"assessment_id": "nope"})
            assert miss.isError
            rules = await s.call_tool("list_rules", {})
            rid = rules.structuredContent["rules"][0]["id"]
            assert (await s.call_tool("get_rule", {"rule_id": rid})).structuredContent["id"] == rid
            chk = await s.call_tool("check_rule", {"draft": {"id": None, "subject": "x", "title": "t"}})
            assert chk.structuredContent["result"]["ok"] and len(chk.structuredContent["steps"]) == 10
            # types
            d = await s.call_tool("draw_layout", {"line": "r(icon, title)"})
            assert "<svg" in d.structuredContent["svg"]
            assert "error" in (await s.call_tool("draw_layout", {"line": "((("})).structuredContent
            assert "error" in (await s.call_tool("add_type", {"system": "lean", "name": "x", "level": "atom", "line": "r(a)"})).structuredContent
            assert "error" in (await s.call_tool("list_types", {"system": "ghost"})).structuredContent
            assert (await s.call_tool("list_types", {})).structuredContent["types"]

    run(go())


def test_path_over_mcp_is_local_mode_only(tmp_path, monkeypatch):
    from mcp.shared.memory import create_connected_server_and_client_session
    from server.mcp import build_server
    f = tmp_path / "s.png"
    f.write_bytes(png_bytes())

    async def go(expect_error):
        async with create_connected_server_and_client_session(build_server()._mcp_server) as s:
            r = await s.call_tool("assess_screen", {"path": str(f)})
            assert bool(r.isError) is expect_error
            if expect_error:
                assert "image_base64" in r.content[0].text

    run(go(False))
    monkeypatch.setenv("LEAN_TOKEN", "tok-abcdefghijklmnop")
    run(go(True))


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@pytest.fixture
def live_server(tmp_path):
    port = _free_port()
    env = {**os.environ, "STUDIO_HOME": str(tmp_path), "LEAN_ENGINE": "fake", "LEAN_RULES": "fake", "PORT": str(port), "PORT_STRICT": "1", "HOME": str(tmp_path / "home")}
    env.pop("LEAN_TOKEN", None)
    log = open(tmp_path / "server.log", "wb")
    p = subprocess.Popen([sys.executable, "-m", "server"], cwd=STUDIO, env=env, stdout=log, stderr=subprocess.STDOUT)
    try:
        for _ in range(100):
            try:
                if httpx.get(f"http://127.0.0.1:{port}/api/health", timeout=1).status_code == 200:
                    break
            except httpx.HTTPError:
                time.sleep(0.2)
        else:
            raise RuntimeError("server did not start: " + (tmp_path / "server.log").read_text())
        yield f"http://127.0.0.1:{port}"
    finally:
        p.terminate()
        try:
            p.wait(5)
        except subprocess.TimeoutExpired:
            p.kill()


def test_a_real_client_over_http_lists_the_tools_and_gets_an_assessment(live_server):
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client as streamablehttp_client

    async def go():
        async with streamablehttp_client(live_server + "/mcp") as (r, w, _):
            async with ClientSession(r, w) as s:
                init = await s.initialize()
                assert init.serverInfo.name == "lean-design" and "assess_screen" in init.instructions
                assert {t.name for t in (await s.list_tools()).tools} == TOOLS
                res = await s.call_tool("assess_screen", {"image_base64": base64.b64encode(png_bytes()).decode(), "with_picture": True})
                assert res.structuredContent["demo"] and res.content[-1].type == "image"
    run(go())
    # the same call through the API gives the same shape
    http = httpx.post(live_server + "/api/assess", content=png_bytes(), timeout=30).json()
    assert set(http) >= {"id", "score", "marks", "tally", "frames", "improvements", "good", "verdicts"}


def test_stdio_server_lists_tools(tmp_path):
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    params = StdioServerParameters(command=sys.executable, args=["-m", "server.mcp"], cwd=str(STUDIO),
                                   env={**os.environ, "STUDIO_HOME": str(tmp_path), "LEAN_ENGINE": "fake", "LEAN_RULES": "fake"})

    async def go():
        async with stdio_client(params) as (r, w):
            async with ClientSession(r, w) as s:
                await s.initialize()
                assert {t.name for t in (await s.list_tools()).tools} == TOOLS
                res = await s.call_tool("assess_screen", {"image_base64": base64.b64encode(png_bytes()).decode()})
                assert res.structuredContent["demo"]
    run(go())


def test_mcp_over_http_needs_the_token_in_token_mode(make_client, monkeypatch):
    monkeypatch.setenv("LEAN_TOKEN", "tok-abcdefghijklmnop")
    c = make_client()
    init = {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "t", "version": "1"}}}
    h = {"Accept": "application/json, text/event-stream"}
    assert c.post("/mcp", json=init, headers=h).status_code == 401
    r = c.post("/mcp", json=init, headers={**h, "Authorization": "Bearer tok-abcdefghijklmnop"})
    assert r.status_code == 200 and "lean-design" in r.text
