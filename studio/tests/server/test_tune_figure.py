"""Tune: one figure, one value, and words that say what they measure.

Part 1 (server): the state names the picks that the agreement figure beside the live pick count comes from, and says when a newer fit runs. Part 2 (page): words a first-time visitor doubts, read in headless WebKit
(PLAYWRIGHT_CORE names playwright-core; the tests skip when it is not set). Each test makes its own pool in the temporary folder."""
import json
import os
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest

from server import taste, taste_seed
from test_taste_server import FakeEngine, make_source, play

STUDIO = Path(__file__).resolve().parents[2]
PW = os.environ.get("PLAYWRIGHT_CORE")
REAL_HOME = os.environ["HOME"]  # the browsers of Playwright live there; the fixtures point HOME elsewhere


@pytest.fixture
def pool(env):
    taste_seed.seed(*make_source(env))
    return taste.pool()


@pytest.fixture(autouse=True)
def no_fit_left_running():
    yield
    taste.wait_fits()


class Gated(FakeEngine):
    """Each fit waits for its own gate; its agreement is 0.50 + picks/100 (30 picks: 0.80, 40 picks: 0.90)."""

    def __init__(self):
        super().__init__()
        self.gates = {}
        self.started = threading.Event()

    def gate(self, n):
        return self.gates.setdefault(n, threading.Event())

    def fit(self, picks, readings, prior, groups=5, seed=17):
        n = len(picks)
        self.started.set()
        self.gate(n).wait(20)
        r = super().fit(picks, readings, prior, groups, seed)
        r["agreement"] = {"mine": round(0.5 + n / 100, 2), "prior": round(0.43 + n / 100, 2), "n": 100}
        return r


def until(cond, what, secs=10):
    end = time.time() + secs
    while time.time() < end:
        v = cond()
        if v:
            return v
        time.sleep(0.05)
    raise AssertionError("never happened: " + what)


def drive_slow_first_fit(client, monkeypatch):
    """30 picks start a fit that waits; 10 more picks come meanwhile; the first fit ends, then a fit for 40 starts and waits."""
    e = Gated()
    monkeypatch.setattr(taste, "_engine", lambda: e)
    play(client, 30)
    until(e.started.is_set, "the first fit started")
    play(client, 10)
    return e


# ---------------------------------------------------------------- part 1: the figure beside the count
def test_the_figure_beside_40_picks_is_the_fit_of_30_picks(client, pool, monkeypatch):
    """The reading of the code, shown: with a slow first fit and ten picks meanwhile, the state holds counted 40 and the
    figure of the fit on 30 picks; only when the fit for 40 ends does the figure change."""
    e = drive_slow_first_fit(client, monkeypatch)
    e.gate(30).set()
    s = until(lambda: (lambda st: st if st["fitted_on"] == 30 else None)(client.get("/api/tune/state").json()), "the fit on 30 stored")
    until(lambda: 40 in e.gates, "the fit for 40 started")
    assert s["counted"] == 40 and s["agreement"]["mine"] == 0.8 and s["agreement"]["house"] == 0.73  # 80 of 100, before tuning 73
    e.gate(40).set()
    taste.wait_fits()
    s = client.get("/api/tune/state").json()
    assert s["counted"] == 40 and s["fitted_on"] == 40 and s["agreement"]["mine"] == 0.9 and s["agreement"]["house"] == 0.83
    assert e.fit_calls == [30, 40]


def test_the_figure_names_its_picks_and_a_newer_fit_says_so(client, pool, monkeypatch):
    e = drive_slow_first_fit(client, monkeypatch)
    e.gate(30).set()
    until(lambda: client.get("/api/tune/state").json()["fitted_on"] == 30, "the fit on 30 stored")
    until(lambda: 40 in e.gates, "the fit for 40 started")
    s = client.get("/api/tune/state").json()
    assert s["counted"] == 40 and s["agreement"]["picks"] == 30  # the figure says which picks it comes from
    assert s["refit_for"] == 40  # and that a newer fit runs for a higher count
    e.gate(40).set()
    taste.wait_fits()
    s = client.get("/api/tune/state").json()
    assert s["agreement"]["picks"] == 40 and s["refit_for"] is None


def test_the_figure_has_no_newer_fit_to_name_when_none_runs(client, pool, monkeypatch):
    e = FakeEngine()
    monkeypatch.setattr(taste, "_engine", lambda: e)
    play(client, 30)
    taste.wait_fits()
    s = client.get("/api/tune/state").json()
    assert s["refit_for"] is None and s["agreement"]["picks"] == 30
    play(client, 5)  # counted 35: no fit is due, none runs, the figure still says 30
    s = client.get("/api/tune/state").json()
    assert s["counted"] == 35 and s["refit_for"] is None and s["agreement"]["picks"] == 30


# ---------------------------------------------------------------- (d) and (e), server side
def test_the_state_gives_the_bounds_of_a_weight_from_the_fit_code(client, pool):
    et = pytest.importorskip("engine.taste")
    b = client.get("/api/tune/state").json()["bounds"]
    assert b == {"weight": [et.WEIGHT_RANGE[0], et.WEIGHT_RANGE[1]]}


def test_a_tuning_time_says_the_zone_of_the_server(client, pool):
    old = os.environ.get("TZ")
    os.environ["TZ"] = "Asia/Tokyo"
    time.tzset()
    try:
        play(client, 2)
        client.post("/api/tune/reset")
        at = client.get("/api/tune/tunings").json()[1]["at"]
        assert at.endswith("+09:00"), at
        assert time.strptime(at[:19], "%Y-%m-%dT%H:%M:%S")  # an ISO time, which a browser puts into its own zone
    finally:
        if old is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = old
        time.tzset()


# ---------------------------------------------------------------- part 2: the words, read in a browser
PROBE = r"""
const pw = require(process.env.PLAYWRIGHT_CORE); const fs = require('fs');
(async () => {
  const a = JSON.parse(process.argv[1]);
  const b = await pw.webkit.launch(); const c = await b.newContext({ viewport: { width: a.width || 1500, height: a.height || 940 }, timezoneId: a.tz || 'UTC' });
  const p = await c.newPage();
  for (const [k, v] of Object.entries(a.over || {})) await p.route('**/api/tune/' + k, (r) => r.request().method() === 'GET' ? r.fulfill({ json: v }) : r.continue());
  await p.goto(a.base + (a.hash || '/#/tune')); await p.waitForSelector(a.waitFor || '.tlead'); await p.waitForTimeout(a.wait || 1800);
  if (a.click) { await p.click(a.click); await p.waitForTimeout(600); }
  const out = await p.evaluate(() => {
    const t = (q) => { const e = document.querySelector(q); return e ? e.textContent.trim() : null; };
    return {
      lead: t('.tlead'), dt: t('.tagree dt'), dd_b: t('.tagree dd b'), dd_span: t('.tagree dd span'), dd_small: t('.tagree dd small'), dd_small2: t('.tagree dd small:nth-of-type(2)'), dd: t('.tagree dd'), upd: t('.tagree dd em'),
      up: [...document.querySelectorAll('.tmu li')].map((l) => l.textContent.trim()), down: [...document.querySelectorAll('.tmd li')].map((l) => l.textContent.trim()),
      tunings: [...document.querySelectorAll('.ttl li')].map((l) => ({ text: l.textContent.trim(), small: (l.querySelector('small') || {}).textContent, use: !!l.querySelector('[data-tid]') })),
      width: document.documentElement.scrollWidth,
      weightsBtn: t('.tweights'), reset: t('.treset'), useTitle: (document.querySelector('[data-tid]') || {}).title || null, useLabel: (document.querySelector('[data-tid]') || {}).getAttribute && (document.querySelector('[data-tid]') || { getAttribute: () => null }).getAttribute('aria-label'),
      corr: (document.querySelector('.corrbtn') || {}).title || null,
      dlg: (() => { const d = document.querySelector('dialog[open]'); return d ? d.innerText : null; })(),
      legend: [...document.querySelectorAll('dialog[open] .tleg div')].map((d) => d.textContent.trim()),
      wrows: [...document.querySelectorAll('dialog[open] ol li')].map((l) => l.textContent.trim()),
    };
  });
  if (a.js) out.js = await p.evaluate(a.js);
  if (a.shot) await p.screenshot({ path: a.shot });
  await b.close(); console.log(JSON.stringify(out));
})().catch((e) => { console.error(String(e && e.stack || e)); process.exit(1); });
"""


@pytest.fixture
def site(tmp_path_factory, env):
    """A real server on a free port, its own data folder with the studio's 24 designs, the clock of UTC. Stopped by its pid."""
    if not PW:
        pytest.skip("PLAYWRIGHT_CORE is not set")
    home = tmp_path_factory.mktemp("home")
    seed = STUDIO / "tune" / "seed"
    subprocess.run([sys.executable, "-m", "server.taste_seed", str(seed / "pool.json"), str(seed / "pics"), str(seed / "readings.json")], cwd=STUDIO,
                   env={**os.environ, "STUDIO_HOME": str(home)}, check=True, capture_output=True, text=True, timeout=120)
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    log = (home / "server.log").open("w")
    proc = subprocess.Popen([sys.executable, "-m", "server"], cwd=STUDIO, stdout=log, stderr=subprocess.STDOUT,
                            env={**os.environ, "STUDIO_HOME": str(home), "PORT": str(port), "PORT_STRICT": "1", "LEAN_ENGINE": "fake", "LEAN_RULES": "fake", "TZ": "UTC", "HOME": str(home)})
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(100):
            try:
                import urllib.request
                urllib.request.urlopen(base + "/api/health", timeout=1).read()
                break
            except Exception:
                time.sleep(0.2)
        else:
            raise AssertionError("the server did not start: " + (home / "server.log").read_text()[-500:])
        yield {"base": base, "home": home}
    finally:
        proc.terminate()
        proc.wait(20)
        log.close()


def look(site, over=None, **kw):
    r = subprocess.run(["node", "-e", PROBE, json.dumps({"base": site["base"], "over": over or {}, **kw})], capture_output=True, text=True, timeout=120,
                       env={**os.environ, "PLAYWRIGHT_CORE": PW, "HOME": REAL_HOME})
    assert r.returncode == 0, r.stderr[-800:]
    return json.loads(r.stdout)


def state_json(**kw):
    s = {"picks": 40, "counted": 40, "skips": 0, "start": 30, "settled": 200, "agreement": {"mine": 0.75, "house": 0.68, "n": 100, "picks": 40},
         "self": {"repeats": 0, "same": 0}, "moved": [], "example": None, "use": True, "fit": {"status": "ready", "text": "Fitted on 40 picks."},
         "house": {"picks": 0, "usable": None, "agreement": {"mine": None, "prior": None, "n": 0}}, "fitted_on": 40, "screens": [], "usable": True, "why": None,
         "refit_for": None, "bounds": {"weight": [0.25, 4.0]}}
    s.update(kw)
    return s


def weights_json():
    rows = [{"rule": f"U{i}", "name": f"Up {i}", "say": f"Up {i}", "kind": "fault", "default": 2.0, "house": 2.0, "mine": 8.0 if i < 3 else 3.0} for i in range(4)]
    rows += [{"rule": f"D{i}", "name": f"Down {i}", "say": f"Down {i}", "kind": "fault", "default": 4.0, "house": 4.0, "mine": 1.0 if i < 2 else 2.0} for i in range(4)]
    return rows


def test_a_the_agreement_line_reads_predicts_then_the_figure_then_the_tool_alone_then_the_picks(site):
    r = look(site, {"state": state_json(), "weights": weights_json(), "tunings": []})
    assert (r["dt"], r["dd_b"], r["dd_span"], r["dd_small"]) == ("Predicts my picks", "75", "the tool alone 68", "of picks it had not seen")
    assert "of 100" in r["dd"] and r["dd_small2"] == "from 40 picks"


def test_part1_the_panel_says_when_a_newer_fit_runs_in_three_words_at_most(site):
    s = state_json(counted=40, refit_for=40, agreement={"mine": 0.8, "house": 0.73, "n": 100, "picks": 30}, fitted_on=30)
    r = look(site, {"state": s, "weights": weights_json(), "tunings": []})
    assert r["dd_small"] == "of picks it had not seen" and r["dd_small2"] == "from 30 picks" and r["dd_b"] == "80" and r["dd_span"] == "the tool alone 73"
    assert r["upd"] and len(r["upd"].split()) <= 3 and "40" in r["upd"]
    r2 = look(site, {"state": state_json(), "weights": weights_json(), "tunings": []})
    assert r2["upd"] is None  # nothing runs: nothing is said


def test_b_the_opening_line_says_the_site_starts_to_learn_and_keep_picking_stays(site):
    r = look(site, {"state": state_json(picks=0, counted=0, usable=None, agreement={"mine": None, "house": None, "n": 0}, fitted_on=None, fit={"status": "waiting", "text": ""}, use=False), "tunings": []})
    assert r["lead"] == "Pick the design you like more. From 30 picks the site starts to learn your taste."
    s = state_json(usable=False, use=False, why="It does not pick better than the tool.", fitted_on=None, fit={"status": "unusable", "text": "x"})
    r = look(site, {"state": s, "tunings": []})
    assert r["lead"] == "Keep picking. The site tries again every 10 picks."


def test_c_a_tuning_never_usable_has_no_use_button_and_says_not_used(site):
    base = {"at": "2026-12-18T19:07:10+00:00", "agreement": None, "name": None}
    L = [{"id": "current", "at": None, "picks": 0, "usable": None, "agreement": None, "name": None},
         {"id": "20261218-190710", "picks": 60, "usable": False, **base}, {"id": "20261218-180710", "picks": 40, "usable": True, **base},
         {"id": "20261218-170710", "picks": 12, "usable": None, **base}]
    r = look(site, {"tunings": L})
    by = {t["text"]: t for t in r["tunings"]}
    assert [(t["use"], "not used" in t["text"]) for t in r["tunings"]] == [(False, True), (True, False), (False, True)]


def test_d_a_weight_at_the_highest_or_lowest_multiple_says_so(site):
    r = look(site, {"state": state_json(), "weights": weights_json(), "tunings": []})
    assert [x.split("×")[1] for x in r["up"]] == ["4.0, the most", "4.0, the most", "4.0, the most", "1.5"]
    assert [x.split("×")[1] for x in r["down"]] == ["0.3, the least", "0.3, the least", "0.5", "0.5"]


def test_e_every_time_in_the_list_is_in_the_visitors_zone(site):
    """The server runs in UTC; the visitor is in Auckland (+13 in December). 19:07 UTC is 08:07 on the 19th for them."""
    d = site["home"] / "data" / "tune" / "people" / "own"
    d.mkdir(parents=True, exist_ok=True)
    (d / "picks-20261218-190710.jsonl").write_text(json.dumps({"a": "x", "b": "y", "winner": "x"}) + "\n")
    (d / "weights-20261218-190710.json").write_text(json.dumps({"weights": {"R": 1}, "usable": True, "picks": 1}))
    r = look(site, tz="Pacific/Auckland")
    assert len(r["tunings"]) == 1 and r["tunings"][0]["use"] is True
    assert "19 Dec 08:07" in r["tunings"][0]["text"], r["tunings"]
    r = look(site, tz="America/Los_Angeles")
    assert "18 Dec 11:07" in r["tunings"][0]["text"], r["tunings"]


# ================================================================ a state with the figure
def kit_state(**kw):
    return state_json(**kw)


def test_u1_the_figure_says_what_the_100_is_and_the_list_says_75_of_100(site):
    L = [{"id": "current", "at": None, "picks": 0, "usable": None, "agreement": None, "name": None},
         {"id": "20261218-190710", "at": "2026-12-18T19:07:10+00:00", "picks": 40, "usable": True, "agreement": {"mine": 0.75, "prior": 0.68, "n": 100}, "name": None}]
    r = look(site, {"state": state_json(), "weights": weights_json(), "tunings": L})
    assert r["dd_small"] == "of picks it had not seen"
    assert r["tunings"][0]["small"] == "40 picks \u00b7 75 of 100"


def test_u2_before_the_first_figure_the_lead_says_when_the_next_try_is(site):
    s = state_json(counted=30, picks=30, usable=None, use=False, fitted_on=None, agreement={"mine": None, "house": None, "n": 0, "picks": None}, fit={"status": "running", "text": ""}, next_fit=40)
    assert look(site, {"state": s, "tunings": []})["lead"] == "The site is learning your taste. Next try at 40 picks."
    s["next_fit"] = 50
    assert look(site, {"state": s, "tunings": []})["lead"] == "The site is learning your taste. Next try at 50 picks."


def test_u3_a_pill_opens_the_weights_list(site):
    r = look(site, {"state": state_json(), "weights": weights_json(), "tunings": []}, click=".tweights")
    assert r["weightsBtn"] == "Weights" and r["dlg"] and "Weights" in r["dlg"]


def test_u5_and_u7_the_weights_list_words(site):
    s = state_json(**{"self": {"repeats": 4, "same": 4}})
    r = look(site, {"state": s, "weights": weights_json(), "tunings": []}, click=".tweights")
    assert any(x.startswith("Same pick twice") and "4 of 4 pairs" in x for x in r["legend"]) and not any("Repeated pairs" in x for x in r["legend"])
    row = next(x for x in r["wrows"] if x.startswith("Up 0"))
    assert "8.0 \u00b7 \u00d74.0" in row and "2.0" in row
    assert any(x.startswith("Down 0") and "1.0 \u00b7 \u00d70.3" in x for x in r["wrows"])


def test_u6_both_headings_of_the_panel_are_reachable_at_1500_by_950(site):
    js = """(() => { const P = document.querySelector('.ttaste'); P.scrollTop = 99999; const h = document.querySelector('.tml').getBoundingClientRect(), l = [...document.querySelectorAll('.tmd li')].pop().getBoundingClientRect(), f = P.getBoundingClientRect(); return { canScroll: P.scrollHeight > P.clientHeight, headBottom: h.bottom, lastBottom: l.bottom, panelBottom: f.bottom, vh: innerHeight, over: P.scrollHeight - P.clientHeight }; })()"""
    r = look(site, {"state": state_json(), "weights": weights_json(), "tunings": []}, width=1500, height=950, js=js)["js"]
    assert r["lastBottom"] <= r["vh"] and r["headBottom"] > 0 and r["lastBottom"] <= r["panelBottom"] + 1, r


def test_u8_use_says_what_it_does(site):
    L = [{"id": "current", "at": None, "picks": 0, "usable": None, "agreement": None, "name": None},
         {"id": "20261218-190710", "at": "2026-12-18T19:07:10+00:00", "picks": 40, "usable": True, "agreement": None, "name": None}]
    r = look(site, {"tunings": L})
    assert r["useTitle"] == "Use this tuning" and r["useLabel"] == "Use this tuning"


def test_u9_the_reset_is_named_for_what_it_does_until_a_tuning_is_on(site):
    off = state_json(picks=5, counted=5, usable=None, use=False, fitted_on=None, agreement={"mine": None, "house": None, "n": 0, "picks": None}, fit={"status": "waiting", "text": ""})
    assert look(site, {"state": off, "tunings": []})["reset"] == "Set my picks aside"
    assert look(site, {"state": state_json(), "weights": weights_json(), "tunings": []})["reset"] == "Reset my tuning"


def test_u10_the_correct_button_says_what_it_corrects(site):
    import urllib.request
    from PIL import Image
    import io
    b = io.BytesIO()
    Image.new("RGB", (900, 600), (240, 240, 250)).save(b, "PNG")
    req = urllib.request.Request(site["base"] + "/api/assess", data=b.getvalue(), headers={"content-type": "image/png"})
    aid = json.load(urllib.request.urlopen(req, timeout=120))["id"]
    r = look(site, hash=f"/#/a/{aid}", waitFor=".corrbtn")
    assert r["corr"] == "Correct this reading"


def real_reading(et, rules):
    a = {"id": "u11", "at": "2026-12-18 10:00:00", "score": 0, "screen": {"id": "x", "name": "Screen"}, "size": [300, 600], "marks": {}, "tally": {},
         "verdicts": {r: {"v": v, "p": 0.9} for r, v in zip(rules, ["broken", "broken", "broken", "partly", "partly", "kept"])}}
    a["score"] = et.score(a, None)
    a["improvements"] = [{"id": i + 1, "rank": i + 1, "title": f"Fix {r}", "rules": [r], "points": 1.0, "where": [], "level": "first"} for i, r in enumerate(rules[:5])]
    return a


def put_profile(et, rules, mult):
    from PIL import Image
    w = dict(et.default_weights())
    for r, m in mult.items():
        w[r] = w[r] * m
    d = taste.root() / "people" / "own"
    d.mkdir(parents=True, exist_ok=True)
    (d / "weights.json").write_text(json.dumps({"weights": w, "gains": {}, "usable": True, "why": None, "picks": 40, "agreement": {"mine": 0.7, "prior": 0.6, "n": 9}}))
    (d / "picks.jsonl").write_text(json.dumps({"a": "s0-d00", "b": "s0-d01", "winner": "s0-d00"}) + "\n")


def test_u11_the_points_follow_the_persons_weights_and_add_up_to_their_score(client, pool, env):
    et = pytest.importorskip("engine.taste")
    from PIL import Image
    from server import store
    rules = sorted(et.default_weights())[:6]
    a = real_reading(et, rules)
    store.save(a, Image.new("RGB", (30, 60)))
    tool = client.get("/api/assessments/u11").json()
    assert [i["points"] for i in tool["improvements"]] == [1.0] * 5 and tool["score_by"] == "tool"  # no profile: as stored
    put_profile(et, rules, {rules[2]: 3.0, rules[0]: 0.5})
    mine = client.get("/api/assessments/u11").json()
    assert mine["score_by"] == "mine" and mine["score"] != tool["score"]
    pts = [i["points"] for i in mine["improvements"]]
    assert pts != [1.0] * 5 and pts == sorted(pts, reverse=True)  # other points, ordered by them
    assert [i["rank"] for i in mine["improvements"]] == [1, 2, 3, 4, 5]
    assert abs(sum(pts) - (100 - mine["score"])) <= 0.6  # the points of disjoint changes add up to what the score lacks (rounding to 0.1)
    assert mine["improvements"][0]["rules"] == [rules[2]] and mine["improvements"][0]["points_tool"] == 1.0
    assert abs(sum(et.points(a, i["rules"], json.loads((taste.root() / "people" / "own" / "weights.json").read_text())) for i in mine["improvements"]) - sum(pts)) < 0.6


def test_u12_the_two_rules_that_moved_the_score_most(client, pool, env):
    et = pytest.importorskip("engine.taste")
    from PIL import Image
    from server import store
    rules = sorted(et.default_weights())[:6]
    store.save(real_reading(et, rules), Image.new("RGB", (30, 60)))
    assert "moved_by" not in client.get("/api/assessments/u11").json() or client.get("/api/assessments/u11").json()["moved_by"] == []
    put_profile(et, rules, {rules[2]: 3.0, rules[0]: 0.5, rules[1]: 1.2})
    m = client.get("/api/assessments/u11").json()["moved_by"]
    assert len(m) == 2 and m[0]["rule"] == rules[2] and m[1]["rule"] == rules[0]  # the largest change of weight first
    assert all(x["name"] and x["delta"] != 0 for x in m) and abs(m[0]["delta"]) >= abs(m[1]["delta"])
    names = {c["id"]: c.get("title") for c in __import__("server.service", fromlist=["x"]).rules_list()}
    assert m[0]["name"] == names[rules[2]]
    client.put("/api/tune/use", json={"on": False})
    assert client.get("/api/assessments/u11").json().get("moved_by", []) == []  # taste off: nothing moved the score


def test_u4_the_reading_says_when_a_person_has_tuned_and_the_taste_is_off(client, pool, env):
    et = pytest.importorskip("engine.taste")
    from PIL import Image
    from server import store
    rules = sorted(et.default_weights())[:6]
    store.save(real_reading(et, rules), Image.new("RGB", (30, 60)))
    assert client.get("/api/assessments/u11").json()["tuned"] is False  # never tuned
    put_profile(et, rules, {rules[2]: 3.0})
    assert client.get("/api/assessments/u11").json()["tuned"] is False  # taste on: the badge is Mine
    client.post("/api/tune/reset")
    r = client.get("/api/assessments/u11").json()
    assert r["tuned"] is True and r["score_by"] == "tool"  # picks set aside, no taste on
    assert client.get("/api/assessments").json()["assessments"][0]["tuned"] is True


def test_u2_next_fit_is_the_next_count_a_fit_starts(client, pool, monkeypatch):
    e = FakeEngine()
    monkeypatch.setattr(taste, "_engine", lambda: e)
    assert client.get("/api/tune/state").json()["next_fit"] == 30
    play(client, 30)
    taste.wait_fits()
    assert client.get("/api/tune/state").json()["next_fit"] == 40
    play(client, 5)
    assert client.get("/api/tune/state").json()["next_fit"] == 40


# ================================================================ the narrow window
LONG = "A very long rule name that has to wrap over several lines in a narrow window and never be cut"


def test_b1_at_390_every_rule_name_shows_in_full_and_no_number_overlaps_a_name(site):
    rows = [{"rule": f"U{i}", "name": f"{LONG} {i}", "say": None, "kind": "fault", "default": 3.0, "house": 3.0, "mine": 12.0} for i in range(4)]
    js = """(() => { const out = []; document.querySelectorAll('dialog[open] ol li:not(.twh)').forEach((li) => { const s = li.querySelector('span'), r = s.getBoundingClientRect(); out.push({ cut: s.scrollWidth > s.clientWidth + 1 || s.scrollHeight > s.clientHeight + 1, overlap: [...li.querySelectorAll('em,b')].some((n) => { const q = n.getBoundingClientRect(); return q.left < r.right && q.right > r.left && q.top < r.bottom && q.bottom > r.top; }), lines: Math.round(r.height / parseFloat(getComputedStyle(s).fontSize)) }); }); return out; })()"""
    r = look(site, {"state": state_json(), "weights": rows, "tunings": []}, width=390, height=844, click=".tweights", js=js)["js"]
    assert len(r) == 4 and not any(x["cut"] for x in r) and not any(x["overlap"] for x in r) and all(x["lines"] >= 2 for x in r), r
    w = look(site, {"state": state_json(), "weights": rows, "tunings": []}, width=1500, height=950, click=".tweights", js=js)["js"]
    assert not any(x["overlap"] for x in w)  # wider: one row as before


def test_b2_the_label_stays_on_one_line_and_the_small_text_takes_two_rows_on_the_right(site):
    js = """(() => { const dt = document.querySelector('.tagree dt'), q = [...document.querySelectorAll('.tagree dd small')], f = parseFloat(getComputedStyle(dt).fontSize); return { h: (() => { const g = document.createRange(); g.selectNodeContents(dt); return g.getBoundingClientRect().height / f; })(), n: q.length, align: q.map((x) => getComputedStyle(x).textAlign), tops: q.map((x) => Math.round(x.getBoundingClientRect().top)), rights: q.map((x) => Math.round(x.getBoundingClientRect().right)), dd: Math.round(document.querySelector('.tagree dd').getBoundingClientRect().right) }; })()"""
    r = look(site, {"state": state_json(), "weights": weights_json(), "tunings": []}, width=1500, height=950, js=js)["js"]
    assert r["h"] < 1.8 and r["n"] == 2 and r["align"] == ["right", "right"] and r["tops"][0] < r["tops"][1] and set(r["rights"]) == {r["dd"]}, r
