"""Tests of engine/rules/layout_choice.py: the entries are exactly the rules of the subject, each fact function gives the right figures
on a hand-made screen with the fault and on one without it. `limits` is a stand-in."""
import json, re, sys, types
from pathlib import Path
import pytest

STUDIO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDIO))
from engine.tagged import Element, Ink, Screen
from engine.rules import layout_choice as M

SUBJECT = "layout-choice"
LIMITS = {
    "CHOICE-4": {"choicePhoneColumns": 1, "choiceTabletColumns": 2, "choiceDesktopColumns": 3},
    "CHOICE-5": {"choiceMenuShare": (13, 22), "choiceFootPlaces": (3, 5)},
    "CHOICE-6": {"choiceViewsSmall": 2, "choiceViewsDesktop": 3},
    "CHOICE-9": {"choiceOpenLayers": 1},
}
ATLAS = json.load(open(STUDIO / "engine" / "data" / "atlas.json"))
LEVEL = {c["i"]: c["l"] for c in ATLAS["comps"]}
KINDS = set(LEVEL) | {a["i"] for a in ATLAS["atoms"]}


@pytest.fixture(autouse=True)
def stand_in(monkeypatch):
    mod = types.ModuleType("engine.limits")
    mod.limits = lambda rid: dict(LIMITS.get(rid, {}))
    monkeypatch.setitem(sys.modules, "engine.limits", mod)


def E(id_, kind, box, parent="", **kw):
    return Element(id=id_, kind=kind, name=kind.replace("-", " ").title(), level=LEVEL.get(kind, "atom"), box=tuple(box), parent=parent, **kw)


def T(id_, box, text, parent="", size=14):
    return E(id_, "label", box, parent, text=text, ink=Ink(size=size))


def S(els, w=1280, h=800, **kw): return Screen(width=w, height=h, elements=els, **kw)


def test_entries_are_exactly_the_rules_of_the_subject():
    ids = re.findall(r"^### ([A-Z]+-\d+)", (STUDIO.parent / "rules" / (SUBJECT + ".md")).read_text(), re.M)
    assert len(ids) == 9
    assert sorted(M.RULES) == sorted(ids)


def test_shape_of_each_entry():
    for rid, r in M.RULES.items():
        assert set(r) - {"say"} == {"seen", "about", "ask", "facts", "fix", "kept", "say"} - {"say"} and len(r.get("say", "")) <= 110, rid
        assert len(r["fix"]) <= 70 and len(r["kept"]) <= 60, rid
        assert all(k in KINDS for k in r["about"]), rid
        for token in re.findall(r"\{(\w+)\}", r["fix"]): assert token in ("at", "want", "now"), rid
        if r["seen"] == "still":
            assert r["ask"] and (r["facts"] is None or callable(r["facts"])), rid
            for a in r["ask"]:
                assert set(a) - {"sure"} == {"key", "q", "yes", "no", "name", "now", "now0", "do", "done", "why"}
                assert a["q"].rstrip().endswith("?") and all(len(a[k]) <= 220 for k in ("q", "yes", "no")), rid
        else:
            assert 3 <= len(r["seen"].split()) <= 8 and r["ask"] == [] and r["facts"] is None, rid

        assert not re.search(r"\{(want|now)\}", r["fix"]), "fix has no figure to fill: " + rid
        if r["seen"] == "still":
            assert r["say"] and len(r["say"]) <= 110, rid
            for a in r["ask"]:
                for k, n in (("name", 42), ("now", 110), ("now0", 110), ("do", 120), ("done", 60), ("why", 90)):
                    assert a[k] and len(a[k]) <= n, (rid, a["key"], k)
                    assert not re.search(r"\b(hierarchy|affordance|emphasis|quiet|treatment|pattern|semantic|scale|grid|token|primary|secondary|surface|density|rhythm|should|ensure|consider)\b", a[k], re.I), (rid, a["key"], k)
                    assert all(len(x.split()) <= 16 for x in re.split(r"(?<=[.?!])\s+", a[k])), (rid, a["key"], k)
                assert not re.search(r"\{(?!n\}|at\}|now\}|want\}|main\})", a["now"] + a["now0"] + a["do"] + a["done"] + a["why"] + a["name"]), (rid, a["key"])
                assert "{" not in a["now0"] + a["name"] + a["why"], (rid, a["key"])
        text = json.dumps(r["ask"]) + r["fix"] + r["kept"]
        assert not re.search(r"\b[A-Z]{2,6}-\d+\b", text), rid
        assert "—" not in text and "–" not in text, rid
        assert not re.search(r"\d", json.dumps([[a["q"], a["yes"], a["no"]] for a in r["ask"]])), "a number belongs to limits(), not to the question: " + rid


def test_every_fact_function_returns_nothing_on_an_empty_screen():
    for rid, r in M.RULES.items():
        if r["facts"]: assert r["facts"](S([])) == [], rid


def test_choice_2_names_job_frame_and_arrangement():
    f = M.facts_choice_2(S([], kind="Invoices list", frame="Top bar", arrangement="One column"))[0]
    assert f.says == "Job: Invoices list; frame: Top bar; arrangement: One column"


def test_choice_3_phone_screen_made_narrow():
    bad = S([E("side-nav-1", "side-nav", (0, 0, 150, 844)), E("table-1", "table", (150, 100, 700, 400)), E("table-1.column-head-1", "column-head", (150, 100, 250, 120), "table-1"),
             E("table-1.column-head-2", "column-head", (250, 100, 350, 120), "table-1")], w=390, h=844, device="phone")
    fs = M.facts_choice_3(bad)
    assert fs[0].now == 1 and fs[0].holds is False and fs[0].at == ["table-1"]
    assert any("side menu takes 38%" in f.says for f in fs) and any("2 columns" in f.says for f in fs)
    good = S([E("bottom-nav-1", "bottom-nav", (0, 760, 390, 844))], w=390, h=844, device="phone")
    assert M.facts_choice_3(good)[0].holds is True and M.facts_choice_3(S([E("table-1", "table", (0, 0, 2000, 10))])) == []


def test_choice_4_columns():
    bad = S([E("side-nav-1", "side-nav", (0, 0, 200, 800))] + [E("%s-1" % k, k, (200 + 270 * i, 0, 460 + 270 * i, 800)) for i, k in enumerate(["list", "record-header", "feed", "panel"])])
    f = M.facts_choice_4(bad)[0]
    assert f.now == 4 and f.holds is False and f.want == (None, 3)
    good = S([E("side-nav-1", "side-nav", (0, 0, 200, 800)), E("list-1", "list", (200, 0, 600, 800)), E("record-header-1", "record-header", (600, 0, 1280, 800))])
    assert M.facts_choice_4(good)[0].now == 2 and M.facts_choice_4(good)[0].holds is True
    lanes = S([E("kanban-1", "kanban", (0, 0, 1280, 800))] + [E("card-%d" % i, "card", (i * 250, 0, i * 250 + 240, 800), like="lane") for i in range(5)])
    assert M.facts_choice_4(lanes)[0].holds is True       # equal lanes of one set count once
    phone = S([E("list-1", "list", (0, 0, 390, 400)), E("panel-1", "panel", (0, 400, 390, 800))], w=390, h=844, device="phone")
    assert M.facts_choice_4(phone)[0].now == 1 and M.facts_choice_4(phone)[0].holds is True


def test_choice_5_menu_and_foot_bar():
    wide = S([E("side-nav-1", "side-nav", (0, 0, 360, 800)), T("side-nav-1.label-1", (10, 10, 90, 30), "Home", "side-nav-1")])
    f = M.facts_choice_5(wide)[0]
    assert f.now == 28 and f.holds is False and "360 px" in f.says
    ok = S([E("side-nav-1", "side-nav", (0, 0, 232, 800)), T("side-nav-1.label-1", (10, 10, 90, 30), "Home", "side-nav-1")])
    assert M.facts_choice_5(ok)[0].holds is True
    icons = S([E("side-nav-1", "side-nav", (0, 0, 60, 800)), E("side-nav-1.icon-1", "icon", (10, 10, 30, 30), "side-nav-1")])
    assert M.facts_choice_5(icons) == []
    foot = S([E("bottom-nav-1", "bottom-nav", (0, 760, 390, 844))] + [E("bottom-nav-1.tab-%d" % i, "tab", (i * 50, 760, i * 50 + 50, 844), "bottom-nav-1") for i in range(7)], w=390, h=844, device="phone")
    g = M.facts_choice_5(foot)[0]
    assert g.now == 7 and g.holds is False


def test_choice_6_views():
    bad = S([E(k + "-1", k, (0, 100 * i, 500, 100 * i + 90)) for i, k in enumerate(["stat-row", "chart", "plot-ring" if False else "table", "card-grid", "feed"])])
    f = M.facts_choice_6(bad)[0]
    assert f.now == 5 and f.holds is False
    good = S([E("stat-row-1", "stat-row", (0, 0, 500, 90)), E("chart-1", "chart", (0, 100, 500, 190)), E("list-1", "list", (0, 200, 500, 290))])
    assert M.facts_choice_6(good)[0].now == 3 and M.facts_choice_6(good)[0].holds is True
    phone = S([E("stat-row-1", "stat-row", (0, 0, 390, 90)), E("chart-1", "chart", (0, 100, 390, 190)), E("list-1", "list", (0, 200, 390, 290))], w=390, device="phone")
    assert M.facts_choice_6(phone)[0].holds is False


def test_choice_7_figures_above_list():
    bad = S([E("table-1", "table", (0, 0, 500, 300)), E("stat-1", "stat", (0, 320, 200, 400))])
    f = M.facts_choice_7(bad)[0]
    assert f.holds is False and "below" in f.says and f.at == ["stat-1", "table-1"]
    good = S([E("stat-1", "stat", (0, 0, 200, 80)), E("table-1", "table", (0, 100, 500, 400))])
    assert M.facts_choice_7(good)[0].holds is True
    inside = S([E("table-1", "table", (0, 0, 500, 300)), E("table-1.stat-1", "stat", (0, 320, 200, 400), "table-1")])
    assert M.facts_choice_7(inside) == []


def _lines(kinds):
    els = []
    for i, k in enumerate(kinds, 1):
        li = "list-item-%d" % i
        els += [E(li, "list-item", (0, i * 40, 300, i * 40 + 36), like="list-1.item"), E(li + "." + k + "-1", k, (4, i * 40, 24, i * 40 + 20), li), T(li + ".label-1", (40, i * 40, 120, i * 40 + 20), "x", li)]
    return els


def test_choice_8_lines_start_with_an_object():
    f = M.facts_choice_8(S(_lines(["icon"] * 12)))[0]
    assert f.now == 12 and "12 of 12 lines start with an object; 12 with a plain icon" in f.says
    g = M.facts_choice_8(S(_lines(["avatar"] * 4 + ["icon"])))[0]
    assert g.now == 1 and g.says.startswith("5 of 5")
    assert M.facts_choice_8(S(_lines(["icon"] * 2))) == []


def test_choice_9_layers():
    bad = S([E("popover-1", "popover", (0, 0, 100, 100)), E("dialog-1", "dialog", (50, 50, 400, 400)), E("menu-1", "menu", (60, 60, 200, 200))])
    f = M.facts_choice_9(bad)[0]
    assert f.now == 3 and f.holds is False
    one = S([E("dialog-1", "dialog", (50, 50, 400, 400))])
    assert M.facts_choice_9(one)[0].holds is True
    phone = S([E("dialog-1", "dialog", (20, 200, 370, 600))] + [E("dialog-1.field-%d" % i, "field", (30, 210 + 40 * i, 360, 240 + 40 * i), "dialog-1") for i in range(3)] +
              [E("dialog-1.button-1", "button", (30, 540, 100, 570), "dialog-1")], w=390, h=844, device="phone")
    g = M.facts_choice_9(phone)[1]
    assert g.now == 3 and "3 questions and 1 acts" in g.says


def test_one_place_in_a_foot_bar_reads_in_the_singular():
    f = M.facts_choice_5(S([E("bottom-nav-1", "bottom-nav", (0, 760, 390, 844)), E("bottom-nav-1.tab-1", "tab", (0, 760, 100, 844), "bottom-nav-1")], w=390, h=844, device="phone"))[0]
    assert f.says == "The foot bar holds 1 place" and f.holds is False and f.limit == "3 to 5"
