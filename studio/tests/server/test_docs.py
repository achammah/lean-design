"""The documentation is proven: every curl and every MCP call in web/docs runs against a live local server with the demo engine,
and every example answer is cut from a real answer (a part of it, with "..." for what was left out).

Block languages in the pages:
  bash         a command that runs against the server (http://127.0.0.1:8620 is replaced by the live address; <id> by the last assessment)
  bash token   the same, against a second server that has LEAN_TOKEN set ($LEAN_TOKEN holds it)
  bash tune    the same, against a third server that holds a small seeded Tune world (40 designs in 2 sets, 100 picks of one person, weights fitted on them)
  mcp          line 1 the tool name, the rest the arguments as JSON; it runs through a real MCP client
  python run   it runs with the same Python
  json answer / ndjson answer   the answer of the block just above, with "..." for what was cut
Every other language (sh, json, text, python, md) is shown, not run.
"""
import ast
import asyncio
import json
import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx
import pytest

from conftest import STUDIO, png_bytes

DOCS = STUDIO / "web" / "docs"
INDEX = json.loads((DOCS / "index.json").read_text())
PAGES = [p["id"] for g in INDEX["groups"] for p in g["pages"]]
TOKEN = "change-me-please"
DOC_URL = "http://127.0.0.1:8620"
FENCE = re.compile(r"^```(.*)$")
VOLATILE = {"at", "seconds", "ms", "n", "cost"}
IDLIKE = re.compile(r"^\d{4}-\d{6}-[0-9a-f]{4}")
SKIP_ROUTES = {"/api/docs", "/api/openapi.json", "/docs/oauth2-redirect", "/mcp", "/api/operator/host", "/api/operator/speed"}  # the operator addresses: 404 without the token, in the access page


def blocks(text):
    """[(info, code)] in order, from the fenced blocks of a page."""
    out, cur, info = [], None, None
    for line in text.splitlines():
        m = FENCE.match(line)
        if m and cur is None:
            info, cur = m.group(1).strip(), []
        elif line.startswith("```") and cur is not None:
            out.append((info, "\n".join(cur)))
            cur = None
        elif cur is not None:
            cur.append(line)
    assert cur is None, "a code block is not closed"
    return out


def prose_lines(text):
    inside = False
    for line in text.splitlines():
        if line.startswith("```"):
            inside = not inside
            continue
        if not inside and line.strip() and not line.startswith(("|", "#", "!", "<")):
            yield line


# ---------------------------------------------------------------- matching an example against a real answer
def contains(doc, actual, path="$"):
    if doc == "...":
        return
    if isinstance(doc, dict):
        assert isinstance(actual, dict), f"{path}: expected an object, the answer has {type(actual).__name__}"
        for k, v in doc.items():
            if k == "...":
                continue
            assert k in actual, f"{path}: the answer has no key '{k}' (it has {list(actual)[:12]})"
            if k in VOLATILE:
                continue
            if isinstance(actual[k], str) and IDLIKE.match(actual[k]) and isinstance(v, str):
                continue
            contains(v, actual[k], f"{path}.{k}")
    elif isinstance(doc, list):
        assert isinstance(actual, list), f"{path}: expected a list"
        more = bool(doc) and doc[-1] == "..."
        items = doc[:-1] if more else doc
        assert len(actual) >= len(items) if more else len(actual) == len(items), f"{path}: the list has {len(actual)} items, the page shows {len(items)}"
        for i, v in enumerate(items):
            contains(v, actual[i], f"{path}[{i}]")
    elif isinstance(doc, str):
        assert isinstance(actual, str), f"{path}: expected text, got {actual!r}"
        if doc.endswith("...") and len(doc) > 3:
            assert actual.startswith(doc[:-3]), f"{path}: {actual[:80]!r} does not start with {doc[:-3][:80]!r}"
        else:
            assert doc == actual, f"{path}: page says {doc[:80]!r}, answer is {actual[:80]!r}"
    elif isinstance(doc, float) or isinstance(actual, float):
        assert abs(float(doc) - float(actual)) < 1e-9, f"{path}: page says {doc}, answer is {actual}"
    else:
        assert doc == actual, f"{path}: page says {doc!r}, answer is {actual!r}"


def json_values(text):
    dec, i, out = json.JSONDecoder(), 0, []
    while i < len(text):
        while i < len(text) and text[i] in " \r\n\t":
            i += 1
        if i >= len(text):
            break
        try:
            v, i = dec.raw_decode(text, i)
        except ValueError:
            nl = text.find("\n", i)  # a line that is not JSON, for example the result of curl -w
            if nl < 0:
                break
            i = nl + 1
            continue
        out.append(v)
    return out


# ---------------------------------------------------------------- the live servers
def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start(tmp, env_extra):
    port = free_port()
    env = {**os.environ, "STUDIO_HOME": str(tmp), "LEAN_ENGINE": "fake", "LEAN_RULES": "fake", "PORT": str(port), "PORT_STRICT": "1", "HOME": str(tmp / "home")}
    for k in ("LEAN_TOKEN", "LEAN_FAKE_DELAY", "GEMINI_API_KEY"):
        env.pop(k, None)
    env.update(env_extra)
    log = open(tmp / "server.log", "wb")
    p = subprocess.Popen([sys.executable, "-m", "server"], cwd=STUDIO, env=env, stdout=log, stderr=subprocess.STDOUT)
    for _ in range(150):
        try:
            if httpx.get(f"http://127.0.0.1:{port}/api/health", timeout=1).status_code == 200:
                return p, port
        except httpx.HTTPError:
            time.sleep(0.2)
    p.kill()
    raise RuntimeError("server did not start: " + (tmp / "server.log").read_text()[-800:])


TUNE_SETS = {"landing": "Landing pages", "forms": "Forms"}


def seed_tune_world(home, work):
    """A small Tune world under `home` (the studio folder of one server): 2 sets of 20 designs with readings, and 100 picks of the
    person `own` on the designs with fewer broken verdicts among the first six rules, with the weights fitted on them by the real fit."""
    import random
    from PIL import Image
    from engine import taste as et
    rules, rnd = sorted(et.default_weights())[:60], random.Random(9)
    src = work / "tune_src"
    (src / "pics").mkdir(parents=True)
    designs, table = [], {}
    for k in range(40):
        did, sid = f"{'landing' if k < 20 else 'forms'}-{k % 20 + 1:02d}", "landing" if k < 20 else "forms"
        Image.new("RGB", (20, 20), (k * 5, 9, 9)).save(src / "pics" / f"{did}.jpg")
        designs.append({"id": did, "picture": f"{did}.jpg", "set": sid, "size": [100, 100]})
        table[did] = {"verdicts": {r: {"v": rnd.choices(["broken", "kept", "partly"], [k % 20 + 1, 12, 3])[0], "p": 0.9} for r in rules}}
        table[did]["score"] = et.score(table[did], None)
    (src / "pool.json").write_text(json.dumps({"designs": designs, "sets": [{"id": s, "name": n} for s, n in TUNE_SETS.items()]}))
    (src / "readings.json").write_text(json.dumps(table))
    env = {**os.environ, "STUDIO_HOME": str(home), "LEAN_ENGINE": "fake", "LEAN_RULES": "fake", "HOME": str(home / "home")}
    r = subprocess.run([sys.executable, "-m", "server.taste_seed", str(src / "pool.json"), str(src / "pics"), str(src / "readings.json")],
                       cwd=STUDIO, env=env, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr[-500:]
    broken = lambda i: sum(table[i]["verdicts"][r]["v"] == "broken" for r in rules[:6])
    ids = {s: [d["id"] for d in designs if d["set"] == s] for s in TUNE_SETS}
    rows = []
    for n in range(100):
        s = list(TUNE_SETS)[n % 2]
        a, b = rnd.sample(ids[s], 2)
        rows.append({"a": a, "b": b, "winner": a if broken(a) <= broken(b) else b, "ms": 900, "at": "2026-12-01 10:00:00", "set": s})
    person = home / "data" / "tune" / "people" / "own"
    person.mkdir(parents=True)
    (person / "picks.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    r = subprocess.run([sys.executable, "-c", "from server import taste; assert taste.run_fit('own')"], cwd=STUDIO, env=env, capture_output=True, text=True, timeout=300)
    assert r.returncode == 0, r.stderr[-500:]


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    base = tmp_path_factory.mktemp("docs")
    work = base / "work"
    work.mkdir()
    (work / "screen.png").write_bytes(png_bytes())
    a, b = base / "a", base / "b"
    for d in (a, b):
        d.mkdir()
    c = base / "c"
    c.mkdir()
    seed_tune_world(c, work)
    p1, port1 = start(a, {})
    p2, port2 = start(b, {"LEAN_TOKEN": TOKEN})
    p3, port3 = start(c, {})
    w = {"work": work, "open": f"http://127.0.0.1:{port1}", "token": f"http://127.0.0.1:{port2}", "tune": f"http://127.0.0.1:{port3}", "id": None, "last": None}
    yield w
    for p in (p1, p2, p3):
        p.terminate()
        try:
            p.wait(5)
        except subprocess.TimeoutExpired:
            p.kill()


def fill(code, w, base):
    code = code.replace(DOC_URL, base).replace("/path/to/screen.png", str(w["work"] / "screen.png"))
    if w["id"]:
        code = code.replace("<id>", w["id"])
    return code


def remember(w, value):
    if isinstance(value, dict):
        value = value.get("done", value)
        if isinstance(value, dict) and isinstance(value.get("id"), str) and IDLIKE.match(value["id"]) and "improvements" in value:
            w["id"] = value["id"]


def run_mcp(base, tool, args):
    from mcp import ClientSession
    from mcp.client.streamable_http import streamable_http_client

    async def go():
        async with streamable_http_client(base + "/mcp") as (r, wr, _):
            async with ClientSession(r, wr) as s:
                await s.initialize()
                return await s.call_tool(tool, args)
    return asyncio.run(go())


@pytest.mark.parametrize("page", PAGES)
def test_every_example_of_the_page_runs_and_its_answer_is_real(page, world):
    text = (DOCS / f"{page}.md").read_text()
    last = None  # what the block above answered: a list of JSON values
    allblocks = blocks(text)
    for i, (info, code) in enumerate(allblocks):
        nxt = allblocks[i + 1] if i + 1 < len(allblocks) else ("", "")
        expects_error = nxt[0].endswith("answer") and '"error"' in nxt[1]
        lang = info.split()[0] if info else ""
        flags = info.split()[1:]
        if lang in ("bash", "mcp") or (lang == "python" and "run" in flags):
            base = world["token"] if "token" in flags else world["tune"] if "tune" in flags else world["open"]
            if lang == "bash":
                r = subprocess.run(["bash", "-c", fill(code, world, base)], cwd=world["work"], capture_output=True, text=True, timeout=180,
                                   env={**os.environ, "LEAN_TOKEN": TOKEN})
                assert r.returncode == 0, f"{page}: the command failed ({r.returncode}):\n{code}\n{r.stderr[-500:]}"
                last = json_values(r.stdout) if r.stdout.strip().startswith(("{", "[")) else [r.stdout]
                if not expects_error:
                    for v in last:
                        assert not (isinstance(v, dict) and set(v) == {"error"}), f"{page}: the command got an error answer: {v}\n{code}"
                for v in last:
                    remember(world, v)
            elif lang == "mcp":
                name, _, rest = fill(code, world, base).replace("<base64 of your screenshot>", __import__("base64").b64encode((world["work"] / "screen.png").read_bytes()).decode()).partition("\n")
                res = run_mcp(base, name.strip(), json.loads(rest or "{}"))
                payload = res.structuredContent if res.structuredContent is not None else {"text": res.content[0].text}
                last = [payload]
                if not expects_error:
                    assert not res.isError, f"{page}: {name} gave an error: {res.content[0].text}"
                remember(world, payload)
            else:
                r = subprocess.run([sys.executable, "-I", "-c", fill(code, world, base)], cwd=world["work"], capture_output=True, text=True, timeout=120)
                assert r.returncode == 0, f"{page}: the Python example failed:\n{r.stderr[-600:]}"
                last = None
        elif lang == "python":
            ast.parse(code)
        elif lang == "json" and flags == ["answer"]:
            assert last, f"{page}: an answer block with no command above it"
            doc = json.loads(fill(code, world, ""))
            errors = []
            for v in last:
                try:
                    contains(doc, v)
                    break
                except AssertionError as e:
                    errors.append(str(e))
            else:
                raise AssertionError(f"{page}: the example answer is not a part of the real answer:\n" + "\n".join(errors[:3]))
        elif lang == "ndjson" and flags == ["answer"]:
            assert last, f"{page}: an answer block with no command above it"
            real = last
            for line in code.splitlines():
                doc = json.loads(fill(line, world, ""))
                ok = False
                for v in real:
                    try:
                        contains(doc, v)
                        ok = True
                        break
                    except AssertionError:
                        continue
                assert ok, f"{page}: this line is in no real line of the stream: {line[:120]}"


# ---------------------------------------------------------------- the pages themselves
def test_index_and_files_agree():
    ids = [p["id"] for g in INDEX["groups"] for p in g["pages"]]
    assert len(ids) == len(set(ids)) >= 19
    files = {f.stem for f in DOCS.glob("*.md")}
    assert files == set(ids), f"pages without a file or files without a page: {files ^ set(ids)}"
    for g in INDEX["groups"]:
        for p in g["pages"]:
            assert p["title"] and p["line"] and len(p["line"].split()) <= 25


@pytest.mark.parametrize("page", PAGES)
def test_page_style(page):
    text = (DOCS / f"{page}.md").read_text()
    assert text.splitlines()[0].startswith("# "), "a page starts with its title"
    assert len(text.splitlines()) <= 130, f"{len(text.splitlines())} lines"
    assert "—" not in text and "–" not in text, "no long dashes"
    for info, _ in blocks(text):
        assert info.split()[0] if info else False, "every code block names its language"
    for line in prose_lines(text):
        for sentence in re.split(r"(?<=[.!?:])\s+(?=[A-Z])", re.sub(r"`[^`]*`", "code", re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", line.lstrip("-*0123456789. ")))):
            assert len(sentence.split()) <= 25, f"{page}: a sentence of {len(sentence.split())} words: {sentence[:100]}"
    for target in re.findall(r"\]\(#/docs/([a-z0-9-]+)\)", text):
        assert target in PAGES, f"{page}: link to a page that does not exist: {target}"


def test_llms_txt_and_plain_text_pages(world):
    t = httpx.get(world["open"] + "/llms.txt")
    assert t.status_code == 200 and t.headers["content-type"].startswith("text/plain")
    for p in PAGES:
        assert f"/docs/{p}.md" in t.text
        r = httpx.get(f"{world['open']}/docs/{p}.md")
        assert r.status_code == 200 and r.headers["content-type"].startswith("text/plain") and r.text == (DOCS / f"{p}.md").read_text()
    assert httpx.get(world["open"] + "/docs/nope.md").status_code == 404


def all_blocks():
    for p in PAGES:
        for info, code in blocks((DOCS / f"{p}.md").read_text()):
            yield p, info, code


def app_routes():
    from server.app import build_app
    out = []
    for r in build_app().routes:
        path = getattr(r, "path", None)
        methods = getattr(r, "methods", None)
        if not path or not methods or path in SKIP_ROUTES or path in ("/", "/{path}"):
            continue
        for m in sorted(methods - {"HEAD", "OPTIONS"}):
            out.append((m, path))
    return out


def test_every_route_has_a_row_and_a_curl():
    api = (DOCS / "api.md").read_text()
    rows = {(m, p) for m, p in re.findall(r"^\|\s*(GET|POST|PUT|DELETE)\s*\|\s*`([^`]+)`", api, re.M)}
    routes = set(app_routes())
    assert routes - rows == set(), f"routes with no row in the api page: {sorted(routes - rows)}"
    assert rows - routes == set(), f"rows in the api page for a route that does not exist: {sorted(rows - routes)}"
    shown = set()
    for _, info, code in all_blocks():
        if info.split()[:1] == ["bash"]:
            for cmd in re.findall(r"curl\b[^\n]*(?:\\\n[^\n]*)*", code):
                url = re.search(r"https?://[^\s\"']+", cmd)
                if not url:
                    continue
                path = re.sub(r"^https?://[^/]+", "", url.group(0)).split("?")[0]
                method = (re.search(r"-X\s+(\w+)", cmd) or [None, None])[1] or ("POST" if re.search(r"\s(-d|-F|--data\S*)\s", cmd) else "GET")
                for m, rp in routes:
                    rx = re.sub(r"\\\{[^}]+\\\}", "[^/]+", re.escape(rp))
                    if m == method and re.fullmatch(rx, path):
                        shown.add((m, rp))
    assert routes - shown == set(), f"routes with no curl in any page: {sorted(routes - shown)}"


def test_every_tool_has_a_section_and_a_call():
    from server.mcp import build_server
    tools = {t.name for t in asyncio.run(build_server().list_tools())}
    page = (DOCS / "mcp.md").read_text()
    sections = set(re.findall(r"^## `?([a-z_]+)`?\s*$", page, re.M))
    assert tools == sections & tools and tools <= sections, f"tools with no section: {tools - sections}"
    called = {code.split("\n", 1)[0].strip() for _, info, code in all_blocks() if info.split()[:1] == ["mcp"]}
    assert tools <= called, f"tools with no call in the pages: {tools - called}"


def test_the_instructions_text_is_the_servers():
    from server.mcp import INSTRUCTIONS
    texts = [code for _, info, code in all_blocks() if info == "text instructions"]
    assert texts == [INSTRUCTIONS]


def test_drawings_in_the_pages_draw(world):
    n = 0
    for p in PAGES:
        for url in re.findall(r"!\[[^\]]*\]\((/api/layout/draw\.svg\?[^)]*)\)", (DOCS / f"{p}.md").read_text()):
            r = httpx.get(world["open"] + url)
            assert r.status_code == 200 and r.headers["content-type"].startswith("image/svg+xml") and "<svg" in r.text, url
            n += 1
    assert n >= 4
