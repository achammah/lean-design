"""The two lines of the badge under the score (js/assess.js data(), js/stage.js), read from a stand-in reading that carries the fields.

`tuned` (the person has tuned) with the taste off: the badge reads "Tool" with the link "Tune". The taste on and `moved_by` (the rules that moved the
score): a line under the badge reads "Moved by" and the names of the two rules. Without the fields neither line shows.
The stand-in: the real server's reading of a picture, with the fields added to the answer of /api/assessments/<id> by the browser driver.
"""
import json
import os
import pwd
import shutil
import subprocess
import urllib.request
from pathlib import Path

import pytest

from tests.server.test_tall_reading import band, served  # noqa: F401  (the fixture of the real server)

DRIVER = r"""
const { webkit } = require(process.env.PLAYWRIGHT_CORE);
const A = JSON.parse(process.argv[2]);
(async () => {
  const b = await webkit.launch(); const out = {};
  for (const [name, patch] of Object.entries(A.cases)) {
    const p = await b.newPage({ viewport: { width: 1232, height: 745 } }); const errors = [];
    p.on('pageerror', (e) => errors.push(e.message));
    await p.route(`**/api/assessments/${A.id}`, async (r) => { const j = await (await r.fetch()).json(); await r.fulfill({ json: { ...j, ...patch } }); });
    await p.goto(A.base + '/#/a/' + A.id); await p.waitForSelector('.stage2 .side.l .top', { timeout: 20000 }); await p.waitForTimeout(500);
    out[name] = await p.evaluate(() => { const L = [...document.querySelectorAll('.side.l .top .by3')]; return { lines: L.map((e) => e.textContent.trim()), tune: [...document.querySelectorAll('.side.l .top .by3 a')].map((a) => a.getAttribute('href')), moved: document.querySelectorAll('.by3.moved').length, errors: 0 }; });
    out[name].errors = errors; await p.close();
  }
  await b.close(); console.log('@@result ' + JSON.stringify(out));
})();
"""
NAMES = [{"rule": "A.1", "name": "Short lines of text", "delta": 1.4}, {"rule": "B.2", "name": "One clear action", "delta": -0.8}, {"rule": "C.3", "name": "A third rule", "delta": 0.3}]
CASES = {"none": {}, "tuned_taste_off": {"tuned": True, "score_by": "tool"}, "taste_on": {"tuned": True, "score_by": "mine", "score_mine": 70, "moved_by": NAMES[:2]},
         "taste_on_nothing_moved": {"tuned": True, "score_by": "mine", "score_mine": 70, "moved_by": []}, "taste_on_three": {"score_by": "mine", "score_mine": 70, "moved_by": NAMES}}
_ANSWER = {}


@pytest.fixture
def result(served, tmp_path):  # noqa: F811
    if _ANSWER:
        return _ANSWER["r"]
    core = os.environ.get("PLAYWRIGHT_CORE")
    if not core or not shutil.which("node"):
        pytest.skip("PLAYWRIGHT_CORE or node is missing")
    keep = os.environ.get("TALL_VIEW_OUT")
    out = Path(keep) if keep else tmp_path
    out.mkdir(parents=True, exist_ok=True)
    rq = urllib.request.Request(served + "/api/assess", data=band(1440, 900), headers={"Content-Type": "image/jpeg"})
    aid = json.loads(urllib.request.urlopen(rq, timeout=60).read())["id"]
    js = out / "tuned_lines_driver.js"
    js.write_text(DRIVER)
    env = {**os.environ, "PLAYWRIGHT_CORE": core, "PLAYWRIGHT_BROWSERS_PATH": os.path.join(pwd.getpwuid(os.getuid()).pw_dir, "Library", "Caches", "ms-playwright")}
    p = subprocess.run(["nice", "node", str(js), json.dumps({"base": served, "id": aid, "cases": CASES})], capture_output=True, text=True, timeout=200, env=env)
    (out / "tuned_lines_answer.txt").write_text(p.stdout + "\n--- stderr\n" + p.stderr)
    line = [x for x in p.stdout.splitlines() if x.startswith("@@result ")]
    assert line, f"the driver gave no answer: {p.stderr[-600:]}"
    _ANSWER["r"] = json.loads(line[0][9:])
    return _ANSWER["r"]


def test_without_the_fields_neither_line_shows(result):
    r = result["none"]
    assert not r["errors"] and r["lines"] == [] and r["moved"] == 0, r


def test_tuned_with_the_taste_off_the_badge_reads_tool_with_the_link_tune(result):
    r = result["tuned_taste_off"]
    assert r["lines"] == ["ToolTune"] and r["tune"] == ["#/tune"] and r["moved"] == 0, r


def test_taste_on_a_line_under_the_badge_names_the_two_rules_that_moved_the_score(result):
    r = result["taste_on"]
    assert r["moved"] == 1 and any(x.startswith("Moved by") and "Short lines of text" in x and "One clear action" in x for x in r["lines"]), r
    assert not any("Tool" == x[:4] and "Tune" in x and "Mine" not in x for x in r["lines"]), "the badge is Mine, not Tool"


def test_taste_on_but_nothing_moved_the_score_shows_no_line(result):
    r = result["taste_on_nothing_moved"]
    assert r["moved"] == 0 and not any("Moved by" in x for x in r["lines"]), r


def test_only_two_names_are_shown(result):
    r = result["taste_on_three"]
    assert any("One clear action" in x for x in r["lines"]) and not any("A third rule" in x for x in r["lines"]), r
