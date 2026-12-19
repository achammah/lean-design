"""The reading view of a tall page (js/stage.js, css/stage.css), driven in headless WebKit on a real local server.

A tall page (whole in the stage it would be under 45 of 100 of the stage's width) opens at the width of the stage with its top in view; the plain
wheel moves it to its end; its rail shows the whole page small with a frame, a mark for each change and each kept part; the labels of two parts never
overlap; the way back from a change returns to the home view at the height it was at. A page that is not tall keeps the whole picture and its old ways.

Needs `PLAYWRIGHT_CORE` (the folder of the playwright package) and node; the test is skipped where they are missing.
Set TALL_VIEW_OUT to a folder to keep the driver, its raw answers and the pictures of the view; TALL_VIEW_PIC to read a real picture of a page.
"""
import io
import json
import os
import pwd
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

SIZES = [(1232, 745), (1512, 900), (1920, 1080)]

DRIVER = r"""
const { webkit } = require(process.env.PLAYWRIGHT_CORE);
const fs = require('fs');
const A = JSON.parse(process.argv[2]);
const SNAP = () => {
  const r = (e) => { if (!e) return null; const b = e.getBoundingClientRect(); return { x: b.x, y: b.y, w: b.width, h: b.height, b: b.bottom, r: b.right }; };
  const port = document.querySelector('.port'), rail = document.querySelector('.rail'), cam = document.querySelector('.cam2');
  const tags = [...document.querySelectorAll('.tags button')].map((e) => ({ cls: e.className, ...r(e) }));
  const pairs = []; for (let i = 0; i < tags.length; i++) for (let j = i + 1; j < tags.length; j++) { const a = tags[i], b = tags[j]; const ox = Math.min(a.r, b.r) - Math.max(a.x, b.x), oy = Math.min(a.b, b.b) - Math.max(a.y, b.y); if (ox > .5 && oy > .5) pairs.push([a.cls, b.cls, ox, oy]); }
  const p = r(port);
  const outside = tags.filter((t) => t.y < p.y - 1 || t.b > p.b + 1).map((t) => [t.cls, t.y - p.y, t.b - p.b]);
  return { port: p, sharp: r(document.querySelector('.sharp2')), cam: cam.style.transform, rail: rail ? { hidden: rail.hidden, ...r(rail), text: rail.textContent.trim(), win: r(rail.querySelector('.win')), c: rail.querySelectorAll('.ticks .c').length, k: rail.querySelectorAll('.ticks .k').length } : null,
    labels: tags.length, parts: document.querySelectorAll('.tags .part2').length, overlaps: pairs, outside, back: !document.querySelector('.back2').hidden };
};
(async () => {
  const b = await webkit.launch(); const out = { sizes: {} };
  for (const [w, h] of A.sizes) {
    const key = w + 'x' + h; const R = out.sizes[key] = { errors: [] };
    for (const kind of ['tall', 'normal']) {
      const p = await b.newPage({ viewport: { width: w, height: h } }); p.on('pageerror', (e) => R.errors.push(e.message)); p.on('response', (r) => { if (r.status() >= 400) R.errors.push(r.status() + ' ' + r.url()); });
      await p.goto(A.base + '/#/a/' + A.ids[kind]); try { await p.waitForSelector('.stage2 .tags button', { timeout: 20000 }); } catch (e) { throw new Error(kind + ' ' + key + ': no stage; page errors ' + JSON.stringify(R.errors) + '; text ' + (await p.evaluate(() => document.body.innerText.slice(0, 300)))); } await p.waitForTimeout(1500);
      const S = {}; R[kind] = S; console.error('driving', key, kind); S.home = await p.evaluate(SNAP);
      if (A.out) await p.screenshot({ path: `${A.out}/${A.prefix}-${key}${kind === 'tall' ? '' : '-normal'}.png` });
      const c = { x: S.home.port.x + S.home.port.w / 2, y: S.home.port.y + S.home.port.h / 2 };
      await p.mouse.move(c.x, c.y);
      await p.mouse.wheel(0, 300); await p.waitForTimeout(300); S.wheel1 = await p.evaluate(SNAP);
      if (kind === 'normal') { await p.close(); continue; }
      const total = S.home.sharp.h - S.home.port.h; S.total = total;
      S.steps = []; console.error('wheel steps'); try {
      for (const f of [.25, .5, .75, 1]) { const now = await p.evaluate(() => -document.querySelector('.sharp2').getBoundingClientRect().y + document.querySelector('.port').getBoundingClientRect().y); await p.mouse.wheel(0, total * f - now + (f === 1 ? 500 : 0)); await p.waitForTimeout(250); S.steps.push({ f, ...(await p.evaluate(SNAP)) }); if (A.out && f === .5) await p.screenshot({ path: `${A.out}/${A.prefix}-${key}-scrolled.png` }); }
      } catch (e) { (S.crash = S.crash || []).push(e.message); }
      S.end = S.steps[3] || {};
      console.error('rail'); try {
      const rr = S.end.rail; if (!rr) throw new Error('no rail'); await p.mouse.click(rr.x + rr.w / 2, rr.y + rr.h * .5); await p.waitForTimeout(250); S.railClick = await p.evaluate(SNAP);
      await p.mouse.move(rr.x + rr.w / 2, rr.y + rr.h * .2); await p.mouse.down(); await p.mouse.move(rr.x + rr.w / 2, rr.y + rr.h * .5, { steps: 5 }); await p.mouse.move(rr.x + rr.w / 2, rr.y + rr.h * .8, { steps: 5 }); await p.mouse.up(); await p.waitForTimeout(250); S.railDrag = await p.evaluate(SNAP);
      } catch (e) { (S.crash = S.crash || []).push(e.message); }
      console.error('way back'); try {
      await p.mouse.move(c.x, c.y); await p.mouse.wheel(0, -100000); await p.waitForTimeout(200); await p.mouse.wheel(0, 1000); await p.waitForTimeout(300); S.before = await p.evaluate(SNAP);
      await p.click('.side.l .row2[data-c] button[data-open]', { position: { x: 30, y: 10 } }); await p.waitForTimeout(1000); S.opened = await p.evaluate(SNAP);
      await p.keyboard.press('ArrowDown'); await p.waitForTimeout(1000); S.next = await p.evaluate(SNAP);
      await p.keyboard.press('Escape'); await p.waitForTimeout(1000); S.back = await p.evaluate(SNAP);
      } catch (e) { (S.crash = S.crash || []).push(e.message); }
      console.error('pinch'); try {
      await p.mouse.move(c.x, c.y); await p.evaluate(([x, y]) => document.querySelector('.view').dispatchEvent(new WheelEvent('wheel', { ctrlKey: true, deltaY: -400, clientX: x, clientY: y, bubbles: true, cancelable: true })), [c.x, c.y]); await p.waitForTimeout(300); S.zoom = await p.evaluate(SNAP);
      await p.mouse.move(c.x, c.y); await p.mouse.down(); await p.mouse.move(c.x, c.y - 120, { steps: 6 }); await p.mouse.up(); await p.waitForTimeout(200); S.drag = await p.evaluate(SNAP);
      await p.keyboard.press('Escape'); await p.waitForTimeout(1000); S.home2 = await p.evaluate(SNAP);
      } catch (e) { (S.crash = S.crash || []).push(e.message); }
      console.error('resize'); try {
      await p.setViewportSize({ width: w - 160, height: h - 100 }); await p.waitForTimeout(800); S.small = await p.evaluate(SNAP);
      await p.setViewportSize({ width: w, height: h }); await p.waitForTimeout(800); S.restored = await p.evaluate(SNAP);
} catch (e) { (S.crash = S.crash || []).push(e.message); }
      await p.close();
    }
  }
  await b.close(); console.log('@@result ' + JSON.stringify(out));
})();
"""


def band_picture(w, h):
    im = Image.new("RGB", (w, h), (246, 244, 240))
    d = ImageDraw.Draw(im)
    for i in range(0, h, 900):
        d.rectangle([0, i, w, i + 899], fill=[(236, 232, 226), (28, 32, 44), (250, 250, 250), (214, 226, 238)][(i // 900) % 4])
        d.rectangle([160, i + 120, w - 160, i + 220], fill=(120, 120, 130))
        d.rectangle([160, i + 300, w - 700, i + 340], fill=(150, 150, 160))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=80)
    return b.getvalue()


def post(base, data):
    rq = urllib.request.Request(base + "/api/assess", data=data, headers={"Content-Type": "image/jpeg"})
    with urllib.request.urlopen(rq, timeout=60) as r:
        return json.loads(r.read())["id"]


@pytest.fixture
def served(tmp_path):
    """The real entry point (python -m server) on a free port, the fake engine and the fake rules."""
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    studio = Path(__file__).resolve().parents[2]
    log = (tmp_path / "server.log").open("w")
    proc = subprocess.Popen([sys.executable, "-m", "server"], cwd=studio, stdout=log, stderr=subprocess.STDOUT,
                            env={**os.environ, "PORT": str(port), "PORT_STRICT": "1", "STUDIO_HOME": str(tmp_path / "home")})
    base = f"http://127.0.0.1:{port}"
    try:
        t = time.time()
        while True:
            try:
                urllib.request.urlopen(base + "/", timeout=2).read()
                break
            except OSError:
                assert proc.poll() is None and time.time() - t < 30, "the server did not start"
                time.sleep(.3)
        yield base
    finally:
        proc.terminate()
        proc.wait(15)
        log.close()


_ANSWER = {}


@pytest.fixture
def result(served, tmp_path):
    """One drive of the view at the three sizes, shared by every test of this file."""
    if _ANSWER:
        return _ANSWER["sizes"]
    core = os.environ.get("PLAYWRIGHT_CORE")
    if not core or not shutil.which("node"):
        pytest.skip("PLAYWRIGHT_CORE or node is missing")
    keep = os.environ.get("TALL_VIEW_OUT")
    pic = os.environ.get("TALL_VIEW_PIC")
    tall = Path(pic).read_bytes() if pic else band_picture(1440, 7200)
    normal = band_picture(1440, 900)
    if pic:
        im = Image.open(pic).crop((0, 0, 1440, 900))
        b = io.BytesIO()
        im.save(b, "JPEG", quality=85)
        normal = b.getvalue()
    ids = {"tall": post(served, tall), "normal": post(served, normal)}
    out = Path(keep) if keep else tmp_path
    out.mkdir(parents=True, exist_ok=True)
    js = out / "tall_view_driver.js"
    js.write_text(DRIVER)
    arg = {"base": served, "ids": ids, "sizes": SIZES, "out": str(out) if keep else None, "prefix": "after"}
    p = subprocess.run(["nice", "node", str(js), json.dumps(arg)], capture_output=True, text=True, timeout=300, env={**os.environ, "PLAYWRIGHT_CORE": core, "PLAYWRIGHT_BROWSERS_PATH": os.path.join(pwd.getpwuid(os.getuid()).pw_dir, "Library", "Caches", "ms-playwright")})
    (out / "tall_view_answer.txt").write_text(p.stdout + "\n--- stderr\n" + p.stderr)
    line = [x for x in p.stdout.splitlines() if x.startswith("@@result ")]
    assert line, f"the driver gave no answer: {p.stderr[-600:]}"
    _ANSWER["sizes"] = json.loads(line[0][9:])["sizes"]
    return _ANSWER["sizes"]


def got(T, *keys):
    """The state recorded for a phase of the drive; a phase that crashed in the page is a red check with the crash text."""
    for k in keys:
        assert k in T and T[k], f"no state for {k}; crashes: {T.get('crash')}"
    return [T[k] for k in keys]


def near(a, b, tol=2.0):
    return abs(a - b) <= tol


SIZE_IDS = [f"{w}x{h}" for w, h in SIZES]


@pytest.mark.parametrize("size", SIZE_IDS)
def test_a_tall_page_opens_at_the_width_of_the_stage_with_its_top_in_view(result, size):
    R = result[size]
    assert not R["errors"], R["errors"]
    t = R["tall"]["home"]
    assert t["sharp"]["w"] >= t["port"]["w"] - 48 - 2, "the page is as wide as the stage, beside its rail"
    assert t["sharp"]["w"] <= 1440 + 1, "never larger than its true size"
    assert near(t["sharp"]["y"], t["port"]["y"]), "its top is in view"
    assert t["sharp"]["h"] > t["port"]["h"] * 3, "the page is longer than the stage"


@pytest.mark.parametrize("size", SIZE_IDS)
def test_the_wheel_moves_a_tall_page_to_its_end(result, size):
    T = result[size]["tall"]
    assert T["wheel1"]["sharp"]["y"] < T["home"]["sharp"]["y"] - 100, "one turn of the wheel moves the page up"
    end, = got(T, "end")
    assert near(end["sharp"]["b"], end["port"]["b"]), "the wheel ends at the end of the page"
    assert end["sharp"]["y"] < end["port"]["y"] - 1000


@pytest.mark.parametrize("size", SIZE_IDS)
def test_no_two_labels_overlap_and_all_stand_in_view(result, size):
    T = result[size]["tall"]
    back, = got(T, "back")
    for name, s in [("home", T["home"])] + [(f"step {x['f']}", x) for x in T["steps"]] + [("after the way back", back)]:
        assert s["overlaps"] == [], f"{name}: {s['overlaps']}"
        assert s["outside"] == [], f"{name}: a label stands outside the view: {s['outside']}"
    assert T["home"]["labels"] > 0


@pytest.mark.parametrize("size", SIZE_IDS)
def test_the_rail_shows_the_page_a_frame_and_marks_and_moves_the_view(result, size):
    T = result[size]["tall"]
    r = T["home"]["rail"]
    assert r and not r["hidden"] and 28 <= r["w"] <= 36 and near(r["h"], T["home"]["port"]["h"]), r
    assert r["text"] == "", "no words on the rail"
    assert r["c"] > 0 and r["k"] > 0, "a mark for each change, a mark for each kept part"
    assert near(r["win"]["y"], r["y"]) and 0 < r["win"]["h"] < r["h"], "the frame shows the part in view, at the top"
    e = T["end"]["rail"]
    assert near(e["win"]["b"], e["b"], 3), "the frame is at the bottom at the end of the page"
    click, drag = got(T, "railClick", "railDrag")
    mid = click["rail"]
    assert abs((mid["win"]["y"] + mid["win"]["h"] / 2) - (mid["y"] + mid["h"] / 2)) < mid["h"] * .06, "a click on the rail puts the view there"
    d = drag["rail"]
    assert abs((d["win"]["y"] + d["win"]["h"] / 2) - (d["y"] + d["h"] * .8)) < d["h"] * .06, "a drag on the rail follows the pointer"


@pytest.mark.parametrize("size", SIZE_IDS)
def test_the_way_back_from_a_change_returns_to_the_home_view_at_its_height(result, size):
    T = result[size]["tall"]
    before, opened, nxt, back = got(T, "before", "opened", "next", "back")
    assert before["sharp"]["y"] < before["port"]["y"] - 500
    assert opened["cam"] != before["cam"], "a change moves to its part"
    assert nxt["cam"] != opened["cam"], "the arrow key moves to the next change"
    assert back["cam"] == before["cam"], "Escape returns to the same home view"


@pytest.mark.parametrize("size", SIZE_IDS)
def test_a_pinch_a_drag_and_a_change_of_the_window_size_on_a_tall_page(result, size):
    T = result[size]["tall"]
    zoom, drag, home2, small, restored = got(T, "zoom", "drag", "home2", "small", "restored")
    assert zoom["sharp"]["w"] > T["home"]["sharp"]["w"] + 5, "Ctrl and the wheel bring it closer"
    assert drag["sharp"]["y"] != zoom["sharp"]["y"], "a drag moves it"
    assert home2["sharp"]["w"] == pytest.approx(T["home"]["sharp"]["w"], abs=1), "Escape from the zoom returns to the home width"
    assert small["rail"] and small["rail"]["hidden"] is False and small["sharp"]["y"] <= small["port"]["y"] + 1 and small["sharp"]["b"] >= small["port"]["b"] - 1, "after a change of the window size the page still fills the stage"
    assert near(restored["sharp"]["w"], T["home"]["sharp"]["w"], 1)


@pytest.mark.parametrize("size", SIZE_IDS)
def test_a_page_that_is_not_tall_keeps_the_whole_picture_and_its_old_ways(result, size):
    N = result[size]["normal"]
    h, w = N["home"], N["wheel1"]
    assert h["rail"] is None or h["rail"]["hidden"] is True, "no rail"
    assert h["sharp"]["h"] <= h["port"]["h"] + 1 and h["sharp"]["y"] == pytest.approx(h["port"]["y"], abs=1), "the whole picture, in view"
    assert w["cam"] == h["cam"] and w["sharp"] == h["sharp"], "the plain wheel does not move it"
