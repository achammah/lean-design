"""Every `do` names its part or its figure by a slot or a number, unless its question is marked "sure": False; no title says "the screen"."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from engine.rules import all_rules  # noqa: E402

ASKS = [(rid, q) for rid, e in all_rules().items() for q in e.get("ask", [])]


def test_every_do_holds_a_slot_or_a_figure_or_the_question_is_not_sure():
    bad = [(rid, q["key"]) for rid, q in ASKS if q.get("sure", True) and not re.search(r"\{(at|n|now|want|main)\}|\d", q["do"])]
    assert not bad, bad


def test_no_title_says_the_screen_or_the_limit():
    bad = [(rid, q["name"]) for rid, q in ASKS if re.search(r"\b(the screen|this screen|the limit)\b", q["name"], re.I)]
    assert not bad, bad


def test_sure_is_only_false_when_set():
    assert all(q.get("sure", True) in (True, False) for _, q in ASKS)
