from engine.rules import hierarchy as H
from engine.tagged import Element, Ink, Screen


def T(id, kind, box, text="x", size=14, weight=400, colour="#222222", contrast=12.0, lines=1, parent="", like="", **kw):
    ink = Ink(size=size, weight=weight, colour=colour, ground="#ffffff", contrast=contrast, lines=lines)
    return Element(id=id, kind=kind, name=kind, level="atom", box=box, parent=parent, like=like, text=text, ink=ink, **kw)


def B(id, kind, box, level="molecule", parent="", **kw):
    return Element(id=id, kind=kind, name=kind, level=level, box=box, parent=parent, **kw)


def S(*els, w=1000, h=800):
    return Screen(width=w, height=h, elements=list(els))


def holds(f):
    return [x.holds for x in f]


def body():
    return T("body", "body", (0, 700, 600, 760), "w" * 400, size=14, lines=4)


def test_hier_1():
    bad = S(body(), T("t", "title", (0, 0, 200, 20), size=20), *[T("v%d" % i, "value", (0, 100 + i * 20, 50, 114 + i * 20), "12") for i in range(6)])
    f = H.facts_hier_1(bad)
    assert holds(f) == [False, False] and f[0].now == 1.4 and f[1].now == 6
    good = S(body(), T("t", "title", (0, 0, 200, 40), size=32), T("fig", "value", (0, 50, 200, 120), size=60, weight=600),
             T("v1", "value", (0, 200, 50, 214), "1", weight=400), T("v2", "value", (0, 230, 50, 244), "2", weight=600),
             T("v3", "value", (0, 260, 50, 274), "3", colour="#888888"))
    f = H.facts_hier_1(good)
    assert holds(f) == [True, True, True] and f[0].at == [] and f[1].now == 1


def test_hier_2():
    def card(sizes, weights):
        return S(B("card-1", "card", (0, 0, 300, 200)),
                 *[T("card-1.t%d" % i, "label", (0, i * 40, 100, i * 40 + 20), size=z, weight=w, parent="card-1") for i, (z, w) in enumerate(zip(sizes, weights))])
    f = H.facts_hier_2(card([32, 24, 14], [400, 400, 400]))
    assert holds(f) == [False, True, True] and f[0].now == 2.3 and "all at one weight" in f[0].says
    assert holds(H.facts_hier_2(card([24, 14, 14], [600, 400, 400]))) == [True, True, True]
    assert H.facts_hier_2(S(B("card-1", "card", (0, 0, 10, 10)))) == []


def test_hier_3():
    def nav(a, b):
        return S(T("n.a", "tab", (0, 0, 80, 20), contrast=a, parent="n", state="active"), T("n.b", "tab", (0, 30, 80, 50), contrast=b, parent="n"),
                 T("n.c", "tab", (0, 60, 80, 80), contrast=b, parent="n"))
    bad = H.facts_hier_3(nav(7, 7))
    assert holds(bad) == [False, False] and bad[1].now == 2
    good = H.facts_hier_3(nav(9, 3))
    assert holds(good) == [True, True] and good[0].now == 3
    assert H.facts_hier_3(S(T("a", "tab", (0, 0, 10, 10)))) == []


def test_hier_4():
    bad = S(*[T("c.l%d" % i, "body", (0, i * 20, 150, i * 20 + 14), t, parent="c") for i, t in enumerate(["Name: Ann", "Job title: Dev", "Email: a@b.cd", "Phone: 012"])])
    f = H.facts_hier_4(bad)
    assert holds(f) == [False] and f[0].now == 4
    good = S(T("c.a", "name", (0, 0, 100, 20), "Ann", size=18, weight=600, parent="c"), T("c.b", "label", (0, 30, 100, 44), "Phone", size=12, colour="#777777", parent="c"),
             T("c.c", "value", (0, 50, 100, 70), "012", size=18, weight=600, parent="c"))
    assert holds(H.facts_hier_4(good)) == [True]
    flat = S(T("c.b", "label", (0, 30, 100, 44), "Phone", size=14, parent="c"), T("c.c", "value", (0, 50, 100, 64), "012", size=14, parent="c"))
    assert holds(H.facts_hier_4(flat)) == [False]


def test_hier_5():
    f = H.facts_hier_5(S(body(), T("w", "title", (0, 10, 400, 60), "Welcome back, Ann", size=40)))
    assert f[0].holds is None and f[0].at == ["w"] and "title of 3 words at 2.9 times" in f[0].says and "1 percent down" in f[0].says


def test_hier_6():
    def row(icon_contrast):
        ic = Element(id="r.i", kind="icon", name="i", level="atom", box=(0, 0, 16, 16), ink=Ink(size=16, contrast=icon_contrast))
        return S(ic, T("r.l", "label", (24, 0, 100, 16), contrast=8))
    assert holds(H.facts_hier_6(row(14))) == [False] and H.facts_hier_6(row(14))[0].at == ["r.i"]
    assert holds(H.facts_hier_6(row(5))) == [True]
    assert H.facts_hier_6(S(T("l", "label", (0, 0, 10, 10)))) == []


def test_hier_7():
    def dlg(fill_b):
        return S(B("dialog-1", "dialog", (0, 0, 400, 200), level="organism"),
                 T("dialog-1.a", "button", (10, 150, 100, 190), "Cancel", parent="dialog-1", fill="#eeeeee", border="#999999 1px"),
                 T("dialog-1.b", "button", (110, 150, 200, 190), "Delete", parent="dialog-1", fill=fill_b, border="#999999 1px"))
    assert holds(H.facts_hier_7(dlg("#eeeeee"))) == [False]
    assert holds(H.facts_hier_7(dlg("#cc0000"))) == [True]


def test_hier_8():
    def screen(n_strong, fill=""):
        els = [T("t%d" % i, "label", (0, i * 20, 50, i * 20 + 14), colour="#ff2200" if i < n_strong else "#222222", weight=600 if i < n_strong else 400, fill=fill)
               for i in range(10)]
        return S(*els)
    f = H.facts_hier_8(screen(5, "#ffeeee"))
    assert holds(f) == [False, False, False] and f[0].now == 50 and f[1].now == 5
    f = H.facts_hier_8(screen(1))
    assert holds(f) == [True, True, True] and f[0].now == 10


def test_hier_9():
    def peers(n, marked):
        return S(*[B("l.%d" % i, "list-item", (0, i * 30, 100, i * 30 + 28), like="l.item", fill="#fff", state="active" if i == marked else "") for i in range(n)])
    assert holds(H.facts_hier_9(peers(12, -1))) == [False]
    assert holds(H.facts_hier_9(peers(12, 3))) == [True] and H.facts_hier_9(peers(12, 3))[0].at == []
    assert H.facts_hier_9(peers(5, -1)) == []


def test_hier_11():
    bad = S(*[B("b%d" % i, "button", (0, i * 50, 100, i * 50 + 40), level="atom", fill="#ff0000") for i in range(5)])
    assert holds(H.facts_hier_11(bad)) == [False] and H.facts_hier_11(bad)[0].now == 5
    good = S(B("b", "button-primary", (0, 300, 100, 340), level="atom", fill="#ff0000"), T("h", "title", (0, 0, 100, 30), size=24))
    f = H.facts_hier_11(good)
    assert holds(f) == [True, None] and "1 text blocks below" not in f[1].says and "0 text blocks below" in f[1].says


def test_hier_12():
    def page(n):
        els = []
        for i in range(n):
            y = i * 100
            els += [T("k%d" % i, "eyebrow", (0, y, 80, y + 12), "OVERVIEW", size=11), T("h%d" % i, "title", (0, y + 14, 120, y + 40), "Stock", size=22)]
        return S(*els)
    assert holds(H.facts_hier_12(page(3))) == [False] and H.facts_hier_12(page(3))[0].now == 3
    assert holds(H.facts_hier_12(page(2))) == [True]
    assert holds(H.facts_hier_12(S(T("h", "title", (0, 0, 100, 30), size=22)))) == [True]


def test_hier_13():
    def blk(scope):
        els = [B("chart-1", "chart", (0, 0, 400, 300), level="organism"), T("chart-1.t", "title", (10, 10, 90, 30), "Revenue", size=18, parent="chart-1")]
        if scope:
            els.append(T("chart-1.s", "scope", (100, 12, 300, 28), "last twelve weeks", parent="chart-1"))
        return S(*els)
    assert holds(H.facts_hier_13(blk(False))) == [False] and holds(H.facts_hier_13(blk(True))) == [True]


def test_hier_3_says_nothing_when_the_chosen_item_is_not_found_or_is_ambiguous():
    none = S(*[T("m%d" % i, "tab", (0, 20 * i, 50, 20 * i + 14), "a", contrast=12.0) for i in range(4)])
    assert H.facts_hier_3(none) == []
    two = S(T("a", "tab", (0, 0, 50, 14), "a", state="active"), T("b", "tab", (0, 20, 50, 34), "b", state="active"), T("c", "tab", (0, 40, 50, 54), "c"))
    assert H.facts_hier_3(two) == []


def test_hier_11_and_8_name_the_parts_that_stay():
    pts = [B("p%d" % i, "card", (0, 100 * i, 50, 100 * i + 50), fill="#d02020") for i in range(5)]
    f = H.facts_hier_11(S(*pts))[0]
    assert f.main == ["p0", "p1", "p2"] and f.at == ["p3", "p4"]


def test_hier_1_many_hero_figures_is_its_own_question_and_keeps_the_largest():
    figs = [T("f%d" % i, "value", (0, 70 * i, 50, 70 * i + 60 - i), "9", size=60 - i) for i in range(3)]
    f = [x for x in H.facts_hier_1(S(body(), T("t", "title", (0, 0, 200, 40), size=32), *figs)) if x.says.startswith("Figures at")][0]
    assert f.main == ["f0"] and f.at == ["f1", "f2"]
    keys = {q["key"]: q for q in H.RULES["HIER-1"]["ask"]}
    assert "Figures at" in keys["hero"]["from"] and "Figures at" not in keys["first"]["from"]


def test_text_size_comes_from_one_line_not_from_the_box_of_a_paragraph():
    para = T("p", "body", (0, 0, 300, 42), "w" * 120, size=60, lines=3)
    assert H.text_size(para) == 14
    one = T("q", "body", (0, 0, 361, 23), "x" * 48, size=25.3, lines=1)
    assert H.text_size(one) < 25.3
