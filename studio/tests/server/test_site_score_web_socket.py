"""A page that opens a web socket: the picture of the site still comes, in time, and the socket reaches no server.

The picture is taken in a child process with a time limit, because the fault this file guards against never returns:
the handler of the web socket called the browser library from inside its own event loop and turned for ever.
"""
import socket
import subprocess
import sys
import threading
from pathlib import Path

import pytest

from tests.server.test_site_score import Site, reply

STUDIO = Path(__file__).resolve().parents[2]
LIMIT = 90  # seconds for one short local page; a healthy run takes a few seconds

CHILD = """
import sys
sys.path.insert(0, sys.argv[1])
from server import shots
png = shots.take(sys.argv[2], guard=lambda u: (True, ""))
sys.stdout.write("PNG %d %s" % (len(png), bytes(png[:4]) == b"\\x89PNG"))
import io
from PIL import Image
sys.stdout.write(" COLOUR %d,%d,%d" % Image.open(io.BytesIO(bytes(png))).convert("RGB").getpixel((1300, 300)))
"""
OPEN_COLOUR = (255, 0, 170)  # what the page paints when its socket opens: #ff00aa


class Listener:
    """A local port that only counts who connects: the place the page's web socket points at."""

    def __init__(self):
        self.sock = socket.socket()
        self.sock.bind(("127.0.0.1", 0))
        self.sock.listen(8)
        self.sock.settimeout(0.2)
        self.port = self.sock.getsockname()[1]
        self.hits = 0
        self._stop = threading.Event()
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        while not self._stop.is_set():
            try:
                c, _ = self.sock.accept()
            except OSError:
                continue
            self.hits += 1
            c.close()

    def close(self):
        self._stop.set()
        self.sock.close()


@pytest.fixture(scope="module")
def one_take():
    ws = Listener()
    page = ("<html><body style='margin:0'><h1>Live page</h1><div style='height:600px'></div>"
            f"<script>try {{ const s = new WebSocket('ws://127.0.0.1:{ws.port}/live'); s.onopen = () => {{ document.body.style.background = '#ff00aa'; s.send('hello'); }}; }} catch (e) {{}}</script>"
            "</body></html>")
    site = Site(lambda h: reply(h, page))
    out = {"ws": ws}
    try:
        try:
            r = subprocess.run([sys.executable, "-c", CHILD, str(STUDIO), f"http://127.0.0.1:{site.port}/"], capture_output=True, text=True, timeout=LIMIT)
            out.update(ended=True, code=r.returncode, stdout=r.stdout, stderr=r.stderr[-600:])
        except subprocess.TimeoutExpired:
            out.update(ended=False, code=None, stdout="", stderr="")
        yield out
    finally:
        site.close()
        ws.close()


def test_take_of_a_page_that_opens_a_web_socket_ends_in_time(one_take):
    assert one_take["ended"], f"the picture of a page with a web socket did not end in {LIMIT} seconds"


def test_take_of_a_page_that_opens_a_web_socket_gives_a_picture(one_take):
    assert one_take["ended"] and one_take["code"] == 0 and one_take["stdout"].startswith("PNG") and " True " in one_take["stdout"], one_take["stderr"]


def test_the_web_socket_of_a_page_reaches_no_server(one_take):
    assert one_take["ended"], "no verdict: the picture did not end"
    assert one_take["ws"].hits == 0


def test_the_web_socket_of_a_page_is_routed_and_opens_inside_the_browser(one_take):
    """Counting 0 connections alone would also hold if the socket were never opened: the page paints one known colour when its socket opens."""
    assert one_take["ended"] and one_take["code"] == 0, one_take["stderr"]
    colour = tuple(int(x) for x in one_take["stdout"].split("COLOUR ")[1].split(","))
    assert colour == OPEN_COLOUR, f"the socket did not open in the page: the picture shows {colour}"
