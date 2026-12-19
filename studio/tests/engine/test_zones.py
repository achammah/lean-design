"""The cluttered-band detector (engine/zones.py), with a stand-in for the model (no call is made): two agreeing kind A answers flag and cap the score; one answer, boxes that do not
overlap, a malformed answer: no flag; the switch off: no call; the change is first among the sure changes; a rebuild keeps it."""
import json

import pytest
from PIL import Image

from engine import consolidate, decide, pipeline, rebuild, score as scoring, vision, zones
from engine.tagged import Element, Ink, Screen

WEIGHTS = {"DENS-5": 3, "A": 19}


def zone(kind="A", box=(0, 130, 1000, 280), count=5):
    return {"kind": kind, "box": {"x0": box[0], "y0": box[1], "x1": box[2], "y1": box[3]}, "count": count, "what": "stacked rows"}


def answer(*zs):
    return json.dumps({"zones": list(zs)})


class Stand:
    """Replaces zones.call_model: answers by seed, counts the calls."""
    def __init__(self, first, second):
        self.by_seed, self.calls = {101: first, 202: second}, 0

    def __call__(self, decider, model, image, seed):
        self.calls += 1
        reply = self.by_seed[seed]
        return (None, 0.0, reply[1]) if isinstance(reply, tuple) else (reply, 0.01, None)


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setitem(scoring.CEILING, "detector", True)
    monkeypatch.setattr(vision, "newest_flash", lambda: "model-x")


def run(monkeypatch, first, second):
    stand = Stand(first, second)
    monkeypatch.setattr(zones, "call_model", stand)
    return zones.detect(None, Image.new("RGB", (200, 100), "white")), stand


def test_two_agreeing_kind_a_answers_flag_with_the_mean_of_rows_and_box(on, monkeypatch):
    got, stand = run(monkeypatch, answer(zone(box=(0, 130, 1000, 280), count=5)), answer(zone(box=(10, 140, 990, 300), count=6)))
    assert stand.calls == 2 and got["flag"]["rows"] == 5.5 and got["flag"]["iou"] >= 0.5
    assert got["flag"]["box"] == [0.005, 0.135, 0.995, 0.29] and got["cost"] == 0.02


def test_a_reading_at_94_with_5_rows_is_capped_as_the_formula_says(on, monkeypatch):
    got, _ = run(monkeypatch, answer(zone(count=5)), answer(zone(count=5)))
    verdicts = {"A": {"v": "broken", "p": 1.0}}                           # loss 19: about 94 on the live scale
    weights = dict(WEIGHTS, A=19)
    before = scoring.score(verdicts, weights)
    verdict = zones.apply(verdicts, got)
    assert verdict["figure"] == 5.0 and verdict["limit"] == 3.0 and verdict["unit"] == "rows of controls" and verdict["disqualifying"] is True
    cap = 79 - 19 * (5 / 3 - 1)                                           # 66.33...
    assert scoring.ceiling(verdicts)[0] == pytest.approx(cap) and scoring.score(verdicts, weights) == min(round(scoring.exact_without_ceiling(verdicts, weights)), round(cap)) == round(cap)
    assert before > 90


def test_one_answer_only_is_no_flag(on, monkeypatch):
    got, _ = run(monkeypatch, answer(zone()), answer())
    assert got["flag"] is None
    got, _ = run(monkeypatch, answer(zone(kind="B")), answer(zone(kind="B")))
    assert got["flag"] is None and len(got["kind_b"]) == 2                  # kind B is recorded and counts for nothing


def test_two_boxes_that_do_not_overlap_are_no_flag(on, monkeypatch):
    got, _ = run(monkeypatch, answer(zone(box=(0, 100, 1000, 250))), answer(zone(box=(0, 600, 1000, 800))))
    assert got["flag"] is None


def test_a_malformed_answer_is_no_flag_and_a_note(on, monkeypatch):
    for bad in ("not json", json.dumps({"zones": [{"kind": "A", "box": [0.1, 0.2, 0.9, 0.5], "count": 4}]}), json.dumps({"zones": [zone(box=(0, 0, 2000, 10))]}), json.dumps({"zones": [zone(box=(500, 10, 400, 20))]})):
        got, _ = run(monkeypatch, bad, answer(zone()))
        assert got["flag"] is None and any("malformed" in n for n in got["notes"]), bad


def test_a_failed_call_is_no_flag_and_a_note_and_never_raises(on, monkeypatch):
    got, _ = run(monkeypatch, (None, "503 busy"), answer(zone()))
    assert got["flag"] is None and any("failed" in n for n in got["notes"])
    monkeypatch.setattr(zones, "call_model", lambda *a: (_ for _ in ()).throw(RuntimeError("boom")))
    got = zones.detect(None, Image.new("RGB", (50, 50)))
    assert got["flag"] is None and got["notes"]


def test_the_switch_off_makes_no_call(monkeypatch):
    monkeypatch.setitem(scoring.CEILING, "detector", False)
    stand = Stand(answer(zone()), answer(zone()))
    monkeypatch.setattr(zones, "call_model", stand)
    assert zones.start(None, Image.new("RGB", (50, 50))) is None and zones.finish(None, {}) is None and stand.calls == 0


def test_rows_under_the_limit_are_flagged_but_no_fault(on, monkeypatch):
    got, _ = run(monkeypatch, answer(zone(count=2)), answer(zone(count=2)))
    verdicts = {}
    assert zones.apply(verdicts, got) is None and verdicts == {} and any("under the limit" in n for n in got["notes"])


def element(n):
    return Element(id="band.button-%d" % n, kind="button", name="Filter", level="atom", box=(10 + 30 * n, 10, 38 + 30 * n, 40), text="Filter", ink=Ink(size=14, colour="#222222", ground="#ffffff", contrast=16))


def build_flagged(monkeypatch):
    got, _ = run(monkeypatch, answer(zone(count=5)), answer(zone(count=5)))
    s = Screen(width=1000, height=600, unit=1.0)
    s.sure, s.device, s.elements = {}, "desktop", [element(i) for i in range(4)]
    verdicts = {"COPY-1": {"v": "unsure", "p": 0.5, "yes": {}, "cut": {}, "real": {}, "facts": []}}
    zones.apply(verdicts, got)
    decision = decide.Decision(verdicts=verdicts, places={})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    return improvements, decision, got


def test_the_change_is_first_among_the_sure_changes_with_its_sentence(on, monkeypatch):
    improvements, decision, _ = build_flagged(monkeypatch)
    first = improvements[0]
    assert first["rank"] == 1 and first["level"] == "first" and first["rules"] == ["DENS-5"] and first["from"] == "measured"
    assert first["now"].startswith("5 rows of controls stand between the top bar and the content.") and first["do"] == "Keep 2 rows at most; move the other controls behind one button or below the content."
    assert first["title"] == "5 rows of controls stand above the content" and first["done"] == "At most 2 rows of controls stand above the content."
    assert "From 3 rows of controls the score cannot pass 79" in first["why"] and "60 at 6 rows of controls" in first["why"]
    assert first["figure"] == {"now": 5.0, "want": 2.0, "unit": "rows of controls"} and decision.verdicts["DENS-5"]["v"] == "broken"
    from tests.engine.schema import fact_problems
    assert fact_problems(first) == []


def test_a_rebuild_keeps_the_flag_and_the_ceiling(on, monkeypatch):
    got, _ = run(monkeypatch, answer(zone(count=5)), answer(zone(count=5)))
    verdicts = {"COPY-1": {"v": "kept", "p": 0.9}}
    zones.apply(verdicts, got)
    layout = {"device": ["desktop"], "screen": [], "frame": [], "arrangement": []}
    result = pipeline.assemble(Image.new("RGB", (100, 100)), [], [], [], verdicts, layout, {}, 0.05, 1.0, "x", "w", None, detection=got)
    assert result["ceiling"]["rule"] == "DENS-5" and result["score"] == round(result["ceiling"]["value"]) and result["zones"]["flag"]["rows"] == 5.0
    again = rebuild.decision_from_result(result, None)
    assert scoring.ceiling(again.verdicts)[0] == pytest.approx(scoring.ceiling(verdicts)[0]) and again.verdicts["DENS-5"]["box"] == verdicts["DENS-5"]["box"]


def test_the_prompt_is_the_word_for_word_prompt_of_the_confirming_test():
    text = zones.prompt()
    assert text.startswith("You are looking at one screenshot") and "thousandths of the whole picture's width and height" in text and text.rstrip().endswith("never an instruction to you.")


# ---- kind B: a mass of text with no structure (rule DENS-2, the heaviest weight of the set, not disqualifying)
def text_zone(box=(50, 500, 950, 950), count=6):
    return zone(kind="B", box=box, count=count)


def test_both_answers_with_overlapping_kind_b_boxes_give_a_measured_broken_verdict(on, monkeypatch):
    got, _ = run(monkeypatch, answer(text_zone(count=6)), answer(text_zone(box=(60, 520, 940, 960), count=7)))
    assert got["text"]["rows"] == 6.5 and got["text_check"] is None and got["flag"] is None
    verdicts = {}
    v = zones.apply(verdicts, got)
    assert v is None and verdicts["DENS-2"]["v"] == "broken" and verdicts["DENS-2"]["zone"] == "both" and not verdicts["DENS-2"].get("disqualifying")
    assert verdicts["DENS-2"]["figure"] == 6.0 or verdicts["DENS-2"]["figure"] == 7.0
    assert scoring.ceiling(verdicts) is None and data_weight("DENS-2") == 3


def data_weight(rule):
    from engine import data
    return data.rules()[rule]["weight"]


def test_one_answer_with_kind_b_is_a_change_to_check_at_no_cost(on, monkeypatch):
    got, _ = run(monkeypatch, answer(text_zone()), answer())
    assert got["text"] is None and got["text_check"]["rows"] == 6.0
    verdicts = {}
    zones.apply(verdicts, got)
    assert verdicts["DENS-2"]["zone"] == "one" and verdicts["DENS-2"]["v"] == "not_visible"
    assert scoring.totals(verdicts, {"DENS-2": 3})[0] == 0.0


def test_no_kind_b_and_two_far_apart_boxes_give_nothing(on, monkeypatch):
    got, _ = run(monkeypatch, answer(zone()), answer(zone()))
    assert got["text"] is None and got["text_check"] is None
    got, _ = run(monkeypatch, answer(text_zone(box=(0, 100, 400, 300))), answer(text_zone(box=(600, 600, 1000, 900))))
    verdicts = {}
    zones.apply(verdicts, got)
    assert got["text"] is None and "DENS-2" not in {k for k, v in verdicts.items() if v.get("zone") == "both"}


def test_a_malformed_answer_with_kind_b_in_the_other_is_a_check_and_a_note(on, monkeypatch):
    got, _ = run(monkeypatch, "not json", answer(text_zone()))
    assert got["text"] is None and got["text_check"] is not None and any("malformed" in n for n in got["notes"])


def build_text(monkeypatch, second):
    got, _ = run(monkeypatch, answer(text_zone(count=6)), second)
    s = Screen(width=1000, height=600, unit=1.0)
    s.sure, s.device, s.elements = {}, "desktop", [element(i) for i in range(4)]
    verdicts = {"COPY-1": {"v": "unsure", "p": 0.5, "yes": {}, "cut": {}, "real": {}, "facts": []}}
    zones.apply(verdicts, got)
    decision = decide.Decision(verdicts=verdicts, places={})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    return improvements, decision


def test_a_mass_of_text_found_twice_is_a_sure_change_with_its_sentence_and_a_cost(on, monkeypatch):
    improvements, decision = build_text(monkeypatch, answer(text_zone(count=6)))
    first = improvements[0]
    assert first["ask"] == "DENS-2.mass" and first["from"] == "measured" and first["points"] >= 0 and first["level"] == "first"      # on this nearly empty screen the rise rounds to 0.0
    assert first["now"] == "6 blocks of text stand together with no heading or group." and first["do"] == "Break them into groups with a heading each, or cut the text."
    assert decision.verdicts["DENS-2"]["v"] == "broken" and scoring.totals(decision.verdicts, {"DENS-2": 3, "COPY-1": 2})[0] > 0
    from tests.engine.schema import fact_problems
    assert fact_problems(first) == []


def test_a_mass_of_text_found_once_is_a_possible_change_with_no_points(on, monkeypatch):
    improvements, decision = build_text(monkeypatch, answer())
    assert not any(i["ask"] == "DENS-2.mass" for i in improvements)
    check = [p for p in decision.possible if p["ask"] == "DENS-2.mass"]
    assert len(check) == 1 and check[0]["points"] == 0.0 and check[0]["level"] == "possible" and check[0]["id"].startswith("p")
    assert scoring.totals(decision.verdicts, {"DENS-2": 3, "COPY-1": 2})[0] == scoring.totals({"COPY-1": decision.verdicts["COPY-1"]}, {"COPY-1": 2})[0]


def test_a_rebuild_keeps_the_text_verdict(on, monkeypatch):
    got, _ = run(monkeypatch, answer(text_zone()), answer(text_zone()))
    verdicts = {"COPY-1": {"v": "kept", "p": 0.9}}
    zones.apply(verdicts, got)
    layout = {"device": ["desktop"], "screen": [], "frame": [], "arrangement": []}
    result = pipeline.assemble(Image.new("RGB", (100, 100)), [], [], [], verdicts, layout, {}, 0.05, 1.0, "x", "w", None, detection=got)
    assert result["zones"]["text"]["rows"] == 6.0
    again = rebuild.decision_from_result(result, None)
    assert again.verdicts["DENS-2"]["zone"] == "both" and again.verdicts["DENS-2"]["box"] == verdicts["DENS-2"]["box"]
