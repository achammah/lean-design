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


"""Questions and calculations of errors, reversibility and undo: every rule has an entry, and each fact returns the right figures on a hand-made screen with the fault and on one without it."""
from engine.rules import errors as MOD  # noqa: E402

SUBJECTS = ["errors-reversibility-undo"]
NO_FACT_CASE = set()


def dlg(text, buttons=("OK",), title="", kind="dialog", extra=()):
    out = [el("dialog-1", kind, (0, 0, 400, 300))]
    if title:
        out.append(el("dialog-1.title-1", "title", text=title))
    out.append(el("dialog-1.body-1", "body", text=text))
    out += [el("dialog-1.button-%d" % (i + 1), "button", text=b) for i, b in enumerate(buttons)]
    return scr(*out, *extra)


# ---- ERR-1
fix_bad = dlg("Digits only. Remove the dashes.")
fix_good = dlg("The server did not answer.")
# ---- ERR-2
def form(gap, border="#d93025", dialog=False, summary=False, n=2):
    out = []
    for i in range(n):
        y = 100 * i
        out += [el("field-%d" % (i + 1), "field", (0, y, 300, y + 90)), el("field-%d.input-1" % (i + 1), "input", (0, y + 20, 300, y + 50), border=border + " 1px"),
                el("field-%d.error-1" % (i + 1), "error", (0, y + 50 + gap, 300, y + 70 + gap), "Enter an email")]
    if summary:
        out.append(el("alert-1", "alert", (0, 300, 300, 340), "2 fields need a fix"))
    return scr(*out)
# ---- ERR-3
msg_bad = dlg("Oops! Something went wrong (E-4012). Invalid input.", ("OK",))
msg_good = dlg("The save failed over the network. A copy is kept and syncs when you are back online.", ("Retry", "Save as"))
# ---- ERR-4
ask = dlg("Move to the Recycle Bin?", ("Yes", "No"))
toast = dlg("Deleted report.pdf", ("Undo",))
# ---- ERR-5
sure = dlg("This cannot be undone.", ("Yes", "No"), title="Are you sure?")
named = dlg("This cannot be undone.", ("Cancel", "Delete 12 files"), title="Delete 12 files?", extra=(el("dialog-1.list-1", "list", (0, 100, 300, 200)),))
# ---- ERR-6
spin_bad = scr(el("progress-1", "progress", (0, 0, 300, 40)), el("progress-1.progress-bar-1", "progress-bar", (0, 0, 250, 10)))
spin_good = scr(el("progress-1", "progress", (0, 0, 300, 40)), el("progress-1.progress-bar-1", "progress-bar", (0, 0, 250, 10)), el("progress-1.icon-button-1", "close", (260, 0, 280, 20)))
# ---- ERR-8
dots_bad = scr(el("a.dot-1", "dot", fill="#cc0000"), el("b.dot-1", "dot", fill="#00aa00"))
dots_good = scr(el("a.dot-1", "dot", fill="#cc0000"), el("a.label-1", "label", text="Late"), el("b.dot-1", "dot", fill="#00aa00"), el("b.label-1", "label", text="Paid"))

CASES = [
    ("ERR-1", "format dialog", fix_bad, fix_good, lambda fs: bad_holds(fs, "could fix")),
    ("ERR-2", "message far from field", form(80), form(4, summary=True), lambda fs: bad_holds(fs, "right under")),
    ("ERR-2", "message in a dialog", scr(el("dialog-1", "dialog", (0, 0, 9, 9)), el("dialog-1.error-1", "error")), scr(el("field-1", "field"), el("field-1.error-1", "error")), lambda fs: bad_holds(fs, "stand in a dialog")),
    ("ERR-2", "no summary", form(4), form(4, summary=True), lambda fs: bad_holds(fs, "summaries")),
    ("ERR-2", "plain edge", form(4, "#cccccc"), form(4), lambda fs: bad_holds(fs, "plain edge")),
    ("ERR-3", "blame", msg_bad, msg_good, lambda fs: bad_holds(fs, "blame")),
    ("ERR-3", "oops and code", msg_bad, msg_good, lambda fs: bad_holds(fs, "Oops")),
    ("ERR-3", "bare ok", msg_bad, msg_good, lambda fs: bad_holds(fs, "beyond a bare OK")),
    ("ERR-4", "routine question", ask, toast, lambda fs: any(f.now >= 1 for f in says(fs, "questions"))),
    ("ERR-5", "are you sure", sure, named, lambda fs: bad_holds(fs, "name a count")),
    ("ERR-5", "no preview", sure, named, lambda fs: bad_holds(fs, "outcome before")),
    ("ERR-6", "no cancel", spin_bad, spin_good, lambda fs: bad_holds(fs, "cancel controls")),
    ("ERR-8", "colour only", dots_bad, dots_good, lambda fs: bad_holds(fs, "colour alone")),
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
