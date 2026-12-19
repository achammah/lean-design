"""The picture of a site ends at its stated time limit, whatever the page or the browser library does.

The browser work of one picture runs in a child process, in its own process group. A worker that never ends is stopped by the
parent at the deadline; the cancel event stops it at once; the place it held is free again; nothing the page does is read by the parent.
"""
import os
import sys
import tempfile
import threading
import time

import pytest

from server import netguard, shots
from tests.server.test_site_score import png_1440, wired  # noqa: F401  (fixtures of the route tests)

# a worker that turns for ever and has a turning child of its own; it writes both process ids to the file given as the last argument
HANG_SRC = (
    "import os, subprocess, sys\n"
    "g = subprocess.Popen([sys.executable, '-c', 'while True: pass'])\n"
    "open(sys.argv[1], 'w').write('%d %d' % (os.getpid(), g.pid))\n"
    "while True: pass\n"
)
ERR_SRC = "import json, sys\nprint('@@shots ' + json.dumps({'error': 'A made-up sentence.', 'status': 502}), flush=True)\n"
SLOW_UP = 3.0  # seconds; no test in this file reads it (the stated limit of a picture is shots.stated_limit(budget); SHOT_BUDGET, 10 s, is the time one screenshot may take)


def alive(pid):
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def gone(pid, wait=3.0):
    """A stopped process whose parent was stopped with it is reaped by the system a moment later: it counts as gone when it is no longer there within `wait` seconds."""
    end = time.monotonic() + wait
    while alive(pid) and time.monotonic() < end:
        time.sleep(0.05)
    return not alive(pid)


@pytest.fixture(autouse=True)
def real_browser_cache(monkeypatch):
    """The shared fixture of this folder points HOME at an empty folder; the browser stays where the machine keeps it."""
    import pwd
    real = os.path.join(pwd.getpwuid(os.getuid()).pw_dir, "Library", "Caches", "ms-playwright")
    only = os.path.join(tempfile.gettempdir(), f"webkit-only-{os.getuid()}")  # links to WebKit alone: no Chromium of the host can start in a test, in this process or in a worker
    os.makedirs(only, exist_ok=True)
    for name in os.listdir(real):
        if name.startswith(("webkit", "ffmpeg")) and not os.path.exists(os.path.join(only, name)):
            os.symlink(os.path.join(real, name), os.path.join(only, name))
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", only)


@pytest.fixture
def allowed(monkeypatch):
    """A local page, and stand-ins for the first check and the pin, so that its address reaches the worker; the worker itself is the test's.
    Returns the address. (Where no worker is swapped in, the page is what is shown.)"""
    from tests.server.test_site_score import Site, reply

    site = Site(lambda h: reply(h, "<html><body>local</body></html>"))
    monkeypatch.setattr(shots, "_guard_default", lambda u: (True, ""))
    monkeypatch.setattr(netguard, "pin_host", lambda host, port: host)
    yield f"http://127.0.0.1:{site.port}/"
    site.close()


def fast_limits(monkeypatch):
    for name in ("LAUNCH", "LOAD_WAIT", "LOAD_QUIET_MAX", "SCROLL_BUDGET", "SHOT_BUDGET", "EXTRA_PASS", "SECOND_TRY_CLOCK"):
        monkeypatch.setattr(shots, name, 0.0, raising=False)
    monkeypatch.setattr(shots, "MARGIN", 1.0, raising=False)


def stated_limit(budget):
    return shots.stated_limit(budget)


def run_take(args, kwargs):
    out = {}

    def go():
        t = time.monotonic()
        try:
            out["shot"] = shots.take(*args, **kwargs)
        except BaseException as e:  # noqa: BLE001
            out["error"] = e
        out["took"] = time.monotonic() - t

    th = threading.Thread(target=go, daemon=True)
    th.start()
    return th, out


def test_a_worker_that_never_ends_is_stopped_at_the_limit(allowed, monkeypatch, tmp_path):
    fast_limits(monkeypatch)
    pids = tmp_path / "pids"
    monkeypatch.setattr(shots, "_child_command", lambda url, budget, out: [sys.executable, "-c", HANG_SRC, str(pids)], raising=False)
    limit = stated_limit(1.0)
    th, out = run_take((allowed,), {"budget": 1.0})
    th.join(limit + 10)
    assert not th.is_alive(), f"take did not end within the stated limit ({limit:g} s) plus 10 s"
    assert isinstance(out.get("error"), shots.ShotError), out
    assert out["error"].message == shots.TIMEOUT and out["error"].status == 504
    assert out["took"] <= limit + 10
    parent, grand = map(int, pids.read_text().split())
    assert gone(parent) and gone(grand), "the worker and its own child are stopped"


def test_the_place_is_free_after_a_stopped_picture(allowed, monkeypatch, tmp_path):
    fast_limits(monkeypatch)
    monkeypatch.setattr(shots, "_child_command", lambda url, budget, out: [sys.executable, "-c", HANG_SRC, str(tmp_path / "p")], raising=False)
    for _ in range(3):  # more stopped pictures than the two places
        th, out = run_take((allowed,), {"budget": 1.0})
        th.join(stated_limit(1.0) + 10)
        assert not th.is_alive() and isinstance(out.get("error"), shots.ShotError) and out["error"].message == shots.TIMEOUT
    monkeypatch.setattr(shots, "_child_command", lambda url, budget, out: [sys.executable, "-c", ERR_SRC], raising=False)
    th, out = run_take((allowed,), {"budget": 1.0})
    th.join(stated_limit(1.0) + 10)
    assert isinstance(out.get("error"), shots.ShotError) and out["error"].message == "A made-up sentence.", out  # a place was there, the worker answered


def test_the_stated_limit_holds_with_the_constants_at_a_tenth(allowed, monkeypatch, tmp_path):
    """The limit is the formula of the constants block; at a tenth of each it is about a tenth of the real one, so that the test is short."""
    for name in ("LAUNCH", "LOAD_WAIT", "LOAD_QUIET_MAX", "SCROLL_BUDGET", "SHOT_BUDGET", "EXTRA_PASS", "SECOND_TRY_CLOCK", "MARGIN"):
        monkeypatch.setattr(shots, name, getattr(shots, name) / 10)
    monkeypatch.setattr(shots, "_child_command", lambda url, budget, out: [sys.executable, "-c", HANG_SRC, str(tmp_path / "p")], raising=False)
    limit = stated_limit(1.0)
    th, out = run_take((allowed,), {"budget": 1.0})
    th.join(limit + 10)
    assert not th.is_alive(), f"take did not end within the stated limit ({limit:g} s) plus 10 s"
    assert isinstance(out.get("error"), shots.ShotError) and out["error"].message == shots.TIMEOUT and out["took"] >= limit - 1


def test_cancel_stops_a_running_picture_within_3_seconds(allowed, monkeypatch, tmp_path):
    pids = tmp_path / "pids"
    monkeypatch.setattr(shots, "_child_command", lambda url, budget, out: [sys.executable, "-c", HANG_SRC, str(pids)], raising=False)
    cancel = threading.Event()
    steps = []
    th, out = run_take((allowed,), {"cancel": cancel, "on_step": steps.append})
    deadline = time.monotonic() + 20
    while not pids.exists() and time.monotonic() < deadline:
        time.sleep(0.05)
    assert pids.exists(), "the worker did not start"
    t = time.monotonic()
    cancel.set()
    th.join(3)
    assert not th.is_alive(), "the cancel event did not stop the picture within 3 seconds"
    assert time.monotonic() - t <= 3
    assert isinstance(out.get("error"), shots.ShotError) and out["error"].message == "Cancelled." and out["error"].status == 499
    parent, grand = map(int, pids.read_text().split())
    assert gone(parent) and gone(grand)


def test_the_runner_takes_the_command_of_the_child(tmp_path):
    t = time.monotonic()
    with pytest.raises(shots.ShotError) as e:
        shots._run_child([sys.executable, "-c", "while True: pass"], 1.0, None, None, tmp_path / "out.png")
    assert e.value.message == shots.TIMEOUT and e.value.status == 504
    assert time.monotonic() - t < 1.0 + 4


def test_a_worker_that_dies_without_an_answer_is_a_plain_sentence(tmp_path):
    with pytest.raises(shots.ShotError) as e:
        shots._run_child([sys.executable, "-c", "import sys; sys.exit(3)"], 10.0, None, None, tmp_path / "out.png")
    assert e.value.message == "The site could not be opened." and e.value.status == 502


def test_a_worker_that_answers_with_junk_gives_no_picture(tmp_path):
    src = "import sys\nopen(sys.argv[1], 'wb').write(b'not a png')\nprint('@@shots {\"ok\": 1, \"cut\": false, \"page_height\": 10}', flush=True)\nprint('<script>alert(1)</script>')\n"
    with pytest.raises(shots.ShotError) as e:
        shots._run_child([sys.executable, "-c", src, str(tmp_path / "out.png")], 10.0, None, None, tmp_path / "out.png")
    assert e.value.status == 502


def test_the_steps_of_the_worker_reach_on_step_and_the_result_comes_back(tmp_path):
    png = (b"\x89PNG\r\n\x1a\n" + b"x" * 20)
    src = ("import json, sys\nprint('@@shots ' + json.dumps({'step': 3}), flush=True)\nprint('@@shots ' + json.dumps({'step': 4}), flush=True)\n"
           f"open(sys.argv[1], 'wb').write({png!r})\nprint('@@shots ' + json.dumps({{'ok': 1, 'cut': True, 'page_height': 12345}}), flush=True)\n")
    steps = []
    shot = shots._run_child([sys.executable, "-c", src, str(tmp_path / "out.png")], 10.0, steps.append, None, tmp_path / "out.png")
    assert steps == [3, 4] and bytes(shot) == png and shot.cut is True and shot.page_height == 12345


def test_a_worker_that_returns_an_error_gives_its_sentence_and_status(tmp_path):
    with pytest.raises(shots.ShotError) as e:
        shots._run_child([sys.executable, "-c", ERR_SRC], 10.0, None, None, tmp_path / "out.png")
    assert e.value.message == "A made-up sentence." and e.value.status == 502


def test_a_take_without_stand_ins_runs_in_a_child_with_netguard(monkeypatch):
    """The two callers pass no guard and no resolve: the picture is taken in a child, never in this process, and the child is the one of the module."""
    seen = {}

    def fake_run(cmd, limit, on_step, cancel, out):
        seen["cmd"] = cmd
        raise shots.ShotError("stop here", 500)

    monkeypatch.setattr(shots, "_guard_default", lambda u: (True, ""))
    monkeypatch.setattr(shots, "_run_child", fake_run, raising=False)
    monkeypatch.setattr(shots, "_work", lambda *a, **k: pytest.fail("a picture was taken in this process"), raising=False)
    with pytest.raises(shots.ShotError):
        shots.take("http://example.invalid/", on_step=lambda n: None, cancel=threading.Event())
    assert seen["cmd"][0] == sys.executable and any(str(c).endswith("shots_child") for c in seen["cmd"]), seen["cmd"]


def test_the_child_of_a_take_refuses_a_local_address_itself(tmp_path):
    """No stand-in: the real child, with netguard's check, refuses a local page and never asks it for anything."""
    from tests.server.test_site_score import Site, reply

    site = Site(lambda h: reply(h, "<html><body>local</body></html>"))
    try:
        with pytest.raises(shots.ShotError) as e:
            shots.take(f"http://127.0.0.1:{site.port}/")
        assert e.value.status == 422 and e.value.message == netguard.check("127.0.0.1")[1]
        assert site.hits == []
    finally:
        site.close()


def test_the_real_child_takes_a_picture_through_the_protocol(tmp_path):
    """The child module of the real worker, with a stand-in guard for a local page (only a test does that), gives a picture through the run of the parent."""
    from tests.server.test_site_score import Site, reply

    site = Site(lambda h: reply(h, "<html><body style='margin:0'><div style='height:1000px;background:#c80000'></div></body></html>"))
    src = ("import sys\nfrom server import shots_child\n"
           "shots_child.run(sys.argv[1], 20.0, sys.argv[2], guard=lambda u: (True, ''))\n")
    out = tmp_path / "out.png"
    steps = []
    try:
        shot = shots._run_child([sys.executable, "-c", src, f"http://127.0.0.1:{site.port}/", str(out)], 90.0, steps.append, None, out, cwd=shots._ROOT)
    finally:
        site.close()
    assert bytes(shot[:4]) == b"\x89PNG" and shot.page_height == 1000 and steps == [3, 4]


# ---- the real error of the browser library is kept for the log, the visitor's sentence is the same
def worker_src():
    return ("import sys\nfrom server import shots_child\n"
            "shots_child.run(sys.argv[1], 20.0, sys.argv[2], guard=lambda u: (True, ''))\n")


def test_the_real_error_reaches_the_log_and_the_error_but_not_the_sentence(tmp_path, caplog):
    import logging
    from tests.server.test_site_score import Site

    def drop(h):  # the site closes the connection with no answer
        h.connection.close()
        h.close_connection = True

    site = Site(drop)
    out = tmp_path / "o.png"
    steps = []
    try:
        with caplog.at_level(logging.INFO, logger="studio.shots"):
            with pytest.raises(shots.ShotError) as e:
                shots._run_child([sys.executable, "-c", worker_src(), f"http://127.0.0.1:{site.port}/", str(out)], 60.0, steps.append, None, out, cwd=shots._ROOT)
    finally:
        site.close()
    assert e.value.message == "The site could not be opened." and e.value.status == 502
    detail = getattr(e.value, "detail", "")
    assert detail.startswith("Error:") and 0 < len(detail) <= 340, detail
    rows = [r for r in caplog.records if r.name == "studio.shots" and r.levelno == logging.WARNING]
    assert rows and detail[:60] in rows[0].getMessage() and "step=2" in rows[0].getMessage() and "after=" in rows[0].getMessage(), [r.getMessage() for r in caplog.records]


def test_one_line_per_finished_picture_with_seconds_requests_and_in_flight(tmp_path, caplog):
    import logging
    from tests.server.test_site_score import Site, reply

    site = Site(lambda h: reply(h, "<html><body style='margin:0'><img src='/a.png'><div style='height:1000px'></div></body></html>") if h.path == "/" else reply(h, "", "image/png"))
    out = tmp_path / "o.png"
    try:
        with caplog.at_level(logging.INFO, logger="studio.shots"):
            shots._run_child([sys.executable, "-c", worker_src(), f"http://127.0.0.1:{site.port}/", str(out)], 90.0, None, None, out, cwd=shots._ROOT)
    finally:
        site.close()
    rows = [r.getMessage() for r in caplog.records if r.name == "studio.shots" and r.levelno == logging.INFO and "picture done" in r.getMessage()]
    assert len(rows) == 1, rows
    for key in ("load_s", "walk_s", "shot_s", "requests", "inflight_at_shot"):
        assert key in rows[0], rows[0]


# ---- the page is given time to load (local pages only; the stand-in guard is the test's)
# a thin dark line every 200 px: a coloured block with it is not one flat run (a real page has text and edges)
LINES = "background-image:repeating-linear-gradient(#000 0 4px,transparent 4px 200px)"


def pic(shot):
    import io
    from PIL import Image
    return Image.open(io.BytesIO(bytes(shot))).convert("RGB")


def near(c, want, tol=12):
    return all(abs(a - b) <= tol for a, b in zip(c, want))


def take_local(addr, **kw):
    return shots.take(addr, guard=lambda u: (True, ""), **kw)


def delayed(h, secs, body, ctype="text/plain"):
    from tests.server.test_site_score import reply
    time.sleep(secs)
    reply(h, body, ctype)


def test_content_that_arrives_4_seconds_after_the_load_is_in_the_picture():
    from tests.server.test_site_score import Site, reply
    page = ("<html><body style='margin:0;background:#fff'><div id=a style='height:800px'>top</div><div id=late></div>"
            "<script>fetch('/late').then(r => r.text()).then(t => { document.getElementById('late').innerHTML = "
            "'<div style=\"height:2400px;background-color:#c80000;" + LINES + "\"></div>'; });</script></body></html>")
    site = Site(lambda h: reply(h, page, "text/html") if h.path == "/" else delayed(h, 4.0, "x"))
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        site.close()
    img = pic(shot)
    assert shot.page_height >= 3100, shot.page_height
    assert near(img.getpixel((700, 2100)), (200, 0, 0)), img.getpixel((700, 2100))


def test_sections_that_load_after_they_scroll_into_view_are_in_the_picture():
    from tests.server.test_site_score import Site, reply
    colours = ["#c80000", "#00a000", "#0000c8", "#c8a000", "#8000c8", "#00a0a0", "#a05000", "#505050"]
    secs = "".join(f"<section data-i={i} style='height:900px;background-color:#fff;{LINES}'></section>" for i in range(8))
    page = ("<html><body style='margin:0'>" + secs + "<script>const cs = %s;"
            "const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { io.unobserve(e.target); const i = +e.target.dataset.i;"
            "fetch('/s/' + i).then(r => r.text()).then(() => { e.target.style.backgroundColor = cs[i]; }); } }), {threshold: 0.2});"
            "document.querySelectorAll('section').forEach(s => io.observe(s));</script></body></html>") % colours
    site = Site(lambda h: reply(h, page, "text/html") if h.path == "/" else delayed(h, 0.8, "x"))
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        site.close()
    img = pic(shot)
    got = [img.getpixel((700, 450 + 900 * i)) for i in range(8)]
    want = [(200, 0, 0), (0, 160, 0), (0, 0, 200), (200, 160, 0), (128, 0, 200), (0, 160, 160), (160, 80, 0), (80, 80, 80)]
    assert all(near(g, w) for g, w in zip(got, want)), got


def test_a_page_that_sends_itself_to_another_address_during_the_scroll_gives_the_picture_of_the_new_page():
    from tests.server.test_site_score import Site, reply
    a = ("<html><body style='margin:0'><div style='height:3000px;background-color:#c80000;" + LINES + "'></div>"
         "<script>addEventListener('scroll', () => { if (scrollY > 500) location.href = '/b'; });</script></body></html>")
    b = "<html><body style='margin:0'><div style='height:3000px;background-color:#00a000;" + LINES + "'></div></body></html>"
    site = Site(lambda h: reply(h, a if h.path == "/" else b, "text/html"))
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        site.close()
    img = pic(shot)
    assert shot.page_height == 3000 and near(img.getpixel((700, 100)), (0, 160, 0)) and near(img.getpixel((700, 2900)), (0, 160, 0))


def test_30_sub_resources_of_half_a_second_each_are_fetched_at_the_same_time():
    """What is proved is the overlap (the highest number of sub-requests the site served at one moment), not a speed: one by one gives 1, and takes 15 s or more."""
    from tests.server.test_site_score import Site, reply
    import io
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (40, 40), (200, 0, 0)).save(buf, "PNG")
    png = buf.getvalue()
    imgs = "".join(f"<img src='/i/{i}.png' style='display:block;box-sizing:border-box;border-bottom:4px solid #000;width:1440px;height:100px'>" for i in range(30))
    page = f"<html><body style='margin:0'>{imgs}</body></html>"
    gauge = {"now": 0, "max": 0}
    lock = threading.Lock()

    def handler(h):
        if h.path == "/":
            return reply(h, page, "text/html")
        with lock:
            gauge["now"] += 1
            gauge["max"] = max(gauge["max"], gauge["now"])
        try:
            time.sleep(0.5)
        finally:
            with lock:
                gauge["now"] -= 1
        h.send_response(200)
        h.send_header("Content-Type", "image/png")
        h.send_header("Content-Length", str(len(png)))
        h.end_headers()
        h.wfile.write(png)

    site = Site(handler)
    try:
        t = time.monotonic()
        shot = take_local(f"http://127.0.0.1:{site.port}/")
        took = time.monotonic() - t
    finally:
        site.close()
    img = pic(shot)
    missing = [i for i in range(30) if not near(img.getpixel((700, 50 + 100 * i)), (200, 0, 0))]
    assert not missing, missing
    assert gauge["max"] >= 6, f"at most {gauge['max']} sub-requests at the same moment"
    assert took < 12, took


def test_a_five_window_page_that_stays_white_is_refused_with_the_sentence():
    from tests.server.test_site_score import Site, reply
    site = Site(lambda h: reply(h, "<html><body style='margin:0'><div style='height:4500px'></div></body></html>", "text/html"))
    try:
        with pytest.raises(shots.ShotError) as e:
            take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        site.close()
    assert e.value.message == "The page did not finish loading. Try again in a moment." and e.value.status == 504


def test_a_short_white_page_is_not_refused_and_gives_its_share():
    from tests.server.test_site_score import Site, reply
    site = Site(lambda h: reply(h, "<html><body style='margin:0'><div style='height:1500px'></div></body></html>", "text/html"))
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        site.close()
    assert shot.page_height == 1500 and shot.blank_share >= 0.6


def test_a_page_with_content_has_a_small_blank_share():
    from tests.server.test_site_score import Site, reply
    secs = "".join(f"<section style='height:900px;background-color:hsl({i * 70},60%,50%);{LINES}'></section>" for i in range(5))
    site = Site(lambda h: reply(h, f"<html><body style='margin:0'>{secs}</body></html>", "text/html"))
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        site.close()
    assert shot.page_height == 4500 and shot.blank_share < 0.6  # with a line every 200 px no run of one colour is a window high


def test_a_five_window_dark_page_that_stays_flat_is_refused():
    from tests.server.test_site_score import Site, reply
    site = Site(lambda h: reply(h, "<html><body style='margin:0;background:#14181f'><div style='height:4500px'></div></body></html>", "text/html"))
    try:
        with pytest.raises(shots.ShotError) as e:
            take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        site.close()
    assert e.value.message == shots.BLANK and e.value.status == 504


def test_a_short_flat_page_of_any_colour_is_not_refused():
    from tests.server.test_site_score import Site, reply
    site = Site(lambda h: reply(h, "<html><body style='margin:0;background:#14181f'><div style='height:1500px'></div></body></html>", "text/html"))
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        site.close()
    assert shot.page_height == 1500 and shot.blank_share >= 0.6


# ---- take does not return, and does not free the place, before the whole process group of the worker is gone
STUBBORN_SRC = (
    # the worker ends at TERM at once; its own child ignores TERM (it says so in a file once it does) and turns for ever
    "import os, signal, subprocess, sys, time\n"
    "g = subprocess.Popen([sys.executable, '-c', 'import signal, sys\\nsignal.signal(signal.SIGTERM, signal.SIG_IGN)\\nopen(sys.argv[1], \\'w\\').write(\\'1\\')\\nwhile True: pass', sys.argv[1] + '.ready'])\n"
    "while not os.path.exists(sys.argv[1] + '.ready'): time.sleep(0.01)\n"
    "open(sys.argv[1], 'w').write('%d %d' % (os.getpid(), g.pid))\n"
    "while True: pass\n"
)


def dead_now(pid):
    """No such process, or a zombie (stopped, waiting only for its parent to collect it): read at once, with no waiting."""
    import subprocess
    st = subprocess.run(["ps", "-p", str(pid), "-o", "stat="], capture_output=True, text=True).stdout.strip()
    return st == "" or st.startswith("Z")


def test_a_slow_kill_is_waited_for_before_the_stop_returns(tmp_path, monkeypatch):
    """On a loaded machine the KILL may take a while to land. The kill is made slow here (it lands 0.8 s after it is sent): a worker that ends at TERM
    and a child of it that ignores TERM; the stop must return only when both are gone, because take frees the place of the picture after it."""
    import subprocess
    pids = tmp_path / "pids"
    proc = subprocess.Popen([sys.executable, "-c", STUBBORN_SRC, str(pids)], start_new_session=True, stdout=subprocess.PIPE)
    end = time.monotonic() + 20
    while not pids.exists() and time.monotonic() < end:
        time.sleep(0.05)
    time.sleep(0.2)
    parent, grand = map(int, pids.read_text().split())
    real = os.killpg

    def slow(pgid, sig):
        if sig == 9:
            threading.Timer(0.8, lambda: real(pgid, sig)).start()
            return
        return real(pgid, sig)

    monkeypatch.setattr(os, "killpg", slow)
    try:
        shots._stop_group(proc)
        assert dead_now(parent) and dead_now(grand), "the stop returned while a member of the group was alive"
    finally:
        try:
            real(proc.pid, 9)
        except (ProcessLookupError, PermissionError):
            pass
        proc.stdout.close()


def test_a_bar_that_becomes_fixed_after_a_scroll_shows_once_at_the_top_only():
    from tests.server.test_site_score import Site, reply
    secs = "".join(f"<section style='height:900px;background-color:hsl({i * 80},50%,60%);{LINES}'></section>" for i in range(4))
    page = ("<html><body style='margin:0'><div id=bar style='height:80px;background:#ff00aa;width:100%;z-index:9'></div>" + secs +
            "<script>addEventListener('scroll', () => { const b = document.getElementById('bar'), on = scrollY > 100; b.style.position = on ? 'fixed' : 'static'; b.style.top = '0'; document.body.style.paddingTop = on ? '80px' : '0'; });</script></body></html>")
    site = Site(lambda h: reply(h, page, "text/html"))
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        site.close()
    img = pic(shot)
    assert near(img.getpixel((700, 40)), (255, 0, 170)), "the bar shows once at the top"
    seen = [k for k in range(1, 4) if near(img.getpixel((700, 900 * k + 40)), (255, 0, 170))]
    assert seen == [], f"the bar covers the page again in part(s) {seen}"


def test_a_smooth_gradient_over_five_windows_is_a_page_not_a_blank():
    from tests.server.test_site_score import Site, reply
    site = Site(lambda h: reply(h, "<html><body style='margin:0'><div style='height:4500px;background:linear-gradient(#fff,#369)'></div></body></html>", "text/html"))
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        site.close()
    assert shot.page_height == 4500 and shot.blank_share < 0.6


# ---- a crash of the page process is answered with a lighter second try
CRASH = "Page.evaluate: Target crashed"
HEAVY = "The page is too heavy for the site's browser."
FILM_PAGE = ("<html><body style='margin:0;background:#c80000'><video id=v src='/film.mp4' width=300 height=200 autoplay muted></video>"
             "<div style='height:600px;background-image:repeating-linear-gradient(#000 0 4px,transparent 4px 200px)'></div>"
             "<script>const c = document.createElement('canvas'); let gl = null; for (const k of ['webgl2', 'webgl', 'experimental-webgl']) { try { gl = gl || c.getContext(k); } catch (e) {} }"
             "document.body.style.backgroundColor = gl ? '#c80000' : '#00a000';</script></body></html>")


def test_a_crash_of_the_page_process_gives_the_picture_in_the_lighter_way():
    from playwright.async_api import Error as PwError
    from tests.server.test_site_score import Site, reply
    asked, calls = [], []
    site = Site(lambda h: reply(h, FILM_PAGE, "text/html") if h.path == "/" else reply(h, "FILMBYTES" * 1000, "video/mp4"))

    async def first_crashes(run, lighter):
        calls.append(lighter)
        if not lighter:
            raise PwError(CRASH)
        return await run(lighter)

    def guard(u):
        asked.append(u)
        return True, ""

    old = shots._attempt if hasattr(shots, "_attempt") else None
    shots._attempt = first_crashes
    try:
        shot = shots.take(f"http://127.0.0.1:{site.port}/", guard=guard)
        film_hits = [p for p in site.hits if p.endswith(".mp4")]
    finally:
        if old is not None:
            shots._attempt = old
        else:
            del shots._attempt
        site.close()
    img = pic(shot)
    assert calls == [False, True]
    assert shot.lighter is True
    assert any(u.endswith("/film.mp4") for u in asked), asked
    assert film_hits == [], "the film was asked from the site: it must be answered empty"
    assert near(img.getpixel((1000, 300)), (0, 160, 0)), f"the page saw a 3D context: {img.getpixel((1000, 300))}"


def test_a_page_without_a_crash_is_taken_the_usual_way():
    from tests.server.test_site_score import Site, reply
    site = Site(lambda h: reply(h, "<html><body style='margin:0'><div style='height:600px;background-color:#c80000;" + LINES + "'></div></body></html>", "text/html"))
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        site.close()
    assert shot.lighter is False


def test_two_crashes_give_the_sentence_with_both_real_errors(allowed):
    from playwright.async_api import Error as PwError
    calls = []

    async def always(run, lighter):
        calls.append(lighter)
        raise PwError(CRASH + f" ({'lighter' if lighter else 'first'})")

    old = getattr(shots, "_attempt", None)
    shots._attempt = always
    try:
        with pytest.raises(shots.ShotError) as e:
            take_local(allowed)
    finally:
        if old is not None:
            shots._attempt = old
        else:
            del shots._attempt
    assert calls == [False, True]
    assert e.value.message == HEAVY and e.value.status == 502
    assert "(first)" in e.value.detail and "(lighter)" in e.value.detail, e.value.detail


def test_an_error_that_is_no_crash_is_not_tried_again():
    from playwright.async_api import Error as PwError
    from tests.server.test_site_score import Site, reply
    calls = []

    async def other(run, lighter):
        calls.append(lighter)
        raise PwError("Page.goto: net::ERR_FAILED")

    site = Site(lambda h: reply(h, "x", "text/html"))
    old = getattr(shots, "_attempt", None)
    shots._attempt = other
    try:
        with pytest.raises(PwError):
            take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        if old is not None:
            shots._attempt = old
        else:
            del shots._attempt
        site.close()
    assert calls == [False]


# ---- a browser that went away ("has been closed") is a crash too; the lighter way is lighter; the log says more
CLOSED = "Page.evaluate: Target page, context or browser has been closed"
LIGHT_PAGE = ("<html><body style='margin:0'>" + "".join(f"<img src='/i/{i}.png' style='display:block;box-sizing:border-box;border-bottom:4px solid #000;width:1440px;height:100px'>" for i in range(24)) +
              "<script>document.body.style.backgroundColor = innerHeight === 600 ? '#00a000' : '#c80000';</script></body></html>")


def with_attempt(fn):
    old = getattr(shots, "_attempt", None)
    shots._attempt = fn
    return old


def restore_attempt(old):
    if old is not None:
        shots._attempt = old
    else:
        del shots._attempt


def test_a_browser_that_has_been_closed_gives_the_lighter_try_with_fewer_requests_and_smaller_parts():
    import io
    from playwright.async_api import Error as PwError
    from PIL import Image
    from tests.server.test_site_score import Site, reply
    buf = io.BytesIO()
    Image.new("RGB", (40, 40), (200, 0, 0)).save(buf, "PNG")
    png = buf.getvalue()
    gauge = {"now": 0, "max": 0}
    lock = threading.Lock()

    def handler(h):
        if h.path == "/":
            return reply(h, LIGHT_PAGE, "text/html")
        with lock:
            gauge["now"] += 1
            gauge["max"] = max(gauge["max"], gauge["now"])
        try:
            time.sleep(0.3)
        finally:
            with lock:
                gauge["now"] -= 1
        h.send_response(200)
        h.send_header("Content-Type", "image/png")
        h.send_header("Content-Length", str(len(png)))
        h.end_headers()
        h.wfile.write(png)

    calls = []

    async def closed_first(run, lighter):
        calls.append(lighter)
        if not lighter:
            raise PwError(CLOSED)
        return await run(lighter)

    site = Site(handler)
    old = with_attempt(closed_first)
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        restore_attempt(old)
        site.close()
    img = pic(shot)
    assert calls == [False, True] and shot.lighter is True and img.size[0] == 1440
    assert near(img.getpixel((1000, 50)), (200, 0, 0)) or near(img.getpixel((700, 2000)), (200, 0, 0))
    assert 1 < gauge["max"] <= 4, gauge
    assert shot.page_height == 2400  # 24 images of 100 px


def test_the_lighter_try_takes_the_parts_at_a_window_height_of_600(allowed):
    from playwright.async_api import Error as PwError
    from tests.server.test_site_score import Site, reply

    async def closed_first(run, lighter):
        if not lighter:
            raise PwError(CLOSED)
        return await run(lighter)

    page = "<html><body style='margin:0'><div style='height:1800px'></div><script>document.body.style.backgroundColor = innerHeight === 600 ? '#00a000' : '#c80000';</script></body></html>"
    site = Site(lambda h: reply(h, page, "text/html"))
    old = with_attempt(closed_first)
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        restore_attempt(old)
        site.close()
    img = pic(shot)
    assert shot.lighter and near(img.getpixel((700, 1700)), (0, 160, 0)) and near(img.getpixel((700, 100)), (0, 160, 0)), img.getpixel((700, 100))


def test_a_site_error_with_a_closed_browser_behind_it_is_tried_again(allowed):
    calls = []

    async def wrapped(run, lighter):
        calls.append(lighter)
        raise shots.ShotError("The site could not be opened.", 502, "TargetClosedError: " + CLOSED)

    old = with_attempt(wrapped)
    try:
        with pytest.raises(shots.ShotError) as e:
            take_local(allowed)
    finally:
        restore_attempt(old)
    assert calls == [False, True] and e.value.message == HEAVY and e.value.status == 502


WORKER_CRASHING = ("import sys\nfrom playwright.async_api import Error\nfrom server import shots, shots_child\n"
                   "MODE = sys.argv[3]\n"
                   "async def att(run, lighter):\n"
                   "    if MODE == 'both' or not lighter:\n"
                   "        raise Error('Page.evaluate: Target page, context or browser has been closed')\n"
                   "    return await run(lighter)\n"
                   "shots._attempt = att\n"
                   "shots_child.run(sys.argv[1], 20.0, sys.argv[2], guard=lambda u: (True, ''))\n")


def run_crashing_worker(tmp_path, mode, caplog):
    import logging
    from tests.server.test_site_score import Site, reply
    site = Site(lambda h: reply(h, "<html><body style='margin:0'><div style='height:900px;background-color:#c80000'></div></body></html>", "text/html"))
    out = tmp_path / "o.png"
    err = None
    try:
        with caplog.at_level(logging.INFO, logger="studio.shots"):
            try:
                shots._run_child([sys.executable, "-c", WORKER_CRASHING, f"http://127.0.0.1:{site.port}/", str(out), mode], 90.0, None, None, out, cwd=shots._ROOT)
            except shots.ShotError as e:
                err = e
    finally:
        site.close()
    return err, [(r.levelno, r.getMessage()) for r in caplog.records if r.name == "studio.shots"]


def test_the_log_tells_each_try_and_the_crash_with_step_part_seconds_and_memory(tmp_path, caplog):
    err, rows = run_crashing_worker(tmp_path, "first", caplog)
    assert err is None, err
    text = "\n".join(m for _, m in rows)
    assert "try 1" in text and "try 2" in text, text
    crash = [m for _, m in rows if "page process crashed" in m]
    assert len(crash) == 1 and all(k in crash[0] for k in ("step=", "part=", "secs=", "rss_mb=")), crash
    assert "lighter" in [m for _, m in rows if "picture done" in m][0] and "'crashes': 1" in [m for _, m in rows if "picture done" in m][0]


def test_the_failed_line_has_the_step_the_part_the_seconds_and_the_peak_memory(tmp_path, caplog):
    err, rows = run_crashing_worker(tmp_path, "both", caplog)
    assert err is not None and err.message == HEAVY and err.status == 502
    failed = [m for _, m in rows if "picture failed" in m]
    assert len(failed) == 1 and all(k in failed[0] for k in ("step=", "part=", "after=", "peak_mb=")), failed
    assert failed[0].count("has been closed") >= 2


# ---- the memory of the container, of the server and of the biggest processes of the worker, in the lines of the log
def test_the_container_memory_is_read_from_cgroup_v2_files(tmp_path):
    (tmp_path / "memory.current").write_text("1073741824\n")
    (tmp_path / "memory.max").write_text("6442450944\n")
    assert shots.container_memory(str(tmp_path)) == (1024, 6144)


def test_a_cgroup_v2_limit_of_max_is_no_limit(tmp_path):
    (tmp_path / "memory.current").write_text("2097152\n")
    (tmp_path / "memory.max").write_text("max\n")
    assert shots.container_memory(str(tmp_path)) == (2, -1)


def test_the_container_memory_falls_back_to_the_cgroup_v1_files(tmp_path):
    (tmp_path / "memory").mkdir()
    (tmp_path / "memory" / "memory.usage_in_bytes").write_text("536870912\n")
    (tmp_path / "memory" / "memory.limit_in_bytes").write_text("6442450944\n")
    assert shots.container_memory(str(tmp_path)) == (512, 6144)
    (tmp_path / "memory" / "memory.limit_in_bytes").write_text("9223372036854771712\n")  # v1 says no limit this way
    assert shots.container_memory(str(tmp_path)) == (512, -1)


def test_the_container_memory_is_minus_one_when_nothing_can_be_read(tmp_path):
    assert shots.container_memory(str(tmp_path)) == (-1, -1)
    (tmp_path / "memory.current").write_text("not a number\n")
    (tmp_path / "memory.max").write_text("\n")
    assert shots.container_memory(str(tmp_path)) == (-1, -1)


def test_the_three_biggest_processes_of_a_tree_are_named(tmp_path):
    import subprocess
    p = subprocess.Popen([sys.executable, "-c", "import time\nx = bytearray(60 * 1024 * 1024)\nfor i in range(0, len(x), 4096): x[i] = 1\ntime.sleep(20)"], start_new_session=True)
    try:
        time.sleep(1.5)
        total, top = shots.tree_info(os.getpid())
        names = [n for n, _ in top]
        assert 1 <= len(top) <= 3 and total >= 60 and top == sorted(top, key=lambda t: -t[1])
        assert any(mb >= 50 for _, mb in top) and all(isinstance(n, str) and n for n in names), top
    finally:
        p.kill()
        p.wait()


def test_the_facts_hold_the_container_the_server_and_the_biggest_processes():
    facts = shots.memory_facts(os.getpid())
    for key in ("container=", "MiB", "server_rss=", "top=["):
        assert key in facts, facts


def test_every_line_of_a_picture_holds_the_memory_facts(tmp_path, caplog):
    err, rows = run_crashing_worker(tmp_path, "first", caplog)
    assert err is None
    for what in ("try 1 starts", "page process crashed", "picture done"):
        line = [m for _, m in rows if what in m]
        assert line and all(k in line[0] for k in ("container=", "server_rss=", "top=[")), (what, line)
    err2, rows2 = run_crashing_worker(tmp_path, "both", caplog)
    failed = [m for _, m in rows2 if "picture failed" in m]
    assert failed and all(k in failed[0] for k in ("container=", "server_rss=", "top=[")), failed


def test_the_server_logs_its_memory_at_start_and_after_each_reading(make_client, png, caplog):
    import logging
    with caplog.at_level(logging.INFO, logger="studio.shots"):
        c = make_client()
        a = c.post("/api/assess", content=png)
        assert a.status_code == 200, a.text
    texts = [r.getMessage() for r in caplog.records if r.name == "studio.shots"]
    start = [t for t in texts if "server started" in t]
    done = [t for t in texts if "reading done" in t]
    assert len(start) == 1 and len(done) == 1, texts
    for t in start + done:
        assert all(k in t for k in ("container=", "server_rss=")), t


# ---- more facts, the browser's own words, the lighter try's own browser, operator switches, the host's facts
def test_the_cgroup_v2_counters_are_read(tmp_path):
    (tmp_path / "memory.events").write_text("low 0\nhigh 0\nmax 3\noom 1\noom_kill 2\n")
    (tmp_path / "memory.peak").write_text("3221225472\n")
    (tmp_path / "pids.max").write_text("max\n")
    (tmp_path / "pids.current").write_text("57\n")
    (tmp_path / "pids.peak").write_text("91\n")
    f = shots.cgroup_facts(str(tmp_path))
    assert f == {"oom": 1, "oom_kill": 2, "mem_peak_mb": 3072, "pids_max": -1, "pids_current": 57, "pids_peak": 91}


def test_the_cgroup_v1_counters_are_read(tmp_path):
    (tmp_path / "memory").mkdir()
    (tmp_path / "pids").mkdir()
    (tmp_path / "memory" / "memory.oom_control").write_text("oom_kill_disable 0\nunder_oom 0\noom_kill 4\n")
    (tmp_path / "memory" / "memory.max_usage_in_bytes").write_text("1073741824\n")
    (tmp_path / "pids" / "pids.max").write_text("4096\n")
    (tmp_path / "pids" / "pids.current").write_text("12\n")
    f = shots.cgroup_facts(str(tmp_path))
    assert f == {"oom": -1, "oom_kill": 4, "mem_peak_mb": 1024, "pids_max": 4096, "pids_current": 12, "pids_peak": -1}


def test_the_cgroup_counters_are_minus_one_when_nothing_is_there(tmp_path):
    assert set(shots.cgroup_facts(str(tmp_path)).values()) == {-1}


def test_the_shared_memory_folder_is_measured_and_a_missing_one_is_minus_one(tmp_path):
    used, size = shots.shm_facts(str(tmp_path))
    assert size > 0 and 0 <= used <= size
    assert shots.shm_facts(str(tmp_path / "nowhere")) == (-1, -1)


def test_the_limits_of_the_worker_are_read():
    nofile, nproc = shots.limit_facts()
    assert nofile != 0 and nproc != 0


def test_the_lines_hold_the_new_facts_and_the_peaks(tmp_path, caplog):
    err, rows = run_crashing_worker(tmp_path, "first", caplog)
    assert err is None
    for what in ("try 1 starts", "page process crashed"):
        line = [m for _, m in rows if what in m][0]
        assert all(k in line for k in ("shm=", "oom=", "oom_kill=", "mem_peak=", "pids=", "nofile=", "nproc=")), (what, line)
    done = [m for _, m in rows if "picture done" in m][0]
    assert "shm_peak_mb=" in done and "pids_peak=" in done, done
    err2, rows2 = run_crashing_worker(tmp_path, "both", caplog)
    failed = [m for _, m in rows2 if "picture failed" in m][0]
    assert all(k in failed for k in ("shm=", "oom=", "pids=", "shm_peak_mb=", "pids_peak=")), failed


SECRET = "s3cret-value-that-must-not-be-logged"
SHORT = "abc1234"  # 7 characters
AWKWARD = "pa ss/word&x=1"  # becomes pa%20ss%2Fword%26x%3D1 in an address
HOMEDIR = "/home/made-up-visitor-folder"
STAND_IN_BROWSER = (
    "import json, os, sys\n"
    "E = os.environ\n"
    "from urllib.parse import quote, quote_plus\n"
    "def err(t): sys.stderr.write('2026-12-19T00:00:00.000Z pw:browser [pid=7][err] ' + t + '\\n')\n"
    "sys.stderr.write('2026-12-19T00:00:00.000Z pw:browser <launching> ' + E['HOME'] + '/Library/Caches/pw_run.sh --inspector-pipe\\n')\n"
    "sys.stderr.write('2026-12-19T00:00:00.000Z pw:api => page.goto started ' + E['MADE_UP_SECRET'] + '\\n')\n"
    "for i in range(60): err(f'line {i} ' + 'x' * 20)\n"
    "err('first words ' + E['MADE_UP_SECRET'] + ' then ' + E['MADE_UP_SHORT'] + ' and ' + quote(E['MADE_UP_AWKWARD'], safe='') + ' and ' + quote_plus(E['MADE_UP_AWKWARD']) + ' end')\n"
    "sys.stderr.write('2026-12-19T00:00:00.000Z pw:browser [pid=7] <process did exit: exitCode=null, signal=SIGKILL>\\n'); sys.stderr.flush()\n"
    "print('@@shots ' + json.dumps({'log': 'debug=' + E.get('DEBUG', 'unset'), 'level': 'info'}), flush=True)\n"
    "print('@@shots ' + json.dumps({'log': 'page process crashed (usual way): step=4 part=1 secs=1.0', 'level': 'warning'}), flush=True)\n"
    "import time; time.sleep(0.5)\n"
    "print('@@shots ' + json.dumps({'error': 'x', 'status': 502, 'detail': 'y'}), flush=True)\n")


@pytest.fixture
def made_up_env(monkeypatch):
    monkeypatch.setenv("MADE_UP_SECRET", SECRET)
    monkeypatch.setenv("MADE_UP_SHORT", SHORT)
    monkeypatch.setenv("MADE_UP_AWKWARD", AWKWARD)
    monkeypatch.setenv("HOME", HOMEDIR)


def test_the_browsers_own_words_follow_the_crash_line_and_hold_no_value_of_the_environment(tmp_path, caplog, made_up_env):
    import logging
    from urllib.parse import quote, quote_plus
    out = tmp_path / "o.png"
    with caplog.at_level(logging.INFO, logger="studio.shots"):
        with pytest.raises(shots.ShotError):
            shots._run_child([sys.executable, "-c", STAND_IN_BROWSER], 30.0, None, None, out, cwd=shots._ROOT)
    texts = [r.getMessage() for r in caplog.records if r.name == "studio.shots"]
    i = [k for k, t in enumerate(texts) if "page process crashed" in t]
    j = [k for k, t in enumerate(texts) if t.startswith("browser said:")]
    assert i and j and j[0] == i[0] + 1, texts
    said = texts[j[0]]
    # the browser process's own lines (at most 40) and the line that tells how it ended
    assert "first words" in said and "signal=SIGKILL" in said and "line 59" in said and "line 10 " not in said and "line 19 " not in said, said[:300]
    assert said.count("[err]") <= 40 + 1
    # the secret sits inside the first 300 characters of its line, so only the cleaning (not the cut) can keep it out
    for value in (SECRET, SHORT, AWKWARD, quote(AWKWARD, safe=""), quote_plus(AWKWARD), HOMEDIR):
        assert value not in said, value
    assert said.count("<env>") >= 4, said
    # the library's own lines are dropped: the launch line (with the home folder) and the rest
    assert "<launching>" not in said and "pw:api" not in said and "Library/Caches" not in said
    assert "debug=pw:browser" in texts and not os.environ.get("DEBUG", "").startswith("pw:"), "the debug channel is on in the worker only"


def test_the_one_cleaning_function_holds_for_every_kind_of_value(made_up_env):
    from urllib.parse import quote, quote_plus
    for value in (SECRET, SHORT, AWKWARD, quote(AWKWARD, safe=""), quote_plus(AWKWARD), HOMEDIR):
        assert value not in shots.clean_log_text(f"before {value} after"), value
    assert shots.clean_log_text("an ordinary line") == "an ordinary line"


def test_the_line_of_a_worker_that_died_is_cleaned_too(tmp_path, caplog, made_up_env):
    import logging
    src = ("import os, sys\n"
           "sys.stderr.write('pw:browser <launching> ' + os.environ['HOME'] + ' ' + os.environ['MADE_UP_SECRET'] + ' ' + os.environ['MADE_UP_SHORT'] + '\\n')\n"
           "sys.exit(3)\n")
    out = tmp_path / "o.png"
    with caplog.at_level(logging.INFO, logger="studio.shots"):
        with pytest.raises(shots.ShotError) as e:
            shots._run_child([sys.executable, "-c", src], 30.0, None, None, out, cwd=shots._ROOT)
    line = [r.getMessage() for r in caplog.records if "ended without a result" in r.getMessage()]
    assert len(line) == 1 and "<env>" in line[0]
    for value in (SECRET, SHORT, HOMEDIR):
        assert value not in line[0] and value not in e.value.detail, value


def test_the_lighter_try_starts_a_new_browser_and_the_first_one_is_closed_by_then(allowed):
    import playwright.async_api as pwa
    from playwright.async_api import Error as PwError
    launched = []
    real_ap = pwa.async_playwright

    class Counting:
        def __init__(self):
            self.cm = real_ap()

        async def __aenter__(self):
            pw = await self.cm.__aenter__()
            real_launch = pw.webkit.launch

            async def launch(*a, **k):
                b = await real_launch(*a, **k)
                launched.append((b, [x.is_connected() for x, _ in launched]))
                return b
            pw.webkit.launch = launch
            return pw

        async def __aexit__(self, *a):
            return await self.cm.__aexit__(*a)

    async def crash_after_a_real_try(run, lighter):
        if not lighter:
            await run(False)
            raise PwError("Page.evaluate: Target crashed")
        return await run(True)

    pwa.async_playwright = lambda: Counting()
    old = with_attempt(crash_after_a_real_try)
    try:
        shot = take_local(allowed)
    finally:
        restore_attempt(old)
        pwa.async_playwright = real_ap
    assert shot.lighter is True and len(launched) == 2
    assert launched[0][0] is not launched[1][0], "the lighter try works in the browser of the first try"
    assert launched[1][1] == [False], "the browser of the first try was still open when the lighter try started"


SW_PAGE = ("<html><body style='margin:0;background-color:#c80000'><div style='height:1500px;" + LINES + "'></div><video src='/film.mp4' width=100 height=100></video>"
           "<script>let gl = null; try { gl = document.createElement('canvas').getContext('webgl'); } catch (e) {}"
           "document.body.style.backgroundColor = (gl ? '#c80000' : (innerWidth === 1280 && innerHeight === 720 ? '#0000c8' : '#00a000'));</script></body></html>")


def sw_site():
    from tests.server.test_site_score import Site, reply
    return Site(lambda h: reply(h, SW_PAGE, "text/html") if h.path == "/" else reply(h, "FILM" * 100, "video/mp4"))


def test_the_switch_list_is_read_and_unknown_names_are_dropped():
    assert shots.parse_switches("nogl, small ,bogus,,ONE") == frozenset({"nogl", "small", "one"})
    assert shots.parse_switches(None) == frozenset() and shots.parse_switches("") == frozenset()


def test_nogl_has_no_3d_context_from_the_first_try_and_the_line_names_the_switch(caplog):
    import logging
    site = sw_site()
    try:
        with caplog.at_level(logging.INFO, logger="studio.shots"):
            shot = take_local(f"http://127.0.0.1:{site.port}/", switches=frozenset({"nogl"}))
    finally:
        site.close()
    assert shot.lighter is False and near(pic(shot).getpixel((1000, 300)), (0, 160, 0)), pic(shot).getpixel((1000, 300))
    lines = [r.getMessage() for r in caplog.records if "try 1 starts" in r.getMessage()]
    assert lines and "switches=nogl" in lines[0], lines


def test_nomedia_aborts_the_film_from_the_first_try():
    asked = []
    site = sw_site()
    try:
        shot = shots.take(f"http://127.0.0.1:{site.port}/", guard=lambda u: (asked.append(u), (True, ""))[1], switches=frozenset({"nomedia"}))
        hits = [p for p in site.hits if p.endswith(".mp4")]
    finally:
        site.close()
    assert shot.lighter is False and any(u.endswith("/film.mp4") for u in asked) and hits == []


def test_small_takes_a_window_of_1280_by_720_and_parts_of_400():
    site = sw_site()
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/", switches=frozenset({"small", "nogl"}))
    finally:
        site.close()
    img = pic(shot)
    assert img.size[0] == 1280 and near(img.getpixel((1000, 300)), (0, 0, 200)), (img.size, img.getpixel((1000, 300)))


def test_nojs_runs_no_script_of_the_page():
    site = sw_site()
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/", switches=frozenset({"nojs"}))
    finally:
        site.close()
    assert near(pic(shot).getpixel((1000, 300)), (200, 0, 0)), pic(shot).getpixel((1000, 300))


def test_one_gives_no_second_try():
    from playwright.async_api import Error as PwError
    calls = []

    async def crash(run, lighter):
        calls.append(lighter)
        raise PwError("Page.evaluate: Target crashed")

    old = with_attempt(crash)
    try:
        with pytest.raises(shots.ShotError) as e:
            shots.take("http://127.0.0.1:9/", guard=lambda u: (True, ""), switches=frozenset({"one"}))
    finally:
        restore_attempt(old)
    assert calls == [False] and e.value.message == HEAVY


def test_slow_waits_half_a_second_before_each_part(monkeypatch):
    """Counts the waits themselves (the first take pays the browser's cold start, so a comparison of seconds between two takes depends on which one starts it)."""
    import asyncio
    waits = []
    real = asyncio.sleep

    async def spy(delay, *a, **k):
        if delay == 0.5:  # the pause of the switch slow; no other wait of the capture is exactly this long
            waits.append(delay)
        return await real(delay, *a, **k)

    monkeypatch.setattr(asyncio, "sleep", spy)
    parts = count_screenshots(monkeypatch)
    site = sw_site()
    try:
        take_local(f"http://127.0.0.1:{site.port}/")
        plain_waits, plain_parts = len(waits), parts["count"]
        waits.clear()
        parts["count"] = 0
        take_local(f"http://127.0.0.1:{site.port}/", switches=frozenset({"slow"}))
        slow_waits, slow_parts = len(waits), parts["count"]
    finally:
        site.close()
    assert plain_waits == 0, plain_waits
    assert slow_parts >= 2 and slow_waits == slow_parts, (slow_waits, slow_parts)  # one pause of half a second before each part


OP = "operator-secret-for-tests"


def test_the_x_parameter_of_a_site_reading_needs_the_operator_token(wired, monkeypatch):
    client, calls = wired
    seen = []
    real = shots.take

    def spy(address, *a, **k):
        seen.append(k.get("switches"))
        return real(address, *a, **k)

    monkeypatch.setattr(shots, "take", spy)
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", OP)
    client.post("/api/assess/site?x=nogl,small", json={"address": "https://example.com"})
    client.post("/api/assess/site?x=nogl,small", json={"address": "https://example.com"}, headers={"authorization": "Bearer wrong"})
    client.post("/api/assess/site", json={"address": "https://example.com", "x": "nomedia"}, headers={"x-operator-token": OP})
    client.post("/api/assess/site?x=nogl,small", json={"address": "https://example.com"}, headers={"authorization": f"Bearer {OP}"})
    assert seen == [None, None, frozenset({"nomedia"}), frozenset({"nogl", "small"})], seen


def test_the_host_facts_exist_only_for_the_operator(make_client, monkeypatch):
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", OP)
    monkeypatch.setenv("MADE_UP_ENV_VALUE", "made-up-env-value-xyz")
    c = make_client()
    assert c.get("/api/operator/host").status_code == 404
    assert c.get("/api/operator/host", headers={"authorization": "Bearer wrong"}).status_code == 404
    r = c.get("/api/operator/host", headers={"authorization": f"Bearer {OP}"})
    assert r.status_code == 200
    body = r.json()
    for k in ("container", "cgroup", "shm", "limits", "cpu_max", "mem_total_mb", "mem_available_mb", "kernel", "playwright", "browser"):
        assert k in body, (k, body)
    assert body["browser"].get("webkit") and body["playwright"]
    assert OP not in r.text and "made-up-env-value-xyz" not in r.text and "GEMINI" not in r.text


# ---- the processor facts, the speed address, the reading line
def stand_in_tall(monkeypatch, with_override=True, calls=None):
    import types
    m = types.ModuleType("engine.tall")
    m.settings = lambda: {"cpus": 2, "affinity": 2, "cpu_count": 8, "cgroup_cpus": 2.0, "slice_workers": 2, "ort_threads": 2, "ocr_threads": 1, "override": None, "sessions_built": 3}
    if with_override:
        def override(workers=None, threads=None):
            (calls if calls is not None else []).append((workers, threads))
            return {"workers": workers, "threads": threads, "sessions_built": 0}
        m.override = override
    monkeypatch.setitem(sys.modules, "engine.tall", m)
    return m


def test_the_processor_facts_are_read_from_the_cgroup_files(tmp_path, monkeypatch):
    from server import operator_host
    (tmp_path / "cpu.max").write_text("200000 100000\n")
    (tmp_path / "cpu.weight").write_text("100\n")
    (tmp_path / "cpu.stat").write_text("usage_usec 5\nnr_periods 40\nnr_throttled 7\nthrottled_usec 123456\n")
    monkeypatch.setenv("NOMAD_CPU_LIMIT", "2000")
    monkeypatch.setenv("NOMAD_CPU_CORES", "2")
    monkeypatch.setenv("NOMAD_MEMORY_LIMIT", "6144")
    f = operator_host.cpu_facts(str(tmp_path))
    assert f["cpu_max"] == "200000 100000" and f["cpu_weight"] == "100"
    assert f["cpu_stat"] == {"nr_periods": 40, "nr_throttled": 7, "throttled_usec": 123456}
    assert f["env"] == {"NOMAD_CPU_LIMIT": "2000", "NOMAD_CPU_CORES": "2"}  # exactly these two, no other variable
    assert f["cpu_count"] == os.cpu_count() and len(f["load"]) == 3


def test_the_processor_facts_are_null_when_nothing_is_there(tmp_path, monkeypatch):
    from server import operator_host
    monkeypatch.delenv("NOMAD_CPU_LIMIT", raising=False)
    monkeypatch.delenv("NOMAD_CPU_CORES", raising=False)
    f = operator_host.cpu_facts(str(tmp_path))
    assert f["cpu_max"] is None and f["cpu_weight"] is None and f["cpu_stat"] is None and f["env"] == {"NOMAD_CPU_LIMIT": None, "NOMAD_CPU_CORES": None}


def test_the_host_facts_hold_the_processors_and_the_engine_settings(make_client, monkeypatch):
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", OP)
    stand_in_tall(monkeypatch)
    body = make_client().get("/api/operator/host", headers={"authorization": f"Bearer {OP}"}).json()
    assert "cpu_max" in body["cpu"] and "affinity" in body["cpu"] and body["tall"]["slice_workers"] == 2 and body["tall"]["ort_threads"] == 2
    monkeypatch.setitem(sys.modules, "engine.tall", None)  # the module is not there
    body = make_client().get("/api/operator/host", headers={"authorization": f"Bearer {OP}"}).json()
    assert body["tall"] is None


def test_the_speed_address_needs_the_token_and_calls_override(make_client, monkeypatch, caplog):
    import logging
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", OP)
    calls = []
    stand_in_tall(monkeypatch, calls=calls)
    c = make_client()
    assert c.post("/api/operator/speed", json={"workers": 3}).status_code == 404
    assert c.post("/api/operator/speed", json={"workers": 3}, headers={"authorization": "Bearer wrong"}).status_code == 404
    assert calls == []
    with caplog.at_level(logging.INFO, logger="studio.shots"):
        r = c.post("/api/operator/speed", json={"workers": 3, "threads": None}, headers={"authorization": f"Bearer {OP}"})
    assert r.status_code == 200 and calls == [(3, None)] and r.json()["result"]["workers"] == 3
    assert any("speed set by the operator: workers=3 threads=None" in x.getMessage() for x in caplog.records)
    assert c.post("/api/operator/speed", json={"workers": 0}, headers={"authorization": f"Bearer {OP}"}).status_code == 400
    assert c.post("/api/operator/speed", json={"workers": "x"}, headers={"authorization": f"Bearer {OP}"}).status_code == 400
    assert calls == [(3, None)]


def test_the_speed_address_says_not_in_this_version_when_the_engine_has_no_override(make_client, monkeypatch):
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", OP)
    stand_in_tall(monkeypatch, with_override=False)
    r = make_client().post("/api/operator/speed", json={"workers": 2}, headers={"authorization": f"Bearer {OP}"})
    assert r.status_code == 404 and "not in this version" in r.json()["error"]


def test_the_speed_address_by_get_works_in_the_public_mode_and_the_post_is_a_finding(make_client, monkeypatch):
    monkeypatch.setenv("STUDIO_PUBLIC", "1")
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", OP)
    monkeypatch.setenv("STUDIO_TRUST_PROXY", "1")
    monkeypatch.setenv("LEAN_ALLOWED_HOSTS", "design.example.test")
    from server import public
    public.reset_limits()
    calls = []
    stand_in_tall(monkeypatch, calls=calls)
    c = make_client(headers={"host": "design.example.test"})
    h = {"authorization": f"Bearer {OP}"}
    assert c.get("/api/operator/host", headers=h).status_code == 200
    assert c.get("/api/operator/speed?workers=2&threads=1").status_code == 404
    assert c.get("/api/operator/speed?workers=2&threads=1", headers=h).status_code == 200 and calls == [(2, 1)]
    # the public mode lets no write through that is not in its list (server/public.py): the POST is shut there
    assert c.post("/api/operator/speed", json={"workers": 2}, headers=h).status_code == 403
    public.reset_limits()


def test_the_reading_line_holds_the_seconds_and_the_settings_in_force(make_client, png, caplog, monkeypatch):
    import logging
    stand_in_tall(monkeypatch)
    with caplog.at_level(logging.INFO, logger="studio.shots"):
        c = make_client()
        assert c.post("/api/assess", content=png).status_code == 200
    done = [r.getMessage() for r in caplog.records if "reading done" in r.getMessage()]
    assert len(done) == 1 and "secs=" in done[0] and "slice_workers=2" in done[0] and "ort_threads=2" in done[0], done


# ---- the verdict's changes
BAD_EVENTS = "low 0\noom --5\noom_kill \u00b2\n"


def bad_cgroup(tmp_path):
    (tmp_path / "memory.events").write_text(BAD_EVENTS)
    (tmp_path / "memory.current").write_bytes(b"\xff\xfe\xfd")
    (tmp_path / "memory.max").write_bytes(b"\xff\xfe")
    (tmp_path / "memory.peak").write_text("\u00b2\n")
    (tmp_path / "pids.current").write_bytes(b"\xff")
    (tmp_path / "pids.max").write_text("--5\n")
    (tmp_path / "cpu.max").write_bytes(b"\xff\xfe")
    (tmp_path / "cpu.stat").write_text("nr_periods \u00b2\nnr_throttled --1\n")
    return str(tmp_path)


def test_every_reader_gives_its_stand_in_on_odd_content(tmp_path):
    from server import operator_host
    root = bad_cgroup(tmp_path)
    assert shots.cgroup_facts(root) == {"oom": -1, "oom_kill": -1, "mem_peak_mb": -1, "pids_max": -1, "pids_current": -1, "pids_peak": -1}
    assert shots.container_memory(root) == (-1, -1)
    f = operator_host.cpu_facts(root)
    assert f["cpu_max"] is None and f["cpu_stat"] is None  # cpu.max is no text: the v1 files are tried, there are none
    (tmp_path / "cpu.max").write_text("max 100000\n")
    f = operator_host.cpu_facts(root)
    assert f["cpu_max"] == "max 100000" and f["cpu_stat"] == {"nr_periods": None, "nr_throttled": None}


def test_a_broken_fact_becomes_a_question_mark_and_the_line_is_written(monkeypatch):
    def boom(*a, **k):
        raise ValueError("odd")

    for name in ("container_memory", "own_rss_mb", "cgroup_facts", "shm_facts", "limit_facts", "tree_info"):
        monkeypatch.setattr(shots, name, boom)
    facts = shots.memory_facts()
    assert "container=?/?MiB" in facts and "server_rss=?MiB" in facts and "shm=?/?MiB" in facts, facts
    shots.log_memory("a line %s", "still written")


def test_odd_files_do_not_stop_the_once_a_second_sample_or_the_picture(tmp_path, monkeypatch, caplog):
    import logging
    monkeypatch.setattr(shots, "CGROUP_ROOT", bad_cgroup(tmp_path))
    src = "import json, time\ntime.sleep(2.2)\nprint('@@shots ' + json.dumps({'error': 'a plain sentence', 'status': 502, 'detail': 'd'}), flush=True)\n"
    out = tmp_path / "o.png"
    with caplog.at_level(logging.INFO, logger="studio.shots"):
        with pytest.raises(shots.ShotError) as e:
            shots._run_child([sys.executable, "-c", src], 30.0, None, None, out, cwd=shots._ROOT)
    assert e.value.message == "a plain sentence" and e.value.status == 502  # the worker's own answer, not a crash of the sample
    failed = [r.getMessage() for r in caplog.records if "picture failed" in r.getMessage()]
    assert len(failed) == 1 and "container=-1/-1MiB" in failed[0], failed


@pytest.mark.parametrize("tall", ["settings_raises", "settings_list"])
def test_odd_files_and_a_broken_engine_setting_do_not_stop_a_reading(make_client, png, caplog, monkeypatch, tmp_path, tall):
    import logging
    import types
    monkeypatch.setattr(shots, "CGROUP_ROOT", bad_cgroup(tmp_path))
    m = types.ModuleType("engine.tall")
    if tall == "settings_raises":
        def settings():
            raise RuntimeError("odd")
    else:
        def settings():
            return ["not", "a", "dict"]
    m.settings = settings
    monkeypatch.setitem(sys.modules, "engine.tall", m)
    with caplog.at_level(logging.INFO, logger="studio.shots"):
        c = make_client()
        r = c.post("/api/assess", content=png)
    assert r.status_code == 200 and r.json().get("id"), r.text
    assert [x for x in caplog.records if "reading done" in x.getMessage()], [x.getMessage() for x in caplog.records]


@pytest.mark.parametrize("token", [None, "", "   "])
def test_with_no_operator_token_on_the_server_nothing_opens(wired, make_client, monkeypatch, token):
    if token is None:
        monkeypatch.delenv("STUDIO_OPERATOR_TOKEN", raising=False)
    else:
        monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", token)
    stand_in_calls = []

    def override(workers=None, threads=None):
        stand_in_calls.append((workers, threads))
        return {}

    import types
    m = types.ModuleType("engine.tall")
    m.override = override
    m.settings = lambda: {}
    monkeypatch.setitem(sys.modules, "engine.tall", m)
    client, calls = wired
    seen = []
    real = shots.take

    def spy(address, *a, **k):
        seen.append(k.get("switches"))
        return real(address, *a, **k)

    monkeypatch.setattr(shots, "take", spy)
    like = [{"authorization": f"Bearer {OP}"}, {"x-operator-token": OP}, {"authorization": "Bearer "}, {"x-operator-token": ""}, {"x-operator-token": " "}, {"authorization": "Bearer  "}]
    for h in like:
        client.post("/api/assess/site?x=nogl,small", json={"address": "https://example.com", "x": "nomedia"}, headers=h)
        assert client.get("/api/operator/host", headers=h).status_code == 404, h
        assert client.get("/api/operator/speed?workers=2", headers=h).status_code == 404, h
        assert client.post("/api/operator/speed", json={"workers": 2}, headers=h).status_code == 404, h
    assert seen and all(x is None for x in seen), seen  # the parameter x is ignored
    assert stand_in_calls == []


@pytest.mark.parametrize("raw", ["1.9", "64.9", "1e400", "0", "65", "-1", "true", "[1]", "{\"a\": 1}", "1000000000000000000000000000000", "\"x\"", "\"1.9\"", "\"\u0663\"", "\"NaN\"", "NaN"])
def test_a_number_of_the_speed_that_is_no_whole_number_from_1_to_64_is_a_400_and_changes_nothing(make_client, monkeypatch, raw):
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", OP)
    calls = []
    stand_in_tall(monkeypatch, calls=calls)
    c = make_client()
    r = c.post("/api/operator/speed", content=f'{{"workers": {raw}}}', headers={"authorization": f"Bearer {OP}", "content-type": "application/json"})
    assert r.status_code == 400, (raw, r.status_code, r.text)
    assert calls == []


def test_the_good_numbers_of_the_speed_still_pass(make_client, monkeypatch):
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", OP)
    calls = []
    stand_in_tall(monkeypatch, calls=calls)
    c = make_client()
    h = {"authorization": f"Bearer {OP}"}
    assert c.post("/api/operator/speed", json={"workers": 1, "threads": 64}, headers=h).status_code == 200
    assert c.post("/api/operator/speed", json={"workers": None, "threads": None}, headers=h).status_code == 200
    assert c.get("/api/operator/speed?workers=2&threads=3", headers=h).status_code == 200
    assert calls == [(1, 64), (None, None), (2, 3)]


def test_an_engine_that_raises_gives_an_error_and_one_line_and_no_claim_of_a_change(make_client, monkeypatch, caplog):
    import logging
    import types
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", OP)
    m = types.ModuleType("engine.tall")

    def override(workers=None, threads=None):
        raise ValueError("a detail that must not be shown")

    m.override = override
    monkeypatch.setitem(sys.modules, "engine.tall", m)
    c = make_client()
    with caplog.at_level(logging.INFO, logger="studio.shots"):
        r = c.post("/api/operator/speed", json={"workers": 2}, headers={"authorization": f"Bearer {OP}"})
    assert r.status_code == 500 and "ValueError" in r.json()["error"] and "must not be shown" not in r.text and "result" not in r.json()
    texts = [x.getMessage() for x in caplog.records]
    assert "speed change failed: ValueError" in texts and not [t for t in texts if "speed set by the operator" in t]


# ---- the size of the debug file, and what the cleaning cannot catch
def test_a_debug_file_of_several_megabytes_costs_no_more_than_its_last_64_kb(tmp_path, made_up_env):
    import tracemalloc
    err = tmp_path / "big.err"
    line = "2026-12-19T00:00:00.000Z pw:browser [pid=7][err] " + "y" * 150 + "\n"
    with open(err, "w") as f:
        for _ in range(40000):  # about 8 MB
            f.write(line)
        f.write("2026-12-19T00:00:00.000Z pw:browser [pid=7] <process did exit: exitCode=null, signal=SIGKILL>\n")
    assert err.stat().st_size > 6 * 1024 * 1024
    tracemalloc.start()
    said = shots._browser_words(err)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    assert peak < 512 * 1024, f"{peak} bytes in memory for a file of {err.stat().st_size}"  # the last 64 KB, not the whole file
    assert len(said) <= 40 * 300 + 40 * 3 and said.endswith("signal=SIGKILL>")
    assert len(shots._tail_bytes(err, 400)) == 400
    assert shots.ERR_TAIL_BYTES == 64 * 1024


KNOWN_LIMIT_SECRET = SECRET  # the made-up secret of the tests above


def browser_said_for(tmp_path, lines):
    err = tmp_path / "e.err"
    err.write_text("".join(f"2026-12-19T00:00:00.000Z pw:browser [pid=7][err] {l}\n" for l in lines))
    return shots._browser_words(err)


def test_a_secret_in_base64_is_NOT_caught_a_known_limit(tmp_path, made_up_env):
    import base64
    b64 = base64.b64encode(SECRET.encode()).decode()
    said = browser_said_for(tmp_path, [f"token {b64} end"])
    assert SECRET not in said
    assert b64 in said, "if this fails the base64 form is caught now: drop the known limit of this test"


def test_a_secret_split_over_two_lines_is_NOT_caught_a_known_limit(tmp_path, made_up_env):
    half = len(SECRET) // 2
    said = browser_said_for(tmp_path, [f"first part {SECRET[:half]}", f"{SECRET[half:]} second part"])
    assert SECRET not in said
    assert SECRET[:half] in said and SECRET[half:] in said, "if this fails the split form is caught now: drop the known limit of this test"


# ---- clean first, then cut
LONG_VALUE = "q7Zk-made-up-value-that-is-forty-chars-2"  # 40 characters; the cuts below fall inside it
assert len(LONG_VALUE) == 40


def test_a_value_split_by_the_400_byte_cut_of_the_worker_died_line_does_not_reach_the_log(tmp_path, caplog, monkeypatch):
    import logging
    monkeypatch.setenv("MADE_UP_LONG", LONG_VALUE)
    # filler, the value, then 375 bytes: the last 400 bytes start 15 characters inside the value
    src = ("import os, sys\n"
           "sys.stderr.write('a first line that is long enough ' + 'f' * 50 + os.environ['MADE_UP_LONG'] + 'e' * 375)\n"
           "sys.exit(3)\n")
    out = tmp_path / "o.png"
    with caplog.at_level(logging.INFO, logger="studio.shots"):
        with pytest.raises(shots.ShotError) as e:
            shots._run_child([sys.executable, "-c", src], 30.0, None, None, out, cwd=shots._ROOT)
    line = [r.getMessage() for r in caplog.records if "ended without a result" in r.getMessage()][0]
    for fragment in (LONG_VALUE[15:], LONG_VALUE[-12:], LONG_VALUE[:12]):
        assert fragment not in line and fragment not in e.value.detail, fragment
    assert "<env>" in line


def test_the_tail_is_cut_at_a_line_boundary_when_there_is_one(tmp_path, caplog):
    import logging
    src = ("import sys\n"
           "sys.stderr.write('x' * 500 + '\\n' + 'second line ' + 'y' * 100 + '\\n' + 'z' * 150)\n"
           "sys.exit(3)\n")
    out = tmp_path / "o.png"
    with caplog.at_level(logging.INFO, logger="studio.shots"):
        with pytest.raises(shots.ShotError):
            shots._run_child([sys.executable, "-c", src], 30.0, None, None, out, cwd=shots._ROOT)
    line = [r.getMessage() for r in caplog.records if "ended without a result" in r.getMessage()][0]
    assert "second line" in line and "xxxx" not in line, line  # the partial first line of the last 400 bytes is dropped


def test_a_value_split_by_the_64_kb_cut_does_not_reach_browser_said(tmp_path, monkeypatch):
    monkeypatch.setenv("MADE_UP_LONG", LONG_VALUE)
    err = tmp_path / "big.err"
    prefix = "2026-12-19T00:00:00.000Z pw:browser [pid=7][err] "
    # the first line carries the value and, after it, a browser prefix: the cut of the last 64 KB falls 15 characters into the value
    first = "g" * 40 + LONG_VALUE + " " + prefix + "from the partial line\n"
    need = shots.ERR_TAIL_BYTES - (len(first) - (40 + 15))  # bytes of the file after the first line, so that the tail starts inside the value
    last = prefix + "z\n"
    filler = need - len(last)  # lines that are no browser lines (fewer than 40 browser lines in the tail, so the partial one would be among those kept)
    rest = ("h" * 99 + "\n") * (filler // 100) + ("h" * (filler % 100 - 1) + "\n" if filler % 100 else "")
    assert len(rest + last) == need, (len(rest + last), need)
    err.write_text(first + rest + last)
    tail = shots._tail_bytes(err).decode()
    assert tail.startswith(LONG_VALUE[15:]), "the setup: the tail starts inside the value"
    said = shots._browser_words(err)
    assert LONG_VALUE[15:] not in said and "from the partial line" not in said
    assert "z" in said  # the lines after the partial one are kept


# ---- a second browser engine (Chromium) behind the operator's switch chromium
class FakePw:
    """Stands in for the browser library: records which engine is launched and with which call; a launch raises what `error` says, or goes on to the real WebKit."""

    def __init__(self, record, error=None, real_pw=None):
        self.record, self.error, self.real_pw = record, error, real_pw
        self.webkit, self.chromium = self._engine("webkit"), self._engine("chromium")

    def _engine(self, name):
        outer = self

        class E:
            async def launch(self, **kw):
                outer.record.append((name, kw))
                if outer.error is not None:
                    raise outer.error
                return await outer.real_pw.webkit.launch(**kw)  # the real WebKit stands in for Chromium, so that the rest of the flow is the real one
        return E()


def fake_playwright(monkeypatch, record, error=None):
    import playwright.async_api as pwa
    real_ap = pwa.async_playwright

    class Ctx:
        async def __aenter__(self):
            self.cm = real_ap()
            real = await self.cm.__aenter__() if error is None else None
            return FakePw(record, error, real)

        async def __aexit__(self, *a):
            if error is None:
                return await self.cm.__aexit__(*a)

    monkeypatch.setattr(pwa, "async_playwright", lambda: Ctx())


def test_without_the_switch_the_child_starts_webkit_exactly_as_before(monkeypatch, allowed):
    from playwright.async_api import Error as PwError
    record = []
    fake_playwright(monkeypatch, record, PwError("made-up stop after the launch"))
    with pytest.raises(PwError):
        take_local(allowed)
    assert [name for name, _ in record] == ["webkit"]
    kw = record[0][1]
    assert set(kw) == {"timeout", "env"} and kw["timeout"] == int(shots.LAUNCH * 1000) + 5000


def test_with_the_switch_chromium_is_launched_with_the_same_call(monkeypatch, allowed):
    from playwright.async_api import Error as PwError
    plain, chrom = [], []
    fake_playwright(monkeypatch, plain, PwError("stop"))
    with pytest.raises(PwError):
        take_local(allowed)
    fake_playwright(monkeypatch, chrom, PwError("stop"))
    with pytest.raises(PwError):
        take_local(allowed, switches=frozenset({"chromium"}))
    assert [n for n, _ in chrom] == ["chromium"] and chrom[0][1] == plain[0][1]


def test_the_chromium_path_gives_the_same_picture_steps_and_lines_and_names_the_engine(monkeypatch, caplog):
    import logging
    from tests.server.test_site_score import Site, reply
    record = []
    fake_playwright(monkeypatch, record)
    site = Site(lambda h: reply(h, "<html><body style='margin:0'><div style='height:1000px;background-color:#c80000;" + LINES + "'></div></body></html>", "text/html"))
    steps = []
    try:
        with caplog.at_level(logging.INFO, logger="studio.shots"):
            shot = take_local(f"http://127.0.0.1:{site.port}/", switches=frozenset({"chromium"}), on_step=steps.append)
    finally:
        site.close()
    img = pic(shot)
    assert [n for n, _ in record] == ["chromium"] and steps == [1, 2, 3, 4] and img.size == (1440, 1000) and near(img.getpixel((700, 300)), (200, 0, 0))
    line = [r.getMessage() for r in caplog.records if "try 1 starts" in r.getMessage()][0]
    assert "engine=chromium" in line and "switches=chromium" in line, line


def test_the_line_names_webkit_when_no_switch(caplog, allowed):
    import logging
    with caplog.at_level(logging.INFO, logger="studio.shots"):
        take_local(allowed)
    line = [r.getMessage() for r in caplog.records if "try 1 starts" in r.getMessage()][0]
    assert "engine=webkit" in line and "switches=" not in line, line


def test_the_chromium_switch_changes_nothing_without_the_operator_token(wired, monkeypatch):
    client, calls = wired
    seen = []
    real = shots.take

    def spy(address, *a, **k):
        seen.append(k.get("switches"))
        return real(address, *a, **k)

    monkeypatch.setattr(shots, "take", spy)
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", OP)
    client.post("/api/assess/site?x=chromium", json={"address": "https://example.com"})
    client.post("/api/assess/site?x=chromium", json={"address": "https://example.com"}, headers={"authorization": "Bearer wrong"})
    client.post("/api/assess/site?x=chromium", json={"address": "https://example.com"}, headers={"authorization": f"Bearer {OP}"})
    assert seen == [None, None, frozenset({"chromium"})], seen


def test_when_chromium_is_not_installed_the_reading_ends_with_the_plain_sentence_and_one_line(monkeypatch, caplog, allowed):
    import logging
    from playwright.async_api import Error as PwError
    home = os.path.expanduser("~")
    err = PwError(f"BrowserType.launch: Executable doesn't exist at {home}/.cache/ms-playwright/chromium-1243/chrome-linux/chrome\n"
                  "+------------------------------------------+\n| Looks like Playwright was just installed or updated. |\n| Please run: playwright install |\n+---+")
    fake_playwright(monkeypatch, [], err)
    t = time.monotonic()
    with caplog.at_level(logging.INFO, logger="studio.shots"):
        with pytest.raises(shots.ShotError) as e:
            take_local(allowed, switches=frozenset({"chromium"}))
    assert time.monotonic() - t < 10, "no hang"
    assert e.value.message == "The site could not be opened." and e.value.status == 502
    said = [r.getMessage() for r in caplog.records if "Chromium is not installed" in r.getMessage()]
    assert len(said) == 1, [r.getMessage() for r in caplog.records]
    assert "Traceback" not in e.value.message and home not in said[0] and home not in e.value.detail, "no path of the host, no stack"


def test_the_not_installed_sentence_goes_to_the_caller_through_the_real_child_too(tmp_path, caplog):
    import logging
    src = ("import sys\nfrom playwright.async_api import Error\nimport playwright.async_api as pwa\nfrom server import shots, shots_child\n"
           "class E:\n    async def launch(self, **kw): raise Error(\"BrowserType.launch: Executable doesn't exist at /x/chromium/chrome\")\n"
           "class P:\n    chromium = E(); webkit = E()\n"
           "class Ctx:\n    async def __aenter__(self): return P()\n    async def __aexit__(self, *a): return None\n"
           "pwa.async_playwright = lambda: Ctx()\n"
           "shots_child.run(sys.argv[1], 20.0, sys.argv[2], guard=lambda u: (True, ''), switches=frozenset({'chromium'}))\n")
    from tests.server.test_site_score import Site, reply
    site = Site(lambda h: reply(h, "<html><body>x</body></html>", "text/html"))
    out = tmp_path / "o.png"
    try:
        with caplog.at_level(logging.INFO, logger="studio.shots"):
            with pytest.raises(shots.ShotError) as e:
                shots._run_child([sys.executable, "-c", src, f"http://127.0.0.1:{site.port}/", str(out)], 60.0, None, None, out, cwd=shots._ROOT)
    finally:
        site.close()
    assert e.value.message == "The site could not be opened." and e.value.status == 502
    assert len([r for r in caplog.records if "Chromium is not installed" in r.getMessage()]) == 1


def test_the_host_facts_say_for_each_engine_whether_its_program_exists(tmp_path):
    here = tmp_path / "webkit-program"
    here.write_text("x")

    class Pw:
        class webkit:
            executable_path = str(here)

        class chromium:
            executable_path = str(tmp_path / "no-such-chromium")

    class Ctx:
        def __enter__(self):
            return Pw()

        def __exit__(self, *a):
            return None

    assert shots.engines_installed(lambda: Ctx()) == {"webkit": True, "chromium": False}

    class Broken:
        def __enter__(self):
            raise RuntimeError("driver did not start")

        def __exit__(self, *a):
            return None

    assert shots.engines_installed(lambda: Broken()) == {"webkit": None, "chromium": None}


def test_the_host_route_holds_the_engines_installed(make_client, monkeypatch):
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", OP)
    body = make_client().get("/api/operator/host", headers={"authorization": f"Bearer {OP}"}).json()
    got = body["engines_installed"]
    assert set(got) == {"webkit", "chromium"} and all(v in (True, False, None) for v in got.values())
    assert body["browser"].get("chromium") and body["browser"].get("webkit")  # the versions are still there


def test_a_library_error_with_a_path_of_the_host_is_cleaned_before_it_is_cut(monkeypatch):
    from playwright.async_api import Error as PwError
    monkeypatch.setenv("HOME", HOMEDIR)
    d = shots._detail(PwError("x " * 100 + f"{HOMEDIR}/.cache/ms-playwright/chromium-1/chrome"))
    assert HOMEDIR not in d and len(d) <= 300
    d2 = shots._detail(PwError("y" * 290 + HOMEDIR))  # the value sits across the cut
    assert HOMEDIR[:10] not in d2.replace("y", "")


# ---- never score a picture whose lower part did not render
def drawn(w, h, seed=1):
    """A synthetic part of a page that has content: a thin line every 120 px and short coloured blocks, so that no row run is a window high."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (w, h), (250, 250, 250))
    d = ImageDraw.Draw(im)
    for y in range(0, h, 120):
        d.rectangle([40, y, w - 40, y + 30], fill=(30 + (y // 120 * 37 + seed) % 200, 60, 120))
    return im


def canvas_of(parts):
    """parts: [("drawn" | colour tuple, height)] one under the other, 1440 wide."""
    from PIL import Image
    total = sum(h for _, h in parts)
    im = Image.new("RGB", (1440, total), (255, 255, 255))
    y = 0
    for kind, h in parts:
        im.paste(drawn(1440, h) if kind == "drawn" else Image.new("RGB", (1440, h), kind), (0, y))
        y += h
    return im


WHITE, DARK = (255, 255, 255), (20, 24, 31)


@pytest.mark.parametrize("top,rest,share", [(3600, 3600, 0.5), (4500, 2700, 0.375), (3720, 3480, 0.48)])
def test_the_three_host_cases_a_drawn_top_and_a_flat_rest_are_refused(top, rest, share):
    v = shots.blank_verdict(canvas_of([("drawn", top), (WHITE, rest)]))
    assert v["refuse"] is True and abs(v["share"] - share) < 0.02 and rest <= v["flat_end_px"] < rest + 150, v  # the light gap under the last block of the drawn part joins the flat end
    assert "flat end" in v["rule"] and "px" in v["rule"], v


def test_a_dark_flat_rest_is_refused_too():
    assert shots.blank_verdict(canvas_of([("drawn", 3600), (DARK, 3600)]))["refuse"] is True


@pytest.mark.parametrize("name,parts", [
    ("a white band of 1.5 windows in the middle", [("drawn", 1800), (WHITE, 1350), ("drawn", 2700), ("drawn", 600)]),
    ("a dark flat footer shorter than a window", [("drawn", 5400), (DARK, 600)]),
    ("a page of exactly 3 windows with a flat last half window", [("drawn", 2250), (WHITE, 450)]),
    ("a long page with a normal footer", [("drawn", 6900), (DARK, 300)]),
])
def test_a_page_that_is_rendered_to_its_footer_is_not_refused(name, parts):
    v = shots.blank_verdict(canvas_of(parts))
    assert v["refuse"] is False, (name, v)


def test_the_old_rule_by_share_is_unchanged():
    v = shots.blank_verdict(canvas_of([("drawn", 900), (WHITE, 4500)]))
    assert v["refuse"] is True and v["rule"].startswith("share ") and shots.BLANK_LIMIT == 0.6


def test_a_page_with_a_drawn_top_and_a_white_end_is_retaken_once_and_then_refused(caplog):
    import logging
    from tests.server.test_site_score import Site, reply
    page = "<html><body style='margin:0'><div style='height:3000px;background-color:#c80000;" + LINES + "'></div><div style='height:3000px'></div></body></html>"
    site = Site(lambda h: reply(h, page, "text/html"))
    try:
        with caplog.at_level(logging.INFO, logger="studio.shots"):
            with pytest.raises(shots.ShotError) as e:
                take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        site.close()
    assert e.value.message == shots.BLANK and e.value.status == 504
    assert "flat end" in e.value.detail and "3000 px" in e.value.detail, e.value.detail
    assert len([r for r in caplog.records if "picture looks unfinished" in r.getMessage()]) == 1  # one retake, then the sentence


def test_the_lines_say_which_rule_decided(tmp_path, caplog):
    import logging
    from tests.server.test_site_score import Site, reply
    good = "<html><body style='margin:0'><div style='height:3000px;background-color:#c80000;" + LINES + "'></div></body></html>"
    bad = "<html><body style='margin:0'><div style='height:3000px;background-color:#c80000;" + LINES + "'></div><div style='height:3000px'></div></body></html>"
    for page, ok in ((good, True), (bad, False)):
        site = Site(lambda h, p=page: reply(h, p, "text/html"))
        out = tmp_path / ("o.png" if ok else "p.png")
        caplog.clear()
        try:
            with caplog.at_level(logging.INFO, logger="studio.shots"):
                try:
                    shots._run_child([sys.executable, "-c", worker_src(), f"http://127.0.0.1:{site.port}/", str(out)], 120.0, None, None, out, cwd=shots._ROOT)
                except shots.ShotError:
                    pass
        finally:
            site.close()
        texts = [r.getMessage() for r in caplog.records]
        if ok:
            done = [t for t in texts if "picture done" in t][0]
            assert "flat_end_px" in done and "blank_rule" in done and "'blank_rule': 'none'" in done, done
        else:
            failed = [t for t in texts if "picture failed" in t][0]
            assert "rule: flat end 3000px" in failed and "flat end 3000 px" in failed, failed


# ---- the switch inview gives every part of a tall picture the time it needs (else the lower part of the picture stays white when the time for the parts runs out)
def count_screenshots(monkeypatch):
    import playwright.async_api as pwa
    n = {"count": 0}
    real = pwa.Page.screenshot

    async def counting(self, *a, **k):
        n["count"] += 1
        return await real(self, *a, **k)

    monkeypatch.setattr(pwa.Page, "screenshot", counting)
    return n


def eight_windows_site():
    from tests.server.test_site_score import Site, reply
    secs = "".join(f"<section style='height:900px;background-color:hsl({i * 40},50%,55%);{LINES}'></section>" for i in range(8))
    return Site(lambda h: reply(h, f"<html><body style='margin:0'>{secs}</body></html>", "text/html"))


def test_the_normal_capture_takes_every_part_of_a_slow_page_without_a_switch(monkeypatch):
    monkeypatch.setattr(shots, "SHOT_BUDGET", 0.6)  # the time for the parts: 0.9 s, as on a slow host (each part takes 0.5 s more with the switch slow)
    monkeypatch.setattr(shots, "blank_verdict", lambda c, share=None: {"refuse": False, "share": share or 0.0, "flat_end_px": 0, "rule": None})
    site = eight_windows_site()
    try:
        n = count_screenshots(monkeypatch)
        plain = take_local(f"http://127.0.0.1:{site.port}/", switches=frozenset({"slow"}))
        plain_count, n["count"] = n["count"], 0
        inview = take_local(f"http://127.0.0.1:{site.port}/", switches=frozenset({"slow", "inview"}))
        inview_count = n["count"]
    finally:
        site.close()
    assert plain_count == 8 and inview_count == 8, (plain_count, inview_count)  # the switch has no effect: every part gets the time it needs
    assert plain.blank_share == 0.0 and inview.blank_share == 0.0
    img = pic(inview)
    for w in range(8):  # content in every window down to the end
        assert not near(img.getpixel((700, 900 * w + 450)), (255, 255, 255)), w


def test_the_launch_and_the_first_capture_calls_are_the_same_with_and_without_inview(monkeypatch, allowed):
    from playwright.async_api import Error as PwError
    plain, view = [], []
    fake_playwright(monkeypatch, plain, PwError("stop"))
    with pytest.raises(PwError):
        take_local(allowed)
    fake_playwright(monkeypatch, view, PwError("stop"))
    with pytest.raises(PwError):
        take_local(allowed, switches=frozenset({"inview"}))
    assert [n for n, _ in view] == [n for n, _ in plain] == ["webkit"] and view[0][1] == plain[0][1]


def test_inview_changes_nothing_without_the_operator_token(wired, monkeypatch):
    client, calls = wired
    seen = []
    real = shots.take

    def spy(address, *a, **k):
        seen.append(k.get("switches"))
        return real(address, *a, **k)

    monkeypatch.setattr(shots, "take", spy)
    monkeypatch.setenv("STUDIO_OPERATOR_TOKEN", OP)
    client.post("/api/assess/site?x=inview", json={"address": "https://example.com"})
    client.post("/api/assess/site?x=inview", json={"address": "https://example.com"}, headers={"authorization": f"Bearer {OP}"})
    assert seen == [None, frozenset({"inview"})], seen


# ---- the working path is the visitor's path
VIEW_PAGE = ("<html><body style='margin:0;background-color:#c80000'><div style='height:1500px;" + LINES + "'></div>"
             "<script>document.body.style.backgroundColor = (innerWidth === 1440 && innerHeight === 900) ? '#00a000' : (innerHeight === 600 ? '#0000c8' : '#c80000');</script></body></html>")


class EngineFake:
    """Records every launch; `chromium` is 'works' (the real WebKit stands in for it), or 'missing' (the library says its program does not exist); WebKit is the real one."""

    def __init__(self, record, chromium, real):
        self.record = record
        outer = self

        class Web:
            async def launch(self, **kw):
                outer.record.append(("webkit", kw))
                return await real.webkit.launch(**kw)

        class Chrom:
            async def launch(self, **kw):
                outer.record.append(("chromium", kw))
                if chromium == "missing":
                    from playwright.async_api import Error as PwError
                    raise PwError("BrowserType.launch: Executable doesn't exist at /made/up/chromium/chrome")
                return await real.webkit.launch(**kw)

        self.webkit, self.chromium = Web(), Chrom()


def fake_engines(monkeypatch, record, chromium):
    import playwright.async_api as pwa
    real_ap = pwa.async_playwright

    class Ctx:
        async def __aenter__(self):
            self.cm = real_ap()
            return EngineFake(record, chromium, await self.cm.__aenter__())

        async def __aexit__(self, *a):
            return await self.cm.__aexit__(*a)

    monkeypatch.setattr(pwa, "async_playwright", lambda: Ctx())


async def crash_first_try(run, lighter):
    from playwright.async_api import Error as PwError
    if not lighter:
        raise PwError("Page.evaluate: Target crashed")
    return await run(lighter)


def view_site():
    from tests.server.test_site_score import Site, reply
    return Site(lambda h: reply(h, VIEW_PAGE, "text/html"))


def test_a_crash_of_the_first_try_gives_a_second_try_with_chromium_when_it_is_installed(monkeypatch):
    record, steps = [], []
    fake_engines(monkeypatch, record, "works")
    old = with_attempt(crash_first_try)
    site = view_site()
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/", on_step=steps.append)
    finally:
        restore_attempt(old)
        site.close()
    assert [n for n, _ in record] == ["chromium"] and shot.engine == "chromium" and shot.lighter is False
    assert near(pic(shot).getpixel((1000, 300)), (0, 160, 0)), "the same view as the first try: 1440 x 900"
    assert steps[:2] == [1, 2] and steps.count(5) == 1 and 3 in steps and 4 in steps, steps  # the same steps, and "Trying another way" once
    assert shots.STEPS[4] == "Trying another way"


def test_a_crash_of_the_first_try_gives_the_lighter_webkit_when_chromium_is_not_installed(monkeypatch, caplog):
    import logging
    record = []
    fake_engines(monkeypatch, record, "missing")
    old = with_attempt(crash_first_try)
    site = view_site()
    try:
        with caplog.at_level(logging.INFO, logger="studio.shots"):
            shot = take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        restore_attempt(old)
        site.close()
    assert [n for n, _ in record] == ["chromium", "webkit"] and shot.engine == "webkit" and shot.lighter is True
    assert near(pic(shot).getpixel((1000, 300)), (0, 0, 200)), "the lighter way: a window of 600"
    assert len([r for r in caplog.records if "Chromium is not installed" in r.getMessage()]) >= 1


def test_a_page_read_without_a_crash_never_starts_chromium(monkeypatch):
    record = []
    fake_engines(monkeypatch, record, "works")
    site = view_site()
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        site.close()
    assert [n for n, _ in record] == ["webkit"] and shot.engine == "webkit" and shot.lighter is False


def test_the_switch_chromium_still_forces_chromium_on_the_first_try(monkeypatch):
    record = []
    fake_engines(monkeypatch, record, "works")
    site = view_site()
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/", switches=frozenset({"chromium"}))
    finally:
        site.close()
    assert [n for n, _ in record] == ["chromium"] and shot.engine == "chromium"


def test_a_first_try_that_crashes_after_its_clock_still_leaves_the_second_try_90_seconds(monkeypatch):
    from playwright.async_api import Error as PwError
    for name in ("LOAD_WAIT", "LOAD_QUIET_MAX", "SCROLL_BUDGET", "SHOT_BUDGET", "EXTRA_PASS"):
        monkeypatch.setattr(shots, name, 1.0)  # the clock of the first try is 5.5 s
    assert shots.SECOND_TRY_CLOCK >= 90
    reports = []

    async def late_crash(run, lighter):
        if not lighter:
            await asyncio.sleep(6.0)  # the first try used all its clock (and more) before it crashed
            raise PwError("Page.evaluate: Target crashed")
        return await run(lighter)

    import asyncio
    old = with_attempt(late_crash)
    site = view_site()
    try:
        shot = shots._work(f"http://127.0.0.1:{site.port}/", lambda u: (True, ""), None, 20.0, lambda n: None, None, report=reports.append)
    finally:
        restore_attempt(old)
        site.close()
    assert reports and reports[0]["second_clock_s"] >= 89.0, reports
    assert shot.engine in ("webkit", "chromium")


def test_the_one_stated_limit_of_a_reading_is_the_sum_written_in_the_code():
    assert shots.stated_limit(20.0) == 20.0 + shots.LAUNCH + shots.work_total() + shots.SECOND_TRY_CLOCK + shots.MARGIN
    assert 200 <= shots.stated_limit(20.0) <= 215, shots.stated_limit(20.0)


def test_the_line_picture_done_says_which_engine_took_the_picture(tmp_path, caplog):
    import logging
    err, rows = run_crashing_worker(tmp_path, "first", caplog)
    assert err is None
    done = [m for _, m in rows if "picture done" in m][0]
    assert "'engine': 'webkit'" in done, done  # the second try here is the lighter WebKit (no Chromium can start in this test)


def test_after_a_retake_the_fixed_bar_is_in_the_first_part_and_not_in_the_others(monkeypatch):
    from tests.server.test_site_score import Site, reply
    secs = "".join(f"<section style='height:900px;background-color:hsl({i * 70},50%,60%);{LINES}'></section>" for i in range(4))
    page = ("<html><body style='margin:0'><div style='position:fixed;top:0;left:0;width:100%;height:80px;background:#ff00aa;z-index:9'></div>" + secs + "</body></html>")
    calls = []
    real = shots.blank_verdict

    def first_unfinished(canvas, share=None):
        calls.append(1)
        v = real(canvas, share)
        return {**v, "refuse": len(calls) == 1, "rule": "made-up: the first walk is judged unfinished"}  # the first walk is unfinished, the retake is accepted

    monkeypatch.setattr(shots, "blank_verdict", first_unfinished)
    site = Site(lambda h: reply(h, page, "text/html"))
    try:
        shot = take_local(f"http://127.0.0.1:{site.port}/")
    finally:
        site.close()
    assert len(calls) == 2, "one retake happened"
    img = pic(shot)
    assert near(img.getpixel((700, 40)), (255, 0, 170)), "the bar is in the first part of the retake"
    assert [k for k in range(1, 4) if near(img.getpixel((700, 900 * k + 40)), (255, 0, 170))] == [], "and not in the later parts"
