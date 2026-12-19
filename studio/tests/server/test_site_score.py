"""The address of a site becomes a reading: the guard on addresses, the browser step, the route."""
import json
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from server import netguard, shots

PUBLIC, PRIVATE = "93.184.216.34", "10.0.0.5"
HOSTS = {"example.com": [PUBLIC], "mixed.test": [PUBLIC, PRIVATE], "inner.test": ["10.9.9.9"], "meta.test": ["169.254.169.254"], "v6.test": ["::1"], "dead.test": []}
NOT_PUBLIC = "This is not a public web address."


def fake_resolver(host, port):
    if host not in HOSTS:
        raise OSError("no such host")
    return HOSTS[host]


REFUSED = ["http://127.0.0.1", "http://localhost:8620", "http://10.0.0.5", "http://192.168.1.1", "http://169.254.169.254/latest/meta-data", "http://[::1]",
           "file:///etc/passwd", "ftp://example.com", "http://user:pass@example.com", "http://example.com:8080", "http://mixed.test", "http://inner.test/",
           "http://meta.test/", "http://v6.test/", "http://printer.local", "http://db.internal", "http://2130706433/", "http://0x7f.1/", "http://[::ffff:127.0.0.1]/",
           "127.0.0.1:8620", "javascript:alert(1)", "http://100.64.0.1/", "http://0.0.0.0/", "http://224.0.0.1/"]


@pytest.mark.parametrize("address", REFUSED)
def test_guard_refuses(address):
    ok, reason = netguard.check(address, fake_resolver)
    assert ok is False and reason == NOT_PUBLIC, (address, ok, reason)


@pytest.mark.parametrize("address,url", [("example.com", "https://example.com/"), ("https://example.com/path", "https://example.com/path"), ("http://example.com:80/x", "http://example.com:80/x")])
def test_guard_accepts(address, url):
    assert netguard.check(address, fake_resolver) == (True, "")
    assert netguard.normalize(address) == url


def test_guard_unknown_host_is_a_plain_sentence():
    ok, reason = netguard.check("nowhere.test", fake_resolver)
    assert ok is False and reason == "No site was found at this address."


def test_guard_empty():
    ok, reason = netguard.check("   ", fake_resolver)
    assert ok is False and reason == "Type the address of a site."


# ---- the browser step, in the real WebKit, against two local servers (the guard is a parameter so that the local ones can stand in)
class Site:
    def __init__(self, handler):
        self.hits = []
        outer = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                outer.hits.append(self.path)
                handler(self)

        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.port = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()

    def close(self):
        self.srv.shutdown()
        self.srv.server_close()


def reply(h, body, ctype="text/html"):
    data = body.encode()
    h.send_response(200)
    h.send_header("Content-Type", ctype)
    h.send_header("Content-Length", str(len(data)))
    h.end_headers()
    h.wfile.write(data)


@pytest.fixture
def two_sites():
    b = Site(lambda h: reply(h, "x", "text/plain"))
    state = {"b": b}

    def a_handler(h):
        p = h.path
        if p == "/":
            reply(h, f"<html><body style='background:#fff'><h1>Local page</h1><div style='height:800px'></div><img src='http://127.0.0.1:{b.port}/pixel.png'></body></html>")
        elif p == "/r":
            h.send_response(302); h.send_header("Location", f"http://127.0.0.1:{b.port}/"); h.send_header("Content-Length", "0"); h.end_headers()
        elif p.startswith("/c/"):
            n = int(p[3:])
            h.send_response(302); h.send_header("Location", f"/c/{n + 1}"); h.send_header("Content-Length", "0"); h.end_headers()
        elif p == "/silent":
            threading.Event().wait(30)
        else:
            reply(h, "<html><body>ok</body></html>")

    a = Site(a_handler)
    state["a"] = a
    yield state
    a.close()
    b.close()


def only(port):
    return lambda url: (f":{port}/" in url, NOT_PUBLIC)


def test_take_makes_a_short_page_as_it_is_and_blocks_a_refused_subrequest(two_sites):
    a, b = two_sites["a"], two_sites["b"]
    png = shots.take(f"http://127.0.0.1:{a.port}/", guard=only(a.port))
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    from PIL import Image
    import io
    assert Image.open(io.BytesIO(png)).size == (1440, 900)  # this page is exactly one screen long (body 900 px)
    assert "/" in a.hits and b.hits == []


def test_take_refuses_a_redirect_to_a_refused_address(two_sites):
    a, b = two_sites["a"], two_sites["b"]
    with pytest.raises(shots.ShotError) as e:
        shots.take(f"http://127.0.0.1:{a.port}/r", guard=only(a.port))
    assert e.value.message == NOT_PUBLIC and b.hits == []


def test_take_stops_after_three_redirects(two_sites):
    a = two_sites["a"]
    with pytest.raises(shots.ShotError) as e:
        shots.take(f"http://127.0.0.1:{a.port}/c/0", guard=only(a.port))
    assert e.value.message == "The site sends you around too many times."


def test_take_gives_up_on_a_silent_site(two_sites):
    a = two_sites["a"]
    with pytest.raises(shots.ShotError) as e:
        shots.take(f"http://127.0.0.1:{a.port}/silent", guard=only(a.port), budget=5.0)
    assert e.value.message == "The site did not answer in 20 seconds."


# ---- the route
@pytest.fixture
def wired(monkeypatch, make_client, png_1440):
    from server import service
    calls = {"take": [], "assess": 0}
    monkeypatch.setattr(netguard, "_RESOLVE", fake_resolver)

    def fake_take(address, *a, on_step=None, **k):
        calls["take"].append(address)
        for n in (1, 2, 3, 4):
            on_step and on_step(n)
        return png_1440

    monkeypatch.setattr(shots, "take", fake_take)
    real = service.assess

    async def counted(*a, **k):
        calls["assess"] += 1
        return await real(*a, **k)

    monkeypatch.setattr(service, "assess", counted)
    return make_client(), calls


@pytest.mark.parametrize("address", ["http://127.0.0.1:8620", "http://169.254.169.254/latest/meta-data", "file:///etc/passwd", "http://mixed.test"])
@pytest.mark.parametrize("stream", [0, 1])
def test_route_refuses_in_one_sentence_and_starts_nothing(wired, address, stream):
    client, calls = wired
    r = client.post(f"/api/assess/site?stream={stream}", json={"address": address})
    assert r.status_code == 422 and r.json() == {"error": NOT_PUBLIC}
    assert calls["take"] == [] and calls["assess"] == 0


def test_route_empty_address(wired):
    client, calls = wired
    r = client.post("/api/assess/site", json={"address": ""})
    assert r.status_code == 400 and r.json() == {"error": "Type the address of a site."}
    assert calls["take"] == [] and calls["assess"] == 0


def test_route_accepted_address_takes_one_picture_and_starts_one_reading(wired):
    client, calls = wired
    r = client.post("/api/assess/site?stream=1", json={"address": "example.com"})
    assert r.status_code == 200
    lines = [json.loads(x) for x in r.text.splitlines() if x.strip()]
    steps = [x["step"] for x in lines if "step" in x]
    assert [x["text"] for x in steps] == ["Finding the site", "Loading the page", "Scrolling to its end", "Taking the picture"] and [x["n"] for x in steps] == [1, 2, 3, 4]
    pic = next(x for x in lines if "picture" in x)
    assert lines.index(pic) > lines.index({"step": steps[-1]}) and pic["picture"]["size"] == [1440, 900]
    done = lines[-1]["done"]
    assert done["address"] == "https://example.com/" and done["score"] is not None
    assert calls["take"] == ["https://example.com/"] and calls["assess"] == 1
    saved = client.get(f"/api/assessments/{done['id']}").json()
    assert saved["address"] == "https://example.com/"


def test_route_without_stream_answers_the_reading(wired):
    client, calls = wired
    r = client.post("/api/assess/site", json={"address": "https://example.com/path"})
    assert r.status_code == 200 and r.json()["address"] == "https://example.com/path"
    assert calls["take"] == ["https://example.com/path"] and calls["assess"] == 1


def test_route_silent_site_answers_one_sentence_and_starts_no_reading(wired, monkeypatch):
    client, calls = wired

    def silent(address, *a, on_step=None, **k):
        on_step and on_step(1)
        raise shots.ShotError("The site did not answer in 20 seconds.", 504)

    monkeypatch.setattr(shots, "take", silent)
    r = client.post("/api/assess/site?stream=1", json={"address": "example.com"})
    lines = [json.loads(x) for x in r.text.splitlines() if x.strip()]
    assert lines[0]["step"]["text"] == "Finding the site"
    assert lines[-1] == {"error": "The site did not answer in 20 seconds.", "status": 504}
    assert calls["assess"] == 0
    assert client.get("/api/assessments").json()["assessments"] == []


@pytest.fixture
def png_1440():
    import io
    from PIL import Image
    b = io.BytesIO()
    Image.new("RGB", (1440, 900), (250, 250, 250)).save(b, "PNG")
    return b.getvalue()


@pytest.fixture(autouse=True)
def real_browser_cache(monkeypatch):
    """The shared fixture of this folder points HOME at an empty folder; the browser stays where the machine keeps it."""
    import os
    import pwd
    monkeypatch.setenv("PLAYWRIGHT_BROWSERS_PATH", os.path.join(pwd.getpwuid(os.getuid()).pw_dir, "Library", "Caches", "ms-playwright"))


# ---- the whole page
def page_site(handler_html, extra=None):
    b = Site(lambda h: reply(h, "x", "text/plain"))

    def hd(h):
        if h.path == "/":
            reply(h, handler_html(b.port))
        elif h.path.startswith("/more"):
            reply(h, "<div style='height:1500px;background:#c33'>late</div>", "text/html")
        else:
            reply(h, "x", "text/plain")

    return Site(hd), b


def size_of(png):
    import io
    from PIL import Image
    return Image.open(io.BytesIO(png)).size


def test_take_page_that_grows_while_it_scrolls():
    html = lambda bp: ("<html><body style='margin:0'><div id=a style='height:1000px;background-color:#eee;background-image:repeating-linear-gradient(#777 0 2px,transparent 2px 200px)'>top</div><div id=m></div>"
                       "<script>let done=false;addEventListener('scroll',()=>{if(scrollY>50&&!done){done=true;setTimeout(()=>{"
                       "const d=document.createElement('div');d.style.cssText='height:2000px;background-color:#39c;background-image:repeating-linear-gradient(#777 0 2px,transparent 2px 200px)';d.textContent='grown';document.getElementById('m').append(d)},150)}})</script></body></html>")
    a, b = page_site(html)
    try:
        png = shots.take(f"http://127.0.0.1:{a.port}/", guard=only(a.port))
        assert size_of(png) == (1440, 3000) and png.cut is False
    finally:
        a.close(); b.close()


def test_take_page_of_twenty_screens_is_cut_at_7200():
    html = lambda bp: "<html><body style='margin:0'><div style='height:18000px;background:linear-gradient(#fff,#369)'>long</div></body></html>"
    a, b = page_site(html)
    try:
        png = shots.take(f"http://127.0.0.1:{a.port}/", guard=only(a.port))
        assert size_of(png) == (1440, 7200) and png.cut is True and png.page_height == 18000
    finally:
        a.close(); b.close()


def test_take_page_of_half_a_screen_is_not_padded():
    html = lambda bp: "<!doctype html><html><body style='margin:0'><div style='height:450px;background:#9c6'>short</div></body></html>"
    a, b = page_site(html)
    try:
        png = shots.take(f"http://127.0.0.1:{a.port}/", guard=only(a.port))
        assert size_of(png) == (1440, 450) and png.cut is False
    finally:
        a.close(); b.close()


def test_take_blocks_a_late_request_to_a_refused_address_during_the_scroll():
    html = lambda bp: ("<html><body style='margin:0'><div style='height:3000px;background-color:#eee;background-image:repeating-linear-gradient(#777 0 2px,transparent 2px 200px)'>x</div><script>let d=false;addEventListener('scroll',()=>{if(!d){d=true;"
                       f"const i=new Image();i.src='http://127.0.0.1:{bp}/late.png';fetch('http://127.0.0.1:{bp}/late.json').catch(()=>0)}}}})</script></body></html>")
    a, b = page_site(html)
    try:
        png = shots.take(f"http://127.0.0.1:{a.port}/", guard=only(a.port))
        assert size_of(png) == (1440, 3000) and b.hits == []
    finally:
        a.close(); b.close()


def test_take_reports_each_step_in_order(two_sites):
    a = two_sites["a"]
    seen = []
    shots.take(f"http://127.0.0.1:{a.port}/x", guard=only(a.port), on_step=seen.append)
    assert seen == [1, 2, 3, 4]


def test_take_page_that_never_stops_loading_still_gives_a_picture():
    state = {}

    def hd(h):
        if h.path == "/":
            reply(h, "<html><body style='margin:0'><div style='height:1200px;background:#eee'>here</div><img src='/slow.png'></body></html>")
        else:
            threading.Event().wait(25)

    a = Site(hd)
    try:
        t0 = __import__("time").monotonic()
        png = shots.take(f"http://127.0.0.1:{a.port}/", guard=only(a.port))
        assert size_of(png)[1] >= 1200 and __import__("time").monotonic() - t0 < 30
    finally:
        a.close()


def test_route_a_cut_page_says_so_in_the_record(wired, monkeypatch, png_1440):
    client, calls = wired

    def tall(address, *a, on_step=None, **k):
        out = shots.Shot(png_1440)
        out.cut, out.page_height = True, 18000
        return out

    monkeypatch.setattr(shots, "take", tall)
    r = client.post("/api/assess/site", json={"address": "example.com"})
    assert r.status_code == 200 and r.json()["page_cut"] == "The page is cut after 8 screens."
    assert client.get(f"/api/assessments/{r.json()['id']}").json()["page_cut"] == "The page is cut after 8 screens."


def test_route_a_whole_page_has_no_cut_field(wired):
    client, calls = wired
    r = client.post("/api/assess/site", json={"address": "example.com"})
    assert "page_cut" not in r.json()


# ---- pinning: the address that was checked is the address that is connected to
def test_pin_host_returns_a_checked_public_address():
    assert netguard.pin_host("example.com", 443, fake_resolver) == PUBLIC


@pytest.mark.parametrize("host", ["mixed.test", "inner.test", "meta.test", "v6.test", "127.0.0.1", "10.0.0.5", "localhost", "printer.local"])
def test_pin_host_refuses_when_any_address_is_not_public(host):
    with pytest.raises(ValueError) as e:
        netguard.pin_host(host, 80, fake_resolver)
    assert str(e.value) == NOT_PUBLIC


def test_pin_host_resolver_that_answers_public_then_private_is_asked_once_and_pinned_to_public():
    calls = []

    def flip(host, port):
        calls.append(host)
        return [PUBLIC] if len(calls) == 1 else [PRIVATE]

    ip = netguard.pin_host("flip.test", 443, flip)
    assert ip == PUBLIC and calls == ["flip.test"]


def test_take_resolves_a_host_once_and_connects_to_that_address(two_sites):
    """A name that answers a public address first and a private one after: the browser step asks once and connects to the first, for every request."""
    a = two_sites["a"]
    calls = []

    def flip(host, port):
        calls.append(host)
        return "127.0.0.1" if len(calls) == 1 else "10.0.0.5"  # the first answer stands in for the checked address, the second must never be used

    png = shots.take(f"http://pin.test:{a.port}/", guard=lambda u: (f":{a.port}/" in u, NOT_PUBLIC), resolve=flip)
    assert size_of(png)[0] == 1440 and calls == ["pin.test"] and "/" in a.hits


def test_take_refuses_when_the_pin_is_refused(two_sites):
    a = two_sites["a"]

    def refuse(host, port):
        raise ValueError(NOT_PUBLIC)

    with pytest.raises(shots.ShotError) as e:
        shots.take(f"http://pin.test:{a.port}/", guard=lambda u: (True, ""), resolve=refuse)
    assert e.value.message == NOT_PUBLIC and a.hits == []


# ---- the height of the cut is one setting
def test_take_cut_height_comes_from_the_environment(monkeypatch):
    monkeypatch.setenv("STUDIO_SITE_MAX_HEIGHT", "2880")
    html = lambda bp: "<!doctype html><html><body style='margin:0'><div style='height:9000px;background:linear-gradient(#fff,#369)'>long</div></body></html>"
    a, b = page_site(html)
    try:
        png = shots.take(f"http://127.0.0.1:{a.port}/", guard=only(a.port))
        assert size_of(png) == (1440, 2880) and png.cut is True and png.page_height == 9000
    finally:
        a.close(); b.close()


@pytest.mark.parametrize("value,expected", [(None, 7200), ("2880", 2880), ("", 7200), ("abc", 7200), ("-5", 7200), ("100", 900), ("99999", 7200)])
def test_max_height_setting(monkeypatch, value, expected):
    if value is None:
        monkeypatch.delenv("STUDIO_SITE_MAX_HEIGHT", raising=False)
    else:
        monkeypatch.setenv("STUDIO_SITE_MAX_HEIGHT", value)
    assert shots.max_height() == expected


@pytest.mark.parametrize("value,sentence", [(None, "The page is cut after 8 screens."), ("2880", "The page is cut after 3.2 screens."), ("1800", "The page is cut after 2 screens.")])
def test_route_the_cut_sentence_says_the_true_number_of_screens(wired, monkeypatch, png_1440, value, sentence):
    client, calls = wired
    if value is None:
        monkeypatch.delenv("STUDIO_SITE_MAX_HEIGHT", raising=False)
    else:
        monkeypatch.setenv("STUDIO_SITE_MAX_HEIGHT", value)

    def tall(address, *a, on_step=None, **k):
        out = shots.Shot(png_1440)
        out.cut, out.page_height = True, 18000
        return out

    monkeypatch.setattr(shots, "take", tall)
    r = client.post("/api/assess/site", json={"address": "example.com"})
    assert r.status_code == 200 and r.json()["page_cut"] == sentence
