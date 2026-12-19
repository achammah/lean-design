"""Tests of engine/rules/showcase.py: the entries are exactly the rules of the subject, each fact function gives the right figures
on a hand-made screen with the fault and on one without it. `limits` is a stand-in."""
import json, re, sys, types
from pathlib import Path
import pytest

STUDIO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDIO))
from engine.tagged import Element, Ink, Screen
from engine.rules import showcase as M

SUBJECT = "showcase-pages"
LIMITS = {
    "SHOW-1": {"showFirstScreenSize": (1440, 900), "showEmptyBandShare": 25, "showHeroActionsMax": 2, "showTopBarFilledMax": 1},
    "SHOW-2": {"showHeroCentreOffset": 5, "showHeroVisualShareMin": 50},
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
    assert len(ids) == 3
    assert sorted(M.RULES) == sorted(ids)


def test_shape_of_each_entry():
    for rid, r in M.RULES.items():
        assert set(r) == {"seen", "about", "ask", "facts", "fix", "kept", "say"} - ({"say"} if M.RULES[rid]["seen"] != "still" else set()), rid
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




def hero(n_acts, h=500):
    els = [E("hero-1", "hero", (0, 60, 1440, 60 + h)), T("hero-1.title-1", (100, 100, 700, 160), "From 19 a night", "hero-1", size=40)]
    for i in range(n_acts):
        els.append(E("hero-1.button-primary-%d" % (i + 1), "button-primary", (100 + 150 * i, 200, 230 + 150 * i, 240), "hero-1", text="Go"))
    return els


def test_show_1_actions_top_bar_and_empty_band():
    bar = [E("top-bar-1", "top-bar", (0, 0, 1440, 56)), E("top-bar-1.button-primary-1", "button-primary", (1000, 8, 1100, 48), "top-bar-1"), E("top-bar-1.button-primary-2", "button-primary", (1200, 8, 1300, 48), "top-bar-1")]
    fs = M.facts_show_1(S(hero(3) + bar, w=1440, h=900))
    acts = [f for f in fs if "actions" in f.says][0]
    assert acts.now == 3 and acts.holds is False and "3 actions, 3 of them filled" in acts.says and acts.want == (None, 2)
    top = [f for f in fs if "top bar" in f.says][0]
    assert top.now == 2 and top.holds is False
    band = [f for f in fs if "empty band" in f.says][0]
    assert band.now == 73 and band.holds is False        # content ends at 240 of 900 px
    num = [f for f in fs if "number" in f.says][0]
    assert num.now == 1


def test_show_1_clean_first_screen():
    els = hero(1) + [E("top-bar-1", "top-bar", (0, 0, 1440, 56)), E("top-bar-1.button-primary-1", "button-primary", (1000, 8, 1100, 48), "top-bar-1")]
    els += [T("section-1.label-%d" % i, (100, 300 + 100 * i, 500, 340 + 100 * i), "x", "section-1") for i in range(6)]
    fs = M.facts_show_1(S(els, w=1440, h=900))
    assert all(f.holds is not False for f in fs), [f.says for f in fs if f.holds is False]
    assert M.facts_show_1(S([T("label-1", (0, 0, 10, 10), "x")], w=390, h=800))[0].holds is not None


def _visual(share, text_y=(200, 300)):
    w = 1440 * share
    return [E("hero-1", "hero", (0, 0, 1440, 600)), E("hero-1.image-1", "image", (1440 - w, 0, 1440, 600), "hero-1"), T("hero-1.title-1", (50, text_y[0], 600, text_y[1]), "Title", "hero-1", size=40)]


def test_show_2_visual_width_and_text_centre():
    bad = M.facts_show_2(S(_visual(0.3, (20, 80)), w=1440, h=600))
    assert bad[0].now == 30 and bad[0].holds is False and bad[0].want == (50, None)
    assert bad[1].now == 42 and bad[1].holds is False        # text centre at 50 of 600, visual centre at 300
    good = M.facts_show_2(S(_visual(0.6, (250, 350)), w=1440, h=600))
    assert good[0].holds is True and good[1].now == 0 and good[1].holds is True
    assert M.facts_show_2(S([E("hero-1", "hero", (0, 0, 1440, 600)), T("hero-1.title-1", (50, 200, 600, 300), "Title", "hero-1")], w=1440, h=600)) == []


def _page(kinds):
    els, y = [], 0
    for i, (k, n) in enumerate(kinds, 1):
        id_ = "%s-%d" % (k, i)
        els.append(E(id_, k, (0, y, 1000, y + 300)))
        els += [T("%s.label-%d" % (id_, j), (10, y + 10 + 10 * j, 60, y + 20 + 10 * j), "w", id_) for j in range(n)]
        if k != "site-footer" and False: pass
        y += 300
    return els


def test_show_3_dense_run_and_last_band():
    bad = M.facts_show_3(S(_page([("section", 20), ("section", 30), ("section", 30), ("site-footer", 30)]), h=1200))
    assert bad[0].now == 3 and bad[0].holds is False and len(bad[0].at) == 3
    assert bad[1].holds is False and bad[1].now == 0
    good = M.facts_show_3(S(_page([("section", 20), ("section", 2), ("section", 22), ("section", 2)]) + [E("section-4.button-primary-1", "button-primary", (10, 1000, 100, 1040), "section-4")], h=1200))
    assert good[0].now == 1 and good[0].holds is True and good[1].holds is True and good[1].now == 1
    assert M.facts_show_3(S([E("section-1", "section", (0, 0, 10, 10))])) == []


def test_one_action_reads_in_the_singular_and_the_fix_names_the_picture():
    f = M.facts_show_1(S(hero(1), w=1440, h=900))[0]
    assert f.says == "The hero holds 1 action, 1 of them filled" and f.holds is True and f.at == []
    assert M.RULES["SHOW-2"]["fix"] == "Widen the hero picture"
