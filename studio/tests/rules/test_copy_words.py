from engine.rules import copy_words as C
from engine.tagged import Element, Ink, Screen


def T(id, kind, box=(0, 0, 100, 14), text="x", size=14, weight=400, lines=1, parent="", **kw):
    ink = Ink(size=size, weight=weight, colour="#222222", ground="#ffffff", contrast=12.0, lines=lines)
    return Element(id=id, kind=kind, name=kind, level="atom", box=box, parent=parent, text=text, ink=ink, **kw)


def S(*els):
    return Screen(width=1000, height=800, elements=list(els))


def holds(f):
    return [x.holds for x in f]


def test_copy_1():
    bad = S(T("t1", "title", text="What our customers are saying about delivery"), T("t2", "title", text="Invoices", box=(0, 30, 100, 44)),
            T("s", "subtitle", text="Invoices", box=(0, 46, 100, 60)),
            *[T("c%d" % i, "label", text="Total", box=(0, 100 + i * 20, 50, 114 + i * 20)) for i in range(3)],
            T("h", "help", text="Welcome to your settings. Feel free to explore the options below.", box=(0, 300, 400, 314)))
    f = C.facts_copy_1(bad)
    assert holds(f) == [False, False, False, False]
    assert f[0].now == 1 and f[1].now == 3 and f[3].now == 1
    good = S(T("t", "title", text="Invoices"), T("l", "label", text="Total", box=(0, 100, 50, 114)), T("m", "label", text="Paid", box=(0, 120, 50, 134)))
    assert all(x.holds for x in C.facts_copy_1(good))


def test_copy_2():
    f = C.facts_copy_2(S(T("h", "title", text="Plans and prices"), T("p", "body", text="No setup fee and cancel anytime for every plan", box=(0, 30, 300, 44))))
    assert f[0].holds is None and "3 of 12" in f[0].says


def test_copy_3():
    bad = S(T("a", "body", text="Save changes to Untitled-4.tmp?"), T("b", "error", text="Error ERR_TIMEOUT occurred", box=(0, 20, 100, 34)),
            T("c", "label", text="Loading...", box=(0, 40, 100, 54)), T("d", "label", text="eight invoices", box=(0, 60, 100, 74)),
            T("e", "title", text="Why choose us?", box=(0, 80, 100, 94)))
    f = C.facts_copy_3(bad)
    assert holds(f) == [False, False, False, False] and [x.now for x in f] == ["\u201c.tmp\u201d, \u201cERR_TIMEOUT\u201d", 1, 1, 1]
    good = S(T("c", "label", text="Loading…"), T("d", "label", text="8 invoices", box=(0, 20, 100, 34)), T("e", "title", text="Same-day payouts", box=(0, 40, 100, 54)))
    assert holds(C.facts_copy_3(good)) == [True, True, True, True]


def test_copy_4():
    bad = S(T("a", "error", text="Payment failed! Oops."), T("b", "label", text="Quick Find Orders"), T("c", "button", text="Save.", box=(0, 20, 50, 34)),
            T("d", "label", text="My account", box=(0, 40, 80, 54)), T("e", "label", text="Your settings", box=(0, 60, 80, 74)),
            T("f", "error", text="Invalid phone number", box=(0, 80, 80, 94)))
    f = C.facts_copy_4(bad)
    assert holds(f) == [False, False, False, False]
    good = S(T("a", "error", text="Payment failed. Card declined: try another card"), T("b", "label", text="Search orders"),
             T("d", "label", text="Your account", box=(0, 40, 80, 54)))
    assert holds(C.facts_copy_4(good)) == [True, True, True, True]


def test_copy_5():
    assert holds(C.facts_copy_5(S(T("t", "title", text="Solutions", size=30)))) == [False]
    assert holds(C.facts_copy_5(S(T("t", "title", text="Turn meeting notes into tracked action items", size=30)))) == [True]


def test_copy_6():
    bad = S(T("a", "label", text="01 Overview"), T("b", "label", text="02 Stock", box=(0, 20, 100, 34)), T("c", "title", text="Step 1", box=(0, 40, 100, 54)))
    f = C.facts_copy_6(bad)
    assert f[0].now == 2 and f[0].holds is False and f[1].now == 1 and f[1].holds is None
    assert C.facts_copy_6(S(T("a", "label", text="Overview")))[0].holds is True


def test_copy_7():
    bad = S(T("a", "title", text="Supercharge your stock: powerful and seamless"), T("b", "body", text="Stock — North depot", box=(0, 20, 100, 34)),
            T("c", "body", text="In today's fast-paced world", box=(0, 40, 100, 54)))
    f = C.facts_copy_7(bad)
    assert holds(f) == [False, False, False] and [x.now for x in f] == [1, 1, 1]
    good = S(T("a", "title", text="Stock · North depot"), T("b", "body", text="Book a court in two taps.", box=(0, 20, 100, 34)))
    assert holds(C.facts_copy_7(good)) == [True, True, True]


def test_copy_8():
    bad = S(T("a", "label", text="Five people are missing from the schedule"), T("b", "label", text="Missing 5", box=(0, 20, 100, 34)),
            T("c", "label", text="Depot is closed today.", box=(0, 40, 100, 54)), T("d", "label", text="3 days late", box=(0, 60, 100, 74)))
    f = C.facts_copy_8(bad)
    assert holds(f) == [False] and f[0].now == 2 and f[0].at[0] == "a"
    assert holds(C.facts_copy_8(S(T("b", "label", text="Missing 5"), T("d", "label", text="12 days late", box=(0, 20, 100, 34))))) == [True]


def test_copy_1_a_text_repeated_in_other_boxes_is_no_repeat_but_three_in_one_box_is():
    def box(i, n):
        return [Element(id="card-%d" % i, kind="card", name="c", level="molecule", box=(0, i * 100, 300, i * 100 + 90))] + \
               [T("card-%d.t%d" % (i, k), "tag", box=(0, i * 100 + k * 20, 50, i * 100 + k * 20 + 14), text="monthly", parent="card-%d" % i) for k in range(n)]
    spread = S(*box(0, 1), *box(1, 1), *box(2, 1), *box(3, 1))
    assert [x for x in C.facts_copy_1(spread) if "repeated" in x.says][0].holds is True
    one = S(*box(0, 3))
    f = [x for x in C.facts_copy_1(one) if "repeated" in x.says][0]
    assert f.holds is False and f.now == 3


def test_copy_4_two_word_title_case_labels_are_counted():
    import sys
    from engine.rules import copy_words as C
    from engine.tagged import Element, Ink, Screen
    def lab(i, text):
        return Element(id="menu-1.label-%d" % i, kind="label", name="label", level="atom", box=(0, 20 * i, 90, 20 * i + 16), text=text, ink=Ink(size=14, colour="#222222", contrast=9))
    bad = Screen(width=400, height=400, elements=[lab(i, t) for i, t in enumerate(["Later This Week", "This Weekend", "Next Week", "No Date"])])
    good = Screen(width=400, height=400, elements=[lab(i, t) for i, t in enumerate(["Later this week", "This weekend", "Next week", "No date", "Open API docs"])])
    pick = lambda s: [f for f in C.facts_copy_4(s) if f.says.startswith("Labels in Title")][0]
    assert pick(bad).now == 4 and pick(good).now == 0
