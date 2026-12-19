"""Tests of engine/rules/density.py: the entries are exactly the rules of the subject, each fact function gives the right figures
on a hand-made screen with the fault and on one without it. `limits` is a stand-in."""
import json, re, sys, types
from pathlib import Path
import pytest

STUDIO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDIO))
from engine.tagged import Element, Ink, Screen
from engine.rules import density as M

SUBJECT = "density-and-progressive-disclosure"
LIMITS = {
    "DENS-1": {"densInitialOptionsMax": 8},
    "DENS-2": {"densDenseParentSiblingsMin": 5, "densGroupGapRatioMin": (1.5,), "densTabsMax": 7},
    "DENS-3": {"densFlaggedPairsTarget": 0},
    "DENS-6": {"densCompetingMax": 2},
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


def S(els, w=1000, h=600, **kw): return Screen(width=w, height=h, elements=els, **kw)




def test_entries_are_exactly_the_rules_of_the_subject():
    ids = re.findall(r"^### ([A-Z]+-\d+)", (STUDIO.parent / "rules" / (SUBJECT + ".md")).read_text(), re.M)
    assert len(ids) == 11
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




def _form(n, parent="form-1"):
    els = [E(parent, "form", (0, 0, 400, 40 * n + 10))]
    for i in range(n):
        els.append(E("%s.field-%d" % (parent, i + 1), "field", (10, 10 + 40 * i, 390, 40 + 40 * i), parent))
    return els


def test_dens_1_fourteen_fields_at_once():
    bad = M.facts_dens_1(S(_form(14)))
    assert bad[0].now == 14 and bad[0].holds is False and bad[0].want == (None, 8)
    good = M.facts_dens_1(S(_form(2) + [E("accordion-1", "accordion", (0, 200, 400, 240))]))
    assert good[0].holds is True and good[1].now == 1
    assert M.facts_dens_1(S([E("card-1", "card", (0, 0, 10, 10))])) == []


def _stack(n, gaps, heads=0, parent=""):
    els, y = [], 0
    for i in range(n):
        els.append(E("list-item-%d" % (i + 1), "list-item", (0, y, 300, y + 30), parent))
        y += 30 + (gaps[i] if i < len(gaps) else 0)
    if heads: els.append(E("section-header-1", "section-header", (0, 1000, 300, 1020), parent))
    return els


def test_dens_2_wall_of_items_and_tab_rows():
    wall = M.facts_dens_2(S(_stack(24, [12] * 23)))[0]
    assert wall.holds is False and wall.now == 1.0 and "24 items" in wall.says and "0 headings" in wall.says
    grouped = M.facts_dens_2(S(_stack(24, [12] * 5 + [24] + [12] * 17)))[0]
    assert grouped.holds is True and grouped.now == 2.0
    headed = M.facts_dens_2(S(_stack(6, [8] * 5, heads=1)))[0]
    assert headed.holds is True
    assert M.facts_dens_2(S(_stack(3, [8, 8]))) == []
    tabs = S([E("tabs-1", "tabs", (0, 0, 800, 40))] + [E("tabs-1.tab-%d" % i, "tab", (i * 80, 0, i * 80 + 80, 40), "tabs-1") for i in range(9)])
    t = [f for f in M.facts_dens_2(tabs) if "tabs" in f.says][0]
    assert t.now == 9 and t.holds is False


def test_dens_3_nested_edges_and_touching_controls():
    bad = S([E("card-1", "card", (0, 0, 400, 200), border="#ddd 1px"), E("card-1.panel-1", "panel", (10, 10, 390, 190), "card-1", border="#ddd 1px"),
             E("card-1.panel-1.button-1", "button", (20, 20, 100, 50), "card-1.panel-1"), E("card-1.panel-1.button-2", "button", (100, 20, 180, 50), "card-1.panel-1")])
    fs = M.facts_dens_3(bad)
    assert fs[0].now == 1 and "1 of 2 edged boxes" in fs[0].says
    cells = S([E("card-1", "card", (0, 0, 400, 200), border="#ddd 1px"), E("card-1.list-item-1", "list-item", (0, 0, 400, 40), "card-1", border="#eee 1px")])
    assert M.facts_dens_3(cells)[0].now == 0        # a line of a table inside a card is no box in a box
    assert fs[1].now == 1 and fs[1].holds is False and fs[1].at == ["card-1.panel-1.button-1", "card-1.panel-1.button-2"]
    good = S([E("card-1", "card", (0, 0, 400, 200)), E("card-1.button-1", "button", (20, 20, 100, 50), "card-1"), E("card-1.button-2", "button", (108, 20, 188, 50), "card-1")])
    assert M.facts_dens_3(good)[0].holds is True
    joined = S([E("segment-1", "segment", (0, 0, 200, 40)), E("segment-1.button-1", "button", (0, 0, 100, 40), "segment-1"), E("segment-1.button-2", "button", (100, 0, 200, 40), "segment-1")])
    assert M.facts_dens_3(joined) == []        # joined choices are one control; their parent is not flagged


def _rows(kinds):
    els = []
    for i, ks in enumerate(kinds, 1):
        li = "list-item-%d" % i
        els.append(E(li, "list-item", (0, i * 40, 400, i * 40 + 36), like="list-1.item"))
        for j, k in enumerate(ks): els.append(E("%s.%s-%d" % (li, k, j + 1), k, (10 + j * 100, i * 40, 30 + j * 100, i * 40 + 20), li))
    return els


def test_dens_4_icon_and_menu_button_on_one_row():
    f = M.facts_dens_4(S(_rows([["icon", "label", "more"]] * 4 + [["avatar", "label"]])))[0]
    assert f.now == 4 and "4 of 5 lines" in f.says
    assert M.facts_dens_4(S(_rows([["avatar", "label", "more"]] * 3))) == []


def test_dens_5_disabled_controls():
    f = M.facts_dens_5(S([E("button-1", "button", (0, 0, 10, 10), state="disabled"), E("button-2", "button", (20, 0, 30, 10), state="disabled"), E("button-3", "button", (40, 0, 50, 10))]))[0]
    assert f.now == 2 and "2 of 3" in f.says and f.at == ["button-1", "button-2"]
    assert M.facts_dens_5(S([E("card-1", "card", (0, 0, 10, 10))])) == []


def test_dens_6_rival_main_buttons():
    bad = M.facts_dens_6(S([E("button-primary-%d" % i, "button-primary", (i * 100, 0, i * 100 + 80, 30)) for i in range(5)]))[0]
    assert bad.now == 5 and bad.holds is False and bad.want == (None, 2)
    assert M.facts_dens_6(S([E("button-primary-1", "button-primary", (0, 0, 80, 30)), E("button-1", "button", (100, 0, 180, 30))]))[0].holds is True
    ban = M.facts_dens_6(S([E("carousel-1", "carousel", (0, 0, 800, 100))]))
    assert ban[0].now == 1


def _address(i, y):
    f = "form-%d" % i
    return [E(f, "form", (0, y, 400, y + 150))] + [E("%s.field-%d" % (f, j), "field", (10, y + 10 + 40 * j, 390, y + 40 + 40 * j), f) for j in range(3)] + \
           [E("%s.field-%d.label-1" % (f, j), "label", (10, y + 10 + 40 * j, 90, y + 25 + 40 * j), "%s.field-%d" % (f, j), text=t) for j, t in enumerate(["Street", "City", "Postcode"])]


def test_dens_7_the_same_fields_twice():
    f = M.facts_dens_7(S(_address(1, 0) + _address(2, 200)))[0]
    assert f.now == 2 and f.holds is False and f.at == ["form-1", "form-2"] and "3 fields" in f.says
    assert M.facts_dens_7(S(_address(1, 0))) == []


def test_dens_8_icons_without_words():
    bad = S([E("icon-button-%d" % i, "icon-button", (i * 40, 0, i * 40 + 32, 32)) for i in range(8)] + [E("bottom-nav-1", "bottom-nav", (0, 700, 390, 760)), E("bottom-nav-1.tab-1", "tab", (0, 700, 100, 760), "bottom-nav-1"),
             E("bottom-nav-1.tab-2", "tab", (100, 700, 200, 760), "bottom-nav-1", text="Home")], w=390, h=800)
    fs = M.facts_dens_8(bad)
    assert fs[0].now == 8 and "8 controls" in fs[0].says
    assert fs[1].now == 1 and "1 of 2 places" in fs[1].says
    assert M.facts_dens_8(S([E("button-1", "button", (0, 0, 80, 30), text="Save")])) == []


def _items(n_atoms, n=5):
    els = []
    for i in range(1, n + 1):
        c = "card-%d" % i
        els.append(E(c, "card", (0, i * 100, 300, i * 100 + 90), like="card-1.c"))
        els += [T("%s.label-%d" % (c, j), (0, i * 100 + 10 * j, 50, i * 100 + 10 * j + 8), "x", c) for j in range(n_atoms)]
    return els


def test_dens_11_what_an_item_shows_at_rest():
    wall = M.facts_dens_11(S(_items(9)))[0]
    assert wall.now == 9 and "5 like items shows 9 things" in wall.says
    lean = M.facts_dens_11(S(_items(2)))[0]
    assert lean.now == 2
    assert M.facts_dens_11(S(_items(2, n=1))) == []


def test_one_button_one_tab_one_control_read_in_the_singular():
    assert M.facts_dens_6(S([E("button-primary-1", "button-primary", (0, 0, 80, 30))]))[0].says == "Filled buttons on this screen: 1"
    t = [f for f in M.facts_dens_2(S([E("tabs-1", "tabs", (0, 0, 80, 40)), E("tabs-1.tab-1", "tab", (0, 0, 80, 40), "tabs-1")])) if "tab" in f.says][0]
    assert t.says == "A row of 1 tab" and t.holds is True and t.at == [t.at[0]] if t.at else True
    assert M.facts_dens_1(S(_form(1)))[0].says.endswith("shows 1 control at once")
