"""A disqualifying fault (a measured fault): a verdict that carries `disqualifying: true` with a measured figure and its limit caps the score:
79 at the limit, falling by a straight line to 60 at twice the limit. The mechanism only."""
import pytest
from PIL import Image

from engine import consolidate, data, decide, pipeline, score as scoring
from engine.tagged import Element, Ink, Screen

RULE = "DENS-2"
WEIGHTS = {r: v["weight"] for r, v in data.rules().items()}


def calm():
    """Rules judged broken with a loss that puts the screen at about 95 on the live scale (loss 19)."""
    return {"A": {"v": "broken", "p": 1.0}, "B": {"v": "kept", "p": 0.9}}


def screen_at(loss_rule_weight=1):
    verdicts = calm()
    w = dict(WEIGHTS, A=19)                  # weight 19 x p 1.0 x cost 1 = loss 19
    return verdicts, w


def flagged(figure, limit, **extra):
    verdicts, w = screen_at()
    verdicts[RULE] = {"v": "broken", "p": 0.0 + 1e-9, "disqualifying": True, "figure": figure, "limit": limit, **extra}   # no loss of its own: the ceiling is the only effect
    return verdicts, w


def test_a_verdict_with_no_flag_has_no_ceiling():
    verdicts, w = screen_at()
    assert scoring.ceiling(verdicts) is None
    assert scoring.score(verdicts, w) == scoring.score_without_ceiling(verdicts, w) == round(scoring.curve(19.0))


def test_a_flag_on_a_screen_at_95_gives_79_at_the_limit():
    verdicts, w = flagged(10.0, 10.0)
    assert scoring.score_without_ceiling(verdicts, w) >= 94
    assert scoring.ceiling(verdicts)[0] == 79.0 and scoring.score(verdicts, w) == 79


def test_at_twice_the_limit_the_ceiling_is_60_and_between_it_falls_by_a_straight_line():
    verdicts, w = flagged(20.0, 10.0)
    assert scoring.score(verdicts, w) == 60
    mid, _ = flagged(15.0, 10.0)
    assert scoring.ceiling(mid)[0] == pytest.approx(69.5)
    far, _ = flagged(35.0, 10.0)
    assert scoring.ceiling(far)[0] == 60.0                        # never under 60


def test_a_figure_under_its_limit_is_no_fault_and_no_ceiling():
    verdicts, w = flagged(9.0, 10.0)
    assert scoring.ceiling(verdicts) is None and scoring.score(verdicts, w) == scoring.score_without_ceiling(verdicts, w)


def test_a_flag_without_a_figure_or_a_limit_does_nothing():
    for bad in ({"figure": None, "limit": 10.0}, {"figure": 12.0, "limit": 0.0}, {"figure": "many", "limit": 10.0}):
        verdicts, w = flagged(1.0, 1.0)
        verdicts[RULE].update(bad)
        assert scoring.ceiling(verdicts) is None, bad


def test_a_kept_rule_with_a_flag_makes_no_ceiling():
    verdicts, w = flagged(12.0, 10.0)
    verdicts[RULE]["v"] = "kept"
    assert scoring.ceiling(verdicts) is None


def test_a_screen_already_under_the_ceiling_is_unchanged():
    verdicts = {"A": {"v": "broken", "p": 1.0}, RULE: {"v": "broken", "p": 1e-9, "disqualifying": True, "figure": 10.0, "limit": 10.0}}
    w = dict(WEIGHTS, A=60)                                       # loss 60: the score is about 50
    plain = scoring.score_without_ceiling(verdicts, w)
    assert plain < 79 and scoring.score(verdicts, w) == plain


def test_two_flags_give_the_lower_ceiling():
    verdicts, w = flagged(10.0, 10.0)
    verdicts["DENS-3"] = {"v": "partly", "p": 1e-9, "disqualifying": True, "figure": 15.0, "limit": 10.0}
    assert scoring.ceiling(verdicts)[0] == pytest.approx(69.5) and scoring.ceiling(verdicts)[1] == "DENS-3"
    assert scoring.score(verdicts, w) == round(69.5)


def test_fixing_the_flagged_rule_lifts_the_ceiling():
    verdicts, w = flagged(12.0, 10.0)
    assert scoring.gain(verdicts, w, [RULE]) > 10


def element(n):
    return Element(id="band.button-%d" % n, kind="button", name="Filter", level="atom", box=(10 + 30 * n, 10, 38 + 30 * n, 40), text="Filter",
                   ink=Ink(size=14, colour="#222222", ground="#ffffff", contrast=16))


def build_with(verdict_extra):
    s = Screen(width=1000, height=600, unit=1.0)
    s.sure, s.device, s.elements = {}, "desktop", [element(i) for i in range(4)]
    verdicts = {"COPY-1": {"v": "unsure", "p": 0.5, "yes": {}, "cut": {}, "real": {}, "facts": []},
                RULE: {"v": "broken", "p": 0.9, "yes": {}, "cut": {}, "real": {}, "facts": [], **verdict_extra}}
    decision = decide.Decision(verdicts=verdicts, places={})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    return improvements, decision


def test_the_ceiling_is_the_first_sure_change_with_a_plain_sentence():
    flag = {"disqualifying": True, "figure": 14.0, "limit": 10.0, "unit": "controls", "measure": "Controls in the top band", "at": ["band.button-0", "band.button-1"]}
    improvements, decision = build_with(flag)
    first = improvements[0]
    assert first["rank"] == 1 and first["id"] == 1 and first["level"] == "first" and first["from"] == "measured" and first["rules"] == [RULE]
    assert first["title"] == "Controls in the top band: 14 controls" and first["name"] == first["title"]   # the title names the fault, never its consequence
    assert "9 controls or fewer" in first["do"] and "9 controls or fewer" in first["done"] and "79" in first["why"] and "60" in first["why"] and "20 controls" in first["why"]
    assert int(scoring.ceiling_of(decision.verdicts[RULE])) == 71       # 79 - 19 * 0.4 = 71.4: the figure is 1.4 times the limit
    assert "14 controls" in first["now"] and "71" in first["now"]
    assert first["figure"] == {"now": 14.0, "want": 9.0, "unit": "controls"} and first["do"] and first["done"]   # the target is the figure that lifts the ceiling: under the limit
    assert [p["id"] for p in first["parts"]] == ["band.button-0", "band.button-1"] and len(first["evidence"]) == 2


def test_no_flag_gives_no_ceiling_change():
    improvements, _ = build_with({})
    assert not any(i["ask"].endswith(".ceiling") for i in improvements)


def test_the_record_of_a_reading_says_ceiling_and_score_without_ceiling():
    verdicts, w = flagged(15.0, 10.0, unit="controls")
    pic = Image.new("RGB", (100, 100), "white")
    layout = {"device": ["desktop"], "screen": [], "frame": [], "arrangement": []}
    result = pipeline.assemble(pic, [], [], [], verdicts, layout, {}, 0.0, 1.0, "x", "w", None)
    assert result["ceiling"] == {"value": 69.5, "rule": RULE} and result["score"] == 70 and result["score_without_ceiling"] >= 94
    assert result["verdicts"][RULE]["disqualifying"] is True and result["verdicts"][RULE]["figure"] == 15.0 and result["verdicts"][RULE]["limit"] == 10.0
    plain = pipeline.assemble(pic, [], [], [], calm(), layout, {}, 0.0, 1.0, "x", "w", None)
    assert plain["ceiling"] is None and plain["score_without_ceiling"] == plain["score"]


def test_the_ceiling_change_passes_the_contract_check_of_a_sure_change():
    from tests.engine.schema import fact_problems
    flag = {"disqualifying": True, "figure": 14.0, "limit": 10.0, "unit": "controls", "measure": "Controls in the top band", "at": ["band.button-0", "band.button-1"]}
    improvements, _ = build_with(flag)
    assert fact_problems(improvements[0]) == []


def test_a_rebuild_from_the_saved_reading_keeps_the_flag():
    from engine import rebuild
    verdicts, _ = flagged(15.0, 10.0, unit="controls", measure="Controls in the top band", at=["band.button-0"])
    pic = Image.new("RGB", (100, 100), "white")
    layout = {"device": ["desktop"], "screen": [], "frame": [], "arrangement": []}
    result = pipeline.assemble(pic, [], [], [], verdicts, layout, {}, 0.0, 1.0, "x", "w", None)
    again = rebuild.decision_from_result(result, None)
    assert {k: again.verdicts[RULE][k] for k in ("disqualifying", "figure", "limit", "unit", "measure", "at")} == {"disqualifying": True, "figure": 15.0, "limit": 10.0, "unit": "controls", "measure": "Controls in the top band", "at": ["band.button-0"]}
    assert scoring.ceiling(again.verdicts)[0] == pytest.approx(69.5)
