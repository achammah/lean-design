"""Tests of engine/rules/consistency.py: the entries are exactly the rules of the subject, each fact function gives the right figures
on a hand-made screen with the fault and on one without it. `limits` is a stand-in."""
import json, re, sys, types
from pathlib import Path
import pytest

STUDIO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDIO))
from engine.tagged import Element, Ink, Screen
from engine.rules import consistency as M

SUBJECT = "cross-surface-consistency"
LIMITS = {
    "XCON-1": {"xconTreatmentsPerRole": 1},
    "XCON-3": {"xconComponentVariantsMax": 4, "typoStepMinApp": 20},
    "XCON-7": {"xconUtilityItems": 5},
    "XCON-8": {"xconFormatsPerDatum": 1},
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


def B(i, **kw): return E("button-%d" % i, "button", (i * 100, 0, i * 100 + 80, 32), **kw)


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


def test_xcon_1_one_role_two_looks():
    bad = S([B(1, fill="#0a5", radius=6), B(2, fill="#0a5", radius=6), B(3, fill="#0a5", radius=0), B(4, fill="#0a5", radius=6, state="disabled")])
    f = M.facts_xcon_1(bad)[0]
    assert f.now == 2 and f.holds is False and f.at == ["button-3"] and "4 buttons" not in f.says and "3 buttons are drawn in 2 ways" in f.says
    good = S([B(1, fill="#0a5", radius=6), B(2, fill="#0a5", radius=6), B(3, fill="#ccc", radius=6, state="active")])
    assert M.facts_xcon_1(good) == []


def test_xcon_2_corner_convention_and_accent():
    bad = S([E("card-1", "card", (0, 0, 10, 10), radius=0), E("card-2", "card", (0, 20, 10, 30), radius=12), E("button-primary-1", "button-primary", (0, 40, 10, 50), radius=4, fill="#00f"),
             E("button-primary-2", "button-primary", (0, 60, 10, 70), radius=4, fill="#f0f")])
    fs = M.facts_xcon_2(bad)
    assert fs[0].holds is False and "square and rounded mixed" in fs[0].says and fs[0].at == ["card-1"]
    assert fs[1].now == 2 and fs[1].holds is False
    good = S([E("card-1", "card", (0, 0, 10, 10), radius=8), E("button-primary-1", "button-primary", (0, 40, 10, 50), radius=8, fill="#00f")])
    fg = M.facts_xcon_2(good)
    assert fg[0].holds is None and fg[1].holds is True


def test_xcon_3_variants_type_steps_and_twin_colours():
    els = [B(i, fill=c, radius=r) for i, (c, r) in enumerate([("#111", 4), ("#222", 6), ("#333", 8), ("#444", 10), ("#555", 12)], 1)]
    els += [T("label-1", (0, 50, 50, 70), "a", size=14), T("label-2", (0, 80, 50, 100), "b", size=16), T("label-3", (0, 110, 50, 130), "c", size=24)]
    fs = M.facts_xcon_3(S(els))
    v = [f for f in fs if "variants" in f.says][0]
    assert v.now == 5 and v.holds is False
    t = [f for f in fs if "type sizes" in f.says][0]
    assert t.now == 14 and t.holds is False and "14 and 16 px" in t.says
    good = S([B(1, fill="#111", radius=4), B(2, fill="#111", radius=4), T("label-1", (0, 50, 50, 70), "a", size=12), T("label-2", (0, 80, 50, 100), "b", size=16), T("label-3", (0, 110, 50, 130), "c", size=24)])
    fg = M.facts_xcon_3(good)
    assert all(f.holds is not False for f in fg) and not any("variants" in f.says for f in fg)
    noise = S([T("label-1", (0, 0, 50, 20), "a", size=14), T("label-2", (0, 30, 50, 50), "b", size=15)])
    assert M.facts_xcon_3(noise) == []        # a step of 1 px is measuring noise
    twins = S([B(1, fill="#1a73e8"), B(2, fill="#1a73ea")])
    assert any("near-twin" in f.says for f in M.facts_xcon_3(twins))


def test_xcon_5_almost_equal():
    bad = S([B(1, radius=6), B(2, radius=8), B(3, radius=6)])
    f = M.facts_xcon_5(bad)[0]
    assert f.holds is False and f.at == ["button-2"] and "6 and 8 px" in f.says
    assert M.facts_xcon_5(S([B(1, radius=6), B(2, radius=6.5)])) == []         # half a pixel is the same
    assert M.facts_xcon_5(S([B(1, radius=4), B(2, radius=16)])) == []          # clearly different
    col = M.facts_xcon_5(S([B(1, fill="#336699"), B(2, fill="#336a99")]))[0]
    assert "nearly the same" in col.says and col.holds is False


def test_xcon_6_wording_of_main_actions():
    bad = S([E("button-primary-1", "button-primary", (0, 0, 80, 30), text="Get started"), E("button-primary-2", "button-primary", (0, 100, 80, 130), text="Start free"),
             E("button-primary-3", "button-primary", (0, 200, 80, 230), text="start free")])
    f = M.facts_xcon_6(bad)[0]
    assert f.now == 2 and f.holds is False and '"Get started", "Start free"' in f.says
    good = S([E("button-primary-1", "button-primary", (0, 0, 80, 30), text="Start free"), E("button-primary-2", "button-primary", (0, 100, 80, 130), text="Start free")])
    assert M.facts_xcon_6(good)[0].holds is True
    assert M.facts_xcon_6(S([E("button-primary-1", "button-primary", (0, 0, 80, 30), text="Start free")])) == []


def test_xcon_7_utilities_in_the_top_bar():
    def bar(n): return [E("top-bar-1", "top-bar", (0, 0, 1000, 56))] + [E("top-bar-1.icon-button-%d" % i, "icon-button", (i * 40, 8, i * 40 + 32, 40), "top-bar-1") for i in range(n)]
    f = M.facts_xcon_7(S(bar(8)))[0]
    assert f.now == 8 and f.holds is False and f.want == (None, 5)
    assert M.facts_xcon_7(S(bar(4)))[0].holds is True


def test_xcon_8_formats_of_dates_and_amounts():
    bad = S([T("label-1", (0, 0, 10, 10), "2026-07-24"), T("label-2", (0, 20, 10, 30), "Jul 24"), T("label-3", (0, 40, 10, 50), "24/07/26"), T("label-4", (0, 60, 10, 70), "$1,200.00"), T("label-5", (0, 80, 10, 90), "1.200 EUR")])
    fs = M.facts_xcon_8(bad)
    d = [f for f in fs if "of dates" in f.says][0]
    m = [f for f in fs if "of amounts" in f.says][0]
    assert d.now == 3 and d.holds is False and m.now == 2 and m.holds is False
    good = S([T("label-1", (0, 0, 10, 10), "2026-07-24"), T("label-2", (0, 20, 10, 30), "2026-08-01"), T("label-4", (0, 60, 10, 70), "$1,200.00")])
    assert all(f.holds for f in M.facts_xcon_8(good))
    assert M.facts_xcon_8(S([T("label-1", (0, 0, 10, 10), "Overdue")])) == []


def test_one_utility_reads_in_the_singular_and_names_no_one():
    f = M.facts_xcon_7(S([E("top-bar-1", "top-bar", (0, 0, 1000, 56)), E("top-bar-1.icon-button-1", "icon-button", (0, 8, 32, 40), "top-bar-1")]))[0]
    assert f.says == "The top bar holds 1 utility" and f.holds is True and f.at == []
