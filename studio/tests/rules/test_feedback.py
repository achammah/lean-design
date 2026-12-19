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


"""Questions and calculations of feedback, status and motion: every rule has an entry, and each fact returns the right figures on a hand-made screen with the fault and on one without it."""
from engine.rules import feedback as MOD  # noqa: E402

SUBJECTS = ["feedback-status-motion"]
NO_FACT_CASE = set()

# ---- FEED-2
wait_bad = scr(el("progress-1", "progress", (0, 0, 300, 100)), el("progress-1.body-1", "body", text="Please wait"))
wait_good = scr(el("progress-1", "progress", (0, 0, 300, 100)), el("progress-1.body-1", "body", text="Finding nearby drivers, usually under 2 min"), el("progress-1.progress-bar-1", "progress-bar", (0, 60, 300, 70)))
# ---- FEED-4
def skeleton(h2, frame_inside=False):
    kids = [el("skeleton-1", "skeleton", (0, 0, 400, 400)), el("skeleton-1.block-1", "image", (0, 0, 100, 40), like="sk.row"), el("skeleton-1.block-2", "image", (0, 50, 100, 50 + h2), like="sk.row")]
    kids.append(el("skeleton-1.top-bar-1" if frame_inside else "top-bar-1", "top-bar", (0, 0, 400, 20)))
    return scr(*kids)
# ---- FEED-6
end_bad = scr(el("alert-1", "alert", (0, 0, 300, 100)), el("alert-1.title-1", "title", text="Setup complete"))
end_good = scr(el("alert-1", "alert", (0, 0, 300, 200)), el("alert-1.title-1", "title", text="Your store is ready"), el("alert-1.body-1", "body", text="Three products and a payment account are set up."), el("alert-1.button-1", "button-primary", text="Add your first order"))
# ---- FEED-9
def tag(id, text, fill, icon=False, x=0):
    out = [el(id, "tag", (x, 0, x + 60, 20), text, fill=fill, ink_=ink(12, 500, "#ffffff"))]
    if icon:
        out.append(el(id + ".icon-1", "icon"))
    return out
alike_bad = scr(*tag("l.line-1.tag-1", "Pending", "#22aa22"), *tag("l.line-2.tag-1", "Active", "#22aa22"))
alike_good = scr(*tag("l.line-1.tag-1", "Pending", "#999999", True), *tag("l.line-2.tag-1", "Active", "#22aa22"))
def listing(n, columns, every):
    out = [el("list-1", "list", (0, 0, 600, 600))]
    for i in range(n):
        out.append(el("list-1.line-%d" % (i + 1), "list-item", (0, 30 * i, 600, 30 * i + 28)))
        if every or i == 0:
            for c in range(columns):
                out += tag("list-1.line-%d.tag-%d" % (i + 1, c + 1), "x", "#eeeeee", x=100 * c)
    return scr(*out)
# ---- FEED-14
car_bad = scr(el("carousel-1", "carousel", (0, 0, 400, 200)))
car_good = scr(el("carousel-1", "carousel", (0, 0, 400, 200)), el("carousel-1.button-1", "icon-button", name="Pause"))

CASES = [
    ("FEED-2", "no stage", wait_bad, wait_good, lambda fs: bad_holds(fs, "describe the stage")),
    ("FEED-2", "no advance", wait_bad, wait_good, lambda fs: bad_holds(fs, "progress marks")),
    ("FEED-4", "uneven placeholders", skeleton(80), skeleton(40), lambda fs: bad_holds(fs, "placeholders;")),
    ("FEED-4", "frame inside the skeleton", skeleton(40, True), skeleton(40), lambda fs: bad_holds(fs, "frame parts")),
    ("FEED-6", "bare ending", end_bad, end_good, lambda fs: bad_holds(fs, "next act")),
    ("FEED-9", "pending drawn like active", alike_bad, alike_good, lambda fs: bad_holds(fs, "closest pair")),
    ("FEED-9", "chips in two columns", listing(4, 2, True), listing(4, 1, False), lambda fs: bad_holds(fs, "two or more columns") or bad_holds(fs, "carry a chip")),
    ("FEED-14", "carousel without pause", car_bad, car_good, lambda fs: bad_holds(fs, "Carousel")),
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
