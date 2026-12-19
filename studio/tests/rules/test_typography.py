"""Typography rules, plus the one test that the 8 subject files of this group hold exactly the rules of their subjects."""
import re
import sys
import types
from pathlib import Path

import pytest

from engine.rules import copy_words, depth, grouping, hierarchy, locale_rules, spacing, tables, typography
from engine.tagged import Element, Ink, Screen

RULES_DIR = Path(__file__).resolve().parents[3] / "rules"
SUBJECTS = {"typography-systems": typography, "hierarchy-and-focal-order": hierarchy, "copy-and-language": copy_words,
            "language-and-locale": locale_rules, "spacing-systems": spacing, "gestalt-grouping": grouping,
            "tables-and-lists": tables, "depth-shadow-light": depth}
MODULES = list(SUBJECTS.values())


def T(id, kind, box, text="x", size=14, weight=400, colour="#222222", contrast=12.0, lines=1, leading=0, align="left",
      parent="", like="", **kw):
    ink = Ink(size=size, weight=weight, colour=colour, ground="#ffffff", contrast=contrast, lines=lines, leading=leading, align=align)
    return Element(id=id, kind=kind, name=kind, level="atom", box=box, parent=parent, like=like, text=text, ink=ink, **kw)


def S(*els, w=1000, h=800, device="desktop"):
    return Screen(width=w, height=h, device=device, elements=list(els))


def says(facts):
    return [f.says for f in facts]


# ---------------------------------------------------------------- the entries are exactly the rules of the subjects
@pytest.mark.parametrize("subject", sorted(SUBJECTS))
def test_entries_are_exactly_the_rules_of_the_subject(subject):
    ids = re.findall(r"^### ([A-Z0-9]+-\d+) ", (RULES_DIR / ("%s.md" % subject)).read_text(), re.M)
    assert ids and set(SUBJECTS[subject].RULES) == set(ids)
    assert len(SUBJECTS[subject].RULES) == len(ids)


def test_sixty_one_rules_and_no_rule_in_two_files():
    all_ids = [i for m in MODULES for i in m.RULES]
    assert len(all_ids) == 61 and len(set(all_ids)) == 61


def test_every_entry_follows_the_contract():
    for m in MODULES:
        for rid, e in m.RULES.items():
            assert set(e) == {"seen", "about", "ask", "facts", "fix", "kept", "say"}, rid
            assert isinstance(e["about"], tuple), rid
            if e["seen"] == "still":
                assert e["ask"] and (e["facts"] is None or callable(e["facts"])), rid
                assert 0 < len(e["fix"]) <= 70 and 0 < len(e["kept"]) <= 60, rid
                keys = [a["key"] for a in e["ask"]]
                assert len(keys) == len(set(keys)), rid
                for a in e["ask"]:
                    for part in ("q", "yes", "no"):
                        text = a[part]
                        assert 0 < len(text) <= 220, (rid, part)
                        assert not re.search(r"\b[A-Z]{2,6}-\d+\b", text), (rid, part)       # no rule id
                        assert part != "q" or not re.search(r"\d", text), (rid, part)       # no typed limit in a question
                        assert "—" not in text and "–" not in text, (rid, part)
                    assert a["q"].rstrip().endswith("?"), rid
                assert "—" not in e["fix"] + e["kept"]
            else:
                assert 3 <= len(e["seen"].split()) <= 8 and "?" not in e["seen"], rid
                assert e["ask"] == [] and e["facts"] is None, rid


def test_every_facts_function_is_quiet_on_an_empty_screen():
    empty = Screen(width=1000, height=800)
    for m in MODULES:
        for rid, e in m.RULES.items():
            if e["facts"]:
                assert e["facts"](empty) == [], rid


def test_every_fact_names_at_most_90_characters_and_12_places(monkeypatch):
    big = S(*[T("t.%d" % i, "label", (0, i * 20, 80, i * 20 + 14), "Name: value", size=10 + i % 3, lines=2, leading=14) for i in range(40)])
    for m in MODULES:
        for rid, e in m.RULES.items():
            if e["facts"]:
                for f in e["facts"](big):
                    assert len(f.says) <= 90 and len(f.at) <= 12, (rid, f.says)


def test_a_limit_comes_from_the_limits_module_when_it_has_one(monkeypatch):
    fake = types.ModuleType("engine.limits")
    fake.limits = lambda rule_id: {"typoTextFloor": (20.0, None)}
    monkeypatch.setitem(sys.modules, "engine.limits", fake)
    f = typography.facts_type_5(S(T("a", "label", (0, 0, 50, 14), size=18)))
    assert f[0].holds is False and "20" in f[0].limit
    monkeypatch.delitem(sys.modules, "engine.limits")
    fake.limits = lambda rule_id: (_ for _ in ()).throw(KeyError(rule_id))
    monkeypatch.setitem(sys.modules, "engine.limits", fake)
    assert typography.facts_type_5(S(T("a", "label", (0, 0, 50, 14), size=18)))[0].limit == "at least 12 px"    # the stand-in holds


# ---------------------------------------------------------------- TYPE-1
def test_type_1_fault_and_clean():
    sizes = [10, 14, 20, 21.5, 28, 40, 56, 72]
    bad = S(*[T("t%d" % i, "label", (0, i * 30, 50, i * 30 + 20), size=z, weight=700 if i == 7 else 400) for i, z in enumerate(sizes)])
    f = typography.facts_type_1(bad)
    assert [x.holds for x in f] == [False, False, False, False]
    assert f[0].now == 8 and f[1].now == 10 and f[1].at[0] == "t0" and "21.5" in f[2].says
    good = S(*[T("t%d" % i, "label", (0, i * 30, 50, i * 30 + 20), size=z, weight=600 if i == 4 else 400) for i, z in enumerate([12, 14, 18, 24, 32])])
    assert [x.holds for x in typography.facts_type_1(good)] == [True] * 4


def test_type_1_one_pixel_is_no_fault():
    s = S(T("a", "label", (0, 0, 50, 20), size=14), T("b", "label", (0, 30, 50, 50), size=15), T("c", "label", (0, 60, 50, 80), size=13.4))
    f = typography.facts_type_1(s)
    assert f[0].now == 1 and f[2].holds is True


# ---------------------------------------------------------------- TYPE-2
def test_type_2_fault_and_clean():
    bad = S(T("body", "body", (0, 0, 300, 60), "w" * 180, size=14, lines=3, leading=16),
            T("head", "title", (0, 100, 300, 190), "h" * 30, size=40, lines=2, leading=60),
            T("wide", "body", (0, 300, 900, 360), "w" * 300, size=14, lines=2, leading=21))
    f = typography.facts_type_2(bad)
    assert [x.holds for x in f] == [False, False, False] and f[0].at[0] == "body" and f[2].at == ["wide"]
    good = S(T("body", "body", (0, 0, 300, 60), "w" * 180, size=14, lines=3, leading=22),
             T("head", "title", (0, 100, 300, 190), "h" * 30, size=40, lines=2, leading=44),
             T("wide", "body", (0, 300, 900, 360), "w" * 300, size=14, lines=2, leading=26))
    assert [x.holds for x in typography.facts_type_2(good)] == [True] * 3


# ---------------------------------------------------------------- TYPE-3
def column(xs_right, left=None):
    out = []
    for i, r in enumerate(xs_right):
        l = left if left is not None else r - 40 - i * 3
        out.append(T("tab.n%d" % i, "value", (l, i * 30, r, i * 30 + 14), "%d,00" % (100 + i), like="col"))
    return out


def test_type_3_figures_centred_blocks_baseline_and_label():
    bad = S(*column([200, 190, 200, 195], left=100),
            T("c", "body", (0, 400, 300, 500), "x" * 200, lines=5, align="centre"),
            T("big", "title", (0, 600, 100, 636), size=30, parent="row"), T("small", "caption", (110, 611, 170, 625), size=12, parent="row"),
            Element(id="b", kind="button", name="b", level="atom", box=(0, 700, 100, 740)),
            T("lab", "label", (20, 720, 80, 734), parent="b"))
    f = typography.facts_type_3(bad)
    assert [x.holds for x in f] == [False, False, False, False]
    assert "5 lines" in f[0].says and "up to 10 px" in f[1].says and f[2].at == ["small"] and f[3].now == 7
    good = S(*column([200, 200, 200, 200]), T("c", "body", (0, 400, 300, 440), "x" * 100, lines=2, align="centre"),
             T("big", "title", (0, 600, 100, 636), size=30, parent="row"), T("small", "caption", (110, 619, 170, 636), size=12, parent="row"),
             Element(id="b", kind="button", name="b", level="atom", box=(0, 700, 100, 740)),
             T("lab", "label", (20, 713, 80, 727), parent="b"))
    assert [x.holds for x in typography.facts_type_3(good)] == [True] * 4


# ---------------------------------------------------------------- TYPE-4 to TYPE-8
def test_type_4():
    bad = typography.facts_type_4(S(T("p", "body", (0, 0, 900, 40), "w" * 260, lines=2)))
    assert bad[0].holds is False and bad[0].now == 130 and bad[0].want == (45, 75)
    assert typography.facts_type_4(S(T("p", "body", (0, 0, 500, 40), "w" * 120, lines=2)))[0].holds is True
    table = S(Element(id="table-1", kind="table", name="t", level="organism", box=(0, 0, 900, 90)),
              T("table-1.p", "body", (0, 0, 900, 40), "w" * 260, lines=2, parent="table-1"))
    assert typography.facts_type_4(table) == []          # a table row is no paragraph


def test_type_5():
    bad = S(T("a", "body", (0, 0, 300, 60), "w" * 200, size=14, contrast=2.5, lines=3, leading=20),
            T("m", "caption", (0, 80, 50, 92), size=10, contrast=2.5))
    f = typography.facts_type_5(bad)
    assert [x.holds for x in f] == [False, False, False]
    assert f[0].now == 10 and f[1].now == 2.5 and f[2].now == 14
    assert typography.facts_type_5(S(T("m", "caption", (0, 80, 50, 92), size=11)))[0].holds is True    # 1 px is no fault
    good = S(T("a", "body", (0, 0, 300, 60), "w" * 200, size=17, contrast=9, lines=3, leading=26), T("m", "caption", (0, 80, 50, 92), size=12, contrast=7))
    assert all(x.holds for x in typography.facts_type_5(good))


def test_type_6():
    loud = S(*[T("l%d" % i, "link", (0, i * 20, 80, i * 20 + 14), colour="#0000ee") for i in range(5)])
    quiet = S(*[T("l%d" % i, "link", (0, i * 20, 80, i * 20 + 14), colour="#222222") for i in range(5)])
    assert typography.facts_type_6(loud)[0].holds is False and typography.facts_type_6(loud)[0].now == 5
    assert typography.facts_type_6(quiet)[0].holds is True


def test_type_7_and_8():
    f = typography.facts_type_7(S(T("p", "body", (0, 0, 300, 60), "One two three four five six seven eight. Nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen.", lines=3)))
    assert f[0].says == "Words per sentence: 9 on average, 10 at the longest" and f[0].now == 10 and f[0].holds is None
    one = typography.facts_type_8(S(T("a", "label", (0, 0, 50, 14)), T("b", "title", (0, 30, 50, 44))))
    two = typography.facts_type_8(S(T("a", "label", (0, 0, 50, 14)), T("b", "title", (0, 30, 50, 44), weight=600)))
    assert one[0].holds is False and two[0].holds is True


def test_two_greys_that_a_pixel_measure_cannot_part_are_one():
    assert typography.tone_eq("#e7e7e7 1px", "#e8e8e8 1px") and typography.tone_eq("", "")
    assert not typography.tone_eq("#dddddd 1px", "#dddddd 2px") and not typography.tone_eq("#dddddd", "")
    assert not typography.tone_eq("#ffffff", "#c0c0c0")
    assert [len(g) for g in typography.cluster_by(["#e7e7e7", "#e8e8e8", "#101010"], typography.tone_eq)] == [2, 1]
