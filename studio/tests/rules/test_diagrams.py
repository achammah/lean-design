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


"""Questions and calculations of diagrams: every rule has an entry, and each fact returns the right figures on a hand-made screen with the fault and on one without it."""
from engine.rules import diagrams as MOD  # noqa: E402

SUBJECTS = ["diagrams"]
NO_FACT_CASE = set()


def box(i, x, y, text="", fill="", **kw):
    return el("diagram-1.card-%d" % i, "card", (x, y, x + 80, y + 40), text, fill=fill, **kw)


def hline(i, x0, x1, y, **kw):
    return el("diagram-1.line-%d" % i, "line", (x0, y, x1, y + 2), **kw)


def vline(i, x, y0, y1, **kw):
    return el("diagram-1.line-%d" % i, "line", (x, y0, x + 2, y1), **kw)


D = el("diagram-1", "diagram", (0, 0, 800, 400))
# ---- DIAG-1
title_bad = scr(D, el("diagram-1.title-1", "title", text="Architecture"), box(1, 0, 50))
title_good = scr(D, el("diagram-1.title-1", "title", text="What happens when a payment fails"), box(1, 0, 50))
many = scr(D, *[box(i, 10 * i, 50) for i in range(1, 15)])
few = scr(D, *[box(i, 100 * i, 50) for i in range(1, 6)])
# ---- DIAG-2
cross = scr(D, box(1, 0, 0), box(2, 300, 0), box(3, 150, 0), hline(1, 80, 300, 20))
clear = scr(D, box(1, 0, 0), box(2, 300, 0), box(3, 150, 100), hline(1, 80, 300, 20))
shared = scr(D, box(1, 0, 0), box(2, 300, 0), hline(1, 80, 300, 20), hline(2, 100, 300, 20))
own = scr(D, box(1, 0, 0), box(2, 300, 0), hline(1, 80, 300, 10), hline(2, 80, 300, 30))
jog = scr(D, box(1, 0, 0), hline(1, 80, 120, 20), vline(2, 118, 20, 28), hline(3, 118, 200, 28))
nojog = scr(D, box(1, 0, 0), hline(1, 80, 120, 20), vline(2, 118, 20, 80), hline(3, 118, 200, 80))
# ---- DIAG-3
zig = scr(D, *[box(i, 100 * (i % 2), 60 * (i // 2) + 10 * (i % 2)) for i in range(1, 7)])
row = scr(D, *[box(i, 100 * i, 10) for i in range(1, 7)])
decide_bad = scr(D, box(1, 0, 0, "Paid?"), box(2, 200, 0), hline(1, 80, 200, 20))
decide_good = scr(D, box(1, 0, 0, "Paid?"), box(2, 200, 0), box(3, 0, 100), hline(1, 80, 200, 20), vline(2, 40, 40, 100))
# ---- DIAG-4
lab_bad = scr(D, box(1, 0, 0), box(2, 300, 0), hline(1, 80, 300, 20))
lab_good = scr(D, box(1, 0, 0), box(2, 300, 0), hline(1, 80, 300, 20), el("diagram-1.label-1", "label", (150, 0, 220, 16), "receipt"))
loud = scr(D, *[box(i, 100 * i, 10, fill="#ffcc00") for i in range(1, 4)], box(9, 0, 100, fill="#eeeeee"), box(8, 100, 100, fill="#eeeeee"), box(7, 200, 100, fill="#eeeeee"), box(6, 300, 100, fill="#eeeeee"))
calm = scr(D, box(1, 100, 10, fill="#ffcc00"), *[box(i, 100 * i, 100, fill="#eeeeee") for i in range(2, 6)])
key_bad = scr(D, box(1, 0, 0), hline(1, 80, 200, 20, border="#000 1px dashed"), el("diagram-1.legend-1", "legend", (0, 300, 200, 360)), el("diagram-1.legend-1.key-1", "key", text="dashed"), el("diagram-1.legend-1.key-2", "key", text="dotted"))
key_good = scr(D, box(1, 0, 0), hline(1, 80, 200, 20, border="#000 1px dashed"), el("diagram-1.legend-1", "legend", (0, 300, 200, 360)), el("diagram-1.legend-1.key-1", "key", text="dashed"))

CASES = [
    ("DIAG-1", "system name as title", title_bad, title_good, lambda fs: bad_holds(fs, "Title of the diagram")),
    ("DIAG-1", "fourteen boxes", many, few, lambda fs: bad_holds(fs, "boxes and")),
    ("DIAG-2", "line through a box", cross, clear, lambda fs: bad_holds(fs, "pass through")),
    ("DIAG-2", "lines on top of each other", shared, own, lambda fs: bad_holds(fs, "on top of each other")),
    ("DIAG-2", "short bent piece", jog, nojog, lambda fs: bad_holds(fs, "bent pieces")),
    ("DIAG-3", "zigzag", zig, row, lambda fs: bad_holds(fs, "boxes in")),
    ("DIAG-3", "decision with one line", decide_bad, decide_good, lambda fs: bad_holds(fs, "decision boxes")),
    ("DIAG-4", "lines without words", lab_bad, lab_good, lambda fs: bad_holds(fs, "carry no words")),
    ("DIAG-4", "many loud boxes", loud, calm, lambda fs: bad_holds(fs, "carry emphasis")),
    ("DIAG-4", "key names what is not drawn", key_bad, key_good, lambda fs: bad_holds(fs, "Key lists")),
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
