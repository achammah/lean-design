"""The trace of the calls to Gemini: one line per try, a table per step, an event when a call waits long.
No real call is made: urlopen, the key, sleep and the trace file are stubbed."""
import io
import json
import urllib.error

import pytest
from PIL import Image

from engine import vision, names, decide


class Answer(io.BytesIO):
    def __init__(self, data):
        super().__init__(json.dumps(data).encode())


@pytest.fixture
def stub(monkeypatch, tmp_path):
    """Replies are taken in turn from a list: a dict is an answer, an int an HTTP error, an Exception is raised, a float is a slow answer."""
    state = {"replies": [], "calls": 0, "pauses": [], "now": [0.0]}
    monkeypatch.setattr(vision, "gemini_key", lambda: "AIzaSyFAKEKEY-not-real")
    monkeypatch.setattr(vision, "TRACE_FILE", tmp_path / "tries.log")

    def sleep(seconds):
        state["pauses"].append(seconds)
        state["now"][0] += seconds
    clock = state["now"]
    monkeypatch.setattr(vision.time, "sleep", sleep)
    monkeypatch.setattr(vision.time, "monotonic", lambda: clock[0])

    def urlopen(request, timeout=None):
        state["calls"] += 1
        item = state["replies"].pop(0)
        if isinstance(item, tuple):                # (seconds that the answer took, then what it is)
            clock[0] += item[0]
            item = item[1]
        if isinstance(item, int):
            raise urllib.error.HTTPError(request.full_url, item, "x", {}, io.BytesIO(b"busy AIzaSyFAKEKEY-not-real"))
        if isinstance(item, Exception):
            raise item
        return Answer(item)
    monkeypatch.setattr(vision.urllib.request, "urlopen", urlopen)
    state["trace"] = tmp_path / "tries.log"
    return state


def test_a_503_is_a_retry_and_the_key_is_in_no_line(stub):
    stub["replies"] = [(1.5, 503), (0.5, {"answers": {"a": 1}})]
    decider = vision.Decider()
    image = Image.new("RGB", (8, 8))
    assert decider.ask(image, {"a": {"type": "choice"}}) == {"a": 1}
    table = decider.table()
    assert list(table.values())[0]["calls"] == 1
    assert list(table.values())[0]["retries"] == 1
    assert list(table.values())[0]["timeouts"] == 0
    assert stub["pauses"] == [4]
    lines = stub["trace"].read_text()
    assert "503" in lines and "200" in lines and len(lines.strip().splitlines()) == 2
    assert "AIza" not in lines and "FAKEKEY" not in lines
    assert "AIza" not in json.dumps(decider.calls_log.rows)


def test_a_slow_answer_and_time_outs_are_counted(stub):
    stub["replies"] = [(90, TimeoutError("timed out")), (90, urllib.error.URLError(TimeoutError("timed out"))), (3.2, {"answers": {}})]
    decider = vision.Decider()
    decider.ask(Image.new("RGB", (8, 8)), {"a": {}})
    row = list(decider.table().values())[0]
    assert row == {"calls": 1, "retries": 2, "timeouts": 2, "slowest": row["slowest"]}
    assert row["slowest"] == pytest.approx(90 + 3 + 90 + 3 + 3.2)      # the whole call: two time-outs, their pauses and the answer
    assert [r["status"] for r in decider.calls_log.rows] == ["time-out", "time-out", "200"]
    assert [r["try"] for r in decider.calls_log.rows] == [1, 2, 3]
    assert stub["calls"] == 3


def test_an_error_class_is_the_status(stub):
    stub["replies"] = [ConnectionResetError("x")] * 3
    reply = vision.post(vision.DECISION_URL, {}, step="media")
    assert "error" in reply
    assert [r["status"] for r in vision.LOOSE.rows[-3:]] == ["ConnectionResetError"] * 3
    assert vision.LOOSE.table()["media"]["retries"] >= 2


def test_the_step_comes_from_the_caller(stub, monkeypatch):
    from engine import tree
    stub["replies"] = [{"answers": {"kind": {"probabilities": {"x": 1.0}}, "twin": {"choice": "pink", "probabilities": {"pink": 1.0}},
                                    "media": {"choice": "photo", "probabilities": {"photo": 1.0}}}}] * 3
    decider = vision.Decider()
    image = Image.new("RGB", (40, 40))
    part = {"id": "p1", "b": (0, 0, 20, 20), "k": "media", "p": 0.5, "g": "box", "found": 0.5}
    other = dict(part, id="p2", b=(2, 2, 18, 18))
    names.name_frames(decider, image, [dict(part)])
    monkeypatch.setattr(tree, "twins", lambda items: [(0, 1)])
    names.settle_twins(decider, image, [dict(part, k="list"), dict(other, k="list")])
    names.read_media(decider, image, [dict(part)])
    assert [r["step"] for r in decider.calls_log.rows] == ["names", "twins", "media"]
    assert sorted(decider.table()) == ["media", "names", "twins"]


def test_decide_request_is_the_decide_step(stub):
    stub["replies"] = [{"answers": {}}]
    decider = vision.Decider()
    decide.request(decider, [], {"q": {}})
    assert list(decider.table()) == ["decide"]


def test_the_stream_says_it_waits_after_15_seconds(stub, monkeypatch):
    events, fired = [], []

    class Timer:
        def __init__(self, seconds, function):
            fired.append(seconds)
            self.function, self.daemon = function, False

        def start(self):
            stub["now"][0] += vision.WAIT_NOTICE        # the call has waited its 15 s
            self.function()

        def cancel(self):
            pass
    monkeypatch.setattr(vision.threading, "Timer", Timer)
    stub["replies"] = [{"answers": {}}]
    decider = vision.Decider(emit=events.append)
    decider.ask(Image.new("RGB", (8, 8)), {"a": {}})
    assert fired == [15]
    assert len(events) == 1
    wait = events[0]["gemini_wait"]
    assert wait["step"] == "test_vision_log"      # no rule for this module: the step is the module of the caller
    assert wait["seconds"] == 15.0 and wait["try"] == 1


def test_a_quick_call_emits_nothing(stub):
    events = []
    stub["replies"] = [(0.2, {"answers": {}})]
    vision.Decider(emit=events.append).ask(Image.new("RGB", (8, 8)), {"a": {}})
    assert events == []


def test_no_key_is_no_try(monkeypatch):
    monkeypatch.setattr(vision, "gemini_key", lambda: None)
    before = len(vision.LOOSE.rows)
    assert "no Gemini key" in vision.post(vision.DECISION_URL, {})["error"]
    assert len(vision.LOOSE.rows) == before


def test_the_named_limits_keep_their_values():
    assert (vision.CALL_TIMEOUT, vision.CALL_TRIES, vision.WRITE_TIMEOUT) == (90, 3, 60)
