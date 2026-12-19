from engine.rules import tables as TB
from engine.tagged import Element, Ink, Screen


def B(id, kind, box, text="", level="molecule", parent="", like="", weight=400, colour="#222222", align="left", **kw):
    ink = Ink(size=14, weight=weight, colour=colour, contrast=12.0, align=align) if text else None
    return Element(id=id, kind=kind, name=kind, level="atom" if text else level, box=box, parent=parent, text=text, ink=ink, like=like, **kw)


def S(*els, w=1000, h=800, device="desktop"):
    return Screen(width=w, height=h, device=device, elements=list(els))


def holds(f):
    return [x.holds for x in f]


def rows(n, h=40, icons=False, names=True):
    els = [B("list-1", "list", (0, 0, 400, n * h), level="organism")]
    for i in range(n):
        r = "list-1.item-%d" % i
        els.append(B(r, "list-item", (0, i * h, 400, i * h + h), parent="list-1"))
        els.append(B(r + ".name", "name", (40, i * h + 8, 200, i * h + 24), "File %d" % i, parent=r))
        if icons:
            els.append(B(r + ".icon", "icon", (8, i * h + 8, 24, i * h + 24), level="atom", parent=r))
    return els


def test_table_1():
    f = TB.facts_table_1(S(*rows(12)))
    assert holds(f) == [False, True] and f[0].now == 0 and "12 rows" in f[0].says
    assert holds(TB.facts_table_1(S(*rows(12, icons=True)))) == [True, True]
    small = TB.facts_table_1(S(*rows(12, h=28, icons=True)))
    assert small[1].holds is False and small[1].now == 28
    assert TB.facts_table_1(S(*rows(12, h=30, icons=True)))[1].holds is False       # 2 px under the floor of 32
    assert TB.facts_table_1(S(*rows(12, h=31, icons=True)))[1].holds is True        # 1 px under is no fault
    people = rows(3)
    people += [B("list-1.item-0.av", "avatar", (8, 8, 24, 24), level="atom", parent="list-1.item-0")]
    people = [e for e in people if e.id != "list-1.item-0.name"]
    pf = TB.facts_table_1(S(*people))
    assert [x for x in pf if "no name" in x.says][0].holds is False
    cut = TB.facts_table_1(S(B("v", "value", (0, 0, 60, 14), "€12,4…"), B("n", "name", (0, 20, 60, 34), "Long na…")))
    assert cut[-1].holds is False and cut[-1].now == 1


def numcol(values, right=True, id_="table-1"):
    els = [B(id_, "table", (0, 0, 600, 40 * len(values) + 40), level="organism")]
    for i, v in enumerate(values):
        w = 8 * len(v)
        x1 = 500 if right else 400 + w
        x0 = x1 - w if right else 400
        els.append(B("%s.n%d" % (id_, i), "value", (x0, 40 + i * 40, x1, 54 + i * 40), v, parent=id_, like="col"))
    return els


def test_table_2():
    desc = ["%d" % v for v in range(120, 0, -10)]
    mixed = ["5", "90", "12", "80", "7", "60", "30", "11", "2", "70"]
    head = [B("table-1.h", "column-head", (400, 0, 480, 20), "Amount", level="atom", parent="table-1"),
            B("table-1.s", "icon", (484, 2, 498, 18), level="atom", parent="table-1")]
    f = TB.facts_table_2(S(*numcol(desc), *head))
    assert holds(f) == [True, True] and "falls" in f[0].says
    bad = TB.facts_table_2(S(*numcol(mixed), B("table-1.h", "column-head", (400, 0, 480, 20), "Amount", level="atom", parent="table-1")))
    assert holds(bad) == [False, False] and "unsorted" in bad[0].says
    assert TB.facts_table_2(S(*numcol(desc[:5]))) == []


def test_table_3():
    def menu(n, odd):
        els = [B("menu-1", "menu", (0, 0, 200, 400), level="organism")]
        for i in range(n):
            els.append(B("menu-1.i%d" % i, "list-item", (0, i * 30, 200, i * 30 + 28), parent="menu-1"))
            els.append(B("menu-1.i%d.t" % i, "label", (8, i * 30 + 4, 150, i * 30 + 20), "Item", parent="menu-1.i%d" % i, colour="#cc0000" if i == odd else "#222222"))
        return S(*els)
    f = TB.facts_table_3(menu(12, 6))
    assert f[0].holds is None and "place 7" in f[0].says and f[0].at == ["menu-1.i6"]
    assert TB.facts_table_3(menu(5, 2)) == []


def test_table_4():
    t = [B("table-1", "table", (0, 0, 800, 200), level="organism"), B("table-1.h1", "column-head", (0, 0, 80, 20), "Name", level="atom", parent="table-1"),
         B("table-1.h2", "column-head", (200, 0, 280, 20), "Amount", level="atom", parent="table-1"),
         B("table-1.c1", "cell", (0, 30, 150, 80), parent="table-1"), B("table-1.c1.a", "name", (0, 30, 100, 44), "Ann", parent="table-1.c1"),
         B("table-1.c1.b", "caption", (0, 50, 100, 64), "Buyer", parent="table-1.c1")]
    f = TB.facts_table_4(S(*t))
    assert f[0].holds is None and "Columns: 2; cells holding two stacked lines: 1" == f[0].says
    assert TB.facts_table_4(S(B("a", "body", (0, 0, 10, 10)))) == []


def test_table_5():
    bad = TB.facts_table_5(S(*numcol(["1,200", "89.50", "€14"], right=False)))
    assert holds(bad) == [False, False, False] and "up to" in bad[0].says
    good = TB.facts_table_5(S(*numcol(["12.00", "89.50", "14.25"])))
    assert holds(good) == [True, True, True]
    fills = S(*numcol(["12.00", "89.50", "14.25"]), B("table-1.cell", "cell", (0, 0, 50, 30), parent="table-1", fill="#33cc55"))
    assert [x for x in TB.facts_table_5(fills) if "fill" in x.says][0].holds is False


def test_table_6():
    def screen(chrome, tabs):
        els = [B("empty-state-1", "empty-state", (100, 300, 500, 400), level="molecule")]
        if chrome:
            els += [B("filter-bar-1", "filter-bar", (100, 100, 500, 140)), B("search-1", "search-field", (100, 150, 300, 180))]
        if tabs:
            els += [B("tabs-1", "tabs", (100, 50, 300, 90)), B("tabs-1.t", "tab", (100, 50, 200, 90), "Overview", level="atom", parent="tabs-1")]
        return S(*els)
    f = TB.facts_table_6(screen(True, True))
    assert holds(f) == [False, False] and f[0].now == 3 or holds(f) == [False, False]
    assert holds(TB.facts_table_6(screen(False, False))) == [True]


def test_table_7():
    def items(active_fill, active_border, active_weight):
        els = [B("l", "list", (0, 0, 300, 200), level="organism")]
        for i in range(3):
            on = i == 0
            els.append(B("l.i%d" % i, "list-item", (0, i * 40, 300, i * 40 + 36), parent="l", state="active" if on else "",
                         fill=active_fill if on else "", border=active_border if on else ""))
            els.append(B("l.i%d.t" % i, "name", (8, i * 40 + 8, 200, i * 40 + 24), "Claim", parent="l.i%d" % i, weight=active_weight if on else 400))
        return S(*els)
    one = TB.facts_table_7(items("#e8eefc", "", 400))
    assert holds(one) == [False] and one[0].now == 1
    three = TB.facts_table_7(items("#e8eefc", "#3355cc 1px", 600))
    assert holds(three) == [True] and three[0].now == 3


def test_table_8():
    def listing(tick):
        els = [B("list-1", "list", (0, 0, 400, 300), level="organism")]
        for i in range(5):
            r = "list-1.i%d" % i
            els += [B(r, "list-item", (0, i * 40, 400, i * 40 + 36), parent="list-1"), B(r + ".b", "button", (300, i * 40 + 4, 390, i * 40 + 30), "Send reminder", parent=r)]
            if tick:
                els.append(B(r + ".c", "checkbox", (8, i * 40 + 8, 24, i * 40 + 24), level="atom", parent=r))
        return S(*els)
    assert holds(TB.facts_table_8(listing(False))) == [False] and holds(TB.facts_table_8(listing(True))) == [True]


def test_table_9():
    def line(label_x, value_x):
        return S(B("d", "description-list", (0, 0, 400, 40), level="molecule"), B("d.l", "label", (label_x, 0, label_x + 60, 14), "Total", parent="d"),
                 B("d.v", "value", (value_x, 0, value_x + 60, 14), "42", parent="d"))
    assert holds(TB.facts_table_9(line(0, 300))) == [True] and holds(TB.facts_table_9(line(300, 0))) == [False]
    assert TB.facts_table_9(S(B("a", "body", (0, 0, 10, 10)))) == []
