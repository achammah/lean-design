from engine.rules import locale_rules as L
from engine.tagged import Element, Ink, Screen


def T(id, kind="body", box=(0, 0, 100, 14), text="x", align="", **kw):
    return Element(id=id, kind=kind, name=kind, level="atom", box=box, text=text, ink=Ink(size=14, colour="#222222", contrast=12, align=align), **kw)


def S(*els, w=1000):
    return Screen(width=w, height=800, elements=list(els))


def holds(f):
    return [x.holds for x in f]


def test_loc_1():
    bad = S(T("a", text="Total 1,234.50"), T("b", text="Total 1.234,50", box=(0, 20, 100, 34)), T("c", text="1 items", box=(0, 40, 100, 54)),
            T("d", text="Total ١٢ and 12", box=(0, 60, 100, 74)), T("e", text="2024-03-05", box=(0, 80, 100, 94)), T("f", text="5 Mar", box=(0, 100, 100, 114)))
    f = L.facts_loc_1(bad)
    assert holds(f) == [False, False, False, False]
    good = S(T("a", text="Total 1,234.50"), T("b", text="1 element", box=(0, 20, 100, 34)))
    assert holds(L.facts_loc_1(good)) == [True, True, True]


def test_loc_2():
    ar = "مرحبا بكم في التطبيق"
    bad = S(T("a", text=ar, align="left", box=(10, 0, 200, 14)), Element(id="nav", kind="side-nav", name="n", level="organism", box=(0, 0, 200, 800)),
            Element(id="lg", kind="logo", name="l", level="atom", box=(10, 10, 60, 40)))
    f = L.facts_loc_2(bad)
    assert holds(f) == [None, False, False, False]
    good = S(T("a", text=ar, align="right", box=(700, 0, 990, 14)), Element(id="nav", kind="side-nav", name="n", level="organism", box=(800, 0, 1000, 800)),
             Element(id="lg", kind="logo", name="l", level="atom", box=(940, 10, 990, 40)))
    assert holds(L.facts_loc_2(good)) == [None, True, True, True]
    assert L.facts_loc_2(S(T("a", text="Hello world"))) == []


def test_loc_3():
    ja = "こんにちは,世界"
    ko = "안녕하세요。"
    ar = "مرحبا, بكم"
    he = "צה\"ל"
    bad = S(T("a", text=ja), T("b", text=ko, box=(0, 20, 100, 34)), T("c", text=ar, box=(0, 40, 100, 54)), T("d", text=he, box=(0, 60, 100, 74)))
    f = L.facts_loc_3(bad)
    assert holds(f) == [False] * 4 and [x.now for x in f] == [1, 1, 1, 1]
    good = S(T("a", text="こんにちは、世界"), T("c", text="مرحبا، بكم", box=(0, 40, 100, 54)))
    assert holds(L.facts_loc_3(good)) == [True, True]
    assert L.facts_loc_3(S(T("a", text="Hello"))) == []
