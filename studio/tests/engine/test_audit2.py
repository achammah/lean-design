"""Measures, boxes and reading, screens that hold little and grouping; each repair is a general rule with its threshold in docs/ENGINE.md."""
from engine import consolidate, decide
from engine.tagged import Element, Ink, Screen


def ink(**k):
    return Ink(**{"size": 14, "colour": "#222222", "ground": "#ffffff", "contrast": 16, **k})


def base():
    s = Screen(width=1000, height=600, unit=1.0)
    s.sure = {}
    return s


def verdict(real, v="broken"):
    return {"v": v, "p": 0.85, "yes": {}, "cut": {}, "real": real, "facts": []}


def build(s, rule_id, key, ids):
    verdicts = {rule_id: verdict({key: 0.9})}
    decision = decide.Decision(verdicts=verdicts, places={"%s.%s" % (rule_id, key): [(i, 1.0) for i in ids]})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    return improvements, decision, verdicts[rule_id]


def buttons(fills):
    s = base()
    out = []
    for n, (fill, border) in enumerate(fills):
        e = Element(id="bar.button-%d" % n, kind="button", name="Button", level="atom", box=(10 + 100 * n, 10, 90 + 100 * n, 40), parent="", text="Go %d" % n,
                    fill=fill, border=border, ink=ink())
        out.append(e)
    s.elements = out
    return s


def asks(improvements, decision):
    return {i["ask"] for i in improvements} | {i["ask"] for i in decision.possible}


def test_a_button_with_an_outline_and_no_fill_is_not_filled_whatever_the_model_says():
    s = buttons([("", "#e1e2e4 1px"), ("", "#e1e2e4 1px"), ("#ffffff", "#e1e2e4 1px")])
    improvements, decision, v = build(s, "AFFORD-10", "one", [e.id for e in s.elements])
    assert "AFFORD-10.one" not in asks(improvements, decision) and v["v"] == "not_visible"


def test_real_filled_buttons_still_fail_the_one_filled_button_rule():
    s = buttons([("#1a3fd0", ""), ("#c0392b", ""), ("#117a43", "")])
    improvements, decision, v = build(s, "AFFORD-10", "one", [e.id for e in s.elements])
    assert "AFFORD-10.one" in asks(improvements, decision) and v["v"] != "not_visible"


def test_a_control_with_a_border_or_a_link_colour_is_pressable():
    s = base()
    s.elements = [Element(id="bar", kind="filter-bar", name="Filter bar", level="organism", box=(0, 0, 500, 60)),
                  Element(id="bar.button-1", kind="button", name="Button", level="atom", box=(10, 10, 90, 40), parent="bar", text="Add", border="#e1e2e4 1px", ink=ink()),
                  Element(id="bar.link-1", kind="link", name="Link", level="atom", box=(110, 10, 190, 40), parent="bar", text="Edit", ink=ink(colour="#1a3fd0")),
                  Element(id="page.body-1", kind="body", name="Text", level="atom", box=(10, 100, 300, 130), text="Some words here", ink=ink())]
    improvements, decision, v = build(s, "AFFORD-2", "sign", ["bar"])
    assert "AFFORD-2.sign" not in asks(improvements, decision) and v["v"] == "not_visible"


def test_a_bare_control_with_no_sign_still_fails_the_pressable_rule():
    s = base()
    s.elements = [Element(id="bar", kind="filter-bar", name="Filter bar", level="organism", box=(0, 0, 500, 60)),
                  Element(id="bar.button-1", kind="button", name="Button", level="atom", box=(10, 10, 90, 40), parent="bar", text="Add", ink=ink()),
                  Element(id="bar.text-1", kind="body", name="Text", level="atom", box=(110, 10, 190, 40), parent="bar", text="Edit", ink=ink())]
    improvements, decision, v = build(s, "AFFORD-2", "sign", ["bar"])
    assert "AFFORD-2.sign" in asks(improvements, decision)


def accent_screen(carriers):
    s = base()
    s.elements = [Element(id="top.floating-button-1", kind="floating-button", name="Floating button", level="atom", box=(900, 10, 930, 40), fill="#503def")]
    for n, (kind, colour) in enumerate(carriers):
        s.elements.append(Element(id="nav.item-%d" % n, kind=kind, name=kind, level="atom", box=(10, 60 + 30 * n, 90, 80 + 30 * n), text="Item %d" % n, ink=ink(colour=colour)))
    return s


def test_a_main_colour_that_the_screen_carries_in_its_text_and_marks_is_the_brands_own():
    s = accent_screen([("label", "#41339b"), ("link", "#483c99"), ("icon", "#5e54ad"), ("link", "#423a94")])
    improvements, decision, v = build(s, "COLOR-11", "brand", ["top.floating-button-1"])
    assert "COLOR-11.brand" not in asks(improvements, decision) and v["v"] == "not_visible"


def test_a_default_violet_that_stands_alone_still_fails_the_brand_rule():
    s = accent_screen([("label", "#222222"), ("link", "#222222")])
    improvements, decision, v = build(s, "COLOR-11", "brand", ["top.floating-button-1"])
    assert "COLOR-11.brand" in asks(improvements, decision)


def test_texts_called_bold_or_coloured_count_only_when_they_are_and_only_above_the_rules_own_limit():
    from engine import placecheck
    s = base()
    s.elements = [Element(id="t%d" % n, kind="label", name="Label", level="atom", box=(10, 10 + 20 * n, 90, 25 + 20 * n), text="Item %d" % n,
                          ink=ink(weight=w, colour=c)) for n, (w, c) in enumerate([(500, "#0c121c"), (500, "#09101a"), (400, "#0c131e"), (500, "#0c121c"), (400, "#41339b"), (400, "#483c99")])]
    ids = [e.id for e in s.elements]
    assert placecheck.keep("HIER-8", "budget", s, ids) == []                    # weight 500 and a navy ink are not emphasis; two coloured texts are within the limit of 3
    s.elements += [Element(id="u%d" % n, kind="label", name="Label", level="atom", box=(200, 10 + 20 * n, 280, 25 + 20 * n), text="Hot %d" % n, ink=ink(weight=700)) for n in range(4)]
    assert len(placecheck.keep("HIER-8", "budget", s, [e.id for e in s.elements])) == 6      # four bold and two coloured texts: six emphasised, more than 3


def test_a_navy_ink_is_no_strong_colour_for_the_budget_fact():
    from engine.rules import hierarchy
    s = base()
    s.elements = [Element(id="t%d" % n, kind="label", name="Label", level="atom", box=(10, 10 + 20 * n, 90, 25 + 20 * n), text="Item %d" % n, ink=ink(weight=500, colour="#0c121c")) for n in range(6)]
    facts = hierarchy.facts_hier_8(s)
    assert [f for f in facts if f.says.startswith("Texts in a strong colour")][0].now == 0


def test_a_fact_about_button_heights_is_no_evidence_for_the_one_filled_button_question():
    from engine.rules import actions
    s = buttons([("", "#e1e2e4 1px"), ("", "#e1e2e4 1px")])
    s.elements[1].box = (110, 10, 190, 50)                      # a second height
    facts = actions.facts_afford_10(s)
    assert any(f.says.startswith("Button heights") and getattr(f, "ask", "") == "looks" for f in facts)
    v = {"v": "broken", "p": 0.8, "yes": {}, "cut": {}, "real": {"one": 0.9}, "facts": facts}
    assert decide.facts_by_question(v, ["one"], "AFFORD-10") == {"one": []}
    more = [f for f in facts if f.says.startswith("Quieter buttons")][0]
    assert getattr(more, "ask", "") == "quiet"                             # too many quiet buttons is no proof that a button is filled
    v["facts"] = [more]
    assert decide.facts_by_question(v, ["one"], "AFFORD-10") == {"one": []}


def test_a_coloured_link_or_the_chosen_item_of_a_set_is_colour_doing_its_job():
    from engine import placecheck
    s = base()
    s.elements = [Element(id="nav.item-%d" % n, kind="list-item", name="Item", level="molecule", box=(10, 10 + 30 * n, 90, 30 + 30 * n), like="nav.item") for n in range(4)]
    s.elements += [Element(id="nav.item-%d.label-1" % n, kind="label", name="Label", level="atom", box=(12, 12 + 30 * n, 80, 28 + 30 * n), parent="nav.item-%d" % n, text="Item %d" % n,
                           ink=ink(colour="#41339b" if n == 0 else "#222222")) for n in range(4)]
    s.elements += [Element(id="card.link-%d" % n, kind="link", name="Link", level="atom", box=(200, 10 + 20 * n, 260, 25 + 20 * n), text="View", ink=ink(colour="#483c99")) for n in range(5)]
    assert placecheck.keep("HIER-8", "budget", s, [e.id for e in s.elements if e.ink]) == []


# ---------------------------------------------------------------- boxes and reading
import numpy as np

from engine import atomclean, tagging


def line(words, gap, height=11, letter=6, between=2, start=10):
    """A grey picture with one line of 'letters' (dark blocks); `gap` px between words. Returns (gray, box)."""
    gray = np.full((40, 400), 245, dtype=np.uint8)
    x = start
    for n, word in enumerate(words):
        for _ in word:
            gray[10:10 + height, x:x + letter] = 30
            x += letter + between
        x += gap - between if n < len(words) - 1 else 0
    return gray, [start - 2, 8, x + 2, 10 + height + 2]


def atom(text, box):
    return {"a": "label", "b": list(box), "i": list(box), "t": text, "p": 0.9}


def test_two_words_with_a_normal_space_are_one_label_and_two_far_apart_are_two():
    gray, box = line(["Security", "Compare"], gap=4)
    assert len(atomclean.pieces_of(gray, atom("Security Compare", box), 15.0, 1.0)) == 1
    gray, box = line(["Security", "Compare"], gap=30)
    made = atomclean.pieces_of(gray, atom("Security Compare", box), 15.0, 1.0)
    assert [m["t"] for m in made] == ["Security", "Compare"] and made[0]["b"][2] < made[1]["b"][0]


def test_a_glyph_of_two_letters_before_a_wide_gap_is_an_icon_not_letters():
    gray, box = line(["Il", "Reporting"], gap=14)
    made = atomclean.pieces_of(gray, atom("Il Reporting", box), 15.0, 1.0)
    assert [(m["a"], m["t"]) for m in made] == [("icon", ""), ("label", "Reporting")]
    gray, box = line(["Il", "Reporting"], gap=4)             # the same letters with a normal space stay one text
    assert [m["t"] for m in atomclean.pieces_of(gray, atom("Il Reporting", box), 15.0, 1.0)] == ["Il Reporting"]


def test_the_lines_of_one_paragraph_are_one_atom_and_a_far_line_is_not():
    a = {"a": "body", "b": [10, 10, 200, 24], "i": [10, 10, 200, 24], "t": "Query your data with Sigma to find which", "p": 0.9}
    b = {"a": "body", "b": [10, 26, 160, 40], "i": [10, 26, 160, 40], "t": "payment methods convert best.", "p": 0.9}
    c = {"a": "body", "b": [10, 120, 160, 134], "i": [10, 120, 160, 134], "t": "Another paragraph far below.", "p": 0.9}
    out = atomclean.merge_lines([a, b, c])
    assert [o["t"] for o in out] == ["Query your data with Sigma to find which payment methods convert best.", "Another paragraph far below."]
    assert out[0]["lines"] == 2 and out[0]["line_h"] == 14 and out[0]["b"] == [10, 10, 200, 40]


def test_two_texts_on_one_place_are_told_once_and_the_weaker_feeds_no_rule():
    from engine.rules.colour import texts
    s = base()
    s.elements = [Element(id="c.hint-1", kind="hint", name="Hint", level="atom", box=(10, 10, 200, 24), text="Ask about payments", ink=ink(), p=0.9),
                  Element(id="c.hint-2", kind="hint", name="Hint", level="atom", box=(14, 11, 204, 25), text="Search your data", ink=ink(), p=0.5)]
    tagging.mark_overlaps(s)
    assert s.elements[1].under == "c.hint-1" and not s.elements[0].under
    assert [e.id for e in texts(s)] == ["c.hint-1"]


def test_a_control_is_measured_on_its_own_box_never_on_its_text():
    from engine.rules import spacing
    s = base()
    s.elements = [Element(id="f", kind="field", name="Field", level="molecule", box=(10, 10, 210, 50)),
                  Element(id="f.select-1", kind="select", name="Select", level="atom", box=(20, 22, 80, 32), parent="f", text="Daily", ink=ink())]
    tagging.mark_hits(s)
    assert s.elements[1].hit == (10, 10, 210, 50) and s.elements[1].side == 40
    smallest = [f for f in spacing.facts_space_6(s) if f.says.startswith("Smallest target")][0]
    assert smallest.holds and smallest.now == 40


def test_a_label_of_two_words_in_title_case_with_a_normal_space_still_fails_sentence_case():
    from engine import placecheck
    s = base()
    s.elements = [Element(id="t.tab-1", kind="tab", name="Tab", level="atom", box=(10, 10, 100, 24), text="Security Compare", ink=ink()),
                  Element(id="t.tab-2", kind="tab", name="Tab", level="atom", box=(110, 10, 170, 24), text="Security", ink=ink())]
    assert placecheck.keep("COPY-4", "case", s, ["t.tab-1", "t.tab-2"]) == ["t.tab-1"]


# ---------------------------------------------------------------- screens that hold little
def layer_screen(n_texts):
    s = base()
    s.elements = [Element(id="dialog-1", kind="dialog", name="Dialog", level="organism", box=(300, 100, 700, 500))]
    s.elements += [Element(id="dialog-1.title-%d" % n, kind="title", name="Title", level="atom", box=(320, 120 + 20 * n, 400, 135 + 20 * n), parent="dialog-1", text="Words %d" % n, ink=ink())
                   for n in range(n_texts)]
    return s


def test_a_screen_with_an_open_layer_that_holds_little_has_a_loss_floor_that_falls_to_zero_at_six_texts():
    cfg = consolidate.measured_losses()["little"]
    floors = [consolidate.little_floor(layer_screen(n))[0] for n in range(0, 9)]
    assert floors[0] == cfg["floor_loss"] and floors[cfg["texts_full"]] == 0 == floors[8]
    assert all(a >= b for a, b in zip(floors, floors[1:]))                                      # never rises with more texts
    assert consolidate.little_floor(base())[0] == 0                                              # no open layer: no floor


def test_a_layer_with_one_text_cannot_score_like_a_full_screen():
    from engine import score as scoring
    s = layer_screen(1)
    floor, _, _ = consolidate.little_floor(s)
    assert scoring.curve(floor) < 90                                                              # a full, well made screen scores 90 and up


# ---------------------------------------------------------------- grouping
from engine import wall


def part(pid, kind, box, parent=None, atoms=(), set_=None):
    return {"id": pid, "k": kind, "b": list(box), "parent": parent, "atoms": list(atoms), "set": set_, "name": kind.title(), "layout_name": "", "p": 0.9}


def test_no_card_is_made_around_cards_that_already_stand_alone():
    parts = [part("w", "card", (0, 0, 400, 300)), part("r", "stat-row", (5, 5, 395, 90), "w"), part("a", "stat", (5, 5, 195, 90), "r"), part("b", "stat", (205, 5, 395, 90), "r"),
             part("c", "chart", (5, 100, 395, 295), "w")]
    looks = {"w": ("#f6f7fb", ""), "r": ("", ""), "a": ("#ffffff", ""), "b": ("#ffffff", ""), "c": ("#ffffff", "")}
    assert wall.dissolve_false_cards(parts, lambda p: looks[p["id"]]) == ["w"] and parts[0]["k"] == "section"
    parts = [part("w", "card", (0, 0, 400, 300), atoms=[{"a": "title", "t": "Own words"}]), part("a", "stat", (5, 5, 195, 90), "w"), part("b", "stat", (205, 5, 395, 90), "w")]
    assert wall.dissolve_false_cards(parts, lambda p: ("#ffffff", "")) == []                    # a card with words of its own stays a card
    parts = [part("w", "card", (0, 0, 400, 300)), part("a", "button", (5, 5, 195, 90), "w")]
    assert wall.dissolve_false_cards(parts, lambda p: ("#ffffff", "")) == []                    # one part inside: it is a card


def test_a_set_with_a_hole_is_not_claimed_and_a_whole_set_is_kept():
    whole = [part("c%d" % n, "card", (n * 110, 0, n * 110 + 100, 80), "g", set_=1) for n in range(3)]
    assert wall.drop_incomplete_sets(whole) == [] and all(p["set"] == 1 for p in whole)
    holed = [part("c0", "card", (0, 0, 100, 80), "g", set_=1), part("c1", "card", (110, 0, 210, 80), "g", set_=1), part("c3", "card", (330, 0, 430, 80), "g", set_=1)]
    assert wall.drop_incomplete_sets(holed) == [1] and all(p["set"] is None for p in holed)


def test_a_screen_with_few_photos_is_no_wall():
    parts = [part("m%d" % n, "media", (n * 50, 0, n * 50 + 40, 40)) for n in range(3)]
    assert not wall.media_wall(parts, 1000, 1000)
    big = [part("m%d" % n, "media", (n * 100, 0, n * 100 + 90, 900)) for n in range(8)]
    assert wall.media_wall(big, 1000, 1000)


def test_a_pale_tinted_button_is_filled_and_a_white_one_with_an_outline_is_not():
    s = buttons([("#f8c8cc", "#b33a49 2px"), ("#ffffff", "#e1e2e4 1px"), ("#f8e8ec", "#eccbd5 1px")])
    from engine import placecheck
    assert placecheck.keep("AFFORD-10", "one", s, [e.id for e in s.elements]) == ["bar.button-0", "bar.button-2"]


def test_two_rules_that_give_the_same_advice_on_the_same_parts_charge_it_once():
    s = buttons([("#1a3fd0", ""), ("#c0392b", ""), ("#117a43", "")])
    ids = [e.id for e in s.elements]
    verdicts = {"AFFORD-10": verdict({"one": 0.9}), "DENS-6": verdict({"compete": 0.9})}
    decision = decide.Decision(verdicts=verdicts, places={"AFFORD-10.one": [(i, 1.0) for i in ids], "DENS-6.compete": [(i, 1.0) for i in ids]})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    titles = [i["title"] for i in improvements + decision.possible]
    assert titles.count("Keep one filled button") == 1 and sum(1 for v in verdicts.values() if v["v"] == "not_visible") == 1


def test_a_doubtful_remark_that_names_no_part_stays_a_question_and_costs_nothing():
    from engine import score as scoring
    s = base()
    s.elements = [Element(id="t.title-1", kind="title", name="Title", level="atom", box=(10, 10, 200, 30), text="Welcome", ink=ink())]
    verdicts = {"NAV-1": verdict({"page": 0.6}, v="unsure")}
    decision = decide.Decision(verdicts=verdicts, places={})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    assert improvements == [] and [i["ask"] for i in decision.possible] == ["NAV-1.page"] and decision.possible[0]["points"] == 0
    assert scoring.loss_of(verdicts["NAV-1"], 2) == 0 and verdicts["NAV-1"]["v"] == "unsure"


def test_a_name_in_the_top_left_corner_answers_no_product_name_and_a_hint_is_no_person_mix_and_one_edge_is_no_near_miss():
    from engine import placecheck
    s = base()
    s.elements = [Element(id="nav.select-1", kind="select", name="Select", level="atom", box=(25, 24, 168, 35), text="Acme Enterprise", ink=ink()),
                  Element(id="top", kind="top-bar", name="Top bar", level="organism", box=(200, 0, 1000, 60))]
    assert placecheck.keep("NAV-1", "site", s, ["top"]) == []
    s.elements[0].box = (400, 300, 500, 330)                              # the name is not in the corner
    assert placecheck.keep("NAV-1", "site", s, ["top"]) == ["top"]
    s = base()
    s.elements = [Element(id="h", kind="hint", name="Hint", level="atom", box=(10, 10, 300, 24), text="Ask about my transactions", ink=ink()),
                  Element(id="t", kind="title", name="Title", level="atom", box=(10, 40, 300, 60), text="Your overview", ink=ink())]
    assert placecheck.keep("COPY-4", "person", s, ["h", "t"]) == []
    s.elements.append(Element(id="b", kind="body", name="Text", level="atom", box=(10, 70, 300, 90), text="Save my place", ink=ink()))
    assert placecheck.keep("COPY-4", "person", s, ["h", "t", "b"]) == ["t", "b"]
    s = base()
    s.elements = [Element(id="a", kind="card", name="Card", level="organism", box=(100, 0, 300, 50)), Element(id="b", kind="card", name="Card", level="organism", box=(103, 60, 300, 110)),
                  Element(id="c", kind="card", name="Card", level="organism", box=(100.5, 120, 300, 170))]
    a_, b_, c_ = s.elements
    assert placecheck.near_miss_edge(s, c_) is False                        # another edge lies 0.5 px from this one: one edge, nothing to report
    s.elements.pop()
    assert placecheck.near_miss_edge(s, b_) is True                         # a 3 px miss is a near miss
    assert placecheck.keep("GEST-4", "line", s, ["b"]) == ["b"]


def test_a_paragraph_whose_last_line_holds_two_words_has_no_one_word_last_line():
    from engine import placecheck
    a = {"a": "title", "b": [10, 10, 200, 24], "i": [10, 10, 200, 24], "t": "Segment customers by plan, region,", "p": 0.9}
    b = {"a": "title", "b": [10, 26, 80, 40], "i": [10, 26, 80, 40], "t": "or behavior", "p": 0.9}
    merged = atomclean.merge_lines([a, b])[0]
    assert merged["tail"] == "or behavior" and merged["lines"] == 2
    s = base()
    s.elements = [Element(id="c", kind="card", name="Card", level="organism", box=(0, 0, 300, 100)),
                  Element(id="c.title-1", kind="title", name="Title", level="atom", box=(10, 10, 200, 40), parent="c", text=merged["t"], ink=ink(lines=2), tail=merged["tail"])]
    assert placecheck.keep("TYPE-3", "ends", s, ["c"]) == []
    s.elements[1].tail = "behavior"                                          # the same paragraph ending on one word
    assert placecheck.keep("TYPE-3", "ends", s, ["c"]) == ["c"]


# ---------------------------------------------------------------- measured facts decide
def test_a_measured_line_length_over_its_limit_is_a_sure_change_whatever_the_model_said():
    s = base()
    text = "x" * 129 + " " + ("word " * 20)
    s.elements = [Element(id="t.body-1", kind="body", name="Text", level="atom", box=(10, 10, 900, 60), text=text.strip(), ink=ink(lines=1))]
    s.elements[0].ink.lines = 1
    s.elements = [Element(id="t.body-1", kind="body", name="Text", level="atom", box=(10, 10, 900, 60), text=("lorem ipsum " * 22).strip(), ink=ink(lines=2))]
    verdicts = {"TYPE-4": {"v": "not_visible", "p": 1.0, "yes": {}, "cut": {}, "real": {}, "facts": []}}
    from engine.rules import typography
    verdicts["TYPE-4"]["facts"] = typography.facts_type_4(s)
    assert verdicts["TYPE-4"]["facts"] and verdicts["TYPE-4"]["facts"][0].holds is False
    decision = decide.Decision(verdicts=verdicts, places={})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    sure = {i["ask"]: i for i in improvements}
    assert "TYPE-4.measure" in sure and "characters" in sure["TYPE-4.measure"]["done"] + sure["TYPE-4.measure"]["now"]
    assert verdicts["TYPE-4"]["v"] == "broken" and verdicts["TYPE-4"]["p"] > 0.7
