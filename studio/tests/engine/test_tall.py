"""A tall picture (a whole web page) is read at full detail, slice by slice (engine/tall.py).
T1 the parts of a screen stacked 4 times are the parts of the single screen in each quarter; T2 a picture that is not tall is read as before;
T3 no two kept boxes of one kind overlap by 0.5 (IoU) or more; T4 the text pieces grow with the height; T5 the time stays near the height.
A fake model answers (no model call); the frame finder and the text reader are the real ones."""
import time
from pathlib import Path

import pytest
from PIL import Image

from engine import decide, perceive, pipeline

SCREEN = Path(__file__).resolve().parents[3] / "brand" / "compare" / "k7-v1.png"      # 1440 x 900, a screen of the repository
OTHER = Path(__file__).resolve().parents[3] / "brand" / "compare" / "lead-v6-light.png"  # 1440 x 1379: not tall

NO_PICTURES = pytest.mark.skipif(not (SCREEN.exists() and OTHER.exists()), reason="needs the pictures of the tall screens, which are not in the repository")


class FakeDecider:
    model, tokens, calls, errors, dollars = "fake", 0, 0, [], 0.0

    def ask(self, image, questions):
        out = {}
        for key, q in questions.items():
            options = [k for k in (q.get("criteria") or {}) if k != "none"] or ["none"]
            if q.get("type") == "score":
                out[key] = {"score": 1.5}
            else:
                out[key] = {"choice": options[0], "probabilities": {k: (1.0 if k == options[0] else 0.0) for k in (q.get("criteria") or {options[0]: 1})}, "p": 1.0, "confidence": 1.0}
        return out


@pytest.fixture(autouse=True)
def fake_requests(monkeypatch):
    monkeypatch.setattr(decide, "request", lambda decider, inputs, questions: decider.ask(None, questions))


def stacked(times=4):
    one = Image.open(SCREEN).convert("RGB")
    page = Image.new("RGB", (one.size[0], one.size[1] * times))
    for i in range(times):
        page.paste(one, (0, i * one.size[1]))
    return page


def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x1 - x0) * max(0, y1 - y0)
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


@pytest.fixture(scope="module")
def readings():
    with pytest.MonkeyPatch.context() as patch:                            # no model call, also in this module fixture
        patch.setattr(decide, "request", lambda decider, inputs, questions: decider.ask(None, questions))
        perceive.perceive(Image.open(SCREEN), decider=FakeDecider())      # the models load here, outside the timing
        one, four = [], []
        for _ in range(2):                                                # the best of two runs each: the machine load changes between runs
            start = time.time()
            single = perceive.perceive(Image.open(SCREEN), decider=FakeDecider())
            one.append(time.time() - start)
            start = time.time()
            tall = perceive.perceive(stacked(), decider=FakeDecider())
            four.append(time.time() - start)
        return single, tall, min(one), min(four)


@NO_PICTURES
def test_t1_each_quarter_has_the_parts_of_the_single_screen():
    """The parts of the frame finder (pipeline.frames) with a confidence of 0.3 or more: below it the finder itself changes its
    mind when the picture is read at another scale."""
    one, page = Image.open(SCREEN).convert("RGB"), stacked()
    width, height = one.size
    single = [f for f in pipeline.frames(one) if f["p"] >= 0.3]
    found = pipeline.frames(page)
    assert len(single) >= 10
    for quarter in range(4):
        def at(box):
            return [box[0] * width, box[1] * height + quarter * height, box[2] * width, box[3] * height + quarter * height]
        matched = sum(1 for f in single
                      if any(g["kind"] == f["kind"] and iou([g["box"][0] * width, g["box"][1] * 4 * height, g["box"][2] * width, g["box"][3] * 4 * height], at(f["box"])) >= 0.5 for g in found))
        assert matched >= 0.8 * len(single), (quarter, matched, len(single))


@NO_PICTURES
def test_t2_a_picture_that_is_not_tall_is_read_as_before():
    image = Image.open(OTHER)
    seen = perceive.perceive(image, decider=FakeDecider())
    reference = perceive.shrink(image.convert("RGB"), perceive.PICTURE_SIDE)
    assert seen.picture.size == reference.size == (1440, 1379)
    assert seen.extra.get("picture_cut") is None
    from engine.framefinder import find_both
    from engine.words import read_words
    assert [round(w["box"][1], 1) for w in seen.words] == [round(w["box"][1], 1) for w in read_words(reference)]
    assert len(find_both(reference)) >= len(seen.parts)


@NO_PICTURES
def test_t3_no_two_boxes_of_one_kind_overlap_by_half(readings):
    page = stacked()
    for found in (pipeline.frames(page),):
        for i, a in enumerate(found):
            for b in found[i + 1:]:
                assert a["kind"] != b["kind"] or iou(a["box"], b["box"]) < 0.5, (a, b)


@NO_PICTURES
def test_t4_the_text_pieces_grow_with_the_height(readings):
    single, tall, _, _ = readings
    assert len(tall.words) >= 3.2 * len(single.words), (len(tall.words), len(single.words))


@NO_PICTURES
def test_t5_the_time_stays_within_six_times(readings):
    _, _, one, four = readings
    assert four <= 6 * one, (four, one)


def test_the_inputs_of_a_tall_picture_are_sent_at_2800_and_the_others_as_they_are(monkeypatch):
    import base64
    import io

    class Screen:
        elements, unit = [], 1
    monkeypatch.setattr(decide, "tagged_text", lambda screen: "")
    for size, sent in (((1440, 7200), (560, 2800)), ((1440, 3600), (1120, 2800)), ((1440, 2000), (1440, 2000)), ((1440, 900), (1440, 900))):
        image = Image.new("RGB", size, (200, 200, 200))
        inputs = decide.build_inputs(image, Screen, image, with_cutouts=False, with_tagged=False)
        got = [Image.open(io.BytesIO(base64.b64decode(i["data"]))).size for i in inputs if i["type"] == "image"]
        assert got == [sent, sent], (size, got)


def test_a_picture_cut_at_7200_says_so_in_the_record(monkeypatch):
    page = Image.new("RGB", (600, 8000), (240, 240, 240))
    monkeypatch.setattr(decide, "request", lambda decider, inputs, questions: decider.ask(None, questions))
    seen = perceive.perceive(page, decider=FakeDecider(), finder=lambda im: [])
    assert seen.picture.size == (600, 7200) and seen.extra["picture_cut"] == {"from": 8000, "to": 7200}
    layout = {"device": ["desktop"], "screen": [], "frame": [], "arrangement": []}
    record = pipeline.assemble(seen.picture, [], [], [], {}, layout, {}, 0.0, 1.0, "lean", None, None)
    assert record["picture_cut"] == {"from": 8000, "to": 7200}
    short = pipeline.assemble(Image.new("RGB", (600, 900)), [], [], [], {}, layout, {}, 0.0, 1.0, "lean", None, None)
    assert "picture_cut" not in short


def test_a_tall_page_has_no_picture_of_a_screen_taller_than_a_screen():
    from engine import rows, tall
    boxes = [{"box": [90.0, 690.0, 1350.0, 4800.0], "reason": "a"}, {"box": [400.0, 100.0, 1000.0, 1300.0], "reason": "b"}]
    seen = []
    def screens(picture, lines, parts=()):
        seen.append(picture.size)
        return boxes
    run = tall.limited(screens)
    assert [x["reason"] for x in run(Image.new("RGB", (1440, 7200)), [])] == ["b"]
    assert [x["reason"] for x in run(Image.new("RGB", (1440, 2000)), [])] == ["a", "b"]       # not tall: as it is
    assert hasattr(rows.screens, "wrapped")                                                  # installed by perceive
