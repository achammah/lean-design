"""The two local steps of a reading (words, parts) on a tall picture are fast on a few processors (engine/tall.py, pixels/parse.py, framefinder.py).
S1 the slices are read at the same time, as many as the processors the reading may count on (cgroup limit, OMP_NUM_THREADS), no more than there are slices;
S2 the result of the slices read at the same time is the result of the slices read one after the other, in the same order;
S3 the cgroup files (v2 cpu.max, v1 cfs quota) cut the processor count;
S4 the text reader is told the threads and reads each line alone; S5 the frame finder session is told the threads.
No clock: a count of calls at the same time, and the values handed to the readers. A fake reader and a fake ONNX Runtime answer."""
import sys
import threading
import types

import pytest
from PIL import Image

from engine import tall
from engine.pixels import parse


@pytest.fixture(autouse=True)
def plain_env(monkeypatch):
    for name in ("STUDIO_SLICE_WORKERS", "STUDIO_ORT_THREADS"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(tall, "_cgroup_cpus", lambda *a: None, raising=False)


def page(height=7200):
    return Image.new("RGB", (1440, height), "white")


class Meeting:
    """A reader that lets no call finish before `size` calls are inside it at the same time (a barrier); counts the most at once."""

    def __init__(self, size):
        self.barrier = threading.Barrier(size, timeout=5)
        self.lock, self.inside, self.most = threading.Lock(), 0, 0

    def __call__(self, crop):
        with self.lock:
            self.inside += 1
            self.most = max(self.most, self.inside)
        try:
            try:
                self.barrier.wait()
            except threading.BrokenBarrierError:
                pass
            return [{"t": "x", "c": 1.0, "box": [1, 2, 30, 40]}]
        finally:
            with self.lock:
                self.inside -= 1


def test_s1_slices_are_read_at_the_same_time(monkeypatch):
    monkeypatch.setenv("OMP_NUM_THREADS", "2")
    picture = page()
    assert len(tall.slices(*picture.size)) >= 4
    meeting = Meeting(2)
    tall.read_slices(meeting, picture)
    assert meeting.most == 2                                    # two processors: two slices at once, never one after the other, never more


def test_s1_never_more_than_the_slices_or_the_processors(monkeypatch):
    monkeypatch.setenv("OMP_NUM_THREADS", "64")
    monkeypatch.setattr(tall.os, "sched_getaffinity", lambda pid: set(range(3)), raising=False)
    meeting = Meeting(3)
    tall.read_slices(meeting, page())
    assert meeting.most == 3                                    # 64 asked, 3 processors there
    one = Meeting(1)
    out = tall.read_slices(one, page(1000))                     # a picture of one band: one call
    assert len(out) == 1 and one.most == 1


def test_s1_one_processor_reads_one_after_the_other(monkeypatch):
    monkeypatch.setenv("OMP_NUM_THREADS", "1")
    meeting = Meeting(1)
    tall.read_slices(meeting, page())
    assert meeting.most == 1


def test_s2_same_result_in_the_same_order(monkeypatch):
    picture = page()
    for y in range(0, 7200, 600):
        picture.paste((y % 250, 10, 10), (0, y, 1440, y + 300))

    def read(crop):                                             # a box that depends on the crop only
        return [{"t": str(crop.getpixel((5, 5))), "c": 0.9, "box": [3, 4, 50, 60]}, {"t": "b", "c": 0.8, "box": [3, 700, 50, 760]}]
    monkeypatch.setenv("STUDIO_SLICE_WORKERS", "1")
    alone = tall.read_slices(read, picture)
    monkeypatch.setenv("STUDIO_SLICE_WORKERS", "4")
    together = tall.read_slices(read, picture)
    assert alone == together and [s[0] for s in together] == sorted(s[0] for s in together)
    assert tall.words_sliced(read, picture) == tall.words_sliced(read, picture)


def test_s3_cgroup_limits(tmp_path, monkeypatch):
    monkeypatch.undo()                                          # the real _cgroup_cpus
    (tmp_path / "cpu.max").write_text("150000 100000\n")
    assert tall._cgroup_cpus(str(tmp_path)) == 2                # one and a half processors: two threads
    (tmp_path / "cpu.max").write_text("max 100000\n")
    assert tall._cgroup_cpus(str(tmp_path)) is None
    (tmp_path / "cpu.max").unlink()
    (tmp_path / "cpu").mkdir()
    (tmp_path / "cpu" / "cpu.cfs_quota_us").write_text("400000\n")
    (tmp_path / "cpu" / "cpu.cfs_period_us").write_text("100000\n")
    assert tall._cgroup_cpus(str(tmp_path)) == 4
    (tmp_path / "cpu" / "cpu.cfs_quota_us").write_text("-1\n")
    assert tall._cgroup_cpus(str(tmp_path)) is None
    assert tall._cgroup_cpus(str(tmp_path / "nowhere")) is None


def test_s3_the_smallest_count_wins(monkeypatch):
    monkeypatch.setattr(tall, "_cgroup_cpus", lambda *a: 3)
    monkeypatch.setenv("OMP_NUM_THREADS", "8")
    assert tall.cpus() == 3
    monkeypatch.setenv("OMP_NUM_THREADS", "2")
    assert tall.cpus() == 2
    monkeypatch.setenv("OMP_NUM_THREADS", "not a number")
    assert tall.cpus() >= 1


def test_s4_text_reader_threads_and_batch(monkeypatch):
    monkeypatch.setenv("OMP_NUM_THREADS", "2")
    got = {}
    monkeypatch.setitem(sys.modules, "rapidocr", types.SimpleNamespace(RapidOCR=lambda params=None: got.update(params=params) or object()))
    monkeypatch.setattr(parse, "_eng", [None])
    parse.engine()                                              # the parameters the real reader is built with
    params = got["params"]
    assert params.get("EngineConfig.onnxruntime.intra_op_num_threads") == 2
    assert params.get("EngineConfig.onnxruntime.inter_op_num_threads") == 1
    assert params.get("Rec.rec_batch_num") == 1                 # each line alone: no padding to the widest line of a batch
    assert "Det.limit_side_len" not in params                   # the detector gets the slice as it is (a smaller one would lose words)
    assert params.get("Global.use_cls", True) is True


def test_s5_frame_finder_session_threads(monkeypatch, tmp_path):
    monkeypatch.setenv("OMP_NUM_THREADS", "2")
    seen = {}

    class Options:
        pass

    def session(path, sess_options=None, providers=None):
        seen["options"] = sess_options
        return types.SimpleNamespace(get_inputs=lambda: [types.SimpleNamespace(shape=[1, 3, 1024, 1024], name="x")])
    fake = types.SimpleNamespace(SessionOptions=Options, InferenceSession=session)
    monkeypatch.setitem(sys.modules, "onnxruntime", fake)
    (tmp_path / "m.onnx").write_bytes(b"x")
    (tmp_path / "m.json").write_text('{"imgsz": 1024, "names": {"0": "a"}}')
    from engine import framefinder
    finder = framefinder.FrameFinder(tmp_path / "m.onnx", tmp_path / "m.json")
    finder.load()
    options = seen["options"]
    assert getattr(options, "intra_op_num_threads", None) == 2 and getattr(options, "inter_op_num_threads", None) == 1
