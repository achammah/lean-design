"""The texts of a change a person can act on: a figure slot is never left empty, the
unit word is never said twice, a change has a `done`, the count in the words is the count of the places listed, a stray symbol is no part of a label, and a possible change
whose parts nobody can find is not shown and costs nothing."""
import re

from engine import consolidate, decide
from engine.tagged import Element, Ink, Screen


def ink(**k):
    return Ink(**{"size": 14, "colour": "#222222", "ground": "#ffffff", "contrast": 16, **k})


def screen(elements):
    s = Screen(width=1000, height=600, unit=1.0)
    s.sure, s.device, s.elements = {}, "desktop", elements
    return s


def text(n, kind="body", words="Some words here", level="atom", **k):
    return Element(id="page.%s-%d" % (kind, n), kind=kind, name="Text", level=level, box=(10, 10 + 40 * n, 400, 30 + 40 * n), text=words, ink=ink(**k))


def verdict(real, v="unsure", facts=()):
    return {"v": v, "p": 0.7, "yes": {}, "cut": {}, "real": real, "facts": list(facts)}


def read(s, rule, key, ids, facts=(), v="unsure"):
    verdicts = {rule: verdict({key: 0.76}, v, facts)}
    decision = decide.Decision(verdicts=verdicts, places={"%s.%s" % (rule, key): [(i, 1.0) for i in ids]})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    return {i["ask"]: i for i in improvements + decision.possible}, verdicts[rule]


def all_text(c):
    return " ".join(c[k] for k in ("name", "now", "do", "done"))


# ---------------------------------------------------------------- the checks that drop a broken text
def test_broken_text_catches_an_empty_figure_a_doubled_unit_and_no_act():
    assert consolidate.broken_text("Make it", "Pale.", "Darken this field until it reaches :1.", "Every text at 4.5:1")
    assert consolidate.broken_text("Cut", "Too many.", "Put these 2 parts behind More.", "The top bar holds items or fewer.")
    assert consolidate.broken_text("Cut", "17 items.", "Keep 5.", "The menu has 5 items top-level items or fewer.")
    assert consolidate.broken_text("Cut", "Too many.", "", "Fewer.")
    assert not consolidate.broken_text("Cut", "17 items.", "Keep 5 items.", "The menu has 5 top-level items or fewer.")
    assert not consolidate.broken_text("Read", "The worst at 2.6:1.", "Change these 8 texts.", "Every text at 4.5:1 or more.")


# ---------------------------------------------------------------- a slot with a value gets it
def test_the_limit_of_the_rule_fills_the_contrast_change_when_no_part_was_measured_below_it():
    from engine.rules import colour
    s = screen([text(0, kind="search-field", level="molecule", words="", contrast=7.8), text(1)])
    facts = colour.facts_colour_6(s) if hasattr(colour, "facts_colour_6") else decide.facts_text(decide.all_rules()["COLOR-6"], s)[1]
    c, _ = read(s, "COLOR-6", "floor", ["page.search-field-0"], facts)
    change = c["COLOR-6.floor"]
    assert "4.5:1" in change["do"] and "4.5:1" in change["done"] and not re.search(r"(?:^|\s):1", all_text(change))
    assert "lighten its background" in change["do"] and "their" not in change["do"]            # one part: its, not their


def test_a_sentence_with_a_figure_that_does_not_exist_is_left_out_and_the_done_is_the_rules_own_statement():
    s = screen([Element(id="top-bar-1", kind="top-bar", name="Top bar", level="organism", box=(0, 0, 1000, 40)),
                Element(id="top-bar-2", kind="top-bar", name="Top bar", level="organism", box=(0, 50, 1000, 90))])
    c, _ = read(s, "XCON-7", "utilities", ["top-bar-1", "top-bar-2"])
    change = c["XCON-7.utilities"]
    assert "Keep in the bar" not in all_text(change) and "items or fewer" not in all_text(change)
    assert change["do"].strip() and change["done"].strip()


def test_the_unit_word_after_the_slot_is_not_said_twice():
    assert consolidate.bare_want((None, 5.0), "items", "The menu has {want} top-level items or fewer") == "5"
    assert consolidate.bare_want((None, 5.0), "items", "Keep {want} in the menu") == "5 items"
    assert consolidate.bare_want((None, 4.5), ":1", "Every text at {want}:1 or more") == "4.5"


def test_a_change_with_nothing_to_say_in_done_gets_the_rules_statement_of_the_good_state():
    s = screen([text(0, size=60), text(1, size=58), text(2)])
    c, _ = read(s, "HIER-1", "hero", ["page.body-0", "page.body-1"])
    assert c["HIER-1.hero"]["done"].strip()


# ---------------------------------------------------------------- the count in the words is the count of the places
def test_the_count_in_the_words_is_the_count_of_the_places_listed():
    s = screen([text(0, kind="title", words="DECLARATION D'ACCESSIBILITE"), text(1, kind="title", words="Already fine"), text(2, kind="title", words="Also fine"),
                text(3, kind="title", words="Plain words")])
    ids = [e.id for e in s.elements]
    facts = decide.facts_text(decide.all_rules()["COPY-4"], s)[1]
    c, _ = read(s, "COPY-4", "case", ids, facts)
    change = c["COPY-4.case"]
    said = re.search(r"\b(\d+) (?:text|heading|label)", change["now"])
    assert said and int(said.group(1)) == len(change["at"]) == len(change["where"]) == 1, change["now"]


# ---------------------------------------------------------------- a stray symbol is no part of a label
def test_a_lone_symbol_after_the_last_word_is_no_part_of_the_label():
    assert consolidate.clean_words("NEWS ROOM &") == "NEWS ROOM"
    assert consolidate.clean_words("Terms & conditions") == "Terms & conditions"
    assert consolidate.clean_words("Q&A") == "Q&A"


# ---------------------------------------------------------------- a possible change whose parts nobody can find
def holder(n, kind="section", **k):
    return Element(id="%s-%d" % (kind, n), kind=kind, name=kind.title(), level="organism", box=(0, 100 * n, 1000, 100 * n + 90), **k)


def test_a_possible_change_that_names_only_a_bare_section_is_not_shown_and_costs_nothing():
    s = screen([holder(1), holder(2), text(5)])
    verdicts = {"DENS-2": verdict({"chunks": 0.76})}
    decision = decide.Decision(verdicts=verdicts, places={"DENS-2.chunks": [("section-1", 1.0)]})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    assert not any(i["ask"] == "DENS-2.chunks" for i in improvements + decision.possible)
    from engine import score
    assert score.loss_of(verdicts["DENS-2"], 2) == 0 and verdicts["DENS-2"]["v"] == "not_visible"


def test_a_possible_change_that_names_a_part_by_its_words_is_shown():
    s = screen([text(0, kind="button", words="Pay out funds"), holder(1), text(5)])
    verdicts = {"DEPTH-4": verdict({"classes": 0.76})}
    decision = decide.Decision(verdicts=verdicts, places={"DEPTH-4.classes": [("page.button-0", 1.0)]})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    assert any(i["ask"] == "DEPTH-4.classes" for i in improvements + decision.possible)


def test_a_sure_change_is_never_hidden_for_a_bare_name():
    s = screen([text(0, size=9.5), text(1)])
    s.get("page.body-0").name = "Text"
    verdicts = {"TYPE-5": {"v": "broken", "p": 0.9, "yes": {}, "cut": {}, "real": {"size": 0.1}, "facts": decide.facts_text(decide.all_rules()["TYPE-5"], s)[1]}}
    decision = decide.Decision(verdicts=verdicts, places={})
    improvements, _, _ = consolidate.build((1000, 600), s, decision, {})
    assert any(i["ask"] == "TYPE-5.size" for i in improvements)


# ---------------------------------------------------------------- the seven sentences of the recall loss (texts that were dropped though the fault is true)
def asked(rule, key, s, ids, with_facts=True):
    facts = decide.facts_text(decide.all_rules()[rule], s)[1] if with_facts else []
    return read(s, rule, key, ids, facts)[0]


def test_a_largest_text_that_already_passes_its_ratio_is_never_said_to_be_only_so_many_times_the_body():
    s = screen([text(0, kind="title", size=34, words="Checkout"), text(1, size=14), text(2, size=14), text(3, size=14)])
    c = asked("HIER-1", "first", s, ["page.title-0"])
    for change in c.values():
        spoken = all_text(change)
        for low, need in re.findall(r"\bonly (\d+(?:\.\d+)?) times.*?needs (\d+(?:\.\d+)?) times", spoken):
            assert float(low) < float(need), spoken                      # 'only 34 ... needs 12' says a figure is under a limit that it is over
        assert "34 times" not in spoken and "14 times" not in spoken, spoken      # the pixels of a text are no ratio


def test_a_figure_of_the_ratio_is_the_ratio_and_not_the_pixels_of_the_text():
    s = screen([text(0, kind="title", size=20, words="Checkout"), text(1, size=14), text(2, size=14), text(3, size=14)])
    c = asked("HIER-1", "first", s, ["page.title-0"])
    change = c.get("HIER-1.first")
    assert change is None or "20 times" not in all_text(change) and not re.search(r"\bto ,|\bto \.", all_text(change))


def test_hier_1_with_no_figure_for_the_limit_has_no_empty_enlarge_slot():
    s = screen([text(0, kind="title", size=20, words="Checkout"), text(1, size=14)])
    c = asked("HIER-1", "first", s, ["page.title-0"], with_facts=False)
    for change in c.values():
        assert not re.search(r"\bto ,|\bto \.| to or ", change["do"]), change["do"]


def test_an_emoji_change_with_no_icon_to_be_like_says_no_style_of_nothing():
    s = screen([text(0, words="\U0001F680 Launch"), text(1, words="\U0001F3A4 Talk"), text(2)])
    c = asked("CRAFT-13", "emoji", s, ["page.body-0", "page.body-1"])
    for change in c.values():
        assert "style of ." not in all_text(change) and "style of ," not in all_text(change), all_text(change)


def test_a_sort_change_whose_column_has_no_order_to_name_keeps_the_act_and_drops_the_hole():
    s = screen([text(0), text(1)])
    c = asked("DATA-5", "order", s, ["page.body-0"], with_facts=False)
    for change in c.values():
        assert "runs ." not in change["do"] and "runs 0." not in change["do"] or not change["do"].endswith("runs .")
        assert not re.search(r"runs\s*[.;]", change["do"]), change["do"]


def test_one_element_that_looks_unlike_the_others_is_not_counted_twice():
    s = screen([text(0, kind="button", words="Save"), text(1, kind="button", words="Cancel")])
    c = asked("XCON-1", "alike", s, ["page.button-0"], with_facts=False)
    for change in c.values():
        assert not re.search(r"\b(\d+) \1\b", change["now"]) and not re.search(r"(?:^|\s)\d+ \d+ ", change["now"]), change["now"]


def test_a_source_chip_change_with_no_place_has_no_empty_on_clause():
    s = screen([text(0, words="Revenue grew 12 percent in 2025"), text(1)])
    c = asked("GEN-1", "source", s, [], with_facts=False)
    for change in c.values():
        assert "On :" not in all_text(change) and "On  :" not in all_text(change), all_text(change)


# ---------------------------------------------------------------- the places of the model are saved for each question
def test_the_places_the_model_marked_are_saved_with_the_verdict_and_read_again_by_a_rebuild():
    s = screen([text(0), text(1)])
    verdicts = {"COLOR-6": verdict({"floor": 0.9})}
    decision = decide.Decision(verdicts=verdicts, places={"COLOR-6.floor": [("page.body-0", 0.9), ("page.body-1", 0.8)]})
    consolidate.build((1000, 600), s, decision, {})
    assert verdicts["COLOR-6"]["places"] == {"floor": ["page.body-0", "page.body-1"]}
    from engine import rebuild
    result = {"verdicts": {"COLOR-6": {"v": "unsure", "p": 0.7, "yes": {}, "cut": {}, "real": {"floor": 0.9}, "places": {"floor": ["page.body-0"]}}}}
    again = rebuild.decision_from_result(result, s)
    assert again.places["COLOR-6.floor"] == [("page.body-0", 1.0)]
