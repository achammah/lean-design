"""A part that floats with no anchor is flagged by LAY-5: none of its edges lies near an edge of a sibling or of its parent, it is not centred,
its gaps to its neighbours are not both on the screen's own spacing scale, and it is not a part that floats by design.
F1 a box 37 px off every edge; F2 shares the right edge of the content column; F3 a centred hero button; F4 a floating action button and a badge;
F5 a limit with one open side no longer raises in `_lo` and `_hi`."""
from engine import decide
from engine.rules import layout_balance as lb
from engine.tagged import Element, Screen


def el(id_, kind, box, parent="", level="molecule", name=None):
    return Element(id=id_, kind=kind, name=name or kind.replace("-", " ").title(), level=level, box=box, parent=parent)


def screen(*elements, width=1000, height=700):
    s = Screen(width=width, height=height, unit=1.0)
    s.sure, s.device, s.elements = {}, "desktop", list(elements)
    return s


def header(box_x):
    """A header zone of the page with a logo, a menu and one box `box_x`; 37 px is the least distance of its edges to any edge near it."""
    return screen(
        el("header", "page-header", (0, 0, 1000, 160), level="organism", name="Header"),
        el("header.logo", "logo", (24, 100, 200, 120), "header", name="Logo"),
        el("header.menu", "menu", (300, 100, 700, 120), "header", name="Menu"),
        el("header.access", "card", box_x, "header", name="Accessibility box"),
    )


def floats(s):
    facts = decide.facts_text(decide.all_rules()["LAY-5"], s)[1]
    return [f for f in facts if getattr(f, "ask", "") == "floats"]


def test_F1_a_box_37_px_off_every_edge_in_a_header_zone_is_flagged_with_its_figure():
    got = floats(header((737, 37, 837, 57)))
    assert len(got) == 1 and got[0].at == ["header.access"] and got[0].holds is False
    assert got[0].now == 37 and got[0].unit == "px" and got[0].prop == "edge"


def test_F2_the_same_box_sharing_its_right_edge_with_the_content_column_is_not_flagged():
    s = header((876, 37, 976, 57))
    s.elements.append(el("header.column", "text-block", (24, 140, 976, 150), "header", name="Column"))
    assert floats(s) == []


def test_F2b_sharing_the_right_edge_of_the_parent_is_not_flagged_either():
    assert floats(header((900, 37, 1000, 57))) == []


def test_F3_a_centred_hero_button_is_not_flagged():
    assert floats(header((430, 37, 570, 57))) == []


def test_F4_a_floating_action_button_at_the_corner_and_a_badge_on_a_card_are_not_flagged_but_the_same_boxes_as_buttons_are():
    def page(fab_kind, badge_kind):
        return screen(
            el("main", "section", (0, 0, 1000, 700), level="organism", name="Main"),
            el("main.card", "card", (24, 100, 300, 200), "main", name="Card"),
            el("main.card2", "card", (340, 100, 616, 200), "main", name="Card two"),
            el("main.badge", badge_kind, (281, 87, 321, 112), "main", name="Badge"),
            el("main.fab", fab_kind, (913, 613, 973, 673), "main", name="Action"),
        )
    assert floats(page("floating-button", "badge")) == []
    assert {f.at[0] for f in floats(page("button", "badge"))} == {"main.fab"}, "the same box as a plain button floats, or the exclusion of the corner button proves nothing"
    assert floats(page("floating-button", "tag")) == [], "a part of any kind that lies over a card is a badge by its place"
    far = page("floating-button", "badge")
    far.get("main.badge").box = (421, 387, 461, 412)          # the same badge, over no part
    assert floats(far) == [], "a badge is a part that floats by design, by its kind"
    far.get("main.badge").kind = "tag"
    assert {f.at[0] for f in floats(far)} == {"main.badge"}, "the same box as a plain tag, over no part, floats"


def test_F5_a_limit_with_one_open_side_no_longer_raises_in_lo_and_hi():
    assert lb._lo((24.0, None)) == 24.0 and lb._hi((24.0, None)) is None
    assert lb._lo((None, 4.6)) is None and lb._hi((None, 4.6)) == 4.6
    assert lb._lo((3.0, 9.0)) == 3.0 and lb._hi([3.0, 9.0]) == 9.0 and lb._hi(5) == 5 and lb._lo(None) is None
    text, ok = lb._check("LAY-5", "layGridEdgeValues", "max", 3)          # (None, 4.6): at most 4.6
    assert ok is True and "4.6" in text
    text, ok = lb._check("LAY-1", "layTileFillMin", "min", 20, "%")       # (60.0, None): at least 60
    assert ok is False and "60" in text
    assert lb._check("LAY-1", "layTileFillMin", "max", 20, "%") == ("", None)       # a side that the limit does not have judges nothing


def test_F5b_the_layout_rules_that_read_such_limits_give_a_verdict():
    s = screen(*[el("c%d" % n, "card", (20 + 300 * n, 100, 300 * n + 290, 300), level="organism") for n in range(3)])
    for i, c in enumerate(s.elements):
        c.like = "cards"
    s.elements += [Element(id="c%d.t" % n, kind="body", name="Text", level="atom", box=(30 + 300 * n, 110, 90 + 300 * n, 130), parent="c%d" % n, text="x") for n in range(1)]
    entries = decide.all_rules()
    for rid in ("LAY-1", "LAY-5"):
        facts = decide.facts_text(entries[rid], s)[1]
        assert facts and any(f.holds is not None for f in facts), rid
