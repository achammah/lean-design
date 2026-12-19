from engine.rules import depth as D
from engine.tagged import Element, Ink, Screen


def B(id, kind, box, text="", level="molecule", parent="", **kw):
    ink = Ink(size=14, weight=kw.pop("weight", 400), colour="#222222", ground="#ffffff", contrast=12.0) if text else None
    return Element(id=id, kind=kind, name=kind, level="atom" if text else level, box=box, parent=parent, text=text, ink=ink, **kw)


def S(*els, w=1000, h=800):
    return Screen(width=w, height=h, elements=list(els))


def holds(f):
    return [x.holds for x in f]


def test_depth_1():
    bad = S(B("a", "button", (0, 0, 80, 30), "A", shadow=True), B("b", "button", (100, 0, 180, 30), "B"), B("c", "card", (0, 100, 200, 200)))
    f = D.facts_depth_1(bad)
    assert [x.holds for x in f] == [None, None, False] and f[0].says == "Buttons with a shadow: 1 of 2" and "button" in f[2].says
    assert holds(D.facts_depth_1(S(B("a", "button", (0, 0, 80, 30), "A", shadow=True), B("b", "button", (100, 0, 180, 30), "B", shadow=True)))) == [None]
    assert D.facts_depth_1(S(B("x", "body", (0, 0, 10, 10)))) == []


def test_depth_2():
    f = D.facts_depth_2(S(B("dialog-1", "dialog", (200, 100, 600, 400), level="organism"), B("btn", "button", (0, 0, 80, 30), "A", shadow=True)))
    assert holds(f) == [False, None] and f[0].now == 1
    assert holds(D.facts_depth_2(S(B("dialog-1", "dialog", (200, 100, 600, 400), level="organism", shadow=True)))) == [True]


def test_depth_3():
    flush = S(B("card-1", "card", (0, 0, 300, 200)), B("t", "body", (500, 0, 560, 14), "x"))
    f = D.facts_depth_3(flush)
    assert holds(f) == [False, True, True] and f[0].now == 1
    two = S(B("card-1", "card", (0, 0, 300, 200), border="#ddd 1px", shadow=True), B("card-2", "card", (0, 300, 300, 500), fill="#f2f2f2"))
    f = D.facts_depth_3(two)
    assert holds(f) == [True, False, False] and f[1].now == 1 and f[2].now == 3
    one = S(B("card-1", "card", (0, 0, 300, 200), border="#ddd 1px"), B("card-2", "card", (0, 300, 300, 500), border="#ddd 1px"))
    assert holds(D.facts_depth_3(one)) == [True, True, True]
    avatars = S(B("g", "avatar-group", (0, 0, 80, 40), level="organism"), B("g.a", "avatar", (0, 0, 40, 40), level="atom", parent="g"),
                B("g.b", "avatar", (30, 0, 70, 40), level="atom", parent="g"))
    f = D.facts_depth_3(avatars)
    assert f[-1].holds is False and f[-1].now == 2
    ringed = S(B("g", "avatar-group", (0, 0, 80, 40), level="organism"), B("g.a", "avatar", (0, 0, 40, 40), level="atom", parent="g", border="#fff 4px"),
               B("g.b", "avatar", (30, 0, 70, 40), level="atom", parent="g", border="#fff 4px"))
    assert D.facts_depth_3(ringed)[-1].holds is True


def test_depth_4():
    same = S(B("b", "button", (0, 0, 80, 30), "Go"), B("i", "input", (0, 50, 200, 80), "Name"))
    f = D.facts_depth_4(same)
    assert f[0].holds is False and f[0].now == 1 and "button and input" in f[0].says
    diff = S(B("b", "button", (0, 0, 80, 30), "Go", fill="#2255cc"), B("i", "input", (0, 50, 200, 80), "Name", border="#cccccc 1px"))
    assert holds(D.facts_depth_4(diff)) == [True]
    assert D.facts_depth_4(S(B("b", "button", (0, 0, 80, 30), "Go"))) == []


def test_depth_5():
    bare = S(B("dialog-1", "dialog", (300, 200, 700, 500), level="organism"), B("menu-1", "menu", (650, 150, 750, 250), level="organism"))
    f = D.facts_depth_5(bare)
    assert holds(f) == [False, False, False] and f[1].now == 2
    good = S(B("scrim", "scrim", (0, 0, 1000, 800), level="organism", fill="#000000"), B("dialog-1", "dialog", (300, 200, 700, 500), level="organism", shadow=True))
    assert holds(D.facts_depth_5(good)) == [True, True, True]
    assert D.facts_depth_5(S(B("a", "card", (0, 0, 10, 10)))) == []


def test_a_side_menu_that_stands_in_a_column_is_no_floating_layer():
    side = S(B("side-nav-1", "side-nav", (0, 0, 200, 800), level="organism"), B("menu-1", "menu", (10, 100, 190, 400), level="organism"))
    assert D.facts_depth_5(side) == [] and D.facts_depth_2(side) == []
