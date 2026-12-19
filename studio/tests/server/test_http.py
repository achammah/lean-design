import asyncio
import base64
import io
import json

import httpx
import pytest
from PIL import Image

from conftest import png_bytes


def ndjson(resp):
    return [json.loads(l) for l in resp.text.splitlines() if l.strip()]


# ---------------------------------------------------------------- assess
def test_assess_multipart_returns_an_assessment(client, png):
    r = client.post("/api/assess", files={"file": ("s.png", png, "image/png")})
    assert r.status_code == 200
    a = r.json()
    assert a["demo"] is True and a["system"] == "lean" and a["size"] == [1200, 800]
    assert 0 <= a["score"] <= 100 and a["frames"] and a["improvements"]
    assert set(a["tally"]) == {"broken", "partly", "kept", "not_visible", "unsure"}


def test_assess_raw_body_and_json_base64_and_data_url(client, png):
    assert client.post("/api/assess", content=png, headers={"content-type": "image/png"}).status_code == 200
    b64 = base64.b64encode(png).decode()
    assert client.post("/api/assess", json={"image_base64": b64}).status_code == 200
    assert client.post("/api/assess", json={"image_base64": "data:image/png;base64," + b64}).status_code == 200


def test_stream_ends_with_done(client, png):
    r = client.post("/api/assess?stream=1", files={"file": ("s.png", png, "image/png")})
    assert r.headers["content-type"].startswith("application/x-ndjson")
    ev = ndjson(r)
    assert ev[0] == {"start": True}
    keys = [next(iter(e)) for e in ev]
    first = [k for k in dict.fromkeys(keys)]
    assert first[:8] == ["start", "stage", "size", "edges", "words", "layout", "part", "name"]
    assert {"atoms", "rules", "judged", "strength", "finding"} <= set(keys)
    assert all("event" not in e for e in ev)
    assert list(ev[-1]) == ["done"] and ev[-1]["done"]["id"]


def test_exhaustive_both_directions(client, png):
    a = client.post("/api/assess", content=png).json()
    ids = {i["id"] for i in a["improvements"]}
    for rid, v in a["verdicts"].items():
        if v["v"] in ("broken", "partly"):
            assert v["improvement"] in ids, rid
    for im in a["improvements"]:
        assert im["rules"], im["id"]
        assert im["level"] in ("first", "then", "detail")


def test_path_local_mode_only_and_only_pictures(client, make_client, png, tmp_path, monkeypatch):
    f = tmp_path / "shot.png"
    f.write_bytes(png)
    assert client.post("/api/assess", json={"path": str(f)}).status_code == 200
    txt = tmp_path / "notes.txt"
    txt.write_text("secret")
    r = client.post("/api/assess", json={"path": str(txt)})
    assert r.status_code == 400 and "picture file" in r.json()["error"]
    assert client.post("/api/assess", json={"path": str(tmp_path / "nope.png")}).status_code == 400
    monkeypatch.setenv("LEAN_TOKEN", "tok-1234567890")
    r = make_client().post("/api/assess", json={"path": str(f)}, headers={"Authorization": "Bearer tok-1234567890"})
    assert r.status_code == 403 and "local" in r.json()["error"].lower() or "machine" in r.json()["error"]


def test_bad_pictures_get_plain_sentences(client):
    r = client.post("/api/assess", content=b"this is not a picture")
    assert r.status_code == 400 and "not a picture" in r.json()["error"]
    assert client.post("/api/assess", content=b"").status_code == 400
    r = client.post("/api/assess", json={"image_base64": "@@@"})
    assert r.status_code == 400 and r.json()["error"].endswith(".")
    r = client.post("/api/assess", json={})
    assert r.status_code == 400 and "Send a picture" in r.json()["error"]
    r = client.post("/api/assess", files={"nofile": ("x", b"1")})
    assert r.status_code == 400
    r = client.post("/api/assess", json={"image_base64": "AAAA", "path": "/x.png"})
    assert r.status_code == 400 and "one picture" in r.json()["error"]


def test_decompression_bomb_refused(client):
    b = io.BytesIO()
    Image.new("1", (30000, 30000)).save(b, "PNG")  # 900 megapixels, a few tens of KB
    assert len(b.getvalue()) < 5_000_000
    r = client.post("/api/assess", content=b.getvalue())
    assert r.status_code == 400 and "too many pixels" in r.json()["error"]


def test_size_limit(client):
    r = client.post("/api/assess", content=b"\0" * (26 * 1024 * 1024))
    assert r.status_code == 400 and "25 MB" in r.json()["error"]
    r = client.post("/api/assess", content=b"\0" * (40 * 1024 * 1024))
    assert r.status_code == 413 and "25 MB" in r.json()["error"]


def test_a_big_picture_is_stored_at_2000_and_720(client):
    r = client.post("/api/assess", content=png_bytes(3000, 1800))
    a = r.json()
    full = Image.open(io.BytesIO(client.get(f"/api/assessments/{a['id']}/picture.jpg").content))
    small = Image.open(io.BytesIO(client.get(f"/api/assessments/{a['id']}/small.jpg").content))
    assert full.width == 2000 and small.width == 720
    assert a["size"] == [2000, 1200]


def test_second_reading_waits_and_is_told_its_place(env, monkeypatch, make_client, png):
    from server import config, service
    monkeypatch.setattr(config, "MAX_QUEUE", 1)
    monkeypatch.setenv("LEAN_FAKE_DELAY", "0.4")
    service._gate = None
    from server.app import build_app
    app = build_app()

    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://127.0.0.1:8620") as c:
            async def one():
                r = await c.post("/api/assess?stream=1", files={"file": ("s.png", png, "image/png")})
                return ndjson(r)
            return await asyncio.gather(one(), one())

    a, b = asyncio.run(go())
    for ev in (a, b):
        assert list(ev[-1]) == ["done"]
    places = [e["queued"] for e in a + b if "queued" in e]
    assert places == [1]


# ---------------------------------------------------------------- history
def test_history_list_get_delete(client, png):
    ids = [client.post("/api/assess", content=png).json()["id"] for _ in range(2)]
    rows = client.get("/api/assessments").json()["assessments"]
    assert [r["id"] for r in rows] == ids[::-1]
    assert {"score", "screen", "tally", "improvements"} <= set(rows[0])
    assert client.get(f"/api/assessments/{ids[0]}").json()["id"] == ids[0]
    assert client.get(f"/api/assessments/{ids[0]}/annotated.jpg").headers["content-type"] == "image/jpeg"
    assert client.delete(f"/api/assessments/{ids[0]}").json() == {"deleted": ids[0]}
    assert client.get(f"/api/assessments/{ids[0]}").status_code == 404
    assert client.delete(f"/api/assessments/{ids[0]}").status_code == 404
    assert [r["id"] for r in client.get("/api/assessments").json()["assessments"]] == [ids[1]]


def test_list_reads_the_index_not_the_files(client, png, env, monkeypatch):
    client.post("/api/assess", content=png)
    from server import store
    calls = []
    real = json.loads
    monkeypatch.setattr(store.json, "loads", lambda s, *a, **k: (calls.append(len(s)), real(s, *a, **k))[1])
    client.get("/api/assessments")
    assert len(calls) == 1 and calls[0] < 5000  # one small file


def test_unsafe_ids_refused(client):
    for bad in ("..", "a%2Fb", "x" * 90, ".hidden"):
        assert client.get(f"/api/assessments/{bad}").status_code in (404, 400)
    assert client.get("/api/assessments/..%2f..%2fetc%2fpasswd/picture.jpg").status_code == 404


# ---------------------------------------------------------------- rules
def test_rules_read(client):
    rs = client.get("/api/rules").json()
    assert rs["rules"] and rs["subjects"]
    rid = rs["rules"][0]["id"]
    assert client.get(f"/api/rules/{rid}").json()["id"] == rid
    r = client.get("/api/rules/NOPE-99")
    assert r.status_code == 404 and "NOPE-99" in r.json()["error"]


def test_rules_check_save_stream_and_refusals(client):
    draft = {"id": None, "subject": "spacing-systems", "title": "t", "rule": "r", "test": "x", "wrong": "w", "right": "r", "weight": 2, "values": [], "refs": []}
    r = client.post("/api/rules/check", json=draft)
    ev = ndjson(r)
    assert [e["step"] for e in ev[:-1] if e["state"] == "pass"] == ["write", "numbers", "references", "contradictions", "build"]
    assert ev[-1]["done"]["ok"] is True
    ev = ndjson(client.post("/api/rules", json=draft))
    assert "done" in ev[-1] and ev[-1]["done"]["saved"] is False  # demo rules service writes nothing
    rid = client.get("/api/rules").json()["rules"][0]["id"]
    assert "done" in ndjson(client.put(f"/api/rules/{rid}", json=draft))[-1]
    assert client.put("/api/rules/NOPE-1", json=draft).status_code == 404
    assert client.post("/api/rules/check", content=b"[1]").status_code == 400


def test_a_rule_check_without_lean_says_so(client, monkeypatch):
    from server import service
    class RealLike:  # a real rules service, but no Lean on the machine
        def check(self, d, e): raise AssertionError("must not run")
    monkeypatch.setattr(service, "lean_available", lambda: False)
    monkeypatch.setattr(service.ports, "rules", lambda: RealLike())
    ev = ndjson(client.post("/api/rules/check", json={"id": None}))
    assert "Lean is not installed" in ev[-1]["error"]


# ---------------------------------------------------------------- systems, types, layout
def test_systems_and_types(client):
    s = client.get("/api/systems").json()["systems"]
    assert s[0]["slug"] == "lean" and s[0]["readonly"]
    assert client.get("/api/systems/lean/types").json()["types"]
    assert client.post("/api/systems/lean/types", json={"name": "x", "level": "atom", "line": "r(a)"}).status_code == 403
    assert client.post("/api/systems", json={"name": "Lean"}).status_code == 409
    r = client.post("/api/systems", json={"name": "Acme UI", "extends": "lean"})
    assert r.status_code == 201 and r.json()["slug"] == "acme-ui"
    assert client.post("/api/systems", json={"name": "Acme UI"}).status_code == 409
    t = {"name": "Record row", "level": "molecule", "line": "r(icon, c(title!, body), spacer, button)", "kind": "list-item"}
    r = client.post("/api/systems/acme-ui/types", json=t)
    assert r.status_code == 201 and r.json()["id"] == "record-row" and r.json()["system"] == "acme-ui"
    assert client.post("/api/systems/acme-ui/types", json=t).status_code == 409
    own = [x for x in client.get("/api/systems/acme-ui/types?level=molecule").json()["types"] if not x.get("inherited")]
    assert [x["id"] for x in own] == ["record-row"]
    assert any(x.get("inherited") for x in client.get("/api/systems/acme-ui/types").json()["types"])
    assert client.put("/api/systems/acme-ui/types/record-row", json={"note": "n"}).json()["note"] == "n"
    assert client.delete("/api/systems/acme-ui/types/record-row").status_code == 200
    assert client.delete("/api/systems/acme-ui/types/record-row").status_code == 404
    assert client.get("/api/systems/acme-ui/types?level=nope").status_code == 400
    assert client.get("/api/systems/ghost/types").status_code == 404


def test_slugs_are_safe_file_names(client, env):
    for bad in ("../x", "A B", "x/y", "-a", "a" * 41):
        r = client.post("/api/systems", json={"name": "ok", "slug": bad})
        assert r.status_code == 400, bad
    assert client.get("/api/systems/..%2f..%2fx/types").status_code in (400, 404)
    assert not any(p.suffix == ".json" and p.parent != (env / "data" / "systems") for p in env.rglob("x.json"))


def test_a_line_that_cannot_be_drawn_is_refused(client):
    client.post("/api/systems", json={"name": "Mine"})
    r = client.post("/api/systems/mine/types", json={"name": "Bad", "level": "atom", "line": "not a line (("})
    assert r.status_code == 400 and "not an arrangement" in r.json()["error"]
    assert client.post("/api/systems/mine/types", json={"name": "Bad", "level": "huge", "line": "r(a)"}).status_code == 400
    assert client.post("/api/systems/mine/types", json={"level": "atom", "line": "r(a)"}).status_code == 400


def test_layout_draw_and_read(client, png):
    assert "<svg" in client.post("/api/layout/draw", json={"line": "r(icon, title)"}).json()["svg"]
    assert "error" in client.post("/api/layout/draw", json={"line": "((("}).json()
    assert "error" in client.post("/api/layout/draw", json={}).json()
    r = client.post("/api/layout/read?level=organism", files={"file": ("s.png", png, "image/png")})
    assert r.status_code == 200 and r.json()["line"]
    assert client.post("/api/layout/read?level=bogus", content=png).status_code == 400


# ---------------------------------------------------------------- health and settings
def test_health_says_what_is_off_and_never_a_key(client, monkeypatch):
    h = client.get("/api/health").json()
    assert h["ok"] and h["engine"] == "demo" and h["model_key"] is False
    assert any("Gemini key" in n for n in h["notes"])
    monkeypatch.setenv("GEMINI_API_KEY", "AIzaSyFAKEFAKEFAKEFAKEFAKEFAKE12345")
    t = client.get("/api/health").text
    assert "AIzaSy" not in t and client.get("/api/health").json()["model_key"] is True


def test_settings(client):
    s = client.get("/api/settings").json()
    assert s["names_model"] == "gemini-decision-2" and s["system"] == "lean"
    assert client.put("/api/settings", json={"writer": "some-model"}).json()["writer"] == "some-model"
    assert client.get("/api/settings").json()["writer"] == "some-model"
    r = client.put("/api/settings", json={"gemini_key": "AIzaX"})
    assert r.status_code == 400 and "environment" in r.json()["error"]
    assert client.put("/api/settings", json={"system": "ghost"}).status_code == 400


def test_errors_never_carry_a_key(client, png, monkeypatch):
    from server import ports
    key = "AIzaSyLEAKLEAKLEAKLEAKLEAKLEAK123456"
    class Boom:
        is_demo = True
        def assess(self, *a, **k): raise RuntimeError(f"401 for key={key}")
    monkeypatch.setattr(ports, "engine", lambda: Boom())
    r = client.post("/api/assess", content=png)
    assert r.status_code == 502 and "AIzaSy" not in r.text and "The reading failed" in r.json()["error"]
    ev = ndjson(client.post("/api/assess?stream=1", content=png))
    assert "AIzaSy" not in json.dumps(ev) and list(ev[-1]) == ["error", "status"]


def test_not_found_and_method_are_plain(client):
    assert client.get("/api/nothing").json()["error"].startswith("Nothing here")
    assert client.put("/api/health").status_code == 405
