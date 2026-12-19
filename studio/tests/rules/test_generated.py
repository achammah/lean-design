import re
import sys
import types
from pathlib import Path

import pytest

STUDIO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDIO))
from engine.atlas.atomic import ATOMS  # noqa: E402
from engine.tagged import Element, Ink, Screen  # noqa: E402

RULES_DIR = STUDIO.parent / "rules"


def ink(size=14, weight=400, colour="#222222", **kw):
    return Ink(size=size, weight=weight, colour=colour, contrast=kw.pop("contrast", 8.0), **kw)


def el(id, kind, box=(0, 0, 10, 10), text="", ink_=None, **kw):
    kw.setdefault("parent", id.rsplit(".", 1)[0] if "." in id else "")
    kw.setdefault("level", "atom" if kind in ATOMS else "organism")
    return Element(id=id, kind=kind, name=kw.pop("name", kind.title()), box=tuple(box), text=text, ink=ink_, **kw)


def scr(*els, w=1440, h=900, **kw):
    return Screen(width=w, height=h, elements=list(els), **kw)


"""Questions and calculations of assistant and generated content: every rule has an entry, and each fact returns the right figures on a hand-made screen with the fault and on one without it."""
from engine.rules import generated as MOD  # noqa: E402

SUBJECTS = ["assistant-and-generated-content"]
NO_FACT_CASE = set()

M = el("message-1", "message", (0, 0, 600, 200))
summ_bad = scr(M, el("message-1.body-1", "body", text="The contract starts on 01.03.2026 and ends on 28.02.2028. Notice: 90 days."))
summ_good = scr(M, el("message-1.body-1", "body", text="The contract starts on 01.03.2026 and ends on 28.02.2028. Notice: 90 days."),
                *[el("message-1.badge-%d" % i, "badge", text=str(i)) for i in range(1, 5)], el("message-1.caption-1", "caption", text="Written by an assistant. Check the sources."))
act_line = scr(el("list-1", "list", (0, 0, 400, 300)), *[el("list-1.item-%d" % i, "list-item", (0, 40 * i, 400, 40 * i + 36), like="log.row") for i in range(4)],
               el("list-1.item-3.body-1", "body", text="Waiting for approval"), el("list-1.item-3.button-1", "button", text="Details"))
card = scr(el("card-1", "card", (0, 0, 400, 200)), el("card-1.body-1", "body", text="Send the reminder to North Shop at nine?"), el("card-1.body-2", "body", text="Invoice 1042, 320 EUR"),
           el("card-1.button-1", "button", text="Not now"), el("card-1.button-2", "button-primary", text="Send at nine"))
ok_card = scr(el("card-1", "card", (0, 0, 400, 200)), el("card-1.body-1", "body", text="Waiting for approval"), el("card-1.button-1", "button-primary", text="OK"))

CASES = [
    ("GEN-1", "claims without marks", summ_bad, summ_good, lambda fs: bad_holds(fs, "source marks")),
    ("GEN-1", "no model note", summ_bad, summ_good, lambda fs: bad_holds(fs, "a model wrote")),
    ("GEN-3", "only one answer", ok_card, card, lambda fs: bad_holds(fs, "buttons in the card")),
    ("GEN-3", "vague button", ok_card, card, lambda fs: bad_holds(fs, "name no act")),
    ("GEN-3", "act drawn as a log line", act_line, card, lambda fs: bad_holds(fs, "waiting act")),
]
def rule_ids():
    out = []
    for subject in SUBJECTS:
        out += re.findall(r"^### ([A-Z0-9]+-\d+)\b", (RULES_DIR / (subject + ".md")).read_text(encoding="utf-8"), re.M)
    return out


def test_entries_are_exactly_the_rules_of_the_subjects():
    ids = rule_ids()
    assert len(ids) == len(set(ids)) and ids
    assert sorted(MOD.RULES) == sorted(ids)


@pytest.mark.parametrize("rule", sorted(MOD.RULES))
def test_entry_shape(rule):
    e = MOD.RULES[rule]
    base = {"seen", "about", "ask", "facts", "fix", "kept"}
    assert base | ({"say"} if e["seen"] == "still" else set()) <= set(e) <= base | {"say"}
    assert len(e.get("say", "x")) <= 110
    assert len(e["fix"]) <= 70 and len(e["kept"]) <= 60 and e["fix"] and e["kept"]
    text = [e["fix"], e["kept"]] + [x for q in e["ask"] for x in (q["q"], q["yes"], q["no"])]
    for t in text:
        assert not re.search(r"\b[A-Z]{2,6}-\d+\b", t), t
        assert "\u2014" not in t and "\u2013" not in t, t
    if e["seen"] == "still":
        assert e["ask"] and callable(e["facts"])
        assert 0 < len(e["say"]) <= 110
        for q in e["ask"]:
            lim_ = {"name": 42, "now": 110, "now0": 110, "do": 120, "done": 60, "why": 90}
            for f, n in lim_.items():
                assert 0 < len(q[f]) <= n, (q["key"], f)
            assert "{" not in q["name"] and "{" not in q["now0"]
        assert len({q["key"] for q in e["ask"]}) == len(e["ask"])
        for q in e["ask"]:
            assert q["q"].endswith("?") and max(len(q["q"]), len(q["yes"]), len(q["no"])) <= 220
            assert q["yes"] != q["no"]
    else:
        assert 3 <= len(e["seen"].split()) <= 8 and "?" not in e["seen"]
        assert e["ask"] == [] and e["facts"] is None


@pytest.mark.parametrize("rule", sorted(r for r, e in MOD.RULES.items() if e["seen"] == "still"))
def test_empty_screen_gives_nothing_and_never_raises(rule):
    assert MOD.RULES[rule]["facts"](scr()) == []


def run(rule, screen):
    out = MOD.RULES[rule]["facts"](screen)
    names = {e.id for e in screen.elements}
    for f in out:
        assert len(f.says) <= 90 and len(f.at) <= 12 and f.holds in (True, False, None)
        assert set(f.at) <= names, f.at
        assert f.limit == "" or f.limit.strip()
    return out


@pytest.mark.parametrize("case", CASES, ids=[c[0] + ":" + c[1] for c in CASES])
def test_fact_on_fault_and_on_clean_screen(case):
    rule, name, bad, good, flag = case
    fb, fg = run(rule, bad), run(rule, good)
    assert fb, "no fact on the faulty screen"
    assert flag(fb), [(f.says, f.holds, f.now) for f in fb]
    assert not flag(fg), [(f.says, f.holds, f.now) for f in fg]


def test_every_rule_with_questions_has_a_fact_case():
    need = {r for r, e in MOD.RULES.items() if e["seen"] == "still" and e["facts"] is not None}
    assert need <= {c[0] for c in CASES} | NO_FACT_CASE


def test_limits_module_is_read_inside_the_function_not_at_import():
    src = Path(MOD.__file__).read_text(encoding="utf-8")
    assert not re.search(r"^(from \.\.limits|import .*limits)", src, re.M)


def test_every_value_the_file_asks_for_is_cited_by_its_rule():
    from engine.limits import limits
    src = Path(MOD.__file__).read_text(encoding="utf-8")
    asked = re.findall(r'lim\("([A-Z0-9]+-\d+)", "(\w+)"\)', src)
    missing = [(r, n) for r, n in asked if n not in limits(r)]
    assert not missing, missing


def bad_holds(facts, text):
    return any(text in f.says and f.holds is False for f in facts)


def says(facts, text):
    return [f for f in facts if text in f.says]


def test_every_fact_names_a_question_of_its_rule():
    for rule, name, bad, good, flag in CASES:
        keys = {q["key"] for q in MOD.RULES[rule]["ask"]}
        for f in run(rule, bad) + run(rule, good):
            assert getattr(f, "ask", "") in keys | {""}, (rule, f.says, getattr(f, "ask", ""))
