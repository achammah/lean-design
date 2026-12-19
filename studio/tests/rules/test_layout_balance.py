"""Tests of engine/rules/layout_balance.py: the entries are exactly the rules of the subject, each fact function gives the right figures on a hand-made
screen with the fault and on one without it. `limits` is a stand-in here (the real module is the engine's)."""
import json, re, sys, types
from pathlib import Path
import pytest

STUDIO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STUDIO))
from engine.tagged import Element, Ink, Screen
from engine.rules import layout_balance as M

SUBJECT = "layout-balance-composition"
LIMITS = {
    "LAY-1": {"layRegionWeightRatioMax": 2, "layTileFillMin": 60},
    "LAY-4": {"layNaturalWidth": (400, 600), "layShellWidth": (1440, 1600), "layStretchViewport": 1400, "layLineLength": (45, 75)},
    "LAY-5": {"layGridEdgeValues": (4, 6), "layLabelEdgeSpread": 1, "layTilesPerRow": (3, 4), "layTileHeightSpread": 2},
    "LAY-9": {"layOverlapMax": 0},
    "LAY-11": {"layPeerCardGridMin": 3},
    "LAY-12": {"layEdgeBleedMin": 24},
    "LAY-15": {"layoutTabletColumns": 2},
    "LAY-16": {"layHeaderTopShare": 33.3},
    "LAY-19": {"layToolbarTopShare": 33.3},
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
    return Element(id=id_, kind=kind, name=kind.title(), level=LEVEL.get(kind, "atom"), box=tuple(box), parent=parent, **kw)


def T(id_, box, text, parent="", size=14, lines=1, **kw):
    return E(id_, "label", box, parent, text=text, ink=Ink(size=size, lines=lines), **kw)


def S(els, w=1000, h=600, **kw): return Screen(width=w, height=h, elements=els, **kw)


def block(id_, kind, box, n, parent=""):
    """A part with n text atoms of 100 x 20 px inside."""
    x, y = box[0] + 10, box[1] + 10
    return [E(id_, kind, box, parent)] + [T("%s.label-%d" % (id_, i + 1), (x, y + 30 * i, x + 100, y + 30 * i + 20), "w%d" % i, id_) for i in range(n)]


def holds(fs): return [f.holds for f in fs]


# ---- the entries ---------------------------------------------------------------------------------------------
def test_entries_are_exactly_the_rules_of_the_subject():
    ids = re.findall(r"^### ([A-Z]+-\d+)", (STUDIO.parent / "rules" / (SUBJECT + ".md")).read_text(), re.M)
    assert len(ids) == 19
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


def test_stays_quiet_without_limits(monkeypatch):
    mod = types.ModuleType("engine.limits"); mod.limits = lambda rid: {}
    monkeypatch.setitem(sys.modules, "engine.limits", mod)
    fs = M.facts_lay_1(S(block("section-1", "section", (0, 0, 400, 300), 6) + block("section-2", "section", (500, 0, 900, 300), 1)))
    assert fs and fs[0].limit == "" and fs[0].holds is None


# ---- LAY-1 ---------------------------------------------------------------------------------------------------
def test_lay_1_lopsided_and_even():
    bad = S(block("section-1", "section", (0, 0, 480, 300), 6) + block("section-2", "section", (520, 0, 1000, 300), 1))
    f = M.facts_lay_1(bad)[0]
    assert f.now == 6.0 and f.holds is False and f.unit == "x" and f.want == (None, 2)
    assert "left half is 6 times" in f.says and "section-1" in f.at
    good = S(block("section-1", "section", (0, 0, 480, 300), 4) + block("section-2", "section", (520, 0, 1000, 300), 4))
    assert M.facts_lay_1(good)[0].holds is True


def test_lay_1_tiles_of_one_row():
    def row(counts):
        els = []
        for i, n in enumerate(counts):
            els += block("card-%d" % (i + 1), "card", (i * 200, 0, i * 200 + 190, 200), n); els[-n - 1].like = "card-1.tile"
        return els
    bad = [f for f in M.facts_lay_1(S(row([5, 5, 1]))) if "tiles" in f.says][0]
    assert bad.now == 20 and bad.holds is False and bad.at[0] == "card-3"
    ok = [f for f in M.facts_lay_1(S(row([5, 4, 4]))) if "tiles" in f.says][0]
    assert ok.holds is True and ok.now == 80


# ---- LAY-2 ---------------------------------------------------------------------------------------------------
def test_lay_2_centred_blocks_and_halves():
    cen = S([E("section-1", "section", (300, 0, 700, 100)), E("section-2", "section", (200, 120, 800, 220)), E("section-3", "section", (350, 240, 650, 300))])
    f = M.facts_lay_2(cen)[0]
    assert f.now == 3 and "3 of 3" in f.says
    left = S([E("section-1", "section", (0, 0, 300, 100)), E("section-2", "section", (0, 120, 400, 220))])
    assert M.facts_lay_2(left)[0].now == 0


# ---- LAY-3 ---------------------------------------------------------------------------------------------------
def test_lay_3_distance_to_thirds_and_centre():
    mid = S([T("value-1", (400, 250, 600, 350), "9", size=60), T("label-2", (0, 0, 50, 10), "x", size=12)])
    f = M.facts_lay_3(mid)[0]
    assert f.now == "50% across, 50% down" and "0% from the centre" in f.says and f.at == ["value-1"]
    third = S([T("value-1", (233, 100, 433, 300), "9", size=60)])
    assert "% from a thirds point" in M.facts_lay_3(third)[0].says and M.facts_lay_3(third)[0].now == "33% across, 33% down"


# ---- LAY-4 ---------------------------------------------------------------------------------------------------
def test_lay_4_stretched_form_and_narrow_shell():
    bad = S([E("form-1", "form", (100, 0, 1900, 400))], w=2000, h=600)
    fs = M.facts_lay_4(bad)
    assert fs[0].now == 1800 and fs[0].holds is False and fs[0].want == (None, 600)
    assert fs[1].holds is True        # 1800 of 2000 px is wide enough
    narrow = S([E("section-1", "section", (700, 0, 1300, 400))], w=2560, h=600)
    f = [f for f in M.facts_lay_4(narrow) if "spans" in f.says][0]
    assert f.holds is False and f.now == 600
    good = S([E("form-1", "form", (200, 0, 700, 400))], w=1000, h=600)
    assert M.facts_lay_4(good)[0].holds is True


def test_lay_4_line_length():
    def body(n, lines, kind="body"): return E("text-block-1.body-1", kind, (0, 0, 900, 60), text="x" * n, ink=Ink(size=14, lines=lines))
    f = M.facts_lay_4(S([body(300, 3)]))[-1]
    assert f.now == 100 and f.holds is False and f.want == (None, 75)
    assert M.facts_lay_4(S([body(180, 3)]))[-1].holds is True
    assert not any("running text" in x.says for x in M.facts_lay_4(S([body(20, 2, "button")])))     # a button that wraps is no text
    assert M.facts_lay_4(S([body(40, 2)]))[-1].holds is True                                         # a short line is no fault


# ---- LAY-5 ---------------------------------------------------------------------------------------------------
def test_lay_5_edges():
    bad = S([E("card-%d" % i, "card", (x, 0, x + 50, 50)) for i, x in enumerate([10, 40, 71, 105, 137, 160, 200], 1)])
    f = M.facts_lay_5(bad)[0]
    assert f.now == 7 and f.holds is False
    good = S([E("card-%d" % i, "card", (x, 0, x + 50, 50)) for i, x in enumerate([10, 10, 10, 200, 200, 400], 1)])
    assert M.facts_lay_5(good)[0].holds is True and M.facts_lay_5(good)[0].now == 3


def test_lay_5_label_edges_and_tiles():
    def rows(xs):
        els = []
        for i, x in enumerate(xs):
            els += [E("list-item-%d" % (i + 1), "list-item", (0, i * 40, 300, i * 40 + 36), like="list-1.item"), T("list-item-%d.label-1" % (i + 1), (x, i * 40, x + 80, i * 40 + 20), "a", "list-item-%d" % (i + 1))]
        return els
    bad = [f for f in M.facts_lay_5(S(rows([30, 30, 52, 30, 44]))) if "Labels" in f.says][0]
    assert bad.now == 22 and bad.holds is False
    ok = [f for f in M.facts_lay_5(S(rows([30, 30, 30.5, 30, 30]))) if "Labels" in f.says][0]
    assert ok.holds is True       # half a pixel is measuring noise


def test_lay_5_tiles_height_and_lone_last_tile():
    tiles = [E("card-1", "card", (0, 0, 100, 100), like="s"), E("card-2", "card", (110, 0, 210, 100), like="s"), E("card-3", "card", (220, 0, 320, 160), like="s"),
             E("card-4", "card", (0, 200, 100, 300), like="s")]
    fs = M.facts_lay_5(S(tiles))
    h = [f for f in fs if "Heights" in f.says][0]
    assert h.now == 60 and h.holds is False
    assert any("last row holds one tile" in f.says for f in fs)
    even = [E("card-%d" % i, "card", ((i - 1) * 110, 0, (i - 1) * 110 + 100, 100 + (1 if i == 2 else 0)), like="s") for i in (1, 2, 3, 4)]
    fs2 = M.facts_lay_5(S(even, w=1000))
    assert [f for f in fs2 if "Heights" in f.says][0].holds is True and not any("last row" in f.says for f in fs2)


# ---- LAY-7 ---------------------------------------------------------------------------------------------------
def test_lay_7_mass_and_zones():
    mass = S(block("section-1", "section", (0, 0, 1000, 600), 10))
    fs = M.facts_lay_7(mass)
    assert fs[0].now == 1 and "10 items" in fs[1].says
    zones = S([E("section-1", "section", (0, 0, 500, 600)), E("section-1.card-1", "card", (10, 10, 400, 100), "section-1"), E("section-2", "section", (500, 0, 1000, 600))])
    assert len(M.facts_lay_7(zones)) == 1


# ---- LAY-8 ---------------------------------------------------------------------------------------------------
def test_lay_8_cards_that_melt_into_the_page():
    bad = S([E("card-1", "card", (0, 0, 100, 100)), E("card-2", "card", (110, 0, 210, 100), fill="#fafafa"), E("section-1", "section", (0, 0, 500, 500), fill="#ffffff")])
    bad.elements[1].parent = "section-1"
    fs = M.facts_lay_8(bad)
    assert fs[0].now == 1 and "1 of 2" in fs[0].says
    assert abs(fs[1].now - 1.04) < 0.01
    good = S([E("card-1", "card", (0, 0, 100, 100), border="#ddd 1px"), E("card-2", "card", (110, 0, 210, 100), shadow=True)])
    assert M.facts_lay_8(good)[0].now == 0


# ---- LAY-9 ---------------------------------------------------------------------------------------------------
def test_lay_9_overlaps_and_overflow():
    bad = S([T("label-1", (0, 0, 100, 20), "Name"), T("label-2", (80, 5, 180, 25), "Badge"), T("label-3", (950, 0, 1060, 20), "wide")])
    fs = M.facts_lay_9(bad)
    assert fs[0].now == 1 and fs[0].holds is False and set(fs[0].at) == {"label-1", "label-2"}
    assert fs[1].now == 1 and fs[1].holds is False
    good = S([T("label-1", (0, 0, 100, 20), "Name"), T("label-2", (101, 0, 180, 20), "Badge")])
    assert all(f.holds for f in M.facts_lay_9(good))


# ---- LAY-11 ---------------------------------------------------------------------------------------------------
def _cards(figure):
    els = []
    for i in range(1, 4):
        c = "card-%d" % i
        els += [E(c, "card", ((i - 1) * 120, 100, (i - 1) * 120 + 100, 200), like="card-1.c"), E(c + ".icon-1", "icon", ((i - 1) * 120, 100, (i - 1) * 120 + 20, 120), c),
                T(c + ".title-1", ((i - 1) * 120, 130, (i - 1) * 120 + 90, 150), "Items", c)]
        if figure: els.append(E(c + ".plot-spark-1", "plot-spark", ((i - 1) * 120, 160, (i - 1) * 120 + 90, 190), c))
    return els


def test_lay_11_template_cards_and_cards_with_figures():
    f = M.facts_lay_11(S(_cards(False)))[0]
    assert f.now == 3 and "3 like cards of one size; 0 show a figure, 3 are icon" in f.says
    g = M.facts_lay_11(S(_cards(True)))[0]
    assert g.now == 0 and "3 show a figure" in g.says
    centred = S(_cards(False) + [E("title-1", "title", (300, 20, 700, 60))])
    assert any("centred heading" in x.says for x in M.facts_lay_11(centred))


# ---- LAY-12 ---------------------------------------------------------------------------------------------------
def test_lay_12_picture_over_its_frame():
    bad = S([E("card-1", "card", (0, 0, 300, 200)), E("card-1.image-1", "image", (-6, 20, 294, 180), "card-1")])
    f = M.facts_lay_12(bad)[0]
    assert f.now == -6 and f.holds is False and "overhangs its frame by 6 px" in f.says
    right = S([E("card-1", "card", (0, 0, 300, 200)), E("card-1.image-1", "image", (24, 24, 276, 176), "card-1")])
    assert M.facts_lay_12(right)[0].holds is True
    cut = S([E("card-1", "card", (0, 0, 300, 200)), E("card-1.image-1", "image", (-80, 24, 276, 176), "card-1")])
    assert M.facts_lay_12(cut)[0].holds is True


# ---- LAY-13 ---------------------------------------------------------------------------------------------------
def test_lay_13_phone_bars():
    phone = S([E("bottom-nav-1", "bottom-nav", (0, 760, 390, 844)), E("top-bar-1", "top-bar", (0, 47, 390, 100))], w=390, h=844, device="phone")
    fs = M.facts_lay_13(phone)
    assert fs[0].now == 0 and fs[1].now == 47
    assert M.facts_lay_13(S([E("bottom-nav-1", "bottom-nav", (0, 760, 390, 844))], w=390, h=844)) == []


# ---- LAY-14 ---------------------------------------------------------------------------------------------------
def test_lay_14_cut_and_overflowing_chips():
    bad = S([E("card-1", "card", (0, 0, 200, 50)), E("card-1.tag-1", "tag", (150, 10, 230, 30), "card-1", text="Overdue acco…"), E("card-1.tag-2", "tag", (10, 10, 60, 30), "card-1", text="Paid")])
    fs = M.facts_lay_14(bad)
    assert fs[0].now == 1 and fs[0].holds is False and fs[1].now == 1 and fs[1].at == ["card-1.tag-1"]
    good = S([E("card-1", "card", (0, 0, 200, 50)), E("card-1.tag-1", "tag", (10, 10, 60, 30), "card-1", text="Paid")])
    assert all(f.holds for f in M.facts_lay_14(good))


# ---- LAY-15 ---------------------------------------------------------------------------------------------------
def test_lay_15_columns_on_a_tablet():
    one = S([E("list-1", "list", (0, 0, 800, 900))], w=820, h=1180, device="tablet")
    f = M.facts_lay_15(one)[0]
    assert f.now == 1 and f.holds is False
    two = S([E("list-1", "list", (0, 0, 300, 900)), E("record-header-1", "record-header", (310, 0, 820, 900))], w=820, h=1180, device="tablet")
    assert M.facts_lay_15(two)[0].now == 2 and M.facts_lay_15(two)[0].holds is True
    assert M.facts_lay_15(S([E("list-1", "list", (0, 0, 800, 900))])) == []


# ---- LAY-16 .. 19 --------------------------------------------------------------------------------------------
def test_lay_16_header_position():
    low = S([E("page-header-1", "page-header", (0, 400, 1000, 480))])
    f = M.facts_lay_16(low)[0]
    assert f.now == 67 and f.holds is False
    assert M.facts_lay_16(S([E("page-header-1", "page-header", (0, 60, 1000, 140))]))[0].holds is True


def test_lay_17_footer_is_last():
    bad = S([E("site-footer-1", "site-footer", (0, 300, 1000, 400)), E("section-2", "section", (0, 420, 1000, 600))])
    f = M.facts_lay_17(bad)[0]
    assert f.now == 1 and f.holds is False and f.at == ["section-2"]
    good = S([E("section-2", "section", (0, 0, 1000, 300)), E("site-footer-1", "site-footer", (0, 300, 1000, 600)), T("site-footer-1.label-1", (10, 500, 90, 520), "x", "site-footer-1")])
    assert M.facts_lay_17(good)[0].holds is True


def test_lay_18_status_strip():
    good = S([E("status-bar-1", "status-bar", (0, 0, 390, 47)), T("status-bar-1.time-1", (20, 15, 60, 30), "9:41", "status-bar-1"), E("status-bar-1.icon-1", "icon", (330, 15, 370, 30), "status-bar-1")], w=390, h=844, device="phone")
    f = M.facts_lay_18(good)[0]
    assert "time at the left, signs at the right" in f.says and f.now == 0
    bad = S([E("status-bar-1", "status-bar", (0, 0, 390, 47)), T("status-bar-1.time-1", (180, 15, 220, 30), "9:41", "status-bar-1"), E("status-bar-1.icon-1", "icon", (20, 15, 60, 30), "status-bar-1")], w=390, h=844)
    assert "other places" in M.facts_lay_18(bad)[0].says


def test_lay_19_toolbar_position():
    low = S([E("toolbar-1", "toolbar", (0, 300, 1000, 340))])
    assert M.facts_lay_19(low)[0].holds is False
    assert M.facts_lay_19(S([E("toolbar-1", "toolbar", (0, 50, 1000, 90))]))[0].holds is True


def test_lay_5_three_tiles_in_a_row_is_no_fault_and_none_reads_as_none():
    two = S([E("card-%d" % i, "card", ((i - 1) * 110, 0, (i - 1) * 110 + 100, 100), like="s") for i in (1, 2, 3)])
    f = [f for f in M.facts_lay_5(two) if "in a row" in f.says][0]
    assert f.holds is True and f.limit == "at most 4" and f.at == []
    lap = M.facts_lay_9(S([T("label-1", (0, 0, 100, 20), "a"), T("label-2", (80, 5, 180, 25), "b")]))[0]
    assert lap.limit == "none"
    assert M.facts_lay_9(S([T("label-1", (0, 0, 100, 20), "a")]))[0].at == []         # a kept limit names no one
