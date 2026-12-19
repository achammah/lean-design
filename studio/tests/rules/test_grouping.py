import colorsys

from engine.rules import grouping as G
from engine.tagged import Element, Ink, Screen


def B(id, kind, box, text="", level="molecule", parent="", like="", **kw):
    ink = Ink(size=14, weight=400, colour=kw.pop("colour", "#222222"), contrast=12.0) if text else None
    return Element(id=id, kind=kind, name=kind, level="atom" if text else level, box=box, parent=parent, text=text, ink=ink, like=like, **kw)


def S(*els, w=1000, h=800):
    return Screen(width=w, height=h, elements=list(els))


def holds(f):
    return [x.holds for x in f]


def stack(gaps_, kinds):
    els, y = [], 0
    for i in range(len(gaps_) + 1):
        els.append(B("p.%d" % i, kinds[i % len(kinds)], (0, y, 100, y + 20), parent="p"))
        y += 20 + (gaps_[i] if i < len(gaps_) else 0)
    return S(*els)


def test_gest_1():
    bad = G.facts_gest_1(stack([20, 20, 20, 20, 20], ["label", "input"]))
    assert holds(bad) == [False, False] and "1 to 1" in bad[0].says
    good = G.facts_gest_1(stack([6, 24, 6, 24, 6], ["label", "input"]))
    assert holds(good) == [True, True] and good[0].now == 4


def test_gest_2():
    hexes = lambda h: "#%02x%02x%02x" % tuple(round(c * 255) for c in colorsys.hls_to_rgb(h / 360, 0.5, 0.8))
    bad = S(B("a", "button", (0, 0, 80, 30), "Save", fill="#2255cc"), B("b", "button", (100, 0, 180, 30), "Save", fill="", border="#999999 1px"),
            *[B("sw%d" % i, "tag", (i * 20, 100, i * 20 + 15, 115), "x", fill=hexes(i * 40)) for i in range(9)])
    f = G.facts_gest_2(bad)
    assert holds(f) == [False, False] and f[0].now == 2 and "button: 2 looks" in f[0].says
    assert f[1].now == 9
    good = S(B("a", "button", (0, 0, 80, 30), "Save", fill="#2255cc"), B("b", "button", (100, 0, 180, 30), "Save", fill="#2255cc"))
    assert holds(G.facts_gest_2(good)) == [True, True]


def test_gest_3():
    box = S(B("card-1", "card", (0, 0, 300, 200), border="#ddd 1px"), B("card-1.s", "search", (10, 10, 200, 40), parent="card-1"),
            B("card-1.t", "switch", (10, 50, 60, 70), parent="card-1"), B("card-1.c", "checkbox", (10, 80, 30, 100), parent="card-1"))
    f = G.facts_gest_3(box)
    assert f[0].holds is None and f[0].now == 1 and f[0].at == ["card-1"]
    assert G.facts_gest_3(S(B("a", "body", (0, 0, 10, 10)))) == []


def test_gest_4():
    def col(x_last):
        return S(*[B("p.%d" % i, "body", (10 if i < 4 else x_last, i * 30, 100, i * 30 + 14), "x", parent="p") for i in range(5)])
    assert holds(G.facts_gest_4(col(15))) == [False] and G.facts_gest_4(col(15))[0].now == 1
    assert holds(G.facts_gest_4(col(10))) == [True]
    assert holds(G.facts_gest_4(col(11))) == [True]          # 1 px is no fault


def test_gest_5():
    bad = S(B("card-1", "card", (0, 0, 400, 400), fill="#ffffff", border="#ddd 1px"), B("card-1.card-2", "card", (10, 10, 200, 200), parent="card-1", border="#ccc 2px"),
            *[B("l.%d" % i, "list-item", (0, 500 + i * 30, 100, 520 + i * 30), like="l.item") for i in range(6)])
    f = G.facts_gest_5(bad)
    assert [x.holds for x in f[:3]] == [False, False, False] and f[2].now == 2 and f[3].holds is None and f[3].now == 1
    good = S(B("card-1", "card", (0, 0, 400, 400), border="#ddd 1px"))
    assert [x.holds for x in G.facts_gest_5(good)] == [True, True, True]


def test_gest_6():
    def nav(n, heads):
        return S(B("side-nav-1", "side-nav", (0, 0, 200, 600), level="organism"),
                 *[B("side-nav-1.i%d" % i, "list-item", (0, i * 30, 200, i * 30 + 28), parent="side-nav-1") for i in range(n)],
                 *[B("side-nav-1.h%d" % i, "title", (0, 700 + i * 20, 100, 714 + i * 20), "Group", parent="side-nav-1") for i in range(heads)])
    assert holds(G.facts_gest_6(nav(9, 0))) == [False] and holds(G.facts_gest_6(nav(9, 2))) == [True]
    assert G.facts_gest_6(nav(5, 0)) == []


def test_gest_2_a_pixel_of_noise_in_a_fill_is_the_same_look():
    same = S(B("a", "button", (0, 0, 80, 30), "Save", fill="#e7e7e7", border="#dddddd 1px"), B("b", "button", (100, 0, 180, 30), "Save", fill="#e8e8e8", border="#dedede 1px"))
    assert G.facts_gest_2(same)[0].holds is True
