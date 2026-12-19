"""The reading animation of a tall picture (js/reading.js) plays over the part in view at the home view's size, and lands where the result stands.

Driven in headless WebKit against the real entry point (python -m server, fake engine, a reading spread over a few seconds). The texture that the
animation draws is recorded at the WebGL call; the flat picture that it lands on is recorded frame by frame, and compared with the picture of the result.
A picture that is not tall: the whole picture as the texture, the flat picture the size of the result's picture.
Needs PLAYWRIGHT_CORE and node (skipped without). TALL_VIEW_OUT: a folder for the raw answers.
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
const A = JSON.parse(process.argv[2]);
(async () => {
  const b = await webkit.launch(); const out = {};
  /* the first page of a cold WebKit loses its WebGL context; one page is read and closed first, and what it did is recorded */
  { const p = await b.newPage({ viewport: { width: 800, height: 600 } }); const e = []; p.on('console', (m) => { if (m.type() === 'error') e.push(m.text()); });
    try { await p.goto(A.base + '/'); await p.waitForLoadState('networkidle'); await p.waitForTimeout(1500); await p.setInputFiles('#file', A.files.normal); await p.waitForSelector('.sharp2', { timeout: 40000 }); out.warmup = { ok: true, errors: e }; } catch (x) { out.warmup = { ok: false, errors: e, why: x.message.slice(0, 120) }; } await p.close(); }
  for (const [w, h] of A.sizes) {
    for (const kind of ['tall', 'normal']) {
      const p = await b.newPage({ viewport: { width: w, height: h } }); const errors = [];
      try {
      p.on('pageerror', (e) => errors.push(e.message)); p.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
      await p.addInitScript(() => {
        window.__tex = []; const o = WebGL2RenderingContext.prototype.texImage2D;
        WebGL2RenderingContext.prototype.texImage2D = function (...a) { const s = a[a.length - 1]; window.__tex.push([s.width || s.naturalWidth, s.height || s.naturalHeight, s.tagName]); return o.apply(this, a); };
        window.__land = []; const tick = () => { const f = document.querySelector('.stage2.landing .flat5'); if (f) { const r = f.getBoundingClientRect(); window.__land.push([r.x, r.y, r.width, r.height]); } requestAnimationFrame(tick); }; requestAnimationFrame(tick);
      });
      await p.goto(A.base + '/'); await p.waitForLoadState('networkidle'); await p.waitForTimeout(1500); await p.setInputFiles('#file', A.files[kind]);
      await p.waitForFunction(() => window.__tex.length > 0, null, { timeout: 30000 }); await p.waitForTimeout(600);
      const early = await p.evaluate(() => { const v = document.querySelector('.view').getBoundingClientRect(); return { view: [v.x, v.y, v.width, v.height], tex: window.__tex.slice() }; });
      if (A.out) await p.screenshot({ path: `${A.out}/reading-${kind}-${w}x${h}.png` });
      await p.waitForSelector('.sharp2', { timeout: 60000 }); await p.waitForTimeout(800);
      const late = await p.evaluate(() => { const r = document.querySelector('.sharp2').getBoundingClientRect(); return { sharp: [r.x, r.y, r.width, r.height], land: window.__land.slice(-1)[0] || null, lands: window.__land.length }; });
      out[`${kind}-${w}x${h}`] = { ...early, ...late, errors };
      } catch (e) { out[`${kind}-${w}x${h}`] = { crash: e.message.slice(0, 300), errors }; }
      await p.close();
    }
  }
  await b.close(); console.log('@@result ' + JSON.stringify(out));
})();
"""


def band(w, h):
    im = Image.new("RGB", (w, h), (246, 244, 240))
    d = ImageDraw.Draw(im)
    for i in range(0, h, 900):
        d.rectangle([0, i, w, i + 899], fill=[(236, 232, 226), (28, 32, 44), (250, 250, 250), (214, 226, 238)][(i // 900) % 4])
        d.rectangle([160, i + 120, w - 160, i + 220], fill=(120, 120, 130))
    b = io.BytesIO()
    im.save(b, "JPEG", quality=80)
    return b.getvalue()


@pytest.fixture
def served(tmp_path):
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    log = (tmp_path / "server.log").open("w")
    proc = subprocess.Popen([sys.executable, "-m", "server"], cwd=Path(__file__).resolve().parents[2], stdout=log, stderr=subprocess.STDOUT,
                            env={**os.environ, "PORT": str(port), "PORT_STRICT": "1", "STUDIO_HOME": str(tmp_path / "home"), "LEAN_FAKE_DELAY": "5"})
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
    if _ANSWER:
        return _ANSWER["r"]
    core = os.environ.get("PLAYWRIGHT_CORE")
    if not core or not shutil.which("node"):
        pytest.skip("PLAYWRIGHT_CORE or node is missing")
    keep = os.environ.get("TALL_VIEW_OUT")
    out = Path(keep) if keep else tmp_path
    out.mkdir(parents=True, exist_ok=True)
    files = {}
    for k, (w, h) in {"tall": (1440, 7200), "normal": (1440, 900)}.items():
        files[k] = str(out / f"read-{k}.jpg")
        Path(files[k]).write_bytes(band(w, h))
    js = out / "tall_reading_driver.js"
    js.write_text(DRIVER)
    arg = {"base": served, "files": files, "sizes": SIZES, "out": str(out) if keep else None}
    env = {**os.environ, "PLAYWRIGHT_CORE": core, "PLAYWRIGHT_BROWSERS_PATH": os.path.join(pwd.getpwuid(os.getuid()).pw_dir, "Library", "Caches", "ms-playwright")}
    p = subprocess.run(["nice", "node", str(js), json.dumps(arg)], capture_output=True, text=True, timeout=400, env=env)
    (out / "tall_reading_answer.txt").write_text(p.stdout + "\n--- stderr\n" + p.stderr)
    line = [x for x in p.stdout.splitlines() if x.startswith("@@result ")]
    assert line, f"the driver gave no answer: {p.stderr[-600:]}"
    _ANSWER["r"] = json.loads(line[0][9:])
    return _ANSWER["r"]


KEYS = [f"{k}-{w}x{h}" for w, h in SIZES for k in ("tall", "normal")]


@pytest.mark.parametrize("size", [f"{w}x{h}" for w, h in SIZES])
def test_the_animation_of_a_tall_picture_plays_over_the_part_in_view(result, size):
    R = result["tall-" + size]
    assert "crash" not in R, R["crash"]
    assert not R["errors"], R["errors"]
    assert R["tex"], "the animation drew a texture"
    tw, th, tag = R["tex"][-1]
    vx, vy, vw, vh = R["view"]
    assert tag == "CANVAS" and th / tw < 2, f"the texture is the part in view, not the whole page squeezed (it is {tw} by {th})"
    assert th / tw == pytest.approx(vh / (vw - 40), rel=.06), "the part in view has the shape of the stage at the home view's width"


@pytest.mark.parametrize("size", [f"{w}x{h}" for w, h in SIZES])
def test_the_animation_of_a_tall_picture_lands_on_the_home_view_of_the_result(result, size):
    R = result["tall-" + size]
    assert "crash" not in R, R["crash"]
    assert R["land"], "the reading ended on a flat picture"
    lx, ly, lw, lh = R["land"]
    sx, sy, sw, sh = R["sharp"]
    assert lw == pytest.approx(sw, abs=2) and lx == pytest.approx(sx, abs=2) and ly == pytest.approx(sy, abs=2), (R["land"], R["sharp"])
    assert lh == pytest.approx(R["view"][3], abs=2), "it lands as high as the stage"


@pytest.mark.parametrize("size", [f"{w}x{h}" for w, h in SIZES])
def test_a_picture_that_is_not_tall_is_read_whole_as_before(result, size):
    R = result["normal-" + size]
    assert "crash" not in R, R["crash"]
    assert not R["errors"], R["errors"]
    tw, th, tag = R["tex"][-1]
    assert (tw, th, tag) == (1440, 900, "IMG"), "the whole picture is the texture"
    assert R["land"] == pytest.approx(R["sharp"], abs=2), "it lands on the picture of the result"
