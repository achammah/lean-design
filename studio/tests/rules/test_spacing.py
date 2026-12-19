from engine.rules import spacing as P
from engine.tagged import Element, Ink, Screen


def B(id, kind, box, text="", level="molecule", parent="", size=14, like="", **kw):
    ink = Ink(size=size, weight=400, colour="#222222", contrast=12.0) if text else None
    return Element(id=id, kind=kind, name=kind, level="atom" if text else level, box=box, parent=parent, text=text, ink=ink, like=like, **kw)


def S(*els, w=1000, h=800, device="desktop"):
    return Screen(width=w, height=h, device=device, elements=list(els))


def holds(f):
    return [x.holds for x in f]


def stack(gaps_, kinds=None, h=20, parent="p"):
    els, y = [], 0
    for i in range(len(gaps_) + 1):
        k = (kinds or ["body"])[i % len(kinds or ["body"])]
        els.append(B("p.%d" % i, k, (0, y, 100, y + h), "x" if k == "title" else "", parent=parent))
        y += h + (gaps_[i] if i < len(gaps_) else 0)
    return S(*els)


def test_space_1():
    def card(pad, gap):
        return S(B("card-1", "card", (0, 0, 300, 200), fill="#ffffff"), B("card-1.t", "title", (pad, pad, 200, 30), "x", parent="card-1"),
                 B("card-1.u", "body", (pad, 150, 276, 200 - pad), "y", parent="card-1"),
                 B("sec-a", "section", (0, 300, 500, 400), level="organism"), B("sec-b", "section", (0, 400 + gap, 500, 500 + gap), level="organism"))
    f = P.facts_space_1(card(8, 8))
    assert holds(f) == [False, False] and f[0].now == 8 and f[1].now == 8
    assert holds(P.facts_space_1(card(24, 48))) == [True, True]


def test_space_2():
    bad = P.facts_space_2(stack([8, 16, 24, 32, 40, 48, 56, 64, 72, 80]))
    assert holds(bad) == [False, False] and bad[0].now == 10 and "10 of them used once" in bad[0].says and bad[0].at
    good = P.facts_space_2(stack([8, 16, 8, 16, 24, 8, 16]))
    assert holds(good) == [True, True] and good[0].now == 3 and good[0].at == []
    noisy = P.facts_space_2(stack([16, 17, 15, 16, 24, 23, 25]))             # 1 px of noise is one value
    assert noisy[0].now == 2
    assert P.facts_space_2(stack([8, 16])) == []


def test_space_3():
    bad = P.facts_space_3(stack([16, 19, 32, 16, 19, 32]))
    assert bad[0].holds is False and bad[0].now == 1
    assert P.facts_space_3(stack([16, 32, 16, 32, 48, 16]))[0].holds is True
    one = P.facts_space_3(stack([16] * 7))
    assert one[-2].holds is False and "One spacing value" in one[-2].says
    cards = S(B("c.1", "card", (0, 0, 100, 100), like="c"), B("c.1.t", "body", (16, 16, 84, 84), "x", parent="c.1"),
              B("c.2", "card", (0, 200, 100, 300), like="c"), B("c.2.t", "body", (12, 212, 88, 288), "x", parent="c.2"),
              B("a", "body", (0, 400, 10, 410)), B("b", "body", (0, 420, 10, 430)), B("c", "body", (0, 460, 10, 470)), B("d", "body", (0, 500, 10, 510)))
    f = P.facts_space_3(cards)
    assert f[1].holds is False and f[1].now == 1
    nested = S(B("o", "card", (0, 0, 100, 100), radius=8), B("o.i", "card", (10, 10, 90, 90), parent="o", radius=8),
               B("a", "body", (0, 400, 10, 410)), B("b", "body", (0, 420, 10, 430)), B("c", "body", (0, 460, 10, 470)), B("d", "body", (0, 500, 10, 510)))
    assert [x for x in P.facts_space_3(nested) if "same corner radius" in x.says][0].now == 1


def test_space_4():
    bad = P.facts_space_4(stack([20, 20, 20, 20, 20], ["label", "input"]))
    assert holds(bad)[0] is False and holds(bad)[1] is False and "1 to 1" in bad[0].says
    good = P.facts_space_4(stack([6, 24, 6, 24, 6], ["label", "input"]))
    assert holds(good) == [True, True] and "4 to 1" in good[0].says
    head_bad = P.facts_space_4(stack([4, 24], ["body", "title", "body"]))
    assert [x for x in head_bad if "Headings" in x.says][0].holds is False
    head_ok = P.facts_space_4(stack([24, 4], ["body", "title", "body"]))
    assert [x for x in head_ok if "Headings" in x.says][0].holds is True


def test_space_5():
    def form(own, other):
        return S(B("f.l1", "label", (0, 0, 100, 14), "A", parent="f"), B("f.i1", "input", (0, 14 + own, 100, 46 + own), parent="f"),
                 B("f.l2", "label", (0, 46 + own + other, 100, 60 + own + other), "B", parent="f"))
    assert holds(P.facts_space_5(form(20, 16))) == [False]
    assert holds(P.facts_space_5(form(6, 30))) == [True]


def test_space_6():
    def row(w, gap):
        return S(B("r.a", "button", (0, 0, w, w), parent="r"), B("r.b", "button", (w + gap, 0, 2 * w + gap, w), parent="r"))
    f = P.facts_space_6(row(24, 4))
    assert holds(f) == [False, False] and f[0].now == 24 and f[1].now == 4
    assert holds(P.facts_space_6(row(40, 12))) == [True, True]
    phone = P.facts_space_6(S(B("r.a", "button", (0, 0, 40, 40)), device="phone"))
    assert phone[0].holds is False and phone[0].want == (44, None)
    grouped = S(B("g", "button-group", (0, 0, 80, 40), level="organism"), B("g.a", "button", (0, 0, 40, 40), parent="g"), B("g.b", "button", (40, 0, 80, 40), parent="g"))
    assert holds(P.facts_space_6(grouped)) == [True, True]


def test_space_7():
    bad = S(B("chip", "tag", (8, 100, 108, 130), level="organism", fill="#eeeeee"), B("chip.t", "label", (10, 108, 100, 122), "Paid", parent="chip"))
    f = P.facts_space_7(bad)
    assert holds(f) == [False, False, False] and f[0].now == 2 and f[1].now == 10
    good = S(B("chip", "tag", (24, 100, 124, 130), level="organism", fill="#eeeeee"), B("chip.t", "label", (36, 108, 112, 122), "Paid", parent="chip"),
             B("far", "section", (900, 200, 976, 214), level="organism"))
    assert holds(P.facts_space_7(good)) == [True, True, True]
    phone = P.facts_space_7(S(B("t", "body", (12, 10, 100, 24), "x"), w=390))
    assert phone[0].holds is True and phone[0].limit == "at least 12 px"


def test_space_6_a_bare_mark_has_no_measured_hit_area_and_a_side_bar_is_no_page_margin():
    f = P.facts_space_6(S(B("m1", "more", (0, 0, 4, 14), level="atom"), B("m2", "more", (10, 0, 14, 14), level="atom")))
    assert len(f) == 1 and f[0].holds is None and "2, the smallest mark 4 px" in f[0].says
    page = S(B("side-nav-1", "side-nav", (0, 0, 240, 800), level="organism"), B("main", "section", (264, 100, 976, 300), level="organism"), B("main.t", "label", (280, 110, 400, 124), "Hello", parent="main"))
    m = [x for x in P.facts_space_7(page) if "Side margins" in x.says][0]
    assert m.holds is True and "24 px at the left, 24 px at the right" in m.says
