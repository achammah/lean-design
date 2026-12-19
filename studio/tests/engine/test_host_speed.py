"""The parallel work of a reading is readable and settable while the server runs (engine/tall.py settings() and override()).
H1 settings() has exactly the nine keys; H2 override() sets workers and threads and override() with none goes back;
H3 the next sessions of the frame finder and of the text reader have the threads asked for (read from the session's own option) and the others are dropped;
H4 a reading in progress ends without an error when override() is called; H5 the same words and parts for workers 1 and 4 and threads 1 and 4;
H6 with no override every number is what the code gave before. A fake ONNX Runtime and a fake text reader answer."""
import os
import sys
import threading
import types

import pytest
from PIL import Image

from engine import framefinder, tall
from engine.pixels import parse

KEYS = {"cpus", "affinity", "cpu_count", "cgroup_cpus", "slice_workers", "ort_threads", "ocr_threads", "override", "sessions_built"}
NAMES = ("STUDIO_SLICE_WORKERS", "STUDIO_ORT_THREADS")


@pytest.fixture(autouse=True)
def plain(monkeypatch):
    for name in NAMES:
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(tall, "_cgroup_cpus", lambda *a: None, raising=False)
    monkeypatch.setattr(parse, "_eng", [None])
    yield
    if hasattr(tall, "override"):
        tall.override()


class Options:
    pass


def fake_runtime(monkeypatch, run=None, made=None):
    made = [] if made is None else made

    def session(path, sess_options=None, providers=None):
        s = types.SimpleNamespace(options=sess_options, get_inputs=lambda: [types.SimpleNamespace(shape=[1, 3, 64, 64], name="x")],
                                  run=run or (lambda *a: [None]))
        made.append(s)
        return s
    monkeypatch.setitem(sys.modules, "onnxruntime", types.SimpleNamespace(SessionOptions=Options, InferenceSession=session))
    return made


def fake_ocr(monkeypatch, made=None):
    made = [] if made is None else made
    monkeypatch.setitem(sys.modules, "rapidocr", types.SimpleNamespace(RapidOCR=lambda params=None: made.append(params) or object()))
    return made


def finder(tmp_path):
    (tmp_path / "m.onnx").write_bytes(b"x")
    (tmp_path / "m.json").write_text('{"imgsz": 64, "names": {"0": "a"}}')
    return framefinder.FrameFinder(tmp_path / "m.onnx", tmp_path / "m.json")


def test_h1_settings_has_exactly_these_keys(monkeypatch):
    monkeypatch.setenv("OMP_NUM_THREADS", "3")
    got = tall.settings()
    assert set(got) == KEYS
    assert got["cpus"] == tall.cpus() == 3
    assert got["cgroup_cpus"] is None and got["override"] is None
    assert got["slice_workers"] == tall.slice_workers(8) == 3
    assert got["ort_threads"] == 3 and got["ocr_threads"] == 3
    assert got["cpu_count"] == (os.cpu_count() or 1)
    assert got["affinity"] == (len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else (os.cpu_count() or 1))
    assert isinstance(got["sessions_built"], int)


def test_h1_cgroup_shows_in_settings(monkeypatch):
    monkeypatch.setattr(tall, "_cgroup_cpus", lambda *a: 2)
    assert tall.settings()["cgroup_cpus"] == 2


def test_h2_override_sets_both_and_none_goes_back(monkeypatch):
    monkeypatch.setenv("OMP_NUM_THREADS", "6")
    before = tall.settings()
    got = tall.override(workers=2, threads=5)
    assert set(got) == KEYS and got == tall.settings()
    assert got["override"] == {"workers": 2, "threads": 5}
    assert got["slice_workers"] == 2 and got["ort_threads"] == 5 and got["ocr_threads"] == 5
    assert tall.slice_workers(8) == 2
    back = tall.override(workers=None, threads=None)
    # every number goes back; the count of built sessions is left out: a change of the thread number drops the sessions that
    # earlier tests of the same run built, so it is 0 here whatever it was before
    assert {k: v for k, v in back.items() if k != "sessions_built"} == {k: v for k, v in before.items() if k != "sessions_built"}
    assert back["sessions_built"] == 0
    assert before["override"] is None and tall.settings()["override"] is None
    one = tall.override(workers=3)
    assert one["override"] == {"workers": 3, "threads": None} and one["ort_threads"] == 6


def test_h2_a_picture_of_fewer_slices_still_takes_fewer_workers():
    tall.override(workers=64)
    assert tall.slice_workers(3) == 3 and tall.settings()["slice_workers"] == 8


def test_h2_the_variables_of_the_operator_come_back(monkeypatch):
    monkeypatch.setenv("STUDIO_ORT_THREADS", "7")
    monkeypatch.setenv("STUDIO_SLICE_WORKERS", "2")
    tall.override(workers=1, threads=1)
    assert tall.settings()["ort_threads"] == 1
    tall.override()
    got = tall.settings()
    assert got["ort_threads"] == 7 and got["slice_workers"] == 2 and got["override"] is None


def test_h3_the_next_sessions_have_the_threads_asked_for(monkeypatch, tmp_path):
    made, params = fake_runtime(monkeypatch), fake_ocr(monkeypatch)
    f = finder(tmp_path)
    f.load()
    parse.engine()
    assert tall.settings()["sessions_built"] == 2
    tall.override(threads=3)
    assert tall.settings()["sessions_built"] == 0                   # the ones with another number are dropped, not kept beside
    f.load()
    parse.engine()
    assert tall.settings()["sessions_built"] == 2
    assert made[-1].options.intra_op_num_threads == 3 and made[-1].options.inter_op_num_threads == 1
    assert params[-1]["EngineConfig.onnxruntime.intra_op_num_threads"] == 3
    assert f._session is made[-1]


def test_h3_the_same_number_keeps_the_sessions(monkeypatch, tmp_path):
    made = fake_runtime(monkeypatch)
    f = finder(tmp_path)
    tall.override(threads=2)
    f.load()
    tall.override(threads=2, workers=1)
    f.load()
    assert len(made) == 1 and tall.settings()["sessions_built"] == 1


def test_h3_going_back_drops_the_overridden_sessions(monkeypatch, tmp_path):
    made = fake_runtime(monkeypatch)
    f = finder(tmp_path)
    tall.override(threads=2)
    f.load()
    tall.override()
    assert tall.settings()["sessions_built"] == 0
    f.load()
    assert made[-1].options.intra_op_num_threads == tall.cpus()


def test_h4_a_reading_in_progress_ends_without_an_error(monkeypatch, tmp_path):
    inside, go = threading.Event(), threading.Event()

    def slow(*a):
        inside.set()
        assert go.wait(10)
        return [__import__("numpy").zeros((1, 5, 1), dtype="float32")]
    fake_runtime(monkeypatch, run=slow)
    f = finder(tmp_path)
    out = {}

    def reading():
        try:
            out["found"] = f.find(Image.new("RGB", (64, 64), "white"))
        except BaseException as error:                              # noqa: BLE001 the test names it
            out["error"] = error
    thread = threading.Thread(target=reading)
    thread.start()
    assert inside.wait(10)
    got = tall.override(threads=3, workers=1)                       # while the session runs
    assert got["sessions_built"] == 0
    go.set()
    thread.join(10)
    assert not thread.is_alive() and "error" not in out, out.get("error")


def test_h4_slices_in_progress_end_without_an_error():
    inside, go = threading.Event(), threading.Event()
    tall.override(workers=2)

    def reader(crop):
        inside.set()
        assert go.wait(10)
        return [{"t": "x", "c": 1.0, "box": [1, 2, 30, 40]}]
    out = {}

    def reading():
        try:
            out["found"] = tall.read_slices(reader, Image.new("RGB", (1440, 7200), "white"))
        except BaseException as error:                              # noqa: BLE001
            out["error"] = error
    thread = threading.Thread(target=reading)
    thread.start()
    assert inside.wait(10)
    tall.override(workers=1, threads=2)
    go.set()
    thread.join(20)
    assert not thread.is_alive() and "error" not in out, out.get("error")
    assert len(out["found"]) == len(tall.slices(1440, 7200))


def test_h5_the_same_words_and_parts_for_every_setting():
    picture = Image.new("RGB", (1440, 7200), "white")
    for y in range(0, 7200, 600):
        picture.paste((y % 250, 10, 10), (0, y, 1440, y + 300))

    def words(crop):
        return [{"t": str(crop.getpixel((5, 5))), "c": 0.9, "box": [3, 4, 50, 60]}, {"t": "b", "c": 0.8, "box": [3, 700, 50, 760]}]

    def parts(crop):
        return [{"kind": "button", "p": 0.9, "box": [3, 4, 50, 60]}, {"kind": "card", "p": 0.8, "box": [3, 1700, 90, 1800]}]
    seen = []
    for workers, threads in ((1, 1), (4, 1), (1, 4), (4, 4)):
        tall.override(workers=workers, threads=threads)
        seen.append((tall.words_sliced(words, picture), tall.frames_sliced(parts, picture)))
    assert all(s == seen[0] for s in seen) and seen[0][0] and seen[0][1]


def test_h6_no_override_is_the_numbers_of_today(monkeypatch):
    monkeypatch.setenv("OMP_NUM_THREADS", "2")
    got = tall.settings()
    assert got["override"] is None
    assert got["slice_workers"] == max(1, min(tall.cpus(), 8)) and parse.threads_per_session() == tall.cpus()
    assert tall.override() == got
    for name in NAMES:
        assert name not in os.environ                              # nothing is left in the process
