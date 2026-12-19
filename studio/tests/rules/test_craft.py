"""Tests of engine/rules/craft.py: the entries are exactly the rules of the subject, each fact function gives the right figures
on a hand-made screen with the fault and on one without it. `limits` is a stand-in."""
import json, re, sys, types
from pathlib import Path
import pytest

STUDIO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDIO))
from engine.tagged import Element, Ink, Screen
from engine.rules import craft as M

SUBJECT = "aesthetic-usability-and-craft"
LIMITS = {
    "CRAFT-1": {"craftSpacingScale": (4, 8, 16, 24), "craftSpacingSampleMin": 10},
    "CRAFT-5": {"craftSideBarWidth": 3, "craftGradientSurfaces": 1},
    "CRAFT-6": {"craftDiagramNodesMax": 12},
    "CRAFT-7": {"craftEmptyAreaShareMax": 26},
    "CRAFT-9": {"craftScreenshotTextMin": 8},
    "CRAFT-11": {"colorTextContrastNormal": 4.5},
    "CRAFT-13": {"craftIconSizeToText": (1, 1.25)},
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
    assert len(ids) == 13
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




def stack(gaps, parent="section-1"):
    els, y = [], 0
    for i, g in enumerate([0] + list(gaps)):
        y += g
        els.append(T("%s.label-%d" % (parent, i + 1), (0, y, 100, y + 20), "w", parent)); y += 20
    return els


def test_entries_count_of_unseen_rules():
    assert sorted(r for r, e in M.RULES.items() if e["seen"] != "still") == ["CRAFT-10", "CRAFT-2", "CRAFT-4", "CRAFT-8"]


def test_craft_1_gaps_on_the_scale():
    bad = M.facts_craft_1(S(stack([10, 8, 6, 14, 16])))
    assert bad[0].now == 3 and bad[0].holds is False and "3 of 5 gaps lie off the scale of 4/8/16/24 px" in bad[0].says
    assert len(bad) == 1
    good = M.facts_craft_1(S(stack([8, 16, 24, 8, 17])))        # 17 is 1 px off 16: measuring noise
    assert good[0].holds is True and good[0].now == 0
    assert M.facts_craft_1(S([T("label-1", (0, 0, 10, 10), "a")])) == []


def test_craft_3_one_radius():
    bad = S([E("card-1", "card", (0, 0, 10, 10), radius=16), E("card-2", "card", (0, 20, 10, 30), radius=0), E("button-1", "button", (0, 40, 10, 50), radius=16), E("input-1", "input", (0, 60, 10, 70), radius=4)])
    f = M.facts_craft_3(bad)[0]
    assert f.now == 3 and f.holds is False and "0, 4, 16 px" in f.says
    assert M.facts_craft_3(S([E("card-1", "card", (0, 0, 10, 10), radius=8), E("button-1", "button", (0, 40, 10, 50), radius=8)]))[0].holds is True
    assert M.facts_craft_3(S([E("card-1", "card", (0, 0, 10, 10), radius=8), E("input-1", "input", (0, 40, 10, 50), radius=6)]))[0].holds is True      # one family
    assert M.facts_craft_3(S([E("card-1", "card", (0, 0, 10, 10))])) == []


def test_craft_5_side_bars_gradients_tints():
    card = E("card-1", "card", (0, 0, 300, 100))
    bar = E("card-1.divider-1", "divider", (0, 0, 4, 100), "card-1", fill="#06f")
    fs = M.facts_craft_5(S([card, bar]))
    assert fs[0].now == 1 and fs[0].holds is False and fs[0].at == ["card-1.divider-1"]
    thin = E("card-1.divider-1", "divider", (0, 0, 1, 100), "card-1", fill="#06f")
    assert M.facts_craft_5(S([card, thin]))[0].holds is True       # a hairline is not the bar
    top = E("card-1.divider-1", "divider", (0, 0, 300, 4), "card-1", fill="#06f")
    assert M.facts_craft_5(S([card, top]))[0].holds is True       # a line along the top is not that mark
    grad = [E("panel-1", "panel", (0, 0, 10, 10), fill="linear-gradient(#a,#b)"), E("button-1", "button", (0, 20, 10, 30), fill="linear-gradient(#a,#b)"), E("avatar-1", "avatar", (0, 40, 10, 50), like="av", fill="linear-gradient(#a,#b)"), E("avatar-2", "avatar", (0, 60, 10, 70), like="av", fill="linear-gradient(#a,#b)")]
    g = [f for f in M.facts_craft_5(S(grad)) if "gradient" in f.says][0]
    assert g.now == 3 and g.holds is False        # the avatars of one set count once
    tint = [f for f in M.facts_craft_5(S([E("section-1", "section", (0, 0, 300, 100), fill="#fff"), E("stat-1", "stat", (0, 0, 100, 50), "section-1", fill="#eef")])) if "tint" in f.says]
    assert tint and tint[0].now == 1


def _stat(i, with_plot):
    els = [E("stat-%d" % i, "stat", (i * 100, 0, i * 100 + 90, 80)), T("stat-%d.value-1" % i, (i * 100, 0, i * 100 + 50, 30), "12", "stat-%d" % i)]
    els[1].kind = "value"
    if with_plot: els.append(E("stat-%d.plot-spark-1" % i, "plot-spark", (i * 100, 40, i * 100 + 80, 70), "stat-%d" % i))
    return els


def test_craft_6_bare_numbers_and_diagram_nodes():
    bare = M.facts_craft_6(S(_stat(1, False) + _stat(2, False) + _stat(3, True)))[0]
    assert bare.now == 2 and "2 of 3" in bare.says and bare.at == ["stat-1", "stat-2"]
    assert M.facts_craft_6(S(_stat(1, True)))[0].now == 0
    big = S([E("diagram-1", "diagram", (0, 0, 500, 500))] + [E("diagram-1.card-%d" % i, "card", (0, 0, 10, 10), "diagram-1") for i in range(14)])
    d = M.facts_craft_6(big)[0]
    assert d.now == 14 and d.holds is False
    small = S([E("diagram-1", "diagram", (0, 0, 500, 500))] + [E("diagram-1.card-%d" % i, "card", (0, 0, 10, 10), "diagram-1") for i in range(6)])
    assert M.facts_craft_6(small)[0].holds is True


def test_craft_7_empty_room():
    bad = M.facts_craft_7(S([T("label-1", (0, 0, 100, 20), "a")]))[0]
    assert bad.holds is False and bad.now >= 90 and bad.want == (None, 26)
    rows = [T("label-%d" % (r * 10 + c), (c * 100, r * 80, c * 100 + 100, r * 80 + 20), "x") for r in range(8) for c in range(10)]
    good = M.facts_craft_7(S(rows))[0]
    assert good.holds is True and good.now < 15


def test_craft_9_ratios_and_small_text_in_screenshots():
    bad = S([E("image-1", "image", (0, 100, 200, 250)), E("image-2", "image", (220, 100, 420, 300)), E("image-1.label-1", "label", (10, 110, 60, 118), "image-1", text="x", ink=Ink(size=4))])
    fs = M.facts_craft_9(bad)
    assert fs[0].now == 2 and fs[0].holds is False and "1, 1.3" in fs[0].says
    assert fs[1].now == 4 and fs[1].holds is False
    good = S([E("image-1", "image", (0, 100, 200, 250)), E("image-2", "image", (220, 100, 420, 250)), E("image-2.label-1", "label", (10, 110, 60, 118), "image-2", text="x", ink=Ink(size=11))])
    fg = M.facts_craft_9(good)
    assert fg[0].holds is True and fg[1].holds is True


def test_craft_11_marks_of_a_default_look():
    card = [E("card-1", "card", (0, 0, 200, 150)), E("card-1.icon-1", "icon", (10, 10, 40, 40), "card-1", fill="#eef", radius=8), E("card-1.title-1", "title", (10, 60, 100, 80), "card-1", text="Items", ink=Ink(size=16, contrast=7))]
    pale = T("label-1", (0, 200, 50, 220), "pale"); pale.ink.contrast = 2.0
    emo = T("label-2", (0, 230, 50, 250), "\U0001F680 Launch"); emo.ink.contrast = 8
    dash = T("label-3", (0, 260, 50, 280), "Fast \u2014 simple"); dash.ink.contrast = 8
    fs = M.facts_craft_11(S(card + [pale, emo, dash]))
    by = {f.prop: f for f in fs}
    assert "1 card open with an icon tile" in fs[0].says
    assert by["contrast"].now == 2.0 and by["contrast"].holds is False and by["contrast"].at == ["label-1"]
    assert by["icon"].now == 1 and by["words"].now == 1
    clean = S([E("card-1", "card", (0, 0, 200, 150)), E("card-1.title-1", "title", (10, 60, 100, 80), "card-1", text="Items", ink=Ink(size=16, contrast=7))])
    fc = M.facts_craft_11(clean)
    assert len(fc) == 1 and fc[0].holds is True


def _icon_row(icon_size, text_size, own_ground=False, emoji=False):
    els = [E("list-item-1", "list-item", (0, 0, 300, 40)), E("list-item-1.icon-1", "icon", (0, 5, icon_size, 5 + icon_size), "list-item-1", ink=Ink(size=icon_size), fill="#eef" if own_ground else ""),
           T("list-item-1.label-1", (30, 5, 120, 25), "Name", "list-item-1", size=text_size)]
    if emoji: els.append(T("list-item-1.label-2", (130, 5, 150, 25), "\U0001F680", "list-item-1"))
    return els


def test_craft_13_icon_ground_emoji_and_size():
    bad = M.facts_craft_13(S(_icon_row(32, 16, own_ground=True, emoji=True)))
    by = {f.prop: f for f in bad}
    assert by["remove"].now == 1 and by["remove"].holds is False
    assert by["icon"].now == 1
    assert by["size"].now == 2.0 and by["size"].holds is False and "2.00 times" in by["size"].says
    good = M.facts_craft_13(S(_icon_row(18, 16)))
    assert all(f.holds is not False for f in good) and {f.prop for f in good} == {"remove", "size"}


def test_one_node_reads_in_the_singular():
    f = M.facts_craft_6(S([E("diagram-1", "diagram", (0, 0, 100, 100)), E("diagram-1.card-1", "card", (0, 0, 10, 10), "diagram-1")]))[0]
    assert f.says == "The diagram holds 1 node" and f.holds is True and f.at == []


def test_texts_a_person_could_not_act_on_are_gone():
    assert M.RULES["CRAFT-6"]["fix"] == "Add a small bar or ring beside each bare number"
